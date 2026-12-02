#ifndef PARTICLES_NRPIC_XCTS_SPEC_HPP_
#define PARTICLES_NRPIC_XCTS_SPEC_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_xcts_spec.hpp
//! \brief Exact 1D forward-mode Dual1 arithmetic and Weak-Form Symmetric Interior Penalty
//! Discontinuous Galerkin (SIP-DG) XCTS flux/source/BC physics kernels.
//! Instantiated cleanly for both ScalarT = Real (nonlinear residual R(U)) and
//! ScalarT = Dual1 (exact analytical linearized Jacobian-vector product J(U) dU).

#include <cmath>

#include "athena.hpp"
#include "particles/nrpic_sks.hpp"
#include "particles/nrpic_xcts_spec_domain.hpp"

namespace particles {
namespace nrpic_xcts_spec {

//----------------------------------------------------------------------------------------
//! \struct Dual1
//! \brief 1D forward-mode dual number for exact analytic Frechet derivatives J(U) dU.

struct Dual1 {
  Real v, d;

  KOKKOS_INLINE_FUNCTION Dual1() : v(0.0), d(0.0) {}
  KOKKOS_INLINE_FUNCTION Dual1(const Real val) : v(val), d(0.0) {}
  KOKKOS_INLINE_FUNCTION Dual1(const Real val, const Real deriv) : v(val), d(deriv) {}
  KOKKOS_INLINE_FUNCTION Dual1 operator-() const { return Dual1(-v, -d); }
  KOKKOS_INLINE_FUNCTION Dual1& operator+=(const Dual1 &o) { v += o.v; d += o.d; return *this; }
  KOKKOS_INLINE_FUNCTION Dual1& operator-=(const Dual1 &o) { v -= o.v; d -= o.d; return *this; }
};

KOKKOS_INLINE_FUNCTION Dual1 operator+(const Dual1 &a, const Dual1 &b) {
  return Dual1(a.v + b.v, a.d + b.d);
}
KOKKOS_INLINE_FUNCTION Dual1 operator-(const Dual1 &a, const Dual1 &b) {
  return Dual1(a.v - b.v, a.d - b.d);
}
KOKKOS_INLINE_FUNCTION Dual1 operator*(const Dual1 &a, const Dual1 &b) {
  return Dual1(a.v * b.v, a.d * b.v + a.v * b.d);
}
KOKKOS_INLINE_FUNCTION Dual1 operator/(const Dual1 &a, const Dual1 &b) {
  const Real ib = 1.0 / b.v, ib2 = ib * ib;
  return Dual1(a.v * ib, (a.d * b.v - a.v * b.d) * ib2);
}
KOKKOS_INLINE_FUNCTION Dual1 operator+(const Real a, const Dual1 &b) { return Dual1(a) + b; }
KOKKOS_INLINE_FUNCTION Dual1 operator+(const Dual1 &a, const Real b) { return a + Dual1(b); }
KOKKOS_INLINE_FUNCTION Dual1 operator-(const Real a, const Dual1 &b) { return Dual1(a) - b; }
KOKKOS_INLINE_FUNCTION Dual1 operator-(const Dual1 &a, const Real b) { return a - Dual1(b); }
KOKKOS_INLINE_FUNCTION Dual1 operator*(const Real a, const Dual1 &b) { return Dual1(a) * b; }
KOKKOS_INLINE_FUNCTION Dual1 operator*(const Dual1 &a, const Real b) { return a * Dual1(b); }
KOKKOS_INLINE_FUNCTION Dual1 operator/(const Real a, const Dual1 &b) { return Dual1(a) / b; }
KOKKOS_INLINE_FUNCTION Dual1 operator/(const Dual1 &a, const Real b) {
  const Real ib = 1.0 / b;
  return Dual1(a.v * ib, a.d * ib);
}

KOKKOS_INLINE_FUNCTION Real DVal(const Real x) { return x; }
KOKKOS_INLINE_FUNCTION Real DDir(const Real) { return 0.0; }
KOKKOS_INLINE_FUNCTION Real DVal(const Dual1 &x) { return x.v; }
KOKKOS_INLINE_FUNCTION Real DDir(const Dual1 &x) { return x.d; }
KOKKOS_INLINE_FUNCTION Dual1 DMake(const Real v, const Real d) { return Dual1(v, d); }
template <typename ScalarT> KOKKOS_INLINE_FUNCTION ScalarT DFrom(const Real v, const Real d);
template <> KOKKOS_INLINE_FUNCTION Real DFrom<Real>(const Real v, const Real) { return v; }
template <> KOKKOS_INLINE_FUNCTION Dual1 DFrom<Dual1>(const Real v, const Real d) { return Dual1(v, d); }

KOKKOS_INLINE_FUNCTION Real ds_sqrt(const Real a) { return sqrt(fmax(a, 1.0e-300)); }
KOKKOS_INLINE_FUNCTION Dual1 ds_sqrt(const Dual1 &a) {
  const Real s = sqrt(fmax(a.v, 1.0e-300));
  const Real is = (a.v > 1.0e-300) ? (0.5 / s) : 0.0;
  return Dual1(s, a.d * is);
}
KOKKOS_INLINE_FUNCTION Real ds_max(const Real a, const Real b) { return fmax(a, b); }
KOKKOS_INLINE_FUNCTION Dual1 ds_max(const Dual1 &a, const Real b) {
  return (a.v >= b) ? a : Dual1(b, 0.0);
}
KOKKOS_INLINE_FUNCTION Real ds_min(const Real a, const Real b) { return fmin(a, b); }
KOKKOS_INLINE_FUNCTION Dual1 ds_min(const Dual1 &a, const Real b) {
  return (a.v <= b) ? a : Dual1(b, 0.0);
}

//----------------------------------------------------------------------------------------
//! \struct SpecNodeBg, SpecHorBg & SpecVarParticle
//! \brief Precomputed geometric background & particle Gaussian source descriptors.

struct SpecNodeBg {
  Real gdd[6];       // bar_gamma_ij (xx, xy, xz, yy, yz, zz)
  Real guu[6];       // bar_gamma^ij
  Real dgdd[3][6];   // d_a bar_gamma_ij
  Real Gam[3][6];    // bar_Gamma^c_{ab}
  Real sbg;          // sqrt(det bar_gamma)
  Real alp;          // alpha_bg
  Real bet[3];       // beta_bg^i
  Real dbet[3][3];   // d_k beta_bg^i
  Real b_cor0[3];    // beta_bg + bg_vel_shift + (omega x dx) + adot*dx
  Real B_frame0[6];  // exact curved-space conformal Killing frame term (dguu * vf_d)
  Real trK;          // K
  Real dK[3];        // d_k K
  Real barR;         // conformal Ricci scalar bar_R
  Real lap_alp;      // bar_D^2 alpha_bg
};

struct SpecHorBg {
  Real s_up[3];      // unit conformal outward normal bar_s^i into domain (bar_gamma_ij s^i s^j = 1)
  Real div_s;        // conformal divergence bar_D_i bar_s^i
  Real ell_n;        // sqrt(n_dom . bar_gamma^{-1} . n_dom) > 0
  Real h_rot_inert[3]; // boosted/corotating horizon null generator 3-velocity shift on S = r_exc
};

constexpr int kMaxSpecParticles = 32;
struct SpecVarParticle {
  Real x[3];         // center position
  Real u[3];         // covariant u_i
  Real v_coord[3];   // coordinate cloud velocity (alp/W u^i - beta^i) at x_p
  Real dv_coord[3];  // directional derivative of v_coord for Dual1 ApplyJvp
  Real mass;         // bare particle mass m_p
  Real sigma;        // Gaussian cloud width
  Real w_norm;       // (2 pi sigma^2)^{-3/2}
  Real lam;          // horizon blend (1 away from horizon, 0 inside horizon)
  Real dlam;         // directional derivative of lam for Dual1 ApplyJvp
};

//! Evaluate densitized matter (sqrt(gamma)*E, sqrt(gamma)*S_i, sqrt(gamma)*gamma^{ij}S_{ij})
//! at point (x, y, z) for current (psi, Phi, beta_inert) with exact Dual1 dependence.
template <typename ScalarT>
KOKKOS_INLINE_FUNCTION
void EvalMatterTilde(const SpecNodeBg &bg, const Real x, const Real y, const Real z,
                     const Real fixed_mt[5], const bool use_var,
                     const SpecVarParticle parts[kMaxSpecParticles], const int nparts,
                     const ScalarT &psi, const ScalarT &Phi, const ScalarT bet_inert[3],
                     ScalarT &E_t, ScalarT S_t[3], ScalarT &Str_t) {
  if (!use_var || nparts <= 0) {
    E_t = ScalarT(fixed_mt[0]);
    S_t[0] = ScalarT(fixed_mt[1]);
    S_t[1] = ScalarT(fixed_mt[2]);
    S_t[2] = ScalarT(fixed_mt[3]);
    Str_t = ScalarT(fixed_mt[4]);
    return;
  }
  E_t = ScalarT(0.0);
  S_t[0] = S_t[1] = S_t[2] = ScalarT(0.0);
  Str_t = ScalarT(0.0);
  const ScalarT p2 = psi * psi;
  const ScalarT p4 = p2 * p2;
  const ScalarT ip4 = ScalarT(1.0) / p4;
  const ScalarT alp = Phi / psi;
  const ScalarT ialp = ScalarT(1.0) / alp;
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};

  for (int p = 0; p < nparts; ++p) {
    const SpecVarParticle &pt = parts[p];
    const Real dx = x - pt.x[0], dy = y - pt.x[1], dz = z - pt.x[2];
    const Real r2 = dx*dx + dy*dy + dz*dz;
    const Real inv2s2 = 0.5 / (pt.sigma * pt.sigma);
    if (r2 * inv2s2 > 50.0) continue;
    const Real ws = pt.mass * pt.w_norm * exp(-r2 * inv2s2);
    const ScalarT vc0 = DFrom<ScalarT>(pt.v_coord[0], pt.dv_coord[0]);
    const ScalarT vc1 = DFrom<ScalarT>(pt.v_coord[1], pt.dv_coord[1]);
    const ScalarT vc2 = DFrom<ScalarT>(pt.v_coord[2], pt.dv_coord[2]);
    const ScalarT lam_s = DFrom<ScalarT>(pt.lam, pt.dlam);

    if (pt.lam > 0.0 || pt.dlam != 0.0) {
      const ScalarT Vx = (vc0 + bet_inert[0]) * ialp;
      const ScalarT Vy = (vc1 + bet_inert[1]) * ialp;
      const ScalarT Vz = (vc2 + bet_inert[2]) * ialp;
      const ScalarT bx = bg.gdd[0]*Vx + bg.gdd[1]*Vy + bg.gdd[2]*Vz;
      const ScalarT by = bg.gdd[1]*Vx + bg.gdd[3]*Vy + bg.gdd[4]*Vz;
      const ScalarT bz = bg.gdd[2]*Vx + bg.gdd[4]*Vy + bg.gdd[5]*Vz;
      const ScalarT Vdx = p4 * bx, Vdy = p4 * by, Vdz = p4 * bz;
      const ScalarT V2 = ds_max(ds_min(Vx*Vdx + Vy*Vdy + Vz*Vdz, 0.96), 0.0);
      const ScalarT W = ScalarT(1.0) / ds_sqrt(ScalarT(1.0) - V2);
      const ScalarT mw = (lam_s * ws) * W;
      E_t   = E_t   + mw;
      S_t[0] = S_t[0] + mw * Vdx;
      S_t[1] = S_t[1] + mw * Vdy;
      S_t[2] = S_t[2] + mw * Vdz;
      Str_t = Str_t + mw * V2;
    }
    if (pt.lam < 1.0 || pt.dlam != 0.0) {
      Real b2 = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) { b2 += bg.guu[ix[a][b]] * pt.u[a] * pt.u[b]; }
      }
      const ScalarT p_sq = ds_max(ip4 * b2, 0.0);
      const ScalarT Wc = ds_sqrt(ScalarT(1.0) + p_sq);
      const ScalarT mwc = (ScalarT(1.0) - lam_s) * ws;
      E_t   = E_t   + mwc * Wc;
      S_t[0] = S_t[0] + mwc * pt.u[0];
      S_t[1] = S_t[1] + mwc * pt.u[1];
      S_t[2] = S_t[2] + mwc * pt.u[2];
      Str_t = Str_t + mwc * (p_sq / Wc);
    }
  }
}

//----------------------------------------------------------------------------------------
//! \brief Exact XCTS fluxes F[5][3], conformal symmetric Abar^{ab} and sources S[5].

template <typename ScalarT>
KOKKOS_INLINE_FUNCTION
void EvalXctsFluxAndAbar(const SpecNodeBg &bg, const ScalarT u[5], const ScalarT du[5][3],
                         ScalarT F[5][3], ScalarT A_uu[6], ScalarT &A2,
                         ScalarT &psi_out, ScalarT &Phi_out, ScalarT bcor_out[3]) {
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  const ScalarT psi = ds_max(ScalarT(1.0) + u[0], 1.0e-4);
  const ScalarT Phi = ds_max(ScalarT(bg.alp) + u[1], 1.0e-4);
  psi_out = psi;
  Phi_out = Phi;

  for (int a = 0; a < 3; ++a) { bcor_out[a] = ScalarT(bg.b_cor0[a]) + u[2 + a]; }

  // 0 & 1 fluxes: sqrt(bar_g) * bar_g^{jk} d_k u_{0,1}
  for (int j = 0; j < 3; ++j) {
    ScalarT f0 = ScalarT(0.0), f1 = ScalarT(0.0);
    for (int k = 0; k < 3; ++k) {
      const Real gk = bg.sbg * bg.guu[ix[j][k]];
      f0 = f0 + gk * du[0][k];
      f1 = f1 + gk * du[1][k];
    }
    F[0][j] = f0;
    F[1][j] = f1;
  }

  // Covariant derivative bar_D_k beta^b (frame gradient handled cancellation-free via B_frame0)
  ScalarT Db[3][3];
  for (int k = 0; k < 3; ++k) {
    for (int b = 0; b < 3; ++b) {
      ScalarT v = ScalarT(bg.dbet[k][b]) + du[2 + b][k];
      for (int l = 0; l < 3; ++l) {
        v = v + bg.Gam[b][ix[k][l]] * bcor_out[l];
      }
      Db[k][b] = v;
    }
  }
  const ScalarT div_b = Db[0][0] + Db[1][1] + Db[2][2];
  const ScalarT p2 = psi * psi, p4 = p2 * p2, p7 = p4 * p2 * psi;
  const ScalarT mu = p7 / (ScalarT(2.0) * Phi);

  for (int a = 0; a < 3; ++a) {
    for (int b = a; b < 3; ++b) {
      const int ab = ix[a][b];
      ScalarT B_ab = ScalarT(bg.B_frame0[ab]) - ScalarT(2.0 / 3.0) * bg.guu[ab] * div_b;
      for (int k = 0; k < 3; ++k) {
        B_ab = B_ab + bg.guu[ix[a][k]] * Db[k][b] + bg.guu[ix[b][k]] * Db[k][a];
      }
      A_uu[ab] = mu * B_ab;
    }
  }

  ScalarT A_mix[3][3];
  for (int a = 0; a < 3; ++a) {
    for (int j = 0; j < 3; ++j) {
      ScalarT A_aj = ScalarT(0.0);
      for (int b = 0; b < 3; ++b) { A_aj = A_aj + bg.gdd[ix[a][b]] * A_uu[ix[b][j]]; }
      A_mix[a][j] = A_aj;
      F[2 + a][j] = bg.sbg * A_aj;
    }
  }
  A2 = ScalarT(0.0);
  for (int a = 0; a < 3; ++a) {
    for (int j = 0; j < 3; ++j) {
      A2 = A2 + A_mix[a][j] * A_mix[j][a];
    }
  }
}

template <typename ScalarT>
KOKKOS_INLINE_FUNCTION
void EvalXctsSource(const SpecNodeBg &bg, const Real x, const Real y, const Real z,
                    const Real fixed_mt[5], const bool use_var,
                    const SpecVarParticle parts[kMaxSpecParticles], const int nparts,
                    const ScalarT &psi, const ScalarT &Phi, const ScalarT bcor[3],
                    const ScalarT A_uu[6], const ScalarT &A2, const Real v_frame[3],
                    ScalarT S[5]) {
  const ScalarT p2 = psi * psi, p4 = p2 * p2, p5 = p4 * psi, p6 = p4 * p2, p7 = p6 * psi;
  const ScalarT p8 = p4 * p4;
  ScalarT bet_inert[3];
  for (int a = 0; a < 3; ++a) { bet_inert[a] = bcor[a] - v_frame[a]; }

  ScalarT E_t, St[3], Str_t;
  EvalMatterTilde(bg, x, y, z, fixed_mt, use_var, parts, nparts, psi, Phi, bet_inert,
                  E_t, St, Str_t);
  const Real isbg = 1.0 / bg.sbg;
  const ScalarT Em  = (E_t   / p6) * isbg;
  const ScalarT S_m = (Str_t / p6) * isbg;

  // S_0 = sqrt(bar_g) * [ 1/8 barR psi + 1/12 K^2 psi^5 - 1/8 A^2 psi^-7 - 2 pi psi^5 Em ]
  S[0] = bg.sbg * (ScalarT(0.125 * bg.barR) * psi
                   + ScalarT((1.0 / 12.0) * bg.trK * bg.trK) * p5
                   - ScalarT(0.125) * (A2 / p7)
                   - ScalarT(2.0 * M_PI) * p5 * Em);

  // S_1 = sqrt(bar_g) * [ -lap_alp + Phi*(1/8 barR + 5/12 psi^4 K^2 + 7/8 A^2 psi^-8 + 2pi psi^4 (Em+2Sm)) + psi^5 b.dK ]
  const ScalarT b_dK = bcor[0]*bg.dK[0] + bcor[1]*bg.dK[1] + bcor[2]*bg.dK[2];
  S[1] = bg.sbg * (ScalarT(-bg.lap_alp)
                   + Phi * (ScalarT(0.125 * bg.barR)
                            + ScalarT((5.0 / 12.0) * bg.trK * bg.trK) * p4
                            + ScalarT(0.875) * (A2 / p8)
                            + ScalarT(2.0 * M_PI) * p4 * (Em + ScalarT(2.0) * S_m))
                   + p5 * b_dK);

  // S_{2+a} = sqrt(bar_g) * [ +0.5 * (d_a bar_g_{bc}) A^{bc} + psi^6 * (2/3 d_a K + 8 pi S_a) ]
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  for (int a = 0; a < 3; ++a) {
    ScalarT gam_A = ScalarT(0.0);
    for (int b = 0; b < 3; ++b) {
      for (int c = 0; c < 3; ++c) {
        gam_A = gam_A + bg.dgdd[a][ix[b][c]] * A_uu[ix[b][c]];
      }
    }
    const ScalarT Sa = (St[a] / p6) * isbg;
    S[2 + a] = bg.sbg * (ScalarT(0.5) * gam_A
                         + p6 * (ScalarT((2.0 / 3.0) * bg.dK[a]) + ScalarT(8.0 * M_PI) * Sa));
  }
}

//! Applies exact symmetric principal tensor G^{jk}_{alpha, beta}(n_j, delta_u_beta) -> q^k_alpha
//! and coercive normal penalty matrix C_{alpha, beta}(n) * delta_u_beta -> p_alpha.
template <typename ScalarT>
KOKKOS_INLINE_FUNCTION
void EvalSipAdjointAndPenalty(const SpecNodeBg &bg, const Real nhat[3],
                              const ScalarT &psi, const ScalarT &Phi,
                              const ScalarT du_jump[5],
                              ScalarT q_adj[5][3], ScalarT pen_vec[5]) {
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  const ScalarT p2 = psi * psi, p4 = p2 * p2, p7 = p4 * p2 * psi;
  const ScalarT mu = p7 / (ScalarT(2.0) * Phi);
  const Real smu_sbg = bg.sbg;

  Real gn[3] = {0.0, 0.0, 0.0};
  Real n_ginv_n = 0.0;
  for (int k = 0; k < 3; ++k) {
    for (int j = 0; j < 3; ++j) { gn[k] += bg.guu[ix[j][k]] * nhat[j]; }
    n_ginv_n += nhat[k] * gn[k];
  }

  for (int k = 0; k < 3; ++k) {
    q_adj[0][k] = (smu_sbg * gn[k]) * du_jump[0];
    q_adj[1][k] = (smu_sbg * gn[k]) * du_jump[1];
  }
  pen_vec[0] = (smu_sbg * n_ginv_n) * du_jump[0];
  pen_vec[1] = (smu_sbg * n_ginv_n) * du_jump[1];

  // Shift block: G^{jk}_{ab} = sbg * mu * (g_{ab} g^{jk} + delta^j_b delta^k_a - 2/3 delta^j_a delta^k_b)
  // Contract with n_j du_b:
  ScalarT n_dot_du = ScalarT(0.0);
  for (int j = 0; j < 3; ++j) { n_dot_du = n_dot_du + nhat[j] * du_jump[2 + j]; }
  for (int a = 0; a < 3; ++a) {
    ScalarT g_du_a = ScalarT(0.0);
    for (int b = 0; b < 3; ++b) { g_du_a = g_du_a + bg.gdd[ix[a][b]] * du_jump[2 + b]; }
    for (int k = 0; k < 3; ++k) {
      const ScalarT term1 = gn[k] * g_du_a;
      const ScalarT term2 = (a == k) ? n_dot_du : ScalarT(0.0);
      const ScalarT term3 = -ScalarT(2.0 / 3.0) * nhat[a] * du_jump[2 + k];
      q_adj[2 + a][k] = (smu_sbg * mu) * (term1 + term2 + term3);
    }
    pen_vec[2 + a] = (smu_sbg * mu) * (n_ginv_n * g_du_a + ScalarT(1.0 / 3.0) * nhat[a] * n_dot_du);
  }
}

//! Exact apparent-horizon boundary condition fluxes/targets on kFaceHorizon:
//!   - alpha = 0 (psi): Natural Robin BC F_H_psi = +ell_n * sqrt(bar_g) * (-1/4 psi div_s + 1/6 psi^3 K - 1/4 psi^-3 A_ss)
//!   - alpha = 1..4: Cook-Pfeiffer (or KS Dirichlet) targets g_D[1..4]
template <typename ScalarT>
KOKKOS_INLINE_FUNCTION
void EvalHorizonBC(const SpecNodeBg &bg, const SpecHorBg &hb, const int ah_bc,
                   const ScalarT &psi, const ScalarT &Phi, const ScalarT bcor[3],
                   const ScalarT A_uu[6], const ScalarT u[5], const Real v_frame[3],
                   ScalarT &robin_flux_psi, ScalarT gD_1to4[4], ScalarT &theta_plus) {
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  ScalarT s_cov[3] = {ScalarT(0.0), ScalarT(0.0), ScalarT(0.0)};
  for (int i = 0; i < 3; ++i) {
    for (int j = 0; j < 3; ++j) { s_cov[i] = s_cov[i] + bg.gdd[ix[i][j]] * hb.s_up[j]; }
  }
  ScalarT Ass = ScalarT(0.0);
  for (int k = 0; k < 3; ++k) {
    for (int l = 0; l < 3; ++l) { Ass = Ass + s_cov[k] * s_cov[l] * A_uu[ix[k][l]]; }
  }
  const ScalarT p3 = psi * psi * psi;
  // Wait: caller evaluates theta_+ directly when computing diagnostics; here Neumann target for
  // +int_f v_0 (s^k d_k psi) * ell_n * sqrt(bar_g) dS:
  // s^k d_k psi = -1/4 psi div_s + 1/6 psi^3 K - 1/4 psi^-3 Ass
  const ScalarT s_dpsi_target = -ScalarT(0.25 * hb.div_s) * psi
                                + ScalarT((1.0 / 6.0) * bg.trK) * p3
                                - ScalarT(0.25) * (Ass / p3);
  robin_flux_psi = (bg.sbg * hb.ell_n) * s_dpsi_target;
  theta_plus = ScalarT(0.0); // filled cleanly by surface diagnostic with true s^k d_k psi

  if (ah_bc == 1) {
    // Homogeneous KS-Dirichlet U[1..4] = 0
    for (int q = 0; q < 4; ++q) { gD_1to4[q] = ScalarT(0.0); }
    return;
  }

  // Cook-Pfeiffer BC:
  //   delta_Phi = alpha_bg * delta_psi  (so alpha == alpha_bg on r = r_exc)
  //   beta_inert^a = (Phi/psi^3) s_up^a - h_rot_inert^a  => U[2+a] = (Phi/psi^3) s_up^a - h_rot_inert^a - bet_bg^a
  gD_1to4[0] = bg.alp * u[0];
  const ScalarT lap_fac = Phi / p3;
  for (int a = 0; a < 3; ++a) {
    gD_1to4[1 + a] = lap_fac * hb.s_up[a] - ScalarT(hb.h_rot_inert[a] + bg.bet[a]);
  }
  (void)bcor; (void)v_frame;
}

}  // namespace nrpic_xcts_spec
}  // namespace particles

#endif  // PARTICLES_NRPIC_XCTS_SPEC_HPP_
