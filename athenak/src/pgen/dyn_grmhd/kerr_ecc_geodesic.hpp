#ifndef PGEN_DYN_GRMHD_KERR_ECC_GEODESIC_HPP_
#define PGEN_DYN_GRMHD_KERR_ECC_GEODESIC_HPP_
//========================================================================================
// Self-contained equatorial bound eccentric Kerr geodesic engine in ingoing
// Kerr-Schild coordinates (t_KS, x, y, 0), compatible with both Kokkos GPU kernels
// (zero nested [&] lambdas, CUDA sm_100 safe) and standalone host C++ unit tests.
//========================================================================================

#include <cmath>
#include <string>

#ifndef KOKKOS_INLINE_FUNCTION
#define KOKKOS_INLINE_FUNCTION inline
#endif

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

namespace emri_geo {

#ifdef ATHENA_HPP_
using GeoReal = Real;
#else
using GeoReal = double;
#endif

//----------------------------------------------------------------------------------------
//! Minimal 1D forward-mode dual number (v, d) for exact analytical derivatives.
struct EccDual1 {
  GeoReal v, d;
  KOKKOS_INLINE_FUNCTION EccDual1() : v(0.0), d(0.0) {}
  KOKKOS_INLINE_FUNCTION explicit EccDual1(const GeoReal val) : v(val), d(0.0) {}
  KOKKOS_INLINE_FUNCTION EccDual1(const GeoReal val, const GeoReal deriv)
      : v(val), d(deriv) {}
};

KOKKOS_INLINE_FUNCTION EccDual1 operator+(const EccDual1 &a, const EccDual1 &b) {
  return EccDual1(a.v + b.v, a.d + b.d);
}
KOKKOS_INLINE_FUNCTION EccDual1 operator-(const EccDual1 &a, const EccDual1 &b) {
  return EccDual1(a.v - b.v, a.d - b.d);
}
KOKKOS_INLINE_FUNCTION EccDual1 operator*(const EccDual1 &a, const EccDual1 &b) {
  return EccDual1(a.v * b.v, a.d * b.v + a.v * b.d);
}
KOKKOS_INLINE_FUNCTION EccDual1 operator/(const EccDual1 &a, const EccDual1 &b) {
  const GeoReal ib = 1.0 / b.v;
  return EccDual1(a.v * ib, (a.d * b.v - a.v * b.d) * ib * ib);
}
KOKKOS_INLINE_FUNCTION EccDual1 operator+(const GeoReal a, const EccDual1 &b) {
  return EccDual1(a) + b;
}
KOKKOS_INLINE_FUNCTION EccDual1 operator+(const EccDual1 &a, const GeoReal b) {
  return a + EccDual1(b);
}
KOKKOS_INLINE_FUNCTION EccDual1 operator-(const GeoReal a, const EccDual1 &b) {
  return EccDual1(a) - b;
}
KOKKOS_INLINE_FUNCTION EccDual1 operator-(const EccDual1 &a, const GeoReal b) {
  return a - EccDual1(b);
}
KOKKOS_INLINE_FUNCTION EccDual1 operator*(const GeoReal a, const EccDual1 &b) {
  return EccDual1(a) * b;
}
KOKKOS_INLINE_FUNCTION EccDual1 operator*(const EccDual1 &a, const GeoReal b) {
  return a * EccDual1(b);
}
KOKKOS_INLINE_FUNCTION EccDual1 operator/(const GeoReal a, const EccDual1 &b) {
  return EccDual1(a) / b;
}
KOKKOS_INLINE_FUNCTION EccDual1 operator/(const EccDual1 &a, const GeoReal b) {
  const GeoReal ib = 1.0 / b;
  return EccDual1(a.v * ib, a.d * ib);
}
KOKKOS_INLINE_FUNCTION EccDual1 esqrt(const EccDual1 &a) {
  const GeoReal s = sqrt(fmax(a.v, 1.0e-300));
  const GeoReal is = (a.v > 1.0e-300) ? (0.5 / s) : 0.0;
  return EccDual1(s, a.d * is);
}

//----------------------------------------------------------------------------------------
//! Plain-POD spectral Fourier table for equatorial bound eccentric Kerr geodesic in
//! ingoing Kerr-Schild coordinates. Trivially copyable by value into device kernels.
struct KerrEccTable {
  static constexpr int kEccModes = 48;
  static constexpr int kDftSamples = 256;

  GeoReal p;            // dimensionless semi-latus rectum p_orb / m_geo
  GeoReal ecc;          // orbital eccentricity e in [0, 1)
  GeoReal a1;           // dimensionless primary spin a_1 in (-1, 1)
  GeoReal m_geo;        // geodesic mass scale M
  GeoReal r_peri;       // pericenter radius p_orb / (1 + e)
  GeoReal r_apo;        // apocenter radius p_orb / (1 - e)
  GeoReal a_semi;       // semi-major axis p_orb / (1 - e^2)
  GeoReal geo_E;        // specific Killing energy E = -U_t
  GeoReal geo_L;        // dimensionless specific angular momentum L_tilde = U_phi / M
  GeoReal geo_x2;       // X = (L_tilde - a1 * E)^2
  GeoReal t_rad;        // radial libration period T_r
  GeoReal dphi_rad;     // azimuthal advance per radial period Delta_Phi_r
  GeoReal omega_rad;    // radial angular frequency 2*pi / T_r
  GeoReal omega_phi;    // mean azimuthal frequency Delta_Phi_r / T_r
  GeoReal t_phi;        // mean azimuthal period 2*pi / omega_phi
  GeoReal t0_offset;    // t_KS(chi0) so t = 0 corresponds to chi = chi0
  GeoReal phi0_offset;  // phi0 - phi_KS(chi0) so t = 0 has phi_KS = phi0
  GeoReal dt_c0;        // constant shift so delta_t_KS(0) = 0
  GeoReal dphi_c0;      // constant shift so delta_phi_KS(0) = 0
  GeoReal dt_cos[kEccModes];
  GeoReal dt_sin[kEccModes];
  GeoReal dphi_cos[kEccModes];
  GeoReal dphi_sin[kEccModes];
  GeoReal max_fourier_err;
};

//----------------------------------------------------------------------------------------
//! Exact constants (E, L_tilde, X) for disk-prograde (L_tilde > 0) equatorial Kerr
//! geodesic with EccDual1 support for exact analytical Jacobian evaluation.
inline bool ComputeKerrEccConstantsDual(const EccDual1 &p_d, const EccDual1 &e_d,
                                        const GeoReal a1, EccDual1 &E_out,
                                        EccDual1 &L_out, EccDual1 &X_out,
                                        std::string *err_msg = nullptr) {
  if (p_d.v <= 0.0 || e_d.v < 0.0 || e_d.v >= 1.0 || fabs(a1) >= 1.0) {
    if (err_msg != nullptr) *err_msg = "Invalid (p, e, a1) domain for bound Kerr geodesic.";
    return false;
  }
  const EccDual1 e2 = e_d * e_d;
  const EccDual1 ome2 = 1.0 - e2;
  const EccDual1 p2 = p_d * p_d;
  const EccDual1 p3 = p2 * p_d;
  const GeoReal a2 = a1 * a1;

  const EccDual1 pm3 = p_d - 3.0 - e2;
  const EccDual1 A_X = (p_d * pm3 * pm3 - 4.0 * a2 * ome2 * ome2) / p3;
  const EccDual1 B_X = (p_d * pm3 + a2 * (p_d + 1.0 + 3.0 * e2)) / p_d;
  const EccDual1 pm_a2 = p_d - a2;
  const EccDual1 C_X = pm_a2 * pm_a2;

  // Cancellation-free exact factorization of discriminant:
  //   B_X^2 - A_X C_X = (4 a1^2 / p^3) * disc_core
  // Pull 2|a1| outside sqrt so a1 = 0 has exact zero discriminant and zero roundoff loss.
  const EccDual1 pm1pe2 = p_d - 1.0 + e2;
  const EccDual1 disc_core =
      p2 * pm3 * pm1pe2 + 2.0 * p_d * a2 * (1.0 + e2) * pm1pe2 +
      ome2 * ome2 * pm_a2 * pm_a2;

  if (B_X.v <= 0.0 || (a1 < 0.0 && A_X.v <= 0.0) || disc_core.v < 0.0) {
    if (err_msg != nullptr) {
      *err_msg = "No real bound equatorial Kerr geodesic exists for given (p, e, a1).";
    }
    return false;
  }
  const EccDual1 sdisc = (fabs(a1) > 0.0)
      ? ((2.0 * fabs(a1)) * esqrt(disc_core / p3))
      : EccDual1(0.0, 0.0);

  // Disk-prograde (L_tilde > 0) branch:
  //   a1 >= 0 -> prograde w.r.t. BH1 (Citardauq form works even when A_X <= 0 near ISCO)
  //   a1 <  0 -> retrograde w.r.t. BH1 (requires A_X > 0)
  if (a1 >= 0.0) {
    X_out = C_X / (B_X + sdisc);
  } else {
    X_out = (B_X + sdisc) / A_X;
  }
  if (X_out.v <= 0.0) {
    if (err_msg != nullptr) *err_msg = "Non-positive X = (L - a1 E)^2.";
    return false;
  }

  // Exact Kerr eccentric separatrix stability check: J(chi=0) > 0
  const GeoReal J_peri = p_d.v - (X_out.v / p_d.v) * (3.0 - e2.v + 2.0 * e_d.v);
  if (J_peri <= 1.0e-10) {
    if (err_msg != nullptr) {
      *err_msg = "Orbit is on or inside the Kerr eccentric plunge separatrix (J(0) <= 0).";
    }
    return false;
  }

  const EccDual1 E2 = 1.0 - (ome2 / p_d) * (1.0 - (ome2 / p2) * X_out);
  if (E2.v <= 0.0 || E2.v >= 1.0) {
    if (err_msg != nullptr) *err_msg = "Geodesic energy E^2 outside (0, 1) bound range.";
    return false;
  }
  E_out = esqrt(E2);
  L_out = esqrt(X_out) + a1 * E_out;
  return true;
}

//----------------------------------------------------------------------------------------
//! Compute exact constants (E, L_tilde) and analytical 2x2 Jacobian d(E, L_tilde)/d(p, e)
//! plus determinant J_geo = (dE/dp)(dL/de) - (dE/de)(dL/dp) for arbitrary Kerr spin a1.
inline bool ComputeKerrEccJacobian(const GeoReal p, const GeoReal ecc, const GeoReal a1,
                                   GeoReal &E_out, GeoReal &L_out,
                                   GeoReal &dE_dp, GeoReal &dE_de,
                                   GeoReal &dL_dp, GeoReal &dL_de,
                                   GeoReal &J_geo,
                                   std::string *err_msg = nullptr) {
  EccDual1 Ed_p, Ld_p, Xd_p;
  if (!ComputeKerrEccConstantsDual(EccDual1(p, 1.0), EccDual1(ecc, 0.0), a1,
                                   Ed_p, Ld_p, Xd_p, err_msg)) {
    return false;
  }
  EccDual1 Ed_e, Ld_e, Xd_e;
  if (!ComputeKerrEccConstantsDual(EccDual1(p, 0.0), EccDual1(ecc, 1.0), a1,
                                   Ed_e, Ld_e, Xd_e, err_msg)) {
    return false;
  }
  E_out = Ed_p.v;
  L_out = Ld_p.v;
  dE_dp = Ed_p.d;
  dL_dp = Ld_p.d;
  dE_de = Ed_e.d;
  dL_de = Ld_e.d;
  J_geo = dE_dp * dL_de - dE_de * dL_dp;
  return true;
}

//----------------------------------------------------------------------------------------
//! Evaluate exact analytical (r, dr/dchi, d2r/dchi2, dt_KS/dchi, d2t_KS/dchi2,
//! dphi_KS/dchi, d2phi_KS/dchi2) at Darwin anomaly chi via EccDual1.
KOKKOS_INLINE_FUNCTION
void EvalKerrEccDerivDual(const GeoReal p, const GeoReal ecc, const GeoReal a1,
                          const GeoReal m_geo, const GeoReal geo_E, const GeoReal geo_L,
                          const GeoReal geo_x2, const GeoReal chi,
                          GeoReal &r_out, GeoReal &dr_dchi_out, GeoReal &d2r_dchi2_out,
                          GeoReal &dt_dchi_out, GeoReal &d2t_dchi2_out,
                          GeoReal &dphi_dchi_out, GeoReal &d2phi_dchi2_out) {
  const GeoReal c = cos(chi);
  const GeoReal s = sin(chi);
  const EccDual1 cos_d(c, -s);
  const EccDual1 sin_d(s, c);

  const EccDual1 D1 = 1.0 + ecc * cos_d;
  const EccDual1 D1_2 = D1 * D1;
  const EccDual1 r_tilde = p / D1;
  const EccDual1 dr_tilde = (p * ecc * sin_d) / D1_2;

  const EccDual1 J_chi = p - (geo_x2 / p) * (3.0 - ecc * ecc + 2.0 * ecc * cos_d);
  const EccDual1 dchi_dtau = (D1_2 / (p * p)) * esqrt(J_chi);

  const GeoReal a2 = a1 * a1;
  const EccDual1 r2 = r_tilde * r_tilde;
  const EccDual1 Delta_t = r2 - 2.0 * r_tilde + a2;
  const EccDual1 inv_r = 1.0 / r_tilde;
  const EccDual1 inv_Delta = 1.0 / Delta_t;

  const EccDual1 dt_bl_dtau =
      inv_Delta * ((r2 + a2 + 2.0 * a2 * inv_r) * geo_E - 2.0 * a1 * geo_L * inv_r);
  const EccDual1 dphi_bl_dtau =
      inv_Delta * ((1.0 - 2.0 * inv_r) * geo_L + 2.0 * a1 * geo_E * inv_r);

  // Exact ingoing Kerr-Schild coordinate time and azimuth derivatives wrt chi
  const EccDual1 dt_ks_dchi = m_geo * (dt_bl_dtau / dchi_dtau +
                                       (2.0 * r_tilde * inv_Delta) * dr_tilde);
  const EccDual1 dphi_ks_dchi = dphi_bl_dtau / dchi_dtau + (a1 * inv_Delta) * dr_tilde;

  r_out = m_geo * r_tilde.v;
  dr_dchi_out = m_geo * dr_tilde.v;
  d2r_dchi2_out = m_geo * dr_tilde.d;
  dt_dchi_out = dt_ks_dchi.v;
  d2t_dchi2_out = dt_ks_dchi.d;
  dphi_dchi_out = dphi_ks_dchi.v;
  d2phi_dchi2_out = dphi_ks_dchi.d;
}

//----------------------------------------------------------------------------------------
//! Evaluate spectral Fourier series for t_KS(chi) and dt_KS/dchi on chi in [0, 2*pi].
KOKKOS_INLINE_FUNCTION
void EvalFourierTAndDeriv(const KerrEccTable &tbl, const GeoReal chi,
                          GeoReal &t_val, GeoReal &dt_val) {
  const GeoReal a0 = tbl.t_rad / (2.0 * M_PI);
  GeoReal sum_t = a0 * chi + tbl.dt_c0;
  GeoReal sum_dt = a0;
  const GeoReal c1 = cos(chi);
  const GeoReal s1 = sin(chi);
  GeoReal ck = c1;
  GeoReal sk = s1;
  for (int k = 1; k <= KerrEccTable::kEccModes; ++k) {
    const GeoReal fc = tbl.dt_cos[k - 1];
    const GeoReal fs = tbl.dt_sin[k - 1];
    sum_t += fc * ck + fs * sk;
    sum_dt += static_cast<GeoReal>(k) * (fs * ck - fc * sk);
    const GeoReal ck_next = ck * c1 - sk * s1;
    const GeoReal sk_next = sk * c1 + ck * s1;
    ck = ck_next;
    sk = sk_next;
  }
  t_val = sum_t;
  dt_val = sum_dt;
}

KOKKOS_INLINE_FUNCTION
GeoReal EvalFourierPhi(const KerrEccTable &tbl, const GeoReal chi) {
  const GeoReal a0 = tbl.dphi_rad / (2.0 * M_PI);
  GeoReal sum_p = a0 * chi + tbl.dphi_c0;
  const GeoReal c1 = cos(chi);
  const GeoReal s1 = sin(chi);
  GeoReal ck = c1;
  GeoReal sk = s1;
  for (int k = 1; k <= KerrEccTable::kEccModes; ++k) {
    sum_p += tbl.dphi_cos[k - 1] * ck + tbl.dphi_sin[k - 1] * sk;
    const GeoReal ck_next = ck * c1 - sk * s1;
    const GeoReal sk_next = sk * c1 + ck * s1;
    ck = ck_next;
    sk = sk_next;
  }
  return sum_p;
}

//----------------------------------------------------------------------------------------
//! Host initializer: builds 48-mode spectral Fourier tables via 256-point trapezoidal DFT
//! of exact ingoing Kerr-Schild derivatives dt_KS/dchi and dphi_KS/dchi.
inline bool InitKerrEccTable(const GeoReal m_geo, const GeoReal a1, const GeoReal p_orb,
                             const GeoReal ecc, const GeoReal phi0, const GeoReal chi0,
                             KerrEccTable &tbl, std::string *err_msg = nullptr) {
  if (m_geo <= 0.0 || p_orb <= 0.0) {
    if (err_msg != nullptr) *err_msg = "Mass scale and semi-latus rectum must be positive.";
    return false;
  }
  const GeoReal p = p_orb / m_geo;
  EccDual1 E_d, L_d, X_d;
  if (!ComputeKerrEccConstantsDual(EccDual1(p, 0.0), EccDual1(ecc, 0.0), a1,
                                   E_d, L_d, X_d, err_msg)) {
    return false;
  }

  tbl.p = p;
  tbl.ecc = ecc;
  tbl.a1 = a1;
  tbl.m_geo = m_geo;
  tbl.r_peri = p_orb / (1.0 + ecc);
  tbl.r_apo = p_orb / (1.0 - ecc);
  tbl.a_semi = p_orb / (1.0 - ecc * ecc);
  tbl.geo_E = E_d.v;
  tbl.geo_L = L_d.v;
  tbl.geo_x2 = X_d.v;

  constexpr int N = KerrEccTable::kDftSamples;
  constexpr int K = KerrEccTable::kEccModes;
  GeoReal f_dt[N];
  GeoReal f_dp[N];
  const GeoReal dchi = (2.0 * M_PI) / static_cast<GeoReal>(N);

  GeoReal a0_t = 0.0;
  GeoReal a0_p = 0.0;
  for (int n = 0; n < N; ++n) {
    const GeoReal chi = dchi * static_cast<GeoReal>(n);
    GeoReal r_v, dr_v, d2r_v, dt_v, d2t_v, dp_v, d2p_v;
    EvalKerrEccDerivDual(p, ecc, a1, m_geo, tbl.geo_E, tbl.geo_L, tbl.geo_x2, chi,
                         r_v, dr_v, d2r_v, dt_v, d2t_v, dp_v, d2p_v);
    if (dt_v <= 0.0 || !std::isfinite(dt_v) || !std::isfinite(dp_v)) {
      if (err_msg != nullptr) *err_msg = "Non-positive or non-finite dt_KS/dchi on orbit.";
      return false;
    }
    f_dt[n] = dt_v;
    f_dp[n] = dp_v;
    a0_t += dt_v;
    a0_p += dp_v;
  }
  a0_t /= static_cast<GeoReal>(N);
  a0_p /= static_cast<GeoReal>(N);

  tbl.t_rad = 2.0 * M_PI * a0_t;
  tbl.dphi_rad = 2.0 * M_PI * a0_p;
  tbl.omega_rad = (2.0 * M_PI) / tbl.t_rad;
  tbl.omega_phi = tbl.dphi_rad / tbl.t_rad;
  tbl.t_phi = (2.0 * M_PI) / tbl.omega_phi;

  GeoReal sum_tc = 0.0;
  GeoReal sum_pc = 0.0;
  for (int k = 1; k <= K; ++k) {
    GeoReal ak_t = 0.0, bk_t = 0.0;
    GeoReal ak_p = 0.0, bk_p = 0.0;
    for (int n = 0; n < N; ++n) {
      const GeoReal ang = static_cast<GeoReal>(k) * dchi * static_cast<GeoReal>(n);
      const GeoReal ca = cos(ang);
      const GeoReal sa = sin(ang);
      ak_t += f_dt[n] * ca;
      bk_t += f_dt[n] * sa;
      ak_p += f_dp[n] * ca;
      bk_p += f_dp[n] * sa;
    }
    const GeoReal norm = 2.0 / static_cast<GeoReal>(N);
    ak_t *= norm;
    bk_t *= norm;
    ak_p *= norm;
    bk_p *= norm;

    const GeoReal inv_k = 1.0 / static_cast<GeoReal>(k);
    tbl.dt_cos[k - 1] = -bk_t * inv_k;
    tbl.dt_sin[k - 1] = +ak_t * inv_k;
    tbl.dphi_cos[k - 1] = -bk_p * inv_k;
    tbl.dphi_sin[k - 1] = +ak_p * inv_k;
    sum_tc += tbl.dt_cos[k - 1];
    sum_pc += tbl.dphi_cos[k - 1];
  }
  tbl.dt_c0 = -sum_tc;
  tbl.dphi_c0 = -sum_pc;

  // Verify spectral derivative accuracy across 64 half-grid phases
  GeoReal max_rel_err = 0.0;
  for (int n = 0; n < 64; ++n) {
    const GeoReal chi = (2.0 * M_PI) * (static_cast<GeoReal>(n) + 0.37) / 64.0;
    GeoReal t_f, dt_f;
    EvalFourierTAndDeriv(tbl, chi, t_f, dt_f);
    GeoReal r_v, dr_v, d2r_v, dt_ex, d2t_ex, dp_ex, d2p_ex;
    EvalKerrEccDerivDual(p, ecc, a1, m_geo, tbl.geo_E, tbl.geo_L, tbl.geo_x2, chi,
                         r_v, dr_v, d2r_v, dt_ex, d2t_ex, dp_ex, d2p_ex);
    const GeoReal rel = fabs(dt_f - dt_ex) / fmax(fabs(dt_ex), 1.0e-30);
    if (rel > max_rel_err) max_rel_err = rel;
  }
  tbl.max_fourier_err = max_rel_err;
  if (max_rel_err > 1.0e-10) {
    if (err_msg != nullptr) {
      *err_msg = "Spectral Fourier table accuracy exceeded 1e-10 (eccentricity too high).";
    }
    return false;
  }

  // Initial phase offsets so t = 0 starts at (chi = chi0, phi_KS = phi0)
  const GeoReal n0 = floor(chi0 / (2.0 * M_PI));
  const GeoReal chi0_mod = chi0 - n0 * (2.0 * M_PI);
  GeoReal t0_mod = 0.0, dt0_dummy = 0.0;
  EvalFourierTAndDeriv(tbl, chi0_mod, t0_mod, dt0_dummy);
  tbl.t0_offset = n0 * tbl.t_rad + t0_mod;
  const GeoReal phi_at_chi0 = n0 * tbl.dphi_rad + EvalFourierPhi(tbl, chi0_mod);
  tbl.phi0_offset = phi0 - phi_at_chi0;
  return true;
}

//----------------------------------------------------------------------------------------
//! Device-safe deterministic evaluation of equatorial eccentric Kerr geodesic state
//! at arbitrary ingoing Kerr-Schild coordinate time t.
KOKKOS_INLINE_FUNCTION
void EvalKerrEccState(const KerrEccTable &tbl, const GeoReal t,
                      GeoReal &r_out, GeoReal &dr_dt_out, GeoReal &d2r_dt2_out,
                      GeoReal &phi_out, GeoReal &dphi_dt_out, GeoReal &d2phi_dt2_out,
                      GeoReal &chi_unwrap_out,
                      GeoReal &x_rel, GeoReal &y_rel,
                      GeoReal &vx_rel, GeoReal &vy_rel,
                      GeoReal &ax_rel, GeoReal &ay_rel) {
  const GeoReal t_tot = t + tbl.t0_offset;
  const GeoReal n_rad_real = floor(t_tot / tbl.t_rad);
  GeoReal t_mod = t_tot - n_rad_real * tbl.t_rad;
  if (t_mod < 0.0) t_mod = 0.0;
  if (t_mod > tbl.t_rad) t_mod = tbl.t_rad;

  // Safeguarded Newton-Raphson inversion of t_KS(chi_mod) = t_mod on [0, 2*pi]
  GeoReal lo = 0.0;
  GeoReal hi = 2.0 * M_PI;
  GeoReal chi_mod = (2.0 * M_PI / tbl.t_rad) * t_mod;
  const GeoReal tol_t = 1.0e-14 * tbl.t_rad;
  for (int it = 0; it < 24; ++it) {
    GeoReal t_f = 0.0, dt_f = 0.0;
    EvalFourierTAndDeriv(tbl, chi_mod, t_f, dt_f);
    const GeoReal f = t_f - t_mod;
    if (f < 0.0) {
      lo = chi_mod;
    } else {
      hi = chi_mod;
    }
    if (fabs(f) <= tol_t) break;
    GeoReal chi_new = (dt_f > 0.0) ? (chi_mod - f / dt_f) : (0.5 * (lo + hi));
    if (chi_new <= lo || chi_new >= hi) {
      chi_new = 0.5 * (lo + hi);
    }
    const GeoReal step = fabs(chi_new - chi_mod);
    chi_mod = chi_new;
    if (step <= 1.0e-15) break;
  }

  chi_unwrap_out = 2.0 * M_PI * n_rad_real + chi_mod;
  phi_out = tbl.phi0_offset + n_rad_real * tbl.dphi_rad + EvalFourierPhi(tbl, chi_mod);

  GeoReal r_v = 0.0, dr_dchi = 0.0, d2r_dchi2 = 0.0;
  GeoReal dt_dchi = 1.0, d2t_dchi2 = 0.0;
  GeoReal dphi_dchi = 0.0, d2phi_dchi2 = 0.0;
  EvalKerrEccDerivDual(tbl.p, tbl.ecc, tbl.a1, tbl.m_geo, tbl.geo_E, tbl.geo_L, tbl.geo_x2,
                       chi_mod, r_v, dr_dchi, d2r_dchi2, dt_dchi, d2t_dchi2,
                       dphi_dchi, d2phi_dchi2);

  // Exact chain rule wrt coordinate time t = t_KS
  const GeoReal chi_dot = 1.0 / dt_dchi;
  const GeoReal chi_dot2 = chi_dot * chi_dot;
  const GeoReal chi_ddot = -d2t_dchi2 * chi_dot2 * chi_dot;

  r_out = r_v;
  dr_dt_out = dr_dchi * chi_dot;
  d2r_dt2_out = d2r_dchi2 * chi_dot2 + dr_dchi * chi_ddot;

  dphi_dt_out = dphi_dchi * chi_dot;
  d2phi_dt2_out = d2phi_dchi2 * chi_dot2 + dphi_dchi * chi_ddot;

  // Exact equatorial Cartesian Kerr-Schild map:
  //   x = r cos(phi_KS) - a sin(phi_KS),  y = r sin(phi_KS) + a cos(phi_KS)
  const GeoReal a_dim = tbl.a1 * tbl.m_geo;
  const GeoReal cp = cos(phi_out);
  const GeoReal sp = sin(phi_out);

  x_rel = r_out * cp - a_dim * sp;
  y_rel = r_out * sp + a_dim * cp;

  vx_rel = dr_dt_out * cp - y_rel * dphi_dt_out;
  vy_rel = dr_dt_out * sp + x_rel * dphi_dt_out;

  ax_rel = d2r_dt2_out * cp - (dr_dt_out * sp + vy_rel) * dphi_dt_out - y_rel * d2phi_dt2_out;
  ay_rel = d2r_dt2_out * sp + (dr_dt_out * cp + vx_rel) * dphi_dt_out + x_rel * d2phi_dt2_out;
}

}  // namespace emri_geo

#endif  // PGEN_DYN_GRMHD_KERR_ECC_GEODESIC_HPP_
