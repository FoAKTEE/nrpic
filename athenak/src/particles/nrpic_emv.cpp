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
#include <type_traits>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "bvals/bvals.hpp"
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
  if (mode == nrpic::InterpMode::bspline_itd_tsc) return nrpic::EmvInterp::bspline_itd_tsc;
  if (mode == nrpic::InterpMode::bspline_itd_pcs) return nrpic::EmvInterp::bspline_itd_pcs;
  return nrpic::EmvInterp::hermite;
}

// Compile-time detection of @emv-core staggered DEC Maxwell interface (#74)
template <typename T, typename = void>
struct HasDecMaxwell : std::false_type {};

template <typename T>
struct HasDecMaxwell<
    T, std::void_t<decltype(std::declval<T *>()->IsDecStaggered()),
                   decltype(std::declval<T *>()->j_face),
                   decltype(std::declval<T *>()->e_face),
                   decltype(std::declval<T *>()->b_face),
                   decltype(std::declval<T *>()->e_face_old),
                   decltype(std::declval<T *>()->b_face_old),
                   decltype(std::declval<T *>()->ZeroCurrentFaces()),
                   decltype(std::declval<T *>()->SyncCurrentFaces())>>
    : std::true_type {};

template <typename MaxT>
bool MaxIsDecStaggered(MaxT *pmx) {
  if constexpr (HasDecMaxwell<MaxT>::value) {
    return (pmx != nullptr) && pmx->IsDecStaggered();
  } else {
    (void) pmx;
    return false;
  }
}

template <typename MaxT>
void MaxAttachDecFields(MaxT *pmx, nrpic::EmvMeshField &em_proto) {
  if constexpr (HasDecMaxwell<MaxT>::value) {
    if (pmx != nullptr && pmx->IsDecStaggered()) {
      em_proto.dec_staggered = true;
      const auto &ef0 = pmx->opt.evolve ? pmx->e_face_old : pmx->e_face;
      const auto &ef1 = pmx->e_face;
      const auto &bf0 = pmx->opt.evolve ? pmx->b_face_old : pmx->b_face;
      const auto &bf1 = pmx->b_face;
      em_proto.ef0_x1f = ef0.x1f; em_proto.ef0_x2f = ef0.x2f; em_proto.ef0_x3f = ef0.x3f;
      em_proto.ef1_x1f = ef1.x1f; em_proto.ef1_x2f = ef1.x2f; em_proto.ef1_x3f = ef1.x3f;
      em_proto.bf0_x1f = bf0.x1f; em_proto.bf0_x2f = bf0.x2f; em_proto.bf0_x3f = bf0.x3f;
      em_proto.bf1_x1f = bf1.x1f; em_proto.bf1_x2f = bf1.x2f; em_proto.bf1_x3f = bf1.x3f;
    }
  } else {
    (void) pmx;
    (void) em_proto;
  }
}

template <typename MaxT>
void MaxWriteDecCurrentFaces(MaxT *pmx, const DvceFaceFld4D<Real> &jface,
                             const int nmb, const RegionIndcs &indcs) {
  if constexpr (HasDecMaxwell<MaxT>::value) {
    if (pmx == nullptr || !pmx->IsDecStaggered() || nmb <= 0) return;
    pmx->ZeroCurrentFaces();
    auto dst = pmx->j_face;
    const int is = indcs.is, ie = indcs.ie;
    const int js = indcs.js, je = indcs.je;
    const int ks = indcs.ks, ke = indcs.ke;
    const int nmb1 = nmb - 1;
    par_for("emv_dec_j1f", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      dst.x1f(m, k, j, i) = jface.x1f(m, k, j, i);
    });
    par_for("emv_dec_j2f", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      dst.x2f(m, k, j, i) = jface.x2f(m, k, j, i);
    });
    par_for("emv_dec_j3f", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      dst.x3f(m, k, j, i) = jface.x3f(m, k, j, i);
    });
    pmx->SyncCurrentFaces();
  } else {
    (void) pmx; (void) jface; (void) nmb; (void) indcs;
  }
}

template <typename MaxT>
void MaxWriteInstantCurrentFaces(MaxT *pmx, const int nmb, const RegionIndcs &indcs) {
  if constexpr (HasDecMaxwell<MaxT>::value) {
    if (pmx == nullptr || !pmx->IsDecStaggered() || nmb <= 0) return;
    pmx->ExchangeCurrentGhosts();
    pmx->ZeroCurrentFaces();
    auto dst = pmx->j_face;
    auto uj = pmx->u_j;
    const int is = indcs.is, ie = indcs.ie;
    const int js = indcs.js, je = indcs.je;
    const int ks = indcs.ks, ke = indcs.ke;
    const int nmb1 = nmb - 1;
    const int ijx = MaxT::I_EMJ_JX, ijy = MaxT::I_EMJ_JY, ijz = MaxT::I_EMJ_JZ;
    par_for("emv_dec_inst1f", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      dst.x1f(m, k, j, i) = 0.5 * (uj(m, ijx, k, j, i - 1) + uj(m, ijx, k, j, i));
    });
    par_for("emv_dec_inst2f", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      dst.x2f(m, k, j, i) = 0.5 * (uj(m, ijy, k, j - 1, i) + uj(m, ijy, k, j, i));
    });
    par_for("emv_dec_inst3f", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      dst.x3f(m, k, j, i) = 0.5 * (uj(m, ijz, k - 1, j, i) + uj(m, ijz, k, j, i));
    });
    pmx->SyncCurrentFaces();
  } else {
    (void) pmx; (void) nmb; (void) indcs;
  }
}

// Compute exact full-step 2S-RK Butcher quadrature weights b[0..S-1] matching
// Driver (rk1, rk2, rk3, Ketcheson RK4()4[2S]) and Maxwell::CopyU/ExpRKUpdate.
int ComputeRkStageWeights(const Driver *pdriver, Real b_out[8]) {
  const int nstages = (pdriver != nullptr && pdriver->nexp_stages >= 1 &&
                       pdriver->nexp_stages <= 8) ? pdriver->nexp_stages : 1;
  const bool is_rk4 = (pdriver != nullptr && pdriver->integrator == "rk4");
  for (int k = 0; k < nstages; ++k) {
    Real u0 = 0.0, u1 = 0.0;
    for (int s = 0; s < nstages; ++s) {
      if (s == 0) {
        u1 = u0;
      } else if (is_rk4) {
        u1 += pdriver->delta[s] * u0;
      }
      const Real rhs = (s == k) ? 1.0 : 0.0;
      u0 = pdriver->gam0[s] * u0 + pdriver->gam1[s] * u1 + pdriver->beta[s] * rhs;
    }
    b_out[k] = u0;
  }
  return nstages;
}

void ZeroFaceField(DvceFaceFld4D<Real> &f) {
  Kokkos::deep_copy(DevExeSpace(), f.x1f, 0.0);
  Kokkos::deep_copy(DevExeSpace(), f.x2f, 0.0);
  Kokkos::deep_copy(DevExeSpace(), f.x3f, 0.0);
}

void AccumFaceField(DvceFaceFld4D<Real> &accum, const Real scale,
                    const DvceFaceFld4D<Real> &src, const int nmb,
                    const RegionIndcs &indcs) {
  if (nmb <= 0 || scale == 0.0) return;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = nmb - 1;
  par_for("emv_acc_f1", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    accum.x1f(m, k, j, i) += scale * src.x1f(m, k, j, i);
  });
  par_for("emv_acc_f2", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    accum.x2f(m, k, j, i) += scale * src.x2f(m, k, j, i);
  });
  par_for("emv_acc_f3", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    accum.x3f(m, k, j, i) += scale * src.x3f(m, k, j, i);
  });
}

void FinalizeTelescopeFaceField(DvceFaceFld4D<Real> &out,
                                const DvceFaceFld4D<Real> &tot,
                                const DvceFaceFld4D<Real> &accum,
                                const Real inv_bS, const int nmb,
                                const RegionIndcs &indcs) {
  if (nmb <= 0) return;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = nmb - 1;
  par_for("emv_tele_f1", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    out.x1f(m, k, j, i) = (tot.x1f(m, k, j, i) - accum.x1f(m, k, j, i)) * inv_bS;
  });
  par_for("emv_tele_f2", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    out.x2f(m, k, j, i) = (tot.x2f(m, k, j, i) - accum.x2f(m, k, j, i)) * inv_bS;
  });
  par_for("emv_tele_f3", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    out.x3f(m, k, j, i) = (tot.x3f(m, k, j, i) - accum.x3f(m, k, j, i)) * inv_bS;
  });
}

template <typename MaxT>
void WriteFaceFieldToMaxwell(MaxT *pmx, const DvceFaceFld4D<Real> &jface,
                             const DvceArray4D<Real> &rho_view, const int nmb,
                             const RegionIndcs &indcs) {
  if (pmx == nullptr || nmb <= 0) return;
  MaxWriteDecCurrentFaces(pmx, jface, nmb, indcs);
  pmx->ZeroCurrent();
  auto uj = pmx->u_j;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = nmb - 1;
  const int irho = MaxT::I_EMJ_RHOQ;
  const int ijx  = MaxT::I_EMJ_JX;
  const int ijy  = MaxT::I_EMJ_JY;
  const int ijz  = MaxT::I_EMJ_JZ;
  par_for("emv_jface_to_uj", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    uj(m, irho, k, j, i) = rho_view(m, k, j, i);
    uj(m, ijx,  k, j, i) = 0.5 * (jface.x1f(m, k, j, i) + jface.x1f(m, k, j, i + 1));
    uj(m, ijy,  k, j, i) = 0.5 * (jface.x2f(m, k, j, i) + jface.x2f(m, k, j + 1, i));
    uj(m, ijz,  k, j, i) = 0.5 * (jface.x3f(m, k, j, i) + jface.x3f(m, k + 1, j, i));
  });
}

// Globally consistent deposition level selection for Esirkepov ray x0 -> x1
template <class SizeViewT, class LevViewT>
KOKKOS_INLINE_FUNCTION
bool SelectEsirkepovLevel(const nrpic::EsirkepovGeometry &eg,
                          const SizeViewT &sz, const LevViewT &lev,
                          const int nmb, const int mo_in,
                          const bool mrank, const DvceArray2D<Real> &gbx,
                          const DvceArray2D<int> &gbl, const int gnmb,
                          const int nx1, const int nx2, const int nx3,
                          const int lcap_max, const int max_coarsen,
                          const Real x0[3], const Real x1[3],
                          int &mo_out, Real h[3], int &ldep) {
  int lev0 = 0;
  int mo = mo_in;
  if (mo >= 0 && mo < nmb) {
    lev0 = lev(mo);
    h[0] = sz(mo).dx1; h[1] = sz(mo).dx2; h[2] = sz(mo).dx3;
  } else if (mrank) {
    const Real xw0 = nrpic::WrapCoord(x0[0], eg.dmin[0], eg.dlen[0], eg.per[0]);
    const Real yw0 = nrpic::WrapCoord(x0[1], eg.dmin[1], eg.dlen[1], eg.per[1]);
    const Real zw0 = nrpic::WrapCoord(x0[2], eg.dmin[2], eg.dlen[2], eg.per[2]);
    const int g = nrpic::FindBlockGlobal(gbx, gnmb, xw0, yw0, zw0);
    if (g < 0) return false;
    lev0 = gbl(g, 0);
    h[0] = (gbx(g, 1) - gbx(g, 0)) / static_cast<Real>(nx1);
    h[1] = (gbx(g, 3) - gbx(g, 2)) / static_cast<Real>(nx2);
    h[2] = (gbx(g, 5) - gbx(g, 4)) / static_cast<Real>(nx3);
    mo = -1;
  } else {
    return false;
  }
  mo_out = mo;

  int lcap = lcap_max;
  if (lcap < lev0 - max_coarsen) { lcap = lev0 - max_coarsen; }
  ldep = lev0;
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
        const Real xi = (xe[d] - eg.gmin[d]) / h[d] - 0.5;
        xb0[d] = eg.gmin[d] + (floor(xi) + 0.5) * h[d];
      }
      for (int c = 0; c < 8; ++c) {
        const Real xf = nrpic::WrapCoord(xb0[0] + ((c & 1) ? h[0] : 0.0),
                                         eg.dmin[0], eg.dlen[0], eg.per[0]);
        const Real yf = nrpic::WrapCoord(xb0[1] + ((c & 2) ? h[1] : 0.0),
                                         eg.dmin[1], eg.dlen[1], eg.per[1]);
        const Real zf = nrpic::WrapCoord(xb0[2] + ((c & 4) ? h[2] : 0.0),
                                         eg.dmin[2], eg.dlen[2], eg.per[2]);
        const int mb = nrpic::FindBlock(sz, nmb, mo, xf, yf, zf);
        if (mb >= 0) {
          if (lev(mb) > lmax) { lmax = lev(mb); }
        } else if (mrank) {
          const int g = nrpic::FindBlockGlobal(gbx, gnmb, xf, yf, zf);
          if (g >= 0 && gbl(g, 0) > lmax) { lmax = gbl(g, 0); }
        }
      }
    }
    {
      const Real xm = nrpic::WrapCoord(0.5 * (x0[0] + x1[0]), eg.dmin[0], eg.dlen[0], eg.per[0]);
      const Real ym = nrpic::WrapCoord(0.5 * (x0[1] + x1[1]), eg.dmin[1], eg.dlen[1], eg.per[1]);
      const Real zm = nrpic::WrapCoord(0.5 * (x0[2] + x1[2]), eg.dmin[2], eg.dlen[2], eg.per[2]);
      const int mb = nrpic::FindBlock(sz, nmb, mo, xm, ym, zm);
      if (mb >= 0) {
        if (lev(mb) > lmax) { lmax = lev(mb); }
      } else if (mrank) {
        const int g = nrpic::FindBlockGlobal(gbx, gnmb, xm, ym, zm);
        if (g >= 0 && gbl(g, 0) > lmax) { lmax = gbl(g, 0); }
      }
    }
    lmax = (lmax > lcap) ? lcap : lmax;
    if (lmax > lev0) {
      const Real fac = 1.0 / static_cast<Real>(1 << (lmax - lev0));
      h[0] *= fac; h[1] *= fac; h[2] *= fac;
    }
    ldep = lmax;
  }
  return true;
}

KOKKOS_INLINE_FUNCTION
bool AabbOverlap1D(const Real alo, const Real ahi, const Real blo, const Real bhi,
                   const Real dlen, const bool per) {
  if (ahi >= blo && alo <= bhi) return true;
  if (!per) return false;
  if ((ahi + dlen) >= blo && (alo + dlen) <= bhi) return true;
  if ((ahi - dlen) >= blo && (alo - dlen) <= bhi) return true;
  return false;
}

constexpr int kMaxRayRanks = 32;
constexpr int kRayPacket = 11;

#if MPI_PARALLEL_ENABLED
void ExchangeRayRecords(MPI_Comm comm, const std::vector<int> &scnt,
                        const std::vector<Real> &sbuf, std::vector<Real> &rbuf) {
  const int nranks = global_variable::nranks;
  std::vector<int> rcnt(nranks, 0);
  MPI_Alltoall(const_cast<int *>(scnt.data()), 1, MPI_INT,
               rcnt.data(), 1, MPI_INT, comm);
  std::vector<int> soff(nranks + 1, 0), roff(nranks + 1, 0);
  for (int r = 0; r < nranks; ++r) {
    soff[r + 1] = soff[r] + scnt[r];
    roff[r + 1] = roff[r] + rcnt[r];
  }
  rbuf.resize(static_cast<std::size_t>(kRayPacket) * static_cast<std::size_t>(roff[nranks]));
  std::vector<MPI_Request> reqs;
  reqs.reserve(static_cast<std::size_t>(2 * nranks));
  for (int r = 0; r < nranks; ++r) {
    if (rcnt[r] > 0) {
      MPI_Request rq;
      MPI_Irecv(rbuf.data() + static_cast<std::size_t>(kRayPacket) * roff[r],
                kRayPacket * rcnt[r], MPI_ATHENA_REAL, r, 41, comm, &rq);
      reqs.push_back(rq);
    }
  }
  for (int r = 0; r < nranks; ++r) {
    if (scnt[r] > 0) {
      MPI_Request rq;
      MPI_Isend(const_cast<Real *>(sbuf.data() + static_cast<std::size_t>(kRayPacket) * soff[r]),
                kRayPacket * scnt[r], MPI_ATHENA_REAL, r, 41, comm, &rq);
      reqs.push_back(rq);
    }
  }
  if (!reqs.empty()) {
    MPI_Waitall(static_cast<int>(reqs.size()), reqs.data(), MPI_STATUSES_IGNORE);
  }
}
#endif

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
      has("emv_stage_esirkepov") || has("emv_tetrad") ||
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
  // bspline, bspline_itd_tsc, bspline_itd_pcs, or linear
  if (has("emv_interp")) {
    const std::string istr = pin->GetString("particles", "emv_interp");
    if (istr == "quintic") {
      emv.interp = nrpic::EmvInterp::quintic;
    } else if (istr == "hermite") {
      emv.interp = nrpic::EmvInterp::hermite;
    } else if (istr == "bspline") {
      emv.interp = nrpic::EmvInterp::bspline;
    } else if (istr == "bspline_itd_tsc") {
      emv.interp = nrpic::EmvInterp::bspline_itd_tsc;
    } else if (istr == "bspline_itd_pcs") {
      emv.interp = nrpic::EmvInterp::bspline_itd_pcs;
    } else if (istr == "bspline_itd") {
      emv.interp = (nropt.deposit_shape == 2)
                       ? nrpic::EmvInterp::bspline_itd_tsc
                       : nrpic::EmvInterp::bspline_itd_pcs;
    } else if (istr == "linear") {
      emv.interp = nrpic::EmvInterp::linear;
    } else {
      EmvFatal("<particles> emv_interp = '" + istr
               + "' not recognized (quintic, hermite, bspline, bspline_itd, "
                 "bspline_itd_tsc, bspline_itd_pcs, linear)");
    }
  } else if (has("interp") || nropt.variational_itd) {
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

  // Exact 2S-RK stage-ray Esirkepov and orthonormal tetrad momentum options
  if (has("emv_stage_esirkepov")) {
    emv.stage_esirkepov = pin->GetBoolean("particles", "emv_stage_esirkepov");
  }
  if (has("emv_tetrad")) {
    emv.tetrad_momentum = pin->GetBoolean("particles", "emv_tetrad");
  }

  // Stage-accurate deposition in before_stagen
  const bool maxwell_evolves = has_maxwell && pmy_pack->pmaxwell->opt.evolve;
  const bool default_stage_dep =
      emv.deposit_current &&
      (nropt.source_stage_lagrangian ||
       (maxwell_evolves &&
        (emv.deposit == nrpic::EmvDeposit::bspline ||
         (emv.deposit == nrpic::EmvDeposit::esirkepov && emv.stage_esirkepov))));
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
    } else if (mstr == "tetrad_mp") {
      emv.mp_mode = nrpic::EmvMpMode::tetrad_mp;
    } else if (mstr == "gpg_extremal") {
      emv.mp_mode = nrpic::EmvMpMode::gpg_extremal;
    } else {
      EmvFatal("<particles> emv_mp_mode = '" + mstr
               + "' not recognized (equilibrium, spherical, tetrad_mp, gpg_extremal)");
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
    if (emv.deposit == nrpic::EmvDeposit::esirkepov) {
      if (emv_jface_accum == nullptr || emv_jface_accum->x1f.extent_int(0) < nmb) {
        emv_jface_accum = std::make_unique<DvceFaceFld4D<Real>>("emv_jface_acc", nmb, n3, n2, n1);
      }
      if (emv_jface_stage == nullptr || emv_jface_stage->x1f.extent_int(0) < nmb) {
        emv_jface_stage = std::make_unique<DvceFaceFld4D<Real>>("emv_jface_stg", nmb, n3, n2, n1);
      }
    }
    if (emv_rho0.extent_int(0) < nmb) {
      Kokkos::realloc(emv_rho0, nmb, n3, n2, n1);
      Kokkos::realloc(emv_rho1, nmb, n3, n2, n1);
    }
    if (emv.nfilter_j > 0 && emv_jwork.extent_int(0) < nmb) {
      Kokkos::realloc(emv_jwork, nmb, maxwell::Maxwell::nemj, n3, n2, n1);
    }
  }

  if (has_maxwell && pmy_pack->pmaxwell->opt.evolve &&
      (nropt.picard_glrk || nropt.variational_itd)) {
    if (emv_em_prev.extent_int(0) < nmb) {
      Kokkos::realloc(emv_em_prev, nmb, 6, n3, n2, n1);
      emv_em_prev_valid = false;
    }
    if (emv.interp == nrpic::EmvInterp::bspline && emv_em_prevs.extent_int(0) < nmb) {
      Kokkos::realloc(emv_em_prevs, nmb, 6, n3, n2, n1);
      emv_em_prev_valid = false;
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

void Particles::NrpicEmvMarkDecStartupRefresh() {
  if (!emv.on) return;
  maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
  if (pmx != nullptr && MaxIsDecStaggered(pmx)) {
    emv_refresh_init_gauss = true;
  }
}

void Particles::NrpicEmvRefreshDecStartup() {
  if (!emv.on || !emv_refresh_init_gauss) return;
  emv_refresh_init_gauss = false;
  emv_last_gauss_err = 0.0;
  emv_max_gauss_err = 0.0;
  NrpicEmvUpdateDiagnostics();
  if (emv.hist_dcycle > 0) {
    Mesh *pm = pmy_pack->pmesh;
    NrpicEmvWriteHistory(pm->time, pm->ncycle, true);
  }
}

void Particles::NrpicEmvSaveFields() {
  if (!emv.on) return;
  emv_stage_pushed = false;
  if (emv.interp == nrpic::EmvInterp::bspline && nropt.metric == NrpicMetric::mesh &&
      !nropt.interp_bspline && !metric_is_static) {
    if (met_prevs.extent_int(0) > 0 && met_dt_prev > 0.0) {
      auto tmp = met_prevs;
      met_prevs = met0s;
      met0s = met1s;
      met1s = tmp;
    } else {
      std::swap(met0s, met1s);
    }
  }
  maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
  if (pmx == nullptr) return;
  if (pmx->opt.evolve && emv_em_prev.extent_int(0) > 0 && met_dt_prev > 0.0) {
    auto &indcs = pmy_pack->pmesh->mb_indcs;
    const int n1 = indcs.nx1 + 2*indcs.ng;
    const int n2 = indcs.nx2 + 2*indcs.ng;
    const int n3 = indcs.nx3 + 2*indcs.ng;
    const int nmb1 = pmy_pack->nmb_thispack - 1;
    auto dst = emv_em_prev;
    auto src = pmx->u_old;
    const EmvIdx6 vidx = {{
      maxwell::Maxwell::I_EM_EX, maxwell::Maxwell::I_EM_EY, maxwell::Maxwell::I_EM_EZ,
      maxwell::Maxwell::I_EM_BX, maxwell::Maxwell::I_EM_BY, maxwell::Maxwell::I_EM_BZ
    }};
    par_for("emv_save_em_prev", DevExeSpace(), 0, nmb1, 0, 5, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int q, const int k, const int j, const int i) {
      dst(m, q, k, j, i) = src(m, vidx.v[q], k, j, i);
    });
    if (emv.interp == nrpic::EmvInterp::bspline && emv_em_prevs.extent_int(0) > 0) {
      std::swap(emv_em_prevs, emv_em0s);
    }
    emv_em_prev_valid = true;
  } else {
    emv_em_prev_valid = false;
  }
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
  emv_stage_pushed = false;
  emv_em_prev_valid = false;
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

  // Deposit initial (rho_Q, calJ^i) into pmaxwell->u_j (and j_face if DEC staggered)
  if (pmx != nullptr && emv.deposit_current) {
    const bool force_cic = (emv.deposit == nrpic::EmvDeposit::esirkepov);
    NrpicEmvDepositInstantaneous(pmx->u_j, force_cic);
    if (force_cic && nr_multirank) {
      // Exact MPI-exchanged CIC rho_Q at t = 0 across rank boundaries via zero-length rays
      if (np > 0 && emv_seg_x0.extent_int(1) < np) {
        Kokkos::realloc(emv_seg_x0, 3, np);
        Kokkos::realloc(emv_seg_x1, 3, np);
        Kokkos::realloc(emv_seg_q, np);
        Kokkos::realloc(emv_seg_gid, np);
      }
      if (np > 0) {
        auto pr = prtcl_rdata;
        auto pi = prtcl_idata;
        auto seg_x0 = emv_seg_x0;
        auto seg_x1 = emv_seg_x1;
        auto seg_q = emv_seg_q;
        auto seg_gid = emv_seg_gid;
        const bool zm_null = nropt.zero_mass_null;
        par_for("emv_init_zray", DevExeSpace(), 0, np - 1, KOKKOS_LAMBDA(const int p) {
          const int gid = pi(PGID, p);
          const Real mp = pr(IPM, p);
          const Real qp = pr(IPQ, p);
          const Real eps = (mp > 0.0 || (mp == 0.0 && !zm_null)) ? 1.0 : 0.0;
          if (gid < 0 || eps < 0.5 || qp == 0.0) {
            seg_gid(p) = -1; seg_q(p) = 0.0;
            return;
          }
          seg_x0(0, p) = seg_x1(0, p) = pr(IPX, p);
          seg_x0(1, p) = seg_x1(1, p) = pr(IPY, p);
          seg_x0(2, p) = seg_x1(2, p) = pr(IPZ, p);
          seg_q(p) = qp;
          seg_gid(p) = gid;
        });
      }
      NrpicEmvComputeEsirkepovInto(1.0, *emv_jface, emv_rho0, emv_rho1, false);
      auto &indcs = pmy_pack->pmesh->mb_indcs;
      const int nmb1 = pmy_pack->nmb_thispack - 1;
      auto uj = pmx->u_j;
      auto r1 = emv_rho1;
      const int irho = maxwell::Maxwell::I_EMJ_RHOQ;
      par_for("emv_init_mpi_rho", DevExeSpace(), 0, nmb1,
              indcs.ks, indcs.ke, indcs.js, indcs.je, indcs.is, indcs.ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        uj(m, irho, k, j, i) = r1(m, k, j, i);
      });
    }
    if (emv.nfilter_j > 0) {
      NrpicEmvFilterCurrent(pmx->u_j);
    }
    MaxWriteInstantCurrentFaces(pmx, pmy_pack->nmb_thispack, pmy_pack->pmesh->mb_indcs);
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

namespace {

struct EmvAhExcList {
  int nah = 0;
  Real c[4][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
  Real r2[4]   = {0.0, 0.0, 0.0, 0.0};
};

struct EmvPushCfg {
  Real dt = 0.0;
  Real tol = 1.0e-12;
  Real alpha_exc = -1.0;
  Real freeze_alpha = 0.0;
  Real freeze_chi = 0.0;
  Real default_qm = 0.0;
  Real tnow = 0.0;
  int np = 0;
  int gids = 0;
  int nmb_pack = 0;
  int maxit = 60;
  int max_sub = 16;
  int triad_kind = 0;
  bool update_state_diag = true;
  bool stage_predict = false;
  bool record_esirkepov = false;
  bool zm_null = false;
};

template <bool kTet, bool kGL4, class MpT, class SizeViewT>
void LaunchEmvMeshPush(const EmvPushCfg &cfg, const EmvAhExcList &ahexc,
                       const nrpic::EmvMeshMetric &met_proto,
                       const nrpic::EmvMeshField &em_proto, const MpT &mp_proto_t,
                       const SizeViewT &sz, DvceArray2D<Real> &pr, DvceArray2D<int> &pi,
                       DvceArray2D<Real> &seg_x0, DvceArray2D<Real> &seg_x1,
                       DvceArray1D<Real> &seg_q, DvceArray1D<int> &seg_gid,
                       int &nun, int &mxit, int &nfrz) {
  Kokkos::parallel_reduce("nrpic_emv_push_mesh", Kokkos::RangePolicy<DevExeSpace>(0, cfg.np),
  KOKKOS_LAMBDA(const int p, int &lnun, int &lmxit, int &lfrz) {
    if (cfg.record_esirkepov) {
      seg_gid(p) = -1;
      seg_q(p) = 0.0;
    }
    if (pi(PGID, p) < 0) return;

    Real x[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
    Real u[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};
    const Real x0[3] = {x[0], x[1], x[2]};
    const Real mp = pr(IPM, p);
    const Real qp = pr(IPQ, p);
    const Real eps = (mp > 0.0 || (mp == 0.0 && !cfg.zm_null)) ? 1.0 : 0.0;

    if (mp < 0.0 && cfg.tnow + 0.5*cfg.dt < -mp) return;
    if (cfg.stage_predict && mp < 0.0) return;
    const bool launch = (mp < 0.0 && pr(IPTAU, p) == 0.0);

    Real qm = 0.0;
    if (eps > 0.5) {
      if (mp > 0.0) {
        qm = qp / mp;
      } else {
        qm = (cfg.default_qm != 0.0 && qp == 0.0) ? cfg.default_qm : qp;
      }
    }

    const int m = pi(PGID, p) - cfg.gids;
    if (m < 0 || m >= cfg.nmb_pack) return;
    nrpic::EmvMeshMetric met = met_proto;
    met.m = m;
    met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
    met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;

    nrpic::EmvMeshField emf = em_proto;
    emf.m = m;
    emf.xmin[0] = sz(m).x1min; emf.xmin[1] = sz(m).x2min; emf.xmin[2] = sz(m).x3min;
    emf.idx[0] = 1.0/sz(m).dx1; emf.idx[1] = 1.0/sz(m).dx2; emf.idx[2] = 1.0/sz(m).dx3;

    MpT mpbg = mp_proto_t;
    if constexpr (std::is_same_v<MpT, nrpic::EmvMpBackground>) {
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

    Real dtau = 0.0;
    int it = 0;
    bool excise = false;
    int code = -2;
    bool frozen = false;
    if (cfg.alpha_exc > 0.0 || cfg.freeze_alpha > 0.0 || cfg.freeze_chi > 0.0) {
      nrpic::AdmPoint ap;
      met.EvalAt(0.0, x, ap);
      if (cfg.alpha_exc > 0.0 && qp == 0.0 && ap.alp < cfg.alpha_exc) {
        excise = true;
      } else if (cfg.freeze_alpha > 0.0 || cfg.freeze_chi > 0.0) {
        const Real det_g = adm::SpatialDet(ap.g[0][0], ap.g[0][1], ap.g[0][2],
                                           ap.g[1][1], ap.g[1][2], ap.g[2][2]);
        const Real chi_p = (det_g > 0.0) ? pow(det_g, -1.0 / 3.0) : 0.0;
        if ((cfg.freeze_alpha > 0.0 && ap.alp < cfg.freeze_alpha) ||
            (cfg.freeze_chi > 0.0 && chi_p < cfg.freeze_chi)) {
          frozen = true;
        }
      }
    }
    for (int n = 0; n < ahexc.nah; ++n) {
      const Real d2 = SQR(x[0] - ahexc.c[n][0]) + SQR(x[1] - ahexc.c[n][1])
                      + SQR(x[2] - ahexc.c[n][2]);
      if (d2 < ahexc.r2[n]) {
        if (!excise) { code = -3; }
        excise = true;
      }
    }
    if (!excise && !frozen) {
      if constexpr (kTet && kGL4) {
        it = nrpic::PushGL4TetradEmv(met, emf, mpbg, cfg.triad_kind, cfg.dt, cfg.tol,
                                     cfg.maxit, cfg.max_sub, x, u, eps, qm, dtau);
      } else if constexpr (kTet && !kGL4) {
        it = nrpic::PushMidpointTetradEmv(met, emf, mpbg, cfg.triad_kind, cfg.dt, cfg.tol,
                                          cfg.maxit, cfg.max_sub, x, u, eps, qm, dtau);
      } else if constexpr (!kTet && kGL4) {
        it = nrpic::PushGL4Emv(met, emf, mpbg, cfg.dt, cfg.tol, cfg.maxit, cfg.max_sub,
                               x, u, eps, qm, dtau);
      } else {
        it = nrpic::PushMidpointEmv(met, emf, mpbg, cfg.dt, cfg.tol, cfg.maxit,
                                    cfg.max_sub, x, u, eps, qm, dtau);
      }
    } else if (!excise && frozen) {
      lfrz += 1;
    }

    if (it < 0) { lnun += 1; it = -it; }
    lmxit = (it > lmxit) ? it : lmxit;
    const Real chk = x[0] + x[1] + x[2] + u[0] + u[1] + u[2];
    if (!Kokkos::isfinite(chk)) {
      if (!excise) { code = -4; }
      excise = true;
    }
    if (excise) {
      if (cfg.update_state_diag) { pi(PGID, p) = code; }
    } else {
      pr(IPX, p) = x[0]; pr(IPY, p) = x[1]; pr(IPZ, p) = x[2];
      pr(IPVX, p) = u[0]; pr(IPVY, p) = u[1]; pr(IPVZ, p) = u[2];
      if (cfg.update_state_diag) { pr(IPTAU, p) += dtau; }
      if (cfg.record_esirkepov) {
        seg_x0(0, p) = x0[0]; seg_x0(1, p) = x0[1]; seg_x0(2, p) = x0[2];
        seg_x1(0, p) = x[0];  seg_x1(1, p) = x[1];  seg_x1(2, p) = x[2];
        seg_q(p) = (eps > 0.5) ? qp : 0.0;
        seg_gid(p) = pi(PGID, p);
      }
    }
  }, Kokkos::Sum<int>(nun), Kokkos::Max<int>(mxit), Kokkos::Sum<int>(nfrz));
}

template <class MetT, bool kTet, bool kGL4>
void LaunchEmvAnalyticPush(const EmvPushCfg &cfg, const MetT &met_val,
                           DvceArray2D<Real> &pr, DvceArray2D<int> &pi,
                           DvceArray2D<Real> &seg_x0, DvceArray2D<Real> &seg_x1,
                           DvceArray1D<Real> &seg_q, DvceArray1D<int> &seg_gid,
                           int &nun, int &mxit, int &nfrz) {
  Kokkos::parallel_reduce("nrpic_emv_push_ana", Kokkos::RangePolicy<DevExeSpace>(0, cfg.np),
  KOKKOS_LAMBDA(const int p, int &lnun, int &lmxit, int &lfrz) {
    if (cfg.record_esirkepov) {
      seg_gid(p) = -1;
      seg_q(p) = 0.0;
    }
    if (pi(PGID, p) < 0) return;

    Real x[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
    Real u[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};
    const Real x0[3] = {x[0], x[1], x[2]};
    const Real mp = pr(IPM, p);
    const Real qp = pr(IPQ, p);
    const Real eps = (mp > 0.0 || (mp == 0.0 && !cfg.zm_null)) ? 1.0 : 0.0;
    if (mp < 0.0 && cfg.tnow + 0.5*cfg.dt < -mp) return;
    if (cfg.stage_predict && mp < 0.0) return;

    Real dtau = 0.0;
    int it = 0;
    bool excise = false;
    int code = -2;
    nrpic::EmvZeroField emf;
    nrpic::EmvMpNone mpbg;
    if (cfg.alpha_exc > 0.0) {
      nrpic::AdmPoint ap; met_val.EvalAt(0.0, x, ap); excise = (ap.alp < cfg.alpha_exc);
    }
    if (!excise) {
      if constexpr (kTet && kGL4) {
        it = nrpic::PushGL4TetradEmv(met_val, emf, mpbg, cfg.triad_kind, cfg.dt, cfg.tol,
                                     cfg.maxit, cfg.max_sub, x, u, eps, 0.0, dtau);
      } else if constexpr (kTet && !kGL4) {
        it = nrpic::PushMidpointTetradEmv(met_val, emf, mpbg, cfg.triad_kind, cfg.dt,
                                          cfg.tol, cfg.maxit, cfg.max_sub, x, u, eps,
                                          0.0, dtau);
      } else if constexpr (!kTet && kGL4) {
        it = nrpic::PushGL4Emv(met_val, emf, mpbg, cfg.dt, cfg.tol, cfg.maxit,
                               cfg.max_sub, x, u, eps, 0.0, dtau);
      } else {
        it = nrpic::PushMidpointEmv(met_val, emf, mpbg, cfg.dt, cfg.tol, cfg.maxit,
                                    cfg.max_sub, x, u, eps, 0.0, dtau);
      }
    }
    (void) lfrz;
    if (it < 0) { lnun += 1; it = -it; }
    lmxit = (it > lmxit) ? it : lmxit;
    const Real chk = x[0] + x[1] + x[2] + u[0] + u[1] + u[2];
    if (!Kokkos::isfinite(chk)) {
      if (!excise) { code = -4; }
      excise = true;
    }
    if (excise) {
      if (cfg.update_state_diag) { pi(PGID, p) = code; }
    } else {
      pr(IPX, p) = x[0]; pr(IPY, p) = x[1]; pr(IPZ, p) = x[2];
      pr(IPVX, p) = u[0]; pr(IPVY, p) = u[1]; pr(IPVZ, p) = u[2];
      if (cfg.update_state_diag) { pr(IPTAU, p) += dtau; }
      if (cfg.record_esirkepov) {
        seg_x0(0, p) = x0[0]; seg_x0(1, p) = x0[1]; seg_x0(2, p) = x0[2];
        seg_x1(0, p) = x[0];  seg_x1(1, p) = x[1];  seg_x1(2, p) = x[2];
        seg_q(p) = (eps > 0.5) ? qp : 0.0;
        seg_gid(p) = pi(PGID, p);
      }
    }
  }, Kokkos::Sum<int>(nun), Kokkos::Max<int>(mxit), Kokkos::Sum<int>(nfrz));
}

template <class MetT>
void DispatchEmvAnalyticPush(const EmvPushCfg &cfg, const bool use_tetrad,
                             const bool use_gl4, const MetT &met_val,
                             DvceArray2D<Real> &pr, DvceArray2D<int> &pi,
                             DvceArray2D<Real> &seg_x0, DvceArray2D<Real> &seg_x1,
                             DvceArray1D<Real> &seg_q, DvceArray1D<int> &seg_gid,
                             int &nun, int &mxit, int &nfrz) {
  if (use_tetrad && use_gl4) {
    LaunchEmvAnalyticPush<MetT, true, true>(cfg, met_val, pr, pi, seg_x0, seg_x1,
                                            seg_q, seg_gid, nun, mxit, nfrz);
  } else if (use_tetrad && !use_gl4) {
    LaunchEmvAnalyticPush<MetT, true, false>(cfg, met_val, pr, pi, seg_x0, seg_x1,
                                             seg_q, seg_gid, nun, mxit, nfrz);
  } else if (!use_tetrad && use_gl4) {
    LaunchEmvAnalyticPush<MetT, false, true>(cfg, met_val, pr, pi, seg_x0, seg_x1,
                                             seg_q, seg_gid, nun, mxit, nfrz);
  } else {
    LaunchEmvAnalyticPush<MetT, false, false>(cfg, met_val, pr, pi, seg_x0, seg_x1,
                                              seg_q, seg_gid, nun, mxit, nfrz);
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvPush
//! \brief Advances relativistic charged particles in canonical Darboux (x^i, u_i) using
//! GL4 or implicit midpoint with 1/alpha-free covariant Lorentz force and optional
//! Well-Balanced Majumdar-Papapetrou splitting. When Esirkepov current deposition is
//! selected (and not in stage prediction), records exact unwrapped segments x^n -> x^{n+1}
//! and immediately computes exact cell-split ray-integral Esirkepov face currents.

void Particles::NrpicEmvPush(Real dt, bool update_state_diag, bool stage_predict,
                             bool force_record_esirkepov) {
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
      ((force_record_esirkepov || !stage_predict) && emv.deposit_current &&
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
  const bool use_tetrad = emv.tetrad_momentum;
  const int triad_kind = nropt.triad;
  const NrpicMetric msrc = nropt.metric;
  const Real bh_mass = nropt.mass, bh_spin = nropt.spin, lat_dx = nropt.lattice_dx;
  const Real alpha_exc = update_state_diag ? nropt.alpha_exc : -1.0;
  const Real freeze_alpha = emv.freeze_alpha;
  const Real freeze_chi = emv.freeze_chi;
  const bool zm_null = nropt.zero_mass_null;
  const Real default_qm = emv.q_over_m;
  const Real tnow = MatterStepStartTime();

  // Apparent-horizon excision list (only on full push)
  EmvAhExcList ahexc;
  if (update_state_diag && mesh_metric && nropt.ah_exc_factor > 0.0 &&
      pmy_pack->pz4c != nullptr) {
    for (auto &pah : pmy_pack->pz4c->pfastflow) {
      if (pah->ah_found && ahexc.nah < 4 && Kokkos::isfinite(pah->rr_min) &&
          pah->rr_min > 0.0 && pah->rr_min < 4.0*pah->initial_radius) {
        ahexc.c[ahexc.nah][0] = pah->center[0];
        ahexc.c[ahexc.nah][1] = pah->center[1];
        ahexc.c[ahexc.nah][2] = pah->center[2];
        ahexc.r2[ahexc.nah]   = SQR(nropt.ah_exc_factor*pah->rr_min);
        ++ahexc.nah;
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
      met_proto.m_prev = (met_prev_valid && met_prevs.extent_int(0) > 0)
                             ? met_prevs : met_proto.m0;
    } else {
      met_proto.m1 = met1;
      met_proto.m0 = metric_is_static ? met1 : met0;
      met_proto.m_prev = (met_prev_valid && met_prev.extent_int(0) > 0)
                             ? met_prev : met_proto.m0;
    }
    met_proto.is_static = metric_is_static;
    met_proto.has_prev = (!metric_is_static && met_prev_valid &&
                          (nropt.picard_glrk || nropt.variational_itd) &&
                          met_dt_prev > 0.0);
    met_proto.dt_ratio = (met_dt_prev > 0.0) ? (dt / met_dt_prev) : 1.0;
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
        em_proto.e_prev = (emv_em_prev_valid && emv_em_prevs.extent_int(0) > 0)
                              ? emv_em_prevs : em_proto.e0;
        for (int q = 0; q < 6; ++q) { em_proto.var_idx[q] = q; }
      } else {
        em_proto.e0 = pmx->opt.evolve ? pmx->u_old : pmx->u0;
        em_proto.e1 = pmx->u0;
        em_proto.e_prev = (emv_em_prev_valid && emv_em_prev.extent_int(0) > 0)
                              ? emv_em_prev : em_proto.e0;
        em_proto.var_idx[0] = maxwell::Maxwell::I_EM_EX;
        em_proto.var_idx[1] = maxwell::Maxwell::I_EM_EY;
        em_proto.var_idx[2] = maxwell::Maxwell::I_EM_EZ;
        em_proto.var_idx[3] = maxwell::Maxwell::I_EM_BX;
        em_proto.var_idx[4] = maxwell::Maxwell::I_EM_BY;
        em_proto.var_idx[5] = maxwell::Maxwell::I_EM_BZ;
      }
      em_proto.has_prev = (pmx->opt.evolve && emv_em_prev_valid &&
                           (nropt.picard_glrk || nropt.variational_itd) &&
                           met_dt_prev > 0.0);
      em_proto.dt_ratio = (met_dt_prev > 0.0) ? (dt / met_dt_prev) : 1.0;
      MaxAttachDecFields(pmx, em_proto);
      em_proto.ist[0] = indcs.is; em_proto.ist[1] = indcs.js; em_proto.ist[2] = indcs.ks;
      em_proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
      em_proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
      em_proto.ncell[2] = indcs.nx3 + 2*indcs.ng;
    }

    if (emv.well_balanced_mp &&
        (emv.mp_mode == nrpic::EmvMpMode::spherical ||
         emv.mp_mode == nrpic::EmvMpMode::tetrad_mp ||
         emv.mp_mode == nrpic::EmvMpMode::gpg_extremal ||
         emv_mp_eq_valid)) {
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

  EmvPushCfg cfg;
  cfg.dt = dt;
  cfg.tol = tol;
  cfg.alpha_exc = alpha_exc;
  cfg.freeze_alpha = freeze_alpha;
  cfg.freeze_chi = freeze_chi;
  cfg.default_qm = default_qm;
  cfg.tnow = tnow;
  cfg.np = np;
  cfg.gids = gids;
  cfg.nmb_pack = pmy_pack->nmb_thispack;
  cfg.maxit = maxit;
  cfg.max_sub = max_sub;
  cfg.triad_kind = triad_kind;
  cfg.update_state_diag = update_state_diag;
  cfg.stage_predict = stage_predict;
  cfg.record_esirkepov = record_esirkepov;
  cfg.zm_null = zm_null;

  int nun = 0, mxit = 0, nfrz = 0;
  if (msrc == NrpicMetric::mesh) {
    if (mp_proto.active) {
      if (use_tetrad && use_gl4) {
        LaunchEmvMeshPush<true, true>(cfg, ahexc, met_proto, em_proto, mp_proto, sz,
                                      pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                      emv_seg_gid, nun, mxit, nfrz);
      } else if (use_tetrad && !use_gl4) {
        LaunchEmvMeshPush<true, false>(cfg, ahexc, met_proto, em_proto, mp_proto, sz,
                                       pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                       emv_seg_gid, nun, mxit, nfrz);
      } else if (!use_tetrad && use_gl4) {
        LaunchEmvMeshPush<false, true>(cfg, ahexc, met_proto, em_proto, mp_proto, sz,
                                       pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                       emv_seg_gid, nun, mxit, nfrz);
      } else {
        LaunchEmvMeshPush<false, false>(cfg, ahexc, met_proto, em_proto, mp_proto, sz,
                                        pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                        emv_seg_gid, nun, mxit, nfrz);
      }
    } else {
      nrpic::EmvMpNone mp_none;
      if (use_tetrad && use_gl4) {
        LaunchEmvMeshPush<true, true>(cfg, ahexc, met_proto, em_proto, mp_none, sz,
                                      pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                      emv_seg_gid, nun, mxit, nfrz);
      } else if (use_tetrad && !use_gl4) {
        LaunchEmvMeshPush<true, false>(cfg, ahexc, met_proto, em_proto, mp_none, sz,
                                       pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                       emv_seg_gid, nun, mxit, nfrz);
      } else if (!use_tetrad && use_gl4) {
        LaunchEmvMeshPush<false, true>(cfg, ahexc, met_proto, em_proto, mp_none, sz,
                                       pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                       emv_seg_gid, nun, mxit, nfrz);
      } else {
        LaunchEmvMeshPush<false, false>(cfg, ahexc, met_proto, em_proto, mp_none, sz,
                                        pr, pi, emv_seg_x0, emv_seg_x1, emv_seg_q,
                                        emv_seg_gid, nun, mxit, nfrz);
      }
    }
  } else if (msrc == NrpicMetric::kerr_schild) {
    nrpic::EmvAnalyticMetricAdapter<nrpic::KerrSchildCart> met{{bh_mass, bh_spin}};
    DispatchEmvAnalyticPush(cfg, use_tetrad, use_gl4, met, pr, pi, emv_seg_x0,
                            emv_seg_x1, emv_seg_q, emv_seg_gid, nun, mxit, nfrz);
  } else if (msrc == NrpicMetric::kerr_schild_sph) {
    nrpic::EmvAnalyticMetricAdapter<nrpic::KerrSchildSph> met{{bh_mass, bh_spin}};
    DispatchEmvAnalyticPush(cfg, use_tetrad, use_gl4, met, pr, pi, emv_seg_x0,
                            emv_seg_x1, emv_seg_q, emv_seg_gid, nun, mxit, nfrz);
  } else if (msrc == NrpicMetric::boyer_lindquist) {
    nrpic::EmvAnalyticMetricAdapter<nrpic::BoyerLindquist> met{{bh_mass, bh_spin}};
    DispatchEmvAnalyticPush(cfg, use_tetrad, use_gl4, met, pr, pi, emv_seg_x0,
                            emv_seg_x1, emv_seg_q, emv_seg_gid, nun, mxit, nfrz);
  } else {
    nrpic::EmvAnalyticMetricAdapter<nrpic::LatticeMetric<nrpic::KerrSchildCart>> met{
        {{bh_mass, bh_spin}, {0.0, 0.0, 0.0}, {lat_dx, lat_dx, lat_dx}}};
    DispatchEmvAnalyticPush(cfg, use_tetrad, use_gl4, met, pr, pi, emv_seg_x0,
                            emv_seg_x1, emv_seg_q, emv_seg_gid, nun, mxit, nfrz);
  }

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
//! unwrapped segments x0 -> x1_unwrapped over dt into emv_jface/emv_rho0/emv_rho1.

void Particles::NrpicEmvComputeEsirkepov(Real dt) {
  if (!emv.on || !emv.deposit_current || pmy_pack->pmaxwell == nullptr || dt <= 0.0) {
    emv_esirkepov_ready = false;
    return;
  }
  NrpicEmvEnsureBuffers();
  NrpicEmvComputeEsirkepovInto(dt, *emv_jface, emv_rho0, emv_rho1, true);
  emv_esirkepov_ready = true;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvMpiExchangeEsirkepov
//! \brief Exchanges cross-rank Esirkepov ray segments (x0 -> x1, h, ldep, q) across MPI
//! ranks and deposits received remote rays onto local MeshBlocks (giving exact 1-GPU vs
//! multi-GPU parity for both rho_Q and DEC staggered face currents j_face).

void Particles::NrpicEmvMpiExchangeEsirkepov(Real dt, DvceFaceFld4D<Real> &jface_out,
                                             DvceArray4D<Real> &rho0_out,
                                             DvceArray4D<Real> &rho1_out) {
#if MPI_PARALLEL_ENABLED
  if (!nr_multirank || dt <= 0.0) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int np = nprtcl_thispack;
  const int nranks = global_variable::nranks;
  const int myrank = global_variable::my_rank;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto lev = pmy_pack->pmb->mb_lev.d_view;
  const int nmb = pmy_pack->nmb_thispack;
  const int gids = pmy_pack->gids;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int lcap_max = pm->root_level + nropt.deposit_max_level;
  const int max_coarsen = nropt.deposit_max_coarsen;
  auto gbx = gb_ext;
  auto gbl = gb_lr;
  const int gnmb = gb_nmb;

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
  MPI_Comm comm = pbval_part->mpi_comm_part;

  // (1) Count remote destination ranks touched by each boundary-crossing ray segment
  int npk = 0;
  DvceArray1D<int> poff("emv_mpi_ray_poff", np + 1);
  if (np > 0) {
    Kokkos::parallel_scan("emv_mpi_ray_cnt", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, int &upd, const bool final) {
      int n = 0;
      const int gid = seg_gid(p);
      const Real qp = seg_q(p);
      if (gid >= 0 && qp != 0.0) {
        const Real x0[3] = {seg_x0(0, p), seg_x0(1, p), seg_x0(2, p)};
        const Real x1[3] = {seg_x1(0, p), seg_x1(1, p), seg_x1(2, p)};
        int mo = -1, ldep = 0;
        Real h[3];
        if (SelectEsirkepovLevel(eg, sz, lev, nmb, gid - gids, true, gbx, gbl, gnmb,
                                 nx1, nx2, nx3, lcap_max, max_coarsen,
                                 x0, x1, mo, h, ldep)) {
          const Real lo[3] = {
            fmin(x0[0], x1[0]) - 1.5 * h[0],
            fmin(x0[1], x1[1]) - 1.5 * h[1],
            fmin(x0[2], x1[2]) - 1.5 * h[2]
          };
          const Real hi[3] = {
            fmax(x0[0], x1[0]) + 1.5 * h[0],
            fmax(x0[1], x1[1]) + 1.5 * h[1],
            fmax(x0[2], x1[2]) + 1.5 * h[2]
          };
          // O(1) GPU fast-path: skip interior rays strictly inside their own local MeshBlock
          const bool strictly_local = (mo >= 0 && mo < nmb) &&
              (lo[0] >= sz(mo).x1min && hi[0] < sz(mo).x1max) &&
              (lo[1] >= sz(mo).x2min && hi[1] < sz(mo).x2max) &&
              (lo[2] >= sz(mo).x3min && hi[2] < sz(mo).x3max);
          if (!strictly_local) {
            int rks[kMaxRayRanks];
            for (int g = 0; g < gnmb; ++g) {
              const int rk = gbl(g, 1);
              if (rk == myrank) continue;
              if (AabbOverlap1D(lo[0], hi[0], gbx(g, 0), gbx(g, 1), eg.dlen[0], eg.per[0]) &&
                  AabbOverlap1D(lo[1], hi[1], gbx(g, 2), gbx(g, 3), eg.dlen[1], eg.per[1]) &&
                  AabbOverlap1D(lo[2], hi[2], gbx(g, 4), gbx(g, 5), eg.dlen[2], eg.per[2])) {
                bool seen = false;
                for (int q = 0; q < n; ++q) {
                  if (rks[q] == rk) { seen = true; break; }
                }
                if (!seen && n < kMaxRayRanks) { rks[n++] = rk; }
              }
            }
          }
        }
      }
      if (final) { poff(p) = upd; }
      upd += n;
    }, npk);
  }

  // (2) Pack cross-rank ray packets and exchange via non-blocking MPI
  std::vector<int> scnt(nranks, 0);
  std::vector<Real> sbuf, rbuf;
  if (npk > 0) {
    DvceArray1D<int> prank("emv_mpi_ray_rk", npk);
    DvceArray1D<Real> pdat("emv_mpi_ray_dat", static_cast<std::size_t>(kRayPacket) * npk);
    par_for("emv_mpi_ray_pack", DevExeSpace(), 0, np - 1, KOKKOS_LAMBDA(const int p) {
      const int gid = seg_gid(p);
      const Real qp = seg_q(p);
      if (gid < 0 || qp == 0.0) return;
      const Real x0[3] = {seg_x0(0, p), seg_x0(1, p), seg_x0(2, p)};
      const Real x1[3] = {seg_x1(0, p), seg_x1(1, p), seg_x1(2, p)};
      int mo = -1, ldep = 0;
      Real h[3];
      if (!SelectEsirkepovLevel(eg, sz, lev, nmb, gid - gids, true, gbx, gbl, gnmb,
                                nx1, nx2, nx3, lcap_max, max_coarsen,
                                x0, x1, mo, h, ldep)) return;
      const Real lo[3] = {
        fmin(x0[0], x1[0]) - 1.5 * h[0],
        fmin(x0[1], x1[1]) - 1.5 * h[1],
        fmin(x0[2], x1[2]) - 1.5 * h[2]
      };
      const Real hi[3] = {
        fmax(x0[0], x1[0]) + 1.5 * h[0],
        fmax(x0[1], x1[1]) + 1.5 * h[1],
        fmax(x0[2], x1[2]) + 1.5 * h[2]
      };
      const bool strictly_local = (mo >= 0 && mo < nmb) &&
          (lo[0] >= sz(mo).x1min && hi[0] < sz(mo).x1max) &&
          (lo[1] >= sz(mo).x2min && hi[1] < sz(mo).x2max) &&
          (lo[2] >= sz(mo).x3min && hi[2] < sz(mo).x3max);
      if (strictly_local) return;

      int rks[kMaxRayRanks];
      int n = 0;
      for (int g = 0; g < gnmb; ++g) {
        const int rk = gbl(g, 1);
        if (rk == myrank) continue;
        if (AabbOverlap1D(lo[0], hi[0], gbx(g, 0), gbx(g, 1), eg.dlen[0], eg.per[0]) &&
            AabbOverlap1D(lo[1], hi[1], gbx(g, 2), gbx(g, 3), eg.dlen[1], eg.per[1]) &&
            AabbOverlap1D(lo[2], hi[2], gbx(g, 4), gbx(g, 5), eg.dlen[2], eg.per[2])) {
          bool seen = false;
          for (int q = 0; q < n; ++q) {
            if (rks[q] == rk) { seen = true; break; }
          }
          if (!seen && n < kMaxRayRanks) { rks[n++] = rk; }
        }
      }
      for (int s = 0; s < n; ++s) {
        const int idx = poff(p) + s;
        const std::size_t o = static_cast<std::size_t>(kRayPacket) * idx;
        prank(idx) = rks[s];
        pdat(o + 0)  = x0[0]; pdat(o + 1) = x0[1]; pdat(o + 2) = x0[2];
        pdat(o + 3)  = x1[0]; pdat(o + 4) = x1[1]; pdat(o + 5) = x1[2];
        pdat(o + 6)  = h[0];  pdat(o + 7) = h[1];  pdat(o + 8) = h[2];
        pdat(o + 9)  = static_cast<Real>(ldep);
        pdat(o + 10) = qp;
      }
    });
    auto prh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prank);
    auto pdh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), pdat);
    std::vector<int> start(nranks + 1, 0);
    for (int i = 0; i < npk; ++i) { scnt[prh(i)] += 1; }
    for (int r = 0; r < nranks; ++r) { start[r + 1] = start[r] + scnt[r]; }
    sbuf.resize(static_cast<std::size_t>(kRayPacket) * npk);
    std::vector<int> fill(start.begin(), start.end() - 1);
    for (int i = 0; i < npk; ++i) {
      const std::size_t dst = static_cast<std::size_t>(kRayPacket) * (fill[prh(i)]++);
      const std::size_t src = static_cast<std::size_t>(kRayPacket) * i;
      for (int v = 0; v < kRayPacket; ++v) { sbuf[dst + v] = pdh(src + v); }
    }
  }
  ExchangeRayRecords(comm, scnt, sbuf, rbuf);
  const int nrcv = static_cast<int>(rbuf.size() / kRayPacket);

  // (3) Deposit received remote rays onto local MeshBlocks of this rank
  if (nrcv > 0) {
    DvceArray1D<Real> rdat("emv_mpi_ray_rcv", rbuf.size());
    auto rdh = Kokkos::create_mirror_view(rdat);
    std::memcpy(rdh.data(), rbuf.data(), rbuf.size() * sizeof(Real));
    Kokkos::deep_copy(rdat, rdh);
    auto jf = jface_out;
    auto r0 = rho0_out;
    auto r1 = rho1_out;
    par_for("emv_mpi_ray_dep", DevExeSpace(), 0, nrcv - 1, KOKKOS_LAMBDA(const int n) {
      const std::size_t o = static_cast<std::size_t>(kRayPacket) * n;
      const Real x0[3] = {rdat(o + 0), rdat(o + 1), rdat(o + 2)};
      const Real x1[3] = {rdat(o + 3), rdat(o + 4), rdat(o + 5)};
      const Real h[3]  = {rdat(o + 6), rdat(o + 7), rdat(o + 8)};
      const int ldep   = static_cast<int>(rdat(o + 9) + 0.5);
      const Real qp    = rdat(o + 10);
      nrpic::EsirkepovAddChargeCIC(eg, sz, lev, nmb, -1, x0, h, ldep, qp, r0);
      nrpic::EsirkepovAddChargeCIC(eg, sz, lev, nmb, -1, x1, h, ldep, qp, r1);
      nrpic::EsirkepovRayDeposit(eg, sz, lev, nmb, -1, x0, x1, h, ldep, qp, dt, jf);
    });
  }
#else
  (void) dt; (void) jface_out; (void) rho0_out; (void) rho1_out;
#endif
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicEmvComputeEsirkepovInto
//! \brief Evaluates exact cell-split ray-integral Esirkepov face currents along all
//! unwrapped segments x0 -> x1_unwrapped over dt into caller-supplied arrays, including
//! multi-GPU MPI remote ray exchange and optional discrete continuity check.

void Particles::NrpicEmvComputeEsirkepovInto(Real dt, DvceFaceFld4D<Real> &jface_out,
                                             DvceArray4D<Real> &rho0_out,
                                             DvceArray4D<Real> &rho1_out,
                                             bool update_cont_diag) {
  if (!emv.on || !emv.deposit_current || pmy_pack->pmaxwell == nullptr || dt <= 0.0) {
    return;
  }
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto jface = jface_out;
  auto rho0 = rho0_out;
  auto rho1 = rho1_out;

  ZeroFaceField(jface_out);
  Kokkos::deep_copy(DevExeSpace(), rho0, 0.0);
  Kokkos::deep_copy(DevExeSpace(), rho1, 0.0);

  const int np = nprtcl_thispack;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto lev = pmy_pack->pmb->mb_lev.d_view;
  const int nmb = pmy_pack->nmb_thispack;
  const int gids = pmy_pack->gids;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int lcap_max = pm->root_level + nropt.deposit_max_level;
  const int max_coarsen = nropt.deposit_max_coarsen;
  const bool mrank = nr_multirank;
  auto gbx = gb_ext;
  auto gbl = gb_lr;
  const int gnmb = gb_nmb;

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

      const Real x0[3] = {seg_x0(0, p), seg_x0(1, p), seg_x0(2, p)};
      const Real x1[3] = {seg_x1(0, p), seg_x1(1, p), seg_x1(2, p)};
      int mo = -1, ldep = 0;
      Real h[3];
      if (!SelectEsirkepovLevel(eg, sz, lev, nmb, gid - gids, mrank, gbx, gbl, gnmb,
                                nx1, nx2, nx3, lcap_max, max_coarsen,
                                x0, x1, mo, h, ldep)) return;

      nrpic::EsirkepovAddChargeCIC(eg, sz, lev, nmb, mo, x0, h, ldep, qp, rho0);
      nrpic::EsirkepovAddChargeCIC(eg, sz, lev, nmb, mo, x1, h, ldep, qp, rho1);
      nrpic::EsirkepovRayDeposit(eg, sz, lev, nmb, mo, x0, x1, h, ldep, qp, dt, jface);
    });
  }

  // Exchange cross-rank segments on multi-GPU MPI runs
  if (mrank) {
    NrpicEmvMpiExchangeEsirkepov(dt, jface_out, rho0_out, rho1_out);
  }

  if (update_cont_diag) {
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
  }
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
    const int nmb = pmy_pack->nmb_thispack;

    if (emv.deposit == nrpic::EmvDeposit::esirkepov && emv_esirkepov_ready) {
      WriteFaceFieldToMaxwell(pmx, *emv_jface, emv_rho1, nmb, indcs);
      emv_esirkepov_ready = false;
    } else {
      NrpicEmvDepositInstantaneous(pmx->u_j, false);
      MaxWriteInstantCurrentFaces(pmx, nmb, indcs);
    }

    if (emv.nfilter_j > 0) {
      NrpicEmvFilterCurrent(pmx->u_j);
      if (MaxIsDecStaggered(pmx)) {
        MaxWriteInstantCurrentFaces(pmx, nmb, indcs);
      }
    }
  }

  NrpicEmvUpdateDiagnostics();
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicEmvStageDeposit
//! \brief Stage-accurate Lagrangian deposition in before_stagen when EMV is active.
//! When emv_deposit == esirkepov and emv_stage_esirkepov == true (default), implements
//! Exact 2S-RK Stage-Telescoping Esirkepov (Corollary 4.2b):
//!   - Stages 1..S-1: centered short Esirkepov rays at t^n + c_s dt -> jface_stage,
//!                    accumulating jface_accum += b_s * jface_stage
//!   - Final stage S: definitive symplectic push x^n -> x^{n+1} (committed once so
//!                    NrpicPush skips re-moving x), exact total-step ray J^{tot}, and
//!                    jface_stage = (J^{tot} - jface_accum) / b_S (with b_S = beta_{S-1} > 0)
//! guaranteeing sum_s b_s J^{(s)} == J^{tot} face-by-face to 1e-16 and exact full-step
//! discrete curved-space Gauss's law without Dedner cleaning on rk1/rk2/rk3/rk4!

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

  Mesh *pm = pmy_pack->pmesh;
  const Real cs = (pdriver != nullptr && stage >= 1 && stage <= 4)
                      ? pdriver->c_stage[stage - 1] : 0.0;
  const int np = nprtcl_thispack;
  const int np_global = nr_multirank ? pm->nprtcl_total : np;
  if (np_global <= 0) {
    return TaskStatus::complete;
  }

  // Refresh met1 from current RK stage ADM metric (met0 holds t^n from NrpicSaveMetric).
  if (!metric_is_static) {
    if (pmy_pack->pz4c != nullptr) {
      pmy_pack->pz4c->Z4cToADM(pmy_pack);
    }
    NrpicFillMetric(met1);
    if (nropt.interp_bspline || emv.interp == nrpic::EmvInterp::bspline) {
      NrpicSharpenMetric(met1, met1s);
    }
  }

  auto clamp_remote_stage_gids = [&]() {
    if (np <= 0) return;
    auto pi = prtcl_idata;
    auto isav = stage_idata_save;
    const int gids_pack = pmy_pack->gids;
    const int nmb_pack = pmy_pack->nmb_thispack;
    par_for("emv_stage_clamp_gid", DevExeSpace(), 0, np - 1,
    KOKKOS_LAMBDA(const int p) {
      const int g = pi(PGID, p);
      if (g >= 0 && (g < gids_pack || g >= gids_pack + nmb_pack)) {
        pi(PGID, p) = isav(PGID, p);
      }
    });
  };

  auto deposit_stage_tm = [&]() {
    if (!need_tm) return;
    NrpicDepositSources();
    NrpicFilterSources();
    if (!pmy_pack->ptmunu->step_density) {
      pmy_pack->ptmunu->AllocateStepSources();
      pmy_pack->ptmunu->lambda8pi = nropt.lambda / (8.0 * M_PI);
    }
    auto &indcs = pm->mb_indcs;
    auto tm = pmy_pack->ptmunu->u_tmunu;
    auto ts = pmy_pack->ptmunu->u_tmunu_step;
    auto m1 = met1;
    const int is = indcs.is, js = indcs.js, ks = indcs.ks;
    const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
    const int nmb_tm = pmy_pack->nmb_thispack;
    const int nv1 = Tmunu::N_Tmunu - 1;
    if (nmb_tm > 0) {
      par_for("emv_stage_tm", DevExeSpace(), 0, nmb_tm - 1, 0, nv1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
        const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                         m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                         m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
        ts(m, n, k, j, i) = (det > 0.0 && det < 1.0e300) ? tm(m, n, k, j, i) * sqrt(det) : 0.0;
      });
    }
  };

  // Exact 2S-RK Stage-Telescoping Esirkepov path (never overwrites with CIC!)
  const bool use_stage_esirkepov =
      (need_em && emv.deposit == nrpic::EmvDeposit::esirkepov &&
       emv.stage_esirkepov && nropt.matter_stride == 1 && pm->dt > 0.0);

  if (use_stage_esirkepov) {
    NrpicEmvEnsureBuffers();
    maxwell::Maxwell *pmx = pmy_pack->pmaxwell;
    auto &indcs = pm->mb_indcs;
    const int nmb = pmy_pack->nmb_thispack;
    Real rk_b[8];
    const int nstages = ComputeRkStageWeights(pdriver, rk_b);
    const int s_idx = std::max(1, std::min(stage, nstages));
    const Real dt = pm->dt;

    auto build_centered_stage_esirkepov = [&](const Real dt_ray, const bool have_saved_gid) {
      if (np > 0 && emv_seg_x0.extent_int(1) < np) {
        Kokkos::realloc(emv_seg_x0, 3, np);
        Kokkos::realloc(emv_seg_x1, 3, np);
        Kokkos::realloc(emv_seg_q, np);
        Kokkos::realloc(emv_seg_gid, np);
      }
      if (np > 0) {
        auto pr = prtcl_rdata;
        auto pi = prtcl_idata;
        auto isav = stage_idata_save;
        auto sz = pmy_pack->pmb->mb_size.d_view;
        const int gids = pmy_pack->gids;
        const bool zm_null = nropt.zero_mass_null;
        const Real freeze_alpha = emv.freeze_alpha;
        const Real freeze_chi = emv.freeze_chi;
        const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
        const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
        const bool per[3]  = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};
        const Real half_dt = 0.5 * dt_ray;

        nrpic::EmvMeshMetric met_proto;
        met_proto.interp = emv.interp;
        met_proto.m1 = (emv.interp == nrpic::EmvInterp::bspline) ? met1s : met1;
        met_proto.m0 = met_proto.m1;
        met_proto.is_static = true;
        met_proto.ist[0] = indcs.is; met_proto.ist[1] = indcs.js; met_proto.ist[2] = indcs.ks;
        met_proto.ncell[0] = indcs.nx1 + 2 * indcs.ng;
        met_proto.ncell[1] = indcs.nx2 + 2 * indcs.ng;
        met_proto.ncell[2] = indcs.nx3 + 2 * indcs.ng;

        auto seg_x0  = emv_seg_x0;
        auto seg_x1  = emv_seg_x1;
        auto seg_q   = emv_seg_q;
        auto seg_gid = emv_seg_gid;
        par_for("emv_stage_ray_build", DevExeSpace(), 0, np - 1, KOKKOS_LAMBDA(const int p) {
          seg_gid(p) = -1;
          seg_q(p) = 0.0;
          const int gid_cur = pi(PGID, p);
          const int gid_ref = (gid_cur >= 0) ? gid_cur
                                             : (have_saved_gid ? isav(PGID, p) : -1);
          if (gid_ref < 0) return;
          const Real mp = pr(IPM, p);
          const Real qp = pr(IPQ, p);
          const Real eps = (mp > 0.0 || (mp == 0.0 && !zm_null)) ? 1.0 : 0.0;
          if (eps < 0.5 || qp == 0.0) return;

          int m_met = gid_cur - gids;
          if (m_met < 0 || m_met >= nmb) {
            m_met = have_saved_gid ? (isav(PGID, p) - gids) : -1;
          }
          if (m_met < 0 || m_met >= nmb) return;

          const Real xp[3] = {pr(IPX, p), pr(IPY, p), pr(IPZ, p)};
          const Real up[3] = {pr(IPVX, p), pr(IPVY, p), pr(IPVZ, p)};
          nrpic::EmvMeshMetric met = met_proto;
          met.m = m_met;
          met.xmin[0] = sz(m_met).x1min; met.xmin[1] = sz(m_met).x2min;
          met.xmin[2] = sz(m_met).x3min;
          met.idx[0] = 1.0 / sz(m_met).dx1; met.idx[1] = 1.0 / sz(m_met).dx2;
          met.idx[2] = 1.0 / sz(m_met).dx3;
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
          Real v[3] = {0.0, 0.0, 0.0};
          if (!frozen) {
            Real gi[3][3], uup[3];
            nrpic::Inv3Sym(ap.g, gi);
            const Real W = nrpic::LorentzFactorEps(gi, up, 1.0, uup);
            const Real iW = 1.0 / fmax(W, 1.0e-300);
            v[0] = ap.alp * uup[0] * iW - ap.beta[0];
            v[1] = ap.alp * uup[1] * iW - ap.beta[1];
            v[2] = ap.alp * uup[2] * iW - ap.beta[2];
          }
          for (int d = 0; d < 3; ++d) {
            Real xa = xp[d] - half_dt * v[d];
            Real xb = xp[d] + half_dt * v[d];
            if (!per[d]) {
              const Real eps_b = 1.0e-12 * dlen[d];
              const Real lo_b = dmin[d] + eps_b;
              const Real hi_b = dmin[d] + dlen[d] - eps_b;
              if (xa < lo_b) xa = lo_b;
              if (xa > hi_b) xa = hi_b;
              if (xb < lo_b) xb = lo_b;
              if (xb > hi_b) xb = hi_b;
            }
            seg_x0(d, p) = xa;
            seg_x1(d, p) = xb;
          }
          seg_q(p) = qp;
          seg_gid(p) = gid_ref;
        });
      }
      NrpicEmvComputeEsirkepovInto(dt_ray, *emv_jface_stage, emv_rho0, emv_rho1, false);
      // Average endpoints into emv_rho1 so u_j(I_EMJ_RHOQ) holds O(dt^2)-centered rho_Q(x_s)
      auto r0 = emv_rho0;
      auto r1 = emv_rho1;
      const int nmb1 = nmb - 1;
      if (nmb > 0) {
        par_for("emv_stage_rhomid", DevExeSpace(), 0, nmb1,
                indcs.ks, indcs.ke, indcs.js, indcs.je, indcs.is, indcs.ie,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          r1(m, k, j, i) = 0.5 * (r0(m, k, j, i) + r1(m, k, j, i));
        });
      }
    };

    const Real dt_ray = 0.25 * dt;

    if (s_idx < nstages) {
      if (s_idx == 1) {
        // Stage 1 (c_1 = 0): reset telescoping accumulator and deposit centered ray at t^n
        ZeroFaceField(*emv_jface_accum);
        build_centered_stage_esirkepov(dt_ray, false);
        AccumFaceField(*emv_jface_accum, rk_b[0], *emv_jface_stage, nmb, indcs);
        WriteFaceFieldToMaxwell(pmx, *emv_jface_stage, emv_rho1, nmb, indcs);
        if (emv.nfilter_j > 0) { NrpicEmvFilterCurrent(pmx->u_j); }
        return TaskStatus::complete;
      }

      // Intermediate stages 2 .. S-1: trial push to t^n + c_s dt, deposit centered Esirkepov
      // stage ray (and stage T^{kin} if needed), accumulate b_s * jface_stage, restore t^n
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

      const Real dt_s = cs * dt;
      if (dt_s > 0.0) {
        NrpicEmvPush(dt_s, false, true, false);
        NrpicAssignBlocks();
        clamp_remote_stage_gids();
      }
      deposit_stage_tm();
      build_centered_stage_esirkepov(dt_ray, true);
      AccumFaceField(*emv_jface_accum, rk_b[s_idx - 1], *emv_jface_stage, nmb, indcs);
      WriteFaceFieldToMaxwell(pmx, *emv_jface_stage, emv_rho1, nmb, indcs);
      if (emv.nfilter_j > 0) { NrpicEmvFilterCurrent(pmx->u_j); }

      // Restore exact t^n particle state and diagnostics
      if (nprtcl_thispack != np) { SetNumberOfParticles(np); }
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

    // Final stage s == S (b_S = beta_{S-1} > 0):
    // 1. If rk1 (S == 1), zero accumulator.
    // 2. If need_tm and c_S < 0.99 (e.g. rk3 with c_3 = 0.5), deposit stage T^{kin} first.
    // 3. Commit the definitive full-step symplectic push x^n -> x^{n+1} and compute exact
    //    total-step Esirkepov ray current J^{tot} in *emv_jface (with MPI exchange).
    // 4. Project final stage current J^{(S)} = (J^{tot} - sum_{r<S} b_r J^{(r)}) / b_S
    //    so sum_{s=1}^S b_s J^{(s)} == J^{tot} identically face-by-face to 1e-16!
    if (nstages == 1) {
      ZeroFaceField(*emv_jface_accum);
    }

    const Real save_sum_mw = sum_mw;
    const Real save_dep[4] = {dep_sum[0], dep_sum[1], dep_sum[2], dep_sum[3]};
    const Real save_filt[4] = {dep_sum_filt[0], dep_sum_filt[1], dep_sum_filt[2], dep_sum_filt[3]};
    const bool save_epv = e_prev_valid;
    const long save_nbad = n_bad_det_total;
    const int  save_nrep = n_bad_det_reports;

    if (need_tm && cs > 0.0 && cs < 0.99) {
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
        par_for("emv_stgf_save", DevExeSpace(), 0, np - 1,
        KOKKOS_LAMBDA(const int p) {
          for (int v = 0; v < nr; ++v) { rs(v, p) = pr(v, p); }
          for (int v = 0; v < ni; ++v) { isav(v, p) = pi(v, p); }
        });
      }
      NrpicEmvPush(cs * dt, false, true, false);
      NrpicAssignBlocks();
      clamp_remote_stage_gids();
      deposit_stage_tm();
      if (nprtcl_thispack != np) { SetNumberOfParticles(np); }
      if (np > 0) {
        auto pr = prtcl_rdata;
        auto pi = prtcl_idata;
        auto rs = stage_rdata_save;
        auto isav = stage_idata_save;
        par_for("emv_stgf_rest", DevExeSpace(), 0, np - 1,
        KOKKOS_LAMBDA(const int p) {
          for (int v = 0; v < nr; ++v) { pr(v, p) = rs(v, p); }
          for (int v = 0; v < ni; ++v) { pi(v, p) = isav(v, p); }
        });
      }
      if (nr_multirank) { NrpicMpiUpdateCounts(); }
    }

    const Real tnow = MatterStepStartTime();
    if (pert.on && np > 0) { NrpicPerturbKick(tnow, tnow + 0.5 * dt); }
    NrpicEmvPush(dt, true, false, true);
    emv_stage_maxit = push_maxit;
    emv_stage_unconv = push_unconverged;
    emv_stage_pushed = true;

    if (need_tm && (cs >= 0.99 || nstages == 1)) {
      deposit_stage_tm();
    }
    sum_mw = save_sum_mw;
    for (int n = 0; n < 4; ++n) {
      dep_sum[n] = save_dep[n];
      dep_sum_filt[n] = save_filt[n];
    }
    e_prev_valid = save_epv;
    n_bad_det_total = save_nbad;
    n_bad_det_reports = save_nrep;

    const Real bS = rk_b[nstages - 1];
    const Real inv_bS = (fabs(bS) > 1.0e-15) ? (1.0 / bS) : 1.0;
    FinalizeTelescopeFaceField(*emv_jface_stage, *emv_jface, *emv_jface_accum,
                               inv_bS, nmb, indcs);
    WriteFaceFieldToMaxwell(pmx, *emv_jface_stage, emv_rho1, nmb, indcs);
    if (emv.nfilter_j > 0) { NrpicEmvFilterCurrent(pmx->u_j); }
    if (nropt.emri_puncture) { NrpicEmriUpdatePunctureHook(); }
    return TaskStatus::complete;
  }

  // Fallback path (B-spline current mode or explicit emv_stage_esirkepov = false)
  if (cs <= 0.0) {
    if (need_em && emv.deposit == nrpic::EmvDeposit::esirkepov) {
      NrpicEmvDepositInstantaneous(pmy_pack->pmaxwell->u_j, true);
      if (emv.nfilter_j > 0) { NrpicEmvFilterCurrent(pmy_pack->pmaxwell->u_j); }
      MaxWriteInstantCurrentFaces(pmy_pack->pmaxwell, pmy_pack->nmb_thispack, pm->mb_indcs);
    }
    return TaskStatus::complete;
  }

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
  NrpicEmvPush(dt_s, false, true, false);
  NrpicAssignBlocks();
  clamp_remote_stage_gids();

  deposit_stage_tm();

  // Deposit stage-accurate instantaneous (rho_Q, calJ^i) into pmaxwell->u_j
  if (need_em) {
    const bool force_cic = (emv.deposit == nrpic::EmvDeposit::esirkepov);
    NrpicEmvDepositInstantaneous(pmy_pack->pmaxwell->u_j, force_cic);
    if (emv.nfilter_j > 0) {
      NrpicEmvFilterCurrent(pmy_pack->pmaxwell->u_j);
    }
    MaxWriteInstantCurrentFaces(pmy_pack->pmaxwell, pmy_pack->nmb_thispack, pm->mb_indcs);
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
  if (gmax < 0.0) gmax = 0.0;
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
