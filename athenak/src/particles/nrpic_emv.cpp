//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_emv.cpp
//! \brief High-order relativistic charged kinetic particles and charge-conserving EM
//! coupling (Einstein-Maxwell-Vlasov / EMV) for the NRPIC particle module.
//!
//! Neutral runs (charge == 0 and no <maxwell> / EMV options) keep emv.on == false and
//! bypass every function in this file bit-for-bit.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "maxwell/maxwell.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_metrics.hpp"
#include "particles/nrpic_mesh.hpp"
#include "particles/nrpic_cloud.hpp"
#include "particles/nrpic_mpi.hpp"
#include "particles/nrpic_emv.hpp"
// last: fastflow.hpp defines NDIM which collides with Tmunu::NDIM
#include "z4c/fastflow.hpp"

namespace particles {

namespace {

void EmvFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in nrpic_emv.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

nrpic::EmvInterp MapInterpMode(const nrpic::InterpMode mode) {
  if (mode == nrpic::InterpMode::quintic) return nrpic::EmvInterp::quintic;
  if (mode == nrpic::InterpMode::bspline) return nrpic::EmvInterp::bspline;
  return nrpic::EmvInterp::hermite;
}

} // namespace

struct EmvIdx6 {
  int v[6];
};

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvInit
//! \brief Reads optional EMV parameters from <particles> without polluting neutral
//! parameter dumps, and allocates EMV work arrays only when EMV is active.

void Particles::NrpicEmvInit(ParameterInput *pin) {
  auto has = [&](const std::string &key) {
    return pin->DoesParameterExist("particles", key);
  };

  const bool has_maxwell = (pmy_pack->pmaxwell != nullptr);
  bool any_inline_q = false;
  for (bool hq : nr_inline_has_q) {
    if (hq) { any_inline_q = true; break; }
  }

  const bool any_emv_key =
      emv.requested_gl4 || any_inline_q || has("emv") ||
      has("charge_over_mass") || has("q_over_m") ||
      has("emv_pusher") || has("emv_interp") || has("emv_deposit") ||
      has("emv_deposit_current") || has("emv_stage_deposit") ||
      has("emv_well_balanced_mp") || has("emv_mp_mode") || has("emv_mp_sign") ||
      has("emv_mp_center_x1") || has("emv_mp_center_x2") || has("emv_mp_center_x3") ||
      has("emv_tol") || has("emv_tolerance") || has("emv_maxit") ||
      has("emv_max_subcycles") || has("emv_nfilter_j") || has("emv_hist_dcycle") ||
      has("emv_freeze_alpha") || has("emv_freeze_chi");

  if (!has_maxwell && !any_emv_key) {
    emv.on = false;
    return;
  }

  emv.on = has("emv") ? pin->GetBoolean("particles", "emv") : true;
  if (!emv.on) return;

  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;

  // Uniform default charge-to-mass ratio q/m
  if (has("charge_over_mass")) {
    emv.q_over_m = pin->GetReal("particles", "charge_over_mass");
  } else if (has("q_over_m")) {
    emv.q_over_m = pin->GetReal("particles", "q_over_m");
  } else {
    emv.q_over_m = 0.0;
  }

  // Canonical Darboux symplectic pusher: gl4 (default) or midpoint
  if (has("emv_pusher")) {
    const std::string pstr = pin->GetString("particles", "emv_pusher");
    if (pstr == "gl4") {
      emv.pusher = nrpic::EmvPusher::gl4;
    } else if (pstr == "midpoint") {
      emv.pusher = nrpic::EmvPusher::midpoint;
    } else {
      EmvFatal("<particles> emv_pusher = '" + pstr + "' not recognized (gl4, midpoint)");
    }
  } else if (emv.requested_gl4) {
    emv.pusher = nrpic::EmvPusher::gl4;
  } else {
    emv.pusher = nrpic::EmvPusher::gl4;
  }

  // Spatial field interpolation: C^2 quintic Hermite (default if ng >= 3), hermite,
  // bspline, or linear
  if (has("emv_interp")) {
    const std::string istr = pin->GetString("particles", "emv_interp");
    if (istr == "quintic") {
      emv.interp = nrpic::EmvInterp::quintic;
    } else if (istr == "hermite") {
      emv.interp = nrpic::EmvInterp::hermite;
    } else if (istr == "bspline") {
      emv.interp = nrpic::EmvInterp::bspline;
    } else if (istr == "linear") {
      emv.interp = nrpic::EmvInterp::linear;
    } else {
      EmvFatal("<particles> emv_interp = '" + istr
               + "' not recognized (quintic, hermite, bspline, linear)");
    }
  } else if (has("interp")) {
    emv.interp = MapInterpMode(nropt.interp_mode);
  } else {
    emv.interp = (indcs.ng >= 3) ? nrpic::EmvInterp::quintic : nrpic::EmvInterp::hermite;
  }

  if (emv.interp == nrpic::EmvInterp::quintic && indcs.ng < 3) {
    EmvFatal("<particles> emv_interp = quintic requires at least 3 ghost cells");
  }
  if (emv.interp == nrpic::EmvInterp::bspline && indcs.ng < 4) {
    EmvFatal("<particles> emv_interp = bspline requires at least 4 ghost cells");
  }

  // Charge/current deposition scheme: exact cell-split ray-integral Esirkepov or B-spline
  if (has("emv_deposit")) {
    const std::string dstr = pin->GetString("particles", "emv_deposit");
    if (dstr == "esirkepov") {
      emv.deposit = nrpic::EmvDeposit::esirkepov;
    } else if (dstr == "bspline" || dstr == "cloud") {
      emv.deposit = nrpic::EmvDeposit::bspline;
    } else {
      EmvFatal("<particles> emv_deposit = '" + dstr
               + "' not recognized (esirkepov, bspline)");
    }
  } else {
    emv.deposit = nrpic::EmvDeposit::esirkepov;
  }

  // Whether particles deposit (rho_Q, calJ^i) into pmaxwell->u_j
  emv.deposit_current = has("emv_deposit_current")
      ? pin->GetBoolean("particles", "emv_deposit_current")
      : has_maxwell;
  if (!has_maxwell) { emv.deposit_current = false; }

  // Stage-accurate deposition in before_stagen
  const bool maxwell_evolves = has_maxwell && pmy_pack->pmaxwell->opt.evolve;
  const bool default_stage_dep =
      emv.deposit_current &&
      (nropt.source_stage_lagrangian ||
       (emv.deposit == nrpic::EmvDeposit::bspline && maxwell_evolves));
  emv.stage_deposit = has("emv_stage_deposit")
      ? pin->GetBoolean("particles", "emv_stage_deposit")
      : default_stage_dep;

  // Well-Balanced Majumdar-Papapetrou extremal force splitting
  emv.well_balanced_mp = has("emv_well_balanced_mp")
      ? pin->GetBoolean("particles", "emv_well_balanced_mp") : false;
  if (has("emv_mp_mode")) {
    const std::string mstr = pin->GetString("particles", "emv_mp_mode");
    if (mstr == "equilibrium") {
      emv.mp_mode = nrpic::EmvMpMode::equilibrium;
    } else if (mstr == "spherical") {
      emv.mp_mode = nrpic::EmvMpMode::spherical;
    } else {
      EmvFatal("<particles> emv_mp_mode = '" + mstr
               + "' not recognized (equilibrium, spherical)");
    }
  }
  if (has("emv_mp_sign")) {
    emv.mp_sign = pin->GetReal("particles", "emv_mp_sign");
  }
  if (has("emv_mp_center_x1")) { emv.mp_center[0] = pin->GetReal("particles", "emv_mp_center_x1"); }
  if (has("emv_mp_center_x2")) { emv.mp_center[1] = pin->GetReal("particles", "emv_mp_center_x2"); }
  if (has("emv_mp_center_x3")) { emv.mp_center[2] = pin->GetReal("particles", "emv_mp_center_x3"); }

  // Implicit solver controls
  if (has("emv_tol")) {
    emv.tol = pin->GetReal("particles", "emv_tol");
  } else if (has("emv_tolerance")) {
    emv.tol = pin->GetReal("particles", "emv_tolerance");
  } else {
    emv.tol = std::min(nropt.tol, static_cast<Real>(1.0e-12));
  }
  if (has("emv_maxit")) {
    emv.maxit = pin->GetInteger("particles", "emv_maxit");
  } else {
    emv.maxit = std::max(nropt.maxit, 60);
  }
  if (has("emv_max_subcycles")) {
    emv.max_subcycles = std::max(1, pin->GetInteger("particles", "emv_max_subcycles"));
  }
  if (has("emv_nfilter_j")) {
    emv.nfilter_j = std::max(0, pin->GetInteger("particles", "emv_nfilter_j"));
  }
  if (has("emv_hist_dcycle")) {
    emv.hist_dcycle = pin->GetInteger("particles", "emv_hist_dcycle");
  } else {
    emv.hist_dcycle = has_maxwell ? nropt.hist_dcycle : 0;
  }
  if (has("emv_freeze_alpha")) {
    emv.freeze_alpha = std::max(static_cast<Real>(0.0),
                                pin->GetReal("particles", "emv_freeze_alpha"));
  }
  if (has("emv_freeze_chi")) {
    emv.freeze_chi = std::max(static_cast<Real>(0.0),
                              pin->GetReal("particles", "emv_freeze_chi"));
  }

  // Allocate EMV work arrays
  NrpicEmvEnsureBuffers();

  // If emv_interp == bspline while nropt.interp_bspline was false, ensure metric
  // sharpened arrays exist as well.
  if (emv.interp == nrpic::EmvInterp::bspline && nropt.metric == NrpicMetric::mesh &&
      !nropt.interp_bspline) {
    const int nmb = std::max(pmy_pack->nmb_thispack, pm->nmb_maxperrank);
    const int n1 = indcs.nx1 + 2*indcs.ng;
    const int n2 = indcs.nx2 + 2*indcs.ng;
    const int n3 = indcs.nx3 + 2*indcs.ng;
    Kokkos::realloc(met1s, nmb, NRM_NVAR, n3, n2, n1);
    Kokkos::realloc(met_work, nmb, NRM_NVAR, n3, n2, n1);
    if (!metric_is_static) {
      Kokkos::realloc(met0s, nmb, NRM_NVAR, n3, n2, n1);
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvEnsureBuffers
//! \brief Allocates or resizes EMV mesh work arrays (safe across AMR regrids).

void Particles::NrpicEmvEnsureBuffers() {
  if (!emv.on) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int nmb = std::max(pmy_pack->nmb_thispack, pm->nmb_maxperrank);
  const int n1 = indcs.nx1 + 2*indcs.ng;
  const int n2 = indcs.nx2 + 2*indcs.ng;
  const int n3 = indcs.nx3 + 2*indcs.ng;

  const bool has_maxwell = (pmy_pack->pmaxwell != nullptr);
  if (emv.deposit_current && has_maxwell) {
    if (emv_jface == nullptr || emv_jface->x1f.extent_int(0) < nmb) {
      emv_jface = std::make_unique<DvceFaceFld4D<Real>>("emv_jface", nmb, n3, n2, n1);
    }
    if (emv_rho0.extent_int(0) < nmb) {
      Kokkos::realloc(emv_rho0, nmb, n3, n2, n1);
      Kokkos::realloc(emv_rho1, nmb, n3, n2, n1);
    }
    if (emv.nfilter_j > 0 && emv_jwork.extent_int(0) < nmb) {
      Kokkos::realloc(emv_jwork, nmb, maxwell::Maxwell::nemj, n3, n2, n1);
    }
  }

  if (emv.interp == nrpic::EmvInterp::bspline && has_maxwell) {
    if (emv_em1s.extent_int(0) < nmb) {
      Kokkos::realloc(emv_em0s, nmb, 6, n3, n2, n1);
      Kokkos::realloc(emv_em1s, nmb, 6, n3, n2, n1);
      Kokkos::realloc(emv_em_work, nmb, 6, n3, n2, n1);
    }
  }

  if (emv.well_balanced_mp && nropt.metric == NrpicMetric::mesh) {
    if (emv_met_eq.extent_int(0) < nmb) {
      Kokkos::realloc(emv_met_eq, nmb, NRM_NVAR, n3, n2, n1);
      emv_mp_eq_valid = false;
    }
    if (emv_em_eq.extent_int(0) < nmb) {
      Kokkos::realloc(emv_em_eq, nmb, 6, n3, n2, n1);
      emv_mp_eq_valid = false;
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvSharpenField
//! \brief Cubic B-spline pre-sharpening (1/36, -5/18, 3/2, -5/18, 1/36) on the 6
//! densitized EM components (Ex, Ey, Ez, Bx, By, Bz).

void Particles::NrpicEmvSharpenField(const DvceArray5D<Real> &src,
                                     const int var_idx[6],
                                     DvceArray5D<Real> &dst) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int n1 = indcs.nx1 + 2*indcs.ng;
  const int n2 = indcs.nx2 + 2*indcs.ng;
  const int n3 = indcs.nx3 + 2*indcs.ng;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const Real w0 = 1.5, w1 = -5.0/18.0, w2 = 1.0/36.0;

  // Copy selected 6 components into emv_em_work first, then apply 3 separable passes
  EmvIdx6 vidx;
  for (int q = 0; q < 6; ++q) { vidx.v[q] = var_idx[q]; }
  auto wk = emv_em_work;
  par_for("emv_sharp_copy", DevExeSpace(), 0, nmb1, 0, 5, 0, n3-1, 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int m, const int q, const int k, const int j, const int i) {
    wk(m, q, k, j, i) = src(m, vidx.v[q], k, j, i);
  });

  for (int dir = 0; dir < 3; ++dir) {
    auto in  = (dir == 0) ? wk  : ((dir == 1) ? dst : wk);
    auto out = (dir == 0) ? dst : ((dir == 1) ? wk  : dst);
    const int di = (dir == 0) ? 1 : 0;
    const int dj = (dir == 1) ? 1 : 0;
    const int dk = (dir == 2) ? 1 : 0;
    const int nd = (dir == 0) ? n1 : ((dir == 1) ? n2 : n3);
    par_for("emv_sharpen", DevExeSpace(), 0, nmb1, 0, 5, 0, n3-1, 0, n2-1, 0, n1-1,
    KOKKOS_LAMBDA(const int m, const int q, const int k, const int j, const int i) {
      const int id = (dir == 0) ? i : ((dir == 1) ? j : k);
      if (id < 2 || id > nd - 3) {
        out(m, q, k, j, i) = in(m, q, k, j, i);
      } else {
        out(m, q, k, j, i) =
            w0*in(m, q, k, j, i)
          + w1*(in(m, q, k+dk, j+dj, i+di) + in(m, q, k-dk, j-dj, i-di))
          + w2*(in(m, q, k+2*dk, j+2*dj, i+2*di) + in(m, q, k-2*dk, j-2*dj, i-2*di));
      }
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvSaveFields
//! \brief Saves the t^n electromagnetic state before the RK time integrator advances
//! Maxwell and Z4c from t^n to t^{n+1}.

void Particles::NrpicEmvSaveFields() {
  if (!emv.on) return;
  if (emv.interp == nrpic::EmvInterp::bspline && nropt.metric == NrpicMetric::mesh &&
      !nropt.interp_bspline && !metric_is_static) {
    std::swap(met0s, met1s);
  }
  maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
  if (pmx == nullptr) return;
  pmx->SaveOldState();
  if (emv.interp == nrpic::EmvInterp::bspline) {
    NrpicEmvEnsureBuffers();
    const int vidx[6] = {
      maxwell::Maxwell::I_EM_EX, maxwell::Maxwell::I_EM_EY, maxwell::Maxwell::I_EM_EZ,
      maxwell::Maxwell::I_EM_BX, maxwell::Maxwell::I_EM_BY, maxwell::Maxwell::I_EM_BZ
    };
    NrpicEmvSharpenField(pmx->u_old, vidx, emv_em0s);
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvInitialize
//! \brief Synchronizes particle charges, captures optional initial MP equilibrium, and
//! deposits initial densitized charge/current (rho_Q, calJ^i) onto pmaxwell->u_j.

void Particles::NrpicEmvInitialize() {
  if (!emv.on) return;
  NrpicEmvEnsureBuffers();

  // If charge_over_mass is set and no explicit per-particle charges were assigned yet
  // (e.g., particles created by a pgen without filling IPQ), populate IPQ = (q/m) * m.
  const int np = nprtcl_thispack;
  if (!emv_initialized && emv.q_over_m != 0.0 && np > 0) {
    auto pr = prtcl_rdata;
    Real max_q = 0.0, max_m = 0.0;
    Kokkos::parallel_reduce("emv_chkq", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, Real &lq, Real &lm) {
      lq = fmax(lq, fabs(pr(IPQ, p)));
      lm = fmax(lm, fabs(pr(IPM, p)));
    }, Kokkos::Max<Real>(max_q), Kokkos::Max<Real>(max_m));
    nrpic::MpiMax({&max_q, &max_m});
    if (max_q == 0.0 && max_m > 0.0) {
      const Real qm = emv.q_over_m;
      par_for("emv_initq", DevExeSpace(), 0, np - 1, KOKKOS_LAMBDA(const int p) {
        const Real mp = pr(IPM, p);
        pr(IPQ, p) = (mp > 0.0) ? (qm*mp) : 0.0;
      });
    }
  }

  // Sharpen metric if EMV uses bspline while nropt.interp_bspline is false
  if (emv.interp == nrpic::EmvInterp::bspline && nropt.metric == NrpicMetric::mesh &&
      !nropt.interp_bspline) {
    NrpicSharpenMetric(met1, met1s);
    if (!metric_is_static) { Kokkos::deep_copy(DevExeSpace(), met0s, met1s); }
  }

  maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
  if (pmx != nullptr) {
    pmx->ExchangeFieldGhosts();
    pmx->SaveOldState();
    if (emv.interp == nrpic::EmvInterp::bspline) {
      const int vidx[6] = {
        maxwell::Maxwell::I_EM_EX, maxwell::Maxwell::I_EM_EY, maxwell::Maxwell::I_EM_EZ,
        maxwell::Maxwell::I_EM_BX, maxwell::Maxwell::I_EM_BY, maxwell::Maxwell::I_EM_BZ
      };
      NrpicEmvSharpenField(pmx->u0, vidx, emv_em1s);
      Kokkos::deep_copy(DevExeSpace(), emv_em0s, emv_em1s);
    }
  }

  // Capture initial static Majumdar-Papapetrou equilibrium fields once on startup
  if (emv.well_balanced_mp && !emv_mp_eq_valid && nropt.metric == NrpicMetric::mesh) {
    if (emv.interp == nrpic::EmvInterp::bspline) {
      Kokkos::deep_copy(DevExeSpace(), emv_met_eq, met1s);
    } else {
      Kokkos::deep_copy(DevExeSpace(), emv_met_eq, met1);
    }
    if (pmx != nullptr) {
      if (emv.interp == nrpic::EmvInterp::bspline) {
        Kokkos::deep_copy(DevExeSpace(), emv_em_eq, emv_em1s);
      } else {
        auto &indcs = pmy_pack->pmesh->mb_indcs;
        const int n1 = indcs.nx1 + 2*indcs.ng;
        const int n2 = indcs.nx2 + 2*indcs.ng;
        const int n3 = indcs.nx3 + 2*indcs.ng;
        const int nmb1 = pmy_pack->nmb_thispack - 1;
        auto dst = emv_em_eq;
        auto src = pmx->u0;
        const EmvIdx6 vidx = {{
          maxwell::Maxwell::I_EM_EX, maxwell::Maxwell::I_EM_EY, maxwell::Maxwell::I_EM_EZ,
          maxwell::Maxwell::I_EM_BX, maxwell::Maxwell::I_EM_BY, maxwell::Maxwell::I_EM_BZ
        }};
        par_for("emv_save_mp_eq", DevExeSpace(), 0, nmb1, 0, 5, 0, n3-1, 0, n2-1, 0, n1-1,
        KOKKOS_LAMBDA(const int m, const int q, const int k, const int j, const int i) {
          dst(m, q, k, j, i) = src(m, vidx.v[q], k, j, i);
        });
      }
    } else {
      Kokkos::deep_copy(DevExeSpace(), emv_em_eq, 0.0);
    }
    emv_mp_eq_valid = true;
  }

  // Deposit initial (rho_Q, calJ^i) into pmaxwell->u_j
  if (pmx != nullptr && emv.deposit_current) {
    const bool force_cic = (emv.deposit == nrpic::EmvDeposit::esirkepov);
    NrpicEmvDepositInstantaneous(pmx->u_j, force_cic);
    if (emv.nfilter_j > 0) {
      NrpicEmvFilterCurrent(pmx->u_j);
    }
    auto &indcs = pmy_pack->pmesh->mb_indcs;
    const int nmb1 = pmy_pack->nmb_thispack - 1;
    auto uj = pmx->u_j;
    auto r0 = emv_rho0;
    auto r1 = emv_rho1;
    const int irho = maxwell::Maxwell::I_EMJ_RHOQ;
    par_for("emv_init_rho", DevExeSpace(), 0, nmb1,
            indcs.ks, indcs.ke, indcs.js, indcs.je, indcs.is, indcs.ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real val = uj(m, irho, k, j, i);
      r0(m, k, j, i) = val;
      r1(m, k, j, i) = val;
    });
    emv_last_cont_err = 0.0;
  }

  NrpicEmvUpdateDiagnostics();
  emv_initialized = true;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvPush
//! \brief Advances relativistic charged particles in canonical Darboux (x^i, u_i) using
//! GL4 or implicit midpoint with 1/alpha-free covariant Lorentz force and optional
//! Well-Balanced Majumdar-Papapetrou splitting. When Esirkepov current deposition is
//! selected (and not in stage prediction), records exact unwrapped segments x^n -> x^{n+1}
//! and immediately computes exact cell-split ray-integral Esirkepov face currents.

void Particles::NrpicEmvPush(Real dt, bool update_state_diag, bool stage_predict) {
  Mesh *pm = pmy_pack->pmesh;
  const bool mesh_metric = (nropt.metric == NrpicMetric::mesh);
  if (mesh_metric && !metric_is_static && !stage_predict) {
    // met1 was already filled by NrpicPush; ensure bspline sharpened metric is current
    if (emv.interp == nrpic::EmvInterp::bspline && !nropt.interp_bspline) {
      NrpicSharpenMetric(met1, met1s);
    }
  }

  maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
  const bool has_maxwell = (pmx != nullptr);
  const bool record_esirkepov =
      (!stage_predict && emv.deposit_current &&
       emv.deposit == nrpic::EmvDeposit::esirkepov && has_maxwell && mesh_metric);

  const int np = nprtcl_thispack;
  if (np == 0) {
    if (update_state_diag) { push_maxit = 0; push_unconverged = 0; }
    if (record_esirkepov) {
      NrpicEmvComputeEsirkepov(dt);
    } else {
      emv_esirkepov_ready = false;
    }
    return;
  }

  if (has_maxwell && emv.interp == nrpic::EmvInterp::bspline) {
    NrpicEmvEnsureBuffers();
    const int vidx[6] = {
      maxwell::Maxwell::I_EM_EX, maxwell::Maxwell::I_EM_EY, maxwell::Maxwell::I_EM_EZ,
      maxwell::Maxwell::I_EM_BX, maxwell::Maxwell::I_EM_BY, maxwell::Maxwell::I_EM_BZ
    };
    NrpicEmvSharpenField(pmx->u0, vidx, emv_em1s);
  }

  if (record_esirkepov) {
    if (emv_seg_x0.extent_int(1) < np) {
      Kokkos::realloc(emv_seg_x0, 3, np);
      Kokkos::realloc(emv_seg_x1, 3, np);
      Kokkos::realloc(emv_seg_q, np);
      Kokkos::realloc(emv_seg_gid, np);
    }
  }

  auto &indcs = pm->mb_indcs;
  auto pr = prtcl_rdata;
  auto pi = prtcl_idata;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  const int gids = pmy_pack->gids;
  const Real tol = emv.tol;
  const int maxit = emv.maxit;
  const int max_sub = emv.max_subcycles;
  const bool use_gl4 = (emv.pusher == nrpic::EmvPusher::gl4);
  const NrpicMetric msrc = nropt.metric;
  const Real bh_mass = nropt.mass, bh_spin = nropt.spin, lat_dx = nropt.lattice_dx;
  const Real alpha_exc = update_state_diag ? nropt.alpha_exc : -1.0;
  const Real freeze_alpha = emv.freeze_alpha;
  const Real freeze_chi = emv.freeze_chi;
  const bool zm_null = nropt.zero_mass_null;
  const Real default_qm = emv.q_over_m;
  const Real tnow = MatterStepStartTime();

  // Apparent-horizon excision list (only on full push)
  int nah = 0;
  Real ahc[4][3], ahr2[4];
  for (int n = 0; n < 4; ++n) {
    ahc[n][0] = ahc[n][1] = ahc[n][2] = 0.0;
    ahr2[n] = 0.0;
  }
  if (update_state_diag && mesh_metric && nropt.ah_exc_factor > 0.0 &&
      pmy_pack->pz4c != nullptr) {
    for (auto &pah : pmy_pack->pz4c->pfastflow) {
      if (pah->ah_found && nah < 4 && Kokkos::isfinite(pah->rr_min) &&
          pah->rr_min > 0.0 && pah->rr_min < 4.0*pah->initial_radius) {
        ahc[nah][0] = pah->center[0];
        ahc[nah][1] = pah->center[1];
        ahc[nah][2] = pah->center[2];
        ahr2[nah] = SQR(nropt.ah_exc_factor*pah->rr_min);
        ++nah;
      }
    }
  }

  // Prepare metric, EM field, and optional MP equilibrium prototypes
  nrpic::EmvMeshMetric met_proto;
  nrpic::EmvMeshField  em_proto;
  nrpic::EmvMpBackground mp_proto;
  if (mesh_metric) {
    met_proto.interp = emv.interp;
    if (emv.interp == nrpic::EmvInterp::bspline) {
      met_proto.m1 = met1s;
      met_proto.m0 = metric_is_static ? met1s : met0s;
    } else {
      met_proto.m1 = met1;
      met_proto.m0 = metric_is_static ? met1 : met0;
    }
    met_proto.is_static = metric_is_static;
    met_proto.ist[0] = indcs.is; met_proto.ist[1] = indcs.js; met_proto.ist[2] = indcs.ks;
    met_proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
    met_proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
    met_proto.ncell[2] = indcs.nx3 + 2*indcs.ng;

    if (has_maxwell) {
      em_proto.active = true;
      em_proto.is_static = !pmx->opt.evolve;
      em_proto.interp = emv.interp;
      if (emv.interp == nrpic::EmvInterp::bspline) {
        em_proto.e0 = pmx->opt.evolve ? emv_em0s : emv_em1s;
        em_proto.e1 = emv_em1s;
        for (int q = 0; q < 6; ++q) { em_proto.var_idx[q] = q; }
      } else {
        em_proto.e0 = pmx->opt.evolve ? pmx->u_old : pmx->u0;
        em_proto.e1 = pmx->u0;
        em_proto.var_idx[0] = maxwell::Maxwell::I_EM_EX;
        em_proto.var_idx[1] = maxwell::Maxwell::I_EM_EY;
        em_proto.var_idx[2] = maxwell::Maxwell::I_EM_EZ;
        em_proto.var_idx[3] = maxwell::Maxwell::I_EM_BX;
        em_proto.var_idx[4] = maxwell::Maxwell::I_EM_BY;
        em_proto.var_idx[5] = maxwell::Maxwell::I_EM_BZ;
      }
      em_proto.ist[0] = indcs.is; em_proto.ist[1] = indcs.js; em_proto.ist[2] = indcs.ks;
      em_proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
      em_proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
      em_proto.ncell[2] = indcs.nx3 + 2*indcs.ng;
    }

    if (emv.well_balanced_mp &&
        (emv.mp_mode == nrpic::EmvMpMode::spherical || emv_mp_eq_valid)) {
      mp_proto.active = true;
      mp_proto.mode = emv.mp_mode;
      mp_proto.sign_override = emv.mp_sign;
      mp_proto.center[0] = emv.mp_center[0];
      mp_proto.center[1] = emv.mp_center[1];
      mp_proto.center[2] = emv.mp_center[2];
      mp_proto.met_eq = met_proto;
      mp_proto.met_eq.m0 = emv_met_eq;
      mp_proto.met_eq.m1 = emv_met_eq;
      mp_proto.met_eq.is_static = true;
      mp_proto.em_eq = em_proto;
      mp_proto.em_eq.active = has_maxwell;
      mp_proto.em_eq.e0 = emv_em_eq;
      mp_proto.em_eq.e1 = emv_em_eq;
      mp_proto.em_eq.is_static = true;
      for (int q = 0; q < 6; ++q) { mp_proto.em_eq.var_idx[q] = q; }
    }
  }

  auto seg_x0  = emv_seg_x0;
  auto seg_x1  = emv_seg_x1;
  auto seg_q   = emv_seg_q;
  auto seg_gid = emv_seg_gid;
  const int nmb_pack = pmy_pack->nmb_thispack;

  int nun = 0, mxit = 0, nfrz = 0;
  Kokkos::parallel_reduce("nrpic_emv_push", Kokkos::RangePolicy<DevExeSpace>(0, np),
  KOKKOS_LAMBDA(const int p, int &lnun, int &lmxit, int &lfrz) {
    if (record_esirkepov) {
      seg_gid(p) = -1;
      seg_q(p) = 0.0;
    }
    if (pi(PGID, p) < 0) return;

    Real x[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
    Real u[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};
    const Real x0[3] = {x[0], x[1], x[2]};
    const Real mp = pr(IPM, p);
    const Real qp = pr(IPQ, p);
    const Real eps = (mp > 0.0 || (mp == 0.0 && !zm_null)) ? 1.0 : 0.0;

    // Delayed null rays wait until t_e = -m
    if (mp < 0.0 && tnow + 0.5*dt < -mp) return;
    if (stage_predict && mp < 0.0) return;
    const bool launch = (mp < 0.0 && pr(IPTAU, p) == 0.0);

    // Charge-to-mass ratio q/m (null rays are strictly neutral)
    Real qm = 0.0;
    if (eps > 0.5) {
      if (mp > 0.0) {
        qm = qp / mp;
      } else {
        qm = (default_qm != 0.0 && qp == 0.0) ? default_qm : qp;
      }
    }

    Real dtau = 0.0;
    int it = 0;
    bool excise = false;
    int code = -2;

    if (msrc == NrpicMetric::mesh) {
      const int m = pi(PGID, p) - gids;
      if (m < 0 || m >= nmb_pack) return;
      nrpic::EmvMeshMetric met = met_proto;
      met.m = m;
      met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
      met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;

      nrpic::EmvMeshField emf = em_proto;
      emf.m = m;
      emf.xmin[0] = sz(m).x1min; emf.xmin[1] = sz(m).x2min; emf.xmin[2] = sz(m).x3min;
      emf.idx[0] = 1.0/sz(m).dx1; emf.idx[1] = 1.0/sz(m).dx2; emf.idx[2] = 1.0/sz(m).dx3;

      nrpic::EmvMpBackground mpbg = mp_proto;
      if (mpbg.active) {
        mpbg.met_eq.m = m;
        mpbg.met_eq.xmin[0] = sz(m).x1min; mpbg.met_eq.xmin[1] = sz(m).x2min;
        mpbg.met_eq.xmin[2] = sz(m).x3min;
        mpbg.met_eq.idx[0] = 1.0/sz(m).dx1; mpbg.met_eq.idx[1] = 1.0/sz(m).dx2;
        mpbg.met_eq.idx[2] = 1.0/sz(m).dx3;
        mpbg.em_eq.m = m;
        mpbg.em_eq.xmin[0] = sz(m).x1min; mpbg.em_eq.xmin[1] = sz(m).x2min;
        mpbg.em_eq.xmin[2] = sz(m).x3min;
        mpbg.em_eq.idx[0] = 1.0/sz(m).dx1; mpbg.em_eq.idx[1] = 1.0/sz(m).dx2;
        mpbg.em_eq.idx[2] = 1.0/sz(m).dx3;
      }

      if (launch) {
        nrpic::AdmPoint ap;
        met.EvalAt(0.0, x, ap);
        Real k[3] = {0.0, 0.0, 0.0};
        Real c2 = 0.0;
        for (int a = 0; a < 3; ++a) {
          for (int b = 0; b < 3; ++b) {
            k[a] += ap.g[a][b]*u[b];
            c2 += ap.g[a][b]*u[a]*u[b];
          }
        }
        const Real ic = 1.0/sqrt(c2);
        u[0] = k[0]*ic; u[1] = k[1]*ic; u[2] = k[2]*ic;
      }
      bool frozen = false;
      if (alpha_exc > 0.0 || freeze_alpha > 0.0 || freeze_chi > 0.0) {
        nrpic::AdmPoint ap;
        met.EvalAt(0.0, x, ap);
        if (alpha_exc > 0.0 && qp == 0.0 && ap.alp < alpha_exc) {
          excise = true;
        } else if (freeze_alpha > 0.0 || freeze_chi > 0.0) {
          const Real det_g = adm::SpatialDet(ap.g[0][0], ap.g[0][1], ap.g[0][2],
                                             ap.g[1][1], ap.g[1][2], ap.g[2][2]);
          const Real chi_p = (det_g > 0.0) ? pow(det_g, -1.0 / 3.0) : 0.0;
          if ((freeze_alpha > 0.0 && ap.alp < freeze_alpha) ||
              (freeze_chi > 0.0 && chi_p < freeze_chi)) {
            frozen = true;
          }
        }
      }
      for (int n = 0; n < nah; ++n) {
        const Real d2 = SQR(x[0] - ahc[n][0]) + SQR(x[1] - ahc[n][1])
                        + SQR(x[2] - ahc[n][2]);
        if (d2 < ahr2[n]) {
          if (!excise) { code = -3; }
          excise = true;
        }
      }
      if (!excise && !frozen) {
        if (use_gl4) {
          it = nrpic::PushGL4Emv(met, emf, mpbg, dt, tol, maxit, max_sub,
                                 x, u, eps, qm, dtau);
        } else {
          it = nrpic::PushMidpointEmv(met, emf, mpbg, dt, tol, maxit, max_sub,
                                      x, u, eps, qm, dtau);
        }
      } else if (!excise && frozen) {
        lfrz += 1;
      }
    } else if (msrc == NrpicMetric::kerr_schild) {
      nrpic::EmvAnalyticMetricAdapter<nrpic::KerrSchildCart> met{{bh_mass, bh_spin}};
      nrpic::EmvZeroField emf;
      nrpic::EmvMpNone mpbg;
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap; met.EvalAt(0.0, x, ap); excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = use_gl4 ? nrpic::PushGL4Emv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau)
                     : nrpic::PushMidpointEmv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau);
      }
    } else if (msrc == NrpicMetric::kerr_schild_sph) {
      nrpic::EmvAnalyticMetricAdapter<nrpic::KerrSchildSph> met{{bh_mass, bh_spin}};
      nrpic::EmvZeroField emf;
      nrpic::EmvMpNone mpbg;
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap; met.EvalAt(0.0, x, ap); excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = use_gl4 ? nrpic::PushGL4Emv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau)
                     : nrpic::PushMidpointEmv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau);
      }
    } else if (msrc == NrpicMetric::boyer_lindquist) {
      nrpic::EmvAnalyticMetricAdapter<nrpic::BoyerLindquist> met{{bh_mass, bh_spin}};
      nrpic::EmvZeroField emf;
      nrpic::EmvMpNone mpbg;
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap; met.EvalAt(0.0, x, ap); excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = use_gl4 ? nrpic::PushGL4Emv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau)
                     : nrpic::PushMidpointEmv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau);
      }
    } else {
      nrpic::EmvAnalyticMetricAdapter<nrpic::LatticeMetric<nrpic::KerrSchildCart>> met{
          {{bh_mass, bh_spin}, {0.0, 0.0, 0.0}, {lat_dx, lat_dx, lat_dx}}};
      nrpic::EmvZeroField emf;
      nrpic::EmvMpNone mpbg;
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap; met.EvalAt(0.0, x, ap); excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = use_gl4 ? nrpic::PushGL4Emv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau)
                     : nrpic::PushMidpointEmv(met, emf, mpbg, dt, tol, maxit, max_sub, x, u, eps, 0.0, dtau);
      }
    }

    if (it < 0) {
      lnun += 1;
      it = -it;
    }
    lmxit = (it > lmxit) ? it : lmxit;

    const Real chk = x[0] + x[1] + x[2] + u[0] + u[1] + u[2];
    if (!Kokkos::isfinite(chk)) {
      if (!excise) { code = -4; }
      excise = true;
    }
    if (excise) {
      if (update_state_diag) { pi(PGID, p) = code; }
    } else {
      pr(IPX, p) = x[0]; pr(IPY, p) = x[1]; pr(IPZ, p) = x[2];
      pr(IPVX, p) = u[0]; pr(IPVY, p) = u[1]; pr(IPVZ, p) = u[2];
      if (update_state_diag) { pr(IPTAU, p) += dtau; }
      if (record_esirkepov) {
        seg_x0(0, p) = x0[0]; seg_x0(1, p) = x0[1]; seg_x0(2, p) = x0[2];
        seg_x1(0, p) = x[0];  seg_x1(1, p) = x[1];  seg_x1(2, p) = x[2];
        seg_q(p) = (eps > 0.5) ? qp : 0.0;
        seg_gid(p) = pi(PGID, p);
      }
    }
  }, Kokkos::Sum<int>(nun), Kokkos::Max<int>(mxit), Kokkos::Sum<int>(nfrz));

  if (update_state_diag) {
    push_unconverged = nun;
    push_maxit = mxit;
    Real fz = static_cast<Real>(nfrz);
    nrpic::MpiSum({&fz});
    emv_nfrozen = static_cast<long>(fz + 0.5);
  }

  if (record_esirkepov) {
    NrpicEmvComputeEsirkepov(dt);
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvComputeEsirkepov
//! \brief Evaluates exact cell-split ray-integral Esirkepov face currents along all
//! unwrapped segments x0 -> x1_unwrapped over dt, and measures the exact discrete
//! continuity residual max |(rho1 - rho0)/dt + div_face(jface)| across all active cells.

void Particles::NrpicEmvComputeEsirkepov(Real dt) {
  if (!emv.on || !emv.deposit_current || pmy_pack->pmaxwell == nullptr || dt <= 0.0) {
    emv_esirkepov_ready = false;
    return;
  }
  NrpicEmvEnsureBuffers();

  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto jface = *emv_jface;
  auto rho0 = emv_rho0;
  auto rho1 = emv_rho1;

  Kokkos::deep_copy(DevExeSpace(), jface.x1f, 0.0);
  Kokkos::deep_copy(DevExeSpace(), jface.x2f, 0.0);
  Kokkos::deep_copy(DevExeSpace(), jface.x3f, 0.0);
  Kokkos::deep_copy(DevExeSpace(), rho0, 0.0);
  Kokkos::deep_copy(DevExeSpace(), rho1, 0.0);

  const int np = nprtcl_thispack;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto lev = pmy_pack->pmb->mb_lev.d_view;
  const int nmb = pmy_pack->nmb_thispack;
  const int gids = pmy_pack->gids;
  const int lcap_max = pm->root_level + nropt.deposit_max_level;
  const int max_coarsen = nropt.deposit_max_coarsen;

  nrpic::EsirkepovGeometry eg;
  eg.is = indcs.is; eg.js = indcs.js; eg.ks = indcs.ks;
  eg.ie = indcs.ie; eg.je = indcs.je; eg.ke = indcs.ke;
  eg.gmin[0] = pm->mesh_size.x1min;
  eg.gmin[1] = pm->mesh_size.x2min;
  eg.gmin[2] = pm->mesh_size.x3min;
  for (int d = 0; d < 3; ++d) {
    eg.dmin[d] = nropt.dom_min[d];
    eg.dlen[d] = nropt.dom_len[d];
    eg.per[d]  = nropt.periodic[d];
  }

  auto seg_x0  = emv_seg_x0;
  auto seg_x1  = emv_seg_x1;
  auto seg_q   = emv_seg_q;
  auto seg_gid = emv_seg_gid;

  if (np > 0) {
    par_for("emv_esirkepov_ray", DevExeSpace(), 0, np - 1, KOKKOS_LAMBDA(const int p) {
      const int gid = seg_gid(p);
      if (gid < 0) return;
      const Real qp = seg_q(p);
      if (qp == 0.0) return;
      const int mo = gid - gids;
      if (mo < 0 || mo >= nmb) return;

      const Real x0[3] = {seg_x0(0, p), seg_x0(1, p), seg_x0(2, p)};
      const Real x1[3] = {seg_x1(0, p), seg_x1(1, p), seg_x1(2, p)};

      // Choose a single consistent deposition level ldep for x0, x1, and the ray
      const int lev0 = lev(mo);
      Real h[3] = {sz(mo).dx1, sz(mo).dx2, sz(mo).dx3};
      int lcap = lcap_max;
      if (lcap < lev0 - max_coarsen) { lcap = lev0 - max_coarsen; }
      int ldep = lev0;
      if (lev0 > lcap) {
        const Real fac = static_cast<Real>(1 << (lev0 - lcap));
        h[0] *= fac; h[1] *= fac; h[2] *= fac;
        ldep = lcap;
      } else {
        int lmax = lev0;
        for (int end = 0; end < 2; ++end) {
          const Real *xe = (end == 0) ? x0 : x1;
          Real xb0[3];
          for (int d = 0; d < 3; ++d) {
            const Real xi = (xe[d] - eg.gmin[d])/h[d] - 0.5;
            xb0[d] = eg.gmin[d] + (floor(xi) + 0.5)*h[d];
          }
          for (int c = 0; c < 8; ++c) {
            const Real xf = nrpic::WrapCoord(xb0[0] + ((c & 1) ? h[0] : 0.0),
                                             eg.dmin[0], eg.dlen[0], eg.per[0]);
            const Real yf = nrpic::WrapCoord(xb0[1] + ((c & 2) ? h[1] : 0.0),
                                             eg.dmin[1], eg.dlen[1], eg.per[1]);
            const Real zf = nrpic::WrapCoord(xb0[2] + ((c & 4) ? h[2] : 0.0),
                                             eg.dmin[2], eg.dlen[2], eg.per[2]);
            const int mb = nrpic::FindBlock(sz, nmb, mo, xf, yf, zf);
            if (mb >= 0 && lev(mb) > lmax) { lmax = lev(mb); }
          }
        }
        {
          const Real xm = nrpic::WrapCoord(0.5*(x0[0] + x1[0]), eg.dmin[0], eg.dlen[0], eg.per[0]);
          const Real ym = nrpic::WrapCoord(0.5*(x0[1] + x1[1]), eg.dmin[1], eg.dlen[1], eg.per[1]);
          const Real zm = nrpic::WrapCoord(0.5*(x0[2] + x1[2]), eg.dmin[2], eg.dlen[2], eg.per[2]);
          const int mb = nrpic::FindBlock(sz, nmb, mo, xm, ym, zm);
          if (mb >= 0 && lev(mb) > lmax) { lmax = lev(mb); }
        }
        lmax = (lmax > lcap) ? lcap : lmax;
        if (lmax > lev0) {
          const Real fac = 1.0 / static_cast<Real>(1 << (lmax - lev0));
          h[0] *= fac; h[1] *= fac; h[2] *= fac;
        }
        ldep = lmax;
      }

      nrpic::EsirkepovAddChargeCIC(eg, sz, lev, nmb, mo, x0, h, ldep, qp, rho0);
      nrpic::EsirkepovAddChargeCIC(eg, sz, lev, nmb, mo, x1, h, ldep, qp, rho1);
      nrpic::EsirkepovRayDeposit(eg, sz, lev, nmb, mo, x0, x1, h, ldep, qp, dt, jface);
    });
  }

  // Evaluate exact discrete continuity residual max |(rho1 - rho0)/dt + div_face(jface)|
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int ncell = nmb*n3*n2*n1;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  Real max_res = 0.0;
  Kokkos::parallel_reduce("emv_esirkepov_cont", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
  KOKKOS_LAMBDA(const int idx, Real &lmax) {
    const int m = idx/(n3*n2*n1);
    int rem = idx - m*(n3*n2*n1);
    const int k = ks + rem/(n2*n1);
    rem -= (k - ks)*(n2*n1);
    const int j = js + rem/n1;
    const int i = is + rem - (j - js)*n1;
    const Real drho_dt = (rho1(m, k, j, i) - rho0(m, k, j, i)) / dt;
    const Real div_j =
        (jface.x1f(m, k, j, i + 1) - jface.x1f(m, k, j, i)) / sz(m).dx1
      + (jface.x2f(m, k, j + 1, i) - jface.x2f(m, k, j, i)) / sz(m).dx2
      + (jface.x3f(m, k + 1, j, i) - jface.x3f(m, k, j, i)) / sz(m).dx3;
    const Real res = fabs(drho_dt + div_j);
    if (res > lmax) lmax = res;
  }, Kokkos::Max<Real>(max_res));
  nrpic::MpiMax({&max_res});

  emv_last_cont_err = max_res;
  if (max_res > emv_max_cont_err) emv_max_cont_err = max_res;
  emv_esirkepov_ready = true;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvDepositInstantaneous
//! \brief Deposits instantaneous densitized charge rho_Q = sum q_p W / dV and coordinate
//! current calJ^i = sum q_p xdot_p^i W / dV into uj using B-spline clouds (CIC/TSC/PCS).

void Particles::NrpicEmvDepositInstantaneous(DvceArray5D<Real> &uj, bool force_cic) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  Kokkos::deep_copy(DevExeSpace(), uj, 0.0);

  const int np = nprtcl_thispack;
  if (np <= 0) return;

  auto pr = prtcl_rdata;
  auto pi = prtcl_idata;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto lev = pmy_pack->pmb->mb_lev.d_view;
  const int gids = pmy_pack->gids;
  const int nmb = pmy_pack->nmb_thispack;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const Real gmin[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min, pm->mesh_size.x3min};
  const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
  const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
  const bool per[3]  = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};
  const int nb = force_cic ? 2 : (nropt.deposit_shape + 1);
  const int lcap_max = pm->root_level + nropt.deposit_max_level;
  const int max_coarsen = nropt.deposit_max_coarsen;
  const bool zm_null = nropt.zero_mass_null;
  const Real freeze_alpha = emv.freeze_alpha;
  const Real freeze_chi = emv.freeze_chi;

  nrpic::EmvMeshMetric met_proto;
  met_proto.interp = emv.interp;
  met_proto.m1 = (emv.interp == nrpic::EmvInterp::bspline) ? met1s : met1;
  met_proto.m0 = met_proto.m1;
  met_proto.is_static = true;
  met_proto.ist[0] = is; met_proto.ist[1] = js; met_proto.ist[2] = ks;
  met_proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
  met_proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
  met_proto.ncell[2] = indcs.nx3 + 2*indcs.ng;

  const int irho = maxwell::Maxwell::I_EMJ_RHOQ;
  const int ijx  = maxwell::Maxwell::I_EMJ_JX;
  const int ijy  = maxwell::Maxwell::I_EMJ_JY;
  const int ijz  = maxwell::Maxwell::I_EMJ_JZ;

  par_for("emv_dep_inst", DevExeSpace(), 0, np - 1, KOKKOS_LAMBDA(const int p) {
    if (pi(PGID, p) < 0) return;
    const Real mp = pr(IPM, p);
    const Real qp = pr(IPQ, p);
    const Real eps = (mp > 0.0 || (mp == 0.0 && !zm_null)) ? 1.0 : 0.0;
    if (eps < 0.5 || qp == 0.0) return;

    const int mo = pi(PGID, p) - gids;
    if (mo < 0 || mo >= nmb) return;
    const Real xp[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
    const Real up[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};

    nrpic::EmvMeshMetric met = met_proto;
    met.m = mo;
    met.xmin[0] = sz(mo).x1min; met.xmin[1] = sz(mo).x2min; met.xmin[2] = sz(mo).x3min;
    met.idx[0] = 1.0/sz(mo).dx1; met.idx[1] = 1.0/sz(mo).dx2; met.idx[2] = 1.0/sz(mo).dx3;
    nrpic::AdmPoint ap;
    met.EvalAt(1.0, xp, ap);
    bool frozen = false;
    if (freeze_alpha > 0.0 && ap.alp < freeze_alpha) {
      frozen = true;
    } else if (freeze_chi > 0.0) {
      const Real det_g = adm::SpatialDet(ap.g[0][0], ap.g[0][1], ap.g[0][2],
                                         ap.g[1][1], ap.g[1][2], ap.g[2][2]);
      const Real chi_p = (det_g > 0.0) ? pow(det_g, -1.0 / 3.0) : 0.0;
      if (chi_p < freeze_chi) { frozen = true; }
    }
    Real gi[3][3], uup[3];
    nrpic::Inv3Sym(ap.g, gi);
    const Real W = nrpic::LorentzFactorEps(gi, up, 1.0, uup);
    const Real iW = 1.0 / fmax(W, 1.0e-300);
    const Real qsrc[4] = {
      qp,
      frozen ? static_cast<Real>(0.0) : qp*(ap.alp*uup[0]*iW - ap.beta[0]),
      frozen ? static_cast<Real>(0.0) : qp*(ap.alp*uup[1]*iW - ap.beta[1]),
      frozen ? static_cast<Real>(0.0) : qp*(ap.alp*uup[2]*iW - ap.beta[2])
    };

    // Deposition level ldep (matching NrpicDepositSources)
    const int lev0 = lev(mo);
    Real h[3] = {sz(mo).dx1, sz(mo).dx2, sz(mo).dx3};
    int lcap = lcap_max;
    if (lcap < lev0 - max_coarsen) { lcap = lev0 - max_coarsen; }
    int ldep = lev0;
    if (lev0 > lcap) {
      const Real fac = static_cast<Real>(1 << (lev0 - lcap));
      h[0] *= fac; h[1] *= fac; h[2] *= fac;
      ldep = lcap;
    } else {
      int lmax = lev0;
      Real xb0[3];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (xp[d] - gmin[d])/h[d] - 0.5;
        const Real fl = (nb == 3) ? (floor(xi + 0.5) - 1.0)
                                  : ((nb == 4) ? (floor(xi) - 1.0) : floor(xi));
        xb0[d] = gmin[d] + (fl + 0.5)*h[d];
      }
      for (int c = 0; c < nb*nb*nb; ++c) {
        const int c1 = c % nb, c2 = (c/nb) % nb, c3 = c/(nb*nb);
        const Real xf = nrpic::WrapCoord(xb0[0] + c1*h[0], dmin[0], dlen[0], per[0]);
        const Real yf = nrpic::WrapCoord(xb0[1] + c2*h[1], dmin[1], dlen[1], per[1]);
        const Real zf = nrpic::WrapCoord(xb0[2] + c3*h[2], dmin[2], dlen[2], per[2]);
        const int mb = nrpic::FindBlock(sz, nmb, mo, xf, yf, zf);
        if (mb >= 0 && lev(mb) > lmax) { lmax = lev(mb); }
      }
      lmax = (lmax > lcap) ? lcap : lmax;
      if (lmax > lev0) {
        const Real fac = 1.0 / static_cast<Real>(1 << (lmax - lev0));
        h[0] *= fac; h[1] *= fac; h[2] *= fac;
      }
      ldep = lmax;
    }

    Real xb[3], wt[3][4];
    nrpic::CloudWeights(nb, xp, gmin, h, xb, wt);
    int hb = mo;
    for (int c = 0; c < nb*nb*nb; ++c) {
      const int c1 = c % nb, c2 = (c/nb) % nb, c3 = c/(nb*nb);
      const Real w = wt[0][c1]*wt[1][c2]*wt[2][c3];
      if (w == 0.0) continue;
      const Real xf = nrpic::WrapCoord(xb[0] + c1*h[0], dmin[0], dlen[0], per[0]);
      const Real yf = nrpic::WrapCoord(xb[1] + c2*h[1], dmin[1], dlen[1], per[1]);
      const Real zf = nrpic::WrapCoord(xb[2] + c3*h[2], dmin[2], dlen[2], per[2]);
      const int mb = nrpic::FindBlock(sz, nmb, hb, xf, yf, zf);
      if (mb < 0) continue;
      hb = mb;
      const int kd = lev(mb) - ldep;
      if (kd <= 0) {
        int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
        int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
        int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
        i = (i < is) ? is : ((i > ie) ? ie : i);
        j = (j < js) ? js : ((j > je) ? je : j);
        k = (k < ks) ? ks : ((k > ke) ? ke : k);
        const Real wv = w/(sz(mb).dx1*sz(mb).dx2*sz(mb).dx3);
        Kokkos::atomic_add(&uj(mb, irho, k, j, i), wv*qsrc[0]);
        Kokkos::atomic_add(&uj(mb, ijx,  k, j, i), wv*qsrc[1]);
        Kokkos::atomic_add(&uj(mb, ijy,  k, j, i), wv*qsrc[2]);
        Kokkos::atomic_add(&uj(mb, ijz,  k, j, i), wv*qsrc[3]);
      } else {
        const int nsub = 1 << kd;
        const Real wv = w/(h[0]*h[1]*h[2]);
        const int i0 = is + static_cast<int>(
            floor((xf - 0.5*h[0] - sz(mb).x1min)/sz(mb).dx1 + 0.5));
        const int j0 = js + static_cast<int>(
            floor((yf - 0.5*h[1] - sz(mb).x2min)/sz(mb).dx2 + 0.5));
        const int k0 = ks + static_cast<int>(
            floor((zf - 0.5*h[2] - sz(mb).x3min)/sz(mb).dx3 + 0.5));
        for (int kk = 0; kk < nsub; ++kk) {
          const int k = k0 + kk;
          if (k < ks || k > ke) continue;
          for (int jj = 0; jj < nsub; ++jj) {
            const int j = j0 + jj;
            if (j < js || j > je) continue;
            for (int ii = 0; ii < nsub; ++ii) {
              const int i = i0 + ii;
              if (i < is || i > ie) continue;
              Kokkos::atomic_add(&uj(mb, irho, k, j, i), wv*qsrc[0]);
              Kokkos::atomic_add(&uj(mb, ijx,  k, j, i), wv*qsrc[1]);
              Kokkos::atomic_add(&uj(mb, ijy,  k, j, i), wv*qsrc[2]);
              Kokkos::atomic_add(&uj(mb, ijz,  k, j, i), wv*qsrc[3]);
            }
          }
        }
      }
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvFilterCurrent
//! \brief Optional binomial smoothing passes (1/4, 1/2, 1/4)^3 on densitized u_j
//! (only invoked when <particles> emv_nfilter_j > 0).

void Particles::NrpicEmvFilterCurrent(DvceArray5D<Real> &uj) {
  if (emv.nfilter_j <= 0 || pmy_pack->pmaxwell == nullptr) return;
  NrpicEmvEnsureBuffers();
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const int nv1 = maxwell::Maxwell::nemj - 1;
  auto wk = emv_jwork;
  const Real w0 = 0.5, w1 = 0.25;

  for (int pass = 0; pass < emv.nfilter_j; ++pass) {
    pmy_pack->pmaxwell->ExchangeCurrentGhosts();
    par_for("emv_filt_j", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      Real sum = 0.0;
      for (int c = -1; c <= 1; ++c) {
        const Real wc = (c == 0) ? w0 : w1;
        for (int b = -1; b <= 1; ++b) {
          const Real wb = (b == 0) ? w0 : w1;
          sum += wc*wb*(w1*uj(m, n, k+c, j+b, i-1) + w0*uj(m, n, k+c, j+b, i)
                        + w1*uj(m, n, k+c, j+b, i+1));
        }
      }
      wk(m, n, k, j, i) = sum;
    });
    par_for("emv_filt_j_cp", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      uj(m, n, k, j, i) = wk(m, n, k, j, i);
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvFinalizeCurrent
//! \brief Populates pmaxwell->u_j after NrpicPush/NrpicExcise in NrpicDeposit:
//!   - Esirkepov mode: writes exact rho_Q^{n+1} and face-averaged Esirkepov calJ^i
//!   - B-spline mode: writes instantaneous (rho_Q^{n+1}, calJ^i(t^{n+1}))
//! and updates charge/Gauss-law diagnostics.

void Particles::NrpicEmvFinalizeCurrent() {
  if (!emv.on) return;
  maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
  if (pmx == nullptr) return;

  if (emv.deposit_current) {
    auto &indcs = pmy_pack->pmesh->mb_indcs;
    const int is = indcs.is, js = indcs.js, ks = indcs.ks;
    const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
    const int nmb1 = pmy_pack->nmb_thispack - 1;

    if (emv.deposit == nrpic::EmvDeposit::esirkepov && emv_esirkepov_ready) {
      pmx->ZeroCurrent();
      auto uj = pmx->u_j;
      auto rho1 = emv_rho1;
      auto jface = *emv_jface;
      const int irho = maxwell::Maxwell::I_EMJ_RHOQ;
      const int ijx  = maxwell::Maxwell::I_EMJ_JX;
      const int ijy  = maxwell::Maxwell::I_EMJ_JY;
      const int ijz  = maxwell::Maxwell::I_EMJ_JZ;
      par_for("emv_esirkepov_to_uj", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        uj(m, irho, k, j, i) = rho1(m, k, j, i);
        uj(m, ijx,  k, j, i) = 0.5*(jface.x1f(m, k, j, i) + jface.x1f(m, k, j, i + 1));
        uj(m, ijy,  k, j, i) = 0.5*(jface.x2f(m, k, j, i) + jface.x2f(m, k, j + 1, i));
        uj(m, ijz,  k, j, i) = 0.5*(jface.x3f(m, k, j, i) + jface.x3f(m, k + 1, j, i));
      });
      emv_esirkepov_ready = false;
    } else {
      NrpicEmvDepositInstantaneous(pmx->u_j, false);
    }

    if (emv.nfilter_j > 0) {
      NrpicEmvFilterCurrent(pmx->u_j);
    }
  }

  NrpicEmvUpdateDiagnostics();
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicEmvStageDeposit
//! \brief Stage-accurate Lagrangian deposition in before_stagen when EMV is active,
//! ensuring both T^{kin}_{mu nu} (via u_tmunu_step) and (rho_Q, calJ^i) (via pmaxwell->u_j)
//! are synchronized at t^n + c_s dt on every RK stage before Maxwell::SetTmunu,
//! Maxwell::CalcRHS, and Z4c::CalcRHS execute.

TaskStatus Particles::NrpicEmvStageDeposit(Driver *pdriver, int stage) {
  const bool need_tm = (nropt.source_stage_lagrangian && nropt.deposit &&
                        !nropt.newton && nropt.metric == NrpicMetric::mesh &&
                        !metric_is_static && pmy_pack->ptmunu != nullptr);
  const bool need_em = (emv.on && emv.stage_deposit && emv.deposit_current &&
                        !nropt.newton && nropt.metric == NrpicMetric::mesh &&
                        pmy_pack->pmaxwell != nullptr);
  if (!need_tm && !need_em) {
    return TaskStatus::complete;
  }

  const Real cs = (pdriver != nullptr && stage >= 1 && stage <= 4)
                      ? pdriver->c_stage[stage - 1] : 0.0;
  const int np = nprtcl_thispack;
  const int np_global = nr_multirank ? pmy_pack->pmesh->nprtcl_total : np;
  if (np_global <= 0) {
    return TaskStatus::complete;
  }

  // Refresh met1 from current RK stage ADM metric (met0 holds t^n from NrpicSaveMetric).
  // Must run before cs <= 0.0 (stage 1) because NrpicSaveMetric swaps met0 <-> met1,
  // leaving met1 zero/stale on stage 1, and Z4c::ConvertZ4cToADM only updates padm->adm
  // on the final RK stage when pdyngr == nullptr.
  if (!metric_is_static) {
    if (pmy_pack->pz4c != nullptr) {
      pmy_pack->pz4c->Z4cToADM(pmy_pack);
    }
    NrpicFillMetric(met1);
    if (nropt.interp_bspline || emv.interp == nrpic::EmvInterp::bspline) {
      NrpicSharpenMetric(met1, met1s);
    }
  }

  // Stage 1 (c_s == 0): refresh instantaneous current at t^n if Esirkepov left a
  // half-step time-averaged current in u_j at the end of the previous cycle.
  if (cs <= 0.0) {
    if (need_em && emv.deposit == nrpic::EmvDeposit::esirkepov) {
      NrpicEmvDepositInstantaneous(pmy_pack->pmaxwell->u_j, true);
      if (emv.nfilter_j > 0) { NrpicEmvFilterCurrent(pmy_pack->pmaxwell->u_j); }
    }
    return TaskStatus::complete;
  }

  Mesh *pm = pmy_pack->pmesh;
  const Real dt_s = cs * pm->dt;
  if (dt_s <= 0.0) {
    return TaskStatus::complete;
  }

  // Save t^n particle state and deposit diagnostics
  const int nr = nrdata, ni = nidata;
  if (np > 0) {
    if (static_cast<int>(stage_rdata_save.extent(0)) != nrdata ||
        static_cast<int>(stage_rdata_save.extent(1)) < np) {
      Kokkos::realloc(stage_rdata_save, nrdata, np);
    }
    if (static_cast<int>(stage_idata_save.extent(0)) != nidata ||
        static_cast<int>(stage_idata_save.extent(1)) < np) {
      Kokkos::realloc(stage_idata_save, nidata, np);
    }
    auto pr = prtcl_rdata;
    auto pi = prtcl_idata;
    auto rs = stage_rdata_save;
    auto isav = stage_idata_save;
    par_for("emv_stage_save", DevExeSpace(), 0, np - 1,
    KOKKOS_LAMBDA(const int p) {
      for (int v = 0; v < nr; ++v) { rs(v, p) = pr(v, p); }
      for (int v = 0; v < ni; ++v) { isav(v, p) = pi(v, p); }
    });
  }
  const Real save_sum_mw = sum_mw;
  const Real save_dep[4] = {dep_sum[0], dep_sum[1], dep_sum[2], dep_sum[3]};
  const Real save_filt[4] = {dep_sum_filt[0], dep_sum_filt[1], dep_sum_filt[2], dep_sum_filt[3]};
  const bool save_epv = e_prev_valid;
  const long save_nbad = n_bad_det_total;
  const int  save_nrep = n_bad_det_reports;

  // Trial symplectic EMV push from t^n to t^n + c_s dt
  NrpicEmvPush(dt_s, false, true);
  NrpicAssignBlocks();

  // Deposit stage-accurate T^{kin}_{mu nu} into u_tmunu_step (densitized)
  if (need_tm) {
    NrpicDepositSources();
    NrpicFilterSources();
    if (!pmy_pack->ptmunu->step_density) {
      pmy_pack->ptmunu->AllocateStepSources();
      pmy_pack->ptmunu->lambda8pi = nropt.lambda/(8.0*M_PI);
    }
    auto &indcs = pm->mb_indcs;
    auto tm = pmy_pack->ptmunu->u_tmunu;
    auto ts = pmy_pack->ptmunu->u_tmunu_step;
    auto m1 = met1;
    const int is = indcs.is, js = indcs.js, ks = indcs.ks;
    const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
    const int nmb1 = pmy_pack->nmb_thispack - 1;
    const int nv1 = Tmunu::N_Tmunu - 1;
    par_for("emv_stage_tm", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                       m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                       m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
      ts(m, n, k, j, i) = (det > 0.0 && det < 1.0e300) ? tm(m, n, k, j, i)*sqrt(det) : 0.0;
    });
  }

  // Deposit stage-accurate instantaneous (rho_Q, calJ^i) into pmaxwell->u_j
  if (need_em) {
    const bool force_cic = (emv.deposit == nrpic::EmvDeposit::esirkepov);
    NrpicEmvDepositInstantaneous(pmy_pack->pmaxwell->u_j, force_cic);
    if (emv.nfilter_j > 0) {
      NrpicEmvFilterCurrent(pmy_pack->pmaxwell->u_j);
    }
  }

  // Restore exact t^n particle state and diagnostics
  if (nprtcl_thispack != np) {
    SetNumberOfParticles(np);
  }
  if (np > 0) {
    auto pr = prtcl_rdata;
    auto pi = prtcl_idata;
    auto rs = stage_rdata_save;
    auto isav = stage_idata_save;
    par_for("emv_stage_restore", DevExeSpace(), 0, np - 1,
    KOKKOS_LAMBDA(const int p) {
      for (int v = 0; v < nr; ++v) { pr(v, p) = rs(v, p); }
      for (int v = 0; v < ni; ++v) { pi(v, p) = isav(v, p); }
    });
  }
  if (nr_multirank) { NrpicMpiUpdateCounts(); }
  sum_mw = save_sum_mw;
  for (int n = 0; n < 4; ++n) {
    dep_sum[n] = save_dep[n];
    dep_sum_filt[n] = save_filt[n];
  }
  e_prev_valid = save_epv;
  n_bad_det_total = save_nbad;
  n_bad_det_reports = save_nrep;

  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvUpdateDiagnostics
//! \brief Updates total particle charge sum_q and physical curved-space Gauss-law
//! residual max |D_i E^i - 4 pi rho_q| = max |(d_i calE^i - 4 pi rho_Q)/sqrt(gamma)|.

void Particles::NrpicEmvUpdateDiagnostics() {
  if (!emv.on) return;
  const int np = nprtcl_thispack;
  Real sq = 0.0;
  if (np > 0) {
    auto pr = prtcl_rdata;
    auto pi = prtcl_idata;
    const bool zm_null = nropt.zero_mass_null;
    Kokkos::parallel_reduce("emv_sumq", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, Real &lq) {
      if (pi(PGID, p) < 0) return;
      const Real mp = pr(IPM, p);
      if (mp > 0.0 || (mp == 0.0 && !zm_null)) {
        lq += pr(IPQ, p);
      }
    }, Kokkos::Sum<Real>(sq));
  }
  nrpic::MpiSum({&sq});
  emv_sum_q = sq;

  maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
  if (pmx == nullptr || nropt.metric != NrpicMetric::mesh) return;

  pmx->ComputeDivergences();
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int ncell = nmb*n3*n2*n1;
  auto udiv = pmx->u_div;
  auto m1 = met1;
  const int idivE = maxwell::Maxwell::I_EMDIV_E;
  Real gmax = 0.0;
  Kokkos::parallel_reduce("emv_gauss_err", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
  KOKKOS_LAMBDA(const int idx, Real &lmax) {
    const int m = idx/(n3*n2*n1);
    int rem = idx - m*(n3*n2*n1);
    const int k = ks + rem/(n2*n1);
    rem -= (k - ks)*(n2*n1);
    const int j = js + rem/n1;
    const int i = is + rem - (j - js)*n1;
    const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                     m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                     m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
    if (det > 1.0e-300 && det < 1.0e300) {
      const Real val = fabs(udiv(m, idivE, k, j, i)) / sqrt(det);
      if (val > lmax) lmax = val;
    }
  }, Kokkos::Max<Real>(gmax));
  nrpic::MpiMax({&gmax});

  emv_last_gauss_err = gmax;
  if (gmax > emv_max_gauss_err) emv_max_gauss_err = gmax;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvWriteHistory
//! \brief Appends one record to <basename>.emv.hst (active only when emv.on && hist > 0).

void Particles::NrpicEmvWriteHistory(Real time, int ncycle, bool header) {
  if (!emv.on || emv.hist_dcycle <= 0) return;
  if (nr_multirank && global_variable::my_rank != 0) return;

  const int np_all = nr_multirank ? pmy_pack->pmesh->nprtcl_total : nprtcl_thispack;
  const std::string fname = nr_basename + ".emv.hst";
  std::FILE *fp = std::fopen(fname.c_str(), header ? "w" : "a");
  if (fp == nullptr) EmvFatal("cannot open " + fname);
  if (header) {
    std::fprintf(fp, "# NRPIC EMV history\n");
    std::fprintf(fp, "# [1]=time [2]=ncycle [3]=np [4]=sum_q [5]=cont_err_last "
                     "[6]=cont_err_max [7]=gauss_err_last [8]=gauss_err_max\n");
  }
  std::fprintf(fp, "%.15e %d %d %.15e %.15e %.15e %.15e %.15e\n",
               time, ncycle, np_all, emv_sum_q, emv_last_cont_err,
               emv_max_cont_err, emv_last_gauss_err, emv_max_gauss_err);
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvWriteRestart / NrpicEmvReadRestart
//! \brief Companion binary restart file (<fname>.emv) storing per-particle electric
//! charges IPQ and running EMV diagnostic maxima without altering NRPRST05 format.

void Particles::NrpicEmvWriteRestart(const std::string &fname) {
  if (!emv.on) return;
  if (!NrpicMpiGatherBegin()) return;
  std::FILE *fp = std::fopen(fname.c_str(), "wb");
  if (fp == nullptr) EmvFatal("cannot open " + fname);
  const char magic[9] = "NRPEMV01";
  const int np = nprtcl_thispack;
  const std::int64_t n64 = np;
  const double dstate[4] = {emv_last_cont_err, emv_max_cont_err,
                            emv_last_gauss_err, emv_max_gauss_err};
  std::fwrite(magic, 1, 8, fp);
  std::fwrite(&n64, sizeof(std::int64_t), 1, fp);
  std::fwrite(dstate, sizeof(double), 4, fp);
  if (np > 0) {
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
    std::vector<double> qbuf(static_cast<size_t>(np));
    for (int p = 0; p < np; ++p) { qbuf[p] = rh(IPQ, p); }
    std::fwrite(qbuf.data(), sizeof(double), qbuf.size(), fp);
  }
  std::fclose(fp);
  NrpicMpiGatherEnd();
}

void Particles::NrpicEmvReadRestart(const std::string &fname) {
  if (!emv.on) return;
  if (nr_multirank && global_variable::my_rank != 0) return;
  std::FILE *fp = std::fopen(fname.c_str(), "rb");
  if (fp == nullptr) return;  // allow restarting neutral dumps cleanly
  char magic[9] = {0};
  std::int64_t n64 = 0;
  double dstate[4] = {0.0, 0.0, 0.0, 0.0};
  if (std::fread(magic, 1, 8, fp) != 8 || std::strncmp(magic, "NRPEMV01", 8) != 0 ||
      std::fread(&n64, sizeof(std::int64_t), 1, fp) != 1 ||
      std::fread(dstate, sizeof(double), 4, fp) != 4) {
    std::fclose(fp);
    EmvFatal("bad header in EMV restart file " + fname);
  }
  const int np = static_cast<int>(n64);
  if (np == nprtcl_thispack && np > 0) {
    std::vector<double> qbuf(static_cast<size_t>(np));
    if (std::fread(qbuf.data(), sizeof(double), qbuf.size(), fp) != qbuf.size()) {
      std::fclose(fp);
      EmvFatal("truncated EMV restart file " + fname);
    }
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
    for (int p = 0; p < np; ++p) { rh(IPQ, p) = qbuf[p]; }
    Kokkos::deep_copy(prtcl_rdata, rh);
  }
  std::fclose(fp);
  emv_last_cont_err  = dstate[0];
  emv_max_cont_err   = dstate[1];
  emv_last_gauss_err = dstate[2];
  emv_max_gauss_err  = dstate[3];
}

} // namespace particles
