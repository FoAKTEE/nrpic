//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic.cpp
//! \brief Numerical-relativity particle-in-cell module: collisionless massive particles
//! that follow geodesics of the mesh (or of an analytic) metric and source the Z4c
//! spacetime evolution through their deposited stress-energy.
//!
//! One cycle from t^n to t^{n+1}:
//!   1. NrpicSaveMetric  keep alpha, beta^i, gamma_ij at t^n
//!   2. (Z4c)            advance the spacetime with the sources deposited at t^n
//!   3. NrpicPush        advance (x^i, u_i) with the metric at t^n and t^{n+1}
//!   4. NrpicExcise      remove particles below the lapse threshold or outside the mesh,
//!                       reassign the others to their MeshBlocks
//!   5. NrpicDeposit     deposit E, S_i, S_ij at t^{n+1}, filter, update constraints
//!   6. NrpicDiagnostics probe, history, trajectories, snapshots
//!
//! Deposition and ownership are resolved by a search over all MeshBlocks of the pack.
//! On more than one MPI rank the functions of nrpic_mpi.cpp take over where a particle
//! or its cloud leaves the MeshBlocks of the rank (hooks marked "several ranks").

#include <algorithm>
#include <cmath>
#include <cstring>
#include <iostream>
#include <limits>
#include <string>
#include <type_traits>
#include <utility>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "mesh/mesh_refinement.hpp"
#include "driver/driver.hpp"
#include "bvals/bvals.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "maxwell/maxwell.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_metrics.hpp"
#include "particles/nrpic_mesh.hpp"
#include "particles/nrpic_emv.hpp"
#include "particles/nrpic_cosmo_ext.hpp"
#include "particles/nrpic_mpi.hpp"
#include "particles/nrpic_vlasov.hpp"
#include "particles/vlasov/vlasov_math.hpp"
// last: this header defines the macro NDIM, which collides with a member of Tmunu
#include "z4c/fastflow.hpp"

namespace particles {

namespace {

nrpic::EmvInterp MapNrpicInterpToEmv(const nrpic::InterpMode mode) {
  switch (mode) {
    case nrpic::InterpMode::quintic:         return nrpic::EmvInterp::quintic;
    case nrpic::InterpMode::bspline:         return nrpic::EmvInterp::bspline;
    case nrpic::InterpMode::bspline_itd_tsc: return nrpic::EmvInterp::bspline_itd_tsc;
    case nrpic::InterpMode::bspline_itd_pcs: return nrpic::EmvInterp::bspline_itd_pcs;
    default:                                 return nrpic::EmvInterp::hermite;
  }
}

// Compile-time detection of @emv-core Z4c::u_punc regular-field-only KO hook (#74)
template <typename T, typename = void>
struct HasZ4cPunctureKO : std::false_type {};

template <typename T>
struct HasZ4cPunctureKO<
    T, std::void_t<decltype(std::declval<T *>()->use_punc_ko),
                   decltype(std::declval<T *>()->u_punc),
                   decltype(std::declval<T *>()->AllocatePunctureField()),
                   decltype(std::declval<T *>()->ZeroPunctureField())>>
    : std::true_type {};

template <typename Z4cT>
void FillZ4cPunctureFieldImpl(Z4cT *pz4c, MeshBlockPack *pmy_pack,
                              const nrpic::EmriPunctureData &punc) {
  if constexpr (HasZ4cPunctureKO<Z4cT>::value) {
    if (pz4c == nullptr) return;
    if (!pz4c->use_punc_ko) return;
    auto &indcs = pmy_pack->pmesh->mb_indcs;
    const int nmb = pmy_pack->nmb_thispack;
    const int n1 = indcs.nx1 + 2 * indcs.ng;
    const int n2 = indcs.nx2 + 2 * indcs.ng;
    const int n3 = indcs.nx3 + 2 * indcs.ng;
    if (pz4c->u_punc.extent_int(0) < nmb) {
      pz4c->AllocatePunctureField();
    }
    pz4c->ZeroPunctureField();
    if (!punc.active) return;

    auto upunc = pz4c->u_punc;
    auto sz = pmy_pack->pmb->mb_size.d_view;
    const int is = indcs.is, js = indcs.js, ks = indcs.ks;
    const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
    Real gbg_inv[3][3];
    const Real det_bg = nrpic::Inv3Sym(punc.g_dd, gbg_inv);
    const Real chi_bg = (det_bg > 1.0e-300) ? std::pow(det_bg, -1.0 / 3.0) : 1.0;

    par_for("nrpic_emri_upunc", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x[3] = {
        CellCenterX(i - is, nx1, sz(m).x1min, sz(m).x1max),
        CellCenterX(j - js, nx2, sz(m).x2min, sz(m).x2max),
        CellCenterX(k - ks, nx3, sz(m).x3min, sz(m).x3max)
      };
      Real hs[NRM_NVAR];
      punc.EvalSingular(x, hs);
      if (hs[NRM_ALP] == 0.0 && hs[NRM_GXX] == 0.0) return;

      // Map ADM metric perturbation (delta_alpha, delta_beta^i, delta_gamma_ij)
      // to Z4c singular profile (delta_chi, delta_gtilde_ij, delta_alpha, delta_beta^i)
      const Real dg[3][3] = {
        {hs[NRM_GXX], hs[NRM_GXY], hs[NRM_GXZ]},
        {hs[NRM_GXY], hs[NRM_GYY], hs[NRM_GYZ]},
        {hs[NRM_GXZ], hs[NRM_GYZ], hs[NRM_GZZ]}
      };
      Real tr_dg = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          tr_dg += gbg_inv[a][b] * dg[a][b];
        }
      }
      const Real dchi = -(1.0 / 3.0) * chi_bg * tr_dg;
      upunc(m, Z4cT::I_Z4C_CHI,   k, j, i) = dchi;
      upunc(m, Z4cT::I_Z4C_ALPHA, k, j, i) = hs[NRM_ALP];
      upunc(m, Z4cT::I_Z4C_BETAX, k, j, i) = hs[NRM_BX];
      upunc(m, Z4cT::I_Z4C_BETAY, k, j, i) = hs[NRM_BY];
      upunc(m, Z4cT::I_Z4C_BETAZ, k, j, i) = hs[NRM_BZ];
      upunc(m, Z4cT::I_Z4C_GXX,   k, j, i) = chi_bg * dg[0][0] + dchi * punc.g_dd[0][0];
      upunc(m, Z4cT::I_Z4C_GXY,   k, j, i) = chi_bg * dg[0][1] + dchi * punc.g_dd[0][1];
      upunc(m, Z4cT::I_Z4C_GXZ,   k, j, i) = chi_bg * dg[0][2] + dchi * punc.g_dd[0][2];
      upunc(m, Z4cT::I_Z4C_GYY,   k, j, i) = chi_bg * dg[1][1] + dchi * punc.g_dd[1][1];
      upunc(m, Z4cT::I_Z4C_GYZ,   k, j, i) = chi_bg * dg[1][2] + dchi * punc.g_dd[1][2];
      upunc(m, Z4cT::I_Z4C_GZZ,   k, j, i) = chi_bg * dg[2][2] + dchi * punc.g_dd[2][2];
    });
  } else {
    (void) pz4c;
    (void) pmy_pack;
    (void) punc;
  }
}

void BuildEmriPunctureData(MeshBlockPack *pmy_pack, const Particles *pp,
                           const DvceArray5D<Real> &met_ref,
                           nrpic::EmriPunctureData &punc) {
  punc = nrpic::EmriPunctureData{};
  if (!pp->nropt.emri_puncture || pp->nropt.metric != NrpicMetric::mesh) return;
  const int np = pp->nprtcl_thispack;
  const int ptag_sel = pp->nropt.emri_punc_tag;
  const int gids = pmy_pack->gids;
  const int nmb = pmy_pack->nmb_thispack;
  auto &indcs = pmy_pack->pmesh->mb_indcs;

  // Locate target secondary particle (MPI-safe: only the owning rank contributes nonzero)
  Real local_buf[18];
  for (int q = 0; q < 18; ++q) { local_buf[q] = 0.0; }
  if (np > 0) {
    auto pr = pp->prtcl_rdata;
    auto pi = pp->prtcl_idata;
    auto sz = pmy_pack->pmb->mb_size.d_view;
    nrpic::MeshMetric mproto;
    mproto.interp = pp->nropt.interp_mode;
    mproto.m0 = met_ref;
    mproto.m1 = met_ref;
    mproto.is_static = true;
    mproto.ist[0] = indcs.is; mproto.ist[1] = indcs.js; mproto.ist[2] = indcs.ks;
    mproto.ncell[0] = indcs.nx1 + 2 * indcs.ng;
    mproto.ncell[1] = indcs.nx2 + 2 * indcs.ng;
    mproto.ncell[2] = indcs.nx3 + 2 * indcs.ng;

    int found_idx = -1;
    Kokkos::parallel_reduce("nrpic_emri_find", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, int &lidx) {
      if (pi(PGID, p) < 0 || pr(IPM, p) <= 0.0) return;
      if (ptag_sel >= 0) {
        if (pi(PTAG, p) == ptag_sel && lidx < 0) { lidx = p; }
      } else {
        if (lidx < 0 || p < lidx) { lidx = p; }
      }
    }, Kokkos::Max<int>(found_idx));

    if (found_idx >= 0) {
      DvceArray1D<Real> dbuf("nrpic_emri_pbuf", 18);
      par_for("nrpic_emri_extract", DevExeSpace(), 0, 0, KOKKOS_LAMBDA(const int) {
        const int p = found_idx;
        const int m = pi(PGID, p) - gids;
        if (m < 0 || m >= nmb) return;
        const Real x[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
        const Real u[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};
        nrpic::MeshMetric met = mproto;
        met.m = m;
        met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
        met.idx[0] = 1.0 / sz(m).dx1; met.idx[1] = 1.0 / sz(m).dx2;
        met.idx[2] = 1.0 / sz(m).dx3;
        nrpic::AdmPoint ap;
        met(1, x, ap);
        Real gi[3][3], uup[3];
        nrpic::Inv3Sym(ap.g, gi);
        const Real W = nrpic::LorentzFactor(gi, u, uup);
        const Real iW = 1.0 / fmax(W, 1.0e-300);
        dbuf(0)  = 1.0;
        dbuf(1)  = x[0]; dbuf(2)  = x[1]; dbuf(3)  = x[2];
        dbuf(4)  = u[0]; dbuf(5)  = u[1]; dbuf(6)  = u[2];
        dbuf(7)  = pr(IPM, p);
        dbuf(8)  = ap.alp;
        dbuf(9)  = ap.alp * uup[0] * iW - ap.beta[0];
        dbuf(10) = ap.alp * uup[1] * iW - ap.beta[1];
        dbuf(11) = ap.alp * uup[2] * iW - ap.beta[2];
        dbuf(12) = ap.g[0][0]; dbuf(13) = ap.g[0][1]; dbuf(14) = ap.g[0][2];
        dbuf(15) = ap.g[1][1]; dbuf(16) = ap.g[1][2]; dbuf(17) = ap.g[2][2];
      });
      auto hbuf = Kokkos::create_mirror_view_and_copy(HostMemSpace(), dbuf);
      for (int q = 0; q < 18; ++q) { local_buf[q] = hbuf(q); }
    }
  }
  nrpic::MpiSumArray(local_buf, 18);
  if (local_buf[0] > 0.5) {
    const Real inv_c = 1.0 / local_buf[0];
    punc.active = true;
    punc.z[0] = local_buf[1] * inv_c;
    punc.z[1] = local_buf[2] * inv_c;
    punc.z[2] = local_buf[3] * inv_c;
    punc.u[0] = local_buf[4] * inv_c;
    punc.u[1] = local_buf[5] * inv_c;
    punc.u[2] = local_buf[6] * inv_c;
    punc.mass = local_buf[7] * inv_c;
    punc.alp_bg = local_buf[8] * inv_c;
    punc.v_coord[0] = local_buf[9]  * inv_c;
    punc.v_coord[1] = local_buf[10] * inv_c;
    punc.v_coord[2] = local_buf[11] * inv_c;
    punc.g_dd[0][0] = local_buf[12] * inv_c;
    punc.g_dd[0][1] = punc.g_dd[1][0] = local_buf[13] * inv_c;
    punc.g_dd[0][2] = punc.g_dd[2][0] = local_buf[14] * inv_c;
    punc.g_dd[1][1] = local_buf[15] * inv_c;
    punc.g_dd[1][2] = punc.g_dd[2][1] = local_buf[16] * inv_c;
    punc.g_dd[2][2] = local_buf[17] * inv_c;
    for (int i = 0; i < 3; ++i) {
      for (int j = 0; j < 3; ++j) {
        punc.M_dd[i][j] = punc.g_dd[i][j] + punc.u[i] * punc.u[j];
      }
    }
    punc.r_in   = pp->nropt.emri_r_in;
    punc.r_out  = pp->nropt.emri_r_out;
    punc.r_soft = pp->nropt.emri_r_soft;
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicInit
//! \brief reads the <particles> options of the nrpic module and allocates mesh arrays

void Particles::NrpicInit(ParameterInput *pin) {
  Mesh *pm = pmy_pack->pmesh;
  if (!(pm->three_d)) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "Particles of type nrpic require a 3D mesh" << std::endl;
    std::exit(EXIT_FAILURE);
  }

  std::string msrc = pin->GetOrAddString("particles", "metric", "mesh");
  if (msrc.compare("mesh") == 0) {
    nropt.metric = NrpicMetric::mesh;
  } else if (msrc.compare("kerr_schild") == 0) {
    nropt.metric = NrpicMetric::kerr_schild;
  } else if (msrc.compare("kerr_schild_sph") == 0) {
    nropt.metric = NrpicMetric::kerr_schild_sph;
  } else if (msrc.compare("boyer_lindquist") == 0) {
    nropt.metric = NrpicMetric::boyer_lindquist;
  } else if (msrc.compare("lattice") == 0) {
    nropt.metric = NrpicMetric::lattice;
  } else {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "<particles> metric = '" << msrc << "' not recognized" << std::endl;
    std::exit(EXIT_FAILURE);
  }
  std::string triad = pin->GetOrAddString("particles", "triad", "symmetric");
  if (triad.compare("symmetric") == 0) {
    nropt.triad = nrpic::kTriadSymmetric;
  } else if (triad.compare("cholesky") == 0) {
    nropt.triad = nrpic::kTriadCholesky;
  } else {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "<particles> triad = '" << triad << "' not recognized" << std::endl;
    std::exit(EXIT_FAILURE);
  }
  nropt.tol        = pin->GetOrAddReal("particles", "tolerance", 1.0e-7);
  nropt.maxit      = pin->GetOrAddInteger("particles", "max_iterations", 50);
  nropt.mass       = pin->GetOrAddReal("particles", "bh_mass", 1.0);
  nropt.spin       = pin->GetOrAddReal("particles", "bh_spin", 0.0);
  nropt.lattice_dx = pin->GetOrAddReal("particles", "lattice_dx", 0.025);
  nropt.nfilter    = pin->GetOrAddInteger("particles", "nfilter", 1);
  nropt.filter_compensate = pin->GetOrAddBoolean("particles", "filter_compensate", false);
  nropt.filter_comp_c     = pin->GetOrAddReal("particles", "filter_comp_c", -1.0);
  nropt.filter_densitized = pin->GetOrAddBoolean("particles", "filter_densitized", false);
  nropt.filter_bianchi_flux =
      pin->GetOrAddBoolean("particles", "filter_bianchi_flux", false);
  nropt.variational_pic =
      pin->GetOrAddBoolean("particles", "variational_pic", false);
  nropt.variational_sigma =
      pin->GetOrAddReal("particles", "variational_sigma", 0.0);
  nropt.variational_nrad =
      pin->GetOrAddInteger("particles", "variational_nrad", 10);
  if (nropt.variational_nrad < 2) { nropt.variational_nrad = 2; }
  if (nropt.variational_nrad > 16) { nropt.variational_nrad = 16; }
  // GPU-parallel variational adjoint B-spline ITD, Picard-GLRK, and C^4 EMRI puncture
  // options (only queried when present so neutral restart parameter dumps stay untouched)
  if (pin->DoesParameterExist("particles", "variational_itd")) {
    nropt.variational_itd = pin->GetBoolean("particles", "variational_itd");
  }
  if (pin->DoesParameterExist("particles", "picard_glrk")) {
    nropt.picard_glrk = pin->GetBoolean("particles", "picard_glrk");
  }
  if (pin->DoesParameterExist("particles", "picard_sweeps")) {
    nropt.picard_sweeps = std::max(1, std::min(8, pin->GetInteger("particles", "picard_sweeps")));
  }
  if (pin->DoesParameterExist("particles", "emri_puncture")) {
    nropt.emri_puncture = pin->GetBoolean("particles", "emri_puncture");
  }
  if (pin->DoesParameterExist("particles", "emri_r_in")) {
    nropt.emri_r_in = pin->GetReal("particles", "emri_r_in");
  }
  if (pin->DoesParameterExist("particles", "emri_r_out")) {
    nropt.emri_r_out = pin->GetReal("particles", "emri_r_out");
  }
  if (pin->DoesParameterExist("particles", "emri_r_soft")) {
    nropt.emri_r_soft = std::max(static_cast<Real>(1.0e-8),
                                 pin->GetReal("particles", "emri_r_soft"));
  }
  if (pin->DoesParameterExist("particles", "emri_effective_source")) {
    nropt.emri_effective_source = pin->GetBoolean("particles", "emri_effective_source");
  }
  if (pin->DoesParameterExist("particles", "emri_punc_tag")) {
    nropt.emri_punc_tag = pin->GetInteger("particles", "emri_punc_tag");
  }
  nropt.filter_metric_conservative =
      pin->GetOrAddBoolean("particles", "filter_metric_conservative", false);
  if (nropt.variational_pic && (pusher != ParticlesPusher::nrpic_newton)) {
    nropt.filter_densitized = true;
    nropt.filter_bianchi_flux = false;
    nropt.filter_metric_conservative = false;
  } else if (nropt.filter_bianchi_flux && (pusher != ParticlesPusher::nrpic_newton)) {
    nropt.filter_densitized = true;
    nropt.filter_metric_conservative = false;
  }
  nropt.filter_mcons_unsplit =
      pin->GetOrAddBoolean("particles", "filter_mcons_unsplit", false);
  nropt.filter_mcons_kappa =
      pin->GetOrAddReal("particles", "filter_mcons_kappa", -1.0);
  nropt.deposit_comp_c    = pin->GetOrAddReal("particles", "deposit_comp_c", 0.0);
  nropt.deposit_comp_limit = pin->GetOrAddReal("particles", "deposit_comp_limit", 0.0);
  nropt.deposit_comp_c2    = pin->GetOrAddReal("particles", "deposit_comp_c2", 0.0);
  nropt.deposit_max_level = pin->GetOrAddInteger("particles", "deposit_max_level", 31);
  if (nropt.deposit_max_level < 0) { nropt.deposit_max_level = 0; }
  if (nropt.deposit_max_level > 31 - pm->root_level) {
    nropt.deposit_max_level = 31 - pm->root_level;
  }
  nropt.deposit_adaptive  = pin->GetOrAddBoolean("particles", "deposit_adaptive", false);
  nropt.deposit_min_level = pin->GetOrAddInteger("particles", "deposit_min_level", 0);
  nropt.deposit_ppc       = pin->GetOrAddReal("particles", "deposit_ppc", 2.0);
  nropt.deposit_max_coarsen = pin->GetOrAddInteger("particles", "deposit_max_coarsen", 31);
  if (nropt.deposit_max_coarsen < 0) { nropt.deposit_max_coarsen = 0; }
  if (nropt.deposit_min_level < 0) { nropt.deposit_min_level = 0; }
  if (nropt.deposit_min_level > nropt.deposit_max_level) {
    nropt.deposit_min_level = nropt.deposit_max_level;
  }
  nropt.alpha_exc  = pin->GetOrAddReal("particles", "alpha_exc", -1.0);
  nropt.ah_exc_factor = pin->GetOrAddReal("particles", "ah_exc_factor", -1.0);
  nropt.hist_dcycle = pin->GetOrAddInteger("particles", "hist_dcycle", 1);
  nropt.traj_dcycle = pin->GetOrAddInteger("particles", "traj_dcycle", 0);
  nropt.cstat_dcycle = pin->GetOrAddInteger("particles", "cstat_dcycle", 0);
  nropt.cons_dcycle = pin->GetOrAddInteger("particles", "cons_dcycle", 0);
  nropt.line_dcycle = pin->GetOrAddInteger("particles", "line_dcycle", 0);
  // times at which the energy density on the (uniform) mesh is written: field_time1, ...
  nfield_times = 0;
  for (int n=1; n<=16; ++n) {
    const std::string key = "field_time" + std::to_string(n);
    if (!pin->DoesParameterExist("particles", key)) break;
    field_times[nfield_times++] = pin->GetReal("particles", key);
  }
  field_next = 0;
  nropt.traj_ntrack = pin->GetOrAddInteger("particles", "traj_ntrack", 0);
  nropt.snap_dt    = pin->GetOrAddReal("particles", "snap_dt", -1.0);
  nropt.curv_dt    = pin->GetOrAddReal("particles", "curv_dt", -1.0);
  nropt.curv_slice = pin->GetOrAddBoolean("particles", "curv_slice", false);
  nropt.curv_plane_y = pin->GetOrAddReal("particles", "curv_plane_y", 1.0e-6);
  nropt.probe[0]   = pin->GetOrAddReal("particles", "probe_x1", 0.0);
  nropt.probe[1]   = pin->GetOrAddReal("particles", "probe_x2", 0.0);
  nropt.probe[2]   = pin->GetOrAddReal("particles", "probe_x3", 0.0);
  nropt.nprobe     = pin->GetOrAddInteger("particles", "nprobe", 0);
  if (nropt.nprobe < 0) { nropt.nprobe = 0; }
  if (nropt.nprobe > 8) { nropt.nprobe = 8; }
  for (int n=0; n<8; ++n) {
    nropt.probes[n][0] = 0.0; nropt.probes[n][1] = 0.0; nropt.probes[n][2] = 0.0;
  }
  for (int n=0; n<nropt.nprobe; ++n) {
    const std::string pre = "probe" + std::to_string(n+1) + "_";
    nropt.probes[n][0] = pin->GetReal("particles", pre + "x1");
    nropt.probes[n][1] = pin->GetReal("particles", pre + "x2");
    nropt.probes[n][2] = pin->GetReal("particles", pre + "x3");
  }
  {
    // meaning of a particle without rest mass.  tracer: a test particle on a timelike
    // geodesic (what the tracer inputs of problems/ have always meant); null: a null
    // geodesic on the mesh metric, which releases core-v0.2 and core-v0.3 applied to
    // every m = 0 particle.  Light rays carry m = -t_e < 0 and are null in either case.
    // (not added to the input when absent: the parameter dump inside the restart files
    // of existing set-ups stays as it was)
    const std::string zm = pin->DoesParameterExist("particles", "zero_mass") ?
                           pin->GetString("particles", "zero_mass") : "tracer";
    if (zm != "tracer" && zm != "null") {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                << std::endl << "<particles> zero_mass must be tracer or null"
                << std::endl;
      std::exit(EXIT_FAILURE);
    }
    nropt.zero_mass_null = (zm == "null");
  }
  nropt.lambda     = pin->GetOrAddReal("particles", "lambda", 0.0);
  nropt.source_density = pin->GetOrAddBoolean("particles", "source_density", false);
  nropt.source_extrap  = pin->GetOrAddBoolean("particles", "source_extrap", false);
  nropt.source_stage_extrap = pin->GetOrAddBoolean("particles", "source_stage_extrap", false);
  nropt.source_stage_lagrangian =
      pin->GetOrAddBoolean("particles", "source_stage_lagrangian", false);
  if (nropt.source_stage_lagrangian && !nropt.newton) {
    nropt.source_density = true;
    nropt.source_extrap = false;
    nropt.source_stage_extrap = false;
  }
  nropt.matter_stride = pin->GetOrAddInteger("particles", "matter_stride", 1);
  if (nropt.matter_stride < 1) { nropt.matter_stride = 1; }
  {
    // shape of the particle cloud in the deposit, a B-spline of degree one, two or
    // three: cic (two cells per direction), tsc (three), pcs (four)
    const bool user_set_shape = pin->DoesParameterExist("particles", "deposit_shape");
    const std::string shp = pin->GetOrAddString(
        "particles", "deposit_shape",
        (nropt.variational_itd && !user_set_shape) ? "pcs" : "cic");
    if (shp.compare("cic") == 0) {
      nropt.deposit_shape = 1;
    } else if (shp.compare("tsc") == 0) {
      nropt.deposit_shape = 2;
    } else if (shp.compare("pcs") == 0) {
      nropt.deposit_shape = 3;
    } else {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                << std::endl << "<particles> deposit_shape = '" << shp
                << "' not recognized (cic, tsc or pcs)" << std::endl;
      std::exit(EXIT_FAILURE);
    }
  }
  // periodic directions of the mesh: particles and their clouds wrap around
  nropt.periodic[0] = (pm->mesh_bcs[BoundaryFace::inner_x1] == BoundaryFlag::periodic);
  nropt.periodic[1] = (pm->mesh_bcs[BoundaryFace::inner_x2] == BoundaryFlag::periodic);
  nropt.periodic[2] = (pm->mesh_bcs[BoundaryFace::inner_x3] == BoundaryFlag::periodic);
  nropt.dom_min[0] = pm->mesh_size.x1min;
  nropt.dom_min[1] = pm->mesh_size.x2min;
  nropt.dom_min[2] = pm->mesh_size.x3min;
  nropt.dom_len[0] = pm->mesh_size.x1max - pm->mesh_size.x1min;
  nropt.dom_len[1] = pm->mesh_size.x2max - pm->mesh_size.x2min;
  nropt.dom_len[2] = pm->mesh_size.x3max - pm->mesh_size.x3min;
  dtnew = pin->GetOrAddReal("particles", "dt",
                            static_cast<Real>(std::numeric_limits<float>::max()));
  dt_user = dtnew;
  nropt.dt_expansion = pin->GetOrAddReal("particles", "dt_expansion", 0.0);
  nropt.field_constraints = pin->GetOrAddBoolean("particles", "field_constraints", false);
  {
    const bool user_set_interp = pin->DoesParameterExist("particles", "interp");
    std::string itp = pin->GetOrAddString("particles", "interp", "hermite");
    if (nropt.variational_itd && !user_set_interp) {
      itp = (nropt.deposit_shape == 2) ? "bspline_itd_tsc" : "bspline_itd_pcs";
    }
    if (itp == "hermite") {
      nropt.interp_mode = nrpic::InterpMode::hermite;
    } else if (itp == "bspline") {
      nropt.interp_mode = nrpic::InterpMode::bspline;
    } else if (itp == "quintic") {
      nropt.interp_mode = nrpic::InterpMode::quintic;
    } else if (itp == "bspline_itd_tsc") {
      nropt.interp_mode = nrpic::InterpMode::bspline_itd_tsc;
    } else if (itp == "bspline_itd_pcs") {
      nropt.interp_mode = nrpic::InterpMode::bspline_itd_pcs;
    } else if (itp == "bspline_itd") {
      nropt.interp_mode = (nropt.deposit_shape == 2)
                              ? nrpic::InterpMode::bspline_itd_tsc
                              : nrpic::InterpMode::bspline_itd_pcs;
    } else {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
                << "<particles> interp must be hermite, bspline, quintic, bspline_itd, "
                   "bspline_itd_tsc, or bspline_itd_pcs" << std::endl;
      std::exit(EXIT_FAILURE);
    }
    // Unsharpened positive B-spline ITD (bspline_itd_tsc / bspline_itd_pcs) reads met0/met1
    // directly so R = P^T holds strictly without pre-sharpening negative lobes.
    nropt.interp_bspline = (itp == "bspline");
    if (nropt.interp_bspline && pm->mb_indcs.ng < 4) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
                << "<particles> interp = bspline needs four ghost cells" << std::endl;
      std::exit(EXIT_FAILURE);
    }
    if (nropt.interp_mode == nrpic::InterpMode::quintic && pm->mb_indcs.ng < 3) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
                << "<particles> interp = quintic needs at least three ghost cells" << std::endl;
      std::exit(EXIT_FAILURE);
    }
    if (nropt.variational_itd && (pusher != ParticlesPusher::nrpic_newton)) {
      if (!pin->DoesParameterExist("particles", "nfilter")) {
        nropt.nfilter = 0;
      }
      if (!nropt.source_stage_extrap) {
        nropt.source_density = true;
      }
      if (nropt.picard_glrk &&
          !pin->DoesParameterExist("particles", "source_stage_lagrangian")) {
        nropt.source_stage_lagrangian = true;
      }
    }
  }
  nr_basename = pin->GetString("job", "basename");
  nr_particle_file = pin->GetOrAddString("particles", "particle_file", "");
  {
    const int ninl = pin->GetOrAddInteger("particles", "nparticles", 0);
    nr_inline.clear();
    nr_inline_q.clear();
    nr_inline_has_q.clear();
    for (int n=0; n<ninl; ++n) {
      const std::string pre = "p" + std::to_string(n) + "_";
      nr_inline.push_back(pin->GetReal("particles", pre + "x1"));
      nr_inline.push_back(pin->GetReal("particles", pre + "x2"));
      nr_inline.push_back(pin->GetReal("particles", pre + "x3"));
      nr_inline.push_back(pin->GetReal("particles", pre + "u1"));
      nr_inline.push_back(pin->GetReal("particles", pre + "u2"));
      nr_inline.push_back(pin->GetReal("particles", pre + "u3"));
      nr_inline.push_back(pin->GetOrAddReal("particles", pre + "m", 0.0));
      if (pin->DoesParameterExist("particles", pre + "q")) {
        nr_inline_q.push_back(pin->GetReal("particles", pre + "q"));
        nr_inline_has_q.push_back(true);
      } else {
        nr_inline_q.push_back(0.0);
        nr_inline_has_q.push_back(false);
      }
    }
  }

  const bool mesh_metric = (nropt.metric == NrpicMetric::mesh);
  metric_is_static = (pmy_pack->pz4c == nullptr);
  // Newtonian mode (nrpic_newton.cpp): no spacetime, the mesh holds the potential
  nropt.newton = (pusher == ParticlesPusher::nrpic_newton);
  nropt.deposit = pin->GetOrAddBoolean("particles", "deposit",
                      (mesh_metric && (pmy_pack->pz4c != nullptr || nropt.newton)));
  if (mesh_metric && pmy_pack->padm == nullptr && !nropt.newton) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "<particles> metric = mesh requires a <z4c> or <adm> block" << std::endl;
    std::exit(EXIT_FAILURE);
  }
  if (nropt.deposit && !mesh_metric) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "<particles> deposit = true requires metric = mesh" << std::endl;
    std::exit(EXIT_FAILURE);
  }

  auto &indcs = pm->mb_indcs;
  int nmb = std::max((pmy_pack->nmb_thispack), (pm->nmb_maxperrank));
  int ncells1 = indcs.nx1 + 2*(indcs.ng);
  int ncells2 = indcs.nx2 + 2*(indcs.ng);
  int ncells3 = indcs.nx3 + 2*(indcs.ng);
  if (mesh_metric) {
    if (indcs.ng < 2) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                << std::endl << "nrpic mesh metric needs at least 2 ghost cells"
                << std::endl;
      std::exit(EXIT_FAILURE);
    }
    Kokkos::realloc(met1, nmb, NRM_NVAR, ncells3, ncells2, ncells1);
    if (!metric_is_static) {
      Kokkos::realloc(met0, nmb, NRM_NVAR, ncells3, ncells2, ncells1);
      if (nropt.picard_glrk || nropt.variational_itd) {
        Kokkos::realloc(met_prev, nmb, NRM_NVAR, ncells3, ncells2, ncells1);
      }
    }
    if (nropt.interp_bspline) {
      Kokkos::realloc(met1s, nmb, NRM_NVAR, ncells3, ncells2, ncells1);
      Kokkos::realloc(met_work, nmb, NRM_NVAR, ncells3, ncells2, ncells1);
      if (!metric_is_static) {
        Kokkos::realloc(met0s, nmb, NRM_NVAR, ncells3, ncells2, ncells1);
        if (nropt.picard_glrk || nropt.variational_itd) {
          Kokkos::realloc(met_prevs, nmb, NRM_NVAR, ncells3, ncells2, ncells1);
        }
      }
    }
  }
  if (nropt.deposit) {
    Kokkos::realloc(tm_work, nmb, Tmunu::N_Tmunu, ncells3, ncells2, ncells1);
    if (nropt.deposit_adaptive) {
      Kokkos::realloc(e_prev, nmb, indcs.nx3, indcs.nx2, indcs.nx1);
    }
    if (pm->multilevel) {
      int nccells1 = indcs.cnx1 + 2*(indcs.ng);
      int nccells2 = indcs.cnx2 + 2*(indcs.ng);
      int nccells3 = indcs.cnx3 + 2*(indcs.ng);
      Kokkos::realloc(coarse_tm, nmb, Tmunu::N_Tmunu, nccells3, nccells2, nccells1);
    }
    if (nropt.filter_metric_conservative) {
      Kokkos::realloc(sg_work, nmb, ncells3, ncells2, ncells1);
      Kokkos::realloc(bflx_x1, nmb, Tmunu::N_Tmunu, 2, indcs.nx3, indcs.nx2);
      Kokkos::realloc(bflx_x2, nmb, Tmunu::N_Tmunu, 2, indcs.nx3, indcs.nx1);
      Kokkos::realloc(bflx_x3, nmb, Tmunu::N_Tmunu, 2, indcs.nx2, indcs.nx1);
      Kokkos::deep_copy(DevExeSpace(), bflx_x1, 0.0);
      Kokkos::deep_copy(DevExeSpace(), bflx_x2, 0.0);
      Kokkos::deep_copy(DevExeSpace(), bflx_x3, 0.0);
    }
    pbval_tm = new MeshBoundaryValuesCC(pmy_pack, pin, false);
    pbval_tm->InitializeBuffers(Tmunu::N_Tmunu);
  }
  thread_dep.Init(pin);     // deposit target of a threaded build (deposit_threads)
  // refined meshes in periodic runs: shape of coarse clouds on fine cells, region norms
  if (pin->DoesParameterExist("particles", "deposit_fine_shape")) {
    nropt.deposit_fine = pin->GetBoolean("particles", "deposit_fine_shape");
  }
  NrpicRegionInit(pin);
  NrpicKickInit(pin);       // test kick with reproducible random numbers
  NrpicCollideInit(pin);    // Monte Carlo collisions
  NrpicAccInit(pin);        // accretion diagnostics
  NrpicPerturbInit(pin);    // radial force during an interval (nrpic_perturb.cpp)
  if (nropt.newton) { NrpicNewtonInit(pin); }
  NrpicIdSolveInit(pin);    // initial-data solver
  NrpicXctsInit(pin);       // SpECTRE-style XCTS initial-data solver
  if (pusher == ParticlesPusher::nrpic_vlasov) { NrpicVlasovInit(pin); }
  NrpicEmvInit(pin);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::SetNumberOfParticles
//! \brief (re)allocates the particle arrays for n particles; existing data are discarded

void Particles::SetNumberOfParticles(int n) {
  Mesh *pm = pmy_pack->pmesh;
  Kokkos::realloc(prtcl_rdata, nrdata, n);
  Kokkos::realloc(prtcl_idata, nidata, n);
  nprtcl_thispack = n;
  pm->nprtcl_thisrank = n;
  pm->nprtcl_eachrank[global_variable::my_rank] = n;
  pm->nprtcl_total = n;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicFillMetric
//! \brief copies alpha, beta^i and gamma_ij from the ADM variables (all cells, including
//! ghost cells) into the array read by the pushers

void Particles::NrpicFillMetric(DvceArray5D<Real> &met) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  int n1 = indcs.nx1 + 2*(indcs.ng);
  int n2 = indcs.nx2 + 2*(indcs.ng);
  int n3 = indcs.nx3 + 2*(indcs.ng);
  int nmb1 = pmy_pack->nmb_thispack - 1;
  auto &adm = pmy_pack->padm->adm;
  auto met_ = met;
  par_for("nrpic_fillmet", DevExeSpace(), 0, nmb1, 0, n3-1, 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    met_(m,NRM_ALP,k,j,i) = adm.alpha(m,k,j,i);
    met_(m,NRM_BX,k,j,i)  = adm.beta_u(m,0,k,j,i);
    met_(m,NRM_BY,k,j,i)  = adm.beta_u(m,1,k,j,i);
    met_(m,NRM_BZ,k,j,i)  = adm.beta_u(m,2,k,j,i);
    met_(m,NRM_GXX,k,j,i) = adm.g_dd(m,0,0,k,j,i);
    met_(m,NRM_GXY,k,j,i) = adm.g_dd(m,0,1,k,j,i);
    met_(m,NRM_GXZ,k,j,i) = adm.g_dd(m,0,2,k,j,i);
    met_(m,NRM_GYY,k,j,i) = adm.g_dd(m,1,1,k,j,i);
    met_(m,NRM_GYZ,k,j,i) = adm.g_dd(m,1,2,k,j,i);
    met_(m,NRM_GZZ,k,j,i) = adm.g_dd(m,2,2,k,j,i);
  });
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicSharpenMetric
//! \brief nodal coefficients of the cubic spline through the metric at the cell centres
//! (<particles> interp = bspline).  The cubic B-spline sampled at the nodes has the
//! weights (1/6, 2/3, 1/6), response 1 - (2/3) s with s = sin^2(k dx/2); its inverse
//! 1 + (2/3) s + (4/9) s^2 + ... is applied to second order in s, one direction after
//! the other: 1 - d2/6 + d4/36 with the second and fourth differences, i.e. the weights
//! (1/36, -5/18, 3/2, -5/18, 1/36).  The spline then passes through the nodal values up
//! to (8/27) s^3 (3e-4 of a wave ten cells long).  Cells within two of the edge of the
//! allocated array keep their value in that direction; the pusher does not read them
//! for particles inside the active region (four ghost cells).

void Particles::NrpicSharpenMetric(DvceArray5D<Real> &met, DvceArray5D<Real> &mets) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int n1 = indcs.nx1 + 2*(indcs.ng);
  const int n2 = indcs.nx2 + 2*(indcs.ng);
  const int n3 = indcs.nx3 + 2*(indcs.ng);
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const Real w0 = 1.5, w1 = -5.0/18.0, w2 = 1.0/36.0;
  for (int dir=0; dir<3; ++dir) {
    // x: met -> mets, y: mets -> work, z: work -> mets
    auto in = (dir == 0) ? met : ((dir == 1) ? mets : met_work);
    auto out = (dir == 1) ? met_work : mets;
    const int di = (dir == 0) ? 1 : 0, dj = (dir == 1) ? 1 : 0, dk = (dir == 2) ? 1 : 0;
    const int nd = (dir == 0) ? n1 : ((dir == 1) ? n2 : n3);
    par_for("nrpic_sharpen", DevExeSpace(), 0, nmb1, 0, NRM_NVAR-1, 0, n3-1, 0, n2-1,
            0, n1-1,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      const int id = (dir == 0) ? i : ((dir == 1) ? j : k);
      if (id < 2 || id > nd-3) {
        out(m,n,k,j,i) = in(m,n,k,j,i);
      } else {
        out(m,n,k,j,i) = w0*in(m,n,k,j,i)
                       + w1*(in(m,n,k+dk,j+dj,i+di) + in(m,n,k-dk,j-dj,i-di))
                       + w2*(in(m,n,k+2*dk,j+2*dj,i+2*di) + in(m,n,k-2*dk,j-2*dj,i-2*di));
      }
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicResetMatterCycleState / NrpicBeginCycleMetricState / NrpicAdvanceMatterCycle
//! \brief multi-rate matter subcycling state control (Iteration 5b)

void Particles::NrpicResetMatterCycleState() {
  matter_substep = 0;
  matter_dt_accum = 0.0;
  matter_step_dt = 0.0;
  matter_step_active = true;
  if (pmy_pack != nullptr && pmy_pack->pmesh != nullptr) {
    matter_t_start = pmy_pack->pmesh->time;
  }
  if (pmy_pack != nullptr && pmy_pack->ptmunu != nullptr) {
    pmy_pack->ptmunu->stage_tau = 0.0;
    pmy_pack->ptmunu->stage_rate_mode =
        (nropt.matter_stride > 1 && !nropt.newton);
  }
}

bool Particles::NrpicBeginCycleMetricState() {
  if (nropt.matter_stride <= 1 || nropt.newton) {
    if (pmy_pack->ptmunu != nullptr) {
      pmy_pack->ptmunu->stage_tau = 0.0;
      pmy_pack->ptmunu->stage_rate_mode = false;
    }
    return true;
  }
  Mesh *pm = pmy_pack->pmesh;
  if (matter_substep == 0) {
    matter_t_start = pm->time;
    matter_dt_accum = 0.0;
    if (pmy_pack->ptmunu != nullptr) {
      pmy_pack->ptmunu->stage_tau = 0.0;
      pmy_pack->ptmunu->stage_rate_mode = true;
    }
    return true;
  }
  if (pmy_pack->ptmunu != nullptr) {
    pmy_pack->ptmunu->stage_tau = matter_dt_accum;
    pmy_pack->ptmunu->stage_rate_mode = true;
  }
  return false;
}

bool Particles::NrpicAdvanceMatterCycle(Driver *pdriver) {
  Mesh *pm = pmy_pack->pmesh;
  if (nropt.matter_stride <= 1 || nropt.newton) {
    matter_step_dt = pm->dt;
    matter_step_active = true;
    return true;
  }
  matter_dt_accum += pm->dt;
  matter_substep += 1;
  const Real tlim_eps = (pdriver != nullptr)
      ? 1.0e-13 * std::max(Real(1.0), pdriver->tlim) : 0.0;
  const bool last_t = (pdriver != nullptr) &&
      ((pm->time + pm->dt >= pdriver->tlim - tlim_eps) ||
       (pdriver->nlim >= 0 && pm->ncycle + 1 >= pdriver->nlim));
  const bool amr_due = pm->adaptive && (pm->pmr != nullptr) &&
      (pm->pmr->ncyc_check_amr > 0) &&
      (((pm->ncycle + 1) % pm->pmr->ncyc_check_amr) == 0);
  matter_step_active = (matter_substep >= nropt.matter_stride) || last_t || amr_due;
  if (matter_step_active) {
    matter_step_dt = matter_dt_accum;
    return true;
  }
  if (pmy_pack->ptmunu != nullptr) {
    pmy_pack->ptmunu->stage_tau = matter_dt_accum;
  }
  return false;
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicSaveMetric
//! \brief before the spacetime update, the metric of the previous cycle becomes the
//! old time level

TaskStatus Particles::NrpicSaveMetric(Driver *pdriver, int stage) {
  if (!NrpicBeginCycleMetricState()) return TaskStatus::complete;
  if (emv.on && emv_refresh_init_gauss) { NrpicEmvRefreshDecStartup(); }
  NrpicAccSaveCentre();     // accretion diagnostics: centre of the spheres at t^n
  if (nropt.metric == NrpicMetric::mesh && !metric_is_static) {
    if (met_prev.extent_int(0) > 0 && met_dt_prev > 0.0) {
      auto tmp = met_prev;
      met_prev = met0;
      met0 = met1;
      met1 = tmp;
      met_prev_valid = true;
      if (nropt.interp_bspline && met_prevs.extent_int(0) > 0) {
        auto tmps = met_prevs;
        met_prevs = met0s;
        met0s = met1s;
        met1s = tmps;
      }
    } else {
      std::swap(met0, met1);
      met_prev_valid = false;
      if (nropt.interp_bspline) { std::swap(met0s, met1s); }
    }
  }
  if (emv.on) { NrpicEmvSaveFields(); }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmriUpdatePunctureHook
//! \brief Updates Z4c regular-field-only Kreiss-Oliger puncture profile u_punc using
//! the current EMRI secondary particle state and C^4 factored Riemann-normal window.

void Particles::NrpicEmriUpdatePunctureHook() {
  if (!nropt.emri_puncture || nropt.metric != NrpicMetric::mesh) return;
  if (pmy_pack->pz4c == nullptr) return;
  nrpic::EmriPunctureData punc;
  BuildEmriPunctureData(pmy_pack, this, met1, punc);
  FillZ4cPunctureFieldImpl(pmy_pack->pz4c, pmy_pack, punc);
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicPush
//! \brief advances all particles from t^n to t^{n+1}

TaskStatus Particles::NrpicPush(Driver *pdriver, int stage) {
  if (!NrpicAdvanceMatterCycle(pdriver)) return TaskStatus::complete;
  NrpicAccBeforePush();     // accretion diagnostics: distances to the centre at t^n
  if (nropt.newton) {
    const TaskStatus ts = NrpicNewtonPush(pdriver, stage);
    NrpicAccAfterPush();
    return ts;
  }
  Mesh *pm = pmy_pack->pmesh;
  const bool mesh_metric = (nropt.metric == NrpicMetric::mesh);
  if (mesh_metric && !metric_is_static) {
    NrpicFillMetric(met1);
    if (nropt.interp_bspline) { NrpicSharpenMetric(met1, met1s); }
  }
  push_maxit = 0;
  push_unconverged = 0;
  const int np = nprtcl_thispack;
  if (emv.on && !nropt.newton && !nropt.variational_pic) {
    const Real dt = MatterStepDt();
    const Real tnow = MatterStepStartTime();
    if (emv_stage_pushed) {
      // Exact telescoping stage-ray Esirkepov already committed the symplectic push
      // (x^n, u^n) -> (x^{n+1}, u^{n+1}) on the final RK stage so x^{n+1} matches
      // J_face^{tot} bit-for-bit. Only finish post-push hooks here.
      emv_stage_pushed = false;
      push_maxit = emv_stage_maxit;
      push_unconverged = emv_stage_unconv;
      if (pert.on && np > 0) { NrpicPerturbKick(tnow + 0.5*dt, tnow + dt); }
      if (kick.on && np > 0) { NrpicTestKick(); }
      NrpicAccAfterPush();
      met_dt_prev = dt;
      if (nropt.emri_puncture) { NrpicEmriUpdatePunctureHook(); }
      return TaskStatus::complete;
    }
    if (pert.on && np > 0) { NrpicPerturbKick(tnow, tnow + 0.5*dt); }
    NrpicEmvPush(dt, true, false);
    if (pert.on && np > 0) { NrpicPerturbKick(tnow + 0.5*dt, tnow + dt); }
    if (kick.on && np > 0) { NrpicTestKick(); }
    NrpicAccAfterPush();
    met_dt_prev = dt;
    if (nropt.emri_puncture) { NrpicEmriUpdatePunctureHook(); }
    return TaskStatus::complete;
  }
  const Real dt = MatterStepDt();
  const Real tnow = MatterStepStartTime();

  // GPU-parallel Variational B-spline ITD / Picard-GLRK / EMRI C^4 puncture push path
  // Note: entered on ALL MPI ranks (even if local np == 0) so EMRI puncture collectives
  // in BuildEmriPunctureData and NrpicEmriUpdatePunctureHook stay deadlock/truncate-free
  // and update Z4c::u_punc across every rank's MeshBlocks.
  if (mesh_metric && !nropt.newton && !nropt.variational_pic &&
      (nropt.picard_glrk || nropt.variational_itd || nropt.emri_puncture)) {
    if (pert.on && np > 0) { NrpicPerturbKick(tnow, tnow + 0.5*dt); }
    auto &indcs = pm->mb_indcs;
    auto pr = prtcl_rdata;
    auto pi = prtcl_idata;
    auto sz = pmy_pack->pmb->mb_size.d_view;
    const int gids = pmy_pack->gids;
    const int nmb_pack = pmy_pack->nmb_thispack;
    const Real tol = nropt.tol;
    const int maxit = std::max(nropt.maxit, 60);
    const bool use_gl4 = (nropt.picard_glrk || emv.requested_gl4);
    const Real alpha_exc = nropt.alpha_exc;
    const bool zm_null = nropt.zero_mass_null;

    int nah = 0;
    Real ahc[4][3], ahr2[4];
    for (int n = 0; n < 4; ++n) {
      ahc[n][0] = ahc[n][1] = ahc[n][2] = 0.0;
      ahr2[n] = 0.0;
    }
    if (nropt.ah_exc_factor > 0.0 && pmy_pack->pz4c != nullptr) {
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

    nrpic::EmvMeshMetric mproto;
    mproto.interp = MapNrpicInterpToEmv(nropt.interp_mode);
    if (nropt.interp_bspline) {
      mproto.m1 = met1s;
      mproto.m0 = metric_is_static ? met1s : met0s;
      mproto.m_prev = (met_prev_valid && met_prevs.extent_int(0) > 0) ? met_prevs : mproto.m0;
    } else {
      mproto.m1 = met1;
      mproto.m0 = metric_is_static ? met1 : met0;
      mproto.m_prev = (met_prev_valid && met_prev.extent_int(0) > 0) ? met_prev : mproto.m0;
    }
    mproto.is_static = metric_is_static;
    mproto.has_prev = (!metric_is_static && met_prev_valid &&
                       (nropt.picard_glrk || nropt.variational_itd) &&
                       met_dt_prev > 0.0);
    mproto.dt_ratio = (met_dt_prev > 0.0) ? (dt / met_dt_prev) : 1.0;
    mproto.ist[0] = indcs.is; mproto.ist[1] = indcs.js; mproto.ist[2] = indcs.ks;
    mproto.ncell[0] = indcs.nx1 + 2*indcs.ng;
    mproto.ncell[1] = indcs.nx2 + 2*indcs.ng;
    mproto.ncell[2] = indcs.nx3 + 2*indcs.ng;

    nrpic::EmriPunctureData punc_data;
    if (nropt.emri_puncture) {
      BuildEmriPunctureData(pmy_pack, this, met0.extent_int(0) > 0 ? met0 : met1, punc_data);
    }
    const int punc_tag = nropt.emri_punc_tag;

    int nun = 0, mxit = 0;
    if (np > 0) {
      Kokkos::parallel_reduce("nrpic_var_itd_push", Kokkos::RangePolicy<DevExeSpace>(0, np),
      KOKKOS_LAMBDA(const int p, int &lnun, int &lmxit) {
        if (pi(PGID, p) < 0) return;
        Real x[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
        Real u[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};
        const Real mp = pr(IPM, p);
        const Real eps = (mp > 0.0 || (mp == 0.0 && !zm_null)) ? 1.0 : 0.0;
        if (mp < 0.0 && tnow + 0.5*dt < -mp) return;
        const bool launch = (mp < 0.0 && pr(IPTAU, p) == 0.0);
        const int m = pi(PGID, p) - gids;
        if (m < 0 || m >= nmb_pack) return;

        nrpic::EmvMeshMetric met = mproto;
        met.m = m;
        met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
        met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;
        if (punc_data.active && (punc_tag < 0 || pi(PTAG, p) == punc_tag)) {
          met.punc = punc_data;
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

        bool excise = false;
        int code = -2;
        if (alpha_exc > 0.0) {
          nrpic::AdmPoint ap;
          met.EvalAt(0.0, x, ap);
          excise = (ap.alp < alpha_exc);
        }
        for (int n = 0; n < nah; ++n) {
          const Real d2 = SQR(x[0] - ahc[n][0]) + SQR(x[1] - ahc[n][1])
                          + SQR(x[2] - ahc[n][2]);
          if (d2 < ahr2[n]) {
            if (!excise) { code = -3; }
            excise = true;
          }
        }

        Real dtau = 0.0;
        int it = 0;
        if (!excise) {
          nrpic::EmvZeroField zf;
          nrpic::EmvMpNone mpnone;
          if (use_gl4) {
            it = nrpic::PushGL4Emv(met, zf, mpnone, dt, tol, maxit, 1, x, u, eps, 0.0, dtau);
          } else {
            it = nrpic::PushMidpointEmv(met, zf, mpnone, dt, tol, maxit, 1, x, u, eps, 0.0, dtau);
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
          pi(PGID, p) = code;
        } else {
          pr(IPX, p) = x[0]; pr(IPY, p) = x[1]; pr(IPZ, p) = x[2];
          pr(IPVX, p) = u[0]; pr(IPVY, p) = u[1]; pr(IPVZ, p) = u[2];
          pr(IPTAU, p) += dtau;
        }
      }, Kokkos::Sum<int>(nun), Kokkos::Max<int>(mxit));
    }

    push_unconverged = nun;
    push_maxit = mxit;
    if (pert.on && np > 0) { NrpicPerturbKick(tnow + 0.5*dt, tnow + dt); }
    if (kick.on && np > 0) { NrpicTestKick(); }
    NrpicAccAfterPush();
    met_dt_prev = dt;
    if (nropt.emri_puncture) { NrpicEmriUpdatePunctureHook(); }
    return TaskStatus::complete;
  }

  if (np == 0) {
    met_dt_prev = dt;
    return TaskStatus::complete;
  }
  // perturbing force (nrpic_perturb.cpp): impulse of the first half of the step
  if (pert.on) { NrpicPerturbKick(tnow, tnow + 0.5*dt); }

  if (nropt.variational_pic && mesh_metric && !nropt.newton) {
    NrpicVariationalPush(dt, true);
    if (pert.on) { NrpicPerturbKick(tnow + 0.5*dt, tnow + dt); }
    if (kick.on) { NrpicTestKick(); }
    NrpicAccAfterPush();
    met_dt_prev = dt;
    return TaskStatus::complete;
  }

  auto &indcs = pm->mb_indcs;
  auto &pr = prtcl_rdata;
  auto &pi = prtcl_idata;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  const int gids = pmy_pack->gids;
  const Real tol = nropt.tol;
  const int maxit = nropt.maxit;
  const int triad = nropt.triad;
  const bool boris = (pusher == ParticlesPusher::nrpic_boris);
  const NrpicMetric msrc = nropt.metric;
  const Real bh_mass = nropt.mass, bh_spin = nropt.spin, lat_dx = nropt.lattice_dx;
  const Real alpha_exc = nropt.alpha_exc;
  const bool zm_null = nropt.zero_mass_null;

  // apparent-horizon excision: particles inside ah_exc_factor times the minimum
  // coordinate radius of a found horizon are removed
  int nah = 0;
  Real ahc[4][3], ahr2[4];
  for (int n=0; n<4; ++n) {
    ahc[n][0] = 0.0; ahc[n][1] = 0.0; ahc[n][2] = 0.0;
    ahr2[n] = 0.0;
  }
  if (mesh_metric && nropt.ah_exc_factor > 0.0 && pmy_pack->pz4c != nullptr) {
    for (auto &pah : pmy_pack->pz4c->pfastflow) {
      // rr_min is -1 until a search of this run has succeeded: after a restart the
      // flag ah_found is restored from the dump but the radius and centre are not, so
      // the rule waits for the first successful search
      // A surface more than four times its starting radius is not accepted as a
      // region to empty (a search that ends on a spurious surface must not remove
      // the matter of the cluster).
      if (pah->ah_found && nah < 4 && Kokkos::isfinite(pah->rr_min)
          && pah->rr_min > 0.0 && pah->rr_min < 4.0*pah->initial_radius) {
        ahc[nah][0] = pah->center[0];
        ahc[nah][1] = pah->center[1];
        ahc[nah][2] = pah->center[2];
        ahr2[nah] = SQR(nropt.ah_exc_factor*pah->rr_min);
        ++nah;
      }
    }
  }

  nrpic::MeshMetric proto;
  if (mesh_metric) {
    proto.interp = nropt.interp_mode;
    if (nropt.interp_bspline) {
      proto.m1 = met1s;
      proto.m0 = metric_is_static ? met1s : met0s;
    } else {
      proto.m1 = met1;
      proto.m0 = metric_is_static ? met1 : met0;
    }
    proto.is_static = metric_is_static;
    proto.ist[0] = indcs.is; proto.ist[1] = indcs.js; proto.ist[2] = indcs.ks;
    proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
    proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
    proto.ncell[2] = indcs.nx3 + 2*indcs.ng;
  }

  int nun = 0, mxit = 0;
  Kokkos::parallel_reduce("nrpic_push", Kokkos::RangePolicy<DevExeSpace>(0, np),
  KOKKOS_LAMBDA(const int p, int &lnun, int &lmxit) {
    Real x[3] = {pr(IPX,p), pr(IPY,p), pr(IPZ,p)};
    Real u[3] = {pr(IPVX,p), pr(IPVY,p), pr(IPVZ,p)};
    // a negative mass -t_e marks a null particle that waits at its position until the
    // time t_e (a light ray emitted during the run; midpoint pusher on the mesh metric
    // only).  A particle with m = 0 is a tracer on a timelike geodesic, as on the
    // analytic metrics, unless <particles> zero_mass = null asks for a null geodesic.
    // The ray leaves at the step time nearest to t_e. Until then its momentum slots
    // hold the coordinate direction c^i of emission; at the launch they are replaced
    // by k_i = gamma_ij c^j / sqrt(gamma_kl c^k c^l), the null momentum of unit
    // frequency for the normal observer at the point of emission. The proper-time slot
    // of a null particle accumulates its affine parameter and is zero until the launch.
    const Real eps = (pr(IPM,p) > 0.0 || (pr(IPM,p) == 0.0 && !zm_null)) ? 1.0 : 0.0;
    if (pr(IPM,p) < 0.0 && tnow + 0.5*dt < -pr(IPM,p)) return;
    const bool launch = (pr(IPM,p) < 0.0 && pr(IPTAU,p) == 0.0);
    Real dtau = 0.0;
    int it = 0;
    bool excise = false;
    // why a particle is removed (accretion diagnostics): -2 lapse below alpha_exc,
    // -3 inside a horizon, -4 state not finite
    int code = -2;
    if (msrc == NrpicMetric::mesh) {
      const int m = pi(PGID,p) - gids;
      nrpic::MeshMetric met = proto;
      met.m = m;
      met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
      met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;
      if (launch) {
        nrpic::AdmPoint ap;
        met(0, x, ap);
        Real k[3] = {0.0, 0.0, 0.0};
        Real c2 = 0.0;
        for (int a=0; a<3; ++a) {
          for (int b=0; b<3; ++b) {
            k[a] += ap.g[a][b]*u[b];
            c2 += ap.g[a][b]*u[a]*u[b];
          }
        }
        const Real ic = 1.0/sqrt(c2);
        u[0] = k[0]*ic; u[1] = k[1]*ic; u[2] = k[2]*ic;
      }
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap;
        met(0, x, ap);
        excise = (ap.alp < alpha_exc);
      }
      for (int n=0; n<nah; ++n) {
        const Real d2 = SQR(x[0] - ahc[n][0]) + SQR(x[1] - ahc[n][1])
                        + SQR(x[2] - ahc[n][2]);
        if (d2 < ahr2[n]) {
          if (!excise) { code = -3; }
          excise = true;
        }
      }
      if (!excise) {
        if (boris) {
          it = nrpic::PushBoris(met, triad, dt, tol, maxit, x, u);
        } else {
          it = nrpic::PushMidpoint(met, dt, tol, maxit, x, u, eps, dtau);
        }
      }
    } else if (msrc == NrpicMetric::kerr_schild) {
      nrpic::KerrSchildCart met{bh_mass, bh_spin};
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap;
        met(0, x, ap);
        excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = boris ? nrpic::PushBoris(met, triad, dt, tol, maxit, x, u)
                   : nrpic::PushMidpoint(met, dt, tol, maxit, x, u);
      }
    } else if (msrc == NrpicMetric::kerr_schild_sph) {
      nrpic::KerrSchildSph met{bh_mass, bh_spin};
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap;
        met(0, x, ap);
        excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = boris ? nrpic::PushBoris(met, triad, dt, tol, maxit, x, u)
                   : nrpic::PushMidpoint(met, dt, tol, maxit, x, u);
      }
    } else if (msrc == NrpicMetric::boyer_lindquist) {
      nrpic::BoyerLindquist met{bh_mass, bh_spin};
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap;
        met(0, x, ap);
        excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = boris ? nrpic::PushBoris(met, triad, dt, tol, maxit, x, u)
                   : nrpic::PushMidpoint(met, dt, tol, maxit, x, u);
      }
    } else {
      nrpic::LatticeMetric<nrpic::KerrSchildCart> met{{bh_mass, bh_spin},
                                                      {0.0, 0.0, 0.0},
                                                      {lat_dx, lat_dx, lat_dx}};
      if (alpha_exc > 0.0) {
        nrpic::AdmPoint ap;
        met(0, x, ap);
        excise = (ap.alp < alpha_exc);
      }
      if (!excise) {
        it = boris ? nrpic::PushBoris(met, triad, dt, tol, maxit, x, u)
                   : nrpic::PushMidpoint(met, dt, tol, maxit, x, u);
      }
    }
    if (it < 0) {
      lnun += 1;
      it = -it;
    }
    lmxit = (it > lmxit) ? it : lmxit;
    // a particle whose state is no longer finite is removed with the excised ones
    Real chk = x[0] + x[1] + x[2] + u[0] + u[1] + u[2];
    if (!(Kokkos::isfinite(chk))) {
      if (!excise) { code = -4; }
      excise = true;
    }
    if (excise) {
      pi(PGID,p) = code;
    } else {
      pr(IPX,p) = x[0]; pr(IPY,p) = x[1]; pr(IPZ,p) = x[2];
      pr(IPVX,p) = u[0]; pr(IPVY,p) = u[1]; pr(IPVZ,p) = u[2];
      pr(IPTAU,p) += dtau;
    }
  }, Kokkos::Sum<int>(nun), Kokkos::Max<int>(mxit));
  push_unconverged = nun;
  push_maxit = mxit;
  // perturbing force: impulse of the second half of the step, at the new positions
  if (pert.on) { NrpicPerturbKick(tnow + 0.5*dt, tnow + dt); }
  if (kick.on) { NrpicTestKick(); }
  NrpicAccAfterPush();      // accretion diagnostics: crossings, pericentre counter
  met_dt_prev = dt;

  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicAssignBlocks
//! \brief sets the grid ID of each particle to the MeshBlock that contains it, or to -1
//! if it has left the mesh.  Valid on uniform, statically and adaptively refined meshes.

void Particles::NrpicAssignBlocks() {
  if (nr_multirank) { NrpicMpiAssignBlocks(); return; }      // several ranks
  const int np = nprtcl_thispack;
  if (np == 0) return;
  auto &pr = prtcl_rdata;
  auto &pi = prtcl_idata;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  const int gids = pmy_pack->gids;
  const int nmb = pmy_pack->nmb_thispack;
  const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
  const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
  const bool per[3] = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};
  par_for("nrpic_assign", DevExeSpace(), 0, np-1, KOKKOS_LAMBDA(const int p) {
    if (pi(PGID,p) >= 0) {
      pr(IPX,p) = nrpic::WrapCoord(pr(IPX,p), dmin[0], dlen[0], per[0]);
      pr(IPY,p) = nrpic::WrapCoord(pr(IPY,p), dmin[1], dlen[1], per[1]);
      pr(IPZ,p) = nrpic::WrapCoord(pr(IPZ,p), dmin[2], dlen[2], per[2]);
      int m = nrpic::FindBlock(sz, nmb, pi(PGID,p) - gids, pr(IPX,p), pr(IPY,p),
                               pr(IPZ,p));
      pi(PGID,p) = (m < 0) ? -1 : (m + gids);
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicRemoveFlagged
//! \brief removes particles with negative grid ID (-1 left the mesh; excised: -2 lapse
//! threshold, -3 inside a horizon, -4 state not finite) and compacts the particle
//! arrays, keeping the order of the remaining particles

void Particles::NrpicRemoveFlagged() {
  if (nr_multirank) { NrpicMpiRemoveFlagged(); return; }     // several ranks
  Mesh *pm = pmy_pack->pmesh;
  const int np = nprtcl_thispack;
  if (np == 0) return;
  auto pr = prtcl_rdata;
  auto pi = prtcl_idata;
  int nesc = 0, nexc = 0;
  Real mesc = 0.0, mexc = 0.0;
  Kokkos::parallel_reduce("nrpic_count", Kokkos::RangePolicy<DevExeSpace>(0, np),
  KOKKOS_LAMBDA(const int p, int &lnesc, int &lnexc, Real &lmesc, Real &lmexc) {
    if (pi(PGID,p) == -1) {
      lnesc += 1;
      lmesc += pr(IPM,p);
    } else if (pi(PGID,p) < -1) {
      lnexc += 1;
      lmexc += pr(IPM,p);
    }
  }, Kokkos::Sum<int>(nesc), Kokkos::Sum<int>(nexc), Kokkos::Sum<Real>(mesc),
     Kokkos::Sum<Real>(mexc));
  if (nesc + nexc == 0) return;
  NrpicAccRecordRemoved(acc_after_push);    // accretion diagnostics: record of each one

  n_escaped += nesc;
  n_excised += nexc;
  mass_escaped += mesc;
  mass_excised += mexc;

  const int nkeep = np - nesc - nexc;
  const int nr = nrdata, ni = nidata;
  DvceArray2D<Real> rnew("prtcl_rdata", nr, nkeep);
  DvceArray2D<int>  inew("prtcl_idata", ni, nkeep);
  int ntot = 0;
  Kokkos::parallel_scan("nrpic_compact", Kokkos::RangePolicy<DevExeSpace>(0, np),
  KOKKOS_LAMBDA(const int p, int &upd, const bool final) {
    if (pi(PGID,p) >= 0) {
      if (final) {
        for (int n=0; n<nr; ++n) { rnew(n,upd) = pr(n,p); }
        for (int n=0; n<ni; ++n) { inew(n,upd) = pi(n,p); }
      }
      upd += 1;
    }
  }, ntot);
  prtcl_rdata = rnew;
  prtcl_idata = inew;
  nprtcl_thispack = nkeep;
  pm->nprtcl_thisrank = nkeep;
  pm->nprtcl_eachrank[global_variable::my_rank] = nkeep;
  pm->nprtcl_total = nkeep;
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicExcise
//! \brief removes excised and escaped particles and updates the MeshBlock of the others

TaskStatus Particles::NrpicExcise(Driver *pdriver, int stage) {
  if (nropt.matter_stride > 1 && !nropt.newton && !matter_step_active) {
    return TaskStatus::complete;
  }
  acc_after_push = true;
  if (nropt.metric == NrpicMetric::mesh) {
    NrpicAssignBlocks();
    NrpicRemoveFlagged();
  } else {
    // analytic metrics: particles below the lapse threshold or with a state that is
    // no longer finite are removed and counted as on the mesh
    NrpicRemoveFlagged();
  }
  acc_after_push = false;
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn  Real NrpicTentCdf
//! \brief integral from minus infinity to t of the assignment function of the linear
//! cloud, the tent of half-width one (lattice cell) centred on zero.  Used by
//! <particles> deposit_fine_shape.

KOKKOS_INLINE_FUNCTION
Real NrpicTentCdf(const Real t) {
  if (t <= -1.0) { return 0.0; }
  if (t >= 1.0) { return 1.0; }
  return (t < 0.0) ? 0.5*(1.0 + t)*(1.0 + t) : 1.0 - 0.5*(1.0 - t)*(1.0 - t);
}

//----------------------------------------------------------------------------------------
//! \brief Exact Variational Spherical-Gaussian GR-PIC (Bug 10a + 10b complete fix):
//!   S_p[x_p, g] = -m int dt int d^3x W_sigma(|x - x_p|) sqrt(alpha^2 - g_ij (v^i+b^i)(v^j+b^j))
//! Varying g_{mu nu} gives exact Bianchi-consistent T_{mu nu}:
//!   sqrt(g) E = m W_sigma W_loc,  sqrt(g) S_i = sqrt(g) E V_i,  sqrt(g) S_ij = sqrt(g) E V_i V_j,
//!   V^i = (v^i + beta^i)/alpha,  W_loc = 1/sqrt(1 - gamma_ij V^i V^j).
//! Varying x_p gives exact canonical momentum P_j = int sqrt(g) S_j d^3x and exact
//! Newton's-3rd-law force gather:
//!   dP_j/dt = int sqrt(g) (-E D_j alpha + S_k D_j beta^k + 0.5 alpha S^{kl} D_j gamma_kl) d^3x
//! using 6th-order centered finite differences D_j (exact discrete antisymmetry D_j^T = -D_j).

namespace {
struct VarStencil {
  Real wx[33], wy[33], wz[33];
  Real x0[3];
  Real dx;
  int ns;
  int mo;
  int lev0;
  int nnbr;
  int nbr[64];
};

bool BuildVarStencil(MeshBlockPack *pmy_pack, const NrpicOptions &nropt,
                     const Real xp[3], VarStencil &st) {
  Mesh *pm = pmy_pack->pmesh;
  auto sz_h = pmy_pack->pmb->mb_size.h_view;
  auto lev_h = pmy_pack->pmb->mb_lev.h_view;
  const int nmb = pmy_pack->nmb_thispack;
  int mo = -1;
  for (int m = 0; m < nmb; ++m) {
    if (xp[0] >= sz_h(m).x1min && xp[0] <= sz_h(m).x1max &&
        xp[1] >= sz_h(m).x2min && xp[1] <= sz_h(m).x2max &&
        xp[2] >= sz_h(m).x3min && xp[2] <= sz_h(m).x3max) {
      mo = m;
      break;
    }
  }
  if (mo < 0) return false;
  const Real dx = sz_h(mo).dx1;
  const int nrad = nropt.variational_nrad;
  const int ns = 2*nrad + 1;
  const Real sigma = (nropt.variational_sigma > 0.0)
      ? nropt.variational_sigma
      : std::sqrt(0.5*static_cast<Real>(nropt.nfilter) + (1.0/3.0))*dx;
  const Real inv2s2 = 0.5/(sigma*sigma);
  const Real gmin[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min, pm->mesh_size.x3min};

  st.dx = dx;
  st.ns = ns;
  st.mo = mo;
  st.lev0 = lev_h(mo);
  for (int d = 0; d < 3; ++d) {
    const int ic = static_cast<int>(std::floor((xp[d] - gmin[d])/dx));
    st.x0[d] = gmin[d] + (static_cast<Real>(ic - nrad) + 0.5)*dx;
    Real sum = 0.0;
    Real *wd = (d == 0) ? st.wx : ((d == 1) ? st.wy : st.wz);
    for (int s = 0; s < ns; ++s) {
      const Real xc = st.x0[d] + static_cast<Real>(s)*dx;
      const Real r = xc - xp[d];
      wd[s] = std::exp(-r*r*inv2s2);
      sum += wd[s]*dx;
    }
    const Real invs = (sum > 0.0) ? (1.0/sum) : 0.0;
    for (int s = 0; s < ns; ++s) { wd[s] *= invs; }
  }

  // Collect all MeshBlocks overlapping [xp - Rbox, xp + Rbox]
  const Real rbox = (static_cast<Real>(nrad) + 2.0)*dx;
  st.nnbr = 0;
  st.nbr[st.nnbr++] = mo;
  for (int m = 0; m < nmb && st.nnbr < 64; ++m) {
    if (m == mo) continue;
    if (sz_h(m).x1max >= xp[0] - rbox && sz_h(m).x1min <= xp[0] + rbox &&
        sz_h(m).x2max >= xp[1] - rbox && sz_h(m).x2min <= xp[1] + rbox &&
        sz_h(m).x3max >= xp[2] - rbox && sz_h(m).x3min <= xp[2] + rbox) {
      st.nbr[st.nnbr++] = m;
    }
  }
  return true;
}
KOKKOS_INLINE_FUNCTION
Real VarGetMet(const DvceArray5D<Real> &mA, const DvceArray5D<Real> &mB,
               bool blend, Real frac, Real wA, Real wB,
               int mb, int nv, int k, int j, int i) {
  return blend ? (wA*mA(mb,nv,k,j,i) + wB*mB(mb,nv,k,j,i))
               : ((frac == 0.0) ? mA(mb,nv,k,j,i) : mB(mb,nv,k,j,i));
}

KOKKOS_INLINE_FUNCTION
Real VarDerivMet(const DvceArray5D<Real> &mA, const DvceArray5D<Real> &mB,
                 bool blend, Real frac, Real wA, Real wB,
                 int mb, int nv, int k, int j, int i,
                 int dir, int ng, Real invh) {
  const int di = (dir == 0) ? 1 : 0;
  const int dj = (dir == 1) ? 1 : 0;
  const int dk = (dir == 2) ? 1 : 0;
  if (ng >= 3) {
    return invh*(
        (-1.0/60.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k-3*dk,j-3*dj,i-3*di)
      + ( 3.0/20.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k-2*dk,j-2*dj,i-2*di)
      + (-3.0/ 4.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k-  dk,j-  dj,i-  di)
      + ( 3.0/ 4.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k+  dk,j+  dj,i+  di)
      + (-3.0/20.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k+2*dk,j+2*dj,i+2*di)
      + ( 1.0/60.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k+3*dk,j+3*dj,i+3*di));
  }
  return invh*(
      ( 1.0/12.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k-2*dk,j-2*dj,i-2*di)
    + (-2.0/ 3.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k-  dk,j-  dj,i-  di)
    + ( 2.0/ 3.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k+  dk,j+  dj,i+  di)
    + (-1.0/12.0)*VarGetMet(mA,mB,blend,frac,wA,wB,mb,nv,k+2*dk,j+2*dj,i+2*di));
}

KOKKOS_INLINE_FUNCTION
void VarAccumPJac(const DvceArray5D<Real> &mA, const DvceArray5D<Real> &mB,
                  bool blend, Real frac, Real wA, Real wB,
                  int mb, int kk, int jj, int ii, Real wcell,
                  Real vx, Real vy, Real vz,
                  Real &lpx, Real &lpy, Real &lpz,
                  Real &lj00, Real &lj01, Real &lj02,
                  Real &lj11, Real &lj12, Real &lj22) {
  const Real alp = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_ALP,kk,jj,ii);
  if (!(alp > 1.0e-12 && alp < 1.0e300)) return;
  const Real bx  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BX, kk,jj,ii);
  const Real by  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BY, kk,jj,ii);
  const Real bz  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BZ, kk,jj,ii);
  const Real gxx = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXX,kk,jj,ii);
  const Real gxy = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXY,kk,jj,ii);
  const Real gxz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXZ,kk,jj,ii);
  const Real gyy = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYY,kk,jj,ii);
  const Real gyz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYZ,kk,jj,ii);
  const Real gzz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GZZ,kk,jj,ii);
  const Real ialp = 1.0/alp;
  Real Vx = (vx + bx)*ialp, Vy = (vy + by)*ialp, Vz = (vz + bz)*ialp;
  Real Vdx = gxx*Vx + gxy*Vy + gxz*Vz;
  Real Vdy = gxy*Vx + gyy*Vy + gyz*Vz;
  Real Vdz = gxz*Vx + gyz*Vy + gzz*Vz;
  Real V2 = Vx*Vdx + Vy*Vdy + Vz*Vdz;
  if (V2 > 0.96) {
    const Real sv = sqrt(0.96/V2);
    Vx *= sv; Vy *= sv; Vz *= sv;
    Vdx *= sv; Vdy *= sv; Vdz *= sv;
    V2 = 0.96;
  }
  if (V2 < 0.0) V2 = 0.0;
  const Real W = 1.0/sqrt(1.0 - V2);
  const Real wW = wcell*W;
  lpx += wW*Vdx; lpy += wW*Vdy; lpz += wW*Vdz;
  const Real fac = wW*ialp;
  const Real W2 = W*W;
  lj00 += fac*(gxx + W2*Vdx*Vdx);
  lj01 += fac*(gxy + W2*Vdx*Vdy);
  lj02 += fac*(gxz + W2*Vdx*Vdz);
  lj11 += fac*(gyy + W2*Vdy*Vdy);
  lj12 += fac*(gyz + W2*Vdy*Vdz);
  lj22 += fac*(gzz + W2*Vdz*Vdz);
}

KOKKOS_INLINE_FUNCTION
void VarAccumForce(const DvceArray5D<Real> &mA, const DvceArray5D<Real> &mB,
                   bool blend, Real frac, Real wA, Real wB,
                   int mb, int kk, int jj, int ii, Real wcell,
                   Real vx, Real vy, Real vz,
                   bool need_force, int ng,
                   Real invh1, Real invh2, Real invh3,
                   Real &lfx, Real &lfy, Real &lfz, Real &lw) {
  const Real alp = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_ALP,kk,jj,ii);
  if (!(alp > 1.0e-12 && alp < 1.0e300)) return;
  const Real bx  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BX, kk,jj,ii);
  const Real by  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BY, kk,jj,ii);
  const Real bz  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BZ, kk,jj,ii);
  const Real gxx = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXX,kk,jj,ii);
  const Real gxy = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXY,kk,jj,ii);
  const Real gxz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXZ,kk,jj,ii);
  const Real gyy = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYY,kk,jj,ii);
  const Real gyz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYZ,kk,jj,ii);
  const Real gzz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GZZ,kk,jj,ii);
  const Real ialp = 1.0/alp;
  Real Vx = (vx + bx)*ialp, Vy = (vy + by)*ialp, Vz = (vz + bz)*ialp;
  Real Vdx = gxx*Vx + gxy*Vy + gxz*Vz;
  Real Vdy = gxy*Vx + gyy*Vy + gyz*Vz;
  Real Vdz = gxz*Vx + gyz*Vy + gzz*Vz;
  Real V2 = Vx*Vdx + Vy*Vdy + Vz*Vdz;
  if (V2 > 0.96) {
    const Real sv = sqrt(0.96/V2);
    Vx *= sv; Vy *= sv; Vz *= sv;
    Vdx *= sv; Vdy *= sv; Vdz *= sv;
    V2 = 0.96;
  }
  if (V2 < 0.0) V2 = 0.0;
  const Real W = 1.0/sqrt(1.0 - V2);
  const Real Et = wcell*W;
  lw += wcell*(W*ialp);
  if (!need_force) return;

  const Real Sd0 = Et*Vdx, Sd1 = Et*Vdy, Sd2 = Et*Vdz;
  const Real h_alp = 0.5*alp*Et;
  const Real Sxx = Vx*Vx, Sxy = 2.0*Vx*Vy, Sxz = 2.0*Vx*Vz;
  const Real Syy = Vy*Vy, Syz = 2.0*Vy*Vz, Szz = Vz*Vz;
  const Real invh[3] = {invh1, invh2, invh3};
  Real df[3];
  for (int dir = 0; dir < 3; ++dir) {
    const Real da   = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_ALP,kk,jj,ii,dir,ng,invh[dir]);
    const Real dbx  = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_BX, kk,jj,ii,dir,ng,invh[dir]);
    const Real dby  = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_BY, kk,jj,ii,dir,ng,invh[dir]);
    const Real dbz  = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_BZ, kk,jj,ii,dir,ng,invh[dir]);
    const Real dgxx = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXX,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgxy = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXY,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgxz = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXZ,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgyy = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYY,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgyz = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYZ,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgzz = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GZZ,kk,jj,ii,dir,ng,invh[dir]);
    df[dir] = -Et*da + (Sd0*dbx + Sd1*dby + Sd2*dbz)
              + h_alp*(Sxx*dgxx + Sxy*dgxy + Sxz*dgxz
                     + Syy*dgyy + Syz*dgyz + Szz*dgzz);
  }
  lfx += df[0]; lfy += df[1]; lfz += df[2];
}

KOKKOS_INLINE_FUNCTION
void VarAccumCovVelForce(const DvceArray5D<Real> &mA, const DvceArray5D<Real> &mB,
                         bool blend, Real frac, Real wA, Real wB,
                         int mb, int kk, int jj, int ii, Real wcell,
                         Real px, Real py, Real pz,
                         bool need_force, int ng,
                         Real invh1, Real invh2, Real invh3,
                         Real &lvx, Real &lvy, Real &lvz,
                         Real &lfx, Real &lfy, Real &lfz, Real &lw) {
  const Real alp = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_ALP,kk,jj,ii);
  if (!(alp > 0.02 && alp < 1.0e300)) return;
  const Real bx  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BX, kk,jj,ii);
  const Real by  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BY, kk,jj,ii);
  const Real bz  = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_BZ, kk,jj,ii);
  const Real gxx = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXX,kk,jj,ii);
  const Real gxy = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXY,kk,jj,ii);
  const Real gxz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXZ,kk,jj,ii);
  const Real gyy = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYY,kk,jj,ii);
  const Real gyz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYZ,kk,jj,ii);
  const Real gzz = VarGetMet(mA,mB,blend,frac,wA,wB,mb,NRM_GZZ,kk,jj,ii);
  const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
  if (!(det > 0.0 && det < 1.0e300)) return;
  const Real idet = 1.0/det;
  const Real igxx = (gyy*gzz - gyz*gyz)*idet;
  const Real igxy = (gxz*gyz - gxy*gzz)*idet;
  const Real igxz = (gxy*gyz - gxz*gyy)*idet;
  const Real igyy = (gxx*gzz - gxz*gxz)*idet;
  const Real igyz = (gxy*gxz - gxx*gyz)*idet;
  const Real igzz = (gxx*gyy - gxy*gxy)*idet;
  const Real pux = igxx*px + igxy*py + igxz*pz;
  const Real puy = igxy*px + igyy*py + igyz*pz;
  const Real puz = igxz*px + igyz*py + igzz*pz;
  Real p2 = pux*px + puy*py + puz*pz;
  if (p2 < 0.0) p2 = 0.0;
  const Real W = sqrt(1.0 + p2);
  const Real iW = 1.0/W;
  const Real Vx = pux*iW, Vy = puy*iW, Vz = puz*iW;
  lvx += wcell*(alp*Vx - bx);
  lvy += wcell*(alp*Vy - by);
  lvz += wcell*(alp*Vz - bz);
  lw += wcell*(W/alp);
  if (!need_force) return;

  const Real Et = wcell*W;
  const Real Sd0 = wcell*px, Sd1 = wcell*py, Sd2 = wcell*pz;
  const Real h_alp = 0.5*alp*Et;
  const Real Sxx = Vx*Vx, Sxy = 2.0*Vx*Vy, Sxz = 2.0*Vx*Vz;
  const Real Syy = Vy*Vy, Syz = 2.0*Vy*Vz, Szz = Vz*Vz;
  const Real invh[3] = {invh1, invh2, invh3};
  Real df[3];
  for (int dir = 0; dir < 3; ++dir) {
    const Real da   = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_ALP,kk,jj,ii,dir,ng,invh[dir]);
    const Real dbx  = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_BX, kk,jj,ii,dir,ng,invh[dir]);
    const Real dby  = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_BY, kk,jj,ii,dir,ng,invh[dir]);
    const Real dbz  = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_BZ, kk,jj,ii,dir,ng,invh[dir]);
    const Real dgxx = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXX,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgxy = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXY,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgxz = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GXZ,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgyy = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYY,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgyz = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GYZ,kk,jj,ii,dir,ng,invh[dir]);
    const Real dgzz = VarDerivMet(mA,mB,blend,frac,wA,wB,mb,NRM_GZZ,kk,jj,ii,dir,ng,invh[dir]);
    df[dir] = -Et*da + (Sd0*dbx + Sd1*dby + Sd2*dbz)
              + h_alp*(Sxx*dgxx + Sxy*dgxy + Sxz*dgxz
                     + Syy*dgyy + Syz*dgyz + Szz*dgzz);
  }
  lfx += df[0]; lfy += df[1]; lfz += df[2];
}

KOKKOS_INLINE_FUNCTION
void VarDepositCell(const DvceArray5D<Real> &tm, const DvceArray5D<Real> &m1,
                    int mb, int kk, int jj, int ii, Real vol, Real wcell,
                    Real mp, Real lam, Real vx, Real vy, Real vz,
                    Real px, Real py, Real pz,
                    Real &le, Real &lsx, Real &lsy, Real &lsz) {
  const Real alp = m1(mb,NRM_ALP,kk,jj,ii);
  const Real gxx = m1(mb,NRM_GXX,kk,jj,ii), gxy = m1(mb,NRM_GXY,kk,jj,ii),
             gxz = m1(mb,NRM_GXZ,kk,jj,ii), gyy = m1(mb,NRM_GYY,kk,jj,ii),
             gyz = m1(mb,NRM_GYZ,kk,jj,ii), gzz = m1(mb,NRM_GZZ,kk,jj,ii);
  const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
  if (!(det > 0.0 && det < 1.0e300 && alp > 1.0e-12 && alp < 1.0e300)) return;
  const Real isg = 1.0/sqrt(det);
  const Real ivol_isg = isg/vol;

  Real mE = 0.0, mSx = 0.0, mSy = 0.0, mSz = 0.0;
  Real mSxx = 0.0, mSxy = 0.0, mSxz = 0.0, mSyy = 0.0, mSyz = 0.0, mSzz = 0.0;

  if (lam > 0.0) {
    const Real ialp = 1.0/alp;
    Real Vx = (vx + m1(mb,NRM_BX,kk,jj,ii))*ialp;
    Real Vy = (vy + m1(mb,NRM_BY,kk,jj,ii))*ialp;
    Real Vz = (vz + m1(mb,NRM_BZ,kk,jj,ii))*ialp;
    Real Vdx = gxx*Vx + gxy*Vy + gxz*Vz;
    Real Vdy = gxy*Vx + gyy*Vy + gyz*Vz;
    Real Vdz = gxz*Vx + gyz*Vy + gzz*Vz;
    Real V2 = Vx*Vdx + Vy*Vdy + Vz*Vdz;
    if (V2 > 0.96) {
      const Real sv = sqrt(0.96/V2);
      Vx *= sv; Vy *= sv; Vz *= sv;
      Vdx *= sv; Vdy *= sv; Vdz *= sv;
      V2 = 0.96;
    }
    if (V2 < 0.0) V2 = 0.0;
    const Real W = 1.0/sqrt(1.0 - V2);
    const Real mW = lam*mp*W*wcell;
    mE += mW;
    mSx += mW*Vdx; mSy += mW*Vdy; mSz += mW*Vdz;
    mSxx += mW*Vdx*Vdx; mSxy += mW*Vdx*Vdy; mSxz += mW*Vdx*Vdz;
    mSyy += mW*Vdy*Vdy; mSyz += mW*Vdy*Vdz; mSzz += mW*Vdz*Vdz;
  }
  if (lam < 1.0) {
    const Real idet = 1.0/det;
    const Real igxx = (gyy*gzz - gyz*gyz)*idet;
    const Real igxy = (gxz*gyz - gxy*gzz)*idet;
    const Real igxz = (gxy*gyz - gxz*gyy)*idet;
    const Real igyy = (gxx*gzz - gxz*gxz)*idet;
    const Real igyz = (gxy*gxz - gxx*gyz)*idet;
    const Real igzz = (gxx*gyy - gxy*gxy)*idet;
    const Real pux = igxx*px + igxy*py + igxz*pz;
    const Real puy = igxy*px + igyy*py + igyz*pz;
    const Real puz = igxz*px + igyz*py + igzz*pz;
    Real p2 = pux*px + puy*py + puz*pz;
    if (p2 < 0.0) p2 = 0.0;
    const Real Wc = sqrt(1.0 + p2);
    const Real iWc = 1.0/Wc;
    const Real mWc = (1.0 - lam)*mp*wcell;
    mE += mWc*Wc;
    mSx += mWc*px; mSy += mWc*py; mSz += mWc*pz;
    mSxx += mWc*px*px*iWc; mSxy += mWc*px*py*iWc; mSxz += mWc*px*pz*iWc;
    mSyy += mWc*py*py*iWc; mSyz += mWc*py*pz*iWc; mSzz += mWc*pz*pz*iWc;
  }

  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_E,  kk,jj,ii), mE*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Sx, kk,jj,ii), mSx*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Sy, kk,jj,ii), mSy*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Sz, kk,jj,ii), mSz*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Sxx,kk,jj,ii), mSxx*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Sxy,kk,jj,ii), mSxy*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Sxz,kk,jj,ii), mSxz*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Syy,kk,jj,ii), mSyy*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Syz,kk,jj,ii), mSyz*ivol_isg);
  Kokkos::atomic_add(&tm(mb,Tmunu::I_Tmunu_Szz,kk,jj,ii), mSzz*ivol_isg);
  le += mE; lsx += mSx; lsy += mSy; lsz += mSz;
}

inline Real VarHorizonBlend(MeshBlockPack *pmy_pack, const VarStencil &st,
                            const Real xp[3], const DvceArray5D<Real> &mA,
                            const DvceArray5D<Real> &mB, Real frac) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto sz_h = pmy_pack->pmb->mb_size.h_view;
  const int mo = st.mo;
  int ic = indcs.is + static_cast<int>(std::floor((xp[0] - sz_h(mo).x1min)/sz_h(mo).dx1));
  int jc = indcs.js + static_cast<int>(std::floor((xp[1] - sz_h(mo).x2min)/sz_h(mo).dx2));
  int kc = indcs.ks + static_cast<int>(std::floor((xp[2] - sz_h(mo).x3min)/sz_h(mo).dx3));
  ic = std::max(indcs.is, std::min(indcs.ie, ic));
  jc = std::max(indcs.js, std::min(indcs.je, jc));
  kc = std::max(indcs.ks, std::min(indcs.ke, kc));
  const bool blend = (frac > 0.0 && frac < 1.0);
  const Real wA = 1.0 - frac, wB = frac;
  Real alpc = 1.0;
  Kokkos::parallel_reduce("nrpic_var_alpc", Kokkos::RangePolicy<DevExeSpace>(0, 1),
  KOKKOS_LAMBDA(const int, Real &la) {
    la = VarGetMet(mA, mB, blend, frac, wA, wB, mo, NRM_ALP, kc, jc, ic);
  }, Kokkos::Min<Real>(alpc));
  // Smooth C^2 transition from exact rigid-velocity variational action (alp >= 0.72,
  // R >= 4.2 M) to strictly-timelike covariant Hamiltonian (alp <= 0.64, R <= 3.3 M),
  // preventing superluminal inner cloud tails during light-ring & horizon crossing (Bug 11).
  constexpr Real kAlpLo = 0.64, kAlpHi = 0.72;
  if (alpc >= kAlpHi) return 1.0;
  if (alpc <= kAlpLo) return 0.0;
  const Real s = (alpc - kAlpLo)/(kAlpHi - kAlpLo);
  return s*s*(3.0 - 2.0*s);
}
}  // namespace

bool Particles::NrpicVariationalEval(const Real xp[3], const Real p_in[3],
                                     const DvceArray5D<Real> &mA,
                                     const DvceArray5D<Real> &mB,
                                     Real frac, Real v_out[3], Real f_out[3],
                                     bool need_force, Real *w_out) {
  VarStencil st;
  if (!BuildVarStencil(pmy_pack, nropt, xp, st)) return false;

  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int ng = indcs.ng;
  const int nmb = pmy_pack->nmb_thispack;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto lev = pmy_pack->pmb->mb_lev.d_view;
  const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
  const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
  const bool per[3] = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};
  const int ns = st.ns;
  const int ntot = ns*ns*ns;
  const Real dx3 = st.dx*st.dx*st.dx;
  const bool blend = (frac > 0.0 && frac < 1.0);
  const Real wA = 1.0 - frac, wB = frac;

  const Real lam = VarHorizonBlend(pmy_pack, st, xp, mA, mB, frac);

  Real v_var[3] = {0.0, 0.0, 0.0};
  Real f_var[3] = {0.0, 0.0, 0.0};
  Real w_var = 0.0;
  if (lam > 0.0) {
    Real v[3] = {0.0, 0.0, 0.0};
    if (std::isfinite(v_out[0]) && std::isfinite(v_out[1]) && std::isfinite(v_out[2]) &&
        (v_out[0]*v_out[0] + v_out[1]*v_out[1] + v_out[2]*v_out[2]) < 0.85) {
      v[0] = v_out[0]; v[1] = v_out[1]; v[2] = v_out[2];
    }

    for (int it = 0; it < 25; ++it) {
      const Real vx = v[0], vy = v[1], vz = v[2];
      Real px = 0.0, py = 0.0, pz = 0.0;
      Real j00 = 0.0, j01 = 0.0, j02 = 0.0, j11 = 0.0, j12 = 0.0, j22 = 0.0;
      Kokkos::parallel_reduce("nrpic_var_pjac", Kokkos::RangePolicy<DevExeSpace>(0, ntot),
      KOKKOS_LAMBDA(const int idx, Real &lpx, Real &lpy, Real &lpz,
                    Real &lj00, Real &lj01, Real &lj02,
                    Real &lj11, Real &lj12, Real &lj22) {
        const int ix = idx % ns;
        const int iy = (idx / ns) % ns;
        const int iz = idx / (ns * ns);
        const Real wt = st.wx[ix]*st.wy[iy]*st.wz[iz]*dx3;
        if (wt <= 0.0) return;
        const Real xf = nrpic::WrapCoord(st.x0[0] + ix*st.dx, dmin[0], dlen[0], per[0]);
        const Real yf = nrpic::WrapCoord(st.x0[1] + iy*st.dx, dmin[1], dlen[1], per[1]);
        const Real zf = nrpic::WrapCoord(st.x0[2] + iz*st.dx, dmin[2], dlen[2], per[2]);
        int mb = -1;
        for (int q = 0; q < st.nnbr; ++q) {
          const int c = st.nbr[q];
          if (xf >= sz(c).x1min && xf < sz(c).x1max &&
              yf >= sz(c).x2min && yf < sz(c).x2max &&
              zf >= sz(c).x3min && zf < sz(c).x3max) {
            mb = c;
            break;
          }
        }
        if (mb < 0) mb = nrpic::FindBlock(sz, nmb, st.mo, xf, yf, zf);
        if (mb < 0) return;

        const int kd = lev(mb) - st.lev0;
        if (kd <= 0) {
          int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
          int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
          int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
          i = (i < is) ? is : ((i > ie) ? ie : i);
          j = (j < js) ? js : ((j > je) ? je : j);
          k = (k < ks) ? ks : ((k > ke) ? ke : k);
          VarAccumPJac(mA,mB,blend,frac,wA,wB,mb,k,j,i,wt,vx,vy,vz,
                       lpx,lpy,lpz,lj00,lj01,lj02,lj11,lj12,lj22);
        } else {
          const int nsub = 1 << kd;
          const Real wsub = wt/static_cast<Real>(nsub*nsub*nsub);
          const int i0 = is + static_cast<int>(
              floor((xf - 0.5*st.dx - sz(mb).x1min)/sz(mb).dx1 + 0.5));
          const int j0 = js + static_cast<int>(
              floor((yf - 0.5*st.dx - sz(mb).x2min)/sz(mb).dx2 + 0.5));
          const int k0 = ks + static_cast<int>(
              floor((zf - 0.5*st.dx - sz(mb).x3min)/sz(mb).dx3 + 0.5));
          for (int kk = 0; kk < nsub; ++kk) {
            const int k = k0 + kk;
            if (k < ks || k > ke) continue;
            for (int jj = 0; jj < nsub; ++jj) {
              const int j = j0 + jj;
              if (j < js || j > je) continue;
              for (int ii = 0; ii < nsub; ++ii) {
                const int i = i0 + ii;
                if (i < is || i > ie) continue;
                VarAccumPJac(mA,mB,blend,frac,wA,wB,mb,k,j,i,wsub,vx,vy,vz,
                             lpx,lpy,lpz,lj00,lj01,lj02,lj11,lj12,lj22);
              }
            }
          }
        }
      }, Kokkos::Sum<Real>(px), Kokkos::Sum<Real>(py), Kokkos::Sum<Real>(pz),
         Kokkos::Sum<Real>(j00), Kokkos::Sum<Real>(j01), Kokkos::Sum<Real>(j02),
         Kokkos::Sum<Real>(j11), Kokkos::Sum<Real>(j12), Kokkos::Sum<Real>(j22));

      const Real J[3][3] = {{j00, j01, j02}, {j01, j11, j12}, {j02, j12, j22}};
      Real Ji[3][3];
      nrpic::Inv3Sym(J, Ji);
      const Real r[3] = {p_in[0] - px, p_in[1] - py, p_in[2] - pz};
      Real dv[3];
      Real maxdv = 0.0;
      for (int a = 0; a < 3; ++a) {
        dv[a] = Ji[a][0]*r[0] + Ji[a][1]*r[1] + Ji[a][2]*r[2];
        maxdv = std::max(maxdv, std::fabs(dv[a]));
      }
      const Real scale = (maxdv > 0.25) ? (0.25/maxdv) : 1.0;
      for (int a = 0; a < 3; ++a) { v[a] += scale*dv[a]; }
      if (maxdv < 1.0e-14) break;
    }
    v_var[0] = v[0]; v_var[1] = v[1]; v_var[2] = v[2];

    if (need_force || w_out != nullptr) {
      const Real vx = v_var[0], vy = v_var[1], vz = v_var[2];
      Real fx = 0.0, fy = 0.0, fz = 0.0, wavg = 0.0;
      Kokkos::parallel_reduce("nrpic_var_force", Kokkos::RangePolicy<DevExeSpace>(0, ntot),
      KOKKOS_LAMBDA(const int idx, Real &lfx, Real &lfy, Real &lfz, Real &lw) {
        const int ix = idx % ns;
        const int iy = (idx / ns) % ns;
        const int iz = idx / (ns * ns);
        const Real wt = st.wx[ix]*st.wy[iy]*st.wz[iz]*dx3;
        if (wt <= 0.0) return;
        const Real xf = nrpic::WrapCoord(st.x0[0] + ix*st.dx, dmin[0], dlen[0], per[0]);
        const Real yf = nrpic::WrapCoord(st.x0[1] + iy*st.dx, dmin[1], dlen[1], per[1]);
        const Real zf = nrpic::WrapCoord(st.x0[2] + iz*st.dx, dmin[2], dlen[2], per[2]);
        int mb = -1;
        for (int q = 0; q < st.nnbr; ++q) {
          const int c = st.nbr[q];
          if (xf >= sz(c).x1min && xf < sz(c).x1max &&
              yf >= sz(c).x2min && yf < sz(c).x2max &&
              zf >= sz(c).x3min && zf < sz(c).x3max) {
            mb = c;
            break;
          }
        }
        if (mb < 0) mb = nrpic::FindBlock(sz, nmb, st.mo, xf, yf, zf);
        if (mb < 0) return;

        const Real invh1 = 1.0/sz(mb).dx1, invh2 = 1.0/sz(mb).dx2, invh3 = 1.0/sz(mb).dx3;
        const int kd = lev(mb) - st.lev0;
        if (kd <= 0) {
          int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
          int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
          int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
          i = (i < is) ? is : ((i > ie) ? ie : i);
          j = (j < js) ? js : ((j > je) ? je : j);
          k = (k < ks) ? ks : ((k > ke) ? ke : k);
          VarAccumForce(mA,mB,blend,frac,wA,wB,mb,k,j,i,wt,vx,vy,vz,
                        need_force,ng,invh1,invh2,invh3,lfx,lfy,lfz,lw);
        } else {
          const int nsub = 1 << kd;
          const Real wsub = wt/static_cast<Real>(nsub*nsub*nsub);
          const int i0 = is + static_cast<int>(
              floor((xf - 0.5*st.dx - sz(mb).x1min)/sz(mb).dx1 + 0.5));
          const int j0 = js + static_cast<int>(
              floor((yf - 0.5*st.dx - sz(mb).x2min)/sz(mb).dx2 + 0.5));
          const int k0 = ks + static_cast<int>(
              floor((zf - 0.5*st.dx - sz(mb).x3min)/sz(mb).dx3 + 0.5));
          for (int kk = 0; kk < nsub; ++kk) {
            const int k = k0 + kk;
            if (k < ks || k > ke) continue;
            for (int jj = 0; jj < nsub; ++jj) {
              const int j = j0 + jj;
              if (j < js || j > je) continue;
              for (int ii = 0; ii < nsub; ++ii) {
                const int i = i0 + ii;
                if (i < is || i > ie) continue;
                VarAccumForce(mA,mB,blend,frac,wA,wB,mb,k,j,i,wsub,vx,vy,vz,
                              need_force,ng,invh1,invh2,invh3,lfx,lfy,lfz,lw);
              }
            }
          }
        }
      }, Kokkos::Sum<Real>(fx), Kokkos::Sum<Real>(fy), Kokkos::Sum<Real>(fz),
         Kokkos::Sum<Real>(wavg));
      f_var[0] = fx; f_var[1] = fy; f_var[2] = fz; w_var = wavg;
    }
  }

  Real v_cov[3] = {0.0, 0.0, 0.0};
  Real f_cov[3] = {0.0, 0.0, 0.0};
  Real w_cov = 0.0;
  if (lam < 1.0) {
    const Real px = p_in[0], py = p_in[1], pz = p_in[2];
    Real cvx = 0.0, cvy = 0.0, cvz = 0.0, cfx = 0.0, cfy = 0.0, cfz = 0.0, cw = 0.0;
    Kokkos::parallel_reduce("nrpic_var_cov_vf", Kokkos::RangePolicy<DevExeSpace>(0, ntot),
    KOKKOS_LAMBDA(const int idx, Real &lvx, Real &lvy, Real &lvz,
                  Real &lfx, Real &lfy, Real &lfz, Real &lw) {
      const int ix = idx % ns;
      const int iy = (idx / ns) % ns;
      const int iz = idx / (ns * ns);
      const Real wt = st.wx[ix]*st.wy[iy]*st.wz[iz]*dx3;
      if (wt <= 0.0) return;
      const Real xf = nrpic::WrapCoord(st.x0[0] + ix*st.dx, dmin[0], dlen[0], per[0]);
      const Real yf = nrpic::WrapCoord(st.x0[1] + iy*st.dx, dmin[1], dlen[1], per[1]);
      const Real zf = nrpic::WrapCoord(st.x0[2] + iz*st.dx, dmin[2], dlen[2], per[2]);
      int mb = -1;
      for (int q = 0; q < st.nnbr; ++q) {
        const int c = st.nbr[q];
        if (xf >= sz(c).x1min && xf < sz(c).x1max &&
            yf >= sz(c).x2min && yf < sz(c).x2max &&
            zf >= sz(c).x3min && zf < sz(c).x3max) {
          mb = c;
          break;
        }
      }
      if (mb < 0) mb = nrpic::FindBlock(sz, nmb, st.mo, xf, yf, zf);
      if (mb < 0) return;

      const Real invh1 = 1.0/sz(mb).dx1, invh2 = 1.0/sz(mb).dx2, invh3 = 1.0/sz(mb).dx3;
      const int kd = lev(mb) - st.lev0;
      if (kd <= 0) {
        int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
        int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
        int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
        i = (i < is) ? is : ((i > ie) ? ie : i);
        j = (j < js) ? js : ((j > je) ? je : j);
        k = (k < ks) ? ks : ((k > ke) ? ke : k);
        VarAccumCovVelForce(mA,mB,blend,frac,wA,wB,mb,k,j,i,wt,px,py,pz,
                            need_force,ng,invh1,invh2,invh3,lvx,lvy,lvz,lfx,lfy,lfz,lw);
      } else {
        const int nsub = 1 << kd;
        const Real wsub = wt/static_cast<Real>(nsub*nsub*nsub);
        const int i0 = is + static_cast<int>(
            floor((xf - 0.5*st.dx - sz(mb).x1min)/sz(mb).dx1 + 0.5));
        const int j0 = js + static_cast<int>(
            floor((yf - 0.5*st.dx - sz(mb).x2min)/sz(mb).dx2 + 0.5));
        const int k0 = ks + static_cast<int>(
            floor((zf - 0.5*st.dx - sz(mb).x3min)/sz(mb).dx3 + 0.5));
        for (int kk = 0; kk < nsub; ++kk) {
          const int k = k0 + kk;
          if (k < ks || k > ke) continue;
          for (int jj = 0; jj < nsub; ++jj) {
            const int j = j0 + jj;
            if (j < js || j > je) continue;
            for (int ii = 0; ii < nsub; ++ii) {
              const int i = i0 + ii;
              if (i < is || i > ie) continue;
              VarAccumCovVelForce(mA,mB,blend,frac,wA,wB,mb,k,j,i,wsub,px,py,pz,
                                  need_force,ng,invh1,invh2,invh3,lvx,lvy,lvz,lfx,lfy,lfz,lw);
            }
          }
        }
      }
    }, Kokkos::Sum<Real>(cvx), Kokkos::Sum<Real>(cvy), Kokkos::Sum<Real>(cvz),
       Kokkos::Sum<Real>(cfx), Kokkos::Sum<Real>(cfy), Kokkos::Sum<Real>(cfz),
       Kokkos::Sum<Real>(cw));
    v_cov[0] = cvx; v_cov[1] = cvy; v_cov[2] = cvz;
    f_cov[0] = cfx; f_cov[1] = cfy; f_cov[2] = cfz;
    w_cov = cw;
  }

  for (int a = 0; a < 3; ++a) {
    v_out[a] = lam*v_var[a] + (1.0 - lam)*v_cov[a];
    f_out[a] = lam*f_var[a] + (1.0 - lam)*f_cov[a];
  }
  if (w_out != nullptr) { *w_out = lam*w_var + (1.0 - lam)*w_cov; }
  return true;
}

void Particles::NrpicVariationalDepositSources() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto tm = pmy_pack->ptmunu->u_tmunu;
  auto m1 = met1;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto lev = pmy_pack->pmb->mb_lev.d_view;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
  const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
  const bool per[3] = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};

  const int np = nprtcl_thispack;
  sum_mw = 0.0;
  for (int n = 0; n < 4; ++n) { dep_sum[n] = 0.0; dep_sum_filt[n] = 0.0; }
  if (np <= 0) return;

  auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
  auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_idata);

  Real tot_e = 0.0, tot_sx = 0.0, tot_sy = 0.0, tot_sz = 0.0;
  for (int p = 0; p < np; ++p) {
    if (ih(PGID, p) < 0) continue;
    const Real mp = rh(IPM, p);
    if (mp <= 0.0) continue;
    const Real xp[3] = {rh(IPX, p), rh(IPY, p), rh(IPZ, p)};
    const Real up[3] = {rh(IPVX, p), rh(IPVY, p), rh(IPVZ, p)};
    VarStencil st;
    if (!BuildVarStencil(pmy_pack, nropt, xp, st)) continue;
    const Real lam = VarHorizonBlend(pmy_pack, st, xp, met1, met1, 1.0);
    Real vp[3] = {0.0, 0.0, 0.0}, f_dum[3] = {0.0, 0.0, 0.0};
    if (lam > 0.0) {
      if (!NrpicVariationalEval(xp, up, met1, met1, 1.0, vp, f_dum, false)) continue;
    }
    const int ns = st.ns;
    const int ntot = ns*ns*ns;
    const Real dx3 = st.dx*st.dx*st.dx;
    const Real vx = vp[0], vy = vp[1], vz = vp[2];
    const Real px = up[0], py = up[1], pz = up[2];

    Real pe = 0.0, psx = 0.0, psy = 0.0, psz = 0.0;
    Kokkos::parallel_reduce("nrpic_var_dep", Kokkos::RangePolicy<DevExeSpace>(0, ntot),
    KOKKOS_LAMBDA(const int idx, Real &le, Real &lsx, Real &lsy, Real &lsz) {
      const int ix = idx % ns;
      const int iy = (idx / ns) % ns;
      const int iz = idx / (ns * ns);
      const Real wt = st.wx[ix]*st.wy[iy]*st.wz[iz]*dx3;
      if (wt <= 0.0) return;
      const Real xf = nrpic::WrapCoord(st.x0[0] + ix*st.dx, dmin[0], dlen[0], per[0]);
      const Real yf = nrpic::WrapCoord(st.x0[1] + iy*st.dx, dmin[1], dlen[1], per[1]);
      const Real zf = nrpic::WrapCoord(st.x0[2] + iz*st.dx, dmin[2], dlen[2], per[2]);
      int mb = -1;
      for (int q = 0; q < st.nnbr; ++q) {
        const int c = st.nbr[q];
        if (xf >= sz(c).x1min && xf < sz(c).x1max &&
            yf >= sz(c).x2min && yf < sz(c).x2max &&
            zf >= sz(c).x3min && zf < sz(c).x3max) {
          mb = c;
          break;
        }
      }
      if (mb < 0) mb = nrpic::FindBlock(sz, nmb, st.mo, xf, yf, zf);
      if (mb < 0) return;

      const Real vol = sz(mb).dx1*sz(mb).dx2*sz(mb).dx3;
      const int kd = lev(mb) - st.lev0;
      if (kd <= 0) {
        int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
        int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
        int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
        i = (i < is) ? is : ((i > ie) ? ie : i);
        j = (j < js) ? js : ((j > je) ? je : j);
        k = (k < ks) ? ks : ((k > ke) ? ke : k);
        VarDepositCell(tm,m1,mb,k,j,i,vol,wt,mp,lam,vx,vy,vz,px,py,pz,le,lsx,lsy,lsz);
      } else {
        const int nsub = 1 << kd;
        const Real wsub = wt/static_cast<Real>(nsub*nsub*nsub);
        const int i0 = is + static_cast<int>(
            floor((xf - 0.5*st.dx - sz(mb).x1min)/sz(mb).dx1 + 0.5));
        const int j0 = js + static_cast<int>(
            floor((yf - 0.5*st.dx - sz(mb).x2min)/sz(mb).dx2 + 0.5));
        const int k0 = ks + static_cast<int>(
            floor((zf - 0.5*st.dx - sz(mb).x3min)/sz(mb).dx3 + 0.5));
        for (int kk = 0; kk < nsub; ++kk) {
          const int k = k0 + kk;
          if (k < ks || k > ke) continue;
          for (int jj = 0; jj < nsub; ++jj) {
            const int j = j0 + jj;
            if (j < js || j > je) continue;
            for (int ii = 0; ii < nsub; ++ii) {
              const int i = i0 + ii;
              if (i < is || i > ie) continue;
              VarDepositCell(tm,m1,mb,k,j,i,vol,wsub,mp,lam,vx,vy,vz,px,py,pz,le,lsx,lsy,lsz);
            }
          }
        }
      }
    }, Kokkos::Sum<Real>(pe), Kokkos::Sum<Real>(psx), Kokkos::Sum<Real>(psy),
       Kokkos::Sum<Real>(psz));

    tot_e += pe; tot_sx += psx; tot_sy += psy; tot_sz += psz;
  }

  sum_mw = tot_e;
  dep_sum[0] = tot_e; dep_sum[1] = tot_sx; dep_sum[2] = tot_sy; dep_sum[3] = tot_sz;
  nrpic::MpiSum({&dep_sum[0], &dep_sum[1], &dep_sum[2], &dep_sum[3]});
  for (int n = 0; n < 4; ++n) { dep_sum_filt[n] = dep_sum[n]; }
}

void Particles::NrpicVariationalPush(Real dt, bool update_tau) {
  const int np = nprtcl_thispack;
  if (np <= 0) return;

  // Apparent-horizon excision list
  int nah = 0;
  Real ahc[4][3], ahr2[4];
  for (int n = 0; n < 4; ++n) {
    ahc[n][0] = ahc[n][1] = ahc[n][2] = 0.0;
    ahr2[n] = 0.0;
  }
  if (nropt.ah_exc_factor > 0.0 && pmy_pack->pz4c != nullptr) {
    for (auto &pah : pmy_pack->pz4c->pfastflow) {
      if (pah->ah_found && nah < 4 && std::isfinite(pah->rr_min) &&
          pah->rr_min > 0.0 && pah->rr_min < 4.0*pah->initial_radius) {
        ahc[nah][0] = pah->center[0];
        ahc[nah][1] = pah->center[1];
        ahc[nah][2] = pah->center[2];
        ahr2[nah] = SQR(nropt.ah_exc_factor*pah->rr_min);
        ++nah;
      }
    }
  }

  auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
  auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_idata);
  const Real tol = nropt.tol;
  const int maxit = nropt.maxit;
  const Real alpha_exc = nropt.alpha_exc;
  auto sz_h = pmy_pack->pmb->mb_size.h_view;
  const int gids = pmy_pack->gids;
  auto &indcs = pmy_pack->pmesh->mb_indcs;

  int nun = 0, mxit = 0;
  for (int p = 0; p < np; ++p) {
    if (ih(PGID, p) < 0) continue;
    if (rh(IPM, p) < 0.0) continue;  // skip delayed null rays
    const Real x0[3] = {rh(IPX, p), rh(IPY, p), rh(IPZ, p)};
    const Real p0[3] = {rh(IPVX, p), rh(IPVY, p), rh(IPVZ, p)};

    bool excise = false;
    int code = -2;
    if (update_tau) {
      for (int n = 0; n < nah; ++n) {
        const Real d2 = SQR(x0[0] - ahc[n][0]) + SQR(x0[1] - ahc[n][1]) +
                        SQR(x0[2] - ahc[n][2]);
        if (d2 < ahr2[n]) { code = -3; excise = true; }
      }
      if (!excise && alpha_exc > 0.0) {
        const int mo = ih(PGID, p) - gids;
        if (mo >= 0 && mo < pmy_pack->nmb_thispack) {
          int i = indcs.is + static_cast<int>(std::floor((x0[0] - sz_h(mo).x1min)/sz_h(mo).dx1));
          int j = indcs.js + static_cast<int>(std::floor((x0[1] - sz_h(mo).x2min)/sz_h(mo).dx2));
          int k = indcs.ks + static_cast<int>(std::floor((x0[2] - sz_h(mo).x3min)/sz_h(mo).dx3));
          i = std::max(indcs.is, std::min(indcs.ie, i));
          j = std::max(indcs.js, std::min(indcs.je, j));
          k = std::max(indcs.ks, std::min(indcs.ke, k));
          auto m0 = met0;
          Real alpc = 1.0;
          Kokkos::parallel_reduce("nrpic_var_alp", Kokkos::RangePolicy<DevExeSpace>(0, 1),
          KOKKOS_LAMBDA(const int, Real &la) { la = m0(mo, NRM_ALP, k, j, i); },
          Kokkos::Min<Real>(alpc));
          if (alpc < alpha_exc) { code = -2; excise = true; }
        }
      }
    }
    if (excise) {
      ih(PGID, p) = code;
      continue;
    }

    // Symplectic implicit midpoint step using exact Variational GR-PIC RHS
    Real v0[3] = {0.0, 0.0, 0.0}, f0[3] = {0.0, 0.0, 0.0};
    if (!NrpicVariationalEval(x0, p0, met0, met1, 0.0, v0, f0, true)) {
      if (update_tau) { ih(PGID, p) = -4; }
      continue;
    }
    Real x1[3] = {x0[0] + dt*v0[0], x0[1] + dt*v0[1], x0[2] + dt*v0[2]};
    Real p1[3] = {p0[0] + dt*f0[0], p0[1] + dt*f0[1], p0[2] + dt*f0[2]};
    Real vm[3] = {v0[0], v0[1], v0[2]}, fm[3] = {f0[0], f0[1], f0[2]};
    Real wm = 1.0;
    int it = 0;
    bool conv = false;
    while (it < maxit) {
      ++it;
      const Real xb[3] = {0.5*(x0[0] + x1[0]), 0.5*(x0[1] + x1[1]), 0.5*(x0[2] + x1[2])};
      const Real pb[3] = {0.5*(p0[0] + p1[0]), 0.5*(p0[1] + p1[1]), 0.5*(p0[2] + p1[2])};
      if (!NrpicVariationalEval(xb, pb, met0, met1, 0.5, vm, fm, true, &wm)) {
        break;
      }
      Real err = 0.0;
      for (int a = 0; a < 3; ++a) {
        const Real xn = x0[a] + dt*vm[a];
        const Real pn = p0[a] + dt*fm[a];
        err = std::max(err, std::max(std::fabs(xn - x1[a]), std::fabs(pn - p1[a])));
        x1[a] = xn;
        p1[a] = pn;
      }
      if (err < tol) { conv = true; break; }
    }
    if (!conv) { ++nun; }
    mxit = std::max(mxit, it);
    const Real chk = x1[0] + x1[1] + x1[2] + p1[0] + p1[1] + p1[2];
    if (!std::isfinite(chk)) {
      if (update_tau) { ih(PGID, p) = -4; }
    } else {
      rh(IPX, p) = x1[0]; rh(IPY, p) = x1[1]; rh(IPZ, p) = x1[2];
      rh(IPVX, p) = p1[0]; rh(IPVY, p) = p1[1]; rh(IPVZ, p) = p1[2];
      if (update_tau && wm > 0.0) { rh(IPTAU, p) += dt/wm; }
    }
  }
  if (update_tau) {
    push_unconverged = nun;
    push_maxit = mxit;
  }
  Kokkos::deep_copy(prtcl_rdata, rh);
  Kokkos::deep_copy(prtcl_idata, ih);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicDepositSources
//! \brief deposits the ADM matter sources of all particles onto the mesh with the
//! first-order (cloud-in-cell) shape,
//!   E = sum m W S/(sqrt(gamma) dV),  S_i = sum m u_i S/(...),  S_ij = sum m u_i u_j S/(W ...).
//! Each particle is represented on a single refinement level, the finest among the
//! MeshBlocks that own its eight nearest cell centres, and the part of its cloud that
//! falls into a coarser MeshBlock is accumulated in the coarse cell that contains the
//! (virtual) fine cell.  The weights of a particle therefore sum to one over the leaf
//! cells of the mesh and the volume integrals of the sources equal the particle sums.
//! With <particles> deposit_max_level the representation level is capped: where the
//! mesh is finer than the cap, the cloud keeps the cell size of the cap level and its
//! density is spread uniformly over the leaf cells inside each lattice cell.  The
//! sums are conserved in the same way, and the particle size no longer shrinks with
//! the mesh, which matters when there are fewer particles than fine cells.
//! With deposit_adaptive the cap of each particle follows the local particle density:
//! it is the finest level, between deposit_min_level and deposit_max_level, whose cells
//! contain at least deposit_ppc particles at the coordinate density of the previous
//! deposit.

void Particles::NrpicDepositSources() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto tm = pmy_pack->ptmunu->u_tmunu;
  // With the adaptive level cap, the coordinate density sqrt(gamma) E of the previous
  // deposit selects the representation level of each particle.  It is not available
  // for the first deposit on a new mesh, which then uses the lowest allowed level.
  const bool adaptive = nropt.deposit_adaptive;
  const bool have_prev = adaptive && e_prev_valid;
  auto ep = e_prev;
  if (have_prev) {
    auto mm = met1;
    const bool already_dens = tm_is_densitized;
    const int nb1 = pmy_pack->nmb_thispack - 1;
    const int isk = indcs.is, jsk = indcs.js, ksk = indcs.ks;
    par_for("nrpic_eprev", DevExeSpace(), 0, nb1, indcs.ks, indcs.ke, indcs.js, indcs.je,
            indcs.is, indcs.ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (already_dens) {
        ep(m,k-ksk,j-jsk,i-isk) = tm(m,Tmunu::I_Tmunu_E,k,j,i);
      } else {
        const Real det = adm::SpatialDet(mm(m,NRM_GXX,k,j,i), mm(m,NRM_GXY,k,j,i),
                                         mm(m,NRM_GXZ,k,j,i), mm(m,NRM_GYY,k,j,i),
                                         mm(m,NRM_GYZ,k,j,i), mm(m,NRM_GZZ,k,j,i));
        ep(m,k-ksk,j-jsk,i-isk) = tm(m,Tmunu::I_Tmunu_E,k,j,i)*sqrt(det);
      }
    });
  }
  tm_is_densitized = false;
  Kokkos::deep_copy(DevExeSpace(), tm, 0.0);
  sum_mw = 0.0;
  for (int n=0; n<4; ++n) { dep_sum[n] = 0.0; }
  if (nropt.variational_pic && !nropt.newton) {
    NrpicVariationalDepositSources();
    e_prev_valid = true;
    return;
  }
  // where the clouds are added: atomically into tm, or (threaded build, deposit_threads
  // = private) into one copy of tm per thread, summed after the loop
  const nrpic::DepositTarget dep = thread_dep.Begin(tm);

  const int np = nprtcl_thispack;
  auto pr = prtcl_rdata;
  auto pi = prtcl_idata;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto lev = pmy_pack->pmb->mb_lev.d_view;
  const int gids = pmy_pack->gids;
  const int nmb = pmy_pack->nmb_thispack;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const Real gmin[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min, pm->mesh_size.x3min};
  auto m1 = met1;
  // finest and coarsest (logical) levels on which a particle cloud is represented
  const int lcap_max = pm->root_level + nropt.deposit_max_level;
  const int lcap_min = pm->root_level + nropt.deposit_min_level;
  const int root_lev = pm->root_level;
  const Real ppc_target = nropt.deposit_ppc;
  const int max_coarsen = nropt.deposit_max_coarsen;
  const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
  const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
  const bool per[3] = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};
  const int nb = nropt.deposit_shape + 1;              // cells per direction of a cloud
  const bool newton = nropt.newton;      // Newtonian mode: rest mass instead of energy
  const bool bianchi_flux = nropt.filter_bianchi_flux && !newton;
  const bool fine_shape = nropt.deposit_fine;   // coarse clouds sampled on leaf cells
  // ... for the linear cloud by the integrals of its assignment function over the leaf
  // cells, which needs the lattice cells next to those of the cloud as well
  const bool fine_lin = fine_shape && (nb == 2);
  const int nx = fine_lin ? 1 : 0;
  const int ns = nb + 2*nx;
  const bool emv_on = emv.on;
  const Real emv_freeze_alpha = emv_on ? emv.freeze_alpha : 0.0;
  const Real emv_freeze_chi   = emv_on ? emv.freeze_chi   : 0.0;
  // several ranks (nrpic_mpi.cpp): table of all MeshBlocks, and the Lorentz factor and
  // level of each cloud, kept for the part of the deposit that crosses rank boundaries
  const bool mrank = nr_multirank;
  if (mrank && static_cast<int>(dep_aux.extent(1)) < np) {
    Kokkos::realloc(dep_aux, 2, np);
  }
  auto daux = dep_aux;
  auto gbx = gb_ext;
  auto gbl = gb_lr;
  const int gnmb = gb_nmb;

  nrpic::MeshMetric proto;
  proto.interp = nropt.interp_mode;
  proto.m1 = nropt.interp_bspline ? met1s : met1;
  proto.m0 = proto.m1;
  proto.is_static = true;
  proto.ist[0] = is; proto.ist[1] = js; proto.ist[2] = ks;
  proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
  proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
  proto.ncell[2] = indcs.nx3 + 2*indcs.ng;

  const bool emri_eff_src = (nropt.emri_puncture && nropt.emri_effective_source && !newton);
  const int emri_ptag = nropt.emri_punc_tag;
  nrpic::EmriPunctureData emri_punc;
  if (emri_eff_src) {
    BuildEmriPunctureData(pmy_pack, this, met1, emri_punc);
  }

  if (np > 0) {
    Real smw = 0.0;
    Kokkos::parallel_reduce("nrpic_deposit", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, Real &lsmw) {
      const int mo = pi(PGID,p) - gids;
      if (mo < 0 || mo >= nmb) {
        if (mrank) { daux(0,p) = 0.0; daux(1,p) = 0.0; }
        return;
      }
      const Real xp[3] = {pr(IPX,p), pr(IPY,p), pr(IPZ,p)};
      const Real up[3] = {pr(IPVX,p), pr(IPVY,p), pr(IPVZ,p)};
      const Real mp = pr(IPM,p);
      if (mp <= 0.0) {
        if (mrank) { daux(0,p) = 0.0; daux(1,p) = 0.0; }
        return;        // null particles and tracers carry no sources
      }
      if (emri_eff_src && emri_punc.active &&
          (emri_ptag < 0 || pi(PTAG, p) == emri_ptag)) {
        if (mrank) { daux(0,p) = 0.0; daux(1,p) = 0.0; }
        return;  // deposited below with C^4 proper-metric Wendland effective source
      }

      // Lorentz factor from the metric reconstructed at the particle
      nrpic::MeshMetric met = proto;
      met.m = mo;
      met.xmin[0] = sz(mo).x1min; met.xmin[1] = sz(mo).x2min; met.xmin[2] = sz(mo).x3min;
      met.idx[0] = 1.0/sz(mo).dx1; met.idx[1] = 1.0/sz(mo).dx2;
      met.idx[2] = 1.0/sz(mo).dx3;
      nrpic::AdmPoint ap;
      met(1, xp, ap);
      if (emv_on && (emv_freeze_alpha > 0.0 || emv_freeze_chi > 0.0)) {
        bool frozen = (emv_freeze_alpha > 0.0 && ap.alp < emv_freeze_alpha);
        if (!frozen && emv_freeze_chi > 0.0) {
          const Real det_g = adm::SpatialDet(ap.g[0][0], ap.g[0][1], ap.g[0][2],
                                             ap.g[1][1], ap.g[1][2], ap.g[2][2]);
          const Real chi_p = (det_g > 0.0) ? pow(det_g, -1.0 / 3.0) : 0.0;
          if (chi_p < emv_freeze_chi) { frozen = true; }
        }
        if (frozen) {
          if (mrank) { daux(0,p) = 0.0; daux(1,p) = 0.0; }
          return;
        }
      }
      Real gi[3][3], uup[3];
      nrpic::Inv3Sym(ap.g, gi);
      const Real wrel = nrpic::LorentzFactor(gi, up, uup);
      const Real W = newton ? 1.0 : wrel;
      lsmw += mp*W;

      Real q[Tmunu::N_Tmunu];
      if (bianchi_flux) {
        // Deposit coordinate-frame flux moments (mW, mW v^i, mW v^i v^j) where
        // v^i = dx^i/dt = (alpha/W) u^i - beta^i at the particle position.
        // Filtering these linearly and reconstructing S_i, S_ij via the cell-local
        // ADM metric (alpha, beta^i, gamma_ij) in NrpicNormalizeDensitizedSources
        // makes the ADM energy and momentum flux divergences cancel identically:
        //   d_t(sqrt(g) E) + d_i[sqrt(g)(alpha S^i - beta^i E)] = m dW/dt W_sigma.
        const Real mW = mp * W;
        const Real vp[3] = {
          (ap.alp/W)*uup[0] - ap.beta[0],
          (ap.alp/W)*uup[1] - ap.beta[1],
          (ap.alp/W)*uup[2] - ap.beta[2]
        };
        q[Tmunu::I_Tmunu_E]   = mW;
        q[Tmunu::I_Tmunu_Sx]  = mW * vp[0];
        q[Tmunu::I_Tmunu_Sy]  = mW * vp[1];
        q[Tmunu::I_Tmunu_Sz]  = mW * vp[2];
        q[Tmunu::I_Tmunu_Sxx] = mW * vp[0] * vp[0];
        q[Tmunu::I_Tmunu_Sxy] = mW * vp[0] * vp[1];
        q[Tmunu::I_Tmunu_Sxz] = mW * vp[0] * vp[2];
        q[Tmunu::I_Tmunu_Syy] = mW * vp[1] * vp[1];
        q[Tmunu::I_Tmunu_Syz] = mW * vp[1] * vp[2];
        q[Tmunu::I_Tmunu_Szz] = mW * vp[2] * vp[2];
      } else {
        q[Tmunu::I_Tmunu_Sxx] = mp*up[0]*up[0]/W;
        q[Tmunu::I_Tmunu_Sxy] = mp*up[0]*up[1]/W;
        q[Tmunu::I_Tmunu_Sxz] = mp*up[0]*up[2]/W;
        q[Tmunu::I_Tmunu_Syy] = mp*up[1]*up[1]/W;
        q[Tmunu::I_Tmunu_Syz] = mp*up[1]*up[2]/W;
        q[Tmunu::I_Tmunu_Szz] = mp*up[2]*up[2]/W;
        q[Tmunu::I_Tmunu_E]   = mp*W;
        q[Tmunu::I_Tmunu_Sx]  = mp*up[0];
        q[Tmunu::I_Tmunu_Sy]  = mp*up[1];
        q[Tmunu::I_Tmunu_Sz]  = mp*up[2];
      }

      // (1) deposition level: the finest level among the owners of the eight nearest
      //     cell centres of the lattice at the level of the particle's own MeshBlock,
      //     but no finer than the cap lcap
      const int lev0 = lev(mo);
      Real h[3] = {sz(mo).dx1, sz(mo).dx2, sz(mo).dx3};
      // level cap of this particle: fixed, or the finest level whose cells hold at
      // least ppc_target particles at the local density of the previous deposit
      int lcap = lcap_max;
      if (adaptive) {
        lcap = lcap_min;
        if (have_prev) {
          int i = is + static_cast<int>(floor((xp[0] - sz(mo).x1min)/h[0]));
          int j = js + static_cast<int>(floor((xp[1] - sz(mo).x2min)/h[1]));
          int k = ks + static_cast<int>(floor((xp[2] - sz(mo).x3min)/h[2]));
          i = (i < is) ? is : ((i > ie) ? ie : i);
          j = (j < js) ? js : ((j > je) ? je : j);
          k = (k < ks) ? ks : ((k > ke) ? ke : k);
          const Real nc = ep(mo,k-ks,j-js,i-is);
          if (nc > 0.0) {
            // smallest admissible cell size, and the finest level that respects it
            const Real dmin = cbrt(ppc_target*mp*W/nc);
            const Real droot = h[0]*static_cast<Real>(1 << (lev0 - root_lev));
            int lv = root_lev + static_cast<int>(floor(log2(droot/dmin)));
            lv = (lv < lcap_min) ? lcap_min : lv;
            lv = (lv > lcap_max) ? lcap_max : lv;
            lcap = lv;
          }
        }
      }
      // the cloud is at most max_coarsen levels coarser than the particle's own
      // MeshBlock: the mesh is refined to resolve the metric, and a cloud many cells
      // wide would spread a particle's energy and covariant momentum over a region
      // across which the metric changes
      if (lcap < lev0 - max_coarsen) { lcap = lev0 - max_coarsen; }
      int ldep = lev0;
      if (lev0 > lcap) {
        const Real fac = static_cast<Real>(1 << (lev0 - lcap));
        h[0] *= fac; h[1] *= fac; h[2] *= fac;
        ldep = lcap;
      } else {
        int lmax = lev0;
        Real xb0[3];
        for (int d=0; d<3; ++d) {
          Real xi = (xp[d] - gmin[d])/h[d] - 0.5;
          Real fl = (nb == 3) ? floor(xi + 0.5) - 1.0
                              : ((nb == 4) ? floor(xi) - 1.0 : floor(xi));
          xb0[d] = gmin[d] + (fl + 0.5)*h[d];
        }
        for (int c=0; c<nb*nb*nb; ++c) {
          const int c1 = c % nb, c2 = (c/nb) % nb, c3 = c/(nb*nb);
          Real xf = nrpic::WrapCoord(xb0[0] + c1*h[0], dmin[0], dlen[0], per[0]);
          Real yf = nrpic::WrapCoord(xb0[1] + c2*h[1], dmin[1], dlen[1], per[1]);
          Real zf = nrpic::WrapCoord(xb0[2] + c3*h[2], dmin[2], dlen[2], per[2]);
          int mb = nrpic::FindBlock(sz, nmb, mo, xf, yf, zf);
          if (mb >= 0) { lmax = (lev(mb) > lmax) ? lev(mb) : lmax; }
          if (mb < 0 && mrank) {      // several ranks: a MeshBlock of another rank
            const int g = nrpic::FindBlockGlobal(gbx, gnmb, xf, yf, zf);
            if (g >= 0) { lmax = (gbl(g,0) > lmax) ? gbl(g,0) : lmax; }
          }
        }
        lmax = (lmax > lcap) ? lcap : lmax;
        if (lmax > lev0) {
          const Real fac = 1.0/static_cast<Real>(1 << (lmax - lev0));
          h[0] *= fac; h[1] *= fac; h[2] *= fac;
        }
        ldep = lmax;
      }
      if (mrank) {                    // several ranks: kept for NrpicMpiDepositRemote
        daux(0,p) = wrel;
        daux(1,p) = static_cast<Real>(ldep - lev0);
      }
      // (2) weights of the cloud on the lattice of the deposition level: B-splines of
      //     degree one (cloud in cell, two cells per direction), two (triangular shaped
      //     cloud, three cells) or three (piecewise cubic, four cells)
      // gs: derivative of each weight with respect to the position of its lattice cell,
      // in lattice cells (used by deposit_fine_shape only)
      // sdl: linear cloud, offset of the particle from the centre of the first lattice
      // cell of its cloud, in lattice cells (used by deposit_fine_shape only)
      Real xb[3], wt[3][4], gs[3][4];
      Real sdl[3] = {0.0, 0.0, 0.0};
      for (int d=0; d<3; ++d) {
        Real xi = (xp[d] - gmin[d])/h[d] - 0.5;
        if (nb == 3) {
          Real fl = floor(xi + 0.5);
          Real dd = xi - fl;
          wt[d][0] = 0.5*SQR(0.5 - dd);
          wt[d][1] = 0.75 - dd*dd;
          wt[d][2] = 0.5*SQR(0.5 + dd);
          wt[d][3] = 0.0;
          gs[d][0] = 0.5 - dd;
          gs[d][1] = 2.0*dd;
          gs[d][2] = -(0.5 + dd);
          gs[d][3] = 0.0;
          xb[d] = gmin[d] + (fl - 0.5)*h[d];
        } else if (nb == 4) {
          Real fl = floor(xi);
          Real sd = xi - fl;
          wt[d][0] = (1.0 - sd)*(1.0 - sd)*(1.0 - sd)/6.0;
          wt[d][1] = (3.0*sd*sd*sd - 6.0*sd*sd + 4.0)/6.0;
          wt[d][2] = (-3.0*sd*sd*sd + 3.0*sd*sd + 3.0*sd + 1.0)/6.0;
          wt[d][3] = sd*sd*sd/6.0;
          gs[d][0] = 0.5*(1.0 - sd)*(1.0 - sd);
          gs[d][1] = 2.0*sd - 1.5*sd*sd;
          gs[d][2] = -2.0*(1.0 - sd) + 1.5*(1.0 - sd)*(1.0 - sd);
          gs[d][3] = -0.5*sd*sd;
          xb[d] = gmin[d] + (fl - 0.5)*h[d];
        } else {
          Real fl = floor(xi);
          Real sd = xi - fl;
          wt[d][0] = 1.0 - sd;
          wt[d][1] = sd;
          wt[d][2] = 0.0;
          wt[d][3] = 0.0;
          gs[d][0] = 1.0;
          gs[d][1] = -1.0;
          gs[d][2] = 0.0;
          gs[d][3] = 0.0;
          sdl[d] = sd;
          xb[d] = gmin[d] + (fl + 0.5)*h[d];
        }
      }
      // lattice cells visited: those of the cloud (c1, c2, c3 from 0 to nb-1); with
      // deposit_fine_shape and the linear cloud one more on either side (index -1 and
      // nb), which carry no weight but whose leaf cells get shares that sum to zero
      for (int c=0; c<ns*ns*ns; ++c) {
        const int c1 = c % ns - nx, c2 = (c/ns) % ns - nx, c3 = c/(ns*ns) - nx;
        const bool own = (c1 >= 0 && c1 < nb && c2 >= 0 && c2 < nb && c3 >= 0 && c3 < nb);
        // centre of the lattice cell, wrapped into the mesh in periodic directions
        const Real xf = nrpic::WrapCoord(xb[0] + c1*h[0], dmin[0], dlen[0], per[0]);
        const Real yf = nrpic::WrapCoord(xb[1] + c2*h[1], dmin[1], dlen[1], per[1]);
        const Real zf = nrpic::WrapCoord(xb[2] + c3*h[2], dmin[2], dlen[2], per[2]);
        const Real w = own ? wt[0][c1]*wt[1][c2]*wt[2][c3] : 0.0;
        // (3) leaf cells covered by this (real or virtual) lattice cell.  A lattice
        //     cell lies inside a single MeshBlock.
        const int mb = nrpic::FindBlock(sz, nmb, mo, xf, yf, zf);
        if (mb < 0) continue;
        const int kd = lev(mb) - ldep;
        if (kd <= 0) {
          if (!own) continue;       // a cell beside the cloud holds nothing of it
          // leaf at the deposition level or coarser: the leaf cell containing the cell
          int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
          int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
          int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
          i = (i < is) ? is : ((i > ie) ? ie : i);
          j = (j < js) ? js : ((j > je) ? je : j);
          k = (k < ks) ? ks : ((k > ke) ? ke : k);
          const Real wv = w/(sz(mb).dx1*sz(mb).dx2*sz(mb).dx3);
          for (int n=0; n<Tmunu::N_Tmunu; ++n) {
            dep.Add(mb, n, k, j, i, wv*q[n]);
          }
        } else {
          // finer leaves: the same density in every leaf cell inside the lattice cell
          const int nsub = 1 << kd;
          const Real wv = w/(h[0]*h[1]*h[2]);
          const int i0 = is + static_cast<int>(
              floor((xf - 0.5*h[0] - sz(mb).x1min)/sz(mb).dx1 + 0.5));
          const int j0 = js + static_cast<int>(
              floor((yf - 0.5*h[1] - sz(mb).x2min)/sz(mb).dx2 + 0.5));
          const int k0 = ks + static_cast<int>(
              floor((zf - 0.5*h[2] - sz(mb).x3min)/sz(mb).dx3 + 0.5));
          if (fine_shape && nsub <= 32) {
            // <particles> deposit_fine_shape: inside a lattice cell of the cloud the
            // weight follows the assignment function instead of being the same in every
            // leaf cell.
            // Quadratic and cubic clouds: to first order about the centre of the lattice
            // cell, w + (dw/dx)(x - x_c).  The leaf cells lie symmetrically about that
            // centre, so their weights sum to the weight of the lattice cell and the
            // sums are conserved as before; the slopes of the clouds of a regular
            // lattice cancel like their weights add to one, so a uniform distribution
            // stays uniform; and the deposited density of a smooth distribution is
            // correct to second order on the fine cells (no staircase at the cell size
            // of the cloud).
            // Linear cloud: its assignment function, the tent centred on the particle,
            // has a kink at the particle, and the slope of a whole lattice cell would
            // flip when the particle passes the centre of that cell (a quarter of the
            // particle would change its leaf cell at once).  Instead a leaf cell gets
            // the integral of the tent over it, plus the same amount in every leaf cell
            // of the lattice cell such that they sum to the weight of the lattice cell:
            // continuous in the position of the particle, conservative and uniform for
            // a regular lattice as above.  The tent reaches half a cell into the
            // lattice cells beside the cloud, which are therefore visited as well.
            // The weight of a single cloud can turn slightly negative at its edge.
            Real wf[3][32];
            const int cc[3] = {c1, c2, c3};
            const Real rsub = 1.0/static_cast<Real>(nsub);
            bool empty = false;
            for (int d=0; d<3; ++d) {
              if (fine_lin) {
                // u: particle minus centre of the lattice cell, in lattice cells
                const Real u = sdl[d] - static_cast<Real>(cc[d]);
                if (u <= -1.5 || u >= 1.5) { empty = true; break; }
                const Real wd = (cc[d] >= 0 && cc[d] < nb) ? wt[d][cc[d]] : 0.0;
                const Real f0 = NrpicTentCdf(-0.5 - u);
                const Real shift = (wd - (NrpicTentCdf(0.5 - u) - f0))*rsub;
                Real fa = f0;
                for (int s=0; s<nsub; ++s) {
                  const Real fb = NrpicTentCdf(-0.5 - u + static_cast<Real>(s+1)*rsub);
                  wf[d][s] = (fb - fa) + shift;
                  fa = fb;
                }
              } else {
                for (int s=0; s<nsub; ++s) {
                  const Real xis = (static_cast<Real>(s) + 0.5)*rsub - 0.5;
                  wf[d][s] = (wt[d][cc[d]] + gs[d][cc[d]]*xis)*rsub;
                }
              }
            }
            if (empty) continue;
            const Real ivf = 1.0/(sz(mb).dx1*sz(mb).dx2*sz(mb).dx3);
            for (int kk=0; kk<nsub; ++kk) {
              const int k = k0 + kk;
              if (k < ks || k > ke) continue;
              for (int jj=0; jj<nsub; ++jj) {
                const int j = j0 + jj;
                if (j < js || j > je) continue;
                for (int ii=0; ii<nsub; ++ii) {
                  const int i = i0 + ii;
                  if (i < is || i > ie) continue;
                  const Real wfv = wf[0][ii]*wf[1][jj]*wf[2][kk]*ivf;
                  for (int n=0; n<Tmunu::N_Tmunu; ++n) {
                    dep.Add(mb, n, k, j, i, wfv*q[n]);
                  }
                }
              }
            }
            continue;
          }
          if (!own) continue;
          for (int kk=0; kk<nsub; ++kk) {
            const int k = k0 + kk;
            if (k < ks || k > ke) continue;
            for (int jj=0; jj<nsub; ++jj) {
              const int j = j0 + jj;
              if (j < js || j > je) continue;
              for (int ii=0; ii<nsub; ++ii) {
                const int i = i0 + ii;
                if (i < is || i > ie) continue;
                for (int n=0; n<Tmunu::N_Tmunu; ++n) {
                  dep.Add(mb, n, k, j, i, wv*q[n]);
                }
              }
            }
          }
        }
      }
    }, Kokkos::Sum<Real>(smw));
    sum_mw = smw;
  }
  thread_dep.End(dep);
  // Optional C^4 proper-metric Wendland effective source for EMRI puncture secondary
  if (emri_eff_src && emri_punc.active) {
    Real gi_bg[3][3], uup_bg[3];
    nrpic::Inv3Sym(emri_punc.g_dd, gi_bg);
    const Real W_p = nrpic::LorentzFactor(gi_bg, emri_punc.u, uup_bg);
    const Real iW_p = 1.0 / fmax(W_p, 1.0e-300);
    const Real mp_p = emri_punc.mass;
    Real q_p[Tmunu::N_Tmunu];
    q_p[Tmunu::I_Tmunu_E]   = mp_p * W_p;
    q_p[Tmunu::I_Tmunu_Sx]  = mp_p * emri_punc.u[0];
    q_p[Tmunu::I_Tmunu_Sy]  = mp_p * emri_punc.u[1];
    q_p[Tmunu::I_Tmunu_Sz]  = mp_p * emri_punc.u[2];
    q_p[Tmunu::I_Tmunu_Sxx] = mp_p * emri_punc.u[0]*emri_punc.u[0]*iW_p;
    q_p[Tmunu::I_Tmunu_Sxy] = mp_p * emri_punc.u[0]*emri_punc.u[1]*iW_p;
    q_p[Tmunu::I_Tmunu_Sxz] = mp_p * emri_punc.u[0]*emri_punc.u[2]*iW_p;
    q_p[Tmunu::I_Tmunu_Syy] = mp_p * emri_punc.u[1]*emri_punc.u[1]*iW_p;
    q_p[Tmunu::I_Tmunu_Syz] = mp_p * emri_punc.u[1]*emri_punc.u[2]*iW_p;
    q_p[Tmunu::I_Tmunu_Szz] = mp_p * emri_punc.u[2]*emri_punc.u[2]*iW_p;
    const int n1_e = indcs.nx1, n2_e = indcs.nx2, n3_e = indcs.nx3;
    const int ncell_e = nmb * n3_e * n2_e * n1_e;
    const Real inv_ro2 = 1.0 / fmax(emri_punc.r_out * emri_punc.r_out, 1.0e-24);
    Real wsum = 0.0;
    if (ncell_e > 0) {
      Kokkos::parallel_reduce("nrpic_emri_wnorm", Kokkos::RangePolicy<DevExeSpace>(0, ncell_e),
      KOKKOS_LAMBDA(const int idx, Real &lw) {
        int m = idx / (n3_e * n2_e * n1_e);
        int rem = idx - m * (n3_e * n2_e * n1_e);
        int k = ks + rem / (n2_e * n1_e);
        rem -= (k - ks) * (n2_e * n1_e);
        int j = js + rem / n1_e;
        int i = is + rem - (j - js) * n1_e;
        const Real dx[3] = {
          sz(m).x1min + (i - is + 0.5)*sz(m).dx1 - emri_punc.z[0],
          sz(m).x2min + (j - js + 0.5)*sz(m).dx2 - emri_punc.z[1],
          sz(m).x3min + (k - ks + 0.5)*sz(m).dx3 - emri_punc.z[2]
        };
        Real s2 = 0.0;
        for (int a = 0; a < 3; ++a) {
          for (int b = 0; b < 3; ++b) { s2 += emri_punc.M_dd[a][b]*dx[a]*dx[b]; }
        }
        const Real t2 = s2 * inv_ro2;
        if (t2 < 1.0) {
          const Real om = 1.0 - t2;
          const Real ker = om*om*om*om*om;  // C^4 positive compact Wendland-type kernel
          lw += ker * sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
        }
      }, Kokkos::Sum<Real>(wsum));
    }
    nrpic::MpiSum({&wsum});
    if (wsum > 1.0e-300) {
      const Real inv_wsum = 1.0 / wsum;
      if (ncell_e > 0) {
        par_for("nrpic_emri_wdep", DevExeSpace(), 0, ncell_e - 1, KOKKOS_LAMBDA(const int idx) {
          int m = idx / (n3_e * n2_e * n1_e);
          int rem = idx - m * (n3_e * n2_e * n1_e);
          int k = ks + rem / (n2_e * n1_e);
          rem -= (k - ks) * (n2_e * n1_e);
          int j = js + rem / n1_e;
          int i = is + rem - (j - js) * n1_e;
          const Real dx[3] = {
            sz(m).x1min + (i - is + 0.5)*sz(m).dx1 - emri_punc.z[0],
            sz(m).x2min + (j - js + 0.5)*sz(m).dx2 - emri_punc.z[1],
            sz(m).x3min + (k - ks + 0.5)*sz(m).dx3 - emri_punc.z[2]
          };
          Real s2 = 0.0;
          for (int a = 0; a < 3; ++a) {
            for (int b = 0; b < 3; ++b) { s2 += emri_punc.M_dd[a][b]*dx[a]*dx[b]; }
          }
          const Real t2 = s2 * inv_ro2;
          if (t2 < 1.0) {
            const Real om = 1.0 - t2;
            const Real wv = om*om*om*om*om * inv_wsum;
            for (int n = 0; n < Tmunu::N_Tmunu; ++n) {
              tm(m, n, k, j, i) += wv * q_p[n];
            }
          }
        });
      }
      if (!mrank || global_variable::my_rank == 0) {
        sum_mw += mp_p * W_p;
      }
    }
  }
  if (pusher == ParticlesPusher::nrpic_vlasov &&
      !(vlv != nullptr && vlv->opt.packet_mode)) {
    NrpicVlasovDepositLoop(tm, sum_mw);
  }
  if (nr_multirank) { NrpicMpiDepositRemote(); }     // several ranks: clouds across them

  // Compensation of the cloud (deposit_comp_c = c > 0): one pass (-c, 1+2c, -c)^3 over
  // the deposited densities.  A cloud of second moment s^2 dx^2 per direction lowers a
  // wave of wavenumber k by the factor 1 - s^2 (k dx)^2/2; the pass has the response
  // 1 + 4c sin^2(k dx/2), so c = s^2/2 (1/12, 1/8, 1/6 for the linear, quadratic and
  // cubic cloud) leaves the density of a long wave correct to fourth order in dx.  The
  // pass acts here, on the densities per coordinate volume that the clouds were summed
  // into, and not on the sources: the division by sqrt(gamma) that follows is local, so
  // a pass after it would leave the part of the density that follows sqrt(gamma)
  // smoothed.
  if (nropt.deposit_comp_c > 0.0) {
    if ((nropt.deposit_comp_limit > 0.0 || nropt.deposit_comp_c2 != 0.0) &&
        pmy_pack->pmesh->three_d) {
      NrpicCompensateLimited(nropt.deposit_comp_c, nropt.deposit_comp_c2,
                             nropt.deposit_comp_limit);
    } else {
      NrpicFilterPass(1.0 + 2.0*nropt.deposit_comp_c, -nropt.deposit_comp_c);
    }
  }

  // divide by sqrt(gamma) at the receiving cell (deferred until after NrpicFilterSources when
  // filter_densitized is true); accumulate the proper-volume integrals of E and S_i.
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int ncell = nmb*n3*n2*n1;
  Real se = 0.0, sx = 0.0, sy = 0.0, szz = 0.0;
  Kokkos::parallel_reduce("nrpic_depsum", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
  KOKKOS_LAMBDA(const int idx, Real &lse, Real &lsx, Real &lsy, Real &lsz) {
    int m = idx/(n3*n2*n1);
    int rem = idx - m*(n3*n2*n1);
    int k = rem/(n2*n1);
    rem -= k*(n2*n1);
    int j = rem/n1;
    int i = rem - j*n1;
    k += ks; j += js; i += is;
    const Real vol = sz(m).dx1*sz(m).dx2*sz(m).dx3;
    lse += tm(m,Tmunu::I_Tmunu_E,k,j,i)*vol;
    lsx += tm(m,Tmunu::I_Tmunu_Sx,k,j,i)*vol;
    lsy += tm(m,Tmunu::I_Tmunu_Sy,k,j,i)*vol;
    lsz += tm(m,Tmunu::I_Tmunu_Sz,k,j,i)*vol;
  }, Kokkos::Sum<Real>(se), Kokkos::Sum<Real>(sx), Kokkos::Sum<Real>(sy),
     Kokkos::Sum<Real>(szz));
  dep_sum[0] = se; dep_sum[1] = sx; dep_sum[2] = sy; dep_sum[3] = szz;
  nrpic::MpiSum({&dep_sum[0], &dep_sum[1], &dep_sum[2], &dep_sum[3]});   // several ranks

  if (nropt.filter_densitized && !nropt.filter_metric_conservative) {
    tm_is_densitized = true;
    e_prev_valid = true;
    return;
  }
  NrpicNormalizeDensitizedSources(false);
  e_prev_valid = true;
}

void Particles::NrpicNormalizeDensitizedSources(bool update_filt_sum) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto tm = pmy_pack->ptmunu->u_tmunu;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto m1 = met1;
  const int nmb = pmy_pack->nmb_thispack;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int ncell = nmb*n3*n2*n1;
  const bool bianchi_flux = nropt.filter_bianchi_flux && !nropt.newton;
  Real se = 0.0, sx = 0.0, sy = 0.0, szz = 0.0;
  int nbad = 0;
  Kokkos::parallel_reduce("nrpic_normalize", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
  KOKKOS_LAMBDA(const int idx, Real &lse, Real &lsx, Real &lsy, Real &lsz, int &lnbad) {
    int m = idx/(n3*n2*n1);
    int rem = idx - m*(n3*n2*n1);
    int k = rem/(n2*n1);
    rem -= k*(n2*n1);
    int j = rem/n1;
    int i = rem - j*n1;
    k += ks; j += js; i += is;
    const Real gxx = m1(m,NRM_GXX,k,j,i), gxy = m1(m,NRM_GXY,k,j,i),
               gxz = m1(m,NRM_GXZ,k,j,i), gyy = m1(m,NRM_GYY,k,j,i),
               gyz = m1(m,NRM_GYZ,k,j,i), gzz = m1(m,NRM_GZZ,k,j,i);
    const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
    // The ADM metric is the conformal metric divided by the evolved conformal factor
    // chi without a floor.  At a cell centre next to a moving puncture chi can
    // undershoot to zero or below; the determinant is then not positive (or not
    // finite) and 1/sqrt(det) would put a NaN into the sources of that cell, which the
    // filter passes spread over the mesh.  Such a cell lies inside the black hole:
    // its sources are set to zero and the cell is counted.
    const Real alp = m1(m,NRM_ALP,k,j,i);
    const bool ok = (det > 0.0) && (det < 1.0e300) &&
                    (!bianchi_flux || ((alp > 1.0e-12) && (alp < 1.0e300)));
    const Real isg = ok ? 1.0/sqrt(det) : 0.0;
    if (!ok) {
      lnbad += 1;
      for (int n=0; n<Tmunu::N_Tmunu; ++n) {
        tm(m,n,k,j,i) = 0.0;
      }
      return;
    }
    if (bianchi_flux) {
      const Real E_d = tm(m,Tmunu::I_Tmunu_E,k,j,i);
      const Real F[3] = {
        tm(m,Tmunu::I_Tmunu_Sx,k,j,i),
        tm(m,Tmunu::I_Tmunu_Sy,k,j,i),
        tm(m,Tmunu::I_Tmunu_Sz,k,j,i)
      };
      const Real P[3][3] = {
        {tm(m,Tmunu::I_Tmunu_Sxx,k,j,i), tm(m,Tmunu::I_Tmunu_Sxy,k,j,i),
         tm(m,Tmunu::I_Tmunu_Sxz,k,j,i)},
        {tm(m,Tmunu::I_Tmunu_Sxy,k,j,i), tm(m,Tmunu::I_Tmunu_Syy,k,j,i),
         tm(m,Tmunu::I_Tmunu_Syz,k,j,i)},
        {tm(m,Tmunu::I_Tmunu_Sxz,k,j,i), tm(m,Tmunu::I_Tmunu_Syz,k,j,i),
         tm(m,Tmunu::I_Tmunu_Szz,k,j,i)}
      };
      const Real b[3] = {
        m1(m,NRM_BX,k,j,i), m1(m,NRM_BY,k,j,i), m1(m,NRM_BZ,k,j,i)
      };
      const Real g[3][3] = {
        {gxx, gxy, gxz},
        {gxy, gyy, gyz},
        {gxz, gyz, gzz}
      };
      const Real ialp = 1.0/alp;
      const Real ialp2 = ialp*ialp;
      Real Su[3], Sd[3];
      for (int a=0; a<3; ++a) {
        Su[a] = (F[a] + b[a]*E_d)*ialp;
      }
      for (int a=0; a<3; ++a) {
        Sd[a] = g[a][0]*Su[0] + g[a][1]*Su[1] + g[a][2]*Su[2];
      }
      Real Suu[3][3], tmp[3][3], Sdd[3][3];
      for (int a=0; a<3; ++a) {
        for (int c=0; c<3; ++c) {
          Suu[a][c] = (P[a][c] + b[a]*F[c] + b[c]*F[a] + b[a]*b[c]*E_d)*ialp2;
        }
      }
      for (int a=0; a<3; ++a) {
        for (int d=0; d<3; ++d) {
          tmp[a][d] = g[a][0]*Suu[0][d] + g[a][1]*Suu[1][d] + g[a][2]*Suu[2][d];
        }
      }
      for (int a=0; a<3; ++a) {
        for (int c=a; c<3; ++c) {
          Sdd[a][c] = tmp[a][0]*g[c][0] + tmp[a][1]*g[c][1] + tmp[a][2]*g[c][2];
        }
      }
      if (update_filt_sum) {
        const Real vol = sz(m).dx1*sz(m).dx2*sz(m).dx3;
        lse += E_d*vol;
        lsx += Sd[0]*vol;
        lsy += Sd[1]*vol;
        lsz += Sd[2]*vol;
      }
      tm(m,Tmunu::I_Tmunu_E,k,j,i)   = E_d*isg;
      tm(m,Tmunu::I_Tmunu_Sx,k,j,i)  = Sd[0]*isg;
      tm(m,Tmunu::I_Tmunu_Sy,k,j,i)  = Sd[1]*isg;
      tm(m,Tmunu::I_Tmunu_Sz,k,j,i)  = Sd[2]*isg;
      tm(m,Tmunu::I_Tmunu_Sxx,k,j,i) = Sdd[0][0]*isg;
      tm(m,Tmunu::I_Tmunu_Sxy,k,j,i) = Sdd[0][1]*isg;
      tm(m,Tmunu::I_Tmunu_Sxz,k,j,i) = Sdd[0][2]*isg;
      tm(m,Tmunu::I_Tmunu_Syy,k,j,i) = Sdd[1][1]*isg;
      tm(m,Tmunu::I_Tmunu_Syz,k,j,i) = Sdd[1][2]*isg;
      tm(m,Tmunu::I_Tmunu_Szz,k,j,i) = Sdd[2][2]*isg;
    } else {
      if (update_filt_sum) {
        const Real vol = sz(m).dx1*sz(m).dx2*sz(m).dx3;
        lse += tm(m,Tmunu::I_Tmunu_E,k,j,i)*vol;
        lsx += tm(m,Tmunu::I_Tmunu_Sx,k,j,i)*vol;
        lsy += tm(m,Tmunu::I_Tmunu_Sy,k,j,i)*vol;
        lsz += tm(m,Tmunu::I_Tmunu_Sz,k,j,i)*vol;
      }
      for (int n=0; n<Tmunu::N_Tmunu; ++n) {
        tm(m,n,k,j,i) *= isg;
      }
    }
  }, Kokkos::Sum<Real>(se), Kokkos::Sum<Real>(sx), Kokkos::Sum<Real>(sy),
     Kokkos::Sum<Real>(szz), Kokkos::Sum<int>(nbad));
  if (update_filt_sum) {
    dep_sum_filt[0] = se; dep_sum_filt[1] = sx; dep_sum_filt[2] = sy; dep_sum_filt[3] = szz;
    nrpic::MpiSum({&dep_sum_filt[0], &dep_sum_filt[1], &dep_sum_filt[2],
                   &dep_sum_filt[3]});                                    // several ranks
  }
  if (nbad > 0) {
    n_bad_det_total += nbad;
    if (n_bad_det_reports < 50) {
      ++n_bad_det_reports;
      // where they are: centroid, extent and cell sizes of the affected cells, and how
      // many of them have a non-finite determinant (as opposed to a non-positive one)
      Real cx = 0.0, cy = 0.0, cz = 0.0, xlo = 0.0, xhi = 0.0, dlo = 0.0, dhi = 0.0;
      int nnf = 0;
      Kokkos::parallel_reduce("nrpic_baddet", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
      KOKKOS_LAMBDA(const int idx, Real &lx, Real &ly, Real &lz, Real &lxlo, Real &lxhi,
                    Real &ldlo, Real &ldhi, int &lnnf) {
        int m = idx/(n3*n2*n1);
        int rem = idx - m*(n3*n2*n1);
        int k = rem/(n2*n1);
        rem -= k*(n2*n1);
        int j = rem/n1;
        int i = rem - j*n1;
        const Real det = adm::SpatialDet(m1(m,NRM_GXX,k+ks,j+js,i+is),
            m1(m,NRM_GXY,k+ks,j+js,i+is), m1(m,NRM_GXZ,k+ks,j+js,i+is),
            m1(m,NRM_GYY,k+ks,j+js,i+is), m1(m,NRM_GYZ,k+ks,j+js,i+is),
            m1(m,NRM_GZZ,k+ks,j+js,i+is));
        if (!((det > 0.0) && (det < 1.0e300))) {
          const Real x = sz(m).x1min + (i + 0.5)*sz(m).dx1;
          const Real y = sz(m).x2min + (j + 0.5)*sz(m).dx2;
          const Real z = sz(m).x3min + (k + 0.5)*sz(m).dx3;
          lx += x; ly += y; lz += z;
          lxlo = (x < lxlo) ? x : lxlo;
          lxhi = (x > lxhi) ? x : lxhi;
          ldlo = (sz(m).dx1 < ldlo) ? sz(m).dx1 : ldlo;
          ldhi = (sz(m).dx1 > ldhi) ? sz(m).dx1 : ldhi;
          if (!(det == det) || !(det < 1.0e300) || !(det > -1.0e300)) { lnnf += 1; }
        }
      }, Kokkos::Sum<Real>(cx), Kokkos::Sum<Real>(cy), Kokkos::Sum<Real>(cz),
         Kokkos::Min<Real>(xlo), Kokkos::Max<Real>(xhi), Kokkos::Min<Real>(dlo),
         Kokkos::Max<Real>(dhi), Kokkos::Sum<int>(nnf));
      std::cout << "NRPIC: " << nbad << " cell(s) with a non-positive or non-finite "
                << "metric determinant at time " << pm->time
                << " (sources set to zero there); non-finite: " << nnf
                << "; centroid (" << cx/nbad << ", " << cy/nbad << ", " << cz/nbad
                << "), x from " << xlo << " to " << xhi << ", cell sizes " << dlo
                << " to " << dhi << std::endl;
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicFilterPass
//! \brief one pass with the weights (w1, w0, w1)^3 over each of the ten source
//! components.  The source filter applies nfilter passes of the binomial (1/4, 1/2, 1/4)^3.  Ghost cells are filled before every pass, by copy between
//! MeshBlocks at the same level and by restriction and prolongation across levels.
//!
//! With filter_compensate the binomial passes are followed by one pass with the weights
//! (-c, 1+2c, -c)^3.  n binomial passes have the response cos^{2n}(k dx/2) =
//! 1 - n (k dx)^2/4 + ..., i.e. they widen every cloud by a second moment n dx^2/2 per
//! dimension, which softens the self-gravity of the matter.  The compensation pass has
//! the response 1 + 4c sin^2(k dx/2); c = n/4 cancels the second moment, the combined
//! response (1-s)^n (1+ns), s = sin^2(k dx/2), is 1 - n(n+1)s^2/2 + ..., decreases
//! monotonically and still vanishes at the Nyquist wavenumber.  The weights sum to one,
//! so the pass conserves what the binomial passes conserve; it has small negative lobes.

void Particles::NrpicFilterPass(const Real w0, const Real w1) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const int nv1 = Tmunu::N_Tmunu - 1;
  auto &tmu = pmy_pack->ptmunu->u_tmunu;
  auto tm = tmu;
  auto wk = tm_work;

  if (pm->multilevel) {
    pm->pmr->RestrictCC(tmu, coarse_tm);
  }
  (void) pbval_tm->InitRecv(Tmunu::N_Tmunu);
  (void) pbval_tm->PackAndSendCC(tmu, coarse_tm);
  (void) pbval_tm->ClearSend();
  (void) pbval_tm->ClearRecv();
  (void) pbval_tm->RecvAndUnpackCC(tmu, coarse_tm);
  if (pm->multilevel) {
    pbval_tm->FillCoarseInBndryCC(tmu, coarse_tm);
    pbval_tm->ProlongateCC(tmu, coarse_tm);
  }

  par_for("nrpic_filter", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    Real sum = 0.0;
    for (int c=-1; c<=1; ++c) {
      const Real wc = (c == 0) ? w0 : w1;
      for (int b=-1; b<=1; ++b) {
        const Real wb = (b == 0) ? w0 : w1;
        sum += wc*wb*(w1*tm(m,n,k+c,j+b,i-1) + w0*tm(m,n,k+c,j+b,i)
                      + w1*tm(m,n,k+c,j+b,i+1));
      }
    }
    wk(m,n,k,j,i) = sum;
  });
  par_for("nrpic_filter_copy", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    tm(m,n,k,j,i) = wk(m,n,k,j,i);
  });
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicCompensateLimited
//! \brief the compensation pass of the deposit in flux form, to fourth order and with
//! an optional limiter.  In one direction the pass is u_i - (F_{i+1/2} - F_{i-1/2}) with
//!   F_{i+1/2} = c (u_{i+1} - u_i) - (c2/16) (u_{i+2} - 3 u_{i+1} + 3 u_i - u_{i-1}),
//! i.e. u - c d2 u + (c2/16) d4 u with the second and fourth differences d2, d4; its
//! response is 1 + 4c s + c2 s^2, s = sin^2(k dx/2).  The inverse of the window of a
//! cloud of order p (sinc^p) is 1 + (p/3) s + c2 s^2 + ..., c2 = 8/45, 37/120, 7/15 for
//! p = 2, 3, 4 (linear, quadratic, cubic cloud): with c = p/12 and that c2 the density
//! of a long wave is correct to sixth order in dx.
//! Limiter (lim > 0): where neighbouring cells differ strongly (collapsed regions,
//! single clouds in voids) the pass sharpens noise and can turn the energy density
//! negative.  Each face flux is scaled by theta = min(1, lim min(E_i, E_{i+1})/|F^E|),
//! with the flux of the energy density F^E; the same theta multiplies the flux of every
//! source component at that face.  In smooth flow theta = 1 and the result is the plain
//! pass (the three directions applied in turn equal the product stencil); with
//! lim <= 1/6 the energy density stays positive.  The sums over the mesh are conserved.
//! One ghost exchange serves the three directions (two ghost layers are used).

void Particles::NrpicCompensateLimited(const Real c, const Real c2, const Real lim) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const int nv1 = Tmunu::N_Tmunu - 1;
  auto &tmu = pmy_pack->ptmunu->u_tmunu;
  auto tm = tmu;
  auto wk = tm_work;
  const int ie_ = Tmunu::I_Tmunu_E;
  const Real q = c2/16.0;
  const bool limit = (lim > 0.0);

  if (pm->multilevel) {
    pm->pmr->RestrictCC(tmu, coarse_tm);
  }
  (void) pbval_tm->InitRecv(Tmunu::N_Tmunu);
  (void) pbval_tm->PackAndSendCC(tmu, coarse_tm);
  (void) pbval_tm->ClearSend();
  (void) pbval_tm->ClearRecv();
  (void) pbval_tm->RecvAndUnpackCC(tmu, coarse_tm);
  if (pm->multilevel) {
    pbval_tm->FillCoarseInBndryCC(tmu, coarse_tm);
    pbval_tm->ProlongateCC(tmu, coarse_tm);
  }

  // directions in turn; the ranges shrink so that every pass finds its neighbours
  for (int dir=0; dir<3; ++dir) {
    const int kl = (dir < 2) ? ks - 2 : ks, ku = (dir < 2) ? ke + 2 : ke;
    const int jl = (dir < 1) ? js - 2 : js, ju = (dir < 1) ? je + 2 : je;
    const int di = (dir == 0) ? 1 : 0, dj = (dir == 1) ? 1 : 0, dk = (dir == 2) ? 1 : 0;
    par_for("nrpic_complim", DevExeSpace(), 0, nmb1, 0, nv1, kl, ku, jl, ju, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      // values at i-2 ... i+2 along the direction of the pass
      const Real u0 = tm(m,n,k,j,i);
      const Real up = tm(m,n,k+dk,j+dj,i+di), um = tm(m,n,k-dk,j-dj,i-di);
      const Real upp = tm(m,n,k+2*dk,j+2*dj,i+2*di), umm = tm(m,n,k-2*dk,j-2*dj,i-2*di);
      const Real fp = c*(up - u0) - q*(upp - 3.0*up + 3.0*u0 - um);
      const Real fm = c*(u0 - um) - q*(up - 3.0*u0 + 3.0*um - umm);
      Real thp = 1.0, thm = 1.0;
      if (limit) {
        const Real e0 = tm(m,ie_,k,j,i);
        const Real ep = tm(m,ie_,k+dk,j+dj,i+di), em = tm(m,ie_,k-dk,j-dj,i-di);
        const Real epp = tm(m,ie_,k+2*dk,j+2*dj,i+2*di);
        const Real emm = tm(m,ie_,k-2*dk,j-2*dj,i-2*di);
        const Real fep = c*(ep - e0) - q*(epp - 3.0*ep + 3.0*e0 - em);
        const Real fem = c*(e0 - em) - q*(ep - 3.0*e0 + 3.0*em - emm);
        const Real capp = lim*fmax(fmin(e0, ep), 0.0);
        const Real capm = lim*fmax(fmin(e0, em), 0.0);
        thp = (fabs(fep) > capp) ? capp/fabs(fep) : 1.0;
        thm = (fabs(fem) > capm) ? capm/fabs(fem) : 1.0;
      }
      wk(m,n,k,j,i) = u0 - thp*fp + thm*fm;
    });
    par_for("nrpic_complim_copy", DevExeSpace(), 0, nmb1, 0, nv1, kl, ku, jl, ju, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      tm(m,n,k,j,i) = wk(m,n,k,j,i);
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicFilterPassMetricConservative
//! \brief self-adjoint metric-weighted flux-conservative filter pass in coordinate-split
//! flux form with exact AMR coarse-fine refluxing and zero boundary flux

void Particles::NrpicFilterPassMetricConservative(const Real kappa,
                                                  const bool reverse_dirs) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  const int nmb1 = nmb - 1;
  const int nv1 = Tmunu::N_Tmunu - 1;
  if (bflx_x1.extent_int(0) < nmb) {
    Kokkos::realloc(bflx_x1, nmb, Tmunu::N_Tmunu, 2, indcs.nx3, indcs.nx2);
    Kokkos::realloc(bflx_x2, nmb, Tmunu::N_Tmunu, 2, indcs.nx3, indcs.nx1);
    Kokkos::realloc(bflx_x3, nmb, Tmunu::N_Tmunu, 2, indcs.nx2, indcs.nx1);
    Kokkos::deep_copy(DevExeSpace(), bflx_x1, 0.0);
    Kokkos::deep_copy(DevExeSpace(), bflx_x2, 0.0);
    Kokkos::deep_copy(DevExeSpace(), bflx_x3, 0.0);
  }
  auto &tmu = pmy_pack->ptmunu->u_tmunu;
  auto tm = tmu;
  auto wk = tm_work;
  auto sg = sg_work;
  auto b1 = bflx_x1;
  auto b2 = bflx_x2;
  auto b3 = bflx_x3;
  auto bcs = pmy_pack->pmb->mb_bcs.d_view;
  auto sz  = pmy_pack->pmb->mb_size.d_view;

  for (int s=0; s<3; ++s) {
    const int dir = reverse_dirs ? (2 - s) : s;
    if (dir == 2 && pm->two_d) { continue; }
    if (pm->multilevel) {
      pm->pmr->RestrictCC(tmu, coarse_tm);
    }
    (void) pbval_tm->InitRecv(Tmunu::N_Tmunu);
    (void) pbval_tm->PackAndSendCC(tmu, coarse_tm);
    (void) pbval_tm->ClearSend();
    (void) pbval_tm->ClearRecv();
    (void) pbval_tm->RecvAndUnpackCC(tmu, coarse_tm);
    if (pm->multilevel) {
      pbval_tm->FillCoarseInBndryCC(tmu, coarse_tm);
      pbval_tm->ProlongateCC(tmu, coarse_tm);
    }

    if (dir == 0) {
      par_for("nrpic_mcflx_bx1", DevExeSpace(), 0, nmb1, 0, nv1, 0, 1, ks, ke, js, je,
      KOKKOS_LAMBDA(const int m, const int n, const int side, const int k, const int j) {
        const BoundaryFace bf = (side == 0) ? BoundaryFace::inner_x1 : BoundaryFace::outer_x1;
        if (bcs(m,bf) != BoundaryFlag::block && bcs(m,bf) != BoundaryFlag::periodic) {
          b1(m,n,side,k-ks,j-js) = 0.0;
        } else {
          const int fi = (side == 0) ? is : (ie + 1);
          b1(m,n,side,k-ks,j-js) = nrpic::vlasov::MetricFlux1D(
              kappa, sz(m).dx1, sg(m,k,j,fi-1), sg(m,k,j,fi),
              tm(m,n,k,j,fi-1), tm(m,n,k,j,fi));
        }
      });
    } else if (dir == 1) {
      par_for("nrpic_mcflx_bx2", DevExeSpace(), 0, nmb1, 0, nv1, 0, 1, ks, ke, is, ie,
      KOKKOS_LAMBDA(const int m, const int n, const int side, const int k, const int i) {
        const BoundaryFace bf = (side == 0) ? BoundaryFace::inner_x2 : BoundaryFace::outer_x2;
        if (bcs(m,bf) != BoundaryFlag::block && bcs(m,bf) != BoundaryFlag::periodic) {
          b2(m,n,side,k-ks,i-is) = 0.0;
        } else {
          const int fj = (side == 0) ? js : (je + 1);
          b2(m,n,side,k-ks,i-is) = nrpic::vlasov::MetricFlux1D(
              kappa, sz(m).dx2, sg(m,k,fj-1,i), sg(m,k,fj,i),
              tm(m,n,k,fj-1,i), tm(m,n,k,fj,i));
        }
      });
    } else {
      par_for("nrpic_mcflx_bx3", DevExeSpace(), 0, nmb1, 0, nv1, 0, 1, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int n, const int side, const int j, const int i) {
        const BoundaryFace bf = (side == 0) ? BoundaryFace::inner_x3 : BoundaryFace::outer_x3;
        if (bcs(m,bf) != BoundaryFlag::block && bcs(m,bf) != BoundaryFlag::periodic) {
          b3(m,n,side,j-js,i-is) = 0.0;
        } else {
          const int fk = (side == 0) ? ks : (ke + 1);
          b3(m,n,side,j-js,i-is) = nrpic::vlasov::MetricFlux1D(
              kappa, sz(m).dx3, sg(m,fk-1,j,i), sg(m,fk,j,i),
              tm(m,n,fk-1,j,i), tm(m,n,fk,j,i));
        }
      });
    }

    if (pm->multilevel) {
      (void) pbval_tm->InitFluxRecv(Tmunu::N_Tmunu);
      (void) pbval_tm->PackAndSendBndryFluxCC(b1, b2, b3);
      (void) pbval_tm->ClearFluxSend();
      (void) pbval_tm->ClearFluxRecv();
      (void) pbval_tm->RecvAndUnpackBndryFluxCC(b1, b2, b3);
    }

    par_for("nrpic_mc_upd", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      const Real sgv = sg(m,k,j,i);
      if (sgv > 0.0) {
        Real fl, fr, dx;
        if (dir == 0) {
          dx = sz(m).dx1;
          fl = (i == is) ? b1(m,n,0,k-ks,j-js)
                         : nrpic::vlasov::MetricFlux1D(kappa, dx, sg(m,k,j,i-1), sgv,
                                                       tm(m,n,k,j,i-1), tm(m,n,k,j,i));
          fr = (i == ie) ? b1(m,n,1,k-ks,j-js)
                         : nrpic::vlasov::MetricFlux1D(kappa, dx, sgv, sg(m,k,j,i+1),
                                                       tm(m,n,k,j,i), tm(m,n,k,j,i+1));
        } else if (dir == 1) {
          dx = sz(m).dx2;
          fl = (j == js) ? b2(m,n,0,k-ks,i-is)
                         : nrpic::vlasov::MetricFlux1D(kappa, dx, sg(m,k,j-1,i), sgv,
                                                       tm(m,n,k,j-1,i), tm(m,n,k,j,i));
          fr = (j == je) ? b2(m,n,1,k-ks,i-is)
                         : nrpic::vlasov::MetricFlux1D(kappa, dx, sgv, sg(m,k,j+1,i),
                                                       tm(m,n,k,j,i), tm(m,n,k,j+1,i));
        } else {
          dx = sz(m).dx3;
          fl = (k == ks) ? b3(m,n,0,j-js,i-is)
                         : nrpic::vlasov::MetricFlux1D(kappa, dx, sg(m,k-1,j,i), sgv,
                                                       tm(m,n,k-1,j,i), tm(m,n,k,j,i));
          fr = (k == ke) ? b3(m,n,1,j-js,i-is)
                         : nrpic::vlasov::MetricFlux1D(kappa, dx, sgv, sg(m,k+1,j,i),
                                                       tm(m,n,k,j,i), tm(m,n,k+1,j,i));
        }
        wk(m,n,k,j,i) = tm(m,n,k,j,i) + (fr - fl) / (sgv * dx);
      } else {
        wk(m,n,k,j,i) = 0.0;
      }
    });
    par_for("nrpic_mc_copy", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      tm(m,n,k,j,i) = wk(m,n,k,j,i);
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicFilterPassMetricConservativeUnsplit
//! \brief Iteration 5a: unsplit 7-point self-adjoint harmonic-metric flux-conservative
//! filter pass with single ghost/reflux communication and active-block vacuum skipping

void Particles::NrpicFilterPassMetricConservativeUnsplit(const Real kappa) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  if (nmb <= 0) return;
  const int nmb1 = nmb - 1;
  const int nv1 = Tmunu::N_Tmunu - 1;
  if (bflx_x1.extent_int(0) < nmb) {
    Kokkos::realloc(bflx_x1, nmb, Tmunu::N_Tmunu, 2, indcs.nx3, indcs.nx2);
    Kokkos::realloc(bflx_x2, nmb, Tmunu::N_Tmunu, 2, indcs.nx3, indcs.nx1);
    Kokkos::realloc(bflx_x3, nmb, Tmunu::N_Tmunu, 2, indcs.nx2, indcs.nx1);
  }
  if (mb_filt_active.extent_int(0) < nmb) {
    Kokkos::realloc(mb_filt_active, nmb);
  }
  if (mb_sg_valid.extent_int(0) < nmb) {
    Kokkos::realloc(mb_sg_valid, nmb);
    Kokkos::deep_copy(DevExeSpace(), mb_sg_valid, 0);
  }
  auto &tmu = pmy_pack->ptmunu->u_tmunu;
  auto tm = tmu;
  auto wk = tm_work;
  auto sg = sg_work;
  auto m1 = met1;
  auto b1 = bflx_x1;
  auto b2 = bflx_x2;
  auto b3 = bflx_x3;
  auto act = mb_filt_active;
  auto sgv_arr = mb_sg_valid;
  auto bcs = pmy_pack->pmb->mb_bcs.d_view;
  auto sz  = pmy_pack->pmb->mb_size.d_view;
  const bool is_newt = nropt.newton;
  const bool two_d = pm->two_d;

  if (pm->multilevel) {
    pm->pmr->RestrictCC(tmu, coarse_tm);
  }
  (void) pbval_tm->InitRecv(Tmunu::N_Tmunu);
  (void) pbval_tm->PackAndSendCC(tmu, coarse_tm);
  (void) pbval_tm->ClearSend();
  (void) pbval_tm->ClearRecv();
  (void) pbval_tm->RecvAndUnpackCC(tmu, coarse_tm);
  if (pm->multilevel) {
    pbval_tm->FillCoarseInBndryCC(tmu, coarse_tm);
    pbval_tm->ProlongateCC(tmu, coarse_tm);
  }

  const int ek0 = two_d ? ks : (ks - 1), ek1 = two_d ? ke : (ke + 1);
  const int ej0 = js - 1, ej1 = je + 1;
  const int ei0 = is - 1, ei1 = ie + 1;
  const int nk_e = ek1 - ek0 + 1;
  const int nj_e = ej1 - ej0 + 1;
  const int ni_e = ei1 - ei0 + 1;
  const int ncell_e = Tmunu::N_Tmunu * nk_e * nj_e * ni_e;
  using TeamMem = Kokkos::TeamPolicy<DevExeSpace>::member_type;
  Kokkos::parallel_for("nrpic_mc7_act",
    Kokkos::TeamPolicy<DevExeSpace>(nmb, Kokkos::AUTO),
  KOKKOS_LAMBDA(TeamMem tmember) {
    const int m = tmember.league_rank();
    int any = 0;
    Kokkos::parallel_reduce(Kokkos::TeamThreadRange<>(tmember, ncell_e),
    [&](const int idx, int &lany) {
      if (lany != 0) return;
      const int n = idx / (nk_e * nj_e * ni_e);
      int rem = idx - n * (nk_e * nj_e * ni_e);
      const int k = ek0 + rem / (nj_e * ni_e);
      rem -= (k - ek0) * (nj_e * ni_e);
      const int j = ej0 + rem / ni_e;
      const int i = ei0 + rem - (j - ej0) * ni_e;
      if (tm(m, n, k, j, i) != 0.0) { lany = 1; }
    }, Kokkos::Max<int>(any));
    if (tmember.team_rank() == 0) { act(m) = (any != 0) ? 1 : 0; }
  });

  par_for("nrpic_mc7_sg", DevExeSpace(), 0, nmb1, ek0, ek1, ej0, ej1, ei0, ei1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    if (act(m) == 0 || sgv_arr(m) != 0) return;
    if (is_newt) {
      sg(m,k,j,i) = 1.0;
    } else {
      const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                       m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                       m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
      sg(m,k,j,i) = (det > 0.0 && det < 1.0e300) ? sqrt(det) : 0.0;
    }
  });
  par_for("nrpic_mc7_sgmark", DevExeSpace(), 0, nmb1, KOKKOS_LAMBDA(const int m) {
    if (act(m) != 0) { sgv_arr(m) = 1; }
  });

  par_for("nrpic_mc7_bx1", DevExeSpace(), 0, nmb1, 0, nv1, 0, 1, ks, ke, js, je,
  KOKKOS_LAMBDA(const int m, const int n, const int side, const int k, const int j) {
    if (act(m) == 0) { b1(m,n,side,k-ks,j-js) = 0.0; return; }
    const BoundaryFace bf = (side == 0) ? BoundaryFace::inner_x1 : BoundaryFace::outer_x1;
    if (bcs(m,bf) != BoundaryFlag::block && bcs(m,bf) != BoundaryFlag::periodic) {
      b1(m,n,side,k-ks,j-js) = 0.0;
    } else {
      const int fi = (side == 0) ? is : (ie + 1);
      b1(m,n,side,k-ks,j-js) = nrpic::vlasov::MetricFlux1D(
          kappa, sz(m).dx1, sg(m,k,j,fi-1), sg(m,k,j,fi),
          tm(m,n,k,j,fi-1), tm(m,n,k,j,fi));
    }
  });
  par_for("nrpic_mc7_bx2", DevExeSpace(), 0, nmb1, 0, nv1, 0, 1, ks, ke, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int side, const int k, const int i) {
    if (act(m) == 0) { b2(m,n,side,k-ks,i-is) = 0.0; return; }
    const BoundaryFace bf = (side == 0) ? BoundaryFace::inner_x2 : BoundaryFace::outer_x2;
    if (bcs(m,bf) != BoundaryFlag::block && bcs(m,bf) != BoundaryFlag::periodic) {
      b2(m,n,side,k-ks,i-is) = 0.0;
    } else {
      const int fj = (side == 0) ? js : (je + 1);
      b2(m,n,side,k-ks,i-is) = nrpic::vlasov::MetricFlux1D(
          kappa, sz(m).dx2, sg(m,k,fj-1,i), sg(m,k,fj,i),
          tm(m,n,k,fj-1,i), tm(m,n,k,fj,i));
    }
  });
  if (!two_d) {
    par_for("nrpic_mc7_bx3", DevExeSpace(), 0, nmb1, 0, nv1, 0, 1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int side, const int j, const int i) {
      if (act(m) == 0) { b3(m,n,side,j-js,i-is) = 0.0; return; }
      const BoundaryFace bf = (side == 0) ? BoundaryFace::inner_x3 : BoundaryFace::outer_x3;
      if (bcs(m,bf) != BoundaryFlag::block && bcs(m,bf) != BoundaryFlag::periodic) {
        b3(m,n,side,j-js,i-is) = 0.0;
      } else {
        const int fk = (side == 0) ? ks : (ke + 1);
        b3(m,n,side,j-js,i-is) = nrpic::vlasov::MetricFlux1D(
            kappa, sz(m).dx3, sg(m,fk-1,j,i), sg(m,fk,j,i),
            tm(m,n,fk-1,j,i), tm(m,n,fk,j,i));
      }
    });
  }

  if (pm->multilevel) {
    (void) pbval_tm->InitFluxRecv(Tmunu::N_Tmunu);
    (void) pbval_tm->PackAndSendBndryFluxCC(b1, b2, b3);
    (void) pbval_tm->ClearFluxSend();
    (void) pbval_tm->ClearFluxRecv();
    (void) pbval_tm->RecvAndUnpackBndryFluxCC(b1, b2, b3);

    const int n1_b = indcs.nx1, n2_b = indcs.nx2, n3_b = indcs.nx3;
    const int nb1_tot = Tmunu::N_Tmunu * 2 * n3_b * n2_b;
    const int nb2_tot = Tmunu::N_Tmunu * 2 * n3_b * n1_b;
    const int nb3_tot = two_d ? 0 : (Tmunu::N_Tmunu * 2 * n2_b * n1_b);
    const int nb_tot  = nb1_tot + nb2_tot + nb3_tot;
    Kokkos::parallel_for("nrpic_mc7_reflux_act",
      Kokkos::TeamPolicy<DevExeSpace>(nmb, Kokkos::AUTO),
    KOKKOS_LAMBDA(TeamMem tmember) {
      const int m = tmember.league_rank();
      if (act(m) != 0) return;
      int any = 0;
      Kokkos::parallel_reduce(Kokkos::TeamThreadRange<>(tmember, nb_tot),
      [&](const int idx, int &lany) {
        if (lany != 0) return;
        if (idx < nb1_tot) {
          const int n = idx / (2 * n3_b * n2_b);
          int r = idx - n * (2 * n3_b * n2_b);
          const int s = r / (n3_b * n2_b); r -= s * n3_b * n2_b;
          const int kk = r / n2_b, jj = r - kk * n2_b;
          if (b1(m,n,s,kk,jj) != 0.0) { lany = 1; }
        } else if (idx < nb1_tot + nb2_tot) {
          const int idx2 = idx - nb1_tot;
          const int n = idx2 / (2 * n3_b * n1_b);
          int r = idx2 - n * (2 * n3_b * n1_b);
          const int s = r / (n3_b * n1_b); r -= s * n3_b * n1_b;
          const int kk = r / n1_b, ii = r - kk * n1_b;
          if (b2(m,n,s,kk,ii) != 0.0) { lany = 1; }
        } else {
          const int idx3 = idx - nb1_tot - nb2_tot;
          const int n = idx3 / (2 * n2_b * n1_b);
          int r = idx3 - n * (2 * n2_b * n1_b);
          const int s = r / (n2_b * n1_b); r -= s * n2_b * n1_b;
          const int jj = r / n1_b, ii = r - jj * n1_b;
          if (b3(m,n,s,jj,ii) != 0.0) { lany = 1; }
        }
      }, Kokkos::Max<int>(any));
      if (tmember.team_rank() == 0 && any != 0) { act(m) = 1; }
    });
    par_for("nrpic_mc7_sg_late", DevExeSpace(), 0, nmb1, ek0, ek1, ej0, ej1, ei0, ei1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (act(m) == 0 || sgv_arr(m) != 0) return;
      if (is_newt) {
        sg(m,k,j,i) = 1.0;
      } else {
        const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                         m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                         m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
        sg(m,k,j,i) = (det > 0.0 && det < 1.0e300) ? sqrt(det) : 0.0;
      }
    });
    par_for("nrpic_mc7_sgmark2", DevExeSpace(), 0, nmb1, KOKKOS_LAMBDA(const int m) {
      if (act(m) != 0) { sgv_arr(m) = 1; }
    });
  }

  par_for("nrpic_mc7_upd", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    if (act(m) == 0) return;
    const Real sgv = sg(m,k,j,i);
    if (sgv > 0.0) {
      const Real q0 = tm(m,n,k,j,i);
      const Real dx1 = sz(m).dx1, dx2 = sz(m).dx2;
      const Real f1l = (i == is) ? (b1(m,n,0,k-ks,j-js) / dx1)
                                 : (kappa * nrpic::vlasov::HarmonicFaceWeight(sg(m,k,j,i-1), sgv)
                                    * (q0 - tm(m,n,k,j,i-1)));
      const Real f1r = (i == ie) ? (b1(m,n,1,k-ks,j-js) / dx1)
                                 : (kappa * nrpic::vlasov::HarmonicFaceWeight(sgv, sg(m,k,j,i+1))
                                    * (tm(m,n,k,j,i+1) - q0));
      const Real f2l = (j == js) ? (b2(m,n,0,k-ks,i-is) / dx2)
                                 : (kappa * nrpic::vlasov::HarmonicFaceWeight(sg(m,k,j-1,i), sgv)
                                    * (q0 - tm(m,n,k,j-1,i)));
      const Real f2r = (j == je) ? (b2(m,n,1,k-ks,i-is) / dx2)
                                 : (kappa * nrpic::vlasov::HarmonicFaceWeight(sgv, sg(m,k,j+1,i))
                                    * (tm(m,n,k,j+1,i) - q0));
      Real d3 = 0.0;
      if (!two_d) {
        const Real dx3 = sz(m).dx3;
        const Real f3l = (k == ks) ? (b3(m,n,0,j-js,i-is) / dx3)
                                   : (kappa * nrpic::vlasov::HarmonicFaceWeight(sg(m,k-1,j,i), sgv)
                                      * (q0 - tm(m,n,k-1,j,i)));
        const Real f3r = (k == ke) ? (b3(m,n,1,j-js,i-is) / dx3)
                                   : (kappa * nrpic::vlasov::HarmonicFaceWeight(sgv, sg(m,k+1,j,i))
                                      * (tm(m,n,k+1,j,i) - q0));
        d3 = f3r - f3l;
      }
      wk(m,n,k,j,i) = q0 + ((f1r - f1l) + (f2r - f2l) + d3) / sgv;
    } else {
      wk(m,n,k,j,i) = 0.0;
    }
  });
  par_for("nrpic_mc7_copy", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    if (act(m) != 0) { tm(m,n,k,j,i) = wk(m,n,k,j,i); }
  });
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicFilterSources
//! \brief the source filter: nfilter binomial passes and the optional compensation pass
//! (see NrpicFilterPass), then the proper-volume integrals of the filtered sources

void Particles::NrpicFilterSources() {
  if (nropt.variational_pic && !nropt.newton) {
    for (int n=0; n<4; ++n) { dep_sum_filt[n] = dep_sum[n]; }
    return;
  }
  if (nropt.nfilter <= 0 && !(nropt.filter_compensate && nropt.filter_comp_c > 0.0)) {
    if (tm_is_densitized) {
      NrpicNormalizeDensitizedSources(true);
      tm_is_densitized = false;
    } else {
      for (int n=0; n<4; ++n) { dep_sum_filt[n] = dep_sum[n]; }
    }
    return;
  }
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  auto &tmu = pmy_pack->ptmunu->u_tmunu;
  auto tm = tmu;

  const int npass = nropt.nfilter + (nropt.filter_compensate ? 1 : 0);
  const bool mcons_unsplit = nropt.filter_metric_conservative && nropt.filter_mcons_unsplit;
  if (nropt.filter_metric_conservative) {
    const int n1 = indcs.nx1 + 2*indcs.ng;
    const int n2 = indcs.nx2 + 2*indcs.ng;
    const int n3 = indcs.nx3 + 2*indcs.ng;
    if (sg_work.extent_int(0) < nmb1 + 1) {
      Kokkos::realloc(sg_work, nmb1 + 1, n3, n2, n1);
    }
    if (mcons_unsplit) {
      if (mb_sg_valid.extent_int(0) < nmb1 + 1) {
        Kokkos::realloc(mb_sg_valid, nmb1 + 1);
      }
      Kokkos::deep_copy(DevExeSpace(), mb_sg_valid, 0);
      const Real k_base = (nropt.filter_mcons_kappa >= 0.0)
                              ? nropt.filter_mcons_kappa : (1.0 / 12.0);
      for (int pass=0; pass<npass; ++pass) {
        Real kappa = k_base;
        if (pass >= nropt.nfilter) {
          const Real c = (nropt.filter_comp_c >= 0.0)
                             ? nropt.filter_comp_c : k_base*static_cast<Real>(nropt.nfilter);
          kappa = -c;
        }
        NrpicFilterPassMetricConservativeUnsplit(kappa);
      }
    } else {
      auto sg = sg_work;
      auto m1 = met1;
      const bool is_newt = nropt.newton;
      par_for("nrpic_sgwork", DevExeSpace(), 0, nmb1, 0, n3-1, 0, n2-1, 0, n1-1,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        if (is_newt) {
          sg(m,k,j,i) = 1.0;
        } else {
          const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                           m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                           m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
          sg(m,k,j,i) = (det > 0.0 && det < 1.0e300) ? sqrt(det) : 0.0;
        }
      });
      for (int pass=0; pass<npass; ++pass) {
        Real kappa = 0.25;
        if (pass >= nropt.nfilter) {
          const Real c = (nropt.filter_comp_c >= 0.0) ? nropt.filter_comp_c
                                                      : 0.25*static_cast<Real>(nropt.nfilter);
          kappa = -c;
        }
        NrpicFilterPassMetricConservative(kappa, (pass % 2 == 1));
      }
    }
  } else {
    for (int pass=0; pass<npass; ++pass) {
      // one-dimensional weights (w1, w0, w1) of this pass
      Real w0 = 0.5, w1 = 0.25;
      if (pass >= nropt.nfilter) {
        const Real c = (nropt.filter_comp_c >= 0.0) ? nropt.filter_comp_c
                                                    : 0.25*static_cast<Real>(nropt.nfilter);
        w0 = 1.0 + 2.0*c;
        w1 = -c;
      }
      NrpicFilterPass(w0, w1);
    }

    if (tm_is_densitized) {
      NrpicNormalizeDensitizedSources(true);
      tm_is_densitized = false;
      return;
    }
  }

  // proper-volume integrals of the filtered E and S_i.  The filter acts on the sources
  // themselves (which carry 1/sqrt(gamma)) and across refinement boundaries, so these
  // integrals differ from the particle sums by a small amount, recorded in the history.
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto m1 = met1;
  auto sg_cached = sg_work;
  auto act_cached = mb_filt_active;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int ncell = (nmb1 + 1)*n3*n2*n1;
  Real se = 0.0, sx = 0.0, sy = 0.0, szz = 0.0;
  Kokkos::parallel_reduce("nrpic_filtsum", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
  KOKKOS_LAMBDA(const int idx, Real &lse, Real &lsx, Real &lsy, Real &lsz) {
    int m = idx/(n3*n2*n1);
    if (mcons_unsplit && act_cached(m) == 0) return;
    int rem = idx - m*(n3*n2*n1);
    int k = rem/(n2*n1);
    rem -= k*(n2*n1);
    int j = rem/n1;
    int i = rem - j*n1;
    k += ks; j += js; i += is;
    Real sg = 0.0;
    if (mcons_unsplit) {
      sg = sg_cached(m,k,j,i);
    } else {
      const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                       m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                       m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
      sg = (det > 0.0 && det < 1.0e300) ? sqrt(det) : 0.0;
    }
    const Real w = sg*sz(m).dx1*sz(m).dx2*sz(m).dx3;
    lse += tm(m,Tmunu::I_Tmunu_E,k,j,i)*w;
    lsx += tm(m,Tmunu::I_Tmunu_Sx,k,j,i)*w;
    lsy += tm(m,Tmunu::I_Tmunu_Sy,k,j,i)*w;
    lsz += tm(m,Tmunu::I_Tmunu_Sz,k,j,i)*w;
  }, Kokkos::Sum<Real>(se), Kokkos::Sum<Real>(sx), Kokkos::Sum<Real>(sy),
     Kokkos::Sum<Real>(szz));
  dep_sum_filt[0] = se; dep_sum_filt[1] = sx; dep_sum_filt[2] = sy; dep_sum_filt[3] = szz;
  nrpic::MpiSum({&dep_sum_filt[0], &dep_sum_filt[1], &dep_sum_filt[2],
                 &dep_sum_filt[3]});                                    // several ranks
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicStepSources
//! \brief with <particles> source_density, writes the sources of the next spacetime
//! step in density form, D = sqrt(gamma) x (deposited and filtered sources).  The
//! particle sums change slowly, the volume element changes at the expansion rate: the
//! spacetime solver multiplies D by 1/sqrt(gamma) of each of its stages, which removes
//! the first-order error of sources held fixed over the step.  With source_extrap the
//! densities are extrapolated to the middle of the step from the last two deposits.

void Particles::NrpicStepSources() {
  if (!nropt.source_density && !nropt.source_stage_extrap) return;
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const int nv1 = Tmunu::N_Tmunu - 1;
  auto tm = pmy_pack->ptmunu->u_tmunu;
  auto m1 = met1;

  if (nropt.source_stage_extrap) {
    if (!pmy_pack->ptmunu->stage_extrap) {
      pmy_pack->ptmunu->AllocateStageSources();
      pmy_pack->ptmunu->lambda8pi = nropt.lambda/(8.0*M_PI);
      tm_prev_valid = false;
    }
    auto d0 = pmy_pack->ptmunu->u_tmunu_d0;
    auto d1 = pmy_pack->ptmunu->u_tmunu_d1;
    const bool valid = tm_prev_valid;
    const bool rate_mode = (nropt.matter_stride > 1 && !nropt.newton);
    Real scale = 1.0;
    if (rate_mode) {
      const Real dt_m = MatterStepDt();
      scale = (valid && dt_m > 0.0) ? (1.0 / dt_m) : 0.0;
    } else {
      Mesh *pm = pmy_pack->pmesh;
      Real dt_next = std::min(2.0*pm->dt, dtnew);
      if (pmy_pack->pz4c != nullptr) {
        dt_next = std::min(dt_next, pm->cfl_no*pmy_pack->pz4c->dtnew);
      }
      nrpic::MpiMin({&dt_next});
      if (pm->dt > 0.0 && dt_next > 0.0) { scale = std::min(dt_next/pm->dt, 2.0); }
    }
    par_for("nrpic_stagesrc", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                       m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                       m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
      const Real d_now = (det > 0.0) ? tm(m,n,k,j,i)*sqrt(det) : 0.0;
      const int ik = k - ks, ij = j - js, ii = i - is;
      d1(m,n,ik,ij,ii) = (valid && scale > 0.0) ? scale*(d_now - d0(m,n,ik,ij,ii)) : 0.0;
      d0(m,n,ik,ij,ii) = d_now;
    });
    pmy_pack->ptmunu->stage_rate_mode = rate_mode;
    pmy_pack->ptmunu->stage_tau = 0.0;
    tm_prev_valid = true;
    return;
  }

  if (!pmy_pack->ptmunu->step_density) {
    // first call: the source container exists only after the particle module has
    // been constructed, so the step arrays are allocated here
    pmy_pack->ptmunu->AllocateStepSources();
    pmy_pack->ptmunu->lambda8pi = nropt.lambda/(8.0*M_PI);
    int nmb = std::max((pmy_pack->nmb_thispack), (pmy_pack->pmesh->nmb_maxperrank));
    Kokkos::realloc(tm_prev, nmb, Tmunu::N_Tmunu, indcs.nx3, indcs.nx2, indcs.nx1);
    tm_prev_valid = false;
  }
  auto ts = pmy_pack->ptmunu->u_tmunu_step;
  auto tp = tm_prev;
  const bool extrap = nropt.source_extrap && tm_prev_valid;
  // half the ratio of the coming step to the last one: the densities are extrapolated
  // to the middle of the coming step from the deposits at the two ends of the last one
  Real half = 0.5;
  {
    Mesh *pm = pmy_pack->pmesh;
    Real dt_next = std::min(2.0*pm->dt, dtnew);
    if (pmy_pack->pz4c != nullptr) {
      dt_next = std::min(dt_next, pm->cfl_no*pmy_pack->pz4c->dtnew);
    }
    nrpic::MpiMin({&dt_next});      // several ranks: the step is that of the whole mesh
    if (pm->dt > 0.0 && dt_next > 0.0) { half = 0.5*dt_next/pm->dt; }
  }
  par_for("nrpic_stepsrc", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                     m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                     m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
    const Real d = (det > 0.0) ? tm(m,n,k,j,i)*sqrt(det) : 0.0;
    ts(m,n,k,j,i) = extrap ? (d + half*(d - tp(m,n,k-ks,j-js,i-is))) : d;
    tp(m,n,k-ks,j-js,i-is) = d;
  });
  tm_prev_valid = true;
  // After a restart the densities for the coming step are those of the dump (they were
  // extrapolated from two deposits; one deposit cannot rebuild them).
  if (!ts_restart.empty()) {
    bool same = true;
    for (int d=0; d<5; ++d) {
      same = same && (ts_restart_dims[d] == static_cast<std::int64_t>(ts.extent(d)));
    }
    if (same) {
      auto tsh = Kokkos::create_mirror_view(Kokkos::HostSpace(), ts);
      std::memcpy(tsh.data(), ts_restart.data(), ts_restart.size()*sizeof(double));
      Kokkos::deep_copy(ts, tsh);
    }
    ts_restart.clear();
    ts_restart.shrink_to_fit();
  }
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicStageDeposit
//! \brief exact Lagrangian per-stage particle deposit at t^n + c_s dt for RK stages >= 2.
//! Eliminates both Bug 7 (AMR regrid tm_prev_valid=false reset spikes) and Bug 8
//! (Eulerian linear stage-extrapolation O(dt^3/sigma^5) skewness self-force).

TaskStatus Particles::NrpicStageDeposit(Driver *pdriver, int stage) {
  if (emv.on) { return NrpicEmvStageDeposit(pdriver, stage); }
  if (!nropt.source_stage_lagrangian || !nropt.deposit || nropt.newton ||
      nropt.metric != NrpicMetric::mesh || metric_is_static) {
    return TaskStatus::complete;
  }
  const Real cs = (pdriver != nullptr && stage >= 1 && stage <= 4)
                      ? pdriver->c_stage[stage - 1] : 0.0;
  if (cs <= 0.0) {
    return TaskStatus::complete;
  }
  Mesh *pm = pmy_pack->pmesh;
  const int np = nprtcl_thispack;
  const int np_global = nr_multirank ? pm->nprtcl_total : np;
  if (np_global <= 0) {
    return TaskStatus::complete;
  }
  const Real dt_s = cs * pm->dt;
  if (dt_s <= 0.0) {
    return TaskStatus::complete;
  }

  // Update met1 from the current RK stage ADM metric (met0 holds t^n from PrepareStep)
  NrpicFillMetric(met1);
  if (nropt.interp_bspline) { NrpicSharpenMetric(met1, met1s); }

  // Save particle state & deposit diagnostics so this stage deposit is side-effect free
  auto pr = prtcl_rdata;
  auto pi = prtcl_idata;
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
    auto rs = stage_rdata_save;
    auto isav = stage_idata_save;
    par_for("nrpic_stage_save", DevExeSpace(), 0, np - 1,
    KOKKOS_LAMBDA(const int p) {
      for (int v=0; v<nr; ++v) { rs(v,p) = pr(v,p); }
      for (int v=0; v<ni; ++v) { isav(v,p) = pi(v,p); }
    });
  }
  auto rs = stage_rdata_save;
  auto isav = stage_idata_save;
  const Real save_sum_mw = sum_mw;
  const Real save_dep[4] = {dep_sum[0], dep_sum[1], dep_sum[2], dep_sum[3]};
  const Real save_filt[4] = {dep_sum_filt[0], dep_sum_filt[1], dep_sum_filt[2], dep_sum_filt[3]};
  const bool save_epv = e_prev_valid;
  const long save_nbad = n_bad_det_total;
  const int  save_nrep = n_bad_det_reports;

  // Symplectic midpoint or GL4 prediction from (x^n, u^n) to (x(t^n + c_s dt), u(t^n + c_s dt))
  auto &indcs = pm->mb_indcs;
  const int gids_pack = pmy_pack->gids;
  const int nmb_pack = pmy_pack->nmb_thispack;
  if (nropt.variational_pic) {
    NrpicVariationalPush(dt_s, false);
  } else if (nropt.picard_glrk || nropt.variational_itd || nropt.emri_puncture) {
    auto sz = pmy_pack->pmb->mb_size.d_view;
    const int gids = gids_pack;
    const Real tol = nropt.tol;
    const int maxit = std::max(nropt.maxit, 60);
    const bool use_gl4 = (nropt.picard_glrk || emv.requested_gl4);
    nrpic::EmvMeshMetric mproto;
    mproto.interp = MapNrpicInterpToEmv(nropt.interp_mode);
    if (nropt.interp_bspline) {
      mproto.m0 = met0s;
      mproto.m1 = met1s;
      mproto.m_prev = (met_prev_valid && met_prevs.extent_int(0) > 0) ? met_prevs : met0s;
    } else {
      mproto.m0 = met0;
      mproto.m1 = met1;
      mproto.m_prev = (met_prev_valid && met_prev.extent_int(0) > 0) ? met_prev : met0;
    }
    mproto.is_static = false;
    mproto.has_prev = (met_prev_valid && (nropt.picard_glrk || nropt.variational_itd) &&
                       met_dt_prev > 0.0);
    mproto.dt_ratio = (met_dt_prev > 0.0) ? (dt_s / met_dt_prev) : 1.0;
    mproto.ist[0] = indcs.is; mproto.ist[1] = indcs.js; mproto.ist[2] = indcs.ks;
    mproto.ncell[0] = indcs.nx1 + 2*indcs.ng;
    mproto.ncell[1] = indcs.nx2 + 2*indcs.ng;
    mproto.ncell[2] = indcs.nx3 + 2*indcs.ng;

    nrpic::EmriPunctureData punc_data;
    if (nropt.emri_puncture) {
      BuildEmriPunctureData(pmy_pack, this, met0, punc_data);
    }
    const int punc_tag = nropt.emri_punc_tag;

    if (np > 0) {
      par_for("nrpic_stage_pred_var", DevExeSpace(), 0, np - 1,
      KOKKOS_LAMBDA(const int p) {
        if (pr(IPM, p) <= 0.0) return;
        const int m = pi(PGID, p) - gids;
        if (m < 0 || m >= nmb_pack) return;
        Real x[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
        Real u[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};
        nrpic::EmvMeshMetric met = mproto;
        met.m = m;
        met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
        met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;
        if (punc_data.active && (punc_tag < 0 || pi(PTAG, p) == punc_tag)) {
          met.punc = punc_data;
        }
        nrpic::EmvZeroField zf;
        nrpic::EmvMpNone mpnone;
        Real dtau = 0.0;
        if (use_gl4) {
          (void) nrpic::PushGL4Emv(met, zf, mpnone, dt_s, tol, maxit, 1, x, u, 1.0, 0.0, dtau);
        } else {
          (void) nrpic::PushMidpointEmv(met, zf, mpnone, dt_s, tol, maxit, 1, x, u, 1.0, 0.0, dtau);
        }
        pr(IPX, p) = x[0]; pr(IPY, p) = x[1]; pr(IPZ, p) = x[2];
        pr(IPVX, p) = u[0]; pr(IPVY, p) = u[1]; pr(IPVZ, p) = u[2];
      });
    }
  } else {
    auto sz = pmy_pack->pmb->mb_size.d_view;
    const int gids = gids_pack;
    const Real tol = nropt.tol;
    const int maxit = nropt.maxit;
    nrpic::MeshMetric proto;
    proto.interp = nropt.interp_mode;
    if (nropt.interp_bspline) {
      proto.m0 = met0s;
      proto.m1 = met1s;
    } else {
      proto.m0 = met0;
      proto.m1 = met1;
    }
    proto.is_static = false;
    proto.ist[0] = indcs.is; proto.ist[1] = indcs.js; proto.ist[2] = indcs.ks;
    proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
    proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
    proto.ncell[2] = indcs.nx3 + 2*indcs.ng;

    if (np > 0) {
      par_for("nrpic_stage_pred", DevExeSpace(), 0, np - 1,
      KOKKOS_LAMBDA(const int p) {
        if (pr(IPM,p) <= 0.0) return;
        const int m = pi(PGID,p) - gids;
        if (m < 0 || m >= nmb_pack) return;
        Real x[3] = {pr(IPX,p), pr(IPY,p), pr(IPZ,p)};
        Real u[3] = {pr(IPVX,p), pr(IPVY,p), pr(IPVZ,p)};
        nrpic::MeshMetric met = proto;
        met.m = m;
        met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
        met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;
        Real dtau = 0.0;
        (void) nrpic::PushMidpoint(met, dt_s, tol, maxit, x, u, 1.0, dtau);
        pr(IPX,p) = x[0]; pr(IPY,p) = x[1]; pr(IPZ,p) = x[2];
        pr(IPVX,p) = u[0]; pr(IPVY,p) = u[1]; pr(IPVZ,p) = u[2];
      });
    }
  }
  NrpicAssignBlocks();
  // Trial stage push does not migrate particles across ranks: keep saved local MeshBlock
  // GID if a particle stepped onto a remote rank (c_s*dt stays inside its ghost halo, and
  // NrpicMpiDepositRemote forwards off-rank cloud cells automatically).
  if (np > 0) {
    par_for("nrpic_stage_clamp_gid", DevExeSpace(), 0, np - 1,
    KOKKOS_LAMBDA(const int p) {
      const int g = pi(PGID, p);
      if (g >= 0 && (g < gids_pack || g >= gids_pack + nmb_pack)) {
        pi(PGID, p) = isav(PGID, p);
      }
    });
  }

  // Deposit + filter at predicted stage position, then copy densitized sources into u_tmunu_step
  if (nropt.emri_puncture) { NrpicEmriUpdatePunctureHook(); }
  NrpicDepositSources();
  NrpicFilterSources();
  if (!pmy_pack->ptmunu->step_density) {
    pmy_pack->ptmunu->AllocateStepSources();
    pmy_pack->ptmunu->lambda8pi = nropt.lambda/(8.0*M_PI);
  }
  auto tm = pmy_pack->ptmunu->u_tmunu;
  auto ts = pmy_pack->ptmunu->u_tmunu_step;
  auto m1 = met1;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb1 = nmb_pack - 1;
  const int nv1 = Tmunu::N_Tmunu - 1;
  if (nmb_pack > 0) {
    par_for("nrpic_stage_copy", DevExeSpace(), 0, nmb1, 0, nv1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                       m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                       m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
      ts(m,n,k,j,i) = (det > 0.0 && det < 1.0e300) ? tm(m,n,k,j,i)*sqrt(det) : 0.0;
    });
  }

  // Restore exact t^n particle state & diagnostics
  if (np > 0) {
    par_for("nrpic_stage_restore", DevExeSpace(), 0, np - 1,
    KOKKOS_LAMBDA(const int p) {
      for (int v=0; v<nr; ++v) { pr(v,p) = rs(v,p); }
      for (int v=0; v<ni; ++v) { pi(v,p) = isav(v,p); }
    });
  }
  sum_mw = save_sum_mw;
  for (int n=0; n<4; ++n) {
    dep_sum[n] = save_dep[n];
    dep_sum_filt[n] = save_filt[n];
  }
  e_prev_valid = save_epv;
  n_bad_det_total = save_nbad;
  n_bad_det_reports = save_nrep;
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicAddLambda
//! \brief adds a cosmological constant Lambda to the sources as vacuum energy,
//!   E += Lambda/(8 pi),  S_ij -= Lambda/(8 pi) gamma_ij,
//! after the particle sources have been deposited and filtered

void Particles::NrpicAddLambda() {
  if (nropt.lambda == 0.0) return;
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  auto tm = pmy_pack->ptmunu->u_tmunu;
  auto m1 = met1;
  const Real rl = nropt.lambda/(8.0*M_PI);
  par_for("nrpic_lambda", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    tm(m,Tmunu::I_Tmunu_E,k,j,i)   += rl;
    tm(m,Tmunu::I_Tmunu_Sxx,k,j,i) -= rl*m1(m,NRM_GXX,k,j,i);
    tm(m,Tmunu::I_Tmunu_Sxy,k,j,i) -= rl*m1(m,NRM_GXY,k,j,i);
    tm(m,Tmunu::I_Tmunu_Sxz,k,j,i) -= rl*m1(m,NRM_GXZ,k,j,i);
    tm(m,Tmunu::I_Tmunu_Syy,k,j,i) -= rl*m1(m,NRM_GYY,k,j,i);
    tm(m,Tmunu::I_Tmunu_Syz,k,j,i) -= rl*m1(m,NRM_GYZ,k,j,i);
    tm(m,Tmunu::I_Tmunu_Szz,k,j,i) -= rl*m1(m,NRM_GZZ,k,j,i);
  });
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicUpdateTimeStep
//! \brief with <particles> dt_expansion = f > 0, limits the coming step to the fraction
//! f of the expansion time 3/|<alpha Khat>| (cell mean).  In a cosmological run that
//! starts with the Hubble radius inside the box, the Courant step of the mesh is a
//! sizeable fraction of the expansion time at first, and the error of the time
//! integrator on the homogeneous background, committed in the first steps, stays in the
//! solution as a uniform violation of the Hamiltonian constraint.  The limit acts only
//! while the expansion is fast; later the step is the Courant step.

void Particles::NrpicUpdateTimeStep() {
  dtnew = dt_user;
  if (nropt.dt_expansion <= 0.0 || pmy_pack->pz4c == nullptr) return;
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int ncell = nmb*n3*n2*n1;
  auto u0 = pmy_pack->pz4c->u0;
  const int ikh = pmy_pack->pz4c->I_Z4C_KHAT, ial = pmy_pack->pz4c->I_Z4C_ALPHA;
  Real sum = 0.0;
  Kokkos::parallel_reduce("nrpic_exprate", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
  KOKKOS_LAMBDA(const int idx, Real &ls) {
    int m = idx/(n3*n2*n1);
    int rem = idx - m*(n3*n2*n1);
    int k = rem/(n2*n1);
    rem -= k*(n2*n1);
    int j = rem/n1;
    int i = rem - j*n1;
    ls += u0(m,ial,k+ks,j+js,i+is)*u0(m,ikh,k+ks,j+js,i+is);
  }, Kokkos::Sum<Real>(sum));
  Real cnt = static_cast<Real>(ncell);
#if MPI_PARALLEL_ENABLED
  Real buf[2] = {sum, cnt};
  MPI_Allreduce(MPI_IN_PLACE, buf, 2, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
  sum = buf[0]; cnt = buf[1];
#endif
  const Real rate = fabs(sum)/(3.0*cnt);
  if (rate > 0.0 && rate < 1.0e300) {
    dtnew = std::min(dtnew, nropt.dt_expansion/rate);
  }
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicDeposit
//! \brief deposits and filters the matter sources at t^{n+1} and re-evaluates the
//! constraints with them

TaskStatus Particles::NrpicDeposit(Driver *pdriver, int stage) {
  if (nropt.matter_stride > 1 && !nropt.newton && !matter_step_active) {
    return TaskStatus::complete;
  }
  if (!nropt.deposit) {
    if (emv.on) { NrpicEmvFinalizeCurrent(); }
    return TaskStatus::complete;
  }
  NrpicDepositSources();
  NrpicFilterSources();
  if (nropt.newton) {
    // potential of the deposited density, second half of the kick, diagnostics
    NrpicNewtonFinishStep(pdriver);
    return TaskStatus::complete;
  }
  NrpicUpdateTimeStep();
  NrpicStepSources();
  NrpicAddLambda();
  if (emv.on) { NrpicEmvFinalizeCurrent(); }
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  if (pz4c != nullptr) {
    switch (pmy_pack->pmesh->mb_indcs.ng) {
      case 2: pz4c->ADMConstraints<2>(pmy_pack); break;
      case 3: pz4c->ADMConstraints<3>(pmy_pack); break;
      case 4: pz4c->ADMConstraints<4>(pmy_pack); break;
    }
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicInitializeSources
//! \brief brings the particle module to a consistent state on the current mesh: metric
//! arrays, MeshBlock ownership and deposited sources.  Called at the start of a run,
//! after a restart, and after every change of the mesh by AMR.

void Particles::NrpicInitializeSources() {
  if (nr_multirank) { NrpicMpiUpdateCounts(); }      // several ranks: particle numbers
  if (nropt.newton) {
    nropt.matter_stride = 1;
  } else if (nropt.matter_stride > 1 && nropt.deposit && !nropt.source_stage_extrap) {
    nropt.source_stage_extrap = true;
  }
  NrpicResetMatterCycleState();
  if (nropt.metric != NrpicMetric::mesh) {
    if (pusher == ParticlesPusher::nrpic_vlasov) { NrpicVlasovInitializeOnMesh(); }
    if (emv.on) { NrpicEmvInitialize(); }
    return;
  }
  if (nropt.newton) {
    NrpicNewtonInitialize();
    return;
  }
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  if (pz4c != nullptr) {
    pz4c->Z4cToADM(pmy_pack);
  }
  // Reset 3-level quadratic metric history on startup / restart / AMR regrid
  met_prev_valid = false;
  met_dt_prev = 0.0;
  if (!metric_is_static && (nropt.picard_glrk || nropt.variational_itd)) {
    auto &indcs = pmy_pack->pmesh->mb_indcs;
    const int nmb_req = std::max(pmy_pack->nmb_thispack, pmy_pack->pmesh->nmb_maxperrank);
    const int n1 = indcs.nx1 + 2*indcs.ng;
    const int n2 = indcs.nx2 + 2*indcs.ng;
    const int n3 = indcs.nx3 + 2*indcs.ng;
    if (met_prev.extent_int(0) < nmb_req) {
      Kokkos::realloc(met_prev, nmb_req, NRM_NVAR, n3, n2, n1);
    }
    if (nropt.interp_bspline && met_prevs.extent_int(0) < nmb_req) {
      Kokkos::realloc(met_prevs, nmb_req, NRM_NVAR, n3, n2, n1);
    }
  }
  NrpicFillMetric(met1);
  if (nropt.interp_bspline) { NrpicSharpenMetric(met1, met1s); }
  if (nropt.emri_puncture) { NrpicEmriUpdatePunctureHook(); }
  if (pusher == ParticlesPusher::nrpic_vlasov) {
    NrpicVlasovInitializeOnMesh();
  } else {
    NrpicAssignBlocks();
    NrpicRemoveFlagged();
  }
  if (emv.on) { NrpicEmvInitialize(); }
  if (nropt.deposit) {
    // the mesh may have changed: the sources of the previous deposit are not usable.
    // Two deposits give the adaptive level cap a density estimate on the new mesh.
    e_prev_valid = false;
    tm_prev_valid = false;
    NrpicDepositSources();
    if (nropt.deposit_adaptive) {
      NrpicDepositSources();
    }
    NrpicFilterSources();
    NrpicUpdateTimeStep();
    NrpicStepSources();
    NrpicAddLambda();
    if (pmy_pack->pmaxwell != nullptr && pmy_pack->pmaxwell->opt.couple) {
      pmy_pack->pmaxwell->AssembleSources(false);
    }
    if (pz4c != nullptr) {
      switch (pmy_pack->pmesh->mb_indcs.ng) {
        case 2: pz4c->ADMConstraints<2>(pmy_pack); break;
        case 3: pz4c->ADMConstraints<3>(pmy_pack); break;
        case 4: pz4c->ADMConstraints<4>(pmy_pack); break;
      }
    }
  }
}

} // namespace particles
