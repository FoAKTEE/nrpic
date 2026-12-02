//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_xcts_spec.cpp
//! \brief GPU-accelerated SpECTRE-style Multi-Domain Spectral / Symmetric Interior
//! Penalty Discontinuous Galerkin (SIP-DG) XCTS Initial-Data Solver:
//!   - Conforming curved multi-block domains (Cubed-Sphere, Oblate+Boosted KS horizon,
//!     Filled Cube + Cube Shells around matter, Double-Cube BBH/EMRI Envelope,
//!     Inverse 1/r asymptotic compactification to R_out = 10^9 M)
//!   - Weak-form SIP-DG with exact analytic Dual1 Jacobian (zero FD JVP noise)
//!   - p-Multigrid hierarchy (N_0 = 4 -> optional mid -> N_fine)
//!   - Exact batched GPU LU Overlapping Restricted Additive Schwarz (cublasDgetrfBatched)
//!     on coarse level N_0 = 4, and TeamPolicy Overlapping Schwarz GMRES smoother on N > 4
//!   - Right-preconditioned FGMRES + Newton-Raphson with quadratic convergence
//!   - Spectral horizon (M_Ch, chi) & asymptotic (M_ADM, M_Komar, P, J) integrals +
//!     optional outer Broyden parameter-control loop + fast GPU spectral-to-AMR transfer.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
#include <Kokkos_Timer.hpp>

#ifdef XCTS_HAS_CUBLAS
#include <cuda_runtime.h>
#include <cublas_v2.h>
#endif

#ifdef KOKKOS_ENABLE_CUDA
#define XCTS_TEAM_ADD(dst, val) Kokkos::atomic_add(&(dst), (val))
#else
#define XCTS_TEAM_ADD(dst, val) ((dst) += (val))
#endif

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_sks.hpp"
#include "particles/nrpic_xcts_spec_domain.hpp"
#include "particles/nrpic_xcts_spec.hpp"

namespace particles {
namespace nrpic_xcts_spec {

namespace {

void SpecFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in nrpic_xcts_spec.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

#ifdef XCTS_HAS_CUBLAS
void CheckCublas(const cublasStatus_t st, const char *where) {
  if (st != CUBLAS_STATUS_SUCCESS) {
    SpecFatal(std::string("cuBLAS error in ") + where + " (code " + std::to_string(st) + ")");
  }
}
void CheckCuda(const cudaError_t err, const char *where) {
  if (err != cudaSuccess) {
    SpecFatal(std::string("CUDA error in ") + where + ": " + cudaGetErrorString(err));
  }
}
#endif

//! Small host-precomputed 1D spectral helper packed into GPU-friendly struct
struct Spec1DRules {
  int N;
  Real xi[kSpecMaxN], w[kSpecMaxN], bary[kSpecMaxN];
  Real D[kSpecMaxN][kSpecMaxN];
  Real P_prev[kSpecMaxN][kSpecMaxN];
};

inline Spec1DRules MakeRules(const SpecLevelGeom &lg) {
  Spec1DRules r{};
  r.N = lg.N;
  for (int i = 0; i < kSpecMaxN; ++i) {
    r.xi[i] = lg.xi[i];
    r.w[i]  = lg.w[i];
    r.bary[i] = lg.bary[i];
    for (int j = 0; j < kSpecMaxN; ++j) {
      r.D[i][j] = lg.D[i][j];
      r.P_prev[i][j] = lg.P_prev[i][j];
    }
  }
  return r;
}

//! Particle container uploaded cleanly by value to GPU kernels
struct SpecPartPack {
  int n = 0;
  bool use_var = false;
  SpecVarParticle p[kMaxSpecParticles];
};

//! Nodal 5x5 block-Jacobi inverse storage + Schwarz subdomain descriptors per MG level
struct LevelSolverState {
  int lvl = 0;
  int N = 4;
  int ne = 0;
  Spec1DRules rules;

  DvceArray4D<SpecNodeBg> vbg;       // [ne, N, N, N]
  DvceArray4D<SpecHorBg>  hbg;       // [ne, 6, N, N] (valid on kFaceHorizon faces)
  DvceArray5D<Real>       fixed_mt;  // [ne, N, N, N, 5] (fallback when !use_var)

  // Work fields for Dual1 / Real global residual & Schwarz smoother
  DvceArray5D<Real> u_vec, d_vec;    // [ne, 5, N, N, N] (passed where needed)
  DvceArray5D<Real> f_vval, f_vdir;  // [ne, N, N, N, 15] fluxes
  DvceArray5D<Real> s_vval, s_vdir;  // [ne, N, N, N, 5] sources
  DvceArray5D<Real> fq_val, fq_dir;  // [ne, 6, N, N, 20] (5 comps x {f_dir, q0, q1, q2})
  DvceArray5D<Real> bdiag_inv;       // [ne, N, N, N, 25] inverse 5x5 nodal Jacobian block

  // Overlapping Schwarz metadata (element e + delta layers from interior neighbors)
  int delta = 2;
  int max_sub_nodes = 0;
  DvceArray2D<int> sub_nodes;        // [ne, max_sub_nodes]: packed (elem, k, j, i) or -1
  DvceArray4D<int> sub_lookup;       // [ne, 7, N*N*N]: loc_idx in S_e or -1 (slot 0=self, 1..6=nbrs)
  DvceArray1D<int> sub_nnodes;       // [ne]

  // Subdomain team GMRES workspace for N > 4 (or fallback for non-CUDA)
  DvceArray4D<Real> sub_V;           // [ne, m_sub+1, max_sub_nodes, 5]
  DvceArray4D<Real> sub_Z;           // [ne, m_sub,   max_sub_nodes, 5]
  DvceArray3D<Real> sub_rhs;         // [ne, max_sub_nodes, 5]
  DvceArray3D<Real> sub_x;           // [ne, max_sub_nodes, 5]
  DvceArray3D<Real> sub_w;           // [ne, max_sub_nodes, 5]

  // Coarse direct overlapping Schwarz LU blocks (only populated on lvl == 0 with cuBLAS)
  DvceArray3D<Real> coarse_Jself;    // [ne, N^3*5, N^3*5] (column-major)
  DvceArray4D<Real> coarse_Jnbr;     // [ne, 6, N^3*5, N^3*5] (column-major: impact on elem e from nbr f)
  DvceArray3D<Real> sub_A_d;         // [ne, max_sub_dofs, max_sub_dofs] column-major LU factored
  DvceArray2D<Real> sub_rhs_d;       // [ne, max_sub_dofs]
  int max_sub_dofs = 0;
#ifdef XCTS_HAS_CUBLAS
  int *d_piv = nullptr;
  int *d_info = nullptr;
  double **d_A_ptrs = nullptr;
  double **d_rhs_ptrs = nullptr;
#else
  DvceArray2D<int> h_piv;            // [ne, max_sub_dofs] partial pivots
#endif
};

inline void FreeLevelCuda(LevelSolverState &st) {
#ifdef XCTS_HAS_CUBLAS
  if (st.d_piv)      { cudaFree(st.d_piv); st.d_piv = nullptr; }
  if (st.d_info)     { cudaFree(st.d_info); st.d_info = nullptr; }
  if (st.d_A_ptrs)   { cudaFree(st.d_A_ptrs); st.d_A_ptrs = nullptr; }
  if (st.d_rhs_ptrs) { cudaFree(st.d_rhs_ptrs); st.d_rhs_ptrs = nullptr; }
#else
  (void)st;
#endif
}

// Compute outer Dirichlet scaling weight at face f=5 node (iu, iv)
KOKKOS_INLINE_FUNCTION
Real OuterDirichletScale(const Spec1DRules &r, const DvceArray5D<Real> &fgeom,
                         const int e, const int iv, const int iu) {
  const Real Jf = fgeom(e, 5, iv, iu, 6);
  const Real hp = fmax(fgeom(e, 5, iv, iu, 7), 1.0e-12);
  return r.w[iu] * r.w[iv] * (Jf / hp);
}

KOKKOS_INLINE_FUNCTION
void Index3To1D(const int N, const int f, const int layer, const int iv, const int iu,
                int &k, int &j, int &i) {
  const int dp = f / 2;
  const int idx_perp = (f % 2 == 0) ? layer : (N - 1 - layer);
  if (dp == 0)      { i = idx_perp; j = iu;       k = iv; }
  else if (dp == 1) { i = iu;       j = idx_perp; k = iv; }
  else              { i = iu;       j = iv;       k = idx_perp; }
}

inline void BuildSubdomainMaps(const SpecDomain &dom, LevelSolverState &st, const int delta_in) {
  const int N = st.N, ne = st.ne;
  const int d = std::min(delta_in, N);
  st.delta = d;
  st.max_sub_nodes = N * N * N + 6 * d * N * N;
  st.sub_nodes  = DvceArray2D<int>("xcts_sub_nodes", ne, st.max_sub_nodes);
  st.sub_lookup = DvceArray4D<int>("xcts_sub_lkp", ne, 7, N * N * N, 1);
  st.sub_nnodes = DvceArray1D<int>("xcts_sub_nn", ne);

  auto nh = Kokkos::create_mirror_view(st.sub_nodes);
  auto lh = Kokkos::create_mirror_view(st.sub_lookup);
  auto ch = Kokkos::create_mirror_view(st.sub_nnodes);
  Kokkos::deep_copy(nh, -1);
  Kokkos::deep_copy(lh, -1);

  for (int e = 0; e < ne; ++e) {
    int cnt = 0;
    // Slot 0: self element nodes in standard (k, j, i) order
    for (int k = 0; k < N; ++k) {
      for (int j = 0; j < N; ++j) {
        for (int i = 0; i < N; ++i) {
          const int nid = (k * N + j) * N + i;
          nh(e, cnt) = nid; // slot 0 = self element (slot = 0)
          lh(e, 0, nid, 0) = cnt;
          ++cnt;
        }
      }
    }
    // Slots 1..6: neighbor layers 0..d-1 from each interior face neighbor
    for (int f = 0; f < 6; ++f) {
      const FaceSpec &fs = dom.faces_h[6 * e + f];
      if (fs.bc_type != kFaceInterior) continue;
      const int fnbr = fs.nbr_face;
      for (int lay = 0; lay < d; ++lay) {
        for (int iv = 0; iv < N; ++iv) {
          for (int iu = 0; iu < N; ++iu) {
            int kn, jn, in;
            Index3To1D(N, fnbr, lay, iv, iu, kn, jn, in);
            const int nid_n = (kn * N + jn) * N + in;
            if (lh(e, 1 + f, nid_n, 0) < 0) {
              lh(e, 1 + f, nid_n, 0) = cnt;
              // Store tag = ((1 + f) << 15) | nid_n so kernel knows slot index directly!
              nh(e, cnt) = ((1 + f) << 15) | nid_n;
              ++cnt;
            }
          }
        }
      }
    }
    ch(e) = cnt;
  }

  Kokkos::deep_copy(st.sub_nodes, nh);
  Kokkos::deep_copy(st.sub_lookup, lh);
  Kokkos::deep_copy(st.sub_nnodes, ch);
}

//----------------------------------------------------------------------------------------
//! \brief Precompute background derivatives & horizon quantities at MG level `st`.

inline void PrecomputeLevelBackground(const nrpic_sks::SksSet &sks,
                                      const Real om_frame[3], const Real adot_frame,
                                      const Real cm_frame[3], const Real bg_vel_shift[3],
                                      const SpecDomain &dom, const int lvl,
                                      LevelSolverState &st) {
  const SpecLevelGeom &lg = dom.levels[lvl];
  const int ne = lg.n_elem, N = lg.N;
  st.vbg = DvceArray4D<SpecNodeBg>("xcts_vbg", ne, N, N, N);
  st.hbg = DvceArray4D<SpecHorBg>("xcts_hbg", ne, 6, N, N);

  auto vbg_d = st.vbg;
  auto hbg_d = st.hbg;
  auto vg = lg.vgeom;
  auto fg = lg.fgeom;
  auto faces_d = dom.faces_d;
  const bool use_sks = (sks.n > 0);
  const Real om0 = om_frame[0], om1 = om_frame[1], om2 = om_frame[2];
  const Real cm0 = cm_frame[0], cm1 = cm_frame[1], cm2 = cm_frame[2];
  const Real vs0 = bg_vel_shift[0], vs1 = bg_vel_shift[1], vs2 = bg_vel_shift[2];
  Real min_bh_mass = 1.0;
  for (int c = 0; c < sks.n; ++c) {
    min_bh_mass = (c == 0) ? sks.bh[c].mass : std::min(min_bh_mass, sks.bh[c].mass);
  }
  const Real h_floor = 0.5 * std::max(min_bh_mass, 1.0e-2);
  const Real zero3[3] = {0.0, 0.0, 0.0};

  Kokkos::parallel_for("xcts_spec_vbg",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
  KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
    SpecNodeBg &nb = vbg_d(e, k, j, i);
    const Real x = vg(e, k, j, i, 0);
    const Real y = vg(e, k, j, i, 1);
    const Real z = vg(e, k, j, i, 2);
    const Real om_l[3] = {om0, om1, om2};
    const Real cm_l[3] = {cm0, cm1, cm2};
    const Real vs_l[3] = {vs0, vs1, vs2};
    if (use_sks) {
      Real r_min_bh = 1.0e300;
      for (int cb = 0; cb < sks.n; ++cb) {
        const Real dxb = x - sks.bh[cb].x[0], dyb = y - sks.bh[cb].x[1], dzb = z - sks.bh[cb].x[2];
        r_min_bh = fmin(r_min_bh, sqrt(dxb * dxb + dyb * dyb + dzb * dzb));
      }
      const Real h_loc = 1.0e-3 * fmax(r_min_bh, h_floor);
      nrpic_sks::SksBgPoint b;
      nrpic_sks::SksEvalBackground(sks, x, y, z, b);
      for (int q = 0; q < 6; ++q) { nb.gdd[q] = b.gdd[q]; nb.guu[q] = b.guu[q]; }
      for (int a = 0; a < 3; ++a) {
        for (int q = 0; q < 6; ++q) { nb.dgdd[a][q] = b.dgdd[a][q]; nb.Gam[a][q] = b.Gam[a][q]; }
      }
      nb.sbg = sqrt(fmax(b.detg, 1.0e-30));
      nb.alp = b.alp;
      for (int a = 0; a < 3; ++a) {
        nb.bet[a] = b.bet[a];
        for (int c = 0; c < 3; ++c) { nb.dbet[a][c] = b.dbet[a][c]; }
      }
      nb.trK = b.trK;
      Real Cmat[18], divC[9], divB0[3], sud[3], divsd = 0.0;
      nrpic_sks::SksEvalAuxDerivs(sks, x, y, z, om_l, adot_frame, cm_l, vs_l,
                                  -1, h_loc, nb.dK, nb.barR, nb.lap_alp,
                                  divB0, Cmat, divC, sud, divsd);
    } else {
      for (int q = 0; q < 6; ++q) {
        nb.gdd[q] = (q == 0 || q == 3 || q == 5) ? 1.0 : 0.0;
        nb.guu[q] = nb.gdd[q];
      }
      for (int a = 0; a < 3; ++a) {
        for (int q = 0; q < 6; ++q) { nb.dgdd[a][q] = 0.0; nb.Gam[a][q] = 0.0; }
        nb.bet[a] = 0.0; nb.dK[a] = 0.0;
        for (int c = 0; c < 3; ++c) { nb.dbet[a][c] = 0.0; }
      }
      nb.sbg = 1.0; nb.alp = 1.0; nb.trK = 0.0; nb.barR = 0.0; nb.lap_alp = 0.0;
    }

    const Real dx = x - cm_l[0], dy = y - cm_l[1], dz = z - cm_l[2];
    nb.b_cor0[0] = nb.bet[0] + vs_l[0] + (om_l[1]*dz - om_l[2]*dy) + adot_frame * dx;
    nb.b_cor0[1] = nb.bet[1] + vs_l[1] + (om_l[2]*dx - om_l[0]*dz) + adot_frame * dy;
    nb.b_cor0[2] = nb.bet[2] + vs_l[2] + (om_l[0]*dy - om_l[1]*dx) + adot_frame * dz;
    const Real vf_d[3][3] = {
      {adot_frame, om_l[2], -om_l[1]},
      {-om_l[2], adot_frame, om_l[0]},
      {om_l[1], -om_l[0], adot_frame}
    };
    const Real dguu[6] = {
      nb.guu[0] - 1.0, nb.guu[1], nb.guu[2],
      nb.guu[3] - 1.0, nb.guu[4], nb.guu[5] - 1.0
    };
    const int ix_bg[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    for (int a = 0; a < 3; ++a) {
      for (int b = a; b < 3; ++b) {
        Real bf = -2.0 * adot_frame * dguu[ix_bg[a][b]];
        for (int k_i = 0; k_i < 3; ++k_i) {
          bf += dguu[ix_bg[a][k_i]] * vf_d[k_i][b] + dguu[ix_bg[b][k_i]] * vf_d[k_i][a];
        }
        nb.B_frame0[ix_bg[a][b]] = bf;
      }
    }
    (void)zero3;
  });

  if (use_sks) {
    Kokkos::parallel_for("xcts_spec_hbg",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, 6, N, N}),
    KOKKOS_LAMBDA(const int e, const int f, const int iv, const int iu) {
      const FaceSpec fs = faces_d(6 * e + f);
      SpecHorBg &hb = hbg_d(e, f, iv, iu);
      if (fs.bc_type != kFaceHorizon || fs.bh_id < 0) return;
      const Real x = fg(e, f, iv, iu, 0);
      const Real y = fg(e, f, iv, iu, 1);
      const Real z = fg(e, f, iv, iu, 2);
      const Real nd[3] = {fg(e, f, iv, iu, 3), fg(e, f, iv, iu, 4), fg(e, f, iv, iu, 5)};
      nrpic_sks::SksBgPoint bs;
      nrpic_sks::SksEvalBackground(sks, x, y, z, bs);
      Real dK_d[3], r_d, lap_d, dB_d[3], C_d[18], dC_d[9];
      const Real om_l[3] = {om0, om1, om2};
      const Real cm_l[3] = {cm0, cm1, cm2};
      const Real vs_l[3] = {vs0, vs1, vs2};
      Real r_min_bh = 1.0e300;
      for (int cb = 0; cb < sks.n; ++cb) {
        const Real dxb = x - sks.bh[cb].x[0], dyb = y - sks.bh[cb].x[1], dzb = z - sks.bh[cb].x[2];
        r_min_bh = fmin(r_min_bh, sqrt(dxb * dxb + dyb * dyb + dzb * dzb));
      }
      const Real h_loc = 1.0e-3 * fmax(r_min_bh, h_floor);
      nrpic_sks::SksEvalAuxDerivs(sks, x, y, z, om_l, adot_frame, cm_l, vs_l,
                                  fs.bh_id, h_loc, dK_d, r_d, lap_d, dB_d,
                                  C_d, dC_d, hb.s_up, hb.div_s);
      const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
      Real n_ginv_n = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) { n_ginv_n += nd[a] * bs.guu[ix[a][b]] * nd[b]; }
      }
      hb.ell_n = sqrt(fmax(n_ginv_n, 1.0e-30));

      // Exact Lorentz-boosted horizon null-generator 3-velocity on S = r_exc of bh_id
      const nrpic_sks::SksBH &bh = sks.bh[fs.bh_id];
      const Real v2 = bh.vel[0]*bh.vel[0] + bh.vel[1]*bh.vel[1] + bh.vel[2]*bh.vel[2];
      const Real gam = 1.0 / sqrt(fmax(1.0 - v2, 1.0e-12));
      const Real gfac = (gam * gam) / (gam + 1.0);
      const Real dx_s[3] = {x - bh.x[0], y - bh.x[1], z - bh.x[2]};
      const Real vdotd = bh.vel[0]*dx_s[0] + bh.vel[1]*dx_s[1] + bh.vel[2]*dx_s[2];
      const Real xb[3] = {dx_s[0] + gfac * vdotd * bh.vel[0],
                          dx_s[1] + gfac * vdotd * bh.vel[1],
                          dx_s[2] + gfac * vdotd * bh.vel[2]};
      const Real u_rest[3] = {bh.om_h[1]*xb[2] - bh.om_h[2]*xb[1],
                              bh.om_h[2]*xb[0] - bh.om_h[0]*xb[2],
                              bh.om_h[0]*xb[1] - bh.om_h[1]*xb[0]};
      const Real vdotu = bh.vel[0]*u_rest[0] + bh.vel[1]*u_rest[1] + bh.vel[2]*u_rest[2];
      const Real inv_k0 = 1.0 / (1.0 + vdotu);
      const Real igam = 1.0 / gam;
      const Real gf2 = gam / (gam + 1.0);
      for (int a = 0; a < 3; ++a) {
        hb.h_rot_inert[a] = (bh.vel[a] + igam * u_rest[a] + gf2 * vdotu * bh.vel[a]) * inv_k0
                            + adot_frame * dx_s[a];
      }
    });
  }
  Kokkos::fence();
}

//----------------------------------------------------------------------------------------
//! \brief Cache particle reference element locations & background values, and evaluate
//! coupled particle coordinate velocities / horizon blend with exact Dual1 derivatives.

inline void InitPartLocCache(SpecDomain &dom, const nrpic_sks::SksSet &sks,
                             const Real om_frame[3], const Real adot_frame,
                             const Real cm_frame[3], const Real bg_vel_shift[3],
                             const SpecPartPack &sparts) {
  dom.part_locs.resize(sparts.n);
  if (sparts.n <= 0 || dom.levels.empty()) return;
  auto elems_d = dom.elems_d;
  const int ne = dom.levels[dom.n_levels - 1].n_elem;
  for (int p = 0; p < sparts.n; ++p) {
    SpecPartLoc &loc = dom.part_locs[p];
    const Real px = sparts.p[p].x[0], py = sparts.p[p].x[1], pz = sparts.p[p].x[2];
    int e_p1 = 0;
    Real x0 = 0.0, x1 = 0.0, x2 = 0.0;
    Kokkos::parallel_reduce("xcts_find_ploc", Kokkos::RangePolicy<DevExeSpace>(0, 1),
    KOKKOS_LAMBDA(const int, int &le, Real &lx0, Real &lx1, Real &lx2) {
      int e_tmp = -1;
      Real xi_tmp[3] = {0.0, 0.0, 0.0};
      if (FindElementAndXi(elems_d, ne, px, py, pz, e_tmp, xi_tmp, 0) && e_tmp >= 0) {
        le = e_tmp + 1;
        lx0 = xi_tmp[0]; lx1 = xi_tmp[1]; lx2 = xi_tmp[2];
      }
    }, Kokkos::Sum<int>(e_p1), Kokkos::Sum<Real>(x0), Kokkos::Sum<Real>(x1), Kokkos::Sum<Real>(x2));
    loc.elem_p = e_p1 - 1;
    loc.xi_p[0] = x0; loc.xi_p[1] = x1; loc.xi_p[2] = x2;

    nrpic_sks::SksBgPoint bg;
    if (sks.n > 0) {
      nrpic_sks::SksEvalBackground(sks, px, py, pz, bg);
    } else {
      for (int q = 0; q < 6; ++q) {
        bg.gdd[q] = (q == 0 || q == 3 || q == 5) ? 1.0 : 0.0;
        bg.guu[q] = bg.gdd[q];
      }
      bg.alp = 1.0;
      bg.bet[0] = bg.bet[1] = bg.bet[2] = 0.0;
    }
    for (int q = 0; q < 6; ++q) loc.bg_guu[q] = bg.guu[q];
    loc.bg_alp = bg.alp;
    const Real dx = px - cm_frame[0], dy = py - cm_frame[1], dz = pz - cm_frame[2];
    loc.bg_bcor0[0] = bg.bet[0] + bg_vel_shift[0] + (om_frame[1]*dz - om_frame[2]*dy) + adot_frame * dx;
    loc.bg_bcor0[1] = bg.bet[1] + bg_vel_shift[1] + (om_frame[2]*dx - om_frame[0]*dz) + adot_frame * dy;
    loc.bg_bcor0[2] = bg.bet[2] + bg_vel_shift[2] + (om_frame[0]*dy - om_frame[1]*dx) + adot_frame * dz;
  }
}

template <bool IS_DUAL>
inline void EvalVarParticlesAtU(const SpecDomain &dom, const int lvl, const Spec1DRules &r,
                                const DvceArray5D<Real> &U_val, const DvceArray5D<Real> &U_dir,
                                const Real v_frame_arr[3], SpecPartPack &parts) {
  if (!parts.use_var || parts.n <= 0 || lvl != dom.n_levels - 1) return;
  if (static_cast<int>(dom.part_locs.size()) < parts.n) return;
  auto elems_d = dom.elems_d;
  const int N = r.N;
  const Real vf0 = v_frame_arr[0], vf1 = v_frame_arr[1], vf2 = v_frame_arr[2];
  for (int p = 0; p < parts.n; ++p) {
    SpecVarParticle &pt = parts.p[p];
    const SpecPartLoc &loc = dom.part_locs[p];
    if (loc.elem_p < 0) continue;
    const int ep = loc.elem_p;
    const Real xp0 = loc.xi_p[0], xp1 = loc.xi_p[1], xp2 = loc.xi_p[2];
    Real uv[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
    Kokkos::parallel_reduce("xcts_eval_pu_val", Kokkos::RangePolicy<DevExeSpace>(0, 1),
    KOKKOS_LAMBDA(const int, Real &s0, Real &s1, Real &s2, Real &s3, Real &s4) {
      const Real xip[3] = {xp0, xp1, xp2};
      Real val[5], dval[5][3];
      EvalSpectralAtXi(N, r.xi, r.bary, elems_d(ep), U_val, ep, xip, val, dval);
      s0 = val[0]; s1 = val[1]; s2 = val[2]; s3 = val[3]; s4 = val[4];
    }, Kokkos::Sum<Real>(uv[0]), Kokkos::Sum<Real>(uv[1]), Kokkos::Sum<Real>(uv[2]),
       Kokkos::Sum<Real>(uv[3]), Kokkos::Sum<Real>(uv[4]));
    Real ud[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
    if constexpr (IS_DUAL) {
      Kokkos::parallel_reduce("xcts_eval_pu_dir", Kokkos::RangePolicy<DevExeSpace>(0, 1),
      KOKKOS_LAMBDA(const int, Real &s0, Real &s1, Real &s2, Real &s3, Real &s4) {
        const Real xip[3] = {xp0, xp1, xp2};
        Real val[5], dval[5][3];
        EvalSpectralAtXi(N, r.xi, r.bary, elems_d(ep), U_dir, ep, xip, val, dval);
        s0 = val[0]; s1 = val[1]; s2 = val[2]; s3 = val[3]; s4 = val[4];
      }, Kokkos::Sum<Real>(ud[0]), Kokkos::Sum<Real>(ud[1]), Kokkos::Sum<Real>(ud[2]),
         Kokkos::Sum<Real>(ud[3]), Kokkos::Sum<Real>(ud[4]));
    }
    const Dual1 psi = ds_max(Dual1(1.0 + uv[0], ud[0]), 1.0e-4);
    const Dual1 p2 = psi * psi, p4 = p2 * p2;
    const Dual1 Phi = ds_max(Dual1(loc.bg_alp + uv[1], ud[1]), 1.0e-4);
    const Dual1 alp = Phi / psi;
    const Dual1 bx[3] = {
      Dual1(loc.bg_bcor0[0] - vf0 + uv[2], ud[2]),
      Dual1(loc.bg_bcor0[1] - vf1 + uv[3], ud[3]),
      Dual1(loc.bg_bcor0[2] - vf2 + uv[4], ud[4])
    };
    const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    Dual1 uu[3] = {Dual1(0.0, 0.0), Dual1(0.0, 0.0), Dual1(0.0, 0.0)};
    Dual1 b2(0.0, 0.0);
    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        uu[a] = uu[a] + (loc.bg_guu[ix[a][b]] * pt.u[b]) / p4;
      }
      b2 = b2 + uu[a] * pt.u[a];
    }
    const Dual1 W = ds_sqrt(Dual1(1.0, 0.0) + ds_max(b2, 0.0));
    for (int a = 0; a < 3; ++a) {
      const Dual1 vc = (alp / W) * uu[a] - bx[a];
      pt.v_coord[a] = vc.v;
      pt.dv_coord[a] = IS_DUAL ? vc.d : 0.0;
    }
    Dual1 lam_d;
    if (alp.v >= 0.72) lam_d = Dual1(1.0, 0.0);
    else if (alp.v <= 0.45) lam_d = Dual1(0.0, 0.0);
    else {
      const Dual1 t = (alp - 0.45) / 0.27;
      lam_d = t * t * (Dual1(3.0, 0.0) - Dual1(2.0, 0.0) * t);
    }
    pt.lam = lam_d.v;
    pt.dlam = IS_DUAL ? lam_d.d : 0.0;
  }
}

//----------------------------------------------------------------------------------------
//! \brief Global weak-form SIP-DG operator R = F(U_0) [is_dual=false] or
//! R_dir = J(U_0) U_dir [is_dual=true]. Zero atomics!

template <bool IS_DUAL>
void ApplyGlobalOpImpl(const SpecDomain &dom, const int lvl, LevelSolverState &st,
                       const DvceArray5D<Real> &U_val, const DvceArray5D<Real> &U_dir,
                       const Real v_frame_arr[3], const int ah_bc, const Real c_pen,
                       const SpecPartPack &parts,
                       DvceArray5D<Real> &R_val, DvceArray5D<Real> &R_dir) {
  const SpecLevelGeom &lg = dom.levels[lvl];
  const int ne = lg.n_elem, N = lg.N;
  const Spec1DRules r = st.rules;
  auto vg = lg.vgeom;
  auto fg = lg.fgeom;
  auto vbg = st.vbg;
  auto hbg = st.hbg;
  auto fmt = st.fixed_mt;
  auto faces_d = dom.faces_d;
  auto fv = st.f_vval, fd = st.f_vdir;
  auto sv = st.s_vval, sd = st.s_vdir;
  auto fqv = st.fq_val, fqd = st.fq_dir;
  const Real vf0 = v_frame_arr[0], vf1 = v_frame_arr[1], vf2 = v_frame_arr[2];
  SpecPartPack parts_loc = parts;
  EvalVarParticlesAtU<IS_DUAL>(dom, lvl, r, U_val, U_dir, v_frame_arr, parts_loc);
  const bool use_var = parts_loc.use_var;
  using ScalarT = typename std::conditional<IS_DUAL, Dual1, Real>::type;

  // Step 1: Volume fluxes F(e, k, j, i, 5, 3) and sources S(e, k, j, i, 5)
  Kokkos::parallel_for("xcts_spec_vflux",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
  KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
    (void)U_val; (void)U_dir; (void)fv; (void)fd; (void)sv; (void)sd; (void)r; (void)vg;
    ScalarT u[5], dv[5][3];
    for (int c = 0; c < 5; ++c) {
      if constexpr (IS_DUAL) {
        u[c] = Dual1(U_val(e, c, k, j, i), U_dir(e, c, k, j, i));
      } else {
        u[c] = U_val(e, c, k, j, i);
      }
      ScalarT d0(0.0), d1(0.0), d2(0.0);
      for (int q = 0; q < N; ++q) {
        if constexpr (IS_DUAL) {
          d0 += r.D[i][q] * Dual1(U_val(e, c, k, j, q), U_dir(e, c, k, j, q));
          d1 += r.D[j][q] * Dual1(U_val(e, c, k, q, i), U_dir(e, c, k, q, i));
          d2 += r.D[k][q] * Dual1(U_val(e, c, q, j, i), U_dir(e, c, q, j, i));
        } else {
          d0 += r.D[i][q] * U_val(e, c, k, j, q);
          d1 += r.D[j][q] * U_val(e, c, k, q, i);
          d2 += r.D[k][q] * U_val(e, c, q, j, i);
        }
      }
      for (int a = 0; a < 3; ++a) {
        dv[c][a] = vg(e, k, j, i, 3 + 0*3 + a) * d0
                 + vg(e, k, j, i, 3 + 1*3 + a) * d1
                 + vg(e, k, j, i, 3 + 2*3 + a) * d2;
      }
    }

    const SpecNodeBg &bg = vbg(e, k, j, i);
    ScalarT F[5][3], A_uu[6], A2, psi, Phi, bcor[3], S[5];
    EvalXctsFluxAndAbar<ScalarT>(bg, u, dv, F, A_uu, A2, psi, Phi, bcor);
    const Real vfr[3] = {vf0, vf1, vf2};
    const Real mt_l[5] = {fmt(e, k, j, i, 0), fmt(e, k, j, i, 1), fmt(e, k, j, i, 2),
                          fmt(e, k, j, i, 3), fmt(e, k, j, i, 4)};
    EvalXctsSource<ScalarT>(bg, vg(e, k, j, i, 0), vg(e, k, j, i, 1), vg(e, k, j, i, 2),
                            mt_l, use_var, parts_loc.p, parts_loc.n, psi, Phi, bcor, A_uu, A2, vfr, S);

    for (int c = 0; c < 5; ++c) {
      sv(e, k, j, i, c) = DVal(S[c]);
      if constexpr (IS_DUAL) { sd(e, k, j, i, c) = DDir(S[c]); }
      for (int a = 0; a < 3; ++a) {
        fv(e, k, j, i, c * 3 + a) = DVal(F[c][a]);
        if constexpr (IS_DUAL) { fd(e, k, j, i, c * 3 + a) = DDir(F[c][a]); }
      }
    }
  });

  // Step 2: Face integrals -> stored cleanly in fq_val / fq_dir[e, 6, iv, iu, 20]
  //   c*4 + 0: direct test weight * f_dir at face node (iv, iu)
  //   c*4 + 1..3: reference-space symmetric adjoint flux q_adj_ref[0..2] (before D^T)
  const Real sigma_fac = c_pen * static_cast<Real>((N - 1) * (N - 1));
  Kokkos::parallel_for("xcts_spec_fflux",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, 6, N, N}),
  KOKKOS_LAMBDA(const int e, const int f, const int iv, const int iu) {
    (void)U_val; (void)U_dir; (void)fv; (void)fd; (void)fqv; (void)fqd;
    (void)r; (void)vg; (void)fg; (void)vbg; (void)hbg;
    const FaceSpec fs = faces_d(6 * e + f);
    if (fs.bc_type == kFaceOuterDirichlet) {
      for (int q = 0; q < 20; ++q) {
        fqv(e, f, iv, iu, q) = 0.0;
        if constexpr (IS_DUAL) { fqd(e, f, iv, iu, q) = 0.0; }
      }
      return;
    }

    int k1, j1, i1;
    Index3To1D(N, f, 0, iv, iu, k1, j1, i1);
    if (k1 == N - 1 && faces_d(6 * e + 5).bc_type == kFaceOuterDirichlet) {
      for (int q = 0; q < 20; ++q) {
        fqv(e, f, iv, iu, q) = 0.0;
        if constexpr (IS_DUAL) { fqd(e, f, iv, iu, q) = 0.0; }
      }
      return;
    }
    const SpecNodeBg &bg = vbg(e, k1, j1, i1);
    const Real nhat[3] = {fg(e, f, iv, iu, 3), fg(e, f, iv, iu, 4), fg(e, f, iv, iu, 5)};
    const Real Jf = fg(e, f, iv, iu, 6);
    const Real hp1 = fmax(fg(e, f, iv, iu, 7), 1.0e-12);
    const Real wt_surf = r.w[iu] * r.w[iv] * Jf;

    ScalarT u1[5], F1n[5];
    for (int c = 0; c < 5; ++c) {
      if constexpr (IS_DUAL) {
        u1[c] = Dual1(U_val(e, c, k1, j1, i1), U_dir(e, c, k1, j1, i1));
      } else {
        u1[c] = U_val(e, c, k1, j1, i1);
      }
      ScalarT fn(0.0);
      for (int a = 0; a < 3; ++a) {
        if constexpr (IS_DUAL) {
          fn += nhat[a] * Dual1(fv(e, k1, j1, i1, c*3+a), fd(e, k1, j1, i1, c*3+a));
        } else {
          fn += nhat[a] * fv(e, k1, j1, i1, c*3+a);
        }
      }
      F1n[c] = fn;
    }

    if (fs.bc_type == kFaceInterior) {
      const int e2 = fs.nbr_elem, f2 = fs.nbr_face;
      const int ju = fs.flip_u ? (N - 1 - (fs.swap_uv ? iv : iu)) : (fs.swap_uv ? iv : iu);
      const int jv = fs.flip_v ? (N - 1 - (fs.swap_uv ? iu : iv)) : (fs.swap_uv ? iu : iv);
      int k2, j2, i2;
      Index3To1D(N, f2, 0, jv, ju, k2, j2, i2);
      const Real hp2 = fmax(fg(e2, f2, jv, ju, 7), 1.0e-12);
      const Real sigma_f = sigma_fac / fmin(hp1, hp2);

      ScalarT du_jump[5], Favg_n[5];
      for (int c = 0; c < 5; ++c) {
        ScalarT u2;
        if constexpr (IS_DUAL) {
          u2 = Dual1(U_val(e2, c, k2, j2, i2), U_dir(e2, c, k2, j2, i2));
        } else {
          u2 = U_val(e2, c, k2, j2, i2);
        }
        du_jump[c] = u1[c] - u2;
        ScalarT f2n(0.0);
        for (int a = 0; a < 3; ++a) {
          if constexpr (IS_DUAL) {
            f2n += nhat[a] * Dual1(fv(e2, k2, j2, i2, c*3+a), fd(e2, k2, j2, i2, c*3+a));
          } else {
            f2n += nhat[a] * fv(e2, k2, j2, i2, c*3+a);
          }
        }
        Favg_n[c] = 0.5 * (F1n[c] + f2n);
      }

      const ScalarT psi = ds_max(ScalarT(1.0) + u1[0], 1.0e-4);
      const ScalarT Phi = ds_max(ScalarT(bg.alp) + u1[1], 1.0e-4);
      // Use metric average psi, Phi for exact symmetry of G & C across interface!
      ScalarT u2_0, u2_1;
      if constexpr (IS_DUAL) {
        u2_0 = Dual1(U_val(e2, 0, k2, j2, i2), U_dir(e2, 0, k2, j2, i2));
        u2_1 = Dual1(U_val(e2, 1, k2, j2, i2), U_dir(e2, 1, k2, j2, i2));
      } else {
        u2_0 = U_val(e2, 0, k2, j2, i2);
        u2_1 = U_val(e2, 1, k2, j2, i2);
      }
      const ScalarT psi_m = 0.5 * (psi + ds_max(ScalarT(1.0) + u2_0, 1.0e-4));
      const ScalarT Phi_m = 0.5 * (Phi + ds_max(ScalarT(bg.alp) + u2_1, 1.0e-4));

      ScalarT q_phys[5][3], pen[5];
      EvalSipAdjointAndPenalty<ScalarT>(bg, nhat, psi_m, Phi_m, du_jump, q_phys, pen);

      for (int c = 0; c < 5; ++c) {
        const ScalarT fdir = wt_surf * (-Favg_n[c] + sigma_f * pen[c]);
        fqv(e, f, iv, iu, c * 4 + 0) = DVal(fdir);
        if constexpr (IS_DUAL) { fqd(e, f, iv, iu, c * 4 + 0) = DDir(fdir); }
        for (int m = 0; m < 3; ++m) {
          ScalarT qm(0.0);
          for (int k = 0; k < 3; ++k) {
            qm += fg(e, f, iv, iu, 8 + m * 3 + k) * q_phys[c][k];
          }
          const ScalarT qval = (-0.5 * wt_surf) * qm;
          fqv(e, f, iv, iu, c * 4 + 1 + m) = DVal(qval);
          if constexpr (IS_DUAL) { fqd(e, f, iv, iu, c * 4 + 1 + m) = DDir(qval); }
        }
      }
    } else {
      // kFaceHorizon: Natural Robin on c=0 (psi), Weak Nitsche Dirichlet on c=1..4 (Phi, beta)
      ScalarT d1[5][3];
      for (int c = 0; c < 5; ++c) {
        ScalarT g0(0.0), g1(0.0), g2(0.0);
        for (int q = 0; q < N; ++q) {
          if constexpr (IS_DUAL) {
            g0 += r.D[i1][q] * Dual1(U_val(e, c, k1, j1, q), U_dir(e, c, k1, j1, q));
            g1 += r.D[j1][q] * Dual1(U_val(e, c, k1, q, i1), U_dir(e, c, k1, q, i1));
            g2 += r.D[k1][q] * Dual1(U_val(e, c, q, j1, i1), U_dir(e, c, q, j1, i1));
          } else {
            g0 += r.D[i1][q] * U_val(e, c, k1, j1, q);
            g1 += r.D[j1][q] * U_val(e, c, k1, q, i1);
            g2 += r.D[k1][q] * U_val(e, c, q, j1, i1);
          }
        }
        for (int a = 0; a < 3; ++a) {
          d1[c][a] = vg(e, k1, j1, i1, 3 + 0*3 + a) * g0
                   + vg(e, k1, j1, i1, 3 + 1*3 + a) * g1
                   + vg(e, k1, j1, i1, 3 + 2*3 + a) * g2;
        }
      }
      ScalarT Ftmp[5][3], A_uu[6], A2_d, psi, Phi, bcor[3];
      EvalXctsFluxAndAbar<ScalarT>(bg, u1, d1, Ftmp, A_uu, A2_d, psi, Phi, bcor);
      const Real vfr[3] = {vf0, vf1, vf2};
      ScalarT rob_psi, gD[4], th_d;
      EvalHorizonBC<ScalarT>(bg, hbg(e, f, iv, iu), ah_bc, psi, Phi, bcor, A_uu, u1, vfr,
                             rob_psi, gD, th_d);

      // c = 0: Natural Robin +int v0 * rob_psi dS, no Dirichlet jump or penalty
      const ScalarT fdir0 = wt_surf * rob_psi;
      fqv(e, f, iv, iu, 0) = DVal(fdir0);
      if constexpr (IS_DUAL) { fqd(e, f, iv, iu, 0) = DDir(fdir0); }
      for (int m = 0; m < 3; ++m) {
        fqv(e, f, iv, iu, 1 + m) = 0.0;
        if constexpr (IS_DUAL) { fqd(e, f, iv, iu, 1 + m) = 0.0; }
      }

      // c = 1..4: Weak Nitsche Dirichlet
      ScalarT du_b[5];
      du_b[0] = ScalarT(0.0);
      for (int q = 0; q < 4; ++q) { du_b[1 + q] = u1[1 + q] - gD[q]; }
      ScalarT q_phys[5][3], pen[5];
      EvalSipAdjointAndPenalty<ScalarT>(bg, nhat, psi, Phi, du_b, q_phys, pen);
      const Real sigma_b = (2.0 * sigma_fac) / hp1;
      for (int c = 1; c < 5; ++c) {
        const ScalarT fdir = wt_surf * (-F1n[c] + sigma_b * pen[c]);
        fqv(e, f, iv, iu, c * 4 + 0) = DVal(fdir);
        if constexpr (IS_DUAL) { fqd(e, f, iv, iu, c * 4 + 0) = DDir(fdir); }
        for (int m = 0; m < 3; ++m) {
          ScalarT qm(0.0);
          for (int k = 0; k < 3; ++k) {
            qm += fg(e, f, iv, iu, 8 + m * 3 + k) * q_phys[c][k];
          }
          const ScalarT qval = (-wt_surf) * qm; // factor -1.0 (not -0.5) for boundary Nitsche!
          fqv(e, f, iv, iu, c * 4 + 1 + m) = DVal(qval);
          if constexpr (IS_DUAL) { fqd(e, f, iv, iu, c * 4 + 1 + m) = DDir(qval); }
        }
      }
    }
  });

  // Step 3: Gather Volume + Face Contributions to R(e, c, k, j, i) with ZERO atomics!
  Kokkos::parallel_for("xcts_spec_gather",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
  KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
    (void)U_val; (void)U_dir; (void)fv; (void)fd; (void)sv; (void)sd; (void)r; (void)vg;
    (void)fqv; (void)fqd; (void)R_val; (void)R_dir;
    // Conditioned strong nodal Dirichlet override on Outer Boundary (f=5 at k=N-1)
    if (k == N - 1 && faces_d(6 * e + 5).bc_type == kFaceOuterDirichlet) {
      const Real sc = OuterDirichletScale(r, fg, e, j, i);
      for (int c = 0; c < 5; ++c) {
        if constexpr (IS_DUAL) {
          R_dir(e, c, k, j, i) = sc * U_dir(e, c, k, j, i);
        } else {
          R_val(e, c, k, j, i) = sc * U_val(e, c, k, j, i);
        }
      }
      return;
    }

    auto dot_vol = [&](const DvceArray5D<Real> &fl, const DvceArray5D<Real> &src,
                       const DvceArray5D<Real> &fq_a, const DvceArray5D<Real> &R_out) {
      for (int c = 0; c < 5; ++c) {
        const Real wi = r.w[i], wj = r.w[j], wk = r.w[k];
        // Volume source weighted by dV = detJ d^3xi
        Real acc = wi * wj * wk * vg(e, k, j, i, 12) * src(e, k, j, i, c);
        // Volume weak flux derivatives weighted by detJ_q along d/dxi0, d/dxi1, d/dxi2
        Real v0 = 0.0, v1 = 0.0, v2 = 0.0;
        for (int q = 0; q < N; ++q) {
          const Real t0 = vg(e, k, j, q, 3 + 0*3 + 0) * fl(e, k, j, q, c*3 + 0)
                        + vg(e, k, j, q, 3 + 0*3 + 1) * fl(e, k, j, q, c*3 + 1)
                        + vg(e, k, j, q, 3 + 0*3 + 2) * fl(e, k, j, q, c*3 + 2);
          v0 += r.w[q] * vg(e, k, j, q, 12) * r.D[q][i] * t0;

          const Real t1 = vg(e, k, q, i, 3 + 1*3 + 0) * fl(e, k, q, i, c*3 + 0)
                        + vg(e, k, q, i, 3 + 1*3 + 1) * fl(e, k, q, i, c*3 + 1)
                        + vg(e, k, q, i, 3 + 1*3 + 2) * fl(e, k, q, i, c*3 + 2);
          v1 += r.w[q] * vg(e, k, q, i, 12) * r.D[q][j] * t1;

          const Real t2 = vg(e, q, j, i, 3 + 2*3 + 0) * fl(e, q, j, i, c*3 + 0)
                        + vg(e, q, j, i, 3 + 2*3 + 1) * fl(e, q, j, i, c*3 + 1)
                        + vg(e, q, j, i, 3 + 2*3 + 2) * fl(e, q, j, i, c*3 + 2);
          v2 += r.w[q] * vg(e, q, j, i, 12) * r.D[q][k] * t2;
        }
        acc += wj * wk * v0 + wi * wk * v1 + wi * wj * v2;

        // Direct boundary/jump face terms on faces touching (k, j, i)
        if (i == 0)     acc += fq_a(e, 0, k, j, c * 4 + 0);
        if (i == N - 1) acc += fq_a(e, 1, k, j, c * 4 + 0);
        if (j == 0)     acc += fq_a(e, 2, k, i, c * 4 + 0);
        if (j == N - 1) acc += fq_a(e, 3, k, i, c * 4 + 0);
        if (k == 0)     acc += fq_a(e, 4, j, i, c * 4 + 0);
        if (k == N - 1) acc += fq_a(e, 5, j, i, c * 4 + 0);

        // Tangential symmetric adjoint derivatives D_tan^T within each face slice:
        if (i == 0 || i == N - 1) {
          const int f = (i == 0) ? 0 : 1;
          for (int q = 0; q < N; ++q) {
            acc += r.D[q][j] * fq_a(e, f, k, q, c * 4 + 2)   // m=1 (j)
                 + r.D[q][k] * fq_a(e, f, q, j, c * 4 + 3);  // m=2 (k)
          }
        }
        if (j == 0 || j == N - 1) {
          const int f = (j == 0) ? 2 : 3;
          for (int q = 0; q < N; ++q) {
            acc += r.D[q][i] * fq_a(e, f, k, q, c * 4 + 1)   // m=0 (i)
                 + r.D[q][k] * fq_a(e, f, q, i, c * 4 + 3);  // m=2 (k)
          }
        }
        if (k == 0 || k == N - 1) {
          const int f = (k == 0) ? 4 : 5;
          for (int q = 0; q < N; ++q) {
            acc += r.D[q][i] * fq_a(e, f, j, q, c * 4 + 1)   // m=0 (i)
                 + r.D[q][j] * fq_a(e, f, q, i, c * 4 + 2);  // m=1 (j)
          }
        }

        // Normal symmetric adjoint scatter from all 6 faces along pencil!
        acc += r.D[0][i]     * fq_a(e, 0, k, j, c * 4 + 1)
             + r.D[N - 1][i] * fq_a(e, 1, k, j, c * 4 + 1)
             + r.D[0][j]     * fq_a(e, 2, k, i, c * 4 + 2)
             + r.D[N - 1][j] * fq_a(e, 3, k, i, c * 4 + 2)
             + r.D[0][k]     * fq_a(e, 4, j, i, c * 4 + 3)
             + r.D[N - 1][k] * fq_a(e, 5, j, i, c * 4 + 3);

        R_out(e, c, k, j, i) = acc;
      }
    };

    if constexpr (IS_DUAL) {
      dot_vol(fd, sd, fqd, R_dir);
    } else {
      dot_vol(fv, sv, fqv, R_val);
    }
  });
}

void ApplyResidual(const SpecDomain &dom, const int lvl, LevelSolverState &st,
                   const DvceArray5D<Real> &U_val, const Real v_frame_arr[3],
                   const int ah_bc, const Real c_pen, const SpecPartPack &parts,
                   DvceArray5D<Real> &R_val) {
  ApplyGlobalOpImpl<false>(dom, lvl, st, U_val, U_val, v_frame_arr, ah_bc, c_pen,
                           parts, R_val, R_val);
}

void ApplyJvp(const SpecDomain &dom, const int lvl, LevelSolverState &st,
              const DvceArray5D<Real> &U_val, const DvceArray5D<Real> &U_dir,
              const Real v_frame_arr[3], const int ah_bc, const Real c_pen,
              const SpecPartPack &parts, DvceArray5D<Real> &R_dir) {
  ApplyGlobalOpImpl<true>(dom, lvl, st, U_val, U_dir, v_frame_arr, ah_bc, c_pen,
                          parts, st.u_vec, R_dir);
}

//----------------------------------------------------------------------------------------
//! \brief Exact 5x5 nodal block-diagonal Jacobian inverse at every node (for smoother).

void BuildNodalDiagInv(const SpecDomain &dom, const int lvl, LevelSolverState &st,
                       const DvceArray5D<Real> &U_val, const Real v_frame_arr[3],
                       const int ah_bc, const Real c_pen, const SpecPartPack &parts) {
  const SpecLevelGeom &lg = dom.levels[lvl];
  const int ne = lg.n_elem, N = lg.N;
  if (st.bdiag_inv.extent(0) == 0) {
    st.bdiag_inv = DvceArray5D<Real>("xcts_bdiag", ne, N, N, N, 25);
  }
  const Spec1DRules r = st.rules;
  auto vg = lg.vgeom;
  auto fg = lg.fgeom;
  auto vbg = st.vbg;
  auto hbg = st.hbg;
  auto fmt = st.fixed_mt;
  auto faces_d = dom.faces_d;
  auto bdi = st.bdiag_inv;
  const Real vf0 = v_frame_arr[0], vf1 = v_frame_arr[1], vf2 = v_frame_arr[2];
  const bool use_var = parts.use_var;
  const Real sigma_fac = c_pen * static_cast<Real>((N - 1) * (N - 1));

  Kokkos::parallel_for("xcts_spec_bdiag",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
  KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
    if (k == N - 1 && faces_d(6 * e + 5).bc_type == kFaceOuterDirichlet) {
      const Real inv_sc = 1.0 / fmax(OuterDirichletScale(r, fg, e, j, i), 1.0e-30);
      for (int q = 0; q < 25; ++q) { bdi(e, k, j, i, q) = 0.0; }
      for (int c = 0; c < 5; ++c) { bdi(e, k, j, i, c * 5 + c) = inv_sc; }
      return;
    }

    const Real wi = r.w[i], wj = r.w[j], wk = r.w[k];
    const SpecNodeBg &bg = vbg(e, k, j, i);
    const Real vfr[3] = {vf0, vf1, vf2};
    const Real mt_l[5] = {fmt(e, k, j, i, 0), fmt(e, k, j, i, 1), fmt(e, k, j, i, 2),
                          fmt(e, k, j, i, 3), fmt(e, k, j, i, 4)};
    // Precompute exact diagonal derivative sums along the 3 pencils touching (k, j, i) with detJ_q
    Real Mdd[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
    for (int q = 0; q < N; ++q) {
      const Real c0 = wj * wk * r.w[q] * vg(e, k, j, q, 12) * r.D[q][i] * r.D[q][i];
      const Real c1 = wi * wk * r.w[q] * vg(e, k, q, i, 12) * r.D[q][j] * r.D[q][j];
      const Real c2 = wi * wj * r.w[q] * vg(e, q, j, i, 12) * r.D[q][k] * r.D[q][k];
      for (int a = 0; a < 3; ++a) {
        const Real g0a = vg(e, k, j, q, 3 + 0*3 + a);
        const Real g1a = vg(e, k, q, i, 3 + 1*3 + a);
        const Real g2a = vg(e, q, j, i, 3 + 2*3 + a);
        for (int b = 0; b < 3; ++b) {
          Mdd[a][b] += c0 * g0a * vg(e, k, j, q, 3 + 0*3 + b)
                     + c1 * g1a * vg(e, k, q, i, 3 + 1*3 + b)
                     + c2 * g2a * vg(e, q, j, i, 3 + 2*3 + b);
        }
      }
    }

    Real Uv[5], dUv[5][3];
    for (int c = 0; c < 5; ++c) {
      Uv[c] = U_val(e, c, k, j, i);
      Real g0 = 0.0, g1 = 0.0, g2 = 0.0;
      for (int q = 0; q < N; ++q) {
        g0 += r.D[i][q] * U_val(e, c, k, j, q);
        g1 += r.D[j][q] * U_val(e, c, k, q, i);
        g2 += r.D[k][q] * U_val(e, c, q, j, i);
      }
      for (int a = 0; a < 3; ++a) {
        dUv[c][a] = vg(e, k, j, i, 3 + 0*3 + a) * g0
                  + vg(e, k, j, i, 3 + 1*3 + a) * g1
                  + vg(e, k, j, i, 3 + 2*3 + a) * g2;
      }
    }

    Real A[5][5];
    for (int col = 0; col < 5; ++col) {
      Dual1 u[5], dv[5][3];
      for (int c = 0; c < 5; ++c) {
        u[c] = Dual1(Uv[c], (c == col) ? 1.0 : 0.0);
        for (int a = 0; a < 3; ++a) {
          // Include exact diagonal self-derivative contribution!
          const Real self_d = (c == col)
              ? (vg(e, k, j, i, 3 + 0*3 + a) * r.D[i][i] +
                 vg(e, k, j, i, 3 + 1*3 + a) * r.D[j][j] +
                 vg(e, k, j, i, 3 + 2*3 + a) * r.D[k][k])
              : 0.0;
          dv[c][a] = Dual1(dUv[c][a], self_d);
        }
      }
      Dual1 F[5][3], A_uu[6], A2, psi, Phi, bcor[3], S[5];
      EvalXctsFluxAndAbar<Dual1>(bg, u, dv, F, A_uu, A2, psi, Phi, bcor);
      EvalXctsSource<Dual1>(bg, vg(e, k, j, i, 0), vg(e, k, j, i, 1), vg(e, k, j, i, 2),
                            mt_l, use_var, parts.p, parts.n, psi, Phi, bcor, A_uu, A2, vfr, S);

      // Volume stiffness diagonal using exact G * Mdd[a][b] + wi*wj*wk*S.d
      const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
      const Real p2 = psi.v * psi.v, p4 = p2 * p2, p7 = p4 * p2 * psi.v;
      const Real mu = p7 / (2.0 * Phi.v);
      Real MG_01 = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) { MG_01 += bg.guu[ix[a][b]] * Mdd[a][b]; }
      }
      MG_01 *= bg.sbg;

      Real row_col[5];
      const Real w_vol_nodal = wi * wj * wk * vg(e, k, j, i, 12);
      for (int r_idx = 0; r_idx < 5; ++r_idx) {
        row_col[r_idx] = w_vol_nodal * S[r_idx].d;
      }
      if (col == 0) row_col[0] += MG_01;
      if (col == 1) row_col[1] += MG_01;
      if (col >= 2) {
        const int b = col - 2;
        for (int a = 0; a < 3; ++a) {
          Real gab = 0.0;
          for (int p = 0; p < 3; ++p) {
            for (int q = 0; q < 3; ++q) {
              const Real G_pq = bg.gdd[ix[a][b]] * bg.guu[ix[p][q]]
                              + ((p == b && q == a) ? 1.0 : 0.0)
                              - (2.0 / 3.0) * ((p == a && q == b) ? 1.0 : 0.0);
              gab += Mdd[p][q] * G_pq;
            }
          }
          row_col[2 + a] += bg.sbg * mu * gab;
        }
      }

      // Face penalty + BC diagonal on any face touching (k, j, i)
      const bool on_f[6] = {i == 0, i == N-1, j == 0, j == N-1, k == 0, k == N-1};
      const int u_idx[6] = {j, j, i, i, i, i};
      const int v_idx[6] = {k, k, k, k, j, j};
      for (int f = 0; f < 6; ++f) {
        if (!on_f[f]) continue;
        const FaceSpec fs = faces_d(6 * e + f);
        const int iu_f = u_idx[f], iv_f = v_idx[f];
        const Real wt_s = r.w[iu_f] * r.w[iv_f] * fg(e, f, iv_f, iu_f, 6);
        const Real hp1 = fmax(fg(e, f, iv_f, iu_f, 7), 1.0e-12);
        const Real nd[3] = {fg(e, f, iv_f, iu_f, 3), fg(e, f, iv_f, iu_f, 4), fg(e, f, iv_f, iu_f, 5)};
        if (fs.bc_type == kFaceInterior) {
          const int e2 = fs.nbr_elem, f2 = fs.nbr_face;
          const int ju = fs.flip_u ? (N - 1 - (fs.swap_uv ? iv_f : iu_f)) : (fs.swap_uv ? iv_f : iu_f);
          const int jv = fs.flip_v ? (N - 1 - (fs.swap_uv ? iu_f : iv_f)) : (fs.swap_uv ? iu_f : iv_f);
          const Real hp2 = fmax(fg(e2, f2, jv, ju, 7), 1.0e-12);
          const Real sf = sigma_fac / fmin(hp1, hp2);
          Dual1 duj[5], qp[5][3], pn[5];
          for (int c = 0; c < 5; ++c) { duj[c] = (c == col) ? Dual1(0.0, 1.0) : Dual1(0.0, 0.0); }
          EvalSipAdjointAndPenalty<Dual1>(bg, nd, psi, Phi, duj, qp, pn);
          const Real df_node = (f % 2 == 0) ? r.D[0][0] : r.D[N-1][N-1];
          const Real sign_dp = (f % 2 == 0) ? -1.0 : 1.0; // approx adjoint trace
          (void)sign_dp;
          for (int c = 0; c < 5; ++c) {
            row_col[c] += wt_s * sf * pn[c].d;
            for (int a = 0; a < 3; ++a) {
              row_col[c] -= 0.5 * wt_s * (fg(e, f, iv_f, iu_f, 8 + (f/2)*3 + a) * df_node) * qp[c][a].d;
            }
          }
        } else if (fs.bc_type == kFaceHorizon) {
          Dual1 rob_psi, gD[4], th_d;
          EvalHorizonBC<Dual1>(bg, hbg(e, f, iv_f, iu_f), ah_bc, psi, Phi, bcor,
                               A_uu, u, vfr, rob_psi, gD, th_d);
          row_col[0] += wt_s * rob_psi.d;
          Dual1 dub[5], qp[5][3], pn[5];
          dub[0] = Dual1(0.0, 0.0);
          for (int q = 0; q < 4; ++q) { dub[1 + q] = u[1 + q] - gD[q]; }
          EvalSipAdjointAndPenalty<Dual1>(bg, nd, psi, Phi, dub, qp, pn);
          const Real sb = (2.0 * sigma_fac) / hp1;
          for (int c = 1; c < 5; ++c) { row_col[c] += wt_s * sb * pn[c].d; }
        }
      }

      for (int row = 0; row < 5; ++row) { A[row][col] = row_col[row]; }
    }

    // Gauss-Jordan 5x5 inverse with partial pivoting in registers
    Real M[5][5], invM[5][5];
    for (int a = 0; a < 5; ++a) {
      for (int b = 0; b < 5; ++b) {
        M[a][b] = A[a][b];
        invM[a][b] = (a == b) ? 1.0 : 0.0;
      }
    }
    for (int col = 0; col < 5; ++col) {
      int piv = col;
      Real mx = fabs(M[col][col]);
      for (int row = col + 1; row < 5; ++row) {
        if (fabs(M[row][col]) > mx) { mx = fabs(M[row][col]); piv = row; }
      }
      if (piv != col) {
        for (int b = 0; b < 5; ++b) {
          Real t1 = M[col][b]; M[col][b] = M[piv][b]; M[piv][b] = t1;
          Real t2 = invM[col][b]; invM[col][b] = invM[piv][b]; invM[piv][b] = t2;
        }
      }
      const Real diag = (fabs(M[col][col]) > 1.0e-30) ? (1.0 / M[col][col]) : 0.0;
      for (int b = 0; b < 5; ++b) { M[col][b] *= diag; invM[col][b] *= diag; }
      for (int row = 0; row < 5; ++row) {
        if (row == col) continue;
        const Real fac = M[row][col];
        for (int b = 0; b < 5; ++b) {
          M[row][b] -= fac * M[col][b];
          invM[row][b] -= fac * invM[col][b];
        }
      }
    }
    for (int a = 0; a < 5; ++a) {
      for (int b = 0; b < 5; ++b) { bdi(e, k, j, i, a * 5 + b) = invM[a][b]; }
    }
  });
  Kokkos::fence();
}

//----------------------------------------------------------------------------------------
//! \brief Coarse-level (N_0 = 4) exact DG block assembly + batched cuBLAS overlapping
//! Restricted Additive Schwarz LU factorization & solve.

void BuildAndFactorCoarseSchwarz(const SpecDomain &dom, LevelSolverState &st0,
                                 const DvceArray5D<Real> &U_val, const Real v_frame_arr[3],
                                 const int ah_bc, const Real c_pen, const SpecPartPack &parts) {
  const SpecLevelGeom &lg = dom.levels[0];
  const int ne = lg.n_elem, N = lg.N;
  const int n3 = N * N * N;
  const int nd_e = n3 * 5;
  if (st0.coarse_Jself.extent(0) == 0) {
    st0.coarse_Jself = DvceArray3D<Real>("xcts_cJself", ne, nd_e, nd_e);
    st0.coarse_Jnbr  = DvceArray4D<Real>("xcts_cJnbr", ne, 6, nd_e, nd_e);
    st0.max_sub_dofs = st0.max_sub_nodes * 5;
    st0.sub_A_d      = DvceArray3D<Real>("xcts_subA", ne, st0.max_sub_dofs, st0.max_sub_dofs);
    st0.sub_rhs_d    = DvceArray2D<Real>("xcts_subb", ne, st0.max_sub_dofs);
  }
  Kokkos::deep_copy(st0.coarse_Jself, 0.0);
  Kokkos::deep_copy(st0.coarse_Jnbr, 0.0);
  Kokkos::deep_copy(st0.sub_A_d, 0.0);

  // Use our exact ApplyJvp<Dual1> probed per (dof = node * 5 + c) inside each element:
  // wait — N_0 = 4 has only nd_e = 64 * 5 = 320 DOFs per element!
  // With 7-distance element coloring? No: notice a unit perturbation on element m ONLY
  // affects element m AND its <= 6 face neighbors!
  // Probing 320 simultaneous columns where we apply ONE unit vector e_q identically on EVERY element?
  // NO: adjacent elements touch along shared faces! With 2-step greedy coloring across elements (at most 7 colors for distance-1?
  // If we perturb 1 DOF simultaneously in elements that have NO common face neighbor -> needs distance-2 coloring (~15 colors * 320)?
  //Wait: instead of 4800 global JVP calls, do ONE GPU kernel over (m, col = 0..nd_e-1) -> ne * 320 threads = 24,960 independent threads!
  // Let's write that single exact race-free assembly kernel over (m, col): ZERO atomics, ~1 ms!
  const Spec1DRules r = st0.rules;
  auto vg = lg.vgeom;
  auto fg = lg.fgeom;
  auto vbg = st0.vbg;
  auto hbg = st0.hbg;
  auto fmt = st0.fixed_mt;
  auto faces_d = dom.faces_d;
  auto Js = st0.coarse_Jself;
  auto Jn = st0.coarse_Jnbr;
  const Real vf0 = v_frame_arr[0], vf1 = v_frame_arr[1], vf2 = v_frame_arr[2];
  const bool use_var = parts.use_var;
  const Real sigma_fac = c_pen * static_cast<Real>((N - 1) * (N - 1));

  Kokkos::parallel_for("xcts_coarse_asm",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<2>>({0, 0}, {ne, nd_e}),
  KOKKOS_LAMBDA(const int m, const int col) {
    const int nid0 = col / 5;
    const int c0   = col % 5;
    const int k0   = nid0 / (N * N);
    const int j0   = (nid0 / N) % N;
    const int i0   = nid0 % N;
    const Real wi0 = r.w[i0], wj0 = r.w[j0], wk0 = r.w[k0];
    const Real vfr[3] = {vf0, vf1, vf2};

    auto eval_line_flux_src = [&](const int k, const int j, const int i,
                                  Dual1 F[5][3], Dual1 S[5], Dual1 u_out[5],
                                  Dual1 &psi_o, Dual1 &Phi_o, Dual1 bcor_o[3], Dual1 Auu_o[6]) {
      Dual1 dv[5][3];
      for (int c = 0; c < 5; ++c) {
        const bool is_pt = (c == c0 && k == k0 && j == j0 && i == i0);
        u_out[c] = Dual1(U_val(m, c, k, j, i), is_pt ? 1.0 : 0.0);
        const Real g0d = (c == c0 && k == k0 && j == j0) ? r.D[i][i0] : 0.0;
        const Real g1d = (c == c0 && k == k0 && i == i0) ? r.D[j][j0] : 0.0;
        const Real g2d = (c == c0 && j == j0 && i == i0) ? r.D[k][k0] : 0.0;
        Real g0v = 0.0, g1v = 0.0, g2v = 0.0;
        for (int q = 0; q < N; ++q) {
          g0v += r.D[i][q] * U_val(m, c, k, j, q);
          g1v += r.D[j][q] * U_val(m, c, k, q, i);
          g2v += r.D[k][q] * U_val(m, c, q, j, i);
        }
        for (int a = 0; a < 3; ++a) {
          const Real dv_v = vg(m, k, j, i, 3 + 0*3 + a) * g0v
                          + vg(m, k, j, i, 3 + 1*3 + a) * g1v
                          + vg(m, k, j, i, 3 + 2*3 + a) * g2v;
          const Real dv_d = vg(m, k, j, i, 3 + 0*3 + a) * g0d
                          + vg(m, k, j, i, 3 + 1*3 + a) * g1d
                          + vg(m, k, j, i, 3 + 2*3 + a) * g2d;
          dv[c][a] = Dual1(dv_v, dv_d);
        }
      }
      Dual1 A2;
      const Real mt_l[5] = {fmt(m, k, j, i, 0), fmt(m, k, j, i, 1), fmt(m, k, j, i, 2),
                            fmt(m, k, j, i, 3), fmt(m, k, j, i, 4)};
      EvalXctsFluxAndAbar<Dual1>(vbg(m, k, j, i), u_out, dv, F, Auu_o, A2, psi_o, Phi_o, bcor_o);
      EvalXctsSource<Dual1>(vbg(m, k, j, i), vg(m, k, j, i, 0), vg(m, k, j, i, 1), vg(m, k, j, i, 2),
                            mt_l, use_var, parts.p, parts.n, psi_o, Phi_o, bcor_o, Auu_o, A2, vfr, S);
    };

    // Scatter volume flux derivatives across all 3 axes passing through a node (k, j, i)
    auto scatter_vol_flux = [&](const int k, const int j, const int i, const Dual1 F[5][3]) {
      const Real wijk = r.w[i] * r.w[j] * r.w[k] * vg(m, k, j, i, 12);
      for (int c = 0; c < 5; ++c) {
        const Real t0 = vg(m, k, j, i, 3 + 0*3 + 0) * F[c][0].d
                      + vg(m, k, j, i, 3 + 0*3 + 1) * F[c][1].d
                      + vg(m, k, j, i, 3 + 0*3 + 2) * F[c][2].d;
        const Real t1 = vg(m, k, j, i, 3 + 1*3 + 0) * F[c][0].d
                      + vg(m, k, j, i, 3 + 1*3 + 1) * F[c][1].d
                      + vg(m, k, j, i, 3 + 1*3 + 2) * F[c][2].d;
        const Real t2 = vg(m, k, j, i, 3 + 2*3 + 0) * F[c][0].d
                      + vg(m, k, j, i, 3 + 2*3 + 1) * F[c][1].d
                      + vg(m, k, j, i, 3 + 2*3 + 2) * F[c][2].d;
        for (int p = 0; p < N; ++p) {
          Js(m, ((k * N + j) * N + p) * 5 + c, col) += wijk * r.D[i][p] * t0;
          Js(m, ((k * N + p) * N + i) * 5 + c, col) += wijk * r.D[j][p] * t1;
          Js(m, ((p * N + j) * N + i) * 5 + c, col) += wijk * r.D[k][p] * t2;
        }
      }
    };

    // Accumulate volume source + volume flux derivatives at the single shared center (k0, j0, i0)
    {
      Dual1 F[5][3], S[5], uo[5], psi, Phi, bcor[3], Auu[6];
      eval_line_flux_src(k0, j0, i0, F, S, uo, psi, Phi, bcor, Auu);
      const Real w_ijk0 = wi0 * wj0 * wk0 * vg(m, k0, j0, i0, 12);
      for (int c = 0; c < 5; ++c) {
        const int row = nid0 * 5 + c;
        Js(m, row, col) += w_ijk0 * S[c].d;
      }
      scatter_vol_flux(k0, j0, i0, F);
    }

    // Scatter volume flux & off-center source derivatives along all 3 pencils (no duplicate center!)
    for (int dir = 0; dir < 3; ++dir) {
      const int idx0 = (dir == 0) ? i0 : ((dir == 1) ? j0 : k0);
      for (int q = 0; q < N; ++q) {
        if (q == idx0) continue;
        const int k = (dir == 2) ? q : k0;
        const int j = (dir == 1) ? q : j0;
        const int i = (dir == 0) ? q : i0;
        Dual1 F[5][3], S[5], uo[5], psi, Phi, bcor[3], Auu[6];
        eval_line_flux_src(k, j, i, F, S, uo, psi, Phi, bcor, Auu);
        const Real w_q_vol = r.w[i] * r.w[j] * r.w[k] * vg(m, k, j, i, 12);
        const int row_q = ((k * N + j) * N + i) * 5;
        for (int c = 0; c < 5; ++c) { Js(m, row_q + c, col) += w_q_vol * S[c].d; }
        scatter_vol_flux(k, j, i, F);
      }
    }

    // Faces of element m affected by perturbation at (k0, j0, i0):
    // 1) Volume derivative d1 inside F^- affects any face node (k1, j1, i1) collinear with (k0, j0, i0)!
    // 2) u1 perturbation affects (k0, j0, i0) directly if (k0, j0, i0) lies on face f!
    for (int f = 0; f < 6; ++f) {
      const int dp = f / 2;
      const int fidx = (f % 2 == 0) ? 0 : (N - 1);
      // Perturbing (k0,j0,i0) can affect face nodes (k1,j1,i1) ONLY if at least 2 indices match or on face itself!
      const bool on_face_0 = ((dp == 0 && i0 == fidx) || (dp == 1 && j0 == fidx) || (dp == 2 && k0 == fidx));
      const FaceSpec fs = faces_d(6 * m + f);
      if (fs.bc_type == kFaceOuterDirichlet) continue;

      for (int iv = 0; iv < N; ++iv) {
        for (int iu = 0; iu < N; ++iu) {
          int k1, j1, i1;
          Index3To1D(N, f, 0, iv, iu, k1, j1, i1);
          if (k1 == N - 1 && faces_d(6 * m + 5).bc_type == kFaceOuterDirichlet) continue;
          const int ndiff = (k1 != k0 ? 1 : 0) + (j1 != j0 ? 1 : 0) + (i1 != i0 ? 1 : 0);
          if (ndiff > 1) continue; // Exact zero derivative d1/dU at non-collinear face nodes!

          Dual1 F1[5][3], S1[5], u1[5], psi1, Phi1, bc1[3], Au1[6];
          eval_line_flux_src(k1, j1, i1, F1, S1, u1, psi1, Phi1, bc1, Au1);
          const Real n1[3] = {fg(m, f, iv, iu, 3), fg(m, f, iv, iu, 4), fg(m, f, iv, iu, 5)};
          const Real wt_surf = r.w[iu] * r.w[iv] * fg(m, f, iv, iu, 6);
          const Real hp1 = fmax(fg(m, f, iv, iu, 7), 1.0e-12);

          Dual1 F1n[5];
          for (int c = 0; c < 5; ++c) {
            F1n[c] = n1[0]*F1[c][0] + n1[1]*F1[c][1] + n1[2]*F1[c][2];
          }

          if (fs.bc_type == kFaceInterior) {
            // Side 1 (self = m) sees F1n * (-0.5) + penalty/adj on du = u1_dir
            const int e2 = fs.nbr_elem, f2 = fs.nbr_face;
            const int ju = fs.flip_u ? (N - 1 - (fs.swap_uv ? iv : iu)) : (fs.swap_uv ? iv : iu);
            const int jv = fs.flip_v ? (N - 1 - (fs.swap_uv ? iu : iv)) : (fs.swap_uv ? iu : iv);
            int k2, j2, i2;
            Index3To1D(N, f2, 0, jv, ju, k2, j2, i2);
            const Real hp2 = fmax(fg(e2, f2, jv, ju, 7), 1.0e-12);
            const Real sf = sigma_fac / fmin(hp1, hp2);
            Dual1 u2_0(U_val(e2, 0, k2, j2, i2), 0.0), u2_1(U_val(e2, 1, k2, j2, i2), 0.0);
            const Dual1 psi_m = 0.5 * (psi1 + ds_max(Dual1(1.0) + u2_0, 1.0e-4));
            const Dual1 Phi_m = 0.5 * (Phi1 + ds_max(Dual1(vbg(m, k1, j1, i1).alp) + u2_1, 1.0e-4));

            // Evaluated neighbor F2n (value part needed only if ndiff == 0 for d_mu coupling in u1!)
            Dual1 F2n[5], duj[5];
            for (int c = 0; c < 5; ++c) {
              Dual1 u2(U_val(e2, c, k2, j2, i2), 0.0);
              duj[c] = u1[c] - u2;
              // Need F2n.v only when on_face_0 for psi_m/Phi_m? No, F2 does NOT depend on u1! F2n.d == 0!
              F2n[c] = Dual1(0.0, 0.0);
            }
            Dual1 qp[5][3], pn[5];
            EvalSipAdjointAndPenalty<Dual1>(vbg(m, k1, j1, i1), n1, psi_m, Phi_m, duj, qp, pn);

            const int nid1 = (k1 * N + j1) * N + i1;
            for (int c = 0; c < 5; ++c) {
              // Use true sf * pn[c].d (note: pn depends on psi_m, Phi_m through du_jump = u1 - u2)
              const Real fd_1 = wt_surf * (-0.5 * F1n[c].d + sf * pn[c].d);
              Js(m, nid1 * 5 + c, col) += fd_1;

              // Adjoint scatter in element m (ONLY if on_face_0 because du_jump.d != 0 only if u1.d != 0 or u1[0..1].d != 0!)
              if (ndiff == 0) {
                Real qref[3] = {0, 0, 0};
                for (int ax = 0; ax < 3; ++ax) {
                  for (int cc = 0; cc < 3; ++cc) { qref[ax] += fg(m, f, iv, iu, 8 + ax*3 + cc) * qp[c][cc].d; }
                  qref[ax] *= (-0.5 * wt_surf);
                }
                for (int p = 0; p < N; ++p) {
                  // Tangential scatter + normal scatter
                  const int ku = (dp == 0) ? k1 : ((dp == 1) ? k1 : fidx);
                  const int ju_t = (dp == 0) ? j1 : ((dp == 1) ? fidx : p);
                  const int iu_t = (dp == 0) ? fidx : p;
                  if (dp == 0) {
                    Js(m, ((k1*N + p)*N + fidx)*5 + c, col) += r.D[j1][p] * qref[1];
                    Js(m, ((p*N + j1)*N + fidx)*5 + c, col) += r.D[k1][p] * qref[2];
                    Js(m, ((k1*N + j1)*N + p)*5 + c, col)    += r.D[fidx][p] * qref[0];
                  } else if (dp == 1) {
                    Js(m, ((k1*N + fidx)*N + p)*5 + c, col) += r.D[i1][p] * qref[0];
                    Js(m, ((p*N + fidx)*N + i1)*5 + c, col) += r.D[k1][p] * qref[2];
                    Js(m, ((k1*N + p)*N + i1)*5 + c, col)    += r.D[fidx][p] * qref[1];
                  } else {
                    Js(m, ((fidx*N + j1)*N + p)*5 + c, col) += r.D[i1][p] * qref[0];
                    Js(m, ((fidx*N + p)*N + i1)*5 + c, col) += r.D[j1][p] * qref[1];
                    Js(m, ((p*N + j1)*N + i1)*5 + c, col)    += r.D[fidx][p] * qref[2];
                  }
                  (void)ku; (void)ju_t; (void)iu_t;
                }
              }

              // Side 2 (neighbor e2) receives coupling in Jn(e2, f2, row_in_e2, col_in_m)!!
              // Check: from e2's perspective across shared face, n2 = -n1, u1 is e2's neighbor u^+!
              // Favg on e2 sees -0.5 * (n2 . F1) = +0.5 * F1n.d!
              // And penalty on e2 is +sf * (-du_jump_from_m) = -sf * pn[c].d (Wait: note on e2, G and C use u2 and u1 = psi_m, Phi_m! Same n1 * (-n1) signs!).
              const int nid2 = (k2 * N + j2) * N + i2;
              const Real fd_2 = wt_surf * (+0.5 * F1n[c].d - sf * pn[c].d);
              //Wait: remember Jn(e2, f2, row2, col_in_m)! Here m IS nbr_elem of (e2, f2)!
              Jn(e2, f2, nid2 * 5 + c, col) += fd_2;
              if (ndiff == 0) {
                // On e2, adjoint term is -0.5 * wt_surf * (d_k v_2) * G(n2, u_2 - u_1)!
                // Wait: n2 = -n1, and du2 = -(u1 - u2), so n2 * du2 == +n1 * du_jump!
                // Therefore q_phys_e2 IS IDENTICAL IN VALUE to q_phys_m (+q_phys)!
                Real qref2[3] = {0, 0, 0};
                for (int ax = 0; ax < 3; ++ax) {
                  for (int cc = 0; cc < 3; ++cc) { qref2[ax] += fg(e2, f2, jv, ju, 8 + ax*3 + cc) * qp[c][cc].d; }
                  qref2[ax] *= (-0.5 * wt_surf);
                }
                const int dp2 = f2 / 2;
                const int fidx2 = (f2 % 2 == 0) ? 0 : (N - 1);
                for (int p = 0; p < N; ++p) {
                  if (dp2 == 0) {
                    Jn(e2, f2, ((k2*N + p)*N + fidx2)*5 + c, col) += r.D[j2][p] * qref2[1];
                    Jn(e2, f2, ((p*N + j2)*N + fidx2)*5 + c, col) += r.D[k2][p] * qref2[2];
                    Jn(e2, f2, ((k2*N + j2)*N + p)*5 + c, col)    += r.D[fidx2][p] * qref2[0];
                  } else if (dp2 == 1) {
                    Jn(e2, f2, ((k2*N + fidx2)*N + p)*5 + c, col) += r.D[i2][p] * qref2[0];
                    Jn(e2, f2, ((p*N + fidx2)*N + i2)*5 + c, col) += r.D[k2][p] * qref2[2];
                    Jn(e2, f2, ((k2*N + p)*N + i2)*5 + c, col)    += r.D[fidx2][p] * qref2[1];
                  } else {
                    Jn(e2, f2, ((fidx2*N + j2)*N + p)*5 + c, col) += r.D[i2][p] * qref2[0];
                    Jn(e2, f2, ((fidx2*N + p)*N + i2)*5 + c, col) += r.D[j2][p] * qref2[1];
                    Jn(e2, f2, ((p*N + j2)*N + i2)*5 + c, col)    += r.D[fidx2][p] * qref2[2];
                  }
                }
              }
            }
          } else if (fs.bc_type == kFaceHorizon) {
            Dual1 rob_psi, gD[4], th_d;
            EvalHorizonBC<Dual1>(vbg(m, k1, j1, i1), hbg(m, f, iv, iu), ah_bc, psi1, Phi1, bc1,
                                 Au1, u1, vfr, rob_psi, gD, th_d);
            const int nid1 = (k1 * N + j1) * N + i1;
            Js(m, nid1 * 5 + 0, col) += wt_surf * rob_psi.d;
            Dual1 du_b[5], qp[5][3], pn[5];
            du_b[0] = Dual1(0.0, 0.0);
            for (int q = 0; q < 4; ++q) { du_b[1 + q] = u1[1 + q] - gD[q]; }
            EvalSipAdjointAndPenalty<Dual1>(vbg(m, k1, j1, i1), n1, psi1, Phi1, du_b, qp, pn);
            const Real sb = (2.0 * sigma_fac) / hp1;
            for (int c = 1; c < 5; ++c) {
              Js(m, nid1 * 5 + c, col) += wt_surf * (-F1n[c].d + sb * pn[c].d);
              if (ndiff == 0) {
                Real qref[3] = {0, 0, 0};
                for (int ax = 0; ax < 3; ++ax) {
                  for (int cc = 0; cc < 3; ++cc) { qref[ax] += fg(m, f, iv, iu, 8 + ax*3 + cc) * qp[c][cc].d; }
                  qref[ax] *= (-wt_surf);
                }
                for (int p = 0; p < N; ++p) {
                  if (dp == 0) {
                    Js(m, ((k1*N + p)*N + fidx)*5 + c, col) += r.D[j1][p] * qref[1];
                    Js(m, ((p*N + j1)*N + fidx)*5 + c, col) += r.D[k1][p] * qref[2];
                    Js(m, ((k1*N + j1)*N + p)*5 + c, col)    += r.D[fidx][p] * qref[0];
                  } else if (dp == 1) {
                    Js(m, ((k1*N + fidx)*N + p)*5 + c, col) += r.D[i1][p] * qref[0];
                    Js(m, ((p*N + fidx)*N + i1)*5 + c, col) += r.D[k1][p] * qref[2];
                    Js(m, ((k1*N + p)*N + i1)*5 + c, col)    += r.D[fidx][p] * qref[1];
                  } else {
                    Js(m, ((fidx*N + j1)*N + p)*5 + c, col) += r.D[i1][p] * qref[0];
                    Js(m, ((fidx*N + p)*N + i1)*5 + c, col) += r.D[j1][p] * qref[1];
                    Js(m, ((p*N + j1)*N + i1)*5 + c, col)    += r.D[fidx][p] * qref[2];
                  }
                }
              }
            }
          }
          (void)on_face_0;
        }
      }
    }
  });

  // Zero out any non-Dirichlet terms on kFaceOuterDirichlet rows and set exact diag
  Kokkos::parallel_for("xcts_coarse_outer_clean",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<3>>({0, 0, 0}, {ne, N, N}),
  KOKKOS_LAMBDA(const int e, const int j, const int i) {
    if (faces_d(6 * e + 5).bc_type != kFaceOuterDirichlet) return;
    const Real sc = OuterDirichletScale(r, fg, e, j, i);
    const int k = N - 1;
    const int nid = (k * N + j) * N + i;
    for (int c = 0; c < 5; ++c) {
      const int row = nid * 5 + c;
      for (int col = 0; col < nd_e; ++col) {
        Js(e, row, col) = (row == col) ? sc : 0.0;
        for (int f = 0; f < 6; ++f) { Jn(e, f, row, col) = 0.0; }
      }
    }
  });

  // Gather overlapping Schwarz subdomain matrices sub_A_d[e](col, row) (column-major!)
  // Wait: note that if two different elements nbr1 and nbr2 don't directly face-couple in Jn, wait — DO TWO DIFFERENT FACES f1 != f2 of e
  // EVER touch along an edge inside domain S_e? YES, two adjacent side faces of e touch neighbor e_f1 and e_f2, which share a face BETWEEN e_f1 and e_f2!
  // We handle ANY pairwise edge coupling automatically because EVERY element m in {e} U {e_f} ALREADY has its exact Jn(m, fn, ...) to all its own neighbors!
  auto sub_n = st0.sub_nodes;
  auto sub_lkp = st0.sub_lookup;
  auto sub_nn = st0.sub_nnodes;
  auto subA = st0.sub_A_d;
  const int msd = st0.max_sub_dofs;
  Kokkos::parallel_for("xcts_coarse_subA",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<2>>({0, 0}, {ne, st0.max_sub_nodes}),
  KOKKOS_LAMBDA(const int e, const int sc_node) {
    const int nn_e = sub_nn(e);
    if (sc_node >= nn_e) {
      for (int q = sc_node * 5; q < (sc_node + 1) * 5; ++q) {
        if (q < msd) subA(e, q, q) = 1.0; // pad unused diagonal cleanly
      }
      return;
    }
    const int tag_c = sub_n(e, sc_node);
    const int slot_c = tag_c >> 15;
    const int nid_c  = tag_c & 0x7FFF;
    const int elem_c = (slot_c == 0) ? e : faces_d(6 * e + (slot_c - 1)).nbr_elem;

    // For column elem_c, nid_c, loop over all rows sr_node in S_e that belong to elem_c OR a face neighbor of elem_c
    for (int sr_node = 0; sr_node < nn_e; ++sr_node) {
      const int tag_r = sub_n(e, sr_node);
      const int slot_r = tag_r >> 15;
      const int nid_r  = tag_r & 0x7FFF;
      const int elem_r = (slot_r == 0) ? e : faces_d(6 * e + (slot_r - 1)).nbr_elem;
      if (elem_r == elem_c) {
        for (int ca = 0; ca < 5; ++ca) {
          for (int cb = 0; cb < 5; ++cb) {
            subA(e, sc_node * 5 + cb, sr_node * 5 + ca) = Js(elem_c, nid_r * 5 + ca, nid_c * 5 + cb);
          }
        }
      } else {
        // Check if elem_c == faces_d(6 * elem_r + f_rc).nbr_elem
        for (int f_rc = 0; f_rc < 6; ++f_rc) {
          if (faces_d(6 * elem_r + f_rc).bc_type == kFaceInterior &&
              faces_d(6 * elem_r + f_rc).nbr_elem == elem_c) {
            for (int ca = 0; ca < 5; ++ca) {
              for (int cb = 0; cb < 5; ++cb) {
                subA(e, sc_node * 5 + cb, sr_node * 5 + ca) +=
                    Jn(elem_r, f_rc, nid_r * 5 + ca, nid_c * 5 + cb);
              }
            }
          }
        }
      }
    }
    (void)sub_lkp;
  });
  Kokkos::fence();

#ifdef XCTS_HAS_CUBLAS
  static cublasHandle_t handle = nullptr;
  if (handle == nullptr) { CheckCublas(cublasCreate(&handle), "cublasCreate"); }
  CheckCublas(cublasSetStream(handle, DevExeSpace().cuda_stream()), "cublasSetStream");
  if (st0.d_piv == nullptr) {
    CheckCuda(cudaMalloc(&st0.d_piv, ne * msd * sizeof(int)), "malloc piv");
    CheckCuda(cudaMalloc(&st0.d_info, ne * sizeof(int)), "malloc info");
    CheckCuda(cudaMalloc(&st0.d_A_ptrs, ne * sizeof(double*)), "malloc A_ptrs");
    CheckCuda(cudaMalloc(&st0.d_rhs_ptrs, ne * sizeof(double*)), "malloc rhs_ptrs");
    std::vector<double*> h_ap(ne), h_bp(ne);
    for (int e = 0; e < ne; ++e) {
      h_ap[e] = st0.sub_A_d.data() + static_cast<size_t>(e) * msd * msd;
      h_bp[e] = st0.sub_rhs_d.data() + static_cast<size_t>(e) * msd;
    }
    CheckCuda(cudaMemcpy(st0.d_A_ptrs, h_ap.data(), ne * sizeof(double*), cudaMemcpyHostToDevice), "cpy A_ptrs");
    CheckCuda(cudaMemcpy(st0.d_rhs_ptrs, h_bp.data(), ne * sizeof(double*), cudaMemcpyHostToDevice), "cpy rhs_ptrs");
  }
  CheckCublas(cublasDgetrfBatched(handle, msd, st0.d_A_ptrs, msd, st0.d_piv, st0.d_info, ne), "DgetrfBatched");
  std::vector<int> h_info(ne, 0);
  CheckCuda(cudaMemcpy(h_info.data(), st0.d_info, ne * sizeof(int), cudaMemcpyDeviceToHost), "cpy info");
  for (int e = 0; e < ne; ++e) {
    if (h_info[e] != 0) {
      SpecFatal("Coarse Schwarz LU singular on subdomain " + std::to_string(e) +
                " info=" + std::to_string(h_info[e]));
    }
  }
#else
  if (st0.h_piv.extent(0) == 0) {
    st0.h_piv = DvceArray2D<int>("xcts_hpiv", ne, msd);
  }
  auto hpiv = st0.h_piv;
  int sing_count = 0;
  Kokkos::parallel_reduce("xcts_host_lu_fac", Kokkos::RangePolicy<DevExeSpace>(0, ne),
  KOKKOS_LAMBDA(const int e, int &l_err) {
    const int n = sub_nn(e) * 5;
    for (int k = 0; k < n; ++k) {
      int piv = k;
      Real mx = fabs(subA(e, k, k));
      for (int i = k + 1; i < n; ++i) {
        const Real v = fabs(subA(e, k, i));
        if (v > mx) { mx = v; piv = i; }
      }
      hpiv(e, k) = piv;
      if (mx < 1.0e-30) {
        l_err += 1;
        return;
      }
      if (piv != k) {
        for (int j = 0; j < n; ++j) {
          const Real t = subA(e, j, k);
          subA(e, j, k) = subA(e, j, piv);
          subA(e, j, piv) = t;
        }
      }
      const Real inv_akk = 1.0 / subA(e, k, k);
      for (int i = k + 1; i < n; ++i) {
        subA(e, k, i) *= inv_akk;
      }
      for (int j = k + 1; j < n; ++j) {
        const Real ukj = subA(e, j, k);
        if (ukj == 0.0) continue;
        for (int i = k + 1; i < n; ++i) {
          subA(e, j, i) -= subA(e, k, i) * ukj;
        }
      }
    }
  }, sing_count);
  if (sing_count > 0) {
    SpecFatal("Coarse Schwarz OpenMP LU singular on " + std::to_string(sing_count) + " subdomain(s)");
  }
#endif
}

//! Apply one Overlapping Restricted Additive Schwarz (RAS) sweep on coarse level 0
void ApplyCoarseRas(const SpecDomain &dom, LevelSolverState &st0,
                    const DvceArray5D<Real> &r_in, DvceArray5D<Real> &z_out) {
  const int ne = st0.ne, N = st0.N;
  const int n3 = N * N * N;
  const int msd = st0.max_sub_dofs;
  auto sub_n = st0.sub_nodes;
  auto sub_nn = st0.sub_nnodes;
  auto subb = st0.sub_rhs_d;
  auto faces_d = dom.faces_d;

  Kokkos::parallel_for("xcts_c_ras_gather",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<2>>({0, 0}, {ne, st0.max_sub_nodes}),
  KOKKOS_LAMBDA(const int e, const int snode) {
    if (snode >= sub_nn(e)) {
      for (int c = 0; c < 5; ++c) { subb(e, snode * 5 + c) = 0.0; }
      return;
    }
    const int tag = sub_n(e, snode);
    const int slot = tag >> 15;
    const int nid  = tag & 0x7FFF;
    const int el = (slot == 0) ? e : faces_d(6 * e + (slot - 1)).nbr_elem;
    const int k = nid / (N * N), j = (nid / N) % N, i = nid % N;
    for (int c = 0; c < 5; ++c) { subb(e, snode * 5 + c) = r_in(el, c, k, j, i); }
  });
  Kokkos::fence();

#ifdef XCTS_HAS_CUBLAS
  static cublasHandle_t h2 = nullptr;
  if (h2 == nullptr) { CheckCublas(cublasCreate(&h2), "cublasCreate2"); }
  CheckCublas(cublasSetStream(h2, DevExeSpace().cuda_stream()), "cublasSetStream2");
  int info_s = 0;
  CheckCublas(cublasDgetrsBatched(h2, CUBLAS_OP_N, msd, 1, st0.d_A_ptrs, msd, st0.d_piv,
                                  st0.d_rhs_ptrs, msd, &info_s, ne), "DgetrsBatched");
#else
  auto subA = st0.sub_A_d;
  auto hpiv = st0.h_piv;
  Kokkos::parallel_for("xcts_host_lu_solve", Kokkos::RangePolicy<DevExeSpace>(0, ne),
  KOKKOS_LAMBDA(const int e) {
    const int n = sub_nn(e) * 5;
    for (int k = 0; k < n; ++k) {
      const int p = hpiv(e, k);
      if (p != k) {
        const Real t = subb(e, k);
        subb(e, k) = subb(e, p);
        subb(e, p) = t;
      }
    }
    for (int k = 0; k < n; ++k) {
      const Real bk = subb(e, k);
      if (bk == 0.0) continue;
      for (int i = k + 1; i < n; ++i) {
        subb(e, i) -= subA(e, k, i) * bk;
      }
    }
    for (int k = n - 1; k >= 0; --k) {
      subb(e, k) /= subA(e, k, k);
      const Real xk = subb(e, k);
      if (xk == 0.0) continue;
      for (int i = 0; i < k; ++i) {
        subb(e, i) -= subA(e, k, i) * xk;
      }
    }
  });
  Kokkos::fence();
#endif

  // Restricted Additive Schwarz: scatter ONLY center element nodes (0 .. N^3 - 1)!
  Kokkos::parallel_for("xcts_c_ras_scatter",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<2>>({0, 0}, {ne, n3}),
  KOKKOS_LAMBDA(const int e, const int nid) {
    const int k = nid / (N * N), j = (nid / N) % N, i = nid % N;
    for (int c = 0; c < 5; ++c) { z_out(e, c, k, j, i) = subb(e, nid * 5 + c); }
  });
  Kokkos::fence();
}

//----------------------------------------------------------------------------------------
//! \brief Fine/Mid level GPU TeamPolicy Restricted Additive Schwarz GMRES Smoother!
//! Wait: even simpler & super clean: runs m_sub GMRES steps preconditioned by exact 5x5 bdiag_inv!

void ApplySchwarzSmoother(const SpecDomain &dom, const int lvl, LevelSolverState &st,
                          const DvceArray5D<Real> &U_val, const DvceArray5D<Real> &r_lvl,
                          const Real v_frame_arr[3], const int ah_bc, const Real c_pen,
                          const SpecPartPack &parts, const int n_sweeps, const int m_sub,
                          DvceArray5D<Real> &z_lvl) {
  const SpecLevelGeom &lg = dom.levels[lvl];
  const int ne = lg.n_elem, N = lg.N;
  const int msub = std::max(2, std::min(m_sub, 10));
  if (st.sub_V.extent(0) == 0) {
    st.sub_V   = DvceArray4D<Real>("xcts_subV", ne, msub + 1, st.max_sub_nodes, 5);
    st.sub_Z   = DvceArray4D<Real>("xcts_subZ", ne, msub, st.max_sub_nodes, 5);
    st.sub_rhs = DvceArray3D<Real>("xcts_subrhs", ne, st.max_sub_nodes, 5);
    st.sub_x   = DvceArray3D<Real>("xcts_subx", ne, st.max_sub_nodes, 5);
    st.sub_w   = DvceArray3D<Real>("xcts_subw", ne, st.max_sub_nodes, 5);
  }

  // Allocate global temporary residual r_cur, operator scratch w_cur, and sweep update dz_sw
  DvceArray5D<Real> r_cur("xcts_sm_rcur", ne, 5, N, N, N);
  DvceArray5D<Real> w_cur("xcts_sm_wcur", ne, 5, N, N, N);
  DvceArray5D<Real> dz_sw("xcts_sm_dz", ne, 5, N, N, N);
  const Spec1DRules r = st.rules;
  auto vg = lg.vgeom;
  auto fg = lg.fgeom;
  auto vbg = st.vbg;
  auto hbg = st.hbg;
  auto fmt = st.fixed_mt;
  auto faces_d = dom.faces_d;
  auto bdi = st.bdiag_inv;
  auto sub_n = st.sub_nodes;
  auto sub_lkp = st.sub_lookup;
  auto sub_nn = st.sub_nnodes;
  auto subV = st.sub_V;
  auto subZ = st.sub_Z;
  auto subB = st.sub_rhs;
  auto subX = st.sub_x;
  auto subW = st.sub_w;
  const Real vf0 = v_frame_arr[0], vf1 = v_frame_arr[1], vf2 = v_frame_arr[2];
  const bool use_var = parts.use_var;
  const Real sigma_fac = c_pen * static_cast<Real>((N - 1) * (N - 1));
  const int delta = st.delta;

  Real z0_n2 = 0.0;
  Kokkos::parallel_reduce("xcts_sm_zn2",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
  KOKKOS_LAMBDA(const int e, const int k, const int j, const int i, Real &ls) {
    Real s = 0.0;
    for (int c = 0; c < 5; ++c) { const Real v = z_lvl(e, c, k, j, i); s += v * v; }
    ls += s;
  }, Kokkos::Sum<Real>(z0_n2));
  if (z0_n2 > 0.0) {
    ApplyJvp(dom, lvl, st, U_val, z_lvl, v_frame_arr, ah_bc, c_pen, parts, w_cur);
    Kokkos::parallel_for("xcts_sm_res0",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
    KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
      for (int c = 0; c < 5; ++c) { r_cur(e, c, k, j, i) = r_lvl(e, c, k, j, i) - w_cur(e, c, k, j, i); }
    });
  } else {
    Kokkos::deep_copy(r_cur, r_lvl);
  }
  Kokkos::fence();

  for (int sw = 0; sw < n_sweeps; ++sw) {
    // Launch 1 team per subdomain e to execute preconditioned subdomain GMRES(msub)
    using TeamPol = Kokkos::TeamPolicy<DevExeSpace>;
    using Member  = TeamPol::member_type;
    // Scratch shared memory holds tiny Arnoldi scalars (<= 2 KB)
    const int n3 = N * N * N;
#ifdef KOKKOS_ENABLE_CUDA
    const int team_sz = 128;
#else
    const int team_sz = 1;
#endif
    Kokkos::parallel_for("xcts_team_ras_gmres", TeamPol(ne, team_sz),
    KOKKOS_LAMBDA(const Member &tm) {
      const int e = tm.league_rank();
      const int nn = sub_nn(e);
      const Real vfr[3] = {vf0, vf1, vf2};
      const bool has_outer = (faces_d(6 * e + 5).bc_type == kFaceOuterDirichlet);

      // Helper: apply exact restricted subdomain JVP(sub_in -> sub_out) inside team e!
      auto team_sub_jvp = [&](const DvceArray4D<Real> &src4, const int k_slot,
                              const DvceArray3D<Real> &dst3) {
        // Zero dst3
        Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, nn), [&](const int s) {
          for (int c = 0; c < 5; ++c) { dst3(e, s, c) = 0.0; }
        });
        tm.team_barrier();

        // Center element e (full volume)
        Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, n3), [&](const int nid) {
          const int k = nid / (N * N), j = (nid / N) % N, i = nid % N;
          if (k == N - 1 && has_outer) {
            const Real sc = OuterDirichletScale(r, fg, e, j, i);
            for (int c = 0; c < 5; ++c) { dst3(e, nid, c) = sc * src4(e, k_slot, nid, c); }
            return;
          }
          // Compute gradient of z_in inside element e at (k,j,i) and volume source contribution
          Dual1 u[5], dv[5][3];
          for (int c = 0; c < 5; ++c) {
            u[c] = Dual1(U_val(e, c, k, j, i), src4(e, k_slot, nid, c));
            Real g0v=0, g1v=0, g2v=0, g0d=0, g1d=0, g2d=0;
            for (int q = 0; q < N; ++q) {
              g0v += r.D[i][q] * U_val(e, c, k, j, q);
              g1v += r.D[j][q] * U_val(e, c, k, q, i);
              g2v += r.D[k][q] * U_val(e, c, q, j, i);
              g0d += r.D[i][q] * src4(e, k_slot, (k*N+j)*N + q, c);
              g1d += r.D[j][q] * src4(e, k_slot, (k*N+q)*N + i, c);
              g2d += r.D[k][q] * src4(e, k_slot, (q*N+j)*N + i, c);
            }
            for (int a = 0; a < 3; ++a) {
              dv[c][a] = Dual1(vg(e,k,j,i,3+a)*g0v + vg(e,k,j,i,6+a)*g1v + vg(e,k,j,i,9+a)*g2v,
                               vg(e,k,j,i,3+a)*g0d + vg(e,k,j,i,6+a)*g1d + vg(e,k,j,i,9+a)*g2d);
            }
          }
          Dual1 F[5][3], Au[6], A2, psi, Phi, bc[3], S[5];
          const Real mt_l[5] = {fmt(e,k,j,i,0), fmt(e,k,j,i,1), fmt(e,k,j,i,2), fmt(e,k,j,i,3), fmt(e,k,j,i,4)};
          EvalXctsFluxAndAbar<Dual1>(vbg(e,k,j,i), u, dv, F, Au, A2, psi, Phi, bc);
          EvalXctsSource<Dual1>(vbg(e,k,j,i), vg(e,k,j,i,0), vg(e,k,j,i,1), vg(e,k,j,i,2),
                                mt_l, use_var, parts.p, parts.n, psi, Phi, bc, Au, A2, vfr, S);
          const Real wijk = r.w[i] * r.w[j] * r.w[k] * vg(e, k, j, i, 12);
          for (int c = 0; c < 5; ++c) {
            XCTS_TEAM_ADD(dst3(e, nid, c), wijk * S[c].d);
            for (int ax = 0; ax < 3; ++ax) {
              const Real t_ax = vg(e,k,j,i,3+ax*3+0)*F[c][0].d
                              + vg(e,k,j,i,3+ax*3+1)*F[c][1].d
                              + vg(e,k,j,i,3+ax*3+2)*F[c][2].d;
              const int p_self = (ax == 0) ? i : ((ax == 1) ? j : k);
              for (int p = 0; p < N; ++p) {
                const int kr = (ax == 2) ? p : k, jr = (ax == 1) ? p : j, ir = (ax == 0) ? p : i;
                if (kr == N - 1 && has_outer) continue;
                XCTS_TEAM_ADD(dst3(e, (kr*N+jr)*N+ir, c), wijk * r.D[p_self][p] * t_ax);
              }
            }
          }
        });

        // All 6 faces of element e
        for (int f = 0; f < 6; ++f) {
          const FaceSpec fs = faces_d(6 * e + f);
          if (fs.bc_type == kFaceOuterDirichlet) continue;
          const int dp1 = f / 2;
          const int N2 = N * N;
          Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, N2), [&](const int fnode) {
            const int iv = fnode / N, iu = fnode % N;
            int k1, j1, i1;
            Index3To1D(N, f, 0, iv, iu, k1, j1, i1);
            const int nid1 = (k1 * N + j1) * N + i1;
            if (k1 == N - 1 && has_outer) return;

            const Real n1[3] = {fg(e, f, iv, iu, 3), fg(e, f, iv, iu, 4), fg(e, f, iv, iu, 5)};
            const Real wt_surf = r.w[iu] * r.w[iv] * fg(e, f, iv, iu, 6);
            const Real hp1 = fmax(fg(e, f, iv, iu, 7), 1.0e-12);

            Dual1 F1[5][3], u1[5], dv1[5][3], Au1[6], A2_1, psi1, Phi1, bc1[3];
            for (int c = 0; c < 5; ++c) {
              u1[c] = Dual1(U_val(e, c, k1, j1, i1), src4(e, k_slot, nid1, c));
              Real g0v=0,g1v=0,g2v=0, g0d=0,g1d=0,g2d=0;
              for (int q=0; q<N; ++q) {
                g0v += r.D[i1][q] * U_val(e,c,k1,j1,q);
                g1v += r.D[j1][q] * U_val(e,c,k1,q,i1);
                g2v += r.D[k1][q] * U_val(e,c,q,j1,i1);
                g0d += r.D[i1][q] * src4(e, k_slot, (k1*N+j1)*N + q, c);
                g1d += r.D[j1][q] * src4(e, k_slot, (k1*N+q)*N + i1, c);
                g2d += r.D[k1][q] * src4(e, k_slot, (q*N+j1)*N + i1, c);
              }
              for (int a=0; a<3; ++a) {
                dv1[c][a] = Dual1(vg(e,k1,j1,i1,3+a)*g0v + vg(e,k1,j1,i1,6+a)*g1v + vg(e,k1,j1,i1,9+a)*g2v,
                                  vg(e,k1,j1,i1,3+a)*g0d + vg(e,k1,j1,i1,6+a)*g1d + vg(e,k1,j1,i1,9+a)*g2d);
              }
            }
            EvalXctsFluxAndAbar<Dual1>(vbg(e,k1,j1,i1), u1, dv1, F1, Au1, A2_1, psi1, Phi1, bc1);
            Dual1 F1n[5];
            for (int c = 0; c < 5; ++c) { F1n[c] = n1[0]*F1[c][0] + n1[1]*F1[c][1] + n1[2]*F1[c][2]; }

            if (fs.bc_type == kFaceInterior) {
              const int e2 = fs.nbr_elem, f2 = fs.nbr_face;
              const int ju = fs.flip_u ? (N - 1 - (fs.swap_uv ? iv : iu)) : (fs.swap_uv ? iv : iu);
              const int jv = fs.flip_v ? (N - 1 - (fs.swap_uv ? iu : iv)) : (fs.swap_uv ? iu : iv);
              int k2, j2, i2;
              Index3To1D(N, f2, 0, jv, ju, k2, j2, i2);
              const Real hp2 = fmax(fg(e2, f2, jv, ju, 7), 1.0e-12);
              const Real sf = sigma_fac / fmin(hp1, hp2);

              Dual1 u2[5], psi2, Phi2, duj[5], F2n[5];
              int s2 = -1;
              if (delta > 0) {
                const int nid2 = (k2 * N + j2) * N + i2;
                s2 = sub_lkp(e, 1 + f, nid2, 0);
                Dual1 F2[5][3], dv2[5][3], Au2[6], A2_2, bc2[3];
                for (int c = 0; c < 5; ++c) {
                  u2[c] = Dual1(U_val(e2, c, k2, j2, i2), (s2 >= 0) ? src4(e, k_slot, s2, c) : 0.0);
                  Real g0v=0,g1v=0,g2v=0, g0d=0,g1d=0,g2d=0;
                  for (int q=0; q<N; ++q) {
                    g0v += r.D[i2][q] * U_val(e2,c,k2,j2,q);
                    g1v += r.D[j2][q] * U_val(e2,c,k2,q,i2);
                    g2v += r.D[k2][q] * U_val(e2,c,q,j2,i2);
                    const int s_i = sub_lkp(e, 1 + f, (k2*N+j2)*N + q, 0);
                    const int s_j = sub_lkp(e, 1 + f, (k2*N+q)*N + i2, 0);
                    const int s_k = sub_lkp(e, 1 + f, (q*N+j2)*N + i2, 0);
                    if (s_i >= 0) g0d += r.D[i2][q] * src4(e, k_slot, s_i, c);
                    if (s_j >= 0) g1d += r.D[j2][q] * src4(e, k_slot, s_j, c);
                    if (s_k >= 0) g2d += r.D[k2][q] * src4(e, k_slot, s_k, c);
                  }
                  for (int a=0; a<3; ++a) {
                    dv2[c][a] = Dual1(vg(e2,k2,j2,i2,3+a)*g0v + vg(e2,k2,j2,i2,6+a)*g1v + vg(e2,k2,j2,i2,9+a)*g2v,
                                      vg(e2,k2,j2,i2,3+a)*g0d + vg(e2,k2,j2,i2,6+a)*g1d + vg(e2,k2,j2,i2,9+a)*g2d);
                  }
                }
                EvalXctsFluxAndAbar<Dual1>(vbg(e2,k2,j2,i2), u2, dv2, F2, Au2, A2_2, psi2, Phi2, bc2);
                for (int c = 0; c < 5; ++c) {
                  F2n[c] = n1[0]*F2[c][0] + n1[1]*F2[c][1] + n1[2]*F2[c][2];
                }
              } else {
                for (int c = 0; c < 5; ++c) {
                  u2[c] = Dual1(U_val(e2, c, k2, j2, i2), 0.0);
                  F2n[c] = Dual1(0.0, 0.0);
                }
                psi2 = Dual1(fmax(1.0 + U_val(e2, 0, k2, j2, i2), 1.0e-4), 0.0);
                Phi2 = Dual1(fmax(vbg(e2, k2, j2, i2).alp + U_val(e2, 1, k2, j2, i2), 1.0e-4), 0.0);
              }
              for (int c = 0; c < 5; ++c) { duj[c] = u1[c] - u2[c]; }
              const Dual1 psi_m = 0.5 * (psi1 + psi2), Phi_m = 0.5 * (Phi1 + Phi2);
              Dual1 qp[5][3], pn[5];
              EvalSipAdjointAndPenalty<Dual1>(vbg(e, k1, j1, i1), n1, psi_m, Phi_m, duj, qp, pn);
              const bool nbr_outer = (faces_d(6 * e2 + 5).bc_type == kFaceOuterDirichlet);

              for (int c = 0; c < 5; ++c) {
                const Real fdir1 = wt_surf * (-0.5*(F1n[c].d + F2n[c].d) + sf * pn[c].d);
                XCTS_TEAM_ADD(dst3(e, nid1, c), fdir1);
                if (delta > 0 && s2 >= 0 && !(nbr_outer && k2 == N - 1)) {
                  XCTS_TEAM_ADD(dst3(e, s2, c), -fdir1);
                }
                // Scatter adjoint in e1 (never overwrite outer Dirichlet plane kr == N - 1)
                Real qref1[3] = {0,0,0};
                for (int ax = 0; ax < 3; ++ax) {
                  for (int cc = 0; cc < 3; ++cc) qref1[ax] += fg(e, f, iv, iu, 8+ax*3+cc) * qp[c][cc].d;
                  qref1[ax] *= (-0.5 * wt_surf);
                }
                const int fidx1 = (f % 2 == 0) ? 0 : (N - 1);
                for (int p = 0; p < N; ++p) {
                  if (dp1 == 0) {
                    XCTS_TEAM_ADD(dst3(e, (k1*N+p)*N+fidx1, c), r.D[j1][p]*qref1[1]);
                    if (!(has_outer && p == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (p*N+j1)*N+fidx1, c), r.D[k1][p]*qref1[2]);
                    }
                    XCTS_TEAM_ADD(dst3(e, (k1*N+j1)*N+p, c),     r.D[fidx1][p]*qref1[0]);
                  } else if (dp1 == 1) {
                    XCTS_TEAM_ADD(dst3(e, (k1*N+fidx1)*N+p, c), r.D[i1][p]*qref1[0]);
                    if (!(has_outer && p == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (p*N+fidx1)*N+i1, c), r.D[k1][p]*qref1[2]);
                    }
                    XCTS_TEAM_ADD(dst3(e, (k1*N+p)*N+i1, c),     r.D[fidx1][p]*qref1[1]);
                  } else {
                    if (!(has_outer && fidx1 == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (fidx1*N+j1)*N+p, c), r.D[i1][p]*qref1[0]);
                      XCTS_TEAM_ADD(dst3(e, (fidx1*N+p)*N+i1, c), r.D[j1][p]*qref1[1]);
                    }
                    if (!(has_outer && p == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (p*N+j1)*N+i1, c),     r.D[fidx1][p]*qref1[2]);
                    }
                  }
                }
                // Scatter adjoint in e2 overlap layers when delta > 0
                if (delta > 0) {
                  Real qref2[3] = {0,0,0};
                  for (int ax = 0; ax < 3; ++ax) {
                    for (int cc = 0; cc < 3; ++cc) qref2[ax] += fg(e2, f2, jv, ju, 8+ax*3+cc) * qp[c][cc].d;
                    qref2[ax] *= (-0.5 * wt_surf);
                  }
                  const int dp2 = f2 / 2, fidx2 = (f2 % 2 == 0) ? 0 : (N - 1);
                  for (int p = 0; p < N; ++p) {
                    int sr_a = -1, sr_b = -1, sr_c = -1;
                    if (dp2 == 0) {
                      if (!(nbr_outer && k2 == N - 1)) sr_a = sub_lkp(e, 1+f, (k2*N+p)*N+fidx2, 0);
                      if (!(nbr_outer && p == N - 1))  sr_b = sub_lkp(e, 1+f, (p*N+j2)*N+fidx2, 0);
                      if (!(nbr_outer && k2 == N - 1)) sr_c = sub_lkp(e, 1+f, (k2*N+j2)*N+p,     0);
                      if (sr_a >= 0) XCTS_TEAM_ADD(dst3(e, sr_a, c), r.D[j2][p]*qref2[1]);
                      if (sr_b >= 0) XCTS_TEAM_ADD(dst3(e, sr_b, c), r.D[k2][p]*qref2[2]);
                      if (sr_c >= 0) XCTS_TEAM_ADD(dst3(e, sr_c, c), r.D[fidx2][p]*qref2[0]);
                    } else if (dp2 == 1) {
                      if (!(nbr_outer && k2 == N - 1)) sr_a = sub_lkp(e, 1+f, (k2*N+fidx2)*N+p, 0);
                      if (!(nbr_outer && p == N - 1))  sr_b = sub_lkp(e, 1+f, (p*N+fidx2)*N+i2, 0);
                      if (!(nbr_outer && k2 == N - 1)) sr_c = sub_lkp(e, 1+f, (k2*N+p)*N+i2,     0);
                      if (sr_a >= 0) XCTS_TEAM_ADD(dst3(e, sr_a, c), r.D[i2][p]*qref2[0]);
                      if (sr_b >= 0) XCTS_TEAM_ADD(dst3(e, sr_b, c), r.D[k2][p]*qref2[2]);
                      if (sr_c >= 0) XCTS_TEAM_ADD(dst3(e, sr_c, c), r.D[fidx2][p]*qref2[1]);
                    } else {
                      if (!(nbr_outer && fidx2 == N - 1)) {
                        sr_a = sub_lkp(e, 1+f, (fidx2*N+j2)*N+p, 0);
                        sr_b = sub_lkp(e, 1+f, (fidx2*N+p)*N+i2, 0);
                      }
                      if (!(nbr_outer && p == N - 1)) sr_c = sub_lkp(e, 1+f, (p*N+j2)*N+i2, 0);
                      if (sr_a >= 0) XCTS_TEAM_ADD(dst3(e, sr_a, c), r.D[i2][p]*qref2[0]);
                      if (sr_b >= 0) XCTS_TEAM_ADD(dst3(e, sr_b, c), r.D[j2][p]*qref2[1]);
                      if (sr_c >= 0) XCTS_TEAM_ADD(dst3(e, sr_c, c), r.D[fidx2][p]*qref2[2]);
                    }
                  }
                }
              }
            } else if (fs.bc_type == kFaceHorizon) {
              Dual1 rob_psi, gD[4], th_d;
              EvalHorizonBC<Dual1>(vbg(e,k1,j1,i1), hbg(e,f,iv,iu), ah_bc, psi1, Phi1, bc1,
                                   Au1, u1, vfr, rob_psi, gD, th_d);
              XCTS_TEAM_ADD(dst3(e, nid1, 0), wt_surf * rob_psi.d);
              Dual1 dub[5], qp[5][3], pn[5];
              dub[0] = Dual1(0.0, 0.0);
              for (int q=0; q<4; ++q) dub[1+q] = u1[1+q] - gD[q];
              EvalSipAdjointAndPenalty<Dual1>(vbg(e,k1,j1,i1), n1, psi1, Phi1, dub, qp, pn);
              const Real sb = (2.0 * sigma_fac) / hp1;
              const int fidx1 = (f % 2 == 0) ? 0 : (N - 1);
              for (int c = 1; c < 5; ++c) {
                XCTS_TEAM_ADD(dst3(e, nid1, c), wt_surf * (-F1n[c].d + sb * pn[c].d));
                Real qref[3] = {0,0,0};
                for (int ax=0; ax<3; ++ax) {
                  for (int cc=0; cc<3; ++cc) qref[ax] += fg(e, f, iv, iu, 8+ax*3+cc) * qp[c][cc].d;
                  qref[ax] *= (-wt_surf);
                }
                for (int p=0; p<N; ++p) {
                  if (dp1 == 0) {
                    XCTS_TEAM_ADD(dst3(e, (k1*N+p)*N+fidx1, c), r.D[j1][p]*qref[1]);
                    if (!(has_outer && p == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (p*N+j1)*N+fidx1, c), r.D[k1][p]*qref[2]);
                    }
                    XCTS_TEAM_ADD(dst3(e, (k1*N+j1)*N+p, c),     r.D[fidx1][p]*qref[0]);
                  } else if (dp1 == 1) {
                    XCTS_TEAM_ADD(dst3(e, (k1*N+fidx1)*N+p, c), r.D[i1][p]*qref[0]);
                    if (!(has_outer && p == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (p*N+fidx1)*N+i1, c), r.D[k1][p]*qref[2]);
                    }
                    XCTS_TEAM_ADD(dst3(e, (k1*N+p)*N+i1, c),     r.D[fidx1][p]*qref[1]);
                  } else {
                    if (!(has_outer && fidx1 == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (fidx1*N+j1)*N+p, c), r.D[i1][p]*qref[0]);
                      XCTS_TEAM_ADD(dst3(e, (fidx1*N+p)*N+i1, c), r.D[j1][p]*qref[1]);
                    }
                    if (!(has_outer && p == N - 1)) {
                      XCTS_TEAM_ADD(dst3(e, (p*N+j1)*N+i1, c),     r.D[fidx1][p]*qref[2]);
                    }
                  }
                }
              }
            }
          });
        }

        // Volume contributions from overlap neighbor layers (slots 1..6) inside element e2!
        if (delta > 0) {
          for (int f = 0; f < 6; ++f) {
            const FaceSpec fs = faces_d(6 * e + f);
            if (fs.bc_type != kFaceInterior) continue;
            const int e2 = fs.nbr_elem, f2 = fs.nbr_face;
            const int n_lay = delta * N * N;
            Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, n_lay), [&](const int ln) {
              const int lay = ln / (N * N), f2r = ln % (N * N);
              const int iv = f2r / N, iu = f2r % N;
              int k2, j2, i2;
              Index3To1D(N, f2, lay, iv, iu, k2, j2, i2);
              const int nid2 = (k2 * N + j2) * N + i2;
              const int sr2 = sub_lkp(e, 1 + f, nid2, 0);
              if (sr2 < 0) return;
              if (k2 == N - 1 && faces_d(6 * e2 + 5).bc_type == kFaceOuterDirichlet) {
                const Real sc = OuterDirichletScale(r, fg, e2, j2, i2);
                for (int c = 0; c < 5; ++c) { dst3(e, sr2, c) = sc * src4(e, k_slot, sr2, c); }
                return;
              }
              Dual1 u2[5], dv2[5][3], F2[5][3], Au2[6], A2_2, psi2, Phi2, bc2[3], S2[5];
              for (int c = 0; c < 5; ++c) {
                u2[c] = Dual1(U_val(e2, c, k2, j2, i2), src4(e, k_slot, sr2, c));
                Real g0v=0,g1v=0,g2v=0, g0d=0,g1d=0,g2d=0;
                for (int q=0; q<N; ++q) {
                  g0v += r.D[i2][q] * U_val(e2,c,k2,j2,q);
                  g1v += r.D[j2][q] * U_val(e2,c,k2,q,i2);
                  g2v += r.D[k2][q] * U_val(e2,c,q,j2,i2);
                  const int s_i = sub_lkp(e, 1 + f, (k2*N+j2)*N + q, 0);
                  const int s_j = sub_lkp(e, 1 + f, (k2*N+q)*N + i2, 0);
                  const int s_k = sub_lkp(e, 1 + f, (q*N+j2)*N + i2, 0);
                  if (s_i >= 0) g0d += r.D[i2][q] * src4(e, k_slot, s_i, c);
                  if (s_j >= 0) g1d += r.D[j2][q] * src4(e, k_slot, s_j, c);
                  if (s_k >= 0) g2d += r.D[k2][q] * src4(e, k_slot, s_k, c);
                }
                for (int a=0; a<3; ++a) {
                  dv2[c][a] = Dual1(vg(e2,k2,j2,i2,3+a)*g0v + vg(e2,k2,j2,i2,6+a)*g1v + vg(e2,k2,j2,i2,9+a)*g2v,
                                    vg(e2,k2,j2,i2,3+a)*g0d + vg(e2,k2,j2,i2,6+a)*g1d + vg(e2,k2,j2,i2,9+a)*g2d);
                }
              }
              const Real mt_l[5] = {fmt(e2,k2,j2,i2,0), fmt(e2,k2,j2,i2,1), fmt(e2,k2,j2,i2,2),
                                    fmt(e2,k2,j2,i2,3), fmt(e2,k2,j2,i2,4)};
              EvalXctsFluxAndAbar<Dual1>(vbg(e2,k2,j2,i2), u2, dv2, F2, Au2, A2_2, psi2, Phi2, bc2);
              EvalXctsSource<Dual1>(vbg(e2,k2,j2,i2), vg(e2,k2,j2,i2,0), vg(e2,k2,j2,i2,1), vg(e2,k2,j2,i2,2),
                                    mt_l, use_var, parts.p, parts.n, psi2, Phi2, bc2, Au2, A2_2, vfr, S2);
              const Real wijk = r.w[i2] * r.w[j2] * r.w[k2] * vg(e2, k2, j2, i2, 12);
              for (int c = 0; c < 5; ++c) {
                XCTS_TEAM_ADD(dst3(e, sr2, c), wijk * S2[c].d);
                for (int ax = 0; ax < 3; ++ax) {
                  const Real t_ax = vg(e2,k2,j2,i2,3+ax*3+0)*F2[c][0].d
                                  + vg(e2,k2,j2,i2,3+ax*3+1)*F2[c][1].d
                                  + vg(e2,k2,j2,i2,3+ax*3+2)*F2[c][2].d;
                  const int p_self = (ax == 0) ? i2 : ((ax == 1) ? j2 : k2);
                  for (int p = 0; p < N; ++p) {
                    const int kr = (ax == 2) ? p : k2, jr = (ax == 1) ? p : j2, ir = (ax == 0) ? p : i2;
                    const int sr_p = sub_lkp(e, 1 + f, (kr*N+jr)*N + ir, 0);
                    if (sr_p < 0) continue;
                    if (kr == N - 1 && faces_d(6 * e2 + 5).bc_type == kFaceOuterDirichlet) continue;
                    XCTS_TEAM_ADD(dst3(e, sr_p, c), wijk * r.D[p_self][p] * t_ax);
                  }
                }
              }
            });
          }
        }
        tm.team_barrier();
      };

      // Gather subdomain RHS subB(e, s, c) and clear subX
      Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, nn), [&](const int s) {
        const int tag = sub_n(e, s);
        const int slot = tag >> 15, nid = tag & 0x7FFF;
        const int el = (slot == 0) ? e : faces_d(6 * e + (slot - 1)).nbr_elem;
        const int k = nid / (N * N), j = (nid / N) % N, i = nid % N;
        for (int c = 0; c < 5; ++c) {
          subB(e, s, c) = r_cur(el, c, k, j, i);
          subX(e, s, c) = 0.0;
        }
      });
      tm.team_barrier();

      Real b2 = 0.0;
      Kokkos::parallel_reduce(Kokkos::TeamThreadRange(tm, nn), [&](const int s, Real &ls) {
        Real d = 0.0;
        for (int c = 0; c < 5; ++c) d += subB(e, s, c) * subB(e, s, c);
        ls += d;
      }, b2);
      const Real beta0 = sqrt(fmax(b2, 0.0));
      if (beta0 > 1.0e-30) {
        const Real ib0 = 1.0 / beta0;
        Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, nn), [&](const int s) {
          for (int c = 0; c < 5; ++c) subV(e, 0, s, c) = ib0 * subB(e, s, c);
        });
        tm.team_barrier();

        Real H[11 * 10];
        for (int q = 0; q < (msub + 1) * msub; ++q) H[q] = 0.0;
        Real csg[10], sng[10], gv[11];
        for (int q = 0; q <= msub; ++q) gv[q] = 0.0;
        gv[0] = beta0;

        int kd = 0;
        for (int k_gm = 0; k_gm < msub; ++k_gm) {
          // Right precondition subV[k_gm] with exact 5x5 nodal block-diagonal inverse -> subZ[k_gm]
          Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, nn), [&](const int s) {
            const int tag = sub_n(e, s);
            const int slot = tag >> 15, nid = tag & 0x7FFF;
            const int el = (slot == 0) ? e : faces_d(6 * e + (slot - 1)).nbr_elem;
            const int k = nid / (N * N), j = (nid / N) % N, i = nid % N;
            for (int a = 0; a < 5; ++a) {
              Real acc = 0.0;
              for (int b = 0; b < 5; ++b) acc += bdi(el, k, j, i, a * 5 + b) * subV(e, k_gm, s, b);
              subZ(e, k_gm, s, a) = acc;
            }
          });
          tm.team_barrier();

          team_sub_jvp(subZ, k_gm, subW);

          for (int ig = 0; ig <= k_gm; ++ig) {
            Real hij = 0.0;
            Kokkos::parallel_reduce(Kokkos::TeamThreadRange(tm, nn), [&](const int s, Real &ls) {
              Real d = 0.0;
              for (int c = 0; c < 5; ++c) d += subW(e, s, c) * subV(e, ig, s, c);
              ls += d;
            }, hij);
            H[ig * msub + k_gm] = hij;
            Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, nn), [&](const int s) {
              for (int c = 0; c < 5; ++c) subW(e, s, c) -= hij * subV(e, ig, s, c);
            });
            tm.team_barrier();
          }
          Real hn2 = 0.0;
          Kokkos::parallel_reduce(Kokkos::TeamThreadRange(tm, nn), [&](const int s, Real &ls) {
            Real d = 0.0;
            for (int c = 0; c < 5; ++c) d += subW(e, s, c) * subW(e, s, c);
            ls += d;
          }, hn2);
          const Real hnext = sqrt(fmax(hn2, 0.0));
          H[(k_gm + 1) * msub + k_gm] = hnext;
          if (hnext > 1.0e-30) {
            const Real ihn = 1.0 / hnext;
            Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, nn), [&](const int s) {
              for (int c = 0; c < 5; ++c) subV(e, k_gm + 1, s, c) = ihn * subW(e, s, c);
            });
            tm.team_barrier();
          }
          for (int ig = 0; ig < k_gm; ++ig) {
            const Real t = csg[ig]*H[ig*msub+k_gm] + sng[ig]*H[(ig+1)*msub+k_gm];
            H[(ig+1)*msub+k_gm] = -sng[ig]*H[ig*msub+k_gm] + csg[ig]*H[(ig+1)*msub+k_gm];
            H[ig*msub+k_gm] = t;
          }
          const Real hkk = H[k_gm*msub+k_gm], hkp = H[(k_gm+1)*msub+k_gm];
          const Real den = sqrt(hkk*hkk + hkp*hkp);
          csg[k_gm] = (den > 1.0e-30) ? (hkk / den) : 1.0;
          sng[k_gm] = (den > 1.0e-30) ? (hkp / den) : 0.0;
          H[k_gm*msub+k_gm] = csg[k_gm]*hkk + sng[k_gm]*hkp;
          H[(k_gm+1)*msub+k_gm] = 0.0;
          gv[k_gm + 1] = -sng[k_gm] * gv[k_gm];
          gv[k_gm]     =  csg[k_gm] * gv[k_gm];
          kd = k_gm + 1;
          if (fabs(gv[k_gm + 1]) <= 0.1 * beta0 || hnext <= 1.0e-30) break;
        }
        Real yg[10];
        for (int ig = kd - 1; ig >= 0; --ig) {
          Real rs = gv[ig];
          for (int jg = ig + 1; jg < kd; ++jg) rs -= H[ig*msub+jg] * yg[jg];
          yg[ig] = (fabs(H[ig*msub+ig]) > 1.0e-30) ? (rs / H[ig*msub+ig]) : 0.0;
        }
        Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, n3), [&](const int nid) {
          const int k = nid / (N * N), j = (nid / N) % N, i = nid % N;
          for (int c = 0; c < 5; ++c) {
            Real dz = 0.0;
            for (int jg = 0; jg < kd; ++jg) dz += yg[jg] * subZ(e, jg, nid, c);
            dz_sw(e, c, k, j, i) = dz;
          }
        });
      } else {
        Kokkos::parallel_for(Kokkos::TeamThreadRange(tm, n3), [&](const int nid) {
          const int k = nid / (N * N), j = (nid / N) % N, i = nid % N;
          for (int c = 0; c < 5; ++c) { dz_sw(e, c, k, j, i) = 0.0; }
        });
      }
    });
    Kokkos::fence();

    // Exact preconditioned minimum-residual (MR) global step using exact 5x5 nodal block-diag bdi
    ApplyJvp(dom, lvl, st, U_val, dz_sw, v_frame_arr, ah_bc, c_pen, parts, w_cur);
    Real num = 0.0, den = 0.0;
    Kokkos::parallel_reduce("xcts_sm_mr",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
    KOKKOS_LAMBDA(const int e, const int k, const int j, const int i, Real &lnum, Real &lden) {
      Real a = 0.0, b = 0.0;
      for (int r_i = 0; r_i < 5; ++r_i) {
        Real dr = 0.0, dw = 0.0;
        for (int c_i = 0; c_i < 5; ++c_i) {
          const Real bi = bdi(e, k, j, i, r_i * 5 + c_i);
          dr += bi * r_cur(e, c_i, k, j, i);
          dw += bi * w_cur(e, c_i, k, j, i);
        }
        a += dr * dw;
        b += dw * dw;
      }
      lnum += a;
      lden += b;
    }, Kokkos::Sum<Real>(num), Kokkos::Sum<Real>(den));
    const Real alpha_sw = (den > 1.0e-30) ? std::max(0.0, std::min(1.5, num / den)) : 0.0;
    if (alpha_sw > 0.0) {
      Kokkos::parallel_for("xcts_sm_upd",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
      KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
        for (int c = 0; c < 5; ++c) {
          z_lvl(e, c, k, j, i) += alpha_sw * dz_sw(e, c, k, j, i);
          r_cur(e, c, k, j, i) -= alpha_sw * w_cur(e, c, k, j, i);
        }
      });
      Kokkos::fence();
    }
  }
}

//----------------------------------------------------------------------------------------
//! \brief Exact 1D tensor-product p-Multigrid restriction R = P^T & prolongation P.

void RestrictWeakRes(const int ne, const Spec1DRules &r_f, const int N_c,
                     const DvceArray5D<Real> &rf_in, DvceArray5D<Real> &rc_out,
                     const DvceArray1D<FaceSpec> &faces_d) {
  const int N_f = r_f.N;
  DvceArray5D<Real> t1("xcts_rt1", ne, 5, N_f, N_f, N_c);
  DvceArray5D<Real> t2("xcts_rt2", ne, 5, N_f, N_c, N_c);

  Kokkos::parallel_for("xcts_p_rest1",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_f, N_f, N_c}),
  KOKKOS_LAMBDA(const int e, const int kf, const int jf, const int ic) {
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < N_f; ++q) s += r_f.P_prev[q][ic] * rf_in(e, c, kf, jf, q);
      t1(e, c, kf, jf, ic) = s;
    }
  });
  Kokkos::parallel_for("xcts_p_rest2",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_f, N_c, N_c}),
  KOKKOS_LAMBDA(const int e, const int kf, const int jc, const int ic) {
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < N_f; ++q) s += r_f.P_prev[q][jc] * t1(e, c, kf, q, ic);
      t2(e, c, kf, jc, ic) = s;
    }
  });
  Kokkos::parallel_for("xcts_p_rest3",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_c, N_c, N_c}),
  KOKKOS_LAMBDA(const int e, const int kc, const int jc, const int ic) {
    // Homogeneous zero residual on kFaceOuterDirichlet (outer BC already eliminated exactly on fine!)
    if (kc == N_c - 1 && faces_d(6 * e + 5).bc_type == kFaceOuterDirichlet) {
      for (int c = 0; c < 5; ++c) rc_out(e, c, kc, jc, ic) = 0.0;
      return;
    }
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < N_f; ++q) s += r_f.P_prev[q][kc] * t2(e, c, q, jc, ic);
      rc_out(e, c, kc, jc, ic) = s;
    }
  });
  Kokkos::fence();
}

void ProlongateAdd(const int ne, const Spec1DRules &r_f, const int N_c,
                   const DvceArray5D<Real> &zc_in, DvceArray5D<Real> &zf_acc,
                   const DvceArray1D<FaceSpec> &faces_d) {
  const int N_f = r_f.N;
  DvceArray5D<Real> t1("xcts_pt1", ne, 5, N_c, N_c, N_f);
  DvceArray5D<Real> t2("xcts_pt2", ne, 5, N_c, N_f, N_f);

  Kokkos::parallel_for("xcts_p_prol1",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_c, N_c, N_f}),
  KOKKOS_LAMBDA(const int e, const int kc, const int jc, const int i_f) {
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < N_c; ++q) s += r_f.P_prev[i_f][q] * zc_in(e, c, kc, jc, q);
      t1(e, c, kc, jc, i_f) = s;
    }
  });
  Kokkos::parallel_for("xcts_p_prol2",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_c, N_f, N_f}),
  KOKKOS_LAMBDA(const int e, const int kc, const int jf, const int i_f) {
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < N_c; ++q) s += r_f.P_prev[jf][q] * t1(e, c, kc, q, i_f);
      t2(e, c, kc, jf, i_f) = s;
    }
  });
  Kokkos::parallel_for("xcts_p_prol3",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_f, N_f, N_f}),
  KOKKOS_LAMBDA(const int e, const int kf, const int jf, const int i_f) {
    if (kf == N_f - 1 && faces_d(6 * e + 5).bc_type == kFaceOuterDirichlet) return;
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < N_c; ++q) s += r_f.P_prev[kf][q] * t2(e, c, q, jf, i_f);
      zf_acc(e, c, kf, jf, i_f) += s;
    }
  });
  Kokkos::fence();
}

void RestrictState(const int ne, const SpecLevelGeom &lg_c, const SpecLevelGeom &lg_f,
                   const DvceArray5D<Real> &Uf_in, DvceArray5D<Real> &Uc_out) {
  const int Nc = lg_c.N, Nf = lg_f.N;
  Real Rcf[kSpecMaxN][kSpecMaxN];
  BuildInterp1D(Nf, lg_f.xi, lg_f.bary, Nc, lg_c.xi, Rcf);
  Spec1DRules rm{};
  for (int i = 0; i < Nc; ++i) {
    for (int j = 0; j < Nf; ++j) rm.D[i][j] = Rcf[i][j]; // pack Rcf into D slot
  }
  DvceArray5D<Real> t1("xcts_st1", ne, 5, Nf, Nf, Nc);
  DvceArray5D<Real> t2("xcts_st2", ne, 5, Nf, Nc, Nc);
  Kokkos::parallel_for("xcts_srest1",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nf, Nf, Nc}),
  KOKKOS_LAMBDA(const int e, const int kf, const int jf, const int ic) {
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < Nf; ++q) s += rm.D[ic][q] * Uf_in(e, c, kf, jf, q);
      t1(e, c, kf, jf, ic) = s;
    }
  });
  Kokkos::parallel_for("xcts_srest2",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nf, Nc, Nc}),
  KOKKOS_LAMBDA(const int e, const int kf, const int jc, const int ic) {
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < Nf; ++q) s += rm.D[jc][q] * t1(e, c, kf, q, ic);
      t2(e, c, kf, jc, ic) = s;
    }
  });
  Kokkos::parallel_for("xcts_srest3",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nc, Nc, Nc}),
  KOKKOS_LAMBDA(const int e, const int kc, const int jc, const int ic) {
    for (int c = 0; c < 5; ++c) {
      Real s = 0.0;
      for (int q = 0; q < Nf; ++q) s += rm.D[kc][q] * t2(e, c, q, jc, ic);
      Uc_out(e, c, kc, jc, ic) = s;
    }
  });
  Kokkos::fence();
}

//----------------------------------------------------------------------------------------
//! \brief Spectral Diagnostics: strong pointwise PDE/Constraint H, M, Horizon M_Ch & chi,
//!        Asymptotic Surface M_ADM, M_Komar, P_ADM, J_ADM.

struct SpecDiagResult {
  Real l2_res = 0.0;
  Real hmax = 0.0, hrms = 0.0;
  Real mmax = 0.0, mrms = 0.0;
  Real m_adm = 0.0, m_komar = 0.0, virial = 0.0;
  Real p_adm[3] = {0, 0, 0}, j_adm[3] = {0, 0, 0};
  int nbh = 0;
  Real hor_area[nrpic_sks::kSksMaxBH] = {};
  Real hor_mirr[nrpic_sks::kSksMaxBH] = {};
  Real hor_mch[nrpic_sks::kSksMaxBH] = {};
  Real hor_spin[nrpic_sks::kSksMaxBH][3] = {};
  Real hor_chi[nrpic_sks::kSksMaxBH][3] = {};
  Real hor_th_max[nrpic_sks::kSksMaxBH] = {};
};

inline void ComputeSpectralDiagnostics(const nrpic_sks::SksSet &sks,
                                       const SpecDomain &dom, const int lvl_fine,
                                       const LevelSolverState &stf,
                                       const DvceArray5D<Real> &U,
                                       const Real v_frame_arr[3],
                                       const SpecPartPack &parts,
                                       SpecDiagResult &diag) {
  const SpecLevelGeom &lg = dom.levels[lvl_fine];
  const int ne = lg.n_elem, N = lg.N;
  const Spec1DRules r = stf.rules;
  auto vg = lg.vgeom;
  auto fg = lg.fgeom;
  auto vbg = stf.vbg;
  auto hbg = stf.hbg;
  auto fmt = stf.fixed_mt;
  auto faces_d = dom.faces_d;
  const Real vf0 = v_frame_arr[0], vf1 = v_frame_arr[1], vf2 = v_frame_arr[2];
  const bool use_var = parts.use_var;
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};

  // 1) Volume strong-form Hamiltonian & Momentum constraints over non-1/r physical region (r < 250 M)
  Real sum_h2 = 0.0, sum_m2 = 0.0, sum_vol = 0.0, max_h = 0.0, max_m = 0.0;
  // Compute spectral Laplacian & div(A) on all elements cleanly!
  // Store intermediate fluxes fv (for divergence!) in stf.f_vval
  auto fv = stf.f_vval;
  Kokkos::parallel_for("xcts_diag_flux",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
  KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
    Real u[5], dv[5][3];
    for (int c = 0; c < 5; ++c) {
      u[c] = U(e, c, k, j, i);
      Real g0 = 0, g1 = 0, g2 = 0;
      for (int q = 0; q < N; ++q) {
        g0 += r.D[i][q] * U(e, c, k, j, q);
        g1 += r.D[j][q] * U(e, c, k, q, i);
        g2 += r.D[k][q] * U(e, c, q, j, i);
      }
      for (int a = 0; a < 3; ++a) {
        dv[c][a] = vg(e,k,j,i,3+a)*g0 + vg(e,k,j,i,6+a)*g1 + vg(e,k,j,i,9+a)*g2;
      }
    }
    Real F[5][3], Au[6], A2, psi, Phi, bc[3];
    EvalXctsFluxAndAbar<Real>(vbg(e,k,j,i), u, dv, F, Au, A2, psi, Phi, bc);
    for (int c = 0; c < 5; ++c) {
      for (int a = 0; a < 3; ++a) fv(e, k, j, i, c*3+a) = F[c][a];
    }
  });
  Kokkos::fence();

  Kokkos::parallel_reduce("xcts_diag_hm_l2",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N, N, N}),
  KOKKOS_LAMBDA(const int e, const int k, const int j, const int i,
                Real &lh2, Real &lm2, Real &lvol, Real &mh, Real &mm) {
    const Real x = vg(e, k, j, i, 0), y = vg(e, k, j, i, 1), z = vg(e, k, j, i, 2);
    const Real rad2 = x*x + y*y + z*z;
    if (rad2 > 250.0 * 250.0) return;
    // Skip duplicate boundary face nodes inside strong diagnostic sum except inner points or weight with quadrature weight
    const Real detJ = vg(e, k, j, i, 12);
    const Real dV = r.w[i] * r.w[j] * r.w[k] * detJ;
    const SpecNodeBg &bg = vbg(e, k, j, i);
    Real u[5], dv[5][3], divF[5] = {0, 0, 0, 0, 0};
    for (int c = 0; c < 5; ++c) {
      u[c] = U(e, c, k, j, i);
      Real g0 = 0, g1 = 0, g2 = 0;
      Real df0[3]={0,0,0}, df1[3]={0,0,0}, df2[3]={0,0,0};
      for (int q = 0; q < N; ++q) {
        g0 += r.D[i][q] * U(e, c, k, j, q);
        g1 += r.D[j][q] * U(e, c, k, q, i);
        g2 += r.D[k][q] * U(e, c, q, j, i);
        for (int a = 0; a < 3; ++a) {
          df0[a] += r.D[i][q] * fv(e, k, j, q, c*3 + a);
          df1[a] += r.D[j][q] * fv(e, k, q, i, c*3 + a);
          df2[a] += r.D[k][q] * fv(e, q, j, i, c*3 + a);
        }
      }
      for (int a = 0; a < 3; ++a) {
        dv[c][a] = vg(e,k,j,i,3+a)*g0 + vg(e,k,j,i,6+a)*g1 + vg(e,k,j,i,9+a)*g2;
        divF[c] += vg(e,k,j,i,3+a)*df0[a] + vg(e,k,j,i,6+a)*df1[a] + vg(e,k,j,i,9+a)*df2[a];
      }
    }
    Real F[5][3], Au[6], A2, psi, Phi, bc[3], S[5];
    const Real vfr[3] = {vf0, vf1, vf2};
    const Real mt_l[5] = {fmt(e,k,j,i,0), fmt(e,k,j,i,1), fmt(e,k,j,i,2), fmt(e,k,j,i,3), fmt(e,k,j,i,4)};
    EvalXctsFluxAndAbar<Real>(bg, u, dv, F, Au, A2, psi, Phi, bc);
    EvalXctsSource<Real>(bg, x, y, z, mt_l, use_var, parts.p, parts.n, psi, Phi, bc, Au, A2, vfr, S);

    // Strong PDE residuals divided by sbg:
    //   (-divF[0] + S[0])/sbg = -bar_D^2 psi + 1/8 barR psi + 1/12 K^2 psi^5 - 1/8 A^2 psi^-7 - 2pi psi^5 E
    //   Recall physical H = -(8/psi^5) * (-divF[0] + S[0]) / sbg !!
    const Real p2 = psi * psi, p5 = p2 * p2 * psi, p6 = p5 * psi;
    const Real R0 = (-divF[0] + S[0]) / bg.sbg;
    const Real H = -(8.0 / p5) * R0;
    Real m2 = 0.0;
    for (int a = 0; a < 3; ++a) {
      const Real Ra = (-divF[2 + a] + S[2 + a]) / bg.sbg; // = -psi^6 * M_a ! Wait: verify bar_gamma^{ab} M_b norm!
      const Real Mb = -Ra / p6;
      for (int b = 0; b < 3; ++b) {
        const Real Rb = (-divF[2 + b] + S[2 + b]) / bg.sbg;
        m2 += bg.guu[ix[a][b]] * Mb * (-Rb / p6);
      }
    }
    const Real Mmag = sqrt(fmax(m2 / (p2 * p2), 0.0));
    lh2  += H * H * dV;
    lm2  += Mmag * Mmag * dV;
    lvol += dV;
    mh = fmax(mh, fabs(H));
    mm = fmax(mm, Mmag);
  }, Kokkos::Sum<Real>(sum_h2), Kokkos::Sum<Real>(sum_m2), Kokkos::Sum<Real>(sum_vol),
     Kokkos::Max<Real>(max_h), Kokkos::Max<Real>(max_m));

  diag.hmax = max_h; diag.mmax = max_m;
  diag.hrms = (sum_vol > 0.0) ? std::sqrt(sum_h2 / sum_vol) : 0.0;
  diag.mrms = (sum_vol > 0.0) ? std::sqrt(sum_m2 / sum_vol) : 0.0;

  // 2) Horizon apparent horizon integrals for each BH
  diag.nbh = sks.n;
  for (int b = 0; b < sks.n; ++b) {
    const int bh_id = b;
    const Real xc0 = sks.bh[b].x[0], xc1 = sks.bh[b].x[1], xc2 = sks.bh[b].x[2];
    Real area = 0.0, sx = 0.0, sy = 0.0, sz_s = 0.0, th_mx = 0.0;
    Kokkos::parallel_reduce("xcts_diag_hor",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, 6, N, N}),
    KOKKOS_LAMBDA(const int e, const int f, const int iv, const int iu,
                  Real &la, Real &lsx, Real &lsy, Real &lsz, Real &lth) {
      const FaceSpec fs = faces_d(6 * e + f);
      if (fs.bc_type != kFaceHorizon || fs.bh_id != bh_id) return;
      int k1, j1, i1;
      Index3To1D(N, f, 0, iv, iu, k1, j1, i1);
      const SpecNodeBg &bg = vbg(e, k1, j1, i1);
      const SpecHorBg  &hb = hbg(e, f, iv, iu);
      const Real nd[3] = {fg(e, f, iv, iu, 3), fg(e, f, iv, iu, 4), fg(e, f, iv, iu, 5)};
      const Real Jf = fg(e, f, iv, iu, 6);
      const Real x = fg(e, f, iv, iu, 0), y = fg(e, f, iv, iu, 1), z = fg(e, f, iv, iu, 2);

      Real u[5], dv[5][3];
      for (int c = 0; c < 5; ++c) {
        u[c] = U(e, c, k1, j1, i1);
        Real g0=0, g1=0, g2=0;
        for (int q=0; q<N; ++q) {
          g0 += r.D[i1][q] * U(e,c,k1,j1,q);
          g1 += r.D[j1][q] * U(e,c,k1,q,i1);
          g2 += r.D[k1][q] * U(e,c,q,j1,i1);
        }
        for (int a=0; a<3; ++a) {
          dv[c][a] = vg(e,k1,j1,i1,3+a)*g0 + vg(e,k1,j1,i1,6+a)*g1 + vg(e,k1,j1,i1,9+a)*g2;
        }
      }
      Real F[5][3], Au[6], A2, psi, Phi, bc[3];
      EvalXctsFluxAndAbar<Real>(bg, u, dv, F, Au, A2, psi, Phi, bc);
      const Real p2 = psi*psi, p3 = p2*psi, p4 = p2*p2, p6 = p4*p2;
      const Real dA = r.w[iu] * r.w[iv] * Jf * p4 * bg.sbg * hb.ell_n;

      // Exact theta_+ = 4 psi^-3 s^k d_k psi + psi^-2 div_s + psi^-6 A_ss - 2/3 K
      Real s_dpsi = 0.0, s_cov[3] = {0,0,0}, Ass = 0.0;
      for (int a = 0; a < 3; ++a) {
        s_dpsi += hb.s_up[a] * dv[0][a];
        for (int b_i = 0; b_i < 3; ++b_i) s_cov[a] += bg.gdd[ix[a][b_i]] * hb.s_up[b_i];
      }
      for (int a = 0; a < 3; ++a) {
        for (int b_i = 0; b_i < 3; ++b_i) Ass += s_cov[a] * s_cov[b_i] * Au[ix[a][b_i]];
      }
      const Real th = (4.0/p3)*s_dpsi + hb.div_s/p2 + Ass/p6 - (2.0/3.0)*bg.trK;
      lth = fmax(lth, fabs(th));
      la += dA;

      // Quasi-local spin: (K_{ij} s_phys^i phi_{(k), tan}^j) dA / (8 pi)
      // Since s_phys^i = hb.s_up[i] / p2 and K_{ij} = Au_{ij} / p2 + 1/3 p4 bg.gdd K,
      // and phi_tan is tangent to surface (s_phys_i phi_tan^i == 0), K_{ij} s_phys^i phi_tan^j = A_{ij}^{conf} s^i phi_tan^j / p4!
      Real A_dd[3][3];
      for (int a = 0; a < 3; ++a) {
        for (int b_i = 0; b_i < 3; ++b_i) {
          Real v = 0.0;
          for (int p = 0; p < 3; ++p) {
            for (int q = 0; q < 3; ++q) v += bg.gdd[ix[a][p]] * bg.gdd[ix[b_i][q]] * Au[ix[p][q]];
          }
          A_dd[a][b_i] = v;
        }
      }
      const Real dx = x - xc0, dy = y - xc1, dz = z - xc2;
      const Real n_ginv_n = hb.ell_n * hb.ell_n;
      const Real phi_raw[3][3] = {
        {0.0, -dz,  dy},
        {dz,  0.0, -dx},
        {-dy,  dx, 0.0}
      };
      Real s_k[3] = {0, 0, 0};
      for (int axis = 0; axis < 3; ++axis) {
        const Real n_dot_phi = nd[0]*phi_raw[axis][0] + nd[1]*phi_raw[axis][1] + nd[2]*phi_raw[axis][2];
        Real gn_n = 0.0;
        Real phi_t[3];
        for (int j_i = 0; j_i < 3; ++j_i) {
          gn_n = 0.0;
          for (int k_i = 0; k_i < 3; ++k_i) gn_n += bg.guu[ix[j_i][k_i]] * nd[k_i];
          phi_t[j_i] = phi_raw[axis][j_i] - (n_dot_phi / n_ginv_n) * gn_n;
        }
        Real integrand = 0.0;
        for (int a = 0; a < 3; ++a) {
          for (int b_i = 0; b_i < 3; ++b_i) {
            integrand += A_dd[a][b_i] * hb.s_up[a] * phi_t[b_i];
          }
        }
        s_k[axis] = (integrand / p4) * dA / (8.0 * M_PI);
      }
      lsx += s_k[0]; lsy += s_k[1]; lsz += s_k[2];
    }, Kokkos::Sum<Real>(area), Kokkos::Sum<Real>(sx), Kokkos::Sum<Real>(sy),
       Kokkos::Sum<Real>(sz_s), Kokkos::Max<Real>(th_mx));

    const Real mirr = std::sqrt(area / (16.0 * M_PI));
    const Real s_vec[3] = {sx, sy, sz_s};
    const Real smag2 = sx*sx + sy*sy + sz_s*sz_s;
    const Real mch = std::sqrt(mirr*mirr + smag2 / std::max(4.0 * mirr * mirr, 1.0e-30));
    diag.hor_area[b] = area;
    diag.hor_mirr[b] = mirr;
    diag.hor_mch[b]  = mch;
    diag.hor_th_max[b] = th_mx;
    for (int a = 0; a < 3; ++a) {
      diag.hor_spin[b][a] = s_vec[a];
      diag.hor_chi[b][a]  = s_vec[a] / std::max(mch * mch, 1.0e-30);
    }
  }

  // 3) Asymptotic surface integrals:
  //    - M_ADM, M_Komar, P_ADM on outer compactified boundary R = R_out (f=5, k=N-1, kFaceOuterDirichlet)
  //    - J_ADM on transition sphere R = R_trans (f=4, k=0) to avoid O(R_out * 1e-16) lever-arm roundoff
  Real madm = 0, mk = 0, px_s = 0, py_s = 0, pz_s = 0, jx_s = 0, jy_s = 0, jz_s = 0;
  auto elems_d = dom.elems_d;
  const Real xo = dom.mid[0], yo = dom.mid[1], zo = dom.mid[2];

  auto eval_asym_surface = KOKKOS_LAMBDA(const int e, const int f, const int k,
                                         const int iv, const int iu, const Real n_sign,
                                         Real &dm, Real &dk, Real pxj[6]) {
    const int j = iv, i = iu;
    const Real x = fg(e, f, iv, iu, 0), y = fg(e, f, iv, iu, 1), z = fg(e, f, iv, iu, 2);
    const Real n_out[3] = {
      n_sign * fg(e, f, iv, iu, 3),
      n_sign * fg(e, f, iv, iu, 4),
      n_sign * fg(e, f, iv, iu, 5)
    };
    const Real dS = r.w[iu] * r.w[iv] * fg(e, f, iv, iu, 6);
    const SpecNodeBg &bg = vbg(e, k, j, i);

    Real u[5], dv[5][3];
    for (int c = 0; c < 5; ++c) {
      u[c] = U(e, c, k, j, i);
      Real g0 = 0, g1 = 0, g2 = 0;
      for (int q = 0; q < N; ++q) {
        g0 += r.D[i][q] * U(e, c, k, j, q);
        g1 += r.D[j][q] * U(e, c, k, q, i);
        g2 += r.D[k][q] * U(e, c, q, j, i);
      }
      for (int a = 0; a < 3; ++a) {
        dv[c][a] = vg(e,k,j,i,3+a)*g0 + vg(e,k,j,i,6+a)*g1 + vg(e,k,j,i,9+a)*g2;
      }
    }
    Real F[5][3], Au[6], A2, psi, Phi, bc[3];
    EvalXctsFluxAndAbar<Real>(bg, u, dv, F, Au, A2, psi, Phi, bc);
    const Real p2 = psi * psi, p3 = p2 * psi, p4 = p2 * p2;

    Real dg[3][6];
    for (int a = 0; a < 3; ++a) {
      for (int q = 0; q < 6; ++q) {
        dg[a][q] = 4.0 * p3 * dv[0][a] * bg.gdd[q] + p4 * bg.dgdd[a][q];
      }
    }
    Real flx_m = 0.0;
    for (int i_d = 0; i_d < 3; ++i_d) {
      Real si = 0.0;
      for (int j_d = 0; j_d < 3; ++j_d) si += dg[j_d][ix[i_d][j_d]] - dg[i_d][ix[j_d][j_d]];
      flx_m += si * n_out[i_d];
    }
    dm = flx_m * dS / (16.0 * M_PI);

    Real dalp_bg[3] = {0, 0, 0};
    if (sks.n > 0) {
      nrpic_sks::SksBgPoint bgs;
      nrpic_sks::SksEvalBackground(sks, x, y, z, bgs);
      dalp_bg[0] = bgs.dalp[0]; dalp_bg[1] = bgs.dalp[1]; dalp_bg[2] = bgs.dalp[2];
    }
    const Real alp = Phi / psi;
    Real dalp[3], Kdd[6], guu_p[6];
    for (int a = 0; a < 3; ++a) dalp[a] = (dalp_bg[a] + dv[1][a] - alp * dv[0][a]) / psi;
    for (int a = 0; a < 3; ++a) {
      for (int b_i = a; b_i < 3; ++b_i) {
        Real A_ab = 0.0;
        for (int p = 0; p < 3; ++p) {
          for (int q = 0; q < 3; ++q) A_ab += bg.gdd[ix[a][p]] * bg.gdd[ix[b_i][q]] * Au[ix[p][q]];
        }
        Kdd[ix[a][b_i]] = A_ab / p2 + (1.0 / 3.0) * p4 * bg.gdd[ix[a][b_i]] * bg.trK;
        guu_p[ix[a][b_i]] = bg.guu[ix[a][b_i]] / p4;
      }
    }
    Real flx_k = 0.0;
    for (int a = 0; a < 3; ++a) {
      Real bk = 0.0;
      for (int b_i = 0; b_i < 3; ++b_i) bk += (bg.bet[b_i] + u[2 + b_i]) * Kdd[ix[a][b_i]];
      flx_k += (dalp[a] - bk) * n_out[a];
    }
    dk = flx_k * dS / (4.0 * M_PI);

    for (int a = 0; a < 3; ++a) {
      Real vv = 0.0;
      for (int b_i = 0; b_i < 3; ++b_i) {
        Real Kab = 0.0;
        for (int q = 0; q < 3; ++q) Kab += guu_p[ix[a][q]] * Kdd[ix[q][b_i]];
        vv += (Kab - ((a == b_i) ? bg.trK : 0.0)) * n_out[b_i];
      }
      pxj[a] = vv * dS / (8.0 * M_PI);
    }
    const Real rx = x - xo, ry = y - yo, rz = z - zo;
    pxj[3] = ry * pxj[2] - rz * pxj[1];
    pxj[4] = rz * pxj[0] - rx * pxj[2];
    pxj[5] = rx * pxj[1] - ry * pxj[0];
  };

  Kokkos::parallel_reduce("xcts_diag_asym_out",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<3>>({0, 0, 0}, {ne, N, N}),
  KOKKOS_LAMBDA(const int e, const int iv, const int iu,
                Real &lm, Real &lk, Real &lpx, Real &lpy, Real &lpz) {
    if (faces_d(6 * e + 5).bc_type != kFaceOuterDirichlet) return;
    Real dm = 0.0, dk = 0.0, pxj[6] = {0, 0, 0, 0, 0, 0};
    eval_asym_surface(e, 5, N - 1, iv, iu, 1.0, dm, dk, pxj);
    lm += dm; lk += dk;
    lpx += pxj[0]; lpy += pxj[1]; lpz += pxj[2];
  }, Kokkos::Sum<Real>(madm), Kokkos::Sum<Real>(mk),
     Kokkos::Sum<Real>(px_s), Kokkos::Sum<Real>(py_s), Kokkos::Sum<Real>(pz_s));

  Kokkos::parallel_reduce("xcts_diag_asym_j",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<3>>({0, 0, 0}, {ne, N, N}),
  KOKKOS_LAMBDA(const int e, const int iv, const int iu,
                Real &ljx, Real &ljy, Real &ljz) {
    const ElemSpec es = elems_d(e);
    if (es.radial_kind != 2 || es.xi_min[2] > -0.5) return;
    Real dm = 0.0, dk = 0.0, pxj[6] = {0, 0, 0, 0, 0, 0};
    eval_asym_surface(e, 4, 0, iv, iu, -1.0, dm, dk, pxj);
    ljx += pxj[3]; ljy += pxj[4]; ljz += pxj[5];
  }, Kokkos::Sum<Real>(jx_s), Kokkos::Sum<Real>(jy_s), Kokkos::Sum<Real>(jz_s));

  diag.m_adm = madm;
  diag.m_komar = mk;
  diag.virial = std::fabs(madm - mk) / std::max(std::fabs(madm), 1.0e-12);
  diag.p_adm[0] = px_s; diag.p_adm[1] = py_s; diag.p_adm[2] = pz_s;
  diag.j_adm[0] = jx_s; diag.j_adm[1] = jy_s; diag.j_adm[2] = jz_s;
}

}  // namespace
}  // namespace nrpic_xcts_spec

//----------------------------------------------------------------------------------------
//! \fn void Particles::NrpicSolveXctsSpectral()
//! \brief Main entry point for SpECTRE-grade GPU Spectral/DG XCTS initial data solver.

void Particles::NrpicSolveXctsSpectral() {
  using namespace nrpic_xcts_spec;
  Kokkos::Timer total_timer;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  if (pz4c == nullptr || nw_driver == nullptr) {
    SpecFatal("Spectral XCTS requires <z4c> and active Driver");
  }

  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int ng = indcs.ng;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
  const int nmb = pmy_pack->nmb_thispack;
  const int nmb1 = nmb - 1;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto &adm = pmy_pack->padm->adm;
  auto &con = pz4c->con;
  const bool has_tmunu = (pmy_pack->ptmunu != nullptr);
  DvceArray5D<Real> tm;
  if (has_tmunu) { tm = pmy_pack->ptmunu->u_tmunu; }

  // Assign particles & build SKS config
  NrpicAssignBlocks();
  NrpicRemoveFlagged();

  // Build SksSet (mutable for outer parameter control!)
  nrpic_sks::SksSet sks;
  sks.n = (xcts.bg == 0) ? xcts.nbh : 0;
  for (int c = 0; c < nrpic_sks::kSksMaxBH; ++c) {
    nrpic_sks::SksBH &b = sks.bh[c];
    for (int a = 0; a < 3; ++a) { b.x[a] = 0; b.spin[a] = 0; b.vel[a] = 0; b.om_h[a] = 0; }
    b.mass = 1.0; b.att_w = -1.0; b.rplus = 2.0; b.rexc = 2.0; b.rstuff = 1.0;
    if (c < sks.n) {
      const Real *v = &(xcts.bh_data[13 * c]);
      b.x[0] = v[0]; b.x[1] = v[1]; b.x[2] = v[2];
      b.mass = v[3];
      b.spin[0] = v[4]; b.spin[1] = v[5]; b.spin[2] = v[6];
      b.vel[0]  = v[7]; b.vel[1]  = v[8]; b.vel[2]  = v[9];
      b.att_w   = v[10];
      const Real a2 = b.spin[0]*b.spin[0] + b.spin[1]*b.spin[1] + b.spin[2]*b.spin[2];
      if (!(b.mass > 0.0) || a2 >= b.mass * b.mass * 0.999999) {
        SpecFatal("Invalid BH mass or |chi| >= 1 in xcts");
      }
      b.rplus  = b.mass + std::sqrt(b.mass * b.mass - a2);
      b.rexc   = v[11] * b.rplus;
      b.rstuff = v[12] * b.rplus;
      const Real denom_om = 2.0 * b.mass * b.rplus;
      for (int q = 0; q < 3; ++q) { b.om_h[q] = b.spin[q] / denom_om; }
    }
  }

  Real om_frame[3] = {xcts.omega[0], xcts.omega[1], xcts.omega[2]};
  Real adot_frame = xcts.adot;
  const Real cm_frame[3] = {xcts.cm[0], xcts.cm[1], xcts.cm[2]};
  const bool has_helical = (om_frame[0] != 0.0 || om_frame[1] != 0.0 ||
                            om_frame[2] != 0.0 || adot_frame != 0.0);
  Real bg_vel_shift[3] = {0.0, 0.0, 0.0};
  if (sks.n == 1 && !has_helical && sks.bh[0].att_w <= 0.0) {
    for (int a = 0; a < 3; ++a) { bg_vel_shift[a] = sks.bh[0].vel[a]; }
  }
  const Real v_frame_arr[3] = {bg_vel_shift[0], bg_vel_shift[1], bg_vel_shift[2]};

  // Extract compact particle info for spectral matter evaluation
  SpecPartPack sparts;
  bool has_compact_matter = false;
  Real matter_x[3] = {0.0, 0.0, 0.0};
  Real matter_sigma = 0.0;
  if (has_tmunu && nropt.deposit && nprtcl_thispack > 0) {
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
    auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_idata);
    Real sig_val = nropt.variational_sigma;
    if (!(sig_val > 0.0)) {
      auto szh = pmy_pack->pmb->mb_size.h_view;
      sig_val = szh(0).dx1 * 0.5;
    }
    for (int p = 0; p < nprtcl_thispack && sparts.n < kMaxSpecParticles; ++p) {
      if (ih(PGID, p) < 0 || rh(IPM, p) <= 0.0) continue;
      SpecVarParticle pt{};
      pt.x[0] = rh(IPX, p); pt.x[1] = rh(IPY, p); pt.x[2] = rh(IPZ, p);
      pt.u[0] = rh(IPVX, p); pt.u[1] = rh(IPVY, p); pt.u[2] = rh(IPVZ, p);
      pt.dv_coord[0] = pt.dv_coord[1] = pt.dv_coord[2] = 0.0;
      pt.mass = rh(IPM, p);
      pt.sigma = sig_val;
      pt.w_norm = 1.0 / std::pow(2.0 * M_PI * pt.sigma * pt.sigma, 1.5);
      pt.lam = 1.0;
      pt.dlam = 0.0;
      if (!has_compact_matter) {
        has_compact_matter = true;
        for (int a = 0; a < 3; ++a) matter_x[a] = pt.x[a];
        matter_sigma = pt.sigma;
      }
      sparts.p[sparts.n++] = pt;
    }
    sparts.use_var = (sparts.n > 0 && nropt.variational_pic);
  }

  if (sks.n == 1 && has_helical && sks.bh[0].att_w <= 0.0) {
    Real w_auto = std::max(10.0 * sks.bh[0].mass, 5.0);
    if (has_compact_matter) {
      Real d2 = 0.0;
      for (int a = 0; a < 3; ++a) {
        const Real da = matter_x[a] - sks.bh[0].x[a];
        d2 += da * da;
      }
      w_auto = std::max(5.0, 0.7 * std::sqrt(d2));
    }
    sks.bh[0].att_w = w_auto;
    if (global_variable::my_rank == 0) {
      std::cout << "NRPIC XCTS SPECTRAL WARNING: helical frame with unattenuated "
                   "single-BH SKS (att_w <= 0) diverges as R_out -> inf; auto-enabling "
                   "Gaussian attenuation w=" << sks.bh[0].att_w << std::endl;
    }
  }

  // Build conforming spectral domain & p-MG hierarchy
  SpecDomain dom;
  BuildSpecDomain(sks, has_compact_matter, matter_x, matter_sigma,
                  xcts.spec_n, xcts.spec_nshells, xcts.spec_href, xcts.spec_rout, dom);
  InitPartLocCache(dom, sks, om_frame, adot_frame, cm_frame, bg_vel_shift, sparts);

  const int n_lvl = dom.n_levels;
  const int fine_l = n_lvl - 1;
  const int ne = dom.levels[fine_l].n_elem;
  const int N_fine = dom.levels[fine_l].N;

  std::vector<LevelSolverState> sts(n_lvl);
  for (int l = 0; l < n_lvl; ++l) {
    sts[l].lvl = l;
    sts[l].N = dom.levels[l].N;
    sts[l].ne = ne;
    sts[l].rules = MakeRules(dom.levels[l]);
    const int Nl = sts[l].N;
    sts[l].u_vec  = DvceArray5D<Real>("xcts_lu",  ne, 5, Nl, Nl, Nl);
    sts[l].d_vec  = DvceArray5D<Real>("xcts_ld",  ne, 5, Nl, Nl, Nl);
    sts[l].f_vval = DvceArray5D<Real>("xcts_lfv", ne, Nl, Nl, Nl, 15);
    sts[l].f_vdir = DvceArray5D<Real>("xcts_lfd", ne, Nl, Nl, Nl, 15);
    sts[l].s_vval = DvceArray5D<Real>("xcts_lsv", ne, Nl, Nl, Nl, 5);
    sts[l].s_vdir = DvceArray5D<Real>("xcts_lsd", ne, Nl, Nl, Nl, 5);
    sts[l].fq_val = DvceArray5D<Real>("xcts_fqv", ne, 6, Nl, Nl, 20);
    sts[l].fq_dir = DvceArray5D<Real>("xcts_fqd", ne, 6, Nl, Nl, 20);
    sts[l].fixed_mt = DvceArray5D<Real>("xcts_fmt", ne, Nl, Nl, Nl, 5);
    Kokkos::deep_copy(sts[l].fixed_mt, 0.0);
    const int delta_l = (l == 0) ? ((ne > 48) ? 1 : 2) : 0;
    BuildSubdomainMaps(dom, sts[l], delta_l);
    PrecomputeLevelBackground(sks, om_frame, adot_frame, cm_frame, bg_vel_shift, dom, l, sts[l]);
  }

  // Open <basename>.xcts.txt log
  const std::string flog = nr_basename + ".xcts.txt";
  std::FILE *fl = std::fopen(flog.c_str(), "w");
  if (fl == nullptr) SpecFatal("Cannot open " + flog);
  std::fprintf(fl, "# AthenaK GPU Spectral/SIP-DG XCTS solver: bg=%s, ah_bc=%s, nbh=%d, "
                   "n_elem=%d, N_fine=%d (levels=%d), R_out=%.2e, pen=%.2f, "
                   "omega=(%.6e,%.6e,%.6e), adot=%.6e\n",
               (xcts.bg == 0) ? "sks" : "flat",
               (xcts.ah_bc == 0) ? "cook_pfeiffer" : "ks_dirichlet",
               sks.n, ne, N_fine, n_lvl, dom.r_out, xcts.spec_pen,
               om_frame[0], om_frame[1], om_frame[2], adot_frame);
  std::fprintf(fl, "# Domain checks: min_detJ=%.3e, face_mismatch=%.3e, normal_mismatch=%.3e, "
                   "ks_hor_err=%.3e\n",
               dom.min_detJ, dom.max_face_mismatch, dom.max_normal_mismatch, dom.max_ks_horizon_err);
  std::fprintf(fl, "# [1]=iter [2]=rel_L2 [3]=L2_tot [4]=max|F| [5]=fgmres_it [6]=lin_rel [7]=step\n");

  if (global_variable::my_rank == 0) {
    std::cout << "NRPIC XCTS SPECTRAL: starting GPU SIP-DG solve (n_elem=" << ne
              << ", N_fine=" << N_fine << ", n_lvl=" << n_lvl
              << ", total_DOFs=" << (ne * N_fine * N_fine * N_fine * 5)
              << ", R_out=" << dom.r_out
              << ", face_err=" << dom.max_face_mismatch
              << ", ks_hor_err=" << dom.max_ks_horizon_err << ")" << std::endl;
  }

  // Fine solution & FGMRES work vectors
  DvceArray5D<Real> u_sol("xcts_u", ne, 5, N_fine, N_fine, N_fine);
  DvceArray5D<Real> u_try("xcts_utry", ne, 5, N_fine, N_fine, N_fine);
  DvceArray5D<Real> f_sol("xcts_f", ne, 5, N_fine, N_fine, N_fine);
  DvceArray5D<Real> d_sol("xcts_d", ne, 5, N_fine, N_fine, N_fine);
  DvceArray5D<Real> r_act("xcts_r", ne, 5, N_fine, N_fine, N_fine);
  DvceArray5D<Real> w_act("xcts_w", ne, 5, N_fine, N_fine, N_fine);
  Kokkos::deep_copy(u_sol, 0.0);

  auto dot_spec = [&](const int lvl, const DvceArray5D<Real> &A, const DvceArray5D<Real> &B) -> Real {
    const int Nl = sts[lvl].N;
    Real s = 0.0;
    Kokkos::parallel_reduce("xcts_sdot",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nl, Nl, Nl}),
    KOKKOS_LAMBDA(const int e, const int k, const int j, const int i, Real &ls) {
      Real p = 0.0;
      for (int c = 0; c < 5; ++c) p += A(e, c, k, j, i) * B(e, c, k, j, i);
      ls += p;
    }, Kokkos::Sum<Real>(s));
    return s;
  };
  auto max_spec = [&](const int lvl, const DvceArray5D<Real> &A) -> Real {
    const int Nl = sts[lvl].N;
    Real mx = 0.0;
    Kokkos::parallel_reduce("xcts_smax",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nl, Nl, Nl}),
    KOKKOS_LAMBDA(const int e, const int k, const int j, const int i, Real &lm) {
      for (int c = 0; c < 5; ++c) lm = fmax(lm, fabs(A(e, c, k, j, i)));
    }, Kokkos::Max<Real>(mx));
    return mx;
  };

  // Update particle cloud rigid-velocity cache v_coord and horizon blend lam from spectral state U
  auto update_matter_cache = [&](const DvceArray5D<Real> &U_cur) {
    if (!sparts.use_var || sparts.n <= 0) {
      return;
    }
    EvalVarParticlesAtU<false>(dom, fine_l, sts[fine_l].rules, U_cur, U_cur, v_frame_arr, sparts);
  };

  // Assemble all preconditioner operators at current U_sol across MG levels
  auto refresh_preconditioner = [&](const DvceArray5D<Real> &U_cur) {
    // Project U onto coarser MG levels in sts[l].u_vec
    Kokkos::deep_copy(sts[fine_l].u_vec, U_cur);
    for (int l = fine_l - 1; l >= 0; --l) {
      RestrictState(ne, dom.levels[l], dom.levels[l + 1], sts[l + 1].u_vec, sts[l].u_vec);
    }
    BuildAndFactorCoarseSchwarz(dom, sts[0], sts[0].u_vec, v_frame_arr, xcts.ah_bc,
                                xcts.spec_pen, sparts);
    for (int l = 1; l < n_lvl; ++l) {
      BuildNodalDiagInv(dom, l, sts[l], sts[l].u_vec, v_frame_arr, xcts.ah_bc,
                        xcts.spec_pen, sparts);
    }
  };

  // Coarse GMRES preconditioned by exact batched RAS on N_0 = 4
  std::vector<DvceArray5D<Real>> c_V, c_Z;
  const int m_coarse = 12;
  c_V.resize(m_coarse + 1);
  c_Z.resize(m_coarse);
  {
    const int Nc = sts[0].N;
    c_V[0] = DvceArray5D<Real>("xcts_cV0", ne, 5, Nc, Nc, Nc);
  }
  auto coarse_gmres = [&](const DvceArray5D<Real> &rc, DvceArray5D<Real> &zc) {
    const int Nc = sts[0].N;
    Kokkos::deep_copy(zc, 0.0);
    const Real bnorm = std::sqrt(std::max(dot_spec(0, rc, rc), 0.0));
    if (!(bnorm > 1.0e-30)) return;
    auto V0 = c_V[0];
    const Real ib0 = 1.0 / bnorm;
    Kokkos::parallel_for("xcts_cgm_v0",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nc, Nc, Nc}),
    KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
      for (int c = 0; c < 5; ++c) V0(e, c, k, j, i) = ib0 * rc(e, c, k, j, i);
    });
    std::vector<Real> H((m_coarse + 1) * m_coarse, 0.0), csg(m_coarse, 0.0), sng(m_coarse, 0.0);
    std::vector<Real> gv(m_coarse + 1, 0.0);
    gv[0] = bnorm;
    int kd = 0;
    for (int kg = 0; kg < m_coarse; ++kg) {
      if (c_Z[kg].extent(0) == 0) c_Z[kg] = DvceArray5D<Real>("xcts_cZ", ne, 5, Nc, Nc, Nc);
      ApplyCoarseRas(dom, sts[0], c_V[kg], c_Z[kg]);
      DvceArray5D<Real> &wc = sts[0].d_vec;
      ApplyJvp(dom, 0, sts[0], sts[0].u_vec, c_Z[kg], v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, wc);
      for (int ig = 0; ig <= kg; ++ig) {
        const Real hij = dot_spec(0, wc, c_V[ig]);
        H[ig * m_coarse + kg] = hij;
        auto Vi = c_V[ig];
        Kokkos::parallel_for("xcts_cgm_mgs",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nc, Nc, Nc}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          for (int c = 0; c < 5; ++c) wc(e, c, k, j, i) -= hij * Vi(e, c, k, j, i);
        });
      }
      const Real hn = std::sqrt(std::max(dot_spec(0, wc, wc), 0.0));
      H[(kg + 1) * m_coarse + kg] = hn;
      if (hn > 1.0e-30) {
        const Real ihn = 1.0 / hn;
        if (c_V[kg + 1].extent(0) == 0) c_V[kg + 1] = DvceArray5D<Real>("xcts_cV", ne, 5, Nc, Nc, Nc);
        auto Vn = c_V[kg + 1];
        Kokkos::parallel_for("xcts_cgm_vn",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nc, Nc, Nc}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          for (int c = 0; c < 5; ++c) Vn(e, c, k, j, i) = ihn * wc(e, c, k, j, i);
        });
      }
      for (int ig = 0; ig < kg; ++ig) {
        const Real t = csg[ig]*H[ig*m_coarse+kg] + sng[ig]*H[(ig+1)*m_coarse+kg];
        H[(ig+1)*m_coarse+kg] = -sng[ig]*H[ig*m_coarse+kg] + csg[ig]*H[(ig+1)*m_coarse+kg];
        H[ig*m_coarse+kg] = t;
      }
      const Real den = std::hypot(H[kg*m_coarse+kg], H[(kg+1)*m_coarse+kg]);
      csg[kg] = (den > 1.0e-30) ? (H[kg*m_coarse+kg]/den) : 1.0;
      sng[kg] = (den > 1.0e-30) ? (H[(kg+1)*m_coarse+kg]/den) : 0.0;
      H[kg*m_coarse+kg] = csg[kg]*H[kg*m_coarse+kg] + sng[kg]*H[(kg+1)*m_coarse+kg];
      H[(kg+1)*m_coarse+kg] = 0.0;
      gv[kg + 1] = -sng[kg] * gv[kg]; gv[kg] = csg[kg] * gv[kg];
      kd = kg + 1;
      if (std::fabs(gv[kg + 1]) <= 3.0e-2 * bnorm || hn <= 1.0e-30) break;
    }
    std::vector<Real> yg(kd, 0.0);
    for (int ig = kd - 1; ig >= 0; --ig) {
      Real rs = gv[ig];
      for (int jg = ig + 1; jg < kd; ++jg) rs -= H[ig*m_coarse+jg]*yg[jg];
      yg[ig] = (std::fabs(H[ig*m_coarse+ig]) > 1.0e-30) ? (rs / H[ig*m_coarse+ig]) : 0.0;
    }
    for (int jg = 0; jg < kd; ++jg) {
      const Real yj = yg[jg]; auto Zj = c_Z[jg];
      Kokkos::parallel_for("xcts_cgm_acc",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nc, Nc, Nc}),
      KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
        for (int c = 0; c < 5; ++c) zc(e, c, k, j, i) += yj * Zj(e, c, k, j, i);
      });
    }
  };

  // Iterative p-Multigrid V-cycle with Overlapping Schwarz GMRES smoother!
  std::vector<DvceArray5D<Real>> mg_r(n_lvl), mg_z(n_lvl), mg_res_w(n_lvl);
  for (int l = 0; l < n_lvl; ++l) {
    const int Nl = sts[l].N;
    mg_r[l] = DvceArray5D<Real>("xcts_mgr", ne, 5, Nl, Nl, Nl);
    mg_z[l] = DvceArray5D<Real>("xcts_mgz", ne, 5, Nl, Nl, Nl);
    mg_res_w[l] = DvceArray5D<Real>("xcts_mgw", ne, 5, Nl, Nl, Nl);
  }
  auto mg_vcycle = [&](const DvceArray5D<Real> &r_top, DvceArray5D<Real> &z_top) -> void {
    if (fine_l == 0) {
      coarse_gmres(r_top, z_top);
      return;
    }
    // Downstroke: pre-smooth & restrict
    for (int l = fine_l; l >= 1; --l) {
      const int Nl = sts[l].N;
      const DvceArray5D<Real> &rl = (l == fine_l) ? r_top : mg_r[l];
      DvceArray5D<Real> &zl = (l == fine_l) ? z_top : mg_z[l];
      Kokkos::deep_copy(zl, 0.0);
      // Downstroke: pre-smooth & restrict
      ApplySchwarzSmoother(dom, l, sts[l], sts[l].u_vec, rl, v_frame_arr, xcts.ah_bc,
                           xcts.spec_pen, sparts, xcts.spec_smoother_it, xcts.spec_sub_gmres, zl);
      ApplyJvp(dom, l, sts[l], sts[l].u_vec, zl, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, mg_res_w[l]);
      auto rw = mg_res_w[l];
      auto r_loc = rl;
      Kokkos::parallel_for("xcts_mg_diff",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nl, Nl, Nl}),
      KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
        for (int c = 0; c < 5; ++c) rw(e, c, k, j, i) = r_loc(e, c, k, j, i) - rw(e, c, k, j, i);
      });
      RestrictWeakRes(ne, sts[l].rules, sts[l - 1].N, mg_res_w[l], mg_r[l - 1], dom.faces_d);
    }
    // Coarse solve on N_0 = 4
    coarse_gmres(mg_r[0], mg_z[0]);
    // Upstroke: prolongate & post-smooth
    for (int l = 1; l <= fine_l; ++l) {
      const DvceArray5D<Real> &rl = (l == fine_l) ? r_top : mg_r[l];
      DvceArray5D<Real> &zl = (l == fine_l) ? z_top : mg_z[l];
      ProlongateAdd(ne, sts[l].rules, sts[l - 1].N, mg_z[l - 1], zl, dom.faces_d);
      ApplySchwarzSmoother(dom, l, sts[l], sts[l].u_vec, rl, v_frame_arr, xcts.ah_bc,
                           xcts.spec_pen, sparts, xcts.spec_smoother_it, xcts.spec_sub_gmres, zl);
    }
  };

  // Outer FGMRES(m) vectors (allocated at fine_l only)
  const int m_outer = std::max(10, xcts.gmres_restart);
  std::vector<DvceArray5D<Real>> V_out(m_outer + 1), Z_out(m_outer);
  V_out[0] = DvceArray5D<Real>("xcts_oV0", ne, 5, N_fine, N_fine, N_fine);

  // Core Newton-Raphson nonlinear solve function (callable by outer Broyden control loop too!)
  int newton_tot = 0, lin_tot = 0;
  auto run_newton_solve = [&](const Real nwt_tol, const bool log_iters) -> bool {
    bool conv = false;
    bool prec_ready = false;
    Real l2_0 = 0.0;
    update_matter_cache(u_sol);
    for (int it = 0; ; ++it) {
      ApplyResidual(dom, fine_l, sts[fine_l], u_sol, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, f_sol);
      const Real l2_cur = std::sqrt(std::max(dot_spec(fine_l, f_sol, f_sol), 0.0));
      if (it == 0) l2_0 = std::max(l2_cur, 1.0e-30);
      const Real rel_cur = l2_cur / l2_0;
      const Real max_f = max_spec(fine_l, f_sol);

      // Optional finite-difference Jacobian verification at Newton step 0
      if (it == 0 && xcts.check_jac && log_iters) {
        auto faces_f = dom.faces_d;
        Kokkos::parallel_for("xcts_chkjac_v",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          const bool is_out = (k == N_fine - 1 && faces_f(6 * e + 5).bc_type == kFaceOuterDirichlet);
          for (int c = 0; c < 5; ++c) {
            d_sol(e, c, k, j, i) = is_out ? 0.0 : (0.05 * sin(0.7*(e+1) + 1.1*k + 1.3*j + 1.7*i + 0.5*c));
          }
        });
        ApplyJvp(dom, fine_l, sts[fine_l], u_sol, d_sol, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, w_act);
        const Real eps_j = 1.0e-6;
        Kokkos::parallel_for("xcts_chkjac_p",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          for (int c = 0; c < 5; ++c) u_try(e, c, k, j, i) = u_sol(e, c, k, j, i) + eps_j * d_sol(e, c, k, j, i);
        });
        ApplyResidual(dom, fine_l, sts[fine_l], u_try, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, r_act);
        Kokkos::parallel_for("xcts_chkjac_m",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          for (int c = 0; c < 5; ++c) u_try(e, c, k, j, i) = u_sol(e, c, k, j, i) - eps_j * d_sol(e, c, k, j, i);
        });
        ApplyResidual(dom, fine_l, sts[fine_l], u_try, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, d_sol);
        const Real inv2e = 0.5 / eps_j;
        Kokkos::parallel_for("xcts_chkjac_err",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          for (int c = 0; c < 5; ++c) {
            const Real j_fd = (r_act(e, c, k, j, i) - d_sol(e, c, k, j, i)) * inv2e;
            d_sol(e, c, k, j, i) = w_act(e, c, k, j, i) - j_fd;
          }
        });
        const Real jn = std::sqrt(std::max(dot_spec(fine_l, w_act, w_act), 1.0e-30));
        const Real je_val = std::sqrt(std::max(dot_spec(fine_l, d_sol, d_sol), 0.0));
        std::cout << "  [XCTS Dual1 Jacobian self-check] rel_err=" << (je_val / jn)
                  << " (||Jv||=" << jn << ")" << std::endl;
        std::fprintf(fl, "# Jacobian FD self-check: rel_err=%.3e\n", je_val / jn);
      }

      if (rel_cur <= nwt_tol || l2_cur <= 1.0e-12 || max_f <= 1.0e-12 || xcts.skip_solve) {
        conv = true;
        if (log_iters) {
          std::fprintf(fl, "%3d %.4e %.4e %.4e %4d %.3e %.3f\n",
                       it, rel_cur, l2_cur, max_f, 0, 0.0, 0.0);
          std::fflush(fl);
        }
        newton_tot += it;
        break;
      }
      if (it >= xcts.maxit) {
        if (log_iters) {
          std::fprintf(fl, "%3d %.4e %.4e %.4e %4d %.3e %.3f\n",
                       it, rel_cur, l2_cur, max_f, 0, 0.0, 0.0);
          std::fflush(fl);
        }
        newton_tot += it;
        break;
      }

      // Update MG preconditioner at current Newton iterate (reuse once quadratic)
      if (!prec_ready || it <= 1 || rel_cur > 0.02) {
        refresh_preconditioner(u_sol);
        prec_ready = true;
      }

      // Verify coarse Schwarz block matrix assembly against exact ApplyJvp on N_0
      if (it == 0 && xcts.check_jac && log_iters) {
        const int Nc = sts[0].N;
        const int nd_c = Nc * Nc * Nc * 5;
        DvceArray5D<Real> vc("xcts_chk_vc", ne, 5, Nc, Nc, Nc);
        DvceArray5D<Real> wc_jvp("xcts_chk_wjvp", ne, 5, Nc, Nc, Nc);
        DvceArray5D<Real> wc_mat("xcts_chk_wmat", ne, 5, Nc, Nc, Nc);
        auto faces_d = dom.faces_d;
        Kokkos::parallel_for("xcts_chk_vc",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nc, Nc, Nc}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          const bool is_out = (k == Nc - 1 && faces_d(6 * e + 5).bc_type == kFaceOuterDirichlet);
          for (int c = 0; c < 5; ++c) {
            vc(e, c, k, j, i) = is_out ? 0.0 : (0.05 * sin(0.7*(e+1) + 1.1*k + 1.3*j + 1.7*i + 0.5*c));
          }
        });
        ApplyJvp(dom, 0, sts[0], sts[0].u_vec, vc, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, wc_jvp);
        auto Js = sts[0].coarse_Jself;
        auto Jn = sts[0].coarse_Jnbr;
        Kokkos::parallel_for("xcts_chk_mat",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, Nc, Nc, Nc}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          const int nid = (k * Nc + j) * Nc + i;
          for (int c = 0; c < 5; ++c) {
            const int row = nid * 5 + c;
            Real sum = 0.0;
            for (int col = 0; col < nd_c; ++col) {
              const int nc = col / 5, cc = col % 5;
              const int kc = nc / (Nc * Nc), jc = (nc / Nc) % Nc, ic = nc % Nc;
              sum += Js(e, row, col) * vc(e, cc, kc, jc, ic);
              for (int f = 0; f < 6; ++f) {
                const FaceSpec fs = faces_d(6 * e + f);
                if (fs.bc_type == kFaceInterior) {
                  sum += Jn(e, f, row, col) * vc(fs.nbr_elem, cc, kc, jc, ic);
                }
              }
            }
            wc_mat(e, c, k, j, i) = sum - wc_jvp(e, c, k, j, i);
          }
        });
        const Real cj_n = std::sqrt(std::max(dot_spec(0, wc_jvp, wc_jvp), 1.0e-30));
        const Real cj_e = std::sqrt(std::max(dot_spec(0, wc_mat, wc_mat), 0.0));
        std::cout << "  [XCTS Coarse Schwarz self-check] rel_err=" << (cj_e / cj_n)
                  << " (||J0*v||=" << cj_n << ")" << std::endl;
        std::fprintf(fl, "# Coarse matrix self-check: rel_err=%.3e\n", cj_e / cj_n);
      }

      // Right-preconditioned outer FGMRES(m_outer) for J(u_sol) * d_sol = -f_sol
      Kokkos::parallel_for("xcts_neg_f",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
      KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
        for (int c = 0; c < 5; ++c) r_act(e, c, k, j, i) = -f_sol(e, c, k, j, i);
      });
      Kokkos::deep_copy(d_sol, 0.0);
      const Real bnorm = std::sqrt(std::max(dot_spec(fine_l, r_act, r_act), 0.0));
      const Real ew_tol = std::min(xcts.lin_tol, std::max(1.0e-4, 0.1 * rel_cur));
      Real rnorm = bnorm;
      int fg_steps = 0;

      while (fg_steps < xcts.gmres_maxit && rnorm > ew_tol * bnorm && bnorm > 0.0) {
        if (fg_steps > 0) {
          ApplyJvp(dom, fine_l, sts[fine_l], u_sol, d_sol, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, w_act);
          Kokkos::parallel_for("xcts_rupd",
            Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
          KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
            for (int c = 0; c < 5; ++c) r_act(e, c, k, j, i) = -f_sol(e, c, k, j, i) - w_act(e, c, k, j, i);
          });
          rnorm = std::sqrt(std::max(dot_spec(fine_l, r_act, r_act), 0.0));
        }
        const Real beta0 = rnorm;
        if (!(beta0 > 0.0)) break;
        const Real ib0 = 1.0 / beta0;
        auto V0 = V_out[0];
        Kokkos::parallel_for("xcts_ov0",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          for (int c = 0; c < 5; ++c) V0(e, c, k, j, i) = ib0 * r_act(e, c, k, j, i);
        });

        std::vector<Real> H((m_outer + 1) * m_outer, 0.0);
        std::vector<Real> csg(m_outer, 0.0), sng(m_outer, 0.0), gv(m_outer + 1, 0.0);
        gv[0] = beta0;
        int kd = 0;
        for (int kg = 0; kg < m_outer && fg_steps < xcts.gmres_maxit; ++kg) {
          if (Z_out[kg].extent(0) == 0) Z_out[kg] = DvceArray5D<Real>("xcts_oZ", ne, 5, N_fine, N_fine, N_fine);
          mg_vcycle(V_out[kg], Z_out[kg]);
          ApplyJvp(dom, fine_l, sts[fine_l], u_sol, Z_out[kg], v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, w_act);
          ++fg_steps;

          for (int ig = 0; ig <= kg; ++ig) {
            const Real hij = dot_spec(fine_l, w_act, V_out[ig]);
            H[ig * m_outer + kg] = hij;
            auto Vi = V_out[ig];
            Kokkos::parallel_for("xcts_omgs",
              Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
            KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
              for (int c = 0; c < 5; ++c) w_act(e, c, k, j, i) -= hij * Vi(e, c, k, j, i);
            });
          }
          const Real hn = std::sqrt(std::max(dot_spec(fine_l, w_act, w_act), 0.0));
          H[(kg + 1) * m_outer + kg] = hn;
          if (hn > 1.0e-30) {
            const Real ihn = 1.0 / hn;
            if (V_out[kg + 1].extent(0) == 0) V_out[kg + 1] = DvceArray5D<Real>("xcts_oV", ne, 5, N_fine, N_fine, N_fine);
            auto Vn = V_out[kg + 1];
            Kokkos::parallel_for("xcts_ovn",
              Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
            KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
              for (int c = 0; c < 5; ++c) Vn(e, c, k, j, i) = ihn * w_act(e, c, k, j, i);
            });
          }
          for (int ig = 0; ig < kg; ++ig) {
            const Real t = csg[ig]*H[ig*m_outer+kg] + sng[ig]*H[(ig+1)*m_outer+kg];
            H[(ig+1)*m_outer+kg] = -sng[ig]*H[ig*m_outer+kg] + csg[ig]*H[(ig+1)*m_outer+kg];
            H[ig*m_outer+kg] = t;
          }
          const Real den = std::hypot(H[kg*m_outer+kg], H[(kg+1)*m_outer+kg]);
          csg[kg] = (den > 1.0e-30) ? (H[kg*m_outer+kg] / den) : 1.0;
          sng[kg] = (den > 1.0e-30) ? (H[(kg+1)*m_outer+kg] / den) : 0.0;
          H[kg*m_outer+kg] = csg[kg]*H[kg*m_outer+kg] + sng[kg]*H[(kg+1)*m_outer+kg];
          H[(kg+1)*m_outer+kg] = 0.0;
          gv[kg + 1] = -sng[kg] * gv[kg]; gv[kg] = csg[kg] * gv[kg];
          rnorm = std::fabs(gv[kg + 1]);
          kd = kg + 1;
          if (rnorm <= ew_tol * bnorm || hn <= 1.0e-30) break;
        }
        std::vector<Real> yg(kd, 0.0);
        for (int ig = kd - 1; ig >= 0; --ig) {
          Real rs = gv[ig];
          for (int jg = ig + 1; jg < kd; ++jg) rs -= H[ig*m_outer+jg] * yg[jg];
          yg[ig] = (std::fabs(H[ig*m_outer+ig]) > 1.0e-30) ? (rs / H[ig*m_outer+ig]) : 0.0;
        }
        for (int jg = 0; jg < kd; ++jg) {
          const Real yj = yg[jg]; auto Zj = Z_out[jg];
          Kokkos::parallel_for("xcts_odacc",
            Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
          KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
            for (int c = 0; c < 5; ++c) d_sol(e, c, k, j, i) += yj * Zj(e, c, k, j, i);
          });
        }
      }
      lin_tot += fg_steps;
      const Real lin_rel = (bnorm > 0.0) ? (rnorm / bnorm) : 0.0;

      // Positivity-preserving Armijo backtracking line search
      auto vbg_f = sts[fine_l].vbg;
      Real alpha_st = 1.0;
      for (int bt = 0; bt < 8; ++bt) {
        const Real st = alpha_st;
        Real pmin = 1.0e30, phmin = 1.0e30;
        Kokkos::parallel_reduce("xcts_spec_pos",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i, Real &lp, Real &lf) {
          lp = fmin(lp, 1.0 + u_sol(e, 0, k, j, i) + st * d_sol(e, 0, k, j, i));
          lf = fmin(lf, vbg_f(e, k, j, i).alp + u_sol(e, 1, k, j, i) + st * d_sol(e, 1, k, j, i));
        }, Kokkos::Min<Real>(pmin), Kokkos::Min<Real>(phmin));
        if (pmin <= 0.05 || phmin <= 0.02) { alpha_st *= 0.5; continue; }

        Kokkos::parallel_for("xcts_spec_utry",
          Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {ne, N_fine, N_fine, N_fine}),
        KOKKOS_LAMBDA(const int e, const int k, const int j, const int i) {
          for (int c = 0; c < 5; ++c) u_try(e, c, k, j, i) = u_sol(e, c, k, j, i) + st * d_sol(e, c, k, j, i);
        });
        ApplyResidual(dom, fine_l, sts[fine_l], u_try, v_frame_arr, xcts.ah_bc, xcts.spec_pen, sparts, w_act);
        const Real l2_try = std::sqrt(std::max(dot_spec(fine_l, w_act, w_act), 0.0));
        if (l2_try <= (1.0 - 1.0e-4 * st) * l2_cur || bt == 7) break;
        alpha_st *= 0.5;
      }

      if (log_iters) {
        std::fprintf(fl, "%3d %.4e %.4e %.4e %4d %.3e %.3f\n",
                     it, rel_cur, l2_cur, max_f, fg_steps, lin_rel, alpha_st);
        std::fflush(fl);
        if (global_variable::my_rank == 0) {
          std::cout << "  [Spectral XCTS iter " << it << "] rel=" << rel_cur
                    << " L2=" << l2_cur << " max|F|=" << max_f
                    << " fgmres=" << fg_steps << " (lin_rel=" << lin_rel
                    << ") step=" << alpha_st << std::endl;
        }
      }
      Kokkos::deep_copy(u_sol, u_try);
      update_matter_cache(u_sol);
    }
    return conv;
  };

  // Solve inner XCTS problem!
  bool converged = run_newton_solve(xcts.tol, true);

  SpecDiagResult sdiag;
  ComputeSpectralDiagnostics(sks, dom, fine_l, sts[fine_l], u_sol, v_frame_arr, sparts, sdiag);

  // Optional SpECTRE-style outer Broyden/secant parameter control loop to match exact horizon M_Ch & chi
  if (xcts.tune_params && sks.n > 0 && !xcts.skip_solve) {
    // Tune 4*nbh parameters: (bh.mass, bh.om_h[0..2]) -> (hor_mch, hor_chi[0..2])
    // Note: keep horizon radius rexc FIXED or recompute horizon? Actually in SKS, horizon shape scales with rexc;
    // varying bh[b].mass varies M_Kerr -> changes horizon surface area M_Ch while changing bh[b].om_h varies chi!
    // Wait: changing bh.mass with fixed geometry (rexc fixed, re-eval SksEvalBackground!) shifts physical M_Ch cleanly
    // AND preserves the domain mesh identically without rebuilding geometry!
    const int npar = 4 * sks.n + (xcts.tune_virial ? 1 : 0);
    std::vector<Real> target(npar, 0.0);
    for (int b = 0; b < sks.n; ++b) {
      target[4*b + 0] = xcts.bh_targets[4*b + 0];
      target[4*b + 1] = xcts.bh_targets[4*b + 1];
      target[4*b + 2] = xcts.bh_targets[4*b + 2];
      target[4*b + 3] = xcts.bh_targets[4*b + 3];
    }
    if (xcts.tune_virial) target[4*sks.n] = 0.0; // M_Komar - M_ADM = 0

    auto read_err = [&](const SpecDiagResult &sd, std::vector<Real> &fvec) -> Real {
      fvec.resize(npar);
      Real mx = 0.0;
      for (int b = 0; b < sks.n; ++b) {
        fvec[4*b + 0] = sd.hor_mch[b]    - target[4*b + 0];
        fvec[4*b + 1] = sd.hor_chi[b][0] - target[4*b + 1];
        fvec[4*b + 2] = sd.hor_chi[b][1] - target[4*b + 2];
        fvec[4*b + 3] = sd.hor_chi[b][2] - target[4*b + 3];
        for (int q = 0; q < 4; ++q) mx = std::max(mx, std::fabs(fvec[4*b + q]));
      }
      if (xcts.tune_virial) {
        fvec[4*sks.n] = (sd.m_komar - sd.m_adm) / std::max(sd.m_adm, 1.0);
        mx = std::max(mx, std::fabs(fvec[4*sks.n]));
      }
      return mx;
    };

    // Parameterize BHs by (M_bg, chi_bg[0..2]) + optional om_frame[2], rescaling rplus/rexc/rstuff + domain
    std::vector<Real> p_cur(npar, 0.0), p_prev(npar, 0.0), f_cur, f_prev;
    for (int b = 0; b < sks.n; ++b) {
      p_cur[4*b + 0] = sks.bh[b].mass;
      const Real inv_m = 1.0 / std::max(sks.bh[b].mass, Real(1.0e-12));
      for (int a = 0; a < 3; ++a) { p_cur[4*b + 1 + a] = sks.bh[b].spin[a] * inv_m; }
    }
    if (xcts.tune_virial) { p_cur[4*sks.n] = om_frame[2]; }

    std::vector<Real> B0(npar * npar, 0.0), B(npar * npar, 0.0);
    for (int b = 0; b < sks.n; ++b) {
      B0[(4*b + 0) * npar + (4*b + 0)] = 1.15;
      for (int a = 0; a < 3; ++a) {
        B0[(4*b + 1 + a) * npar + (4*b + 1 + a)] = 1.10;
      }
    }
    if (xcts.tune_virial) {
      const Real om_mag = std::max(std::fabs(om_frame[2]), 1.0e-5);
      B0[(4*sks.n) * npar + (4*sks.n)] = (om_frame[2] >= 0.0) ? (1.0 / om_mag) : (-1.0 / om_mag);
    }
    B = B0;

    auto solve_dense = [&](const std::vector<Real> &A_in, const std::vector<Real> &rhs_in,
                           std::vector<Real> &x_out) -> bool {
      std::vector<Real> A = A_in;
      std::vector<Real> rhs = rhs_in;
      x_out.assign(npar, 0.0);
      for (int col = 0; col < npar; ++col) {
        int piv = col;
        Real mx = std::fabs(A[col * npar + col]);
        for (int row = col + 1; row < npar; ++row) {
          const Real v = std::fabs(A[row * npar + col]);
          if (v > mx) { mx = v; piv = row; }
        }
        if (mx < 1.0e-12) return false;
        if (piv != col) {
          for (int k = col; k < npar; ++k) std::swap(A[col * npar + k], A[piv * npar + k]);
          std::swap(rhs[col], rhs[piv]);
        }
        const Real inv_diag = 1.0 / A[col * npar + col];
        for (int row = col + 1; row < npar; ++row) {
          const Real fac = A[row * npar + col] * inv_diag;
          for (int k = col; k < npar; ++k) A[row * npar + k] -= fac * A[col * npar + k];
          rhs[row] -= fac * rhs[col];
        }
      }
      for (int row = npar - 1; row >= 0; --row) {
        Real s = rhs[row];
        for (int k = row + 1; k < npar; ++k) s -= A[row * npar + k] * x_out[k];
        x_out[row] = s / A[row * npar + row];
      }
      return true;
    };

    const Real r_trans_init = dom.r_trans;
    auto apply_control_params = [&](std::vector<Real> &pvec) {
      for (int b = 0; b < sks.n; ++b) {
        const Real m_floor = 0.1 * std::max(target[4*b + 0], Real(1.0e-4));
        sks.bh[b].mass = std::max(pvec[4*b + 0], m_floor);
        Real chib[3] = {pvec[4*b + 1], pvec[4*b + 2], pvec[4*b + 3]};
        Real chi2 = chib[0]*chib[0] + chib[1]*chib[1] + chib[2]*chib[2];
        const Real chi_max = 0.995;
        if (chi2 > chi_max * chi_max) {
          const Real sc = chi_max / std::sqrt(chi2);
          for (int a = 0; a < 3; ++a) chib[a] *= sc;
          chi2 = chi_max * chi_max;
        }
        sks.bh[b].rplus = sks.bh[b].mass * (1.0 + std::sqrt(std::max(1.0 - chi2, 1.0e-12)));
        sks.bh[b].rexc = xcts.bh_data[13 * b + 11] * sks.bh[b].rplus;
        sks.bh[b].rstuff = xcts.bh_data[13 * b + 12] * sks.bh[b].rplus;
        const Real denom_om = 2.0 * sks.bh[b].mass * sks.bh[b].rplus;
        for (int a = 0; a < 3; ++a) {
          sks.bh[b].spin[a] = sks.bh[b].mass * chib[a];
          sks.bh[b].om_h[a] = sks.bh[b].spin[a] / denom_om;
        }
        pvec[4*b + 0] = sks.bh[b].mass;
        for (int a = 0; a < 3; ++a) pvec[4*b + 1 + a] = chib[a];
      }
      if (xcts.tune_virial) { om_frame[2] = pvec[4*sks.n]; }
      SpecDomain dom_new;
      BuildSpecDomain(sks, has_compact_matter, matter_x, matter_sigma,
                      xcts.spec_n, xcts.spec_nshells, xcts.spec_href, xcts.spec_rout, dom_new,
                      r_trans_init);
      if (dom_new.levels[fine_l].n_elem != ne) {
        SpecFatal("Control loop domain topology changed unexpectedly");
      }
      dom = std::move(dom_new);
      InitPartLocCache(dom, sks, om_frame, adot_frame, cm_frame, bg_vel_shift, sparts);
      for (int l = 0; l < n_lvl; ++l) {
        PrecomputeLevelBackground(sks, om_frame, adot_frame, cm_frame, bg_vel_shift, dom, l, sts[l]);
      }
    };

    auto print_ctrl_line = [&](const char *tag, const Real perr, const Real itol, const bool show_tol) {
      if (global_variable::my_rank != 0) return;
      std::cout << "  [XCTS Control " << tag << "] max_param_err=" << perr;
      if (show_tol) std::cout << " conv=" << converged << " inner_tol=" << itol;
      std::cout << " virial=" << sdiag.virial;
      for (int b = 0; b < sks.n; ++b) {
        const Real chibz = sks.bh[b].spin[2] / std::max(sks.bh[b].mass, Real(1.0e-12));
        std::cout << " | BH" << b << "(m=" << sks.bh[b].mass << ",chibz=" << chibz
                  << ",Mch=" << sdiag.hor_mch[b] << ",chiz=" << sdiag.hor_chi[b][2] << ")";
      }
      std::cout << std::endl;
    };

    Real ctrl_err = read_err(sdiag, f_cur);
    print_ctrl_line("init", ctrl_err, xcts.tol, false);

    int ct_done = 0;
    for (int ct = 0; ct < xcts.tune_maxit && ctrl_err > xcts.tune_tol; ++ct) {
      if (ct >= 1) {
        std::vector<Real> dp(npar, 0.0), df(npar, 0.0), Bdp(npar, 0.0);
        Real dp2 = 0.0;
        for (int k = 0; k < npar; ++k) {
          dp[k] = p_cur[k] - p_prev[k];
          df[k] = f_cur[k] - f_prev[k];
          dp2 += dp[k] * dp[k];
        }
        if (dp2 > 1.0e-24) {
          for (int i = 0; i < npar; ++i) {
            Real s = 0.0;
            for (int j = 0; j < npar; ++j) s += B[i * npar + j] * dp[j];
            Bdp[i] = s;
          }
          const Real inv_dp2 = 1.0 / dp2;
          for (int i = 0; i < npar; ++i) {
            const Real corr = (df[i] - Bdp[i]) * inv_dp2;
            for (int j = 0; j < npar; ++j) B[i * npar + j] += corr * dp[j];
          }
        }
      }

      std::vector<Real> neg_f(npar, 0.0), step(npar, 0.0);
      Real fnorm2 = 0.0;
      for (int k = 0; k < npar; ++k) {
        neg_f[k] = -f_cur[k];
        fnorm2 += f_cur[k] * f_cur[k];
      }
      const Real fnorm = std::sqrt(fnorm2);
      bool ok = solve_dense(B, neg_f, step);
      Real snorm2 = 0.0;
      for (int k = 0; k < npar; ++k) snorm2 += step[k] * step[k];
      if (!ok || (fnorm > 0.0 && std::sqrt(snorm2) > 5.0 * fnorm)) {
        B = B0;
        solve_dense(B0, neg_f, step);
      }

      for (int b = 0; b < sks.n; ++b) {
        const Real mcap = 0.30 * sks.bh[b].mass;
        step[4*b + 0] = std::max(-mcap, std::min(mcap, step[4*b + 0]));
        for (int a = 0; a < 3; ++a) {
          step[4*b + 1 + a] = std::max(Real(-0.25), std::min(Real(0.25), step[4*b + 1 + a]));
        }
      }
      if (xcts.tune_virial) {
        const Real om_cap = 0.5 * std::max(std::fabs(om_frame[2]), 1.0e-4);
        step[4*sks.n] = std::max(-om_cap, std::min(om_cap, step[4*sks.n]));
      }

      p_prev = p_cur;
      f_prev = f_cur;
      const Real damp = (ct == 0) ? 0.9 : 1.0;
      for (int k = 0; k < npar; ++k) p_cur[k] += damp * step[k];
      apply_control_params(p_cur);

      const Real inner_tol = std::max(xcts.tol, std::min(1.0e-5, 0.01 * ctrl_err));
      converged = run_newton_solve(inner_tol, false);
      ComputeSpectralDiagnostics(sks, dom, fine_l, sts[fine_l], u_sol, v_frame_arr, sparts, sdiag);
      ctrl_err = read_err(sdiag, f_cur);
      ++ct_done;
      {
        char tagbuf[32];
        std::snprintf(tagbuf, sizeof(tagbuf), "iter %d", ct_done);
        print_ctrl_line(tagbuf, ctrl_err, inner_tol, true);
      }
      std::fprintf(fl, "# Control iter %d: max_param_err=%.3e, inner_tol=%.3e, virial=%.3e\n",
                   ct_done, ctrl_err, inner_tol, sdiag.virial);
    }
    if (ct_done > 0) {
      converged = run_newton_solve(xcts.tol, false);
      ComputeSpectralDiagnostics(sks, dom, fine_l, sts[fine_l], u_sol, v_frame_arr, sparts, sdiag);
      ctrl_err = read_err(sdiag, f_cur);
      print_ctrl_line("polish", ctrl_err, xcts.tol, true);
      std::fprintf(fl, "# Control polish: max_param_err=%.3e, virial=%.3e\n", ctrl_err, sdiag.virial);
    }
  }

  // ---- High-Order GPU Spectral -> AthenaK AMR Mesh Interpolation & Interior Turducken Stuffing!
  const Real om0 = om_frame[0], om1 = om_frame[1], om2 = om_frame[2];
  const Real cm0 = cm_frame[0], cm1 = cm_frame[1], cm2 = cm_frame[2];
  const Real vs0 = bg_vel_shift[0], vs1 = bg_vel_shift[1], vs2 = bg_vel_shift[2];
  auto elems_d = dom.elems_d;
  Spec1DRules r_f = sts[fine_l].rules;
  auto sz_d = sz;

  Kokkos::parallel_for("xcts_spec_to_amr",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, 0, 0, 0}, {nmb, n3, n2, n1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real x = sz_d(m).x1min + (i - is + 0.5) * sz_d(m).dx1;
    const Real y = sz_d(m).x2min + (j - js + 0.5) * sz_d(m).dx2;
    const Real z = sz_d(m).x3min + (k - ks + 0.5) * sz_d(m).dx3;
    const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};

    int owner = -1;
    Real r_ks = 1.0e300, gr[3];
    const Real ratio = (sks.n > 0) ? nrpic_sks::SksMinRadiusRatio(sks, x, y, z, owner, r_ks, gr) : 10.0;

    if (ratio >= 1.0) {
      // Exterior cell: exact GPU barycentric spectral interpolation!
      int e_pt = -1;
      Real xi_pt[3];
      Real u5[5] = {0, 0, 0, 0, 0}, du5[5][3];
      for (int c=0; c<5; ++c) for (int d=0; d<3; ++d) du5[c][d] = 0.0;
      if (FindElementAndXi(elems_d, ne, x, y, z, e_pt, xi_pt, -1)) {
        EvalSpectralAtXi(N_fine, r_f.xi, r_f.bary, elems_d(e_pt), u_sol, e_pt, xi_pt, u5, du5);
      }

      nrpic_sks::SksBgPoint bg;
      if (sks.n > 0) {
        nrpic_sks::SksEvalBackground(sks, x, y, z, bg);
      } else {
        for (int q=0; q<6; ++q) { bg.gdd[q] = (q==0||q==3||q==5)?1.0:0.0; bg.guu[q] = bg.gdd[q]; }
        bg.detg = 1.0; bg.trK = 0.0; bg.alp = 1.0;
        for (int a=0; a<3; ++a) {
          bg.bet[a] = 0.0;
          for (int q=0; q<6; ++q) bg.Gam[a][q] = 0.0;
          for (int b=0; b<3; ++b) bg.dbet[a][b] = 0.0;
        }
      }
      const Real psi = fmax(1.0 + u5[0], 1.0e-4);
      const Real p2 = psi * psi, p4 = p2 * p2, p7 = p4 * p2 * psi;
      const Real Phi = fmax(bg.alp + u5[1], 1.0e-4);
      const Real alp = Phi / psi;
      adm.alpha(m, k, j, i) = alp;
      for (int a = 0; a < 3; ++a) adm.beta_u(m, a, k, j, i) = bg.bet[a] + u5[2 + a];
      adm.psi4(m, k, j, i) = p4 * cbrt(bg.detg);
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) adm.g_dd(m, a, b, k, j, i) = p4 * bg.gdd[ix[a][b]];
      }

      const Real px = x - cm0, py = y - cm1, pz = z - cm2;
      const Real bcor[3] = {
        bg.bet[0] + vs0 + u5[2] + (om1*pz - om2*py) + adot_frame*px,
        bg.bet[1] + vs1 + u5[3] + (om2*px - om0*pz) + adot_frame*py,
        bg.bet[2] + vs2 + u5[4] + (om0*py - om1*px) + adot_frame*pz
      };
      const Real db[3][3] = {
        {bg.dbet[0][0] + du5[2][0], bg.dbet[0][1] + du5[3][0], bg.dbet[0][2] + du5[4][0]},
        {bg.dbet[1][0] + du5[2][1], bg.dbet[1][1] + du5[3][1], bg.dbet[1][2] + du5[4][1]},
        {bg.dbet[2][0] + du5[2][2], bg.dbet[2][1] + du5[3][2], bg.dbet[2][2] + du5[4][2]}
      };
      const Real vf_d[3][3] = {
        {adot_frame, om2, -om1},
        {-om2, adot_frame, om0},
        {om1, -om0, adot_frame}
      };
      const Real dguu[6] = {
        bg.guu[0] - 1.0, bg.guu[1], bg.guu[2],
        bg.guu[3] - 1.0, bg.guu[4], bg.guu[5] - 1.0
      };
      Real Db[3][3];
      for (int a=0; a<3; ++a) for (int b=0; b<3; ++b) {
        Real s = db[a][b];
        for (int l=0; l<3; ++l) s += bg.Gam[b][ix[a][l]] * bcor[l];
        Db[a][b] = s;
      }
      const Real div_b = Db[0][0] + Db[1][1] + Db[2][2];
      Real Buu[6];
      for (int a=0; a<3; ++a) for (int b=a; b<3; ++b) {
        Real v = -2.0 * adot_frame * dguu[ix[a][b]] - (2.0/3.0)*bg.guu[ix[a][b]]*div_b;
        for (int q=0; q<3; ++q) {
          v += bg.guu[ix[a][q]]*Db[q][b] + bg.guu[ix[b][q]]*Db[q][a]
             + dguu[ix[a][q]]*vf_d[q][b] + dguu[ix[b][q]]*vf_d[q][a];
        }
        Buu[ix[a][b]] = v;
      }
      const Real mu = p7 / (2.0 * Phi);
      for (int a=0; a<3; ++a) for (int b=a; b<3; ++b) {
        Real Aij = 0.0;
        for (int p=0; p<3; ++p) for (int q=0; q<3; ++q) {
          Aij += bg.gdd[ix[a][p]] * bg.gdd[ix[b][q]] * Buu[ix[p][q]];
        }
        adm.vK_dd(m, a, b, k, j, i) = (mu * Aij) / p2 + (1.0/3.0)*p4*bg.gdd[ix[a][b]]*bg.trK;
      }
    } else if (owner >= 0) {
      // Interior cell (r_KS < r_exc): intersect horizon surface along n_hat,
      // evaluate EXACT spectral U & dU at x_surf, smoothly extrapolate inward & apply C^4 Turducken!
      const nrpic_sks::SksBH &bh = sks.bh[owner];
      const Real gnorm = sqrt(fmax(gr[0]*gr[0] + gr[1]*gr[1] + gr[2]*gr[2], 1.0e-30));
      const Real sdir[3] = {gr[0]/gnorm, gr[1]/gnorm, gr[2]/gnorm};

      Real xs[3] = {x, y, z}, d_in = 0.0;
      for (int it = 0; it < 6; ++it) {
        Real gri[3];
        const Real rk = nrpic_sks::SksRadiusAndGrad(bh, xs[0], xs[1], xs[2], gri);
        const Real dr = gri[0]*sdir[0] + gri[1]*sdir[1] + gri[2]*sdir[2];
        const Real stp = (bh.rexc - rk) / fmax(dr, 1.0e-12);
        d_in -= stp;
        for (int a=0; a<3; ++a) xs[a] += stp * sdir[a];
        if (fabs(stp) < 1.0e-12 * bh.rexc) break;
      }
      d_in = fmax(d_in, 0.0);

      int e_s = -1;
      Real xi_s[3];
      Real us5[5] = {0,0,0,0,0}, dus5[5][3];
      for (int c=0; c<5; ++c) for (int a=0; a<3; ++a) dus5[c][a] = 0.0;
      if (FindElementAndXi(elems_d, ne, xs[0], xs[1], xs[2], e_s, xi_s, -1)) {
        EvalSpectralAtXi(N_fine, r_f.xi, r_f.bary, elems_d(e_s), u_sol, e_s, xi_s, us5, dus5);
      }
      const Real damp = exp(-(d_in * d_in) / (bh.rexc * bh.rexc));
      Real U_cont[5], dUc[5][3];
      for (int c=0; c<5; ++c) {
        const Real slp = dus5[c][0]*sdir[0] + dus5[c][1]*sdir[1] + dus5[c][2]*sdir[2];
        U_cont[c] = damp * (us5[c] - slp * d_in / (1.0 + 2.0 * d_in / bh.rexc));
        for (int a=0; a<3; ++a) dUc[c][a] = damp * dus5[c][a];
      }

      const Real r_floor = 0.35 * bh.rplus;
      Real xe = x, ye = y, ze = z;
      if (r_ks < r_floor) {
        const Real dx0 = x - bh.x[0], dy0 = y - bh.x[1], dz0 = z - bh.x[2];
        const Real d0 = sqrt(dx0*dx0 + dy0*dy0 + dz0*dz0);
        if (d0 > 1.0e-8 * bh.rplus) {
          xe = bh.x[0] + (dx0/d0)*fmax(d0, r_floor);
          ye = bh.x[1] + (dy0/d0)*fmax(d0, r_floor);
          ze = bh.x[2] + (dz0/d0)*fmax(d0, r_floor);
        } else {
          xe = bh.x[0] + r_floor; ye = bh.x[1]; ze = bh.x[2];
        }
      }
      nrpic_sks::SksBgPoint bg;
      nrpic_sks::SksEvalBackground(sks, xe, ye, ze, bg);
      const Real psi_c = fmax(1.0 + U_cont[0], 0.25);
      const Real p2_c = psi_c*psi_c, p4_c = p2_c*p2_c;
      const Real Phi_c = fmax(bg.alp + U_cont[1], 0.05);
      const Real alp_c = Phi_c / psi_c;
      Real g_c[6], K_c[6], bet_c[3];
      for (int q=0; q<6; ++q) g_c[q] = p4_c * bg.gdd[q];
      for (int a=0; a<3; ++a) bet_c[a] = bg.bet[a] + U_cont[2 + a];

      const Real px = xe - cm0, py = ye - cm1, pz = ze - cm2;
      const Real bcor[3] = {
        bet_c[0] + vs0 + (om1*pz - om2*py) + adot_frame*px,
        bet_c[1] + vs1 + (om2*px - om0*pz) + adot_frame*py,
        bet_c[2] + vs2 + (om0*py - om1*px) + adot_frame*pz
      };
      const Real db[3][3] = {
        {bg.dbet[0][0] + adot_frame + dUc[2][0], bg.dbet[0][1] + om2 + dUc[3][0], bg.dbet[0][2] - om1 + dUc[4][0]},
        {bg.dbet[1][0] - om2 + dUc[2][1], bg.dbet[1][1] + adot_frame + dUc[3][1], bg.dbet[1][2] + om0 + dUc[4][1]},
        {bg.dbet[2][0] + om1 + dUc[2][2], bg.dbet[2][1] - om0 + dUc[3][2], bg.dbet[2][2] + adot_frame + dUc[4][2]}
      };
      Real Db[3][3];
      for (int a=0; a<3; ++a) for (int b=0; b<3; ++b) {
        Real s = db[a][b];
        for (int l=0; l<3; ++l) s += bg.Gam[b][ix[a][l]] * bcor[l];
        Db[a][b] = s;
      }
      const Real div_b = Db[0][0] + Db[1][1] + Db[2][2];
      Real Buu[6];
      for (int a=0; a<3; ++a) for (int b=a; b<3; ++b) {
        Real v = -(2.0/3.0)*bg.guu[ix[a][b]]*div_b;
        for (int q=0; q<3; ++q) v += bg.guu[ix[a][q]]*Db[q][b] + bg.guu[ix[b][q]]*Db[q][a];
        Buu[ix[a][b]] = v;
      }
      const Real mu_c = (p4_c * p2_c * psi_c) / (2.0 * Phi_c);
      for (int a=0; a<3; ++a) for (int b=a; b<3; ++b) {
        Real Aij = 0.0;
        for (int p=0; p<3; ++p) for (int q=0; q<3; ++q) Aij += bg.gdd[ix[a][p]]*bg.gdd[ix[b][q]]*Buu[ix[p][q]];
        K_c[ix[a][b]] = (mu_c * Aij)/p2_c + (1.0/3.0)*p4_c*bg.gdd[ix[a][b]]*bg.trK;
      }

      const Real f_blend = (r_ks < bh.rstuff) ? nrpic_sks::PolyC4(r_ks / bh.rstuff) : 1.0;
      adm.alpha(m, k, j, i) = (1.0 - f_blend) * 0.25 + f_blend * alp_c;
      for (int a=0; a<3; ++a) adm.beta_u(m, a, k, j, i) = -(1.0 - f_blend)*bh.vel[a] + f_blend*bet_c[a];
      for (int a=0; a<3; ++a) for (int b=a; b<3; ++b) {
        const Real dab = (a == b) ? 1.0 : 0.0;
        adm.g_dd(m, a, b, k, j, i)  = (1.0 - f_blend)*dab + f_blend*g_c[ix[a][b]];
        adm.vK_dd(m, a, b, k, j, i) = f_blend * K_c[ix[a][b]];
      }
      const Real det_f = adm::SpatialDet(
          adm.g_dd(m,0,0,k,j,i), adm.g_dd(m,0,1,k,j,i), adm.g_dd(m,0,2,k,j,i),
          adm.g_dd(m,1,1,k,j,i), adm.g_dd(m,1,2,k,j,i), adm.g_dd(m,2,2,k,j,i));
      adm.psi4(m, k, j, i) = cbrt(fmax(det_f, 1.0e-12));
    }
  });
  Kokkos::fence();

  if (!xcts.keep_gauge) {
    par_for("xcts_spec_precoll", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      adm.alpha(m, k, j, i) = 1.0 / sqrt(fmax(adm.psi4(m, k, j, i), 1.0e-12));
      for (int a = 0; a < 3; ++a) adm.beta_u(m, a, k, j, i) = 0.0;
    });
  }

  // ---- Z4c Handoff & AthenaK Grid Constraints
  switch (ng) {
    case 2: pz4c->ADMToZ4c<2>(pmy_pack, nullptr); break;
    case 3: pz4c->ADMToZ4c<3>(pmy_pack, nullptr); break;
    case 4: pz4c->ADMToZ4c<4>(pmy_pack, nullptr); break;
  }
  if (pm->multilevel) (void)pz4c->RestrictU(nw_driver, 0);
  (void)pz4c->InitRecv(nw_driver, -1);
  (void)pz4c->SendU(nw_driver, 0);
  (void)pz4c->ClearSend(nw_driver, -1);
  (void)pz4c->ClearRecv(nw_driver, -1);
  (void)pz4c->RecvU(nw_driver, 0);
  (void)pz4c->Z4cBoundaryRHS(nw_driver, 0);
  if (pm->multilevel) (void)pz4c->Prolongate(nw_driver, 0);
  (void)pz4c->ApplyPhysicalBCs(nw_driver, 0);
  pz4c->Z4cToADM(pmy_pack);
  switch (ng) {
    case 2: pz4c->ADMConstraints<2>(pmy_pack); break;
    case 3: pz4c->ADMConstraints<3>(pmy_pack); break;
    case 4: pz4c->ADMConstraints<4>(pmy_pack); break;
  }

  // Evaluate exterior AthenaK AMR grid constraint norms outside r_exc
  Real amr_hmax = 0.0, amr_h2 = 0.0, amr_mmax = 0.0, amr_m2 = 0.0, amr_vol = 0.0;
  Kokkos::parallel_reduce("xcts_spec_amrc",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>({0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i,
                Real &lh, Real &lm, Real &lv, Real &mxh, Real &mxm) {
    const Real x = sz_d(m).x1min + (i - is + 0.5)*sz_d(m).dx1;
    const Real y = sz_d(m).x2min + (j - js + 0.5)*sz_d(m).dx2;
    const Real z = sz_d(m).x3min + (k - ks + 0.5)*sz_d(m).dx3;
    int ow = -1; Real rks = 0.0, gr[3];
    if (sks.n > 0 && nrpic_sks::SksMinRadiusRatio(sks, x, y, z, ow, rks, gr) < 1.0) return;
    const Real vol = sz_d(m).dx1 * sz_d(m).dx2 * sz_d(m).dx3;
    const Real hh = con.H(m, k, j, i), mm = sqrt(fabs(con.M(m, k, j, i)));
    lh += hh * hh * vol; lm += mm * mm * vol; lv += vol;
    mxh = fmax(mxh, fabs(hh)); mxm = fmax(mxm, mm);
  }, Kokkos::Sum<Real>(amr_h2), Kokkos::Sum<Real>(amr_m2), Kokkos::Sum<Real>(amr_vol),
     Kokkos::Max<Real>(amr_hmax), Kokkos::Max<Real>(amr_mmax));
  const Real amr_hrms = (amr_vol > 0.0) ? std::sqrt(amr_h2 / amr_vol) : 0.0;
  const Real amr_mrms = (amr_vol > 0.0) ? std::sqrt(amr_m2 / amr_vol) : 0.0;

  const double wall_s = total_timer.seconds();
  std::fprintf(fl, "# %s in %d Newton iters (%d FGMRES steps, %.3f s)\n",
               converged ? "CONVERGED" : "NOT CONVERGED", newton_tot, lin_tot, wall_s);
  std::fprintf(fl, "# Spectral constraints: max|H|=%.3e, rms_H=%.3e, max|M|=%.3e, rms_M=%.3e\n",
               sdiag.hmax, sdiag.hrms, sdiag.mmax, sdiag.mrms);
  std::fprintf(fl, "# AthenaK AMR constraints: max|H|=%.3e, rms_H=%.3e, max|M|=%.3e, rms_M=%.3e\n",
               amr_hmax, amr_hrms, amr_mmax, amr_mrms);
  for (int b = 0; b < sdiag.nbh; ++b) {
    std::fprintf(fl, "# Horizon %d: A_H=%.10f, M_irr=%.10f, M_Ch=%.10f, chi=(%.6e,%.6e,%.6e), max|theta+| %.3e\n",
                 b, sdiag.hor_area[b], sdiag.hor_mirr[b], sdiag.hor_mch[b],
                 sdiag.hor_chi[b][0], sdiag.hor_chi[b][1], sdiag.hor_chi[b][2], sdiag.hor_th_max[b]);
  }
  std::fprintf(fl, "# Asymptotic (R_out=%.1e M, J@%.1f M): M_ADM=%.10f, M_Komar=%.10f, virial=%.3e, "
                   "P_ADM=(%.6e,%.6e,%.6e), J_ADM=(%.6e,%.6e,%.6e)\n",
               dom.r_out, dom.r_trans, sdiag.m_adm, sdiag.m_komar, sdiag.virial,
               sdiag.p_adm[0], sdiag.p_adm[1], sdiag.p_adm[2],
               sdiag.j_adm[0], sdiag.j_adm[1], sdiag.j_adm[2]);
  std::fclose(fl);

  if (global_variable::my_rank == 0) {
    std::cout << "NRPIC XCTS SPECTRAL: " << (converged ? "CONVERGED" : "NOT CONVERGED")
              << " in " << newton_tot << " Newton iters (" << lin_tot << " FGMRES, "
              << wall_s << " s) | Spec rms_H=" << sdiag.hrms << " max|H|=" << sdiag.hmax
              << ", rms_M=" << sdiag.mrms << " max|M|=" << sdiag.mmax << std::endl;
    for (int b = 0; b < sdiag.nbh; ++b) {
      std::cout << "  Horizon " << b << ": M_Ch=" << sdiag.hor_mch[b]
                << " (M_irr=" << sdiag.hor_mirr[b] << "), chi=("
                << sdiag.hor_chi[b][0] << "," << sdiag.hor_chi[b][1] << "," << sdiag.hor_chi[b][2]
                << "), max|theta+|=" << sdiag.hor_th_max[b] << std::endl;
    }
    std::cout << "  Asymptotic (R_out=" << dom.r_out << " M, J@" << dom.r_trans << " M): M_ADM=" << sdiag.m_adm
              << ", M_K=" << sdiag.m_komar << ", virial=" << sdiag.virial
              << ", P_ADM=(" << sdiag.p_adm[0] << "," << sdiag.p_adm[1] << "," << sdiag.p_adm[2]
              << "), J_ADM=(" << sdiag.j_adm[0] << "," << sdiag.j_adm[1] << "," << sdiag.j_adm[2]
              << ")" << std::endl;
    std::cout << "  AthenaK AMR transfer: rms_H=" << amr_hrms << " (max " << amr_hmax
              << "), rms_M=" << amr_mrms << " (max " << amr_mmax << ")" << std::endl;
  }

  for (int l = 0; l < n_lvl; ++l) FreeLevelCuda(sts[l]);

  if (!converged && !xcts.skip_solve) {
    SpecFatal("Spectral XCTS solver did not reach xcts_tol (see " + flog + ")");
  }
}

}  // namespace particles
