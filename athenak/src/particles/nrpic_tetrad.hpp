#ifndef PARTICLES_NRPIC_TETRAD_HPP_
#define PARTICLES_NRPIC_TETRAD_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_tetrad.hpp
//! \brief Comoving/Eulerian orthonormal tetrad kinematics, Ricci rotation coefficients,
//! and 1/alpha-free tetrad-momentum equations of motion for relativistic neutral and
//! charged particles in dynamical 3+1 spacetimes (conventions aligned with
//! src/radiation/radiation_tetrad.hpp and src/particles/nrpic_kernels.hpp).
//!
//! Eliminates radial covector stretching u_r ~ gamma_{rr}^{1/2} -> inf inside deep
//! near-extremal Reissner-Nordstrom throats (|Q|/M -> 0.999+) by evolving orthonormal
//! tetrad 3-momentum components uhat_a = e^i_a u_i with Euclidean Lorentz factor
//!   W = sqrt(eps + uhat_0^2 + uhat_1^2 + uhat_2^2)
//! and exact gravito-EM + electromagnetic Lorentz force in the orthonormal frame:
//!   dx^i/dt     = alpha * e^i_a (uhat_a / W) - beta^i
//!   duhat_a/dt  = alpha * E_tot_a + eps_{abc} (uhat_b / W) * (alpha * B_tot_c)
//! where:
//!   alpha * E_g_a = e^i_a [ -W d_i alpha + u_k d_i beta^k + beta^j c_{ji} - c_{t,i} ]
//!   B_g_c         = eps_{cab} e^i_a e^j_b c_{ij},   c_{ji} = uhat_m d_j e^m_i
//!   E_EM_a        = (1 / sqrt(gamma)) * e^a_j calE^j
//!   B_EM_a        = (1 / sqrt(gamma)) * e^a_j calB^j
//! Every term is strictly free of 1/alpha divisions and preserves exact rotational
//! phase-space volume d^3 uhat across horizons (alpha -> 0) and extremal throats.

#include <cmath>
#include <type_traits>

#ifdef NRPIC_STANDALONE
using Real = double;
#ifndef KOKKOS_INLINE_FUNCTION
#define KOKKOS_INLINE_FUNCTION inline
#endif
#else
#include "athena.hpp"
#endif

#include "particles/nrpic_kernels.hpp"

namespace nrpic {

//----------------------------------------------------------------------------------------
//! \fn ComputeAdmTetrad4D
//! \brief Constructs the 4D Eulerian orthonormal tetrad e[a][mu] = e_{\hat{a}}^\mu and
//! covariant dual ecov[a][mu] = g_{\mu\nu} e_{\hat{a}}^\nu from a 3+1 AdmPoint, using
//! the same row/column convention as src/radiation/radiation_tetrad.hpp:
//!   a = 0..3 indexes orthonormal frame leg (0 = normal observer n^mu, 1..3 = spatial),
//!   mu = 0..3 indexes coordinate component (0 = t, 1..3 = x, y, z).
//!   g_{mu nu} e[a][mu] e[b][nu] = eta_{ab} = diag(-1, +1, +1, +1).
//! Safe for arbitrary 3+1 ADM metrics; clamps alpha >= 1e-300 only inside e[0][*].

KOKKOS_INLINE_FUNCTION
void ComputeAdmTetrad4D(const AdmPoint &ap, const int triad_kind,
                        Real e[4][4], Real ecov[4][4], Triad &tr) {
  BuildTriad(triad_kind, ap.g, tr);

  const Real alp_safe = (ap.alp > 1.0e-300) ? ap.alp : 1.0e-300;
  const Real ialp = 1.0 / alp_safe;

  // Normal observer leg e_0^mu = n^mu = (1/alpha, -beta^i/alpha), ecov_0 = (-alpha, 0,0,0)
  e[0][0] = ialp;
  e[0][1] = -ap.beta[0] * ialp;
  e[0][2] = -ap.beta[1] * ialp;
  e[0][3] = -ap.beta[2] * ialp;

  ecov[0][0] = -ap.alp;
  ecov[0][1] = 0.0;
  ecov[0][2] = 0.0;
  ecov[0][3] = 0.0;

  // Spatial triad legs e_{a+1}^mu = (0, Si[a][i]), ecov_{a+1} = (S_{ia} beta^i, S_{ia})
  for (int a = 0; a < 3; ++a) {
    e[a + 1][0] = 0.0;
    Real s_dot_beta = 0.0;
    for (int i = 0; i < 3; ++i) {
      e[a + 1][i + 1]    = tr.Si[a][i];
      ecov[a + 1][i + 1] = tr.S[i][a];
      s_dot_beta        += tr.S[i][a] * ap.beta[i];
    }
    ecov[a + 1][0] = s_dot_beta;
  }
}

//----------------------------------------------------------------------------------------
//! \fn CoordCovToTetrad / TetradToCoordCov
//! \brief Exact lossless conversion between coordinate covector momentum u_i and
//! orthonormal tetrad momentum uhat_a = e^i_a u_i = Si[a][i] u_i, u_i = S[i][a] uhat_a.

KOKKOS_INLINE_FUNCTION
void CoordCovToTetrad(const Triad &tr, const Real u_cov[3], Real u_hat[3]) {
  for (int a = 0; a < 3; ++a) {
    u_hat[a] = tr.Si[a][0]*u_cov[0] + tr.Si[a][1]*u_cov[1] + tr.Si[a][2]*u_cov[2];
  }
}

KOKKOS_INLINE_FUNCTION
void TetradToCoordCov(const Triad &tr, const Real u_hat[3], Real u_cov[3]) {
  for (int i = 0; i < 3; ++i) {
    u_cov[i] = tr.S[i][0]*u_hat[0] + tr.S[i][1]*u_hat[1] + tr.S[i][2]*u_hat[2];
  }
}

//----------------------------------------------------------------------------------------
//! \fn TetradDetS
//! \brief Exact determinant sqrt(gamma) = det(S) of the triad coframe S (S S^T = gamma).
//! For Cholesky, S is lower triangular so det(S) = S[0][0]*S[1][1]*S[2][2] with zero
//! cancellation; for symmetric triad, det(S) = sw[0]*sw[1]*sw[2].

KOKKOS_INLINE_FUNCTION
Real TetradSqrtGamma(const int triad_kind, const Triad &tr) {
  if (triad_kind == kTriadCholesky) {
    return tr.S[0][0] * tr.S[1][1] * tr.S[2][2];
  }
  return tr.sw[0] * tr.sw[1] * tr.sw[2];
}

//----------------------------------------------------------------------------------------
//! \fn SmoothStepC2Tetrad
//! \brief C^2 quintic smoothstep mapping t in [0, 1] -> [0, 1] with zero 1st & 2nd derivs.

KOKKOS_INLINE_FUNCTION
Real SmoothStepC2Tetrad(const Real t_raw) {
  const Real t = (t_raw <= 0.0) ? 0.0 : ((t_raw >= 1.0) ? 1.0 : t_raw);
  return t * t * t * (10.0 + t * (-15.0 + 6.0 * t));
}

//----------------------------------------------------------------------------------------
//! \fn TetradProjectEM
//! \brief Projects densitized coordinate EM fields (calE^i = sqrt(gamma) E^i,
//! calB^i = sqrt(gamma) B^i) into physical orthonormal tetrad components:
//!   E_hat[a] = (1/sqrt(gamma)) * S[j][a] * calE^j,
//!   B_hat[a] = (1/sqrt(gamma)) * S[j][a] * calB^j.
//! Note: requires zero matrix inversion and cancels conformal throat stretching psi^6 vs
//! psi^2 cleanly (E_hat ~ calE / psi^4 = O(1) even as psi -> 10^4).

KOKKOS_INLINE_FUNCTION
void TetradProjectEM(const Triad &tr, const Real isg,
                     const Real calE[3], const Real calB[3],
                     Real E_hat[3], Real B_hat[3]) {
  for (int a = 0; a < 3; ++a) {
    E_hat[a] = (tr.S[0][a]*calE[0] + tr.S[1][a]*calE[1] + tr.S[2][a]*calE[2]) * isg;
    B_hat[a] = (tr.S[0][a]*calB[0] + tr.S[1][a]*calB[1] + tr.S[2][a]*calB[2]) * isg;
  }
}

//----------------------------------------------------------------------------------------
//! \fn TetradGravitoEM
//! \brief Computes 1/alpha-free gravito-electric field (alpha * E_g_hat[a]) and
//! gravito-magnetic field (B_g_hat[a]) in the orthonormal Eulerian triad from AdmPoint
//! and metric time derivative dtg[i][j] = d_t gamma_{ij}.
//!
//! Also separates the static lapse force (-e^i_a d_i alpha) from the kinetic excess
//! (- (|uhat|^2 / (W + sqrt(eps))) e^i_a d_i alpha) so well-balanced Majumdar-Papapetrou
//! cancellation has zero loss of precision for |uhat| << 1 and |Q|/M -> 0.999+.

KOKKOS_INLINE_FUNCTION
void TetradGravitoEM(const AdmPoint &ap, const Real dtg[3][3], const bool is_static,
                     const int triad_kind, const Triad &tr, const Real u_hat[3],
                     const Real eps, const Real W,
                     Real stat_grad_alp_hat[3], Real aEg_dyn[3], Real Bg_hat[3]) {
  // c[j][k] = uhat_m * d_j S_{km},  ct[k] = uhat_m * d_t S_{km}
  Real c[3][3], ct[3], dS[3][3];
  for (int j = 0; j < 3; ++j) {
    TriadDeriv(triad_kind, tr, ap.dg[j], dS);
    for (int k = 0; k < 3; ++k) {
      c[j][k] = dS[k][0]*u_hat[0] + dS[k][1]*u_hat[1] + dS[k][2]*u_hat[2];
    }
  }
  if (!is_static) {
    TriadDeriv(triad_kind, tr, dtg, dS);
    for (int k = 0; k < 3; ++k) {
      ct[k] = dS[k][0]*u_hat[0] + dS[k][1]*u_hat[1] + dS[k][2]*u_hat[2];
    }
  } else {
    ct[0] = 0.0; ct[1] = 0.0; ct[2] = 0.0;
  }

  Real u_cov[3];
  TetradToCoordCov(tr, u_hat, u_cov);

  // Cancellation-free split of W = sqrt(eps) + |u_hat|^2 / (W + sqrt(eps))
  const Real s_eps = (eps > 0.5) ? 1.0 : 0.0;
  const Real u2 = u_hat[0]*u_hat[0] + u_hat[1]*u_hat[1] + u_hat[2]*u_hat[2];
  const Real W_excess = (W + s_eps > 1.0e-300) ? (u2 / (W + s_eps)) : 0.0;

  Real Y_dyn[3];
  for (int k = 0; k < 3; ++k) {
    Real yd = -W_excess * ap.dalp[k] - ct[k];
    for (int l = 0; l < 3; ++l) {
      yd += u_cov[l] * ap.dbeta[k][l] + ap.beta[l] * c[l][k];
    }
    Y_dyn[k] = yd;
  }

  for (int a = 0; a < 3; ++a) {
    stat_grad_alp_hat[a] = tr.Si[a][0]*ap.dalp[0]
                         + tr.Si[a][1]*ap.dalp[1]
                         + tr.Si[a][2]*ap.dalp[2];
    aEg_dyn[a] = tr.Si[a][0]*Y_dyn[0]
               + tr.Si[a][1]*Y_dyn[1]
               + tr.Si[a][2]*Y_dyn[2];
  }

  // Gravito-magnetic field Bg_hat[c] = eps_{cab} T[a][b], T[a][b] = e^p_a e^q_b c[p][q]
  Real cs[3][3], T[3][3];
  for (int p = 0; p < 3; ++p) {
    for (int b = 0; b < 3; ++b) {
      cs[p][b] = c[p][0]*tr.Si[b][0] + c[p][1]*tr.Si[b][1] + c[p][2]*tr.Si[b][2];
    }
  }
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      T[a][b] = tr.Si[a][0]*cs[0][b] + tr.Si[a][1]*cs[1][b] + tr.Si[a][2]*cs[2][b];
    }
  }
  Bg_hat[0] = T[1][2] - T[2][1];
  Bg_hat[1] = T[2][0] - T[0][2];
  Bg_hat[2] = T[0][1] - T[1][0];
}

//----------------------------------------------------------------------------------------
//! \fn TetradEvalRHS
//! \brief Evaluates 1/alpha-free equations of motion directly in comoving/Eulerian
//! orthonormal tetrad momentum (x^i, uhat_a) with optional Well-Balanced Majumdar-
//! Papapetrou extremal force splitting.
//!
//! Template parameters:
//!   MetricT  must provide IsStatic(), EvalAt(tau, x, AdmPoint&), and
//!            EvalDtGamma(tau, x, dt, dtg[3][3]) (or static zero).
//!   EmFieldT must provide EvalAt(tau, x, EmPoint&) and bool active.
//!   MpBgT    optional well-balanced MP background functor (EmvMpNone or EmvMpBackground).

template <class MetricT, class EmFieldT, class MpBgT>
KOKKOS_INLINE_FUNCTION
void TetradEvalRHS(const MetricT &met, const EmFieldT &emf, const MpBgT &mpbg,
                   const int triad_kind, const Real dt_step, const Real tau,
                   const Real x[3], const Real u_hat[3], const Real eps, const Real qm,
                   Real dx_dt[3], Real duhat_dt[3], Real &alp_out, Real &W_out,
                   Real &omega_c_out) {
  AdmPoint ap;
  met.EvalAt(tau, x, ap);

  Real dtg[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
  const bool is_static = met.IsStatic();
  if (!is_static) {
    met.EvalDtGamma(tau, x, dt_step, dtg);
  }

  Triad tr;
  BuildTriad(triad_kind, ap.g, tr);
  const Real sg = TetradSqrtGamma(triad_kind, tr);
  const Real isg = (sg > 1.0e-150) ? (1.0 / sg) : 0.0;

  const Real u2 = u_hat[0]*u_hat[0] + u_hat[1]*u_hat[1] + u_hat[2]*u_hat[2];
  const Real W = sqrt(eps + u2);
  const Real W_safe = (W > 1.0e-300) ? W : 1.0e-300;
  const Real iW = 1.0 / W_safe;
  const Real v_hat[3] = {u_hat[0]*iW, u_hat[1]*iW, u_hat[2]*iW};

  // Coordinate velocity dx^i/dt = alpha * e^i_a v_hat^a - beta^i
  for (int i = 0; i < 3; ++i) {
    const Real v_kin_i = tr.Si[0][i]*v_hat[0]
                       + tr.Si[1][i]*v_hat[1]
                       + tr.Si[2][i]*v_hat[2];
    dx_dt[i] = ap.alp * v_kin_i - ap.beta[i];
  }

  // Gravito-EM fields in orthonormal tetrad (with static -e^i_a d_i alpha separated)
  Real grad_alp_hat[3], aEg_dyn[3], Bg_hat[3];
  TetradGravitoEM(ap, dtg, is_static, triad_kind, tr, u_hat, eps, W_safe,
                  grad_alp_hat, aEg_dyn, Bg_hat);

  Real E_hat[3] = {0.0, 0.0, 0.0};
  Real B_hat[3] = {0.0, 0.0, 0.0};
  omega_c_out = 0.0;
  if (qm != 0.0 || mpbg.active) {
    EmPoint em;
    emf.EvalAt(tau, x, em);
    TetradProjectEM(tr, isg, em.E, em.B, E_hat, B_hat);
    if (qm != 0.0) {
      const Real Bmag = sqrt(B_hat[0]*B_hat[0] + B_hat[1]*B_hat[1] + B_hat[2]*B_hat[2]);
      omega_c_out = fabs(qm) * fabs(ap.alp) * Bmag * iW;
    }
  }

  // Total gravito- + electromagnetic rotation vector alpha * (Bg + (q/m) B_EM)
  const Real aBtot[3] = {
    ap.alp * (Bg_hat[0] + qm * B_hat[0]),
    ap.alp * (Bg_hat[1] + qm * B_hat[1]),
    ap.alp * (Bg_hat[2] + qm * B_hat[2])
  };
  const Real vxBtot[3] = {
    v_hat[1]*aBtot[2] - v_hat[2]*aBtot[1],
    v_hat[2]*aBtot[0] - v_hat[0]*aBtot[2],
    v_hat[0]*aBtot[1] - v_hat[1]*aBtot[0]
  };

  // Static balance term: for massive particles (eps == 1) with well-balanced MP,
  // pair (-grad_alp_hat + qm * alpha * E_hat) = (qm - s_mp) * alpha * E_hat
  //                                           + (s_mp * alpha * E_hat - grad_alp_hat)
  const Real s_eps = (eps > 0.5) ? 1.0 : 0.0;
  bool did_mp = false;
  if constexpr (std::is_same_v<MpBgT, EmvMpBackground>) {
    if (mpbg.active && eps > 0.5) {
      did_mp = true;
      Real smp = mpbg.sign_override;
      if (smp == 0.0) {
        const Real dot = grad_alp_hat[0]*E_hat[0] + grad_alp_hat[1]*E_hat[1]
                       + grad_alp_hat[2]*E_hat[2];
        smp = (dot >= 0.0) ? 1.0 : -1.0;
      }
      for (int a = 0; a < 3; ++a) {
        const Real detuned_E = (qm - smp) * ap.alp * E_hat[a];
        const Real mp_res    = smp * ap.alp * E_hat[a] - grad_alp_hat[a];
        duhat_dt[a] = detuned_E + mp_res + aEg_dyn[a] + vxBtot[a];
      }
      // Apply equilibrium or spherical/GPG MP residual cancellation in tetrad frame
      Real f_corr_cov[3] = {0.0, 0.0, 0.0};
      Real E_d[3];
      for (int i = 0; i < 3; ++i) {
        E_d[i] = tr.S[i][0]*E_hat[0] + tr.S[i][1]*E_hat[1] + tr.S[i][2]*E_hat[2];
      }
      EmvApplyMpCorrection(mpbg, ap, x, E_d, eps, qm, f_corr_cov);
      for (int a = 0; a < 3; ++a) {
        duhat_dt[a] += tr.Si[a][0]*f_corr_cov[0]
                     + tr.Si[a][1]*f_corr_cov[1]
                     + tr.Si[a][2]*f_corr_cov[2];
      }
    }
  }
  if (!did_mp) {
    for (int a = 0; a < 3; ++a) {
      duhat_dt[a] = -s_eps * grad_alp_hat[a] + qm * ap.alp * E_hat[a]
                    + aEg_dyn[a] + vxBtot[a];
    }
  }

  alp_out = ap.alp;
  W_out   = W_safe;
}

//----------------------------------------------------------------------------------------
//! \fn PushGL4TetradEmv
//! \brief Symplectic 2-stage 4th-order Gauss-Legendre (GL4) pusher in comoving/Eulerian
//! orthonormal tetrad momentum (x^i, uhat_a) with automatic cyclotron subcycling.
//! Accepts and returns coordinate covector momentum u_i (converting via exact triad at
//! start/end of step) so storage/deposition/diagnostics stay 100% unified while internal
//! force evaluation is immune to deep-throat gamma_{rr} -> inf cancellation.

template <class MetricT, class EmFieldT, class MpBgT>
KOKKOS_INLINE_FUNCTION
int PushGL4TetradEmv(const MetricT &met, const EmFieldT &emf, const MpBgT &mpbg,
                     const int triad_kind, const Real dt, const Real tol,
                     const int maxit, const int max_subcycles,
                     Real x[3], Real u_cov[3], const Real eps, const Real qm,
                     Real &dtau) {
  constexpr Real kSqrt3Over6 = 0.28867513459481288225457439025098;
  constexpr Real kC1  = 0.5  - kSqrt3Over6;
  constexpr Real kC2  = 0.5  + kSqrt3Over6;
  constexpr Real kA11 = 0.25;
  constexpr Real kA12 = 0.25 - kSqrt3Over6;
  constexpr Real kA21 = 0.25 + kSqrt3Over6;
  constexpr Real kA22 = 0.25;

  // Map initial coordinate covector u_i -> orthonormal tetrad momentum uhat_a at t^n
  AdmPoint ap0;
  met.EvalAt(0.0, x, ap0);
  Triad tr0;
  BuildTriad(triad_kind, ap0.g, tr0);
  Real uh[3];
  CoordCovToTetrad(tr0, u_cov, uh);

  Real kx0[3], ku0[3], alp0 = 1.0, W0 = 1.0, oc0 = 0.0;
  TetradEvalRHS(met, emf, mpbg, triad_kind, dt, 0.0, x, uh, eps, qm,
                kx0, ku0, alp0, W0, oc0);

  int nsub = 1;
  if (oc0 * fabs(dt) > 0.5 && max_subcycles > 1) {
    nsub = static_cast<int>(ceil(oc0 * fabs(dt) / 0.5));
    if (nsub > max_subcycles) nsub = max_subcycles;
    if (nsub < 1) nsub = 1;
  }

  const Real h = dt / static_cast<Real>(nsub);
  const Real inv_nsub = 1.0 / static_cast<Real>(nsub);
  dtau = 0.0;
  int max_it_used = 0;
  bool all_conv = true;

  for (int sub = 0; sub < nsub; ++sub) {
    const Real t_sub0 = static_cast<Real>(sub) * inv_nsub;
    const Real tau1 = t_sub0 + kC1 * inv_nsub;
    const Real tau2 = t_sub0 + kC2 * inv_nsub;
    const Real x0[3]  = {x[0], x[1], x[2]};
    const Real uh0[3] = {uh[0], uh[1], uh[2]};

    if (sub > 0) {
      TetradEvalRHS(met, emf, mpbg, triad_kind, dt, t_sub0, x0, uh0, eps, qm,
                    kx0, ku0, alp0, W0, oc0);
    }

    Real x1[3], u1[3], x2[3], u2[3];
    for (int i = 0; i < 3; ++i) {
      x1[i] = x0[i]  + (kC1 * h) * kx0[i];
      u1[i] = uh0[i] + (kC1 * h) * ku0[i];
      x2[i] = x0[i]  + (kC2 * h) * kx0[i];
      u2[i] = uh0[i] + (kC2 * h) * ku0[i];
    }

    Real k1x[3], k1u[3], k2x[3], k2u[3];
    Real alp1 = 1.0, W1 = 1.0, alp2 = 1.0, W2 = 1.0, oc_tmp = 0.0;
    TetradEvalRHS(met, emf, mpbg, triad_kind, dt, tau1, x1, u1, eps, qm,
                  k1x, k1u, alp1, W1, oc_tmp);
    TetradEvalRHS(met, emf, mpbg, triad_kind, dt, tau2, x2, u2, eps, qm,
                  k2x, k2u, alp2, W2, oc_tmp);

    int it = 0;
    bool conv = false;
    while (it < maxit) {
      ++it;
      for (int i = 0; i < 3; ++i) {
        x1[i] = x0[i]  + h * (kA11*k1x[i] + kA12*k2x[i]);
        u1[i] = uh0[i] + h * (kA11*k1u[i] + kA12*k2u[i]);
        x2[i] = x0[i]  + h * (kA21*k1x[i] + kA22*k2x[i]);
        u2[i] = uh0[i] + h * (kA21*k1u[i] + kA22*k2u[i]);
      }
      Real nk1x[3], nk1u[3], nk2x[3], nk2u[3];
      TetradEvalRHS(met, emf, mpbg, triad_kind, dt, tau1, x1, u1, eps, qm,
                    nk1x, nk1u, alp1, W1, oc_tmp);
      TetradEvalRHS(met, emf, mpbg, triad_kind, dt, tau2, x2, u2, eps, qm,
                    nk2x, nk2u, alp2, W2, oc_tmp);

      Real err = 0.0;
      for (int i = 0; i < 3; ++i) {
        const Real e1x = fabs(h*(nk1x[i] - k1x[i])) / (1.0 + fabs(x1[i]));
        const Real e1u = fabs(h*(nk1u[i] - k1u[i])) / (1.0 + fabs(u1[i]));
        const Real e2x = fabs(h*(nk2x[i] - k2x[i])) / (1.0 + fabs(x2[i]));
        const Real e2u = fabs(h*(nk2u[i] - k2u[i])) / (1.0 + fabs(u2[i]));
        err = fmax(err, fmax(fmax(e1x, e1u), fmax(e2x, e2u)));
        k1x[i] = nk1x[i]; k1u[i] = nk1u[i];
        k2x[i] = nk2x[i]; k2u[i] = nk2u[i];
      }
      if (err < tol) { conv = true; break; }
    }

    if (it > max_it_used) max_it_used = it;
    if (!conv) all_conv = false;
    for (int i = 0; i < 3; ++i) {
      x[i]  = x0[i]  + 0.5 * h * (k1x[i] + k2x[i]);
      uh[i] = uh0[i] + 0.5 * h * (k1u[i] + k2u[i]);
    }
    dtau += 0.5 * h * (alp1 / W1 + alp2 / W2);
  }

  // Map final orthonormal tetrad momentum uhat_a -> coordinate covector u_i at t^{n+1}
  AdmPoint ap1;
  met.EvalAt(1.0, x, ap1);
  Triad tr1;
  BuildTriad(triad_kind, ap1.g, tr1);
  TetradToCoordCov(tr1, uh, u_cov);

  return all_conv ? max_it_used : -max_it_used;
}

//----------------------------------------------------------------------------------------
//! \fn PushMidpointTetradEmv
//! \brief Symplectic 1-stage implicit midpoint (GL2) pusher in orthonormal tetrad
//! momentum (x^i, uhat_a) with automatic cyclotron subcycling.

template <class MetricT, class EmFieldT, class MpBgT>
KOKKOS_INLINE_FUNCTION
int PushMidpointTetradEmv(const MetricT &met, const EmFieldT &emf, const MpBgT &mpbg,
                          const int triad_kind, const Real dt, const Real tol,
                          const int maxit, const int max_subcycles,
                          Real x[3], Real u_cov[3], const Real eps, const Real qm,
                          Real &dtau) {
  AdmPoint ap0;
  met.EvalAt(0.0, x, ap0);
  Triad tr0;
  BuildTriad(triad_kind, ap0.g, tr0);
  Real uh[3];
  CoordCovToTetrad(tr0, u_cov, uh);

  Real kx0[3], ku0[3], alp0 = 1.0, W0 = 1.0, oc0 = 0.0;
  TetradEvalRHS(met, emf, mpbg, triad_kind, dt, 0.0, x, uh, eps, qm,
                kx0, ku0, alp0, W0, oc0);

  int nsub = 1;
  if (oc0 * fabs(dt) > 0.5 && max_subcycles > 1) {
    nsub = static_cast<int>(ceil(oc0 * fabs(dt) / 0.5));
    if (nsub > max_subcycles) nsub = max_subcycles;
    if (nsub < 1) nsub = 1;
  }

  const Real h = dt / static_cast<Real>(nsub);
  const Real inv_nsub = 1.0 / static_cast<Real>(nsub);
  dtau = 0.0;
  int max_it_used = 0;
  bool all_conv = true;

  for (int sub = 0; sub < nsub; ++sub) {
    const Real t_mid = (static_cast<Real>(sub) + 0.5) * inv_nsub;
    const Real x0[3]  = {x[0], x[1], x[2]};
    const Real uh0[3] = {uh[0], uh[1], uh[2]};

    Real kxm[3], kum[3], alpm = 1.0, Wm = 1.0, ocm = 0.0;
    if (sub == 0) {
      for (int i = 0; i < 3; ++i) { kxm[i] = kx0[i]; kum[i] = ku0[i]; }
    } else {
      TetradEvalRHS(met, emf, mpbg, triad_kind, dt, static_cast<Real>(sub)*inv_nsub,
                    x0, uh0, eps, qm, kxm, kum, alpm, Wm, ocm);
    }

    Real x1[3] = {x0[0] + h*kxm[0], x0[1] + h*kxm[1], x0[2] + h*kxm[2]};
    Real u1[3] = {uh0[0] + h*kum[0], uh0[1] + h*kum[1], uh0[2] + h*kum[2]};

    int it = 0;
    bool conv = false;
    while (it < maxit) {
      ++it;
      const Real xb[3] = {0.5*(x0[0] + x1[0]), 0.5*(x0[1] + x1[1]), 0.5*(x0[2] + x1[2])};
      const Real ub[3] = {0.5*(uh0[0] + u1[0]), 0.5*(uh0[1] + u1[1]), 0.5*(uh0[2] + u1[2])};
      TetradEvalRHS(met, emf, mpbg, triad_kind, dt, t_mid, xb, ub, eps, qm,
                    kxm, kum, alpm, Wm, ocm);

      Real err = 0.0;
      for (int i = 0; i < 3; ++i) {
        const Real xn = x0[i]  + h * kxm[i];
        const Real un = uh0[i] + h * kum[i];
        const Real ex = fabs(xn - x1[i]) / (1.0 + fabs(xn));
        const Real eu = fabs(un - u1[i]) / (1.0 + fabs(un));
        err = fmax(err, fmax(ex, eu));
        x1[i] = xn;
        u1[i] = un;
      }
      if (err < tol) { conv = true; break; }
    }

    if (it > max_it_used) max_it_used = it;
    if (!conv) all_conv = false;
    for (int i = 0; i < 3; ++i) {
      x[i]  = x1[i];
      uh[i] = u1[i];
    }
    dtau += h * alpm / Wm;
  }

  AdmPoint ap1;
  met.EvalAt(1.0, x, ap1);
  Triad tr1;
  BuildTriad(triad_kind, ap1.g, tr1);
  TetradToCoordCov(tr1, uh, u_cov);

  return all_conv ? max_it_used : -max_it_used;
}

} // namespace nrpic

#endif // PARTICLES_NRPIC_TETRAD_HPP_
