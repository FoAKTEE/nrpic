//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file emv_tests.cpp
//! \brief Problem generator and analytical verification suite for 3+1 curved-spacetime
//! Einstein-Maxwell-Vlasov (EMV), pgen_name = emv_tests (or emv).
//!
//! <problem> mode selects one of four physics verification suites:
//!   wave        (Suite 1) Vacuum 3D oblique EM wave in Minkowski or spatially varying
//!               non-diagonal curved static metric (exact Weyl-covariant curved dispersion
//!               as well as general refractive curved static metric & hyperbolic
//!               divergence-cleaning damping test); computes exact L1/L2/Linf wave errors
//!               at t = tlim for 4th/6th-order convergence plus div E & div B norms.
//!   gyro        (Suite 2A) Relativistic charged particle(s) in uniform EM field or
//!               inhomogeneous static curved metric + stationary EM field; verifies GL4
//!               symplectic/canonical momentum, Killing energy, mass-shell, and exact
//!               cyclotron / ExB trajectory accuracy.
//!   continuity  (Suite 2B) Relativistic counter-streaming multi-species charged plasma on
//!               a warped non-diagonal 3D curved metric; verifies exact Esirkepov
//!               cell-split ray-integral discrete continuity (d_t rho_Q + div J = 0) and
//!               curved-space Gauss's law (D_i E^i - 4 pi rho_q = 0).
//!   rn          (Suite 3) Charged test particle / ring cloud around a static
//!               Reissner-Nordstrom black hole (|Q|/M up to 0.999) in horizon-penetrating
//!               Generalized Painleve-Gullstrand (gpg) or Cartesian Kerr-Schild (ks)
//!               coordinates: static radial hovering equilibrium, equatorial circular
//!               orbital frequency Omega_circ, smooth horizon plunge across R_+, and
//!               exterior Maxwell constraint cleanliness.
//!   collapse    (Suite 4) Self-consistent dynamical 3+1 Z4c + Maxwell + charged Vlasov
//!               spherical compact C^4 cloud solved with the exact nonlinear radial
//!               Hamiltonian constraint ODE matched to exterior isotropic RN; tests total
//!               T^{kin}_{munu} + T^{EM}_{munu} ADM Hamiltonian/momentum convergence and
//!               subcritical electrostatic dispersal (|q|/m > 1) vs extremal |Q|/M = 1
//!               Majumdar-Papapetrou critical balance (|q|/m = 1) vs gravitational
//!               collapse (|q|/m < 1).

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>
#include <type_traits>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "maxwell/maxwell.hpp"
#include "particles/particles.hpp"
#include "pgen/pgen.hpp"

namespace {

constexpr Real kTwoPi = 6.283185307179586476925286766559;

[[noreturn]] void EmvFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in emv_tests.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

enum EmvMode {
  kModeWave = 0,
  kModeGyro = 1,
  kModeContinuity = 2,
  kModeRN = 3,
  kModeCollapse = 4
};

enum EmvMetricKind {
  kMetMinkowski = 0,
  kMetCurvedWeyl = 1,
  kMetCurvedGeneral = 2,
  kMetCurvedStatic1D = 3,
  kMetRN_GPG = 4,
  kMetRN_KS = 5
};

enum EmvRNCase {
  kRNHover = 0,
  kRNOrbit = 1,
  kRNPlunge = 2
};

// SFINAE helpers to read optional EMV continuity/Gauss diagnostics from Particles
// regardless of exact struct/field naming in particles/nrpic_emv.{hpp,cpp}.
template <typename T, typename = void>
struct HasDirectLastContErr : std::false_type {};
template <typename T>
struct HasDirectLastContErr<T, std::void_t<decltype(std::declval<T>().emv_last_cont_err)>>
    : std::true_type {};

template <typename T, typename = void>
struct HasDirectMaxContErr : std::false_type {};
template <typename T>
struct HasDirectMaxContErr<T, std::void_t<decltype(std::declval<T>().emv_max_cont_err)>>
    : std::true_type {};

template <typename T, typename = void>
struct HasDirectMaxGaussErr : std::false_type {};
template <typename T>
struct HasDirectMaxGaussErr<T, std::void_t<decltype(std::declval<T>().emv_max_gauss_err)>>
    : std::true_type {};

template <typename T>
Real GetPartLastContErr(const T *pp) {
  if constexpr (HasDirectLastContErr<T>::value) {
    return pp->emv_last_cont_err;
  }
  return -1.0;
}

template <typename T>
Real GetPartMaxContErr(const T *pp) {
  if constexpr (HasDirectMaxContErr<T>::value) {
    return pp->emv_max_cont_err;
  } else if constexpr (HasDirectLastContErr<T>::value) {
    return pp->emv_last_cont_err;
  }
  return -1.0;
}

template <typename T>
Real GetPartMaxGaussErr(const T *pp) {
  if constexpr (HasDirectMaxGaussErr<T>::value) {
    return pp->emv_max_gauss_err;
  }
  return -1.0;
}

// POD state shared across setup, static ADM callback, and finalize diagnostics
struct EmvState {
  int mode = kModeWave;
  int metric_kind = kMetMinkowski;
  int rn_case = kRNOrbit;

  // Domain lower corner & lengths
  Real x0[3] = {0.0, 0.0, 0.0};
  Real dom_len[3] = {1.0, 1.0, 1.0};

  // Wave & metric parameters (Suites 1 & 2)
  Real amp = 0.1;
  Real circ = 1.0;             // 1.0 = circular, 0.0 = linear polarization
  Real div_clean_amp = 0.0;    // longitudinal Gauss-violation test amplitude
  Real kvec[3] = {0.0, 0.0, 0.0};
  Real qvec[3] = {0.0, 0.0, 0.0};
  Real kmag_flat = 0.0;
  Real kmag_m = 0.0;
  Real omega = 0.0;
  Real e1[3] = {0.0, 1.0, 0.0};
  Real e2[3] = {0.0, 0.0, 1.0};
  Real alpha0 = 1.0;
  Real alpha_amp = 0.0;
  Real psi0 = 1.0;
  Real psi_amp = 0.0;
  Real shift_amp = 0.0;
  Real beta0[3] = {0.0, 0.0, 0.0};
  Real m_dd[6] = {1.0, 0.0, 0.0, 1.0, 0.0, 1.0}; // xx, xy, xz, yy, yz, zz
  Real det_m = 1.0;
  Real sqrt_m = 1.0;

  // Gyro / 1D static curved background parameters (Suite 2A)
  Real E0[3] = {0.0, 0.0, 0.0};
  Real B0[3] = {0.0, 0.0, 1.0};
  Real phi_e_amp = 0.0;        // A_0(x) = -phi_e_amp * cos(kx*(x-x0))
  Real ay_amp = 0.0;           // A_y(x) = ay_amp * cos(kx*(x-x0))
  Real p_mass = 1.0;
  Real q_over_m = 1.0;
  Real px0[3] = {0.0, 0.0, 0.0};
  Real pu0[3] = {1.0, 0.0, 0.0};
  Real E_kill_init = 0.0;
  Real P_can_init = 0.0;
  Real W_init = 1.0;

  // Reissner-Nordstrom parameters (Suite 3)
  Real bh_mass = 1.0;
  Real bh_charge = 0.999;
  Real r_core = 0.65;
  Real r0 = 5.0;
  Real r_eval_min = 2.0;
  Real omega_exact = 0.0;
  Real L_exact = 0.0;
  int n_ring = 1;

  // Coupled spherical collapse parameters (Suite 4)
  Real cloud_m0 = 0.25;
  Real cloud_rc = 3.0;
  Real cloud_m_adm = 0.25;
  Real cloud_q_tot = 0.0;
  Real cloud_u_rad = 0.0;
  Real rms_r_init = 0.0;
  Real alpha_c_init = 1.0;
  Real E_em_init = 0.0;
  Real divE_l2_init = 0.0;
};

EmvState g_emv;

//----------------------------------------------------------------------------------------
// Device-callable ADM metric evaluator for static backgrounds (Suites 1, 2, 3)

KOKKOS_INLINE_FUNCTION
void EvalStaticADMPoint(const EmvState &st, const Real x, const Real y, const Real z,
                        Real &alp, Real beta[3], Real g_dd[6], Real &psi4) {
  if (st.metric_kind == kMetMinkowski) {
    alp = st.alpha0;
    beta[0] = st.beta0[0];
    beta[1] = st.beta0[1];
    beta[2] = st.beta0[2];
    g_dd[0] = st.m_dd[0]; g_dd[1] = st.m_dd[1]; g_dd[2] = st.m_dd[2];
    g_dd[3] = st.m_dd[3]; g_dd[4] = st.m_dd[4]; g_dd[5] = st.m_dd[5];
    psi4 = pow(st.det_m, 1.0 / 3.0);
  } else if (st.metric_kind == kMetCurvedWeyl) {
    const Real phiq = st.qvec[0] * (x - st.x0[0]) + st.qvec[1] * (y - st.x0[1]) +
                      st.qvec[2] * (z - st.x0[2]);
    const Real psi = st.psi0 * (1.0 + st.psi_amp * cos(phiq));
    const Real p2 = psi * psi;
    const Real p4 = p2 * p2;
    alp = st.alpha0 * p2;
    beta[0] = st.beta0[0];
    beta[1] = st.beta0[1];
    beta[2] = st.beta0[2];
    for (int c = 0; c < 6; ++c) g_dd[c] = p4 * st.m_dd[c];
    psi4 = p4 * pow(st.det_m, 1.0 / 3.0);
  } else if (st.metric_kind == kMetCurvedGeneral) {
    const Real phiq = st.qvec[0] * (x - st.x0[0]) + st.qvec[1] * (y - st.x0[1]) +
                      st.qvec[2] * (z - st.x0[2]);
    const Real cs = cos(phiq), sn = sin(phiq);
    const Real psi = st.psi0 * (1.0 + st.psi_amp * cs);
    const Real p4 = (psi * psi) * (psi * psi);
    alp = st.alpha0 * (1.0 + st.alpha_amp * cs);
    beta[0] = st.beta0[0] + st.shift_amp * sn;
    beta[1] = st.beta0[1] + 0.5 * st.shift_amp * cs;
    beta[2] = st.beta0[2];
    for (int c = 0; c < 6; ++c) g_dd[c] = p4 * st.m_dd[c];
    psi4 = p4 * pow(st.det_m, 1.0 / 3.0);
  } else if (st.metric_kind == kMetCurvedStatic1D) {
    const Real phix = st.qvec[0] * (x - st.x0[0]);
    const Real cs = cos(phix), sn = sin(phix);
    const Real psi = st.psi0 * (1.0 + st.psi_amp * cs);
    const Real p4 = (psi * psi) * (psi * psi);
    alp = st.alpha0 * (1.0 + st.alpha_amp * cs);
    beta[0] = 0.0;
    beta[1] = st.shift_amp * sn;
    beta[2] = 0.0;
    g_dd[0] = p4; g_dd[1] = 0.0; g_dd[2] = 0.0;
    g_dd[3] = p4; g_dd[4] = 0.0; g_dd[5] = p4;
    psi4 = p4;
  } else if (st.metric_kind == kMetRN_GPG) {
    // Horizon-penetrating Generalized Painleve-Gullstrand Reissner-Nordstrom:
    // Exact RN outside r > r_core (< R_- < R_+), C^infinity smooth regularization inside.
    const Real r2 = x * x + y * y + z * z;
    const Real r = sqrt(r2);
    const Real rc2 = st.r_core * st.r_core;
    const Real r_eff = (r > st.r_core) ? r : sqrt(r2 + rc2 * (1.0 - r2 / rc2) * (1.0 - r2 / rc2));
    // Smoothly transition r_reg = r outside r_core, finite > r_core/sqrt(2) at r=0:
    // Use C^3 smooth blend if r < r_core so derivatives are smooth on Cartesian mesh
    Real r_use = r;
    if (r < st.r_core) {
      const Real u = r2 / rc2; // in [0, 1)
      // Match value r_core and 1st/2nd/3rd derivatives at u = 1:
      // s(u) = r_core * (5/8 + (3/4)u - (1/2)u^2 + (1/8)u^3)? Check at u=1:
      // s(1) = 1, s'(1) = 3/4 - 1 + 3/8 = 1/8 != 1/2.
      // Match f(u) = sqrt(u) at u=1: f(1)=1, f'(1)=1/2, f''(1)=-1/4, f'''(1)=3/8.
      const Real d = u - 1.0;
      r_use = st.r_core * (1.0 + 0.5 * d - 0.125 * d * d + 0.0625 * d * d * d);
    }
    (void)r_eff;
    const Real mu = 2.0 * st.bh_mass / r_use - (st.bh_charge * st.bh_charge) / (r_use * r_use);
    // Extremal-safe regularized shift (Strategy 1, 03_emv_extremal_collapse_carbon.md §3.2)
    const Real delta_v = 1.0e-6;
    const Real vsh = (mu > 0.0 && r >= st.r_core)
                         ? sqrt(mu)
                         : sqrt(0.5 * (mu + sqrt(mu * mu + delta_v * delta_v)));
    const Real inv_r = (r > 1.0e-14) ? (1.0 / r) : 0.0;
    // Vanish cleanly as r -> 0 by multiplying inside r_core with smooth r/r_use
    const Real env = (r < st.r_core) ? (r / r_use) : 1.0;
    alp = 1.0;
    beta[0] = vsh * env * x * inv_r;
    beta[1] = vsh * env * y * inv_r;
    beta[2] = vsh * env * z * inv_r;
    g_dd[0] = 1.0; g_dd[1] = 0.0; g_dd[2] = 0.0;
    g_dd[3] = 1.0; g_dd[4] = 0.0; g_dd[5] = 1.0;
    psi4 = 1.0;
  } else {
    // Cartesian Kerr-Schild Reissner-Nordstrom
    const Real r2 = x * x + y * y + z * z;
    const Real r = sqrt(r2);
    const Real rc2 = st.r_core * st.r_core;
    Real r_use = r;
    if (r < st.r_core) {
      const Real d = (r2 / rc2) - 1.0;
      r_use = st.r_core * (1.0 + 0.5 * d - 0.125 * d * d + 0.0625 * d * d * d);
    }
    const Real twoH =
        2.0 * st.bh_mass / r_use - (st.bh_charge * st.bh_charge) / (r_use * r_use);
    const Real env = (r < st.r_core) ? (r2 / (r_use * r_use)) : 1.0;
    const Real h_eff = fmax(-0.8, twoH * env);
    const Real inv_r = (r > 1.0e-14) ? (1.0 / r) : 0.0;
    const Real nx = x * inv_r, ny = y * inv_r, nz = z * inv_r;
    const Real det = 1.0 + h_eff;
    alp = 1.0 / sqrt(det);
    const Real bf = h_eff / det;
    beta[0] = bf * nx;
    beta[1] = bf * ny;
    beta[2] = bf * nz;
    g_dd[0] = 1.0 + h_eff * nx * nx;
    g_dd[1] = h_eff * nx * ny;
    g_dd[2] = h_eff * nx * nz;
    g_dd[3] = 1.0 + h_eff * ny * ny;
    g_dd[4] = h_eff * ny * nz;
    g_dd[5] = 1.0 + h_eff * nz * nz;
    psi4 = pow(det, 1.0 / 3.0);
  }
}

void EmvSetStaticADM(MeshBlockPack *pmbp) {
  auto &indcs = pmbp->pmesh->mb_indcs;
  auto &size = pmbp->pmb->mb_size;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ng = indcs.ng;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
  const int nmb = pmbp->nmb_thispack;
  auto &adm = pmbp->padm->adm;
  const EmvState st = g_emv;

  par_for("emv_static_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
    const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
    const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
    Real alp = 1.0, beta[3] = {0.0, 0.0, 0.0}, g[6] = {1.0, 0.0, 0.0, 1.0, 0.0, 1.0};
    Real psi4 = 1.0;
    EvalStaticADMPoint(st, x, y, z, alp, beta, g, psi4);
    adm.alpha(m, k, j, i) = alp;
    adm.psi4(m, k, j, i) = psi4;
    adm.beta_u(m, 0, k, j, i) = beta[0];
    adm.beta_u(m, 1, k, j, i) = beta[1];
    adm.beta_u(m, 2, k, j, i) = beta[2];
    adm.g_dd(m, 0, 0, k, j, i) = g[0];
    adm.g_dd(m, 0, 1, k, j, i) = g[1];
    adm.g_dd(m, 0, 2, k, j, i) = g[2];
    adm.g_dd(m, 1, 1, k, j, i) = g[3];
    adm.g_dd(m, 1, 2, k, j, i) = g[4];
    adm.g_dd(m, 2, 2, k, j, i) = g[5];
    for (int a = 0; a < 3; ++a) {
      for (int b = a; b < 3; ++b) {
        adm.vK_dd(m, a, b, k, j, i) = 0.0;
      }
    }
  });
}

//----------------------------------------------------------------------------------------
// Exact analytical 3D EM wave evaluator (Minkowski & curved Weyl static metrics)

KOKKOS_INLINE_FUNCTION
void EvalExactWave(const EmvState &st, const Real x, const Real y, const Real z,
                   const Real t, Real E_dens[3], Real B_dens[3]) {
  const Real phase = st.kvec[0] * (x - st.x0[0]) + st.kvec[1] * (y - st.x0[1]) +
                     st.kvec[2] * (z - st.x0[2]) - st.omega * t;
  const Real cs = cos(phase), sn = sin(phase);
  const Real fac = st.amp * st.sqrt_m;
  for (int d = 0; d < 3; ++d) {
    E_dens[d] = fac * (st.e1[d] * cs + st.circ * st.e2[d] * sn);
    B_dens[d] = fac * (st.e2[d] * cs - st.circ * st.e1[d] * sn);
  }
  if (t == 0.0 && st.div_clean_amp != 0.0 && st.kmag_flat > 0.0) {
    const Real p0 = st.kvec[0] * (x - st.x0[0]) + st.kvec[1] * (y - st.x0[1]) +
                    st.kvec[2] * (z - st.x0[2]);
    const Real s0 = st.div_clean_amp * sin(p0) / (st.kmag_flat * st.kmag_flat);
    for (int d = 0; d < 3; ++d) {
      E_dens[d] += st.kvec[d] * s0;
    }
  }
}

//----------------------------------------------------------------------------------------
// Compact C^4 spherical density & enclosed mass/charge for Suite 4:
//   rho_M(r) = rho0 * (1 - r^2 / R_c^2)_+^5
//   M_0(r)   = M0 * (9009/256) * u^3 * (1/3 - u^2 + 10/7 u^4 - 10/9 u^6 + 5/11 u^8 - 1/13 u^10)

KOKKOS_INLINE_FUNCTION
Real SphericalPolyFactor(const Real u2) {
  return (1.0 / 3.0) +
         u2 * (-1.0 +
               u2 * ((10.0 / 7.0) +
                     u2 * ((-10.0 / 9.0) + u2 * ((5.0 / 11.0) - u2 * (1.0 / 13.0)))));
}

KOKKOS_INLINE_FUNCTION
Real SphericalRhoM(const Real m0, const Real rc, const Real r) {
  if (r >= rc) return 0.0;
  const Real u2 = (r * r) / (rc * rc);
  const Real om = 1.0 - u2;
  const Real om2 = om * om;
  const Real om5 = om2 * om2 * om;
  const Real rho0 = (9009.0 * m0) / (1024.0 * M_PI * rc * rc * rc);
  return rho0 * om5;
}

// Nonlinear radial Hamiltonian constraint ODE RHS on [0, R_c] for y = (psi, dpsi/dr):
//   psi'' + (2/r) psi' = -2 pi rho_M(r) / psi - Q_enc(r)^2 / (4 r^4 psi^3)
// At r = 0, regularity psi'(0) = 0 gives psi''(0) = -(2/3) pi rho_M(0) / psi(0).
void SolveSphericalEMVConstraint(const Real m0, const Real rc, const Real q_over_m,
                                 const int ntab, std::vector<Real> &psi_tab,
                                 std::vector<Real> &dpsi_tab, Real &m_adm_out) {
  psi_tab.assign(ntab + 1, 1.0);
  dpsi_tab.assign(ntab + 1, 0.0);
  const Real dr = rc / static_cast<Real>(ntab);
  const Real q_tot = q_over_m * m0;

  auto integrate = [&](const Real psi_c, Real &psi_end, Real &dpsi_end, bool store) {
    Real psi = psi_c;
    Real dpsi = 0.0;
    if (store) {
      psi_tab[0] = psi;
      dpsi_tab[0] = 0.0;
    }
    auto accel = [&](const Real r, const Real p, const Real dp) -> Real {
      const Real p_safe = std::max(p, 1.0e-8);
      const Real rho = SphericalRhoM(m0, rc, r);
      if (r < 1.0e-12 * rc) {
        return -(2.0 * M_PI / 3.0) * rho / p_safe;
      }
      const Real u = r / rc;
      const Real u2 = u * u;
      // Q_enc(r) / r^2 = q_over_m * M0 * (9009/256) * (r / R_c^3) * Poly(u^2)
      const Real e_rad = (r < rc)
                             ? (q_over_m * m0 * (9009.0 / 256.0) * (r / (rc * rc * rc)) *
                                SphericalPolyFactor(u2))
                             : (q_tot / (r * r));
      return -(2.0 / r) * dp - 2.0 * M_PI * rho / p_safe -
             0.25 * (e_rad * e_rad) / (p_safe * p_safe * p_safe);
    };

    for (int i = 0; i < ntab; ++i) {
      const Real r = i * dr;
      const Real k1_p = dpsi;
      const Real k1_v = accel(r, psi, dpsi);

      const Real r_mid = r + 0.5 * dr;
      const Real k2_p = dpsi + 0.5 * dr * k1_v;
      const Real k2_v = accel(r_mid, psi + 0.5 * dr * k1_p, k2_p);

      const Real k3_p = dpsi + 0.5 * dr * k2_v;
      const Real k3_v = accel(r_mid, psi + 0.5 * dr * k2_p, k3_p);

      const Real r_end = (i == ntab - 1) ? rc : (r + dr);
      const Real k4_p = dpsi + dr * k3_v;
      const Real k4_v = accel(r_end, psi + dr * k3_p, k4_p);

      psi += (dr / 6.0) * (k1_p + 2.0 * k2_p + 2.0 * k3_p + k4_p);
      dpsi += (dr / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v);
      if (store) {
        psi_tab[i + 1] = psi;
        dpsi_tab[i + 1] = dpsi;
      }
    }
    psi_end = psi;
    dpsi_end = dpsi;
  };

  auto residual = [&](const Real psi_c, Real &m_adm) -> Real {
    Real pe = 1.0, dpe = 0.0;
    integrate(psi_c, pe, dpe, false);
    // Exact exterior isotropic RN matching at r = R_c:
    // u = psi^2 = 1 + M_ADM/r + (M_ADM^2 - Q_tot^2)/(4 r^2)
    // 2 u(R_c) + R_c u'(R_c) = 2 + M_ADM / R_c
    m_adm = rc * (2.0 * pe * pe + 2.0 * rc * pe * dpe - 2.0);
    const Real u_match =
        1.0 + m_adm / rc + (m_adm * m_adm - q_tot * q_tot) / (4.0 * rc * rc);
    return pe * pe - u_match;
  };

  // Bracket psi_c > 1 and solve residual(psi_c) = 0 to machine precision
  Real lo = 1.0, hi = 1.5, m_tmp = 0.0;
  Real flo = residual(lo, m_tmp);
  Real fhi = residual(hi, m_tmp);
  int expand = 0;
  while (flo * fhi > 0.0 && expand < 30) {
    hi = 1.0 + 2.0 * (hi - 1.0);
    fhi = residual(hi, m_tmp);
    ++expand;
  }
  if (flo * fhi > 0.0) {
    EmvFatal("SolveSphericalEMVConstraint: failed to bracket central conformal factor "
             "(cloud compactness exceeds isotropic horizon bifurcation)");
  }
  Real mid = 0.5 * (lo + hi);
  for (int it = 0; it < 70; ++it) {
    mid = 0.5 * (lo + hi);
    const Real fm = residual(mid, m_adm_out);
    if (std::fabs(fm) < 1.0e-15 || (hi - lo) < 1.0e-15) break;
    if (flo * fm <= 0.0) {
      hi = mid;
      fhi = fm;
    } else {
      lo = mid;
      flo = fm;
    }
  }
  Real pe = 1.0, dpe = 0.0;
  integrate(mid, pe, dpe, true);
  (void)residual(mid, m_adm_out);
}

//----------------------------------------------------------------------------------------
// End-of-run analytical verification & summary writer enrolled in pgen_final_func

void EmvTestsFinalize(ParameterInput *pin, Mesh *pm) {
  MeshBlockPack *pmbp = pm->pmb_pack;
  auto &indcs = pm->mb_indcs;
  auto &size = pmbp->pmb->mb_size;
  const int is = indcs.is;
  const int js = indcs.js;
  const int ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmbp->nmb_thispack;
  const Real t_end = pm->time;
  const EmvState st = g_emv;

  maxwell::Maxwell *pmx = pmbp->pmaxwell;
  if (pmx != nullptr) {
    pmx->ComputeDiagnostics();
  }
  const std::string base = pin->GetString("job", "basename");

  // ---- Suite 1: Vacuum 3D EM wave convergence & constraint conservation ----
  if (st.mode == kModeWave && pmx != nullptr) {
    auto u0 = pmx->u0;
    const int nmkji = nmb * nx3 * nx2 * nx1;
    const int nkji = nx3 * nx2 * nx1;
    const int nji = nx2 * nx1;

    array_sum::GlobalSum sum_err;
    Real max_err_e = 0.0, max_err_b = 0.0;
    Kokkos::parallel_reduce("emv_wave_err", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int idx, array_sum::GlobalSum &lsum, Real &lmax_e, Real &lmax_b) {
      const int m = idx / nkji;
      int rem = idx - m * nkji;
      const int k = rem / nji + ks;
      rem -= (k - ks) * nji;
      const int j = rem / nx1 + js;
      const int i = (rem - (j - js) * nx1) + is;

      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real vol = size.d_view(m).dx1 * size.d_view(m).dx2 * size.d_view(m).dx3;

      Real Ee[3], Be[3];
      EvalExactWave(st, x, y, z, t_end, Ee, Be);

      array_sum::GlobalSum v;
      for (int d = 0; d < 3; ++d) {
        const Real de = fabs(u0(m, maxwell::Maxwell::I_EM_EX + d, k, j, i) - Ee[d]);
        const Real db = fabs(u0(m, maxwell::Maxwell::I_EM_BX + d, k, j, i) - Be[d]);
        v.the_array[d] = vol * de;
        v.the_array[3 + d] = vol * db;
        v.the_array[6 + d] = vol * de * de;
        v.the_array[9 + d] = vol * db * db;
        lmax_e = fmax(lmax_e, de);
        lmax_b = fmax(lmax_b, db);
      }
      v.the_array[12] = vol;
      lsum += v;
    }, Kokkos::Sum<array_sum::GlobalSum>(sum_err), Kokkos::Max<Real>(max_err_e),
       Kokkos::Max<Real>(max_err_b));

#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, sum_err.the_array, 13, MPI_ATHENA_REAL, MPI_SUM,
                  MPI_COMM_WORLD);
    MPI_Allreduce(MPI_IN_PLACE, &max_err_e, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
    MPI_Allreduce(MPI_IN_PLACE, &max_err_b, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif

    const Real vol_tot = std::max(sum_err.the_array[12], 1.0e-30);
    Real l1_vec[6], l2_sum = 0.0, rms_l1 = 0.0;
    for (int c = 0; c < 6; ++c) {
      l1_vec[c] = sum_err.the_array[c] / vol_tot;
      rms_l1 += l1_vec[c] * l1_vec[c];
      l2_sum += sum_err.the_array[6 + c] / vol_tot;
    }
    rms_l1 = std::sqrt(rms_l1);
    const Real l2_tot = std::sqrt(l2_sum);
    const Real linf_tot = std::max(max_err_e, max_err_b);
    const Real divE_ratio =
        (st.divE_l2_init > 0.0) ? (pmx->diag.rms_divE / st.divE_l2_init) : 0.0;
    const Real rel_E_em =
        (st.E_em_init > 0.0) ? std::fabs(pmx->diag.E_em - st.E_em_init) / st.E_em_init : 0.0;

    if (global_variable::my_rank == 0) {
      std::printf(
          "EMV_WAVE_SUMMARY Nx=%d,%d,%d cycle=%d t=%.12e fd_order=%d "
          "RMS_L1=%.12e L2=%.12e Linf=%.12e max_divE=%.12e rms_divE=%.12e "
          "max_divB=%.12e rms_divB=%.12e rel_dE_em=%.12e divE_damp_ratio=%.12e\n",
          pm->mesh_indcs.nx1, pm->mesh_indcs.nx2, pm->mesh_indcs.nx3, pm->ncycle, t_end,
          pmx->EffectiveFDOrder(), rms_l1, l2_tot, linf_tot, pmx->diag.max_divE,
          pmx->diag.rms_divE, pmx->diag.max_divB, pmx->diag.rms_divB, rel_E_em,
          divE_ratio);

      const std::string fname = base + "-errs.dat";
      const bool exists = (std::fopen(fname.c_str(), "r") != nullptr);
      std::FILE *fp = std::fopen(fname.c_str(), "a");
      if (fp != nullptr) {
        if (!exists) {
          std::fprintf(fp,
                       "# Nx1  Nx2  Nx3  Ncycle  FD  RMS_L1             L2_tot             "
                       "Linf_tot           max_divE           max_divB           "
                       "rel_dE_em          divE_damp_ratio\n");
        }
        std::fprintf(fp,
                     "%04d  %04d  %04d  %06d  %d   %.12e %.12e %.12e %.12e %.12e %.12e %.12e\n",
                     pm->mesh_indcs.nx1, pm->mesh_indcs.nx2, pm->mesh_indcs.nx3,
                     pm->ncycle, pmx->EffectiveFDOrder(), rms_l1, l2_tot, linf_tot,
                     pmx->diag.max_divE, pmx->diag.max_divB, rel_E_em, divE_ratio);
        std::fclose(fp);
      }
    }
    return;
  }

  // ---- Suite 2A: Relativistic gyro / curved canonical invariants ----
  if (st.mode == kModeGyro && pmbp->ppart != nullptr) {
    particles::Particles *pp = pmbp->ppart;
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), pp->prtcl_rdata);
    if (pp->nprtcl_thispack > 0 && global_variable::my_rank == 0) {
      const Real x = rh(IPX, 0), y = rh(IPY, 0), z = rh(IPZ, 0);
      const Real ux = rh(IPVX, 0), uy = rh(IPVY, 0), uz = rh(IPVZ, 0);

      Real pos_err = 0.0, u_err = 0.0, rel_W_err = 0.0, rel_E_err = 0.0, can_err = 0.0;
      if (st.metric_kind == kMetMinkowski && st.E0[0] == 0.0 && st.E0[1] == 0.0 &&
          st.E0[2] == 0.0 && st.B0[0] == 0.0 && st.B0[1] == 0.0) {
        const Real W = std::sqrt(1.0 + ux * ux + uy * uy + uz * uz);
        rel_W_err = std::fabs(W - st.W_init) / st.W_init;
        rel_E_err = rel_W_err;
        const Real Pphi = x * uy - y * ux + 0.5 * st.q_over_m * st.B0[2] * (x * x + y * y);
        can_err = std::fabs(Pphi - st.P_can_init);
        if (std::fabs(st.q_over_m * st.B0[2]) > 1.0e-14) {
          const Real qB = st.q_over_m * st.B0[2];
          const Real om_c = qB / st.W_init;
          const Real cs = std::cos(om_c * t_end), sn = std::sin(om_c * t_end);
          Real xe = st.px0[0] + (st.pu0[0] * sn + st.pu0[1] * (1.0 - cs)) / qB;
          Real ye = st.px0[1] + (st.pu0[1] * sn - st.pu0[0] * (1.0 - cs)) / qB;
          Real ze = st.px0[2] + (st.pu0[2] / st.W_init) * t_end;
          // Wrap periodic coordinates if periodic mesh
          Real dx = x - xe, dy = y - ye, dz = z - ze;
          if (pp->nropt.periodic[0]) dx -= st.dom_len[0] * std::round(dx / st.dom_len[0]);
          if (pp->nropt.periodic[1]) dy -= st.dom_len[1] * std::round(dy / st.dom_len[1]);
          if (pp->nropt.periodic[2]) dz -= st.dom_len[2] * std::round(dz / st.dom_len[2]);
          pos_err = std::sqrt(dx * dx + dy * dy + dz * dz);
          const Real uxe = st.pu0[0] * cs + st.pu0[1] * sn;
          const Real uye = st.pu0[1] * cs - st.pu0[0] * sn;
          const Real uze = st.pu0[2];
          u_err = std::sqrt(SQR(ux - uxe) + SQR(uy - uye) + SQR(uz - uze));
        }
      } else if (st.metric_kind == kMetCurvedStatic1D) {
        const Real phix = st.qvec[0] * (x - st.x0[0]);
        const Real cs = std::cos(phix), sn = std::sin(phix);
        const Real psi = st.psi0 * (1.0 + st.psi_amp * cs);
        const Real p4 = (psi * psi) * (psi * psi);
        const Real alp = st.alpha0 * (1.0 + st.alpha_amp * cs);
        const Real by = st.shift_amp * sn;
        const Real W = std::sqrt(1.0 + (ux * ux + uy * uy + uz * uz) / p4);
        const Real A0 = -st.phi_e_amp * cs;
        const Real Ay = st.ay_amp * cs;
        const Real E_kill = alp * W - by * uy - st.q_over_m * A0;
        const Real Py = uy + st.q_over_m * Ay;
        rel_E_err = std::fabs(E_kill - st.E_kill_init) / std::max(std::fabs(st.E_kill_init), 1.0e-30);
        can_err = std::fabs(Py - st.P_can_init);
        rel_W_err = std::fabs(uz - st.pu0[2]); // P_z exact invariant too
      }
      std::printf(
          "EMV_GYRO_SUMMARY cycle=%d t=%.12e pos_err=%.12e u_err=%.12e "
          "rel_E_kill_err=%.12e canonical_P_err=%.12e aux_inv_err=%.12e\n",
          pm->ncycle, t_end, pos_err, u_err, rel_E_err, can_err, rel_W_err);
    }
    return;
  }

  // ---- Suite 2B: Esirkepov discrete continuity & curved Gauss's law ----
  if (st.mode == kModeContinuity && pmx != nullptr && pmbp->ppart != nullptr) {
    particles::Particles *pp = pmbp->ppart;
    const Real last_cont = GetPartLastContErr(pp);
    const Real max_cont = GetPartMaxContErr(pp);
    const Real max_gauss_dec = GetPartMaxGaussErr(pp);

    // Measure peak |rho_Q| on the grid to confirm non-trivial 3D space-charge separation
    auto uj = pmx->u_j;
    const int nmkji = nmb * nx3 * nx2 * nx1;
    const int nkji = nx3 * nx2 * nx1;
    const int nji = nx2 * nx1;
    Real max_rhoq = 0.0;
    Kokkos::parallel_reduce("emv_max_rhoq", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int idx, Real &lmax) {
      const int m = idx / nkji;
      int rem = idx - m * nkji;
      const int k = rem / nji + ks;
      rem -= (k - ks) * nji;
      const int j = rem / nx1 + js;
      const int i = (rem - (j - js) * nx1) + is;
      lmax = fmax(lmax, fabs(uj(m, maxwell::Maxwell::I_EMJ_RHOQ, k, j, i)));
    }, Kokkos::Max<Real>(max_rhoq));

    if (global_variable::my_rank == 0) {
      std::printf(
          "EMV_CONTINUITY_SUMMARY cycle=%d t=%.12e np=%d max_rhoQ=%.12e "
          "Q_tot=%.12e esirkepov_last_cont=%.12e esirkepov_max_cont=%.12e "
          "dec_max_gauss=%.12e fd_max_divE=%.12e fd_rms_divE=%.12e fd_max_divB=%.12e\n",
          pm->ncycle, t_end, pp->nprtcl_thispack, max_rhoq, pmx->diag.Q_tot, last_cont,
          max_cont, max_gauss_dec, pmx->diag.max_divE, pmx->diag.rms_divE,
          pmx->diag.max_divB);
    }
    return;
  }

  // ---- Suite 3: Static Reissner-Nordstrom BH (|Q|/M up to 0.999) ----
  if (st.mode == kModeRN && pmbp->ppart != nullptr) {
    particles::Particles *pp = pmbp->ppart;
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), pp->prtcl_rdata);

    // Compute exterior (r > r_eval_min) Maxwell constraint cleanliness
    Real ext_max_divE = 0.0, ext_max_divB = 0.0;
    if (pmx != nullptr) {
      pmx->ComputeDivergences();
      auto udiv = pmx->u_div;
      const int nmkji = nmb * nx3 * nx2 * nx1;
      const int nkji = nx3 * nx2 * nx1;
      const int nji = nx2 * nx1;
      const Real rmin2 = st.r_eval_min * st.r_eval_min;
      Kokkos::parallel_reduce(
          "emv_rn_extdiv", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
          KOKKOS_LAMBDA(const int idx, Real &lde, Real &ldb) {
            const int m = idx / nkji;
            int rem = idx - m * nkji;
            const int k = rem / nji + ks;
            rem -= (k - ks) * nji;
            const int j = rem / nx1 + js;
            const int i = (rem - (j - js) * nx1) + is;
            const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
            const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
            const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
            // Also keep away from outer faces where outflow extrapolation acts
            const Real r2 = x * x + y * y + z * z;
            if (r2 > rmin2 && fabs(x) < 0.75 * st.x0[0] * (-1.0) &&
                fabs(y) < 0.75 * st.x0[1] * (-1.0) && fabs(z) < 0.75 * st.x0[2] * (-1.0)) {
              lde = fmax(lde, fabs(udiv(m, maxwell::Maxwell::I_EMDIV_E, k, j, i)));
              ldb = fmax(ldb, fabs(udiv(m, maxwell::Maxwell::I_EMDIV_B, k, j, i)));
            }
          },
          Kokkos::Max<Real>(ext_max_divE), Kokkos::Max<Real>(ext_max_divB));
    }

    if (pp->nprtcl_thispack > 0 && global_variable::my_rank == 0) {
      const Real x = rh(IPX, 0), y = rh(IPY, 0), z = rh(IPZ, 0);
      const Real ux = rh(IPVX, 0), uy = rh(IPVY, 0), uz = rh(IPVZ, 0);
      const Real r = std::sqrt(x * x + y * y + z * z);

      Real alp = 1.0, beta[3] = {0.0, 0.0, 0.0}, g[6] = {1.0, 0.0, 0.0, 1.0, 0.0, 1.0};
      Real psi4 = 1.0;
      EvalStaticADMPoint(st, x, y, z, alp, beta, g, psi4);
      const Real det = adm::SpatialDet(g[0], g[1], g[2], g[3], g[4], g[5]);
      Real guu[6];
      adm::SpatialInv(1.0 / det, g[0], g[1], g[2], g[3], g[4], g[5], &guu[0], &guu[1],
                      &guu[2], &guu[3], &guu[4], &guu[5]);
      const Real u2 = guu[0] * ux * ux + 2.0 * guu[1] * ux * uy + 2.0 * guu[2] * ux * uz +
                      guu[3] * uy * uy + 2.0 * guu[4] * uy * uz + guu[5] * uz * uz;
      const Real W = std::sqrt(1.0 + u2);
      const Real bu = beta[0] * ux + beta[1] * uy + beta[2] * uz;
      // Outside r > r_core, electrostatic potential Phi_E = Q / r (A_0 = -Q / r)
      const Real E_kill = alp * W - bu + st.q_over_m * st.bh_charge / std::max(r, st.r_core);
      const Real rel_E_err =
          std::fabs(E_kill - st.E_kill_init) / std::max(std::fabs(st.E_kill_init), 1.0e-30);
      const Real Lz = x * uy - y * ux;
      const Real rel_L_err =
          (std::fabs(st.L_exact) > 1.0e-14) ? std::fabs(Lz - st.L_exact) / std::fabs(st.L_exact)
                                            : std::fabs(Lz);
      const Real rel_r_err = std::fabs(r - st.r0) / st.r0;

      // Unwrapped / atan2 orbital angle for particle 0 starting at (r0, 0, 0)
      Real phi = std::atan2(y, x);
      if (phi < 0.0 && st.omega_exact > 0.0) phi += kTwoPi;
      const Real omega_num = (t_end > 0.0) ? (phi / t_end) : 0.0;
      const Real rel_om_err =
          (std::fabs(st.omega_exact) > 1.0e-14)
              ? std::fabs(omega_num - st.omega_exact) / std::fabs(st.omega_exact)
              : 0.0;
      const Real r_plus =
          st.bh_mass * (1.0 + std::sqrt(std::max(0.0, 1.0 - SQR(st.bh_charge / st.bh_mass))));

      std::printf(
          "EMV_RN_SUMMARY case=%d Q_over_M=%.6f R_plus=%.8f cycle=%d t=%.12e "
          "r_init=%.8f r_final=%.12e rel_r_err=%.12e omega_exact=%.12e omega_num=%.12e "
          "rel_omega_err=%.12e rel_E_kill_err=%.12e rel_Lz_err=%.12e "
          "ext_max_divE=%.12e ext_max_divB=%.12e\n",
          st.rn_case, st.bh_charge / st.bh_mass, r_plus, pm->ncycle, t_end, st.r0, r,
          rel_r_err, st.omega_exact, omega_num, rel_om_err, rel_E_err, rel_L_err,
          ext_max_divE, ext_max_divB);
    }
    return;
  }

  // ---- Suite 4: Coupled 3+1 Z4c + Maxwell + charged Vlasov spherical collapse ----
  if (st.mode == kModeCollapse && pmbp->pz4c != nullptr && pmx != nullptr) {
    z4c::Z4c *pz4c = pmbp->pz4c;
    pz4c->Z4cToADM(pmbp);
    switch (indcs.ng) {
      case 2: pz4c->ADMConstraints<2>(pmbp); break;
      case 3: pz4c->ADMConstraints<3>(pmbp); break;
      case 4: pz4c->ADMConstraints<4>(pmbp); break;
    }
    pmx->ComputeDiagnostics();

    auto u_con = pz4c->u_con;
    auto u_z4c = pz4c->u0;
    const int nmkji = nmb * nx3 * nx2 * nx1;
    const int nkji = nx3 * nx2 * nx1;
    const int nji = nx2 * nx1;
    const Real r_eval2 = SQR(0.75 * std::fabs(pm->mesh_size.x1max));

    array_sum::GlobalSum csum;
    Real max_H_in = 0.0, max_M_in = 0.0, min_alp = 1.0e30;
    Kokkos::parallel_reduce(
        "emv_collapse_con", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
        KOKKOS_LAMBDA(const int idx, array_sum::GlobalSum &lsum, Real &lmh, Real &lmm,
                      Real &lmin_a) {
          const int m = idx / nkji;
          int rem = idx - m * nkji;
          const int k = rem / nji + ks;
          rem -= (k - ks) * nji;
          const int j = rem / nx1 + js;
          const int i = (rem - (j - js) * nx1) + is;

          const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
          const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
          const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
          const Real vol = size.d_view(m).dx1 * size.d_view(m).dx2 * size.d_view(m).dx3;
          const Real H = u_con(m, z4c::Z4c::I_CON_H, k, j, i);
          const Real M2 = u_con(m, z4c::Z4c::I_CON_M, k, j, i);
          const Real alp = u_z4c(m, z4c::Z4c::I_Z4C_ALPHA, k, j, i);
          lmin_a = fmin(lmin_a, alp);

          array_sum::GlobalSum v;
          v.the_array[0] = vol * H * H;
          v.the_array[1] = vol * M2;
          v.the_array[2] = vol;
          const Real r2 = x * x + y * y + z * z;
          if (r2 < r_eval2) {
            v.the_array[3] = vol * H * H;
            v.the_array[4] = vol * M2;
            v.the_array[5] = vol;
            lmh = fmax(lmh, fabs(H));
            lmm = fmax(lmm, sqrt(fmax(0.0, M2)));
          }
          lsum += v;
        },
        Kokkos::Sum<array_sum::GlobalSum>(csum), Kokkos::Max<Real>(max_H_in),
        Kokkos::Max<Real>(max_M_in), Kokkos::Min<Real>(min_alp));

    // Also compute counterfactual H without EM Tmunu (+16 pi E^{EM}) to prove T^{EM} enters H!
    Real sum_H_noEM2 = 0.0;
    {
      auto u_em = pmx->u0;
      auto &adm = pmbp->padm->adm;
      Kokkos::parallel_reduce(
          "emv_collapse_noem", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
          KOKKOS_LAMBDA(const int idx, Real &ls) {
            const int m = idx / nkji;
            int rem = idx - m * nkji;
            const int k = rem / nji + ks;
            rem -= (k - ks) * nji;
            const int j = rem / nx1 + js;
            const int i = (rem - (j - js) * nx1) + is;
            const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
            const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
            const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
            if (x * x + y * y + z * z >= r_eval2) return;
            const Real vol = size.d_view(m).dx1 * size.d_view(m).dx2 * size.d_view(m).dx3;
            const Real gxx = adm.g_dd(m, 0, 0, k, j, i), gxy = adm.g_dd(m, 0, 1, k, j, i),
                       gxz = adm.g_dd(m, 0, 2, k, j, i), gyy = adm.g_dd(m, 1, 1, k, j, i),
                       gyz = adm.g_dd(m, 1, 2, k, j, i), gzz = adm.g_dd(m, 2, 2, k, j, i);
            const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
            const Real ex = u_em(m, maxwell::Maxwell::I_EM_EX, k, j, i);
            const Real ey = u_em(m, maxwell::Maxwell::I_EM_EY, k, j, i);
            const Real ez = u_em(m, maxwell::Maxwell::I_EM_EZ, k, j, i);
            const Real bx = u_em(m, maxwell::Maxwell::I_EM_BX, k, j, i);
            const Real by = u_em(m, maxwell::Maxwell::I_EM_BY, k, j, i);
            const Real bz = u_em(m, maxwell::Maxwell::I_EM_BZ, k, j, i);
            const Real ee = gxx * ex * ex + 2.0 * gxy * ex * ey + 2.0 * gxz * ex * ez +
                            gyy * ey * ey + 2.0 * gyz * ey * ez + gzz * ez * ez;
            const Real bb = gxx * bx * bx + 2.0 * gxy * bx * by + 2.0 * gxz * bx * bz +
                            gyy * by * by + 2.0 * gyz * by * bz + gzz * bz * bz;
            const Real E_em_loc = (det > 0.0) ? ((ee + bb) / (8.0 * M_PI * det)) : 0.0;
            const Real H_no_em = u_con(m, z4c::Z4c::I_CON_H, k, j, i) + 16.0 * M_PI * E_em_loc;
            ls += vol * H_no_em * H_no_em;
          },
          Kokkos::Sum<Real>(sum_H_noEM2));
    }

    // Mass-weighted RMS cloud radius at t_end
    Real rms_r_final = st.rms_r_init;
    if (pmbp->ppart != nullptr && pmbp->ppart->nprtcl_thispack > 0) {
      auto pr = pmbp->ppart->prtcl_rdata;
      const int np = pmbp->ppart->nprtcl_thispack;
      Real sm = 0.0, smr2 = 0.0;
      Kokkos::parallel_reduce(
          "emv_collapse_rmsr", Kokkos::RangePolicy<>(DevExeSpace(), 0, np),
          KOKKOS_LAMBDA(const int p, Real &lsm, Real &lsmr2) {
            const Real mp = pr(IPM, p);
            if (mp > 0.0) {
              const Real r2 = SQR(pr(IPX, p)) + SQR(pr(IPY, p)) + SQR(pr(IPZ, p));
              lsm += mp;
              lsmr2 += mp * r2;
            }
          },
          Kokkos::Sum<Real>(sm), Kokkos::Sum<Real>(smr2));
      if (sm > 0.0) rms_r_final = std::sqrt(smr2 / sm);
    }

    const Real vin = std::max(csum.the_array[5], 1.0e-30);
    const Real rms_H_in = std::sqrt(csum.the_array[3] / vin);
    const Real rms_M_in = std::sqrt(csum.the_array[4] / vin);
    const Real rms_H_noEM = std::sqrt(sum_H_noEM2 / vin);
    const Real dr_rms = rms_r_final - st.rms_r_init;

    if (global_variable::my_rank == 0) {
      std::printf(
          "EMV_COLLAPSE_SUMMARY Nx=%d cycle=%d t=%.12e q_over_m=%.6f M_ADM=%.10f "
          "Q_over_M_ADM=%.10f rms_H=%.12e rms_H_without_EM=%.12e max_H=%.12e "
          "rms_M=%.12e max_M=%.12e rms_r_init=%.12e rms_r_final=%.12e dR_rms=%.12e "
          "alpha_min_init=%.12e alpha_min_final=%.12e max_divE=%.12e max_divB=%.12e\n",
          pm->mesh_indcs.nx1, pm->ncycle, t_end, st.q_over_m, st.cloud_m_adm,
          std::fabs(st.cloud_q_tot) / std::max(st.cloud_m_adm, 1.0e-30), rms_H_in,
          rms_H_noEM, max_H_in, rms_M_in, max_M_in, st.rms_r_init, rms_r_final, dr_rms,
          st.alpha_c_init, min_alp, pmx->diag.max_divE, pmx->diag.max_divB);

      const std::string fname = base + "-collapse-errs.dat";
      const bool exists = (std::fopen(fname.c_str(), "r") != nullptr);
      std::FILE *fp = std::fopen(fname.c_str(), "a");
      if (fp != nullptr) {
        if (!exists) {
          std::fprintf(fp,
                       "# Nx1  Ncycle  q_over_m   Q_over_MADM  rms_H              "
                       "rms_H_without_EM   rms_M              dR_rms             "
                       "alpha_min_final    max_divE\n");
        }
        std::fprintf(fp,
                     "%04d  %06d  %.6f   %.8f   %.12e %.12e %.12e %+.12e %.12e %.12e\n",
                     pm->mesh_indcs.nx1, pm->ncycle, st.q_over_m,
                     std::fabs(st.cloud_q_tot) / std::max(st.cloud_m_adm, 1.0e-30),
                     rms_H_in, rms_H_noEM, rms_M_in, dr_rms, min_alp, pmx->diag.max_divE);
        std::fclose(fp);
      }
    }
    return;
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void ProblemGenerator::EmvTests
//! \brief Initializes spacetime, electromagnetic fields, and charged particles for the
//! Einstein-Maxwell-Vlasov verification suites.

void ProblemGenerator::EmvTests(ParameterInput *pin, const bool restart) {
  pgen_final_func = &EmvTestsFinalize;
  MeshBlockPack *pmbp = pmy_mesh_->pmb_pack;
  auto &indcs = pmy_mesh_->mb_indcs;

  g_emv = EmvState();
  g_emv.x0[0] = pmy_mesh_->mesh_size.x1min;
  g_emv.x0[1] = pmy_mesh_->mesh_size.x2min;
  g_emv.x0[2] = pmy_mesh_->mesh_size.x3min;
  g_emv.dom_len[0] = pmy_mesh_->mesh_size.x1max - g_emv.x0[0];
  g_emv.dom_len[1] = pmy_mesh_->mesh_size.x2max - g_emv.x0[1];
  g_emv.dom_len[2] = pmy_mesh_->mesh_size.x3max - g_emv.x0[2];

  const std::string mode_s = pin->GetOrAddString("problem", "mode", "wave");
  if (mode_s == "wave") {
    g_emv.mode = kModeWave;
  } else if (mode_s == "gyro") {
    g_emv.mode = kModeGyro;
  } else if (mode_s == "continuity") {
    g_emv.mode = kModeContinuity;
  } else if (mode_s == "rn") {
    g_emv.mode = kModeRN;
  } else if (mode_s == "collapse") {
    g_emv.mode = kModeCollapse;
  } else {
    EmvFatal("<problem> mode = '" + mode_s +
             "' not recognized (wave, gyro, continuity, rn, collapse)");
  }

  // Common metric parameters read cleanly when present
  const std::string mkind = pin->GetOrAddString("problem", "metric_kind", "minkowski");
  if (mkind == "minkowski") {
    g_emv.metric_kind = kMetMinkowski;
  } else if (mkind == "curved_weyl") {
    g_emv.metric_kind = kMetCurvedWeyl;
  } else if (mkind == "curved_general") {
    g_emv.metric_kind = kMetCurvedGeneral;
  } else if (mkind == "curved_static") {
    g_emv.metric_kind = kMetCurvedStatic1D;
  } else if (mkind == "rn_gpg") {
    g_emv.metric_kind = kMetRN_GPG;
  } else if (mkind == "rn_ks") {
    g_emv.metric_kind = kMetRN_KS;
  } else {
    EmvFatal("<problem> metric_kind = '" + mkind + "' not recognized");
  }

  g_emv.alpha0 = pin->GetOrAddReal("problem", "alpha0", 1.0);
  g_emv.alpha_amp = pin->GetOrAddReal("problem", "alpha_amp", 0.0);
  g_emv.psi0 = pin->GetOrAddReal("problem", "psi0", 1.0);
  g_emv.psi_amp = pin->GetOrAddReal("problem", "psi_amp", 0.0);
  g_emv.shift_amp = pin->GetOrAddReal("problem", "shift_amp", 0.0);
  g_emv.beta0[0] = pin->GetOrAddReal("problem", "beta1", 0.0);
  g_emv.beta0[1] = pin->GetOrAddReal("problem", "beta2", 0.0);
  g_emv.beta0[2] = pin->GetOrAddReal("problem", "beta3", 0.0);
  g_emv.m_dd[0] = pin->GetOrAddReal("problem", "mxx", 1.0);
  g_emv.m_dd[1] = pin->GetOrAddReal("problem", "mxy", 0.0);
  g_emv.m_dd[2] = pin->GetOrAddReal("problem", "mxz", 0.0);
  g_emv.m_dd[3] = pin->GetOrAddReal("problem", "myy", 1.0);
  g_emv.m_dd[4] = pin->GetOrAddReal("problem", "myz", 0.0);
  g_emv.m_dd[5] = pin->GetOrAddReal("problem", "mzz", 1.0);
  g_emv.det_m = adm::SpatialDet(g_emv.m_dd[0], g_emv.m_dd[1], g_emv.m_dd[2],
                                g_emv.m_dd[3], g_emv.m_dd[4], g_emv.m_dd[5]);
  if (!(g_emv.det_m > 0.0)) EmvFatal("base spatial metric m_ij must be positive definite");
  g_emv.sqrt_m = std::sqrt(g_emv.det_m);

  const int qn[3] = {pin->GetOrAddInteger("problem", "q1", 1),
                     pin->GetOrAddInteger("problem", "q2", 1),
                     pin->GetOrAddInteger("problem", "q3", 1)};
  for (int d = 0; d < 3; ++d) {
    g_emv.qvec[d] = kTwoPi * static_cast<Real>(qn[d]) / g_emv.dom_len[d];
  }

  // Static ADM setup on restarts when <z4c> is absent
  if (restart) {
    if (pmbp->pz4c == nullptr && pmbp->padm != nullptr) {
      pmbp->padm->SetADMVariables = &EmvSetStaticADM;
      EmvSetStaticADM(pmbp);
    }
    return;
  }

  auto &size = pmbp->pmb->mb_size;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ng = indcs.ng;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
  const int nmb = pmbp->nmb_thispack;

  // ======================================================================================
  // SUITE 1: 3D Vacuum EM Wave in Minkowski & Curved Static Metric
  // ======================================================================================
  if (g_emv.mode == kModeWave) {
    if (pmbp->pmaxwell == nullptr || pmbp->padm == nullptr) {
      EmvFatal("mode = wave requires <maxwell> and (<adm> or <z4c>) blocks");
    }
    g_emv.amp = pin->GetOrAddReal("problem", "amp", 0.1);
    g_emv.circ = pin->GetOrAddBoolean("problem", "circular", true) ? 1.0 : 0.0;
    g_emv.div_clean_amp = pin->GetOrAddReal("problem", "div_clean_amp", 0.0);
    const int nw[3] = {pin->GetOrAddInteger("problem", "n1", 1),
                       pin->GetOrAddInteger("problem", "n2", 1),
                       pin->GetOrAddInteger("problem", "n3", 1)};
    for (int d = 0; d < 3; ++d) {
      g_emv.kvec[d] = kTwoPi * static_cast<Real>(nw[d]) / g_emv.dom_len[d];
    }
    g_emv.kmag_flat = std::sqrt(SQR(g_emv.kvec[0]) + SQR(g_emv.kvec[1]) + SQR(g_emv.kvec[2]));
    if (!(g_emv.kmag_flat > 0.0)) EmvFatal("mode = wave requires (n1,n2,n3) != (0,0,0)");

    Real mu[6];
    adm::SpatialInv(1.0 / g_emv.det_m, g_emv.m_dd[0], g_emv.m_dd[1], g_emv.m_dd[2],
                    g_emv.m_dd[3], g_emv.m_dd[4], g_emv.m_dd[5], &mu[0], &mu[1], &mu[2],
                    &mu[3], &mu[4], &mu[5]);
    const Real km2 = mu[0] * SQR(g_emv.kvec[0]) + 2.0 * mu[1] * g_emv.kvec[0] * g_emv.kvec[1] +
                     2.0 * mu[2] * g_emv.kvec[0] * g_emv.kvec[2] +
                     mu[3] * SQR(g_emv.kvec[1]) + 2.0 * mu[4] * g_emv.kvec[1] * g_emv.kvec[2] +
                     mu[5] * SQR(g_emv.kvec[2]);
    g_emv.kmag_m = std::sqrt(km2);
    g_emv.omega = g_emv.alpha0 * g_emv.kmag_m -
                  (g_emv.beta0[0] * g_emv.kvec[0] + g_emv.beta0[1] * g_emv.kvec[1] +
                   g_emv.beta0[2] * g_emv.kvec[2]);

    // Build m-orthonormal right-handed polarization basis (e1, e2) with k_i e_a^i = 0
    Real seed[3] = {0.0, 0.0, 1.0};
    if (std::fabs(g_emv.kvec[0]) < 1.0e-12 && std::fabs(g_emv.kvec[1]) < 1.0e-12) {
      seed[0] = 1.0; seed[2] = 0.0;
    }
    Real v1[3] = {
        (g_emv.kvec[1] * seed[2] - g_emv.kvec[2] * seed[1]) / g_emv.sqrt_m,
        (g_emv.kvec[2] * seed[0] - g_emv.kvec[0] * seed[2]) / g_emv.sqrt_m,
        (g_emv.kvec[0] * seed[1] - g_emv.kvec[1] * seed[0]) / g_emv.sqrt_m};
    const Real nrm1 = std::sqrt(
        g_emv.m_dd[0] * v1[0] * v1[0] + 2.0 * g_emv.m_dd[1] * v1[0] * v1[1] +
        2.0 * g_emv.m_dd[2] * v1[0] * v1[2] + g_emv.m_dd[3] * v1[1] * v1[1] +
        2.0 * g_emv.m_dd[4] * v1[1] * v1[2] + g_emv.m_dd[5] * v1[2] * v1[2]);
    for (int d = 0; d < 3; ++d) g_emv.e1[d] = v1[d] / nrm1;

    const Real me1[3] = {
        g_emv.m_dd[0] * g_emv.e1[0] + g_emv.m_dd[1] * g_emv.e1[1] + g_emv.m_dd[2] * g_emv.e1[2],
        g_emv.m_dd[1] * g_emv.e1[0] + g_emv.m_dd[3] * g_emv.e1[1] + g_emv.m_dd[4] * g_emv.e1[2],
        g_emv.m_dd[2] * g_emv.e1[0] + g_emv.m_dd[4] * g_emv.e1[1] + g_emv.m_dd[5] * g_emv.e1[2]};
    g_emv.e2[0] = (g_emv.kvec[1] * me1[2] - g_emv.kvec[2] * me1[1]) / (g_emv.kmag_m * g_emv.sqrt_m);
    g_emv.e2[1] = (g_emv.kvec[2] * me1[0] - g_emv.kvec[0] * me1[2]) / (g_emv.kmag_m * g_emv.sqrt_m);
    g_emv.e2[2] = (g_emv.kvec[0] * me1[1] - g_emv.kvec[1] * me1[0]) / (g_emv.kmag_m * g_emv.sqrt_m);

    EmvSetStaticADM(pmbp);
    if (pmbp->pz4c != nullptr) {
      switch (ng) {
        case 2: pmbp->pz4c->ADMToZ4c<2>(pmbp, pin); break;
        case 3: pmbp->pz4c->ADMToZ4c<3>(pmbp, pin); break;
        case 4: pmbp->pz4c->ADMToZ4c<4>(pmbp, pin); break;
      }
      pmbp->pz4c->Z4cToADM(pmbp);
    } else {
      pmbp->padm->SetADMVariables = &EmvSetStaticADM;
    }

    auto u0 = pmbp->pmaxwell->u0;
    pmbp->pmaxwell->ZeroCurrent();
    const EmvState st = g_emv;
    par_for("emv_init_wave", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      Real Ee[3], Be[3];
      EvalExactWave(st, x, y, z, 0.0, Ee, Be);
      for (int d = 0; d < 3; ++d) {
        u0(m, maxwell::Maxwell::I_EM_EX + d, k, j, i) = Ee[d];
        u0(m, maxwell::Maxwell::I_EM_BX + d, k, j, i) = Be[d];
      }
      u0(m, maxwell::Maxwell::I_EM_PSI, k, j, i) = 0.0;
      u0(m, maxwell::Maxwell::I_EM_PHI, k, j, i) = 0.0;
    });
    pmbp->pmaxwell->ComputeDiagnostics();
    g_emv.E_em_init = pmbp->pmaxwell->diag.E_em;
    g_emv.divE_l2_init = pmbp->pmaxwell->diag.rms_divE;
    if (global_variable::my_rank == 0) {
      std::cout << "EMVTests: initialized 3D wave (metric_kind=" << mkind
                << ", omega=" << g_emv.omega << ", E_em0=" << g_emv.E_em_init << ")"
                << std::endl;
    }
    return;
  }

  // ======================================================================================
  // SUITE 2A: Relativistic Charged Particle in Uniform EM or Curved Static Background
  // ======================================================================================
  if (g_emv.mode == kModeGyro) {
    if (pmbp->pmaxwell == nullptr || pmbp->ppart == nullptr || pmbp->padm == nullptr) {
      EmvFatal("mode = gyro requires <adm>, <maxwell>, and <particles>");
    }
    g_emv.E0[0] = pin->GetOrAddReal("problem", "Ex0", 0.0);
    g_emv.E0[1] = pin->GetOrAddReal("problem", "Ey0", 0.0);
    g_emv.E0[2] = pin->GetOrAddReal("problem", "Ez0", 0.0);
    g_emv.B0[0] = pin->GetOrAddReal("problem", "Bx0", 0.0);
    g_emv.B0[1] = pin->GetOrAddReal("problem", "By0", 0.0);
    g_emv.B0[2] = pin->GetOrAddReal("problem", "Bz0", 1.0);
    g_emv.phi_e_amp = pin->GetOrAddReal("problem", "phi_e_amp", 0.0);
    g_emv.ay_amp = pin->GetOrAddReal("problem", "ay_amp", 0.0);
    g_emv.p_mass = pin->GetOrAddReal("problem", "p_mass", 1.0);
    g_emv.q_over_m = pin->GetOrAddReal("problem", "q_over_m", 1.0);
    g_emv.px0[0] = pin->GetOrAddReal("problem", "px1", 0.0);
    g_emv.px0[1] = pin->GetOrAddReal("problem", "px2", 0.0);
    g_emv.px0[2] = pin->GetOrAddReal("problem", "px3", 0.0);
    g_emv.pu0[0] = pin->GetOrAddReal("problem", "pu1", 1.0);
    g_emv.pu0[1] = pin->GetOrAddReal("problem", "pu2", 0.0);
    g_emv.pu0[2] = pin->GetOrAddReal("problem", "pu3", 0.25);

    pmbp->padm->SetADMVariables = &EmvSetStaticADM;
    EmvSetStaticADM(pmbp);

    auto u0 = pmbp->pmaxwell->u0;
    pmbp->pmaxwell->ZeroCurrent();
    const EmvState st = g_emv;
    par_for("emv_init_gyro", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      if (st.metric_kind == kMetCurvedStatic1D) {
        const Real phix = st.qvec[0] * (x - st.x0[0]);
        const Real cs = cos(phix), sn = sin(phix);
        const Real psi = st.psi0 * (1.0 + st.psi_amp * cs);
        const Real alp = st.alpha0 * (1.0 + st.alpha_amp * cs);
        const Real by = st.shift_amp * sn;
        const Real frakEx = st.qvec[0] * st.phi_e_amp * sn;
        const Real Bz = -st.qvec[0] * st.ay_amp * sn;
        const Real Ex = (psi * psi / alp) * (frakEx - by * Bz);
        u0(m, maxwell::Maxwell::I_EM_EX, k, j, i) = Ex;
        u0(m, maxwell::Maxwell::I_EM_EY, k, j, i) = 0.0;
        u0(m, maxwell::Maxwell::I_EM_EZ, k, j, i) = 0.0;
        u0(m, maxwell::Maxwell::I_EM_BX, k, j, i) = 0.0;
        u0(m, maxwell::Maxwell::I_EM_BY, k, j, i) = 0.0;
        u0(m, maxwell::Maxwell::I_EM_BZ, k, j, i) = Bz;
      } else {
        for (int d = 0; d < 3; ++d) {
          u0(m, maxwell::Maxwell::I_EM_EX + d, k, j, i) = st.E0[d];
          u0(m, maxwell::Maxwell::I_EM_BX + d, k, j, i) = st.B0[d];
        }
      }
      u0(m, maxwell::Maxwell::I_EM_PSI, k, j, i) = 0.0;
      u0(m, maxwell::Maxwell::I_EM_PHI, k, j, i) = 0.0;
    });

    // Populate single test particle if none specified in <particles>
    particles::Particles *pp = pmbp->ppart;
    if (pp->nr_particle_file.empty() && pp->nr_inline.empty()) {
      pp->SetNumberOfParticles(1);
      HostArray2D<Real> rh("rh_gyro", pp->nrdata, 1);
      HostArray2D<int> ih("ih_gyro", pp->nidata, 1);
      rh(IPX, 0) = g_emv.px0[0]; rh(IPY, 0) = g_emv.px0[1]; rh(IPZ, 0) = g_emv.px0[2];
      rh(IPVX, 0) = g_emv.pu0[0]; rh(IPVY, 0) = g_emv.pu0[1]; rh(IPVZ, 0) = g_emv.pu0[2];
      rh(IPM, 0) = g_emv.p_mass;
      rh(IPTAU, 0) = 0.0;
      if (pp->nrdata > 8) rh(8, 0) = g_emv.q_over_m * std::max(g_emv.p_mass, 1.0);
      ih(PGID, 0) = pmbp->gids;
      ih(PTAG, 0) = 0;
      ih(PSP, 0) = 0;
      ih(PPERI, 0) = 0;
      Kokkos::deep_copy(pp->prtcl_rdata, rh);
      Kokkos::deep_copy(pp->prtcl_idata, ih);
    }

    if (g_emv.metric_kind == kMetCurvedStatic1D) {
      const Real phix = g_emv.qvec[0] * (g_emv.px0[0] - g_emv.x0[0]);
      const Real cs = std::cos(phix), sn = std::sin(phix);
      const Real psi = g_emv.psi0 * (1.0 + g_emv.psi_amp * cs);
      const Real p4 = (psi * psi) * (psi * psi);
      const Real alp = g_emv.alpha0 * (1.0 + g_emv.alpha_amp * cs);
      const Real by = g_emv.shift_amp * sn;
      g_emv.W_init = std::sqrt(
          1.0 + (SQR(g_emv.pu0[0]) + SQR(g_emv.pu0[1]) + SQR(g_emv.pu0[2])) / p4);
      g_emv.E_kill_init =
          alp * g_emv.W_init - by * g_emv.pu0[1] - g_emv.q_over_m * (-g_emv.phi_e_amp * cs);
      g_emv.P_can_init = g_emv.pu0[1] + g_emv.q_over_m * (g_emv.ay_amp * cs);
    } else {
      g_emv.W_init =
          std::sqrt(1.0 + SQR(g_emv.pu0[0]) + SQR(g_emv.pu0[1]) + SQR(g_emv.pu0[2]));
      g_emv.E_kill_init = g_emv.W_init;
      g_emv.P_can_init = g_emv.px0[0] * g_emv.pu0[1] - g_emv.px0[1] * g_emv.pu0[0] +
                         0.5 * g_emv.q_over_m * g_emv.B0[2] *
                             (SQR(g_emv.px0[0]) + SQR(g_emv.px0[1]));
    }
    return;
  }

  // ======================================================================================
  // SUITE 2B: Exact Esirkepov Discrete Continuity & Curved-Space Gauss's Law
  // ======================================================================================
  if (g_emv.mode == kModeContinuity) {
    if (pmbp->pmaxwell == nullptr || pmbp->ppart == nullptr || pmbp->padm == nullptr) {
      EmvFatal("mode = continuity requires <adm>, <maxwell>, and <particles>");
    }
    const int npairs = pin->GetOrAddInteger("problem", "npairs", 64);
    const Real q_mag = pin->GetOrAddReal("problem", "q_pair", 0.05);
    const Real m_part = pin->GetOrAddReal("problem", "p_mass", 0.05);
    const Real u_scale = pin->GetOrAddReal("problem", "u_scale", 1.5);

    if (pmbp->pz4c == nullptr) {
      pmbp->padm->SetADMVariables = &EmvSetStaticADM;
      EmvSetStaticADM(pmbp);
    } else {
      EmvSetStaticADM(pmbp);
      switch (ng) {
        case 2: pmbp->pz4c->ADMToZ4c<2>(pmbp, pin); break;
        case 3: pmbp->pz4c->ADMToZ4c<3>(pmbp, pin); break;
        case 4: pmbp->pz4c->ADMToZ4c<4>(pmbp, pin); break;
      }
      pmbp->pz4c->Z4cToADM(pmbp);
    }

    // Start from exact neutral pair-coincident plasma: rho_Q(t=0) == 0 everywhere and
    // E(t=0) = B(t=0) = 0, satisfying discrete Gauss's law to 0.0 at t=0 without solver
    // truncation, then counter-streaming across 3D cells & curved metric warps!
    Kokkos::deep_copy(pmbp->pmaxwell->u0, 0.0);
    pmbp->pmaxwell->ZeroCurrent();

    particles::Particles *pp = pmbp->ppart;
    const int np = 2 * npairs;
    pp->SetNumberOfParticles(np);
    HostArray2D<Real> rh("rh_cont", pp->nrdata, np);
    HostArray2D<int> ih("ih_cont", pp->nidata, np);
    for (int a = 0; a < npairs; ++a) {
      // Deterministic Halton/quasi-random 3D positions & oblique relativistic 4-velocities
      const Real fx = std::fmod(0.5 + (a + 1) * 0.7548776662466927, 1.0);
      const Real fy = std::fmod(0.5 + (a + 1) * 0.5698402909980532, 1.0);
      const Real fz = std::fmod(0.5 + (a + 1) * 0.4301597090019468, 1.0);
      const Real px = g_emv.x0[0] + fx * g_emv.dom_len[0];
      const Real py = g_emv.x0[1] + fy * g_emv.dom_len[1];
      const Real pz = g_emv.x0[2] + fz * g_emv.dom_len[2];

      const Real th = kTwoPi * ((a + 0.37) / static_cast<Real>(npairs));
      const Real ph = kTwoPi * std::fmod((a + 1) * 0.6180339887498949, 1.0);
      const Real ux = u_scale * std::cos(ph) * std::sin(th);
      const Real uy = u_scale * std::sin(ph) * std::sin(th);
      const Real uz = u_scale * std::cos(th);

      // +q particle and -q counter-streaming partner at identical initial position
      for (int s = 0; s < 2; ++s) {
        const int idx = 2 * a + s;
        const Real sgn = (s == 0) ? 1.0 : -1.0;
        rh(IPX, idx) = px;
        rh(IPY, idx) = py;
        rh(IPZ, idx) = pz;
        rh(IPVX, idx) = (s == 0) ? ux : (-0.85 * ux + 0.35 * uy);
        rh(IPVY, idx) = (s == 0) ? uy : (-0.75 * uy - 0.30 * uz);
        rh(IPVZ, idx) = (s == 0) ? uz : (-0.90 * uz + 0.25 * ux);
        rh(IPM, idx) = m_part;
        rh(IPTAU, idx) = 0.0;
        if (pp->nrdata > 8) rh(8, idx) = sgn * q_mag;
        ih(PGID, idx) = pmbp->gids;
        ih(PTAG, idx) = idx;
        ih(PSP, idx) = s;
        ih(PPERI, idx) = 0;
      }
    }
    Kokkos::deep_copy(pp->prtcl_rdata, rh);
    Kokkos::deep_copy(pp->prtcl_idata, ih);
    return;
  }

  // ======================================================================================
  // SUITE 3: Static Reissner-Nordstrom Black Hole (|Q|/M up to 0.999)
  // ======================================================================================
  if (g_emv.mode == kModeRN) {
    if (pmbp->pmaxwell == nullptr || pmbp->ppart == nullptr || pmbp->padm == nullptr) {
      EmvFatal("mode = rn requires <adm>, <maxwell>, and <particles>");
    }
    const std::string gauge = pin->GetOrAddString("problem", "rn_gauge", "gpg");
    g_emv.metric_kind = (gauge == "ks") ? kMetRN_KS : kMetRN_GPG;

    const std::string rcase = pin->GetOrAddString("problem", "rn_case", "orbit");
    if (rcase == "hover") {
      g_emv.rn_case = kRNHover;
    } else if (rcase == "orbit") {
      g_emv.rn_case = kRNOrbit;
    } else if (rcase == "plunge") {
      g_emv.rn_case = kRNPlunge;
    } else {
      EmvFatal("<problem> rn_case = '" + rcase + "' not recognized (hover, orbit, plunge)");
    }

    g_emv.bh_mass = pin->GetOrAddReal("problem", "bh_mass", 1.0);
    g_emv.bh_charge = pin->GetOrAddReal("problem", "bh_charge", 0.999);
    g_emv.r_core = pin->GetOrAddReal("problem", "r_core", 0.65);
    g_emv.r0 = pin->GetOrAddReal("problem", "r0", 5.0);
    g_emv.r_eval_min = pin->GetOrAddReal("problem", "r_eval_min", 2.0);
    g_emv.p_mass = pin->GetOrAddReal("problem", "p_mass", 1.0e-6);
    g_emv.q_over_m = pin->GetOrAddReal("problem", "q_over_m", 0.5);
    g_emv.n_ring = std::max(1, pin->GetOrAddInteger("problem", "n_ring", 1));

    pmbp->padm->SetADMVariables = &EmvSetStaticADM;
    EmvSetStaticADM(pmbp);

    // Initialize exact Coulomb monopole calE^i = Q x^i / r^3 outside r > r_core
    // with C^3 polynomial interior stuffing inside r < r_core (rho_Q_core analytical)
    auto u0 = pmbp->pmaxwell->u0;
    auto uj = pmbp->pmaxwell->u_j;
    pmbp->pmaxwell->ZeroCurrent();
    const EmvState st = g_emv;
    par_for("emv_init_rn", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r = sqrt(x * x + y * y + z * z);
      Real e_fac = 0.0, rho_core = 0.0;
      if (r >= st.r_core) {
        e_fac = st.bh_charge / (r * r * r);
      } else {
        const Real u2 = (r * r) / (st.r_core * st.r_core);
        e_fac = st.bh_charge * (9009.0 / (256.0 * st.r_core * st.r_core * st.r_core)) *
                SphericalPolyFactor(u2);
        rho_core = SphericalRhoM(st.bh_charge, st.r_core, r);
      }
      u0(m, maxwell::Maxwell::I_EM_EX, k, j, i) = e_fac * x;
      u0(m, maxwell::Maxwell::I_EM_EY, k, j, i) = e_fac * y;
      u0(m, maxwell::Maxwell::I_EM_EZ, k, j, i) = e_fac * z;
      u0(m, maxwell::Maxwell::I_EM_BX, k, j, i) = 0.0;
      u0(m, maxwell::Maxwell::I_EM_BY, k, j, i) = 0.0;
      u0(m, maxwell::Maxwell::I_EM_BZ, k, j, i) = 0.0;
      u0(m, maxwell::Maxwell::I_EM_PSI, k, j, i) = 0.0;
      u0(m, maxwell::Maxwell::I_EM_PHI, k, j, i) = 0.0;
      uj(m, maxwell::Maxwell::I_EMJ_RHOQ, k, j, i) = rho_core;
    });

    const Real M = g_emv.bh_mass, Q = g_emv.bh_charge, r0 = g_emv.r0;
    const Real f_rn = 1.0 - 2.0 * M / r0 + (Q * Q) / (r0 * r0);
    if (!(f_rn > 0.0)) EmvFatal("RN initial radius r0 must lie outside outer horizon R_+");

    Real ur0 = 0.0, uphi0 = 0.0; // uphi0 = L_hat = p_phi / m
    if (g_emv.rn_case == kRNHover) {
      // Exact radial equilibrium: q_eq * Q = (M - Q^2/r0) / sqrt(f_RN(r0))
      if (std::fabs(Q) < 1.0e-14) EmvFatal("rn_case = hover requires bh_charge != 0");
      g_emv.q_over_m = (M - Q * Q / r0) / (Q * std::sqrt(f_rn));
      const Real E_tilde = std::sqrt(f_rn);
      g_emv.E_kill_init = E_tilde + g_emv.q_over_m * Q / r0;
      g_emv.L_exact = 0.0;
      g_emv.omega_exact = 0.0;
      if (g_emv.metric_kind == kMetRN_GPG) {
        ur0 = std::sqrt(1.0 - f_rn) / std::sqrt(f_rn);
      } else {
        // Kerr-Schild: dx/dt = alpha g^{rr} u_r / W - beta^r = 0, g_{rr}=1+2H, alpha=(1+2H)^(-1/2), beta^r=2H/(1+2H)
        const Real twoH = 1.0 - f_rn;
        ur0 = twoH / std::sqrt(f_rn);
      }
      uphi0 = 0.0;
    } else if (g_emv.rn_case == kRNOrbit) {
      // Exact equatorial circular orbit quadratic for E_tilde = E_kill - q_hat Q / r0:
      // (1 - 3M/r0 + 2Q^2/r0^2) E_tilde^2 + (q_hat Q f_rn / r0) E_tilde - f_rn^2 = 0
      const Real A = 1.0 - 3.0 * M / r0 + 2.0 * (Q * Q) / (r0 * r0);
      const Real B = (g_emv.q_over_m * Q * f_rn) / r0;
      const Real C = -f_rn * f_rn;
      const Real disc = B * B - 4.0 * A * C;
      if (!(A > 0.0) || !(disc > 0.0)) {
        EmvFatal("RN circular orbit does not exist at this (r0, Q/M, q_over_m)");
      }
      const Real E_tilde = (-B + std::sqrt(disc)) / (2.0 * A);
      if (!(E_tilde > std::sqrt(f_rn))) {
        EmvFatal("RN circular orbit requires repulsive force below hovering balance");
      }
      g_emv.L_exact = r0 * std::sqrt((E_tilde * E_tilde) / f_rn - 1.0);
      g_emv.E_kill_init = E_tilde + g_emv.q_over_m * Q / r0;
      g_emv.omega_exact = (g_emv.L_exact * f_rn) / (r0 * r0 * E_tilde);
      uphi0 = g_emv.L_exact;
      if (g_emv.metric_kind == kMetRN_GPG) {
        ur0 = (E_tilde * std::sqrt(1.0 - f_rn)) / f_rn;
      } else {
        const Real twoH = 1.0 - f_rn;
        ur0 = (E_tilde * twoH) / f_rn;
      }
    } else {
      // Horizon-penetrating inward plunge from r0 across R_+ = M(1 + sqrt(1 - Q^2/M^2))
      const Real dr_dtau = pin->GetOrAddReal("problem", "plunge_vr", -0.35);
      uphi0 = pin->GetOrAddReal("problem", "plunge_L", 0.0);
      g_emv.L_exact = uphi0;
      g_emv.omega_exact = 0.0;
      const Real E_tilde =
          std::sqrt(dr_dtau * dr_dtau + f_rn * (1.0 + (uphi0 * uphi0) / (r0 * r0)));
      g_emv.E_kill_init = E_tilde + g_emv.q_over_m * Q / r0;
      // In GPG: W - beta^r u_r = E_tilde, W^2 = 1 + u_r^2 + L^2/r0^2, beta^r = sqrt(1 - f_rn)
      // => u_r = (beta^r E_tilde + dr_dtau) / f_rn (ingoing branch dr/dtau < 0)
      if (g_emv.metric_kind == kMetRN_GPG) {
        ur0 = (std::sqrt(1.0 - f_rn) * E_tilde + dr_dtau) / f_rn;
      } else {
        const Real twoH = 1.0 - f_rn;
        ur0 = (twoH * E_tilde + dr_dtau) / f_rn;
      }
    }

    particles::Particles *pp = pmbp->ppart;
    const int np = g_emv.n_ring;
    pp->SetNumberOfParticles(np);
    HostArray2D<Real> rh("rh_rn", pp->nrdata, np);
    HostArray2D<int> ih("ih_rn", pp->nidata, np);
    for (int p = 0; p < np; ++p) {
      const Real phi = kTwoPi * static_cast<Real>(p) / static_cast<Real>(np);
      const Real cs = std::cos(phi), sn = std::sin(phi);
      const Real ut = uphi0 / r0;
      rh(IPX, p) = r0 * cs;
      rh(IPY, p) = r0 * sn;
      rh(IPZ, p) = 0.0;
      rh(IPVX, p) = ur0 * cs - ut * sn;
      rh(IPVY, p) = ur0 * sn + ut * cs;
      rh(IPVZ, p) = 0.0;
      rh(IPM, p) = g_emv.p_mass;
      rh(IPTAU, p) = 0.0;
      if (pp->nrdata > 8) rh(8, p) = g_emv.q_over_m * std::max(g_emv.p_mass, 1.0e-30);
      ih(PGID, p) = pmbp->gids;
      ih(PTAG, p) = p;
      ih(PSP, p) = 0;
      ih(PPERI, p) = 0;
    }
    Kokkos::deep_copy(pp->prtcl_rdata, rh);
    Kokkos::deep_copy(pp->prtcl_idata, ih);
    if (global_variable::my_rank == 0) {
      std::cout << "EMVTests: initialized RN (case=" << rcase << ", Q/M=" << (Q / M)
                << ", r0=" << r0 << ", q_over_m=" << g_emv.q_over_m
                << ", Omega_exact=" << g_emv.omega_exact << ")" << std::endl;
    }
    return;
  }

  // ======================================================================================
  // SUITE 4: Fully Coupled Dynamical 3+1 Z4c + Maxwell + Charged Vlasov Spherical Collapse
  // ======================================================================================
  if (g_emv.mode == kModeCollapse) {
    if (pmbp->pz4c == nullptr || pmbp->pmaxwell == nullptr || pmbp->ppart == nullptr) {
      EmvFatal("mode = collapse requires <z4c>, <maxwell>, and <particles>");
    }
    g_emv.cloud_m0 = pin->GetOrAddReal("problem", "cloud_mass", 0.25);
    g_emv.cloud_rc = pin->GetOrAddReal("problem", "cloud_radius", 3.0);
    g_emv.q_over_m = pin->GetOrAddReal("problem", "q_over_m", 1.0);
    g_emv.cloud_u_rad = pin->GetOrAddReal("problem", "u_radial", 0.0);
    const std::string lapse_mode = pin->GetOrAddString("problem", "lapse_mode", "mp");
    const int nsub = std::max(1, pin->GetOrAddInteger("problem", "lattice_nsub", 2));

    const int ntab = 8192;
    std::vector<Real> psi_tab_h, dpsi_tab_h;
    SolveSphericalEMVConstraint(g_emv.cloud_m0, g_emv.cloud_rc, g_emv.q_over_m, ntab,
                                psi_tab_h, dpsi_tab_h, g_emv.cloud_m_adm);
    g_emv.cloud_q_tot = g_emv.q_over_m * g_emv.cloud_m0;

    DvceArray2D<Real> ptab("emv_psi_tab", 2, ntab + 1);
    {
      auto ph = Kokkos::create_mirror_view(ptab);
      for (int i = 0; i <= ntab; ++i) {
        ph(0, i) = psi_tab_h[i];
        ph(1, i) = dpsi_tab_h[i];
      }
      Kokkos::deep_copy(ptab, ph);
    }

    const int lmode = (lapse_mode == "mp") ? 0 : ((lapse_mode == "isotropic") ? 1 : 2);
    const Real rc = g_emv.cloud_rc;
    const Real dr_tab = rc / static_cast<Real>(ntab);
    const Real m_adm = g_emv.cloud_m_adm;
    const Real q_tot = g_emv.cloud_q_tot;
    const Real m0 = g_emv.cloud_m0;
    const Real qom = g_emv.q_over_m;

    auto &adm = pmbp->padm->adm;
    auto u_em = pmbp->pmaxwell->u0;
    pmbp->pmaxwell->ZeroCurrent();

    par_for("emv_init_collapse", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r = sqrt(x * x + y * y + z * z);

      Real psi = 1.0;
      if (r < rc) {
        Real s = r / dr_tab;
        int idx = static_cast<int>(s);
        if (idx > ntab - 1) idx = ntab - 1;
        const Real t = s - static_cast<Real>(idx);
        const Real t2 = t * t, t3 = t2 * t;
        const Real f0 = ptab(0, idx), f1 = ptab(0, idx + 1);
        const Real d0 = dr_tab * ptab(1, idx), d1 = dr_tab * ptab(1, idx + 1);
        psi = (2.0 * t3 - 3.0 * t2 + 1.0) * f0 + (t3 - 2.0 * t2 + t) * d0 +
              (-2.0 * t3 + 3.0 * t2) * f1 + (t3 - t2) * d1;
      } else {
        const Real u_ext = 1.0 + m_adm / r + (m_adm * m_adm - q_tot * q_tot) / (4.0 * r * r);
        psi = sqrt(fmax(u_ext, 1.0e-8));
      }

      const Real psi4 = (psi * psi) * (psi * psi);
      adm.psi4(m, k, j, i) = psi4;
      for (int a = 0; a < 3; ++a) {
        adm.beta_u(m, a, k, j, i) = 0.0;
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          adm.vK_dd(m, a, b, k, j, i) = 0.0;
        }
      }
      if (lmode == 0) {
        adm.alpha(m, k, j, i) = 1.0 / (psi * psi);
      } else if (lmode == 1) {
        adm.alpha(m, k, j, i) = fmax(0.05, (2.0 - psi) / psi);
      } else {
        adm.alpha(m, k, j, i) = 1.0;
      }

      // Smooth C^5 densitized radial electric field calE^i = (Q_enc(r)/r^3) x^i
      Real e_fac = 0.0;
      if (r < rc) {
        const Real u2 = (r * r) / (rc * rc);
        e_fac = qom * m0 * (9009.0 / (256.0 * rc * rc * rc)) * SphericalPolyFactor(u2);
      } else {
        e_fac = q_tot / (r * r * r);
      }
      u_em(m, maxwell::Maxwell::I_EM_EX, k, j, i) = e_fac * x;
      u_em(m, maxwell::Maxwell::I_EM_EY, k, j, i) = e_fac * y;
      u_em(m, maxwell::Maxwell::I_EM_EZ, k, j, i) = e_fac * z;
      u_em(m, maxwell::Maxwell::I_EM_BX, k, j, i) = 0.0;
      u_em(m, maxwell::Maxwell::I_EM_BY, k, j, i) = 0.0;
      u_em(m, maxwell::Maxwell::I_EM_BZ, k, j, i) = 0.0;
      u_em(m, maxwell::Maxwell::I_EM_PSI, k, j, i) = 0.0;
      u_em(m, maxwell::Maxwell::I_EM_PHI, k, j, i) = 0.0;
    });

    switch (ng) {
      case 2: pmbp->pz4c->ADMToZ4c<2>(pmbp, pin); break;
      case 3: pmbp->pz4c->ADMToZ4c<3>(pmbp, pin); break;
      case 4: pmbp->pz4c->ADMToZ4c<4>(pmbp, pin); break;
    }
    pmbp->pz4c->Z4cToADM(pmbp);
    g_emv.alpha_c_init = (lmode == 0) ? (1.0 / SQR(psi_tab_h[0]))
                                      : ((lmode == 1) ? ((2.0 - psi_tab_h[0]) / psi_tab_h[0]) : 1.0);

    // Populate deterministic noise-free weighted sub-cell Vlasov markers inside r < R_c
    const Real dx_root = g_emv.dom_len[0] / static_cast<Real>(pmy_mesh_->mesh_indcs.nx1);
    const Real dy_root = g_emv.dom_len[1] / static_cast<Real>(pmy_mesh_->mesh_indcs.nx2);
    const Real dz_root = g_emv.dom_len[2] / static_cast<Real>(pmy_mesh_->mesh_indcs.nx3);
    const Real hx = dx_root / static_cast<Real>(nsub);
    const Real hy = dy_root / static_cast<Real>(nsub);
    const Real hz = dz_root / static_cast<Real>(nsub);
    const Real hvol = hx * hy * hz;

    const int i0 = static_cast<int>(std::floor((-rc - g_emv.x0[0]) / hx));
    const int i1 = static_cast<int>(std::ceil((+rc - g_emv.x0[0]) / hx));
    const int j0 = static_cast<int>(std::floor((-rc - g_emv.x0[1]) / hy));
    const int j1 = static_cast<int>(std::ceil((+rc - g_emv.x0[1]) / hy));
    const int k0 = static_cast<int>(std::floor((-rc - g_emv.x0[2]) / hz));
    const int k1 = static_cast<int>(std::ceil((+rc - g_emv.x0[2]) / hz));

    struct Marker { Real x, y, z, m; };
    std::vector<Marker> markers;
    Real sum_m = 0.0, sum_mr2 = 0.0;
    for (int kk = k0; kk <= k1; ++kk) {
      const Real z = g_emv.x0[2] + (kk + 0.5) * hz;
      if (std::fabs(z) >= rc) continue;
      for (int jj = j0; jj <= j1; ++jj) {
        const Real y = g_emv.x0[1] + (jj + 0.5) * hy;
        if (y * y + z * z >= rc * rc) continue;
        for (int ii = i0; ii <= i1; ++ii) {
          const Real x = g_emv.x0[0] + (ii + 0.5) * hx;
          const Real r2 = x * x + y * y + z * z;
          if (r2 >= rc * rc) continue;
          const Real r = std::sqrt(r2);
          const Real mp = SphericalRhoM(m0, rc, r) * hvol;
          if (mp > 1.0e-20 * m0) {
            markers.push_back({x, y, z, mp});
            sum_m += mp;
            sum_mr2 += mp * r2;
          }
        }
      }
    }

    // Rescale marker weights by exact ratio m0 / sum_m so discrete total rest mass & charge
    // match continuum M0 and Q_tot to machine precision (1e-16) across all grids!
    const Real m_scale = (sum_m > 0.0) ? (m0 / sum_m) : 1.0;
    g_emv.rms_r_init = (sum_m > 0.0) ? std::sqrt(sum_mr2 / sum_m) : 0.0;

    particles::Particles *pp = pmbp->ppart;
    const int np = static_cast<int>(markers.size());
    pp->SetNumberOfParticles(np);
    HostArray2D<Real> rh("rh_col", pp->nrdata, np);
    HostArray2D<int> ih("ih_col", pp->nidata, np);
    for (int p = 0; p < np; ++p) {
      const Real mp = markers[p].m * m_scale;
      rh(IPX, p) = markers[p].x;
      rh(IPY, p) = markers[p].y;
      rh(IPZ, p) = markers[p].z;
      rh(IPVX, p) = g_emv.cloud_u_rad * (markers[p].x / rc);
      rh(IPVY, p) = g_emv.cloud_u_rad * (markers[p].y / rc);
      rh(IPVZ, p) = g_emv.cloud_u_rad * (markers[p].z / rc);
      rh(IPM, p) = mp;
      rh(IPTAU, p) = 0.0;
      if (pp->nrdata > 8) rh(8, p) = g_emv.q_over_m * mp;
      ih(PGID, p) = pmbp->gids;
      ih(PTAG, p) = p;
      ih(PSP, p) = 0;
      ih(PPERI, p) = 0;
    }
    Kokkos::deep_copy(pp->prtcl_rdata, rh);
    Kokkos::deep_copy(pp->prtcl_idata, ih);

    if (global_variable::my_rank == 0) {
      std::cout << "EMVTests: initialized coupled spherical collapse (" << np
                << " markers, M0=" << m0 << ", M_ADM=" << g_emv.cloud_m_adm
                << ", Q_tot=" << g_emv.cloud_q_tot
                << ", |Q|/M_ADM=" << (std::fabs(g_emv.cloud_q_tot) / g_emv.cloud_m_adm)
                << ", psi_c=" << psi_tab_h[0] << ")" << std::endl;
    }
    return;
  }
}

