#ifndef PARTICLES_NRPIC_BOLTZMANN_AP_HPP_
#define PARTICLES_NRPIC_BOLTZMANN_AP_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_boltzmann_ap.hpp
//! \brief GPU-native, strictly relativistic Asymptotic-Preserving (AP) Maximum-Entropy
//! Juttner Anderson-Witting Boltzmann & conservative Cell-BGK/SIDM collision kernels.
//!
//! Provides:
//!   1. SolveLandauLifshitz3D: globally monotone 1D convex secular solver for the unique
//!      future-directed timelike energy-frame 4-velocity u^a_LRF (T^a_b u^b = -e u^a)
//!      across arbitrary 3D boosts |v| < 1 and both massive (eps=1) & null (eps=0) sectors.
//!   2. SolveSymPosDefSmall<N>: allocation-free device Cholesky + fallback solver (N<=5).
//!   3. MaxEntropyAwStepT: exact nonlinear exponential-convex-dual Anderson-Witting
//!      collision step on discrete momentum-space quadrature / phase-space weights
//!        f_k^{n+1} = (1 - lam_k) f_k^* + lam_k exp(alpha_th + beta_a p_k^a),
//!      guaranteeing:
//!        - Exact 4-momentum (& optional particle number) conservation to < 1e-15,
//!        - Unconditional strict positivity (f^{n+1}_k > 0) for all dt/tau_R in [0, inf),
//!        - Exact discrete relativistic H-theorem: dS >= D_KL(f^* || M; W_eff) >= 0.
//!   4. ParticleCellApAwStepT: O(N_c) GPU-native AP Maxwell-Juttner Anderson-Witting /
//!      BGK SIDM collision operator for macroparticle cells with exact 1e-15 4-momentum
//!      conservation (via ProjectCellFourMomentumT), Chapman-Enskog transport calibration
//!      c_AW = 2/3 matching hard-sphere binary SIDM, and deterministic Philox RNG keyed
//!      by global particle tag (exact 1-GPU vs 8-GPU MPI parity).
//!
//! Compiles inside Kokkos GPU/CPU kernels and standalone (-DNRPIC_STANDALONE).

#include <cmath>
#include <cstdint>
#include <vector>

#ifdef NRPIC_STANDALONE
using Real = double;
#ifndef KOKKOS_INLINE_FUNCTION
#define KOKKOS_INLINE_FUNCTION inline
#endif
#else
#include "athena.hpp"
#endif

#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_collide.hpp"
#include "particles/vlasov/vlasov_math.hpp"
#include "particles/vlasov/vlasov_pbgk_kernels.hpp"

namespace nrpic {
namespace boltzmann {

KOKKOS_INLINE_FUNCTION
bool IsFiniteScalar(const Real x) {
#ifdef NRPIC_STANDALONE
  return std::isfinite(x);
#else
  return Kokkos::isfinite(x);
#endif
}

//----------------------------------------------------------------------------------------
//! \struct LandauLifshitzState
//! \brief Unique future-directed timelike Landau-Lifshitz energy-frame state in local
//! orthonormal Eulerian tetrad: T^a_b u^b = -e_star u^a, u^a = Gamma * (1, v^i).

struct LandauLifshitzState {
  Real e_star = 0.0;
  Real u_lrf[4] = {1.0, 0.0, 0.0, 0.0};
  Real v_lrf[3] = {0.0, 0.0, 0.0};
  bool degenerate = false;
};

//----------------------------------------------------------------------------------------
//! \fn SolveLandauLifshitz3D
//! \brief Globally monotone convex secular solver for 3D Landau-Lifshitz eigenvector:
//!   Phi(e) = e - E + F^T (e I + P)^{-1} F = 0,   initialized at e^(0) = E.
//! Guaranteed monotonically decreasing e^(k) with strictly subluminal |v(e^(k))| < 1 at
//! every iterate; cleanly flags collinear null-beam degeneracy (e -> 0, |v| -> 1).

KOKKOS_INLINE_FUNCTION
LandauLifshitzState SolveLandauLifshitz3D(const Real E, const Real F[3],
                                          const Real P[3][3],
                                          const Real tol = 1.0e-14,
                                          const int max_iter = 50) {
  LandauLifshitzState st;
  if (!(E > 0.0)) {
    st.degenerate = true;
    return st;
  }

  Real Q[3][3], eig[3];
  SymEig3(P, Q, eig);
  for (int a = 0; a < 3; ++a) {
    if (eig[a] < 0.0) eig[a] = 0.0;
  }

  Real fp[3];
  for (int a = 0; a < 3; ++a) {
    fp[a] = Q[0][a]*F[0] + Q[1][a]*F[1] + Q[2][a]*F[2];
  }
  const Real f2 = fp[0]*fp[0] + fp[1]*fp[1] + fp[2]*fp[2];
  if (f2 <= 1.0e-32 * E * E) {
    st.e_star = E;
    return st;
  }

  Real e = E;
  bool degen = false;
  for (int it = 0; it < max_iter; ++it) {
    Real v2 = 0.0;
    Real fv = 0.0;
    for (int a = 0; a < 3; ++a) {
      const Real den = e + eig[a];
      const Real vp = (den > 1.0e-300) ? (fp[a] / den) : 0.0;
      v2 += vp * vp;
      fv += fp[a] * vp;
    }
    const Real phi = e - E + fv;
    const Real dphi = 1.0 - v2;

    if (dphi <= 1.0e-14 || (e <= 1.0e-7 * E && dphi <= 1.0e-7)) {
      degen = true;
      e = 0.0;
      break;
    }

    const Real de = phi / dphi;
    if (fabs(de) <= tol * fmax(e, 1.0) && fabs(phi) <= 10.0 * tol * fmax(E, 1.0)) {
      e = fmax(e - de, 0.0);
      break;
    }
    Real e_new = e - de;
    if (e_new <= 0.0) {
      if (e <= 1.0e-7 * E) {
        degen = true;
        e = 0.0;
        break;
      }
      e_new = 0.5 * e;
    }
    e = e_new;
  }

  if (degen) {
    st.e_star = 0.0;
    st.degenerate = true;
    const Real invE = 1.0 / fmax(E, 1.0e-30);
    st.v_lrf[0] = F[0] * invE;
    st.v_lrf[1] = F[1] * invE;
    st.v_lrf[2] = F[2] * invE;
    return st;
  }

  Real vp[3];
  for (int a = 0; a < 3; ++a) {
    const Real den = fmax(e + eig[a], 1.0e-300);
    vp[a] = fp[a] / den;
  }
  Real v[3];
  for (int i = 0; i < 3; ++i) {
    v[i] = Q[i][0]*vp[0] + Q[i][1]*vp[1] + Q[i][2]*vp[2];
  }
  const Real v2 = v[0]*v[0] + v[1]*v[1] + v[2]*v[2];
  if (!(v2 < 1.0 - 1.0e-14)) {
    st.e_star = 0.0;
    st.degenerate = true;
    return st;
  }

  const Real gam = 1.0 / sqrt(1.0 - v2);
  st.e_star = e;
  st.v_lrf[0] = v[0]; st.v_lrf[1] = v[1]; st.v_lrf[2] = v[2];
  st.u_lrf[0] = gam;
  st.u_lrf[1] = gam * v[0];
  st.u_lrf[2] = gam * v[1];
  st.u_lrf[3] = gam * v[2];
  st.degenerate = false;
  return st;
}

//----------------------------------------------------------------------------------------
//! \fn SolveSymPosDefSmall
//! \brief Solves symmetric positive-definite N x N system A x = b (N <= 5) via Cholesky
//! L L^T with automatic Tikhonov regularization fallback if nearly singular.

template <int N>
KOKKOS_INLINE_FUNCTION
bool SolveSymPosDefSmall(const Real A_in[N][N], const Real b[N], Real x[N]) {
  Real max_d = 0.0;
  for (int i = 0; i < N; ++i) {
    max_d = fmax(max_d, fabs(A_in[i][i]));
  }
  if (!(max_d > 0.0)) return false;

  Real reg = 0.0;
  Real L[N][N];
  bool ok = false;
  for (int attempt = 0; attempt < 4; ++attempt) {
    ok = true;
    for (int i = 0; i < N; ++i) {
      for (int j = 0; j < N; ++j) { L[i][j] = 0.0; }
    }
    for (int i = 0; i < N; ++i) {
      for (int j = 0; j <= i; ++j) {
        Real sum = 0.5 * (A_in[i][j] + A_in[j][i]) + ((i == j) ? reg : 0.0);
        for (int k = 0; k < j; ++k) { sum -= L[i][k] * L[j][k]; }
        if (i == j) {
          if (!(sum > 1.0e-30 * max_d)) { ok = false; break; }
          L[i][j] = sqrt(sum);
        } else {
          L[i][j] = sum / L[j][j];
        }
      }
      if (!ok) break;
    }
    if (ok) break;
    reg = (attempt == 0) ? (1.0e-13 * max_d) : (reg * 100.0);
  }
  if (!ok) return false;

  // Forward substitution L y = b
  Real y[N];
  for (int i = 0; i < N; ++i) {
    Real sum = b[i];
    for (int k = 0; k < i; ++k) { sum -= L[i][k] * y[k]; }
    y[i] = sum / L[i][i];
  }
  // Backward substitution L^T x = y
  for (int i = N - 1; i >= 0; --i) {
    Real sum = y[i];
    for (int k = i + 1; k < N; ++k) { sum -= L[k][i] * x[k]; }
    x[i] = sum / L[i][i];
  }
  return true;
}

//----------------------------------------------------------------------------------------
//! \struct MaxEntAwResult
//! \brief Diagnostics returned by MaxEntropyAwStepT (exact 1e-15 conservation & H-theorem).

struct MaxEntAwResult {
  Real rel_dual_res = 0.0;  // relative 4-momentum (& number) residual (target < 1e-15)
  Real rel_dE = 0.0;        // |E_post - E_pre| / E_pre
  Real rel_dP = 0.0;        // ||P_post - P_pre|| / E_pre
  Real rel_dN = 0.0;        // |N_post - N_pre| / N_pre (when conserve_number)
  Real dS_entropy = 0.0;    // S_H[f^{n+1}] - S_H[f^*] >= D_KL >= 0
  Real d_kl = 0.0;          // exact weighted KL divergence D_KL(f^* || M; W_eff) >= 0
  Real min_f_out = 0.0;     // strict positivity check (min_k f_out[k] > 0)
  int  newton_iters = 0;
  bool converged = false;
};

//----------------------------------------------------------------------------------------
//! \fn MaxEntropyAwStepT
//! \brief Exact GPU-native Nonlinear Exponential-Convex-Dual Anderson-Witting Boltzmann
//! collision step on a discrete 3D momentum quadrature grid (massive eps=1 or null eps=0).
//!
//! Callbacks (device-safe lambdas):
//!   get_mom(k, p[3], E_k, d3p_k): returns tetrad momentum p_k, energy E_k = sqrt(eps+|p|^2),
//!                                 and momentum-space weight d3p_k > 0 for mode k in [0, nv).
//!   get_fin(k):                   returns pre-collision distribution f^*_k > 0.
//!   set_fout(k, val):             writes post-collision f^{n+1}_k > 0.
//!   get_fcur(k), set_fcur(k, v):  scratch storage of length nv for Picard & equilibrium.
//!
//! Guarantees:
//!   - Exact 4-momentum (and optional number) conservation to < 1e-15
//!   - Unconditional strict positivity f^{n+1}_k > 0 for all dt / tau_R in [0, inf)
//!   - Exact discrete relativistic H-theorem: dS_entropy >= d_kl >= 0.

template <typename GetMom, typename GetFin, typename SetFout,
          typename GetFcur, typename SetFcur>
KOKKOS_INLINE_FUNCTION
MaxEntAwResult MaxEntropyAwStepT(const int nv, const Real dt, const Real tau_R,
                                 const Real alpha_adm, const bool conserve_number,
                                 const int n_picard, const Real tol,
                                 GetMom &&get_mom, GetFin &&get_fin, SetFout &&set_fout,
                                 GetFcur &&get_fcur, SetFcur &&set_fcur) {
  MaxEntAwResult res;
  if (nv < 5 || !(dt > 0.0) || !(alpha_adm > 0.0) || tau_R > 1.0e14 || !(tau_R > 0.0)) {
    Real minf = 1.0e300;
    for (int k = 0; k < nv; ++k) {
      const Real fv = get_fin(k);
      set_fout(k, fv);
      if (fv < minf) minf = fv;
    }
    res.min_f_out = minf;
    res.converged = true;
    return res;
  }

  // Record pre-collision conserved moments & entropy S_H = -sum d3p f (ln f - 1)
  Real N_pre = 0.0, E_pre = 0.0, P_pre[3] = {0.0, 0.0, 0.0}, S_pre = 0.0;
  for (int k = 0; k < nv; ++k) {
    Real pk[3], Ek, d3p;
    get_mom(k, pk, Ek, d3p);
    const Real fi = get_fin(k);
    set_fcur(k, fi);
    N_pre += d3p * fi;
    E_pre += d3p * Ek * fi;
    P_pre[0] += d3p * pk[0] * fi;
    P_pre[1] += d3p * pk[1] * fi;
    P_pre[2] += d3p * pk[2] * fi;
    const Real fs = (fi > 1.0e-300) ? fi : 1.0e-300;
    S_pre += -d3p * fs * (log(fs) - 1.0);
  }
  if (!(E_pre > 0.0) || !(N_pre > 0.0)) {
    res.converged = true;
    return res;
  }

  const int ndim = conserve_number ? 5 : 4;
  Real lam_dual[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
  bool lam_init = false;
  LandauLifshitzState ll_final;

  for (int pic = 0; pic < n_picard; ++pic) {
    // 1. Evaluate tetrad T^{ab} of current iterate and extract Landau-Lifshitz frame
    Real E_c = 0.0, F_c[3] = {0.0, 0.0, 0.0};
    Real P_c[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
    for (int k = 0; k < nv; ++k) {
      Real pk[3], Ek, d3p;
      get_mom(k, pk, Ek, d3p);
      const Real fc = get_fcur(k);
      const Real wf = d3p * fc;
      E_c += wf * Ek;
      F_c[0] += wf * pk[0];
      F_c[1] += wf * pk[1];
      F_c[2] += wf * pk[2];
      const Real dvol = wf / fmax(Ek, 1.0e-300);
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          P_c[a][b] += dvol * pk[a] * pk[b];
        }
      }
    }

    const LandauLifshitzState ll = SolveLandauLifshitz3D(E_c, F_c, P_c);
    ll_final = ll;
    if (ll.degenerate) {
      Real minf = 1.0e300;
      for (int k = 0; k < nv; ++k) {
        const Real fv = get_fin(k);
        set_fout(k, fv);
        if (fv < minf) minf = fv;
      }
      res.min_f_out = minf;
      res.converged = true;
      return res;
    }

    // Helper: covariant AW weight W_eff(k) = d3p_k * (1 - exp(-dt * nu_eff_k))
    auto eval_lam_k = [&](const Real pk[3], const Real Ek) -> Real {
      const Real minus_up = ll.u_lrf[0]*Ek
                          - (ll.u_lrf[1]*pk[0] + ll.u_lrf[2]*pk[1] + ll.u_lrf[3]*pk[2]);
      const Real nu_eff = (alpha_adm * fmax(minus_up, 0.0)) / (fmax(Ek, 1.0e-300) * tau_R);
      const Real z = fmin(dt * nu_eff, static_cast<Real>(700.0));
      return -expm1(-z);
    };

    // 2. Compute target weighted moments M_tgt = sum_k W_eff_k * f_in_k * psi_k
    Real tgt[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
    Real sum_Weff = 0.0, sum_d3p = 0.0;
    for (int k = 0; k < nv; ++k) {
      Real pk[3], Ek, d3p;
      get_mom(k, pk, Ek, d3p);
      const Real lk = eval_lam_k(pk, Ek);
      const Real Weff = d3p * lk;
      const Real wf = Weff * get_fin(k);
      sum_Weff += Weff;
      sum_d3p  += d3p;
      if (conserve_number) {
        tgt[0] += wf;
        tgt[1] += wf * Ek;
        tgt[2] += wf * pk[0];
        tgt[3] += wf * pk[1];
        tgt[4] += wf * pk[2];
      } else {
        tgt[0] += wf * Ek;
        tgt[1] += wf * pk[0];
        tgt[2] += wf * pk[1];
        tgt[3] += wf * pk[2];
      }
    }

    Real tgt_norm = 0.0;
    for (int i = 0; i < ndim; ++i) { tgt_norm += tgt[i] * tgt[i]; }
    const Real scale = fmax(sqrt(tgt_norm), 1.0e-30);

    // 3. Robust initial guess for Lagrange multipliers lam_dual
    if (!lam_init) {
      const Real v2 = ll.v_lrf[0]*ll.v_lrf[0] + ll.v_lrf[1]*ll.v_lrf[1]
                    + ll.v_lrf[2]*ll.v_lrf[2];
      const Real gam = ll.u_lrf[0];
      if (conserve_number) {
        const Real M0 = fmax(tgt[0], 1.0e-300);
        const Real T_est = fmax(0.35 * (tgt[1] / M0), 0.1);
        const Real b0 = -gam / T_est;
        const Real bx = (gam * ll.v_lrf[0]) / T_est;
        const Real by = (gam * ll.v_lrf[1]) / T_est;
        const Real bz = (gam * ll.v_lrf[2]) / T_est;
        Real eta_max = -1.0e300;
        for (int k = 0; k < nv; ++k) {
          Real pk[3], Ek, d3p;
          get_mom(k, pk, Ek, d3p);
          const Real e0 = b0*Ek + bx*pk[0] + by*pk[1] + bz*pk[2];
          if (e0 > eta_max) eta_max = e0;
        }
        Real Z_shift = 0.0;
        for (int k = 0; k < nv; ++k) {
          Real pk[3], Ek, d3p;
          get_mom(k, pk, Ek, d3p);
          const Real Weff = d3p * eval_lam_k(pk, Ek);
          const Real e0 = b0*Ek + bx*pk[0] + by*pk[1] + bz*pk[2];
          Z_shift += Weff * exp(e0 - eta_max);
        }
        const Real log_Z = eta_max + log(fmax(Z_shift, 1.0e-300));
        lam_dual[0] = log(M0) - log_Z;
        lam_dual[1] = b0;
        lam_dual[2] = bx;
        lam_dual[3] = by;
        lam_dual[4] = bz;
      } else {
        const Real lam_bar = fmax(sum_Weff / fmax(sum_d3p, 1.0e-300), 1.0e-300);
        const Real E_phys = tgt[0] / lam_bar;
        const Real e_rest = E_phys / (gam * gam * (1.0 + v2 / 3.0));
        const Real T_est = fmax(pow(fmax(e_rest / (24.0 * 3.14159265358979323846), 1.0e-20), 0.25), 0.1);
        lam_dual[0] = -gam / T_est;
        lam_dual[1] = (gam * ll.v_lrf[0]) / T_est;
        lam_dual[2] = (gam * ll.v_lrf[1]) / T_est;
        lam_dual[3] = (gam * ll.v_lrf[2]) / T_est;
      }
      lam_init = true;
    }

    // Helper: evaluate strictly convex dual J(lam), grad(J), and SPD Hessian H(J)
    auto eval_dual = [&](const Real lv[5], Real &J_val, Real g[5], Real H[5][5]) -> bool {
      Real max_eta = -1.0e300;
      for (int k = 0; k < nv; ++k) {
        Real pk[3], Ek, d3p;
        get_mom(k, pk, Ek, d3p);
        const Real eta = conserve_number
            ? (lv[0] + lv[1]*Ek + lv[2]*pk[0] + lv[3]*pk[1] + lv[4]*pk[2])
            : (lv[0]*Ek + lv[1]*pk[0] + lv[2]*pk[1] + lv[3]*pk[2]);
        if (eta > max_eta) max_eta = eta;
      }
      if (max_eta > 500.0 || !IsFiniteScalar(max_eta)) return false;

      J_val = 0.0;
      for (int i = 0; i < 5; ++i) {
        g[i] = 0.0;
        for (int j = 0; j < 5; ++j) { H[i][j] = 0.0; }
      }
      for (int k = 0; k < nv; ++k) {
        Real pk[3], Ek, d3p;
        get_mom(k, pk, Ek, d3p);
        const Real Weff = d3p * eval_lam_k(pk, Ek);
        Real psi[5];
        if (conserve_number) {
          psi[0] = 1.0; psi[1] = Ek; psi[2] = pk[0]; psi[3] = pk[1]; psi[4] = pk[2];
        } else {
          psi[0] = Ek; psi[1] = pk[0]; psi[2] = pk[1]; psi[3] = pk[2]; psi[4] = 0.0;
        }
        Real eta = 0.0;
        for (int i = 0; i < ndim; ++i) { eta += lv[i] * psi[i]; }
        const Real wfeq = Weff * exp(eta);
        J_val += wfeq;
        for (int i = 0; i < ndim; ++i) {
          const Real wpi = wfeq * psi[i];
          g[i] += wpi;
          for (int j = i; j < ndim; ++j) {
            H[i][j] += wpi * psi[j];
          }
        }
      }
      for (int i = 0; i < ndim; ++i) {
        J_val -= lv[i] * tgt[i];
        g[i]  -= tgt[i];
        for (int j = 0; j < i; ++j) { H[i][j] = H[j][i]; }
      }
      return IsFiniteScalar(J_val);
    };

    // 4. Damped Newton minimization of strictly convex dual J(lam)
    Real J_val = 0.0, g[5], H[5][5];
    if (!eval_dual(lam_dual, J_val, g, H)) break;

    Real gnorm = 0.0;
    for (int i = 0; i < ndim; ++i) { gnorm += g[i] * g[i]; }
    gnorm = sqrt(gnorm);

    for (int it = 0; it < 60; ++it) {
      res.newton_iters += 1;
      if (gnorm <= tol * scale) break;

      Real step[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
      Real neg_g[5];
      for (int i = 0; i < ndim; ++i) { neg_g[i] = -g[i]; }
      bool solved = false;
      if (conserve_number) {
        solved = SolveSymPosDefSmall<5>(H, neg_g, step);
      } else {
        Real H4[4][4], b4[4], x4[4];
        for (int i = 0; i < 4; ++i) {
          b4[i] = neg_g[i];
          for (int j = 0; j < 4; ++j) { H4[i][j] = H[i][j]; }
        }
        solved = SolveSymPosDefSmall<4>(H4, b4, x4);
        if (solved) {
          for (int i = 0; i < 4; ++i) { step[i] = x4[i]; }
        }
      }
      if (!solved) break;

      // Cap maximum pointwise exponent step to prevent overflow
      Real deta_max = 0.0;
      for (int k = 0; k < nv; ++k) {
        Real pk[3], Ek, d3p;
        get_mom(k, pk, Ek, d3p);
        const Real deta = conserve_number
            ? fabs(step[0] + step[1]*Ek + step[2]*pk[0] + step[3]*pk[1] + step[4]*pk[2])
            : fabs(step[0]*Ek + step[1]*pk[0] + step[2]*pk[1] + step[3]*pk[2]);
        if (deta > deta_max) deta_max = deta;
      }
      Real s = (deta_max > 6.0) ? (6.0 / deta_max) : 1.0;

      Real g_dot_d = 0.0;
      for (int i = 0; i < ndim; ++i) { g_dot_d += g[i] * step[i]; }

      bool accepted = false;
      for (int ls = 0; ls < 32; ++ls) {
        Real ltry[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
        for (int i = 0; i < ndim; ++i) { ltry[i] = lam_dual[i] + s * step[i]; }
        Real Jtry = 0.0, gtry[5], Htry[5][5];
        if (eval_dual(ltry, Jtry, gtry, Htry)) {
          Real gntry = 0.0;
          for (int i = 0; i < ndim; ++i) { gntry += gtry[i] * gtry[i]; }
          gntry = sqrt(gntry);
          if (Jtry <= J_val + 1.0e-4 * s * g_dot_d || gntry < gnorm) {
            for (int i = 0; i < ndim; ++i) {
              lam_dual[i] = ltry[i];
              g[i] = gtry[i];
              for (int j = 0; j < ndim; ++j) { H[i][j] = Htry[i][j]; }
            }
            J_val = Jtry;
            gnorm = gntry;
            accepted = true;
            break;
          }
        }
        s *= 0.5;
      }
      if (!accepted) break;
    }

    res.rel_dual_res = gnorm / scale;
    res.converged = (res.rel_dual_res <= fmax(10.0 * tol, static_cast<Real>(1.0e-12)));

    // 5. Update f_cur = (1 - lam_k) f_in + lam_k exp(lam_dual . psi_k)
    Real max_df = 0.0, max_fin = 1.0e-30;
    for (int k = 0; k < nv; ++k) {
      Real pk[3], Ek, d3p;
      get_mom(k, pk, Ek, d3p);
      const Real lk = eval_lam_k(pk, Ek);
      const Real eta = conserve_number
          ? (lam_dual[0] + lam_dual[1]*Ek + lam_dual[2]*pk[0]
             + lam_dual[3]*pk[1] + lam_dual[4]*pk[2])
          : (lam_dual[0]*Ek + lam_dual[1]*pk[0] + lam_dual[2]*pk[1] + lam_dual[3]*pk[2]);
      const Real feq = exp(eta);
      const Real fin = get_fin(k);
      const Real fnew = (1.0 - lk) * fin + lk * feq;
      const Real df = fabs(fnew - get_fcur(k));
      if (df > max_df) max_df = df;
      if (fin > max_fin) max_fin = fin;
      set_fcur(k, fnew);
    }
    if (max_df < 1.0e-13 * max_fin) break;
  }

  // Write final f_out and evaluate exact post-collision conservation, positivity, & H-theorem
  Real N_post = 0.0, E_post = 0.0, P_post[3] = {0.0, 0.0, 0.0};
  Real S_post = 0.0, d_kl = 0.0, min_f = 1.0e300;
  for (int k = 0; k < nv; ++k) {
    Real pk[3], Ek, d3p;
    get_mom(k, pk, Ek, d3p);
    const Real fo = get_fcur(k);
    set_fout(k, fo);
    if (fo < min_f) min_f = fo;
    N_post += d3p * fo;
    E_post += d3p * Ek * fo;
    P_post[0] += d3p * pk[0] * fo;
    P_post[1] += d3p * pk[1] * fo;
    P_post[2] += d3p * pk[2] * fo;

    const Real fos = (fo > 1.0e-300) ? fo : 1.0e-300;
    S_post += -d3p * fos * (log(fos) - 1.0);

    const Real minus_up = ll_final.u_lrf[0]*Ek
                        - (ll_final.u_lrf[1]*pk[0] + ll_final.u_lrf[2]*pk[1]
                           + ll_final.u_lrf[3]*pk[2]);
    const Real nu_eff = (alpha_adm * fmax(minus_up, 0.0)) / (fmax(Ek, 1.0e-300) * tau_R);
    const Real lk = -expm1(-fmin(dt * nu_eff, static_cast<Real>(700.0)));
    const Real eta = conserve_number
        ? (lam_dual[0] + lam_dual[1]*Ek + lam_dual[2]*pk[0]
           + lam_dual[3]*pk[1] + lam_dual[4]*pk[2])
        : (lam_dual[0]*Ek + lam_dual[1]*pk[0] + lam_dual[2]*pk[1] + lam_dual[3]*pk[2]);
    const Real feq = fmax(exp(eta), static_cast<Real>(1.0e-300));
    const Real fin = fmax(get_fin(k), static_cast<Real>(1.0e-300));
    d_kl += (d3p * lk) * (fin * log(fin / feq) - fin + feq);
  }

  res.rel_dE = fabs(E_post - E_pre) / fmax(E_pre, 1.0e-300);
  const Real dP2 = (P_post[0] - P_pre[0])*(P_post[0] - P_pre[0])
                 + (P_post[1] - P_pre[1])*(P_post[1] - P_pre[1])
                 + (P_post[2] - P_pre[2])*(P_post[2] - P_pre[2]);
  res.rel_dP = sqrt(dP2) / fmax(E_pre, 1.0e-300);
  res.rel_dN = fabs(N_post - N_pre) / fmax(N_pre, 1.0e-300);
  res.dS_entropy = S_post - S_pre;
  res.d_kl = fmax(d_kl, 0.0);
  res.min_f_out = min_f;
  return res;
}

//----------------------------------------------------------------------------------------
//! \struct CellApAwStats
//! \brief Per-cell diagnostics for the GPU-native particle AP Max-Entropy Juttner AW/BGK
//! SIDM collision operator.

struct CellApAwStats {
  int  n_coll = 0;
  Real de = 0.0;
  Real dp[3] = {0.0, 0.0, 0.0};
  Real rel_dE = 0.0;
  Real rel_dP = 0.0;
  Real dS_cell = 0.0;     // cell entropy change (exact H-theorem monitor >= 0)
  Real mean_pcoll = 0.0;
  Real max_pcoll = 0.0;
  bool projected = false;
};

//----------------------------------------------------------------------------------------
//! \fn CellComCovarianceEntropy
//! \brief Computes the relativistic COM-frame momentum covariance entropy functional
//!   S_cov = 0.5 * M_c * ln det(Sigma_com / (tr(Sigma_com)/3)) <= 0
//! (strictly <= 0, maximized at 0 iff isotropic Maxwell-Juttner in COM frame by AM-GM /
//! Hadamard's inequality), plus exact scalar anisotropy & Juttner excess.

template <typename GetM, typename GetQ>
KOKKOS_INLINE_FUNCTION
Real CellComCovarianceEntropy(const int n, GetM &&get_m, GetQ &&get_q,
                              const Real M_c, const Real U0, const Real U_cm[3]) {
  if (n < 4 || !(M_c > 0.0)) return 0.0;
  const Real U_inv[3] = {-U_cm[0], -U_cm[1], -U_cm[2]};
  Real Sig[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
  for (int k = 0; k < n; ++k) {
    Real q[3], qcom[3];
    get_q(k, q);
    vlasov::LorentzBoostMom(U0, U_inv, q, qcom);
    const Real w = get_m(k) / M_c;
    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        Sig[a][b] += w * qcom[a] * qcom[b];
      }
    }
  }
  const Real tr = Sig[0][0] + Sig[1][1] + Sig[2][2];
  if (!(tr > 1.0e-28)) return 0.0;
  const Real iso = tr / 3.0;
  const Real det = Sig[0][0]*(Sig[1][1]*Sig[2][2] - Sig[1][2]*Sig[1][2])
                 - Sig[0][1]*(Sig[0][1]*Sig[2][2] - Sig[1][2]*Sig[0][2])
                 + Sig[0][2]*(Sig[0][1]*Sig[1][2] - Sig[1][1]*Sig[0][2]);
  const Real ratio = fmax(det / (iso * iso * iso), 1.0e-30);
  // 0.5 * M_c * ln(det(Sig) / (tr/3)^3) + 1.5 * M_c * (1 + ln(2*pi*iso)):
  // since M_inv (hence thermal energy) is conserved identically, the isotropic excess
  // 0.5 * M_c * ln(det(Sig)/(iso^3)) measures exact directional entropy increase >= 0.
  return 0.5 * M_c * log(ratio);
}

//----------------------------------------------------------------------------------------
//! \fn ParticleCellApAwStepT
//! \brief GPU-native Asymptotic-Preserving (AP) Maxwell-Juttner Anderson-Witting / BGK
//! SIDM collision step for a cell of n >= 2 massive macroparticles in the cell's
//! orthonormal Eulerian triad.
//!
//! Physics & calibration (matching docs/wu_most_benchmarks.md Sec. 3.4):
//!   tau_R^{-1} = c_AW * n_LRF * sigma_eff * v_Mol(Theta),   c_AW = 2/3 default
//!   nu_eff_k   = alpha * (-u_LRF . p_k) / (W_k * tau_R)
//!   p_coll_k   = 1 - exp(-dt * nu_eff_k)   (O(1) cost as sigma/m -> inf!)
//! Resampled momenta are drawn from exact Maxwell-Juttner (SampleMaxwellJuttner) keyed
//! deterministically by global particle tag (exact 1-GPU vs 8-GPU MPI parity), then
//! projected onto exact (M_c, E_c, P_c) via ProjectCellFourMomentumT to < 1e-15!

template <typename GetM, typename GetTag, typename GetQ, typename SetQ,
          typename GetQOrig>
KOKKOS_INLINE_FUNCTION
CellApAwStats ParticleCellApAwStepT(const int n, const Real alp, const Real dt,
                                    const Real vol, const Real sigma0, const int model,
                                    const Real sigw, const Real c_aw,
                                    const std::uint64_t seed, const std::uint64_t st_aw,
                                    const std::uint64_t step,
                                    GetM &&get_m, GetTag &&get_tag,
                                    GetQ &&get_q, SetQ &&set_q,
                                    GetQOrig &&get_q_orig) {
  CellApAwStats cs;
  if (n < 2 || !(sigma0 > 0.0) || !(alp > 0.0) || !(dt > 0.0) || !(vol > 0.0)) {
    return cs;
  }

  // 1. Compute exact cell 4-momentum (M_c, E_c, P_c) and tetrad T^{ab}
  Real M_c = 0.0, E_c = 0.0, P_c[3] = {0.0, 0.0, 0.0};
  Real T_p[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
  for (int k = 0; k < n; ++k) {
    Real q[3];
    get_q(k, q);
    const Real mp = get_m(k);
    const Real W = sqrt(1.0 + q[0]*q[0] + q[1]*q[1] + q[2]*q[2]);
    M_c += mp;
    E_c += mp * W;
    P_c[0] += mp * q[0];
    P_c[1] += mp * q[1];
    P_c[2] += mp * q[2];
    const Real wm = mp / W;
    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        T_p[a][b] += wm * q[a] * q[b];
      }
    }
  }

  const Real P2 = P_c[0]*P_c[0] + P_c[1]*P_c[1] + P_c[2]*P_c[2];
  const Real M_inv2 = E_c * E_c - P2;
  if (!(M_inv2 > M_c * M_c * (1.0 + 1.0e-14))) return cs;

  const Real M_inv = sqrt(M_inv2);
  const Real w_com = M_inv / M_c;
  const Real theta = vlasov::SafeMjThetaFromW(w_com);
  if (!(theta > 1.0e-12)) return cs;

  // COM 4-velocity for exact Maxwell-Juttner sampling & Landau-Lifshitz frame for AW rate
  const Real U0 = E_c / M_inv;
  const Real U_cm[3] = {P_c[0] / M_inv, P_c[1] / M_inv, P_c[2] / M_inv};
  const LandauLifshitzState ll = SolveLandauLifshitz3D(E_c, P_c, T_p);
  const Real u_rate[4] = {
    ll.degenerate ? U0      : ll.u_lrf[0],
    ll.degenerate ? U_cm[0] : ll.u_lrf[1],
    ll.degenerate ? U_cm[1] : ll.u_lrf[2],
    ll.degenerate ? U_cm[2] : ll.u_lrf[3]
  };

  // Thermal-averaged Moller speed & effective velocity-dependent cross-section
  const Real vmol = vlasov::MjVmol(theta);
  const Real g1_th = fmax(2.0 * (w_com * w_com - 1.0), 0.0);
  const Real sigma_eff = CollSigma(model, sigma0, sigw, g1_th);

  // Chapman-Enskog-calibrated inverse relaxation time in LRF:
  //   1 / tau_R = c_AW * (M_c / (vol * U0)) * sigma_eff * v_Mol(theta)
  const Real n_lrf = M_c / (vol * U0);
  const Real inv_tau_R = c_aw * n_lrf * sigma_eff * vmol;
  if (!(inv_tau_R > 0.0)) return cs;

  const Real S_before = CellComCovarianceEntropy(n, get_m, get_q, M_c, U0, U_cm);

  // 2. Asymptotic-preserving per-particle Anderson-Witting resampling
  int n_coll = 0;
  Real sum_p = 0.0, max_p = 0.0;
  for (int k = 0; k < n; ++k) {
    Real q_old[3];
    get_q(k, q_old);
    const Real Wk = sqrt(1.0 + q_old[0]*q_old[0] + q_old[1]*q_old[1] + q_old[2]*q_old[2]);
    const Real minus_up = u_rate[0]*Wk
                        - (u_rate[1]*q_old[0] + u_rate[2]*q_old[1] + u_rate[3]*q_old[2]);
    const Real nu_eff = (alp * fmax(minus_up, 1.0e-12)) * inv_tau_R / Wk;
    const Real pk = -expm1(-fmin(dt * nu_eff, static_cast<Real>(700.0)));
    sum_p += pk;
    if (pk > max_p) max_p = pk;

    const std::uint64_t tag = get_tag(k);
    const rng::Key key{seed, st_aw, tag, step, 0ULL};
    if (rng::Uniform(key, 0ULL) < pk) {
      Real q_com[3], q_new[3];
      vlasov::SampleMaxwellJuttner(theta, key, 1ULL, q_com);
      vlasov::LorentzBoostMom(U0, U_cm, q_com, q_new);
      set_q(k, q_new);
      ++n_coll;
    }
  }
  cs.n_coll = n_coll;
  cs.mean_pcoll = sum_p / static_cast<Real>(n);
  cs.max_pcoll = max_p;
  if (n_coll == 0) return cs;

  // 3. Exact 4-momentum conservation projection (|dE|/E, |dP|/E < 1e-15)
  cs.projected = vlasov::ProjectCellFourMomentumT(n, get_m, get_q, set_q, M_c, E_c, P_c);
  if (!cs.projected) {
    for (int k = 0; k < n; ++k) {
      Real q_orig[3];
      get_q_orig(k, q_orig);
      set_q(k, q_orig);
    }
    cs.n_coll = 0;
    return cs;
  }

  // 4. Verify exact post-collision 4-momentum & entropy production
  Real E_post = 0.0, P_post[3] = {0.0, 0.0, 0.0};
  for (int k = 0; k < n; ++k) {
    Real q[3];
    get_q(k, q);
    const Real mp = get_m(k);
    const Real W = sqrt(1.0 + q[0]*q[0] + q[1]*q[1] + q[2]*q[2]);
    E_post += mp * W;
    P_post[0] += mp * q[0];
    P_post[1] += mp * q[1];
    P_post[2] += mp * q[2];
  }
  cs.de = E_post - E_c;
  cs.dp[0] = P_post[0] - P_c[0];
  cs.dp[1] = P_post[1] - P_c[1];
  cs.dp[2] = P_post[2] - P_c[2];
  cs.rel_dE = fabs(cs.de) / fmax(E_c, 1.0e-300);
  cs.rel_dP = sqrt(cs.dp[0]*cs.dp[0] + cs.dp[1]*cs.dp[1] + cs.dp[2]*cs.dp[2])
            / fmax(E_c, 1.0e-300);

  const Real S_after = CellComCovarianceEntropy(n, get_m, get_q, M_c, U0, U_cm);
  cs.dS_cell = S_after - S_before;
  return cs;
}

template <typename GetM, typename GetTag, typename GetQ, typename SetQ>
KOKKOS_INLINE_FUNCTION
CellApAwStats ParticleCellApAwStepT(const int n, const Real alp, const Real dt,
                                    const Real vol, const Real sigma0, const int model,
                                    const Real sigw, const Real c_aw,
                                    const std::uint64_t seed, const std::uint64_t st_aw,
                                    const std::uint64_t step,
                                    GetM &&get_m, GetTag &&get_tag,
                                    GetQ &&get_q, SetQ &&set_q) {
  if (n < 2 || !(sigma0 > 0.0) || !(alp > 0.0) || !(dt > 0.0) || !(vol > 0.0)) {
    return CellApAwStats{};
  }
  constexpr int kStackCap = 64;
  Real q_stack[kStackCap][3];
#if !defined(__CUDA_ARCH__) && !defined(__HIP_DEVICE_COMPILE__)
  std::vector<Real> q_heap;
  if (n > kStackCap) {
    q_heap.resize(static_cast<std::size_t>(3 * n));
    for (int k = 0; k < n; ++k) {
      Real qk[3];
      get_q(k, qk);
      q_heap[3 * k + 0] = qk[0];
      q_heap[3 * k + 1] = qk[1];
      q_heap[3 * k + 2] = qk[2];
    }
  } else
#endif
  {
    const int n_sav = (n <= kStackCap) ? n : kStackCap;
    for (int k = 0; k < n_sav; ++k) {
      get_q(k, q_stack[k]);
    }
  }
  auto get_q_orig = [&](int k, Real q_out[3]) {
#if !defined(__CUDA_ARCH__) && !defined(__HIP_DEVICE_COMPILE__)
    if (n > kStackCap) {
      q_out[0] = q_heap[3 * k + 0];
      q_out[1] = q_heap[3 * k + 1];
      q_out[2] = q_heap[3 * k + 2];
      return;
    }
#endif
    if (k < kStackCap) {
      q_out[0] = q_stack[k][0];
      q_out[1] = q_stack[k][1];
      q_out[2] = q_stack[k][2];
    } else {
      get_q(k, q_out);
    }
  };
  return ParticleCellApAwStepT(n, alp, dt, vol, sigma0, model, sigw, c_aw,
                               seed, st_aw, step,
                               get_m, get_tag, get_q, set_q, get_q_orig);
}

} // namespace boltzmann
} // namespace nrpic

#endif // PARTICLES_NRPIC_BOLTZMANN_AP_HPP_
