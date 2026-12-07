//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file emri_disk_2d.cpp
//! \brief Problem generator for 2D equatorial general-relativistic EMRI-disk interaction.
//!
//! Evolves a 2D (z = 0) ideal-gas hydrodynamic disk in Dynamical GRMHD (<adm> dynamic=true
//! + <mhd> with B = 0) in a time-dependent superposed boosted Kerr-Schild binary spacetime:
//!   - Primary BH (mass M_1, spin a_1) with moving horizon excision inside r_+ = 2 M_1
//!   - Secondary compact object (mass M_2 = M_1 / Q) on a fixed relativistic circular
//!     orbit of separation r_orb, with C^4 smooth turn-on ramp and Plummer-like core
//!     regularization r_KS,2 = sqrt(rho_2^2 + soft_2^2)
//!   - Exact 4D dual-number (Dual4) spatial & temporal metric derivatives for exact K_ij
//!   - Exact GR radial equilibrium disk initial data in Kerr-Schild coordinates
//!   - Covariant rest-frame beta-cooling thermostat and outer wave-damping buffer zone
//!   - Dynamic 2D AMR tracking both the primary horizon and orbiting secondary

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <limits>
#include <string>

#if MPI_PARALLEL_ENABLED
#include <mpi.h>
#endif

#include "athena.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "coordinates/coordinates.hpp"
#include "dyn_grmhd/dyn_grmhd.hpp"
#include "dyn_grmhd/gr_visc_is.hpp"
#include "eos/eos.hpp"
#include "globals.hpp"
#include "mesh/mesh.hpp"
#include "mesh/mesh_refinement.hpp"
#include "mhd/mhd.hpp"
#include "outputs/outputs.hpp"
#include "parameter_input.hpp"
#include "pgen/dyn_grmhd/kerr_ecc_geodesic.hpp"

typedef array_sum::array_type<Real, 28> EmriSinkDiagSum;
namespace Kokkos {
template<>
struct reduction_identity<EmriSinkDiagSum> {
  KOKKOS_FORCEINLINE_FUNCTION static EmriSinkDiagSum sum() {
    return EmriSinkDiagSum();
  }
};
}  // namespace Kokkos

namespace {

// Self-contained forward-mode 4D dual number (value + d_t, d_x, d_y, d_z),
// completely independent of any particle module.
struct Dual4 {
  Real v, dt, dx, dy, dz;
  KOKKOS_INLINE_FUNCTION Dual4() : v(0.0), dt(0.0), dx(0.0), dy(0.0), dz(0.0) {}
  KOKKOS_INLINE_FUNCTION Dual4(const Real val)
      : v(val), dt(0.0), dx(0.0), dy(0.0), dz(0.0) {}
  KOKKOS_INLINE_FUNCTION Dual4(const Real val, const Real a_dt, const Real a_dx,
                               const Real a_dy, const Real a_dz)
      : v(val), dt(a_dt), dx(a_dx), dy(a_dy), dz(a_dz) {}
  KOKKOS_INLINE_FUNCTION Dual4 operator-() const { return Dual4(-v, -dt, -dx, -dy, -dz); }
  KOKKOS_INLINE_FUNCTION Dual4 &operator+=(const Dual4 &o) {
    v += o.v; dt += o.dt; dx += o.dx; dy += o.dy; dz += o.dz;
    return *this;
  }
  KOKKOS_INLINE_FUNCTION Dual4 &operator-=(const Dual4 &o) {
    v -= o.v; dt -= o.dt; dx -= o.dx; dy -= o.dy; dz -= o.dz;
    return *this;
  }
};

KOKKOS_INLINE_FUNCTION Dual4 operator+(const Dual4 &a, const Dual4 &b) {
  return Dual4(a.v + b.v, a.dt + b.dt, a.dx + b.dx, a.dy + b.dy, a.dz + b.dz);
}
KOKKOS_INLINE_FUNCTION Dual4 operator-(const Dual4 &a, const Dual4 &b) {
  return Dual4(a.v - b.v, a.dt - b.dt, a.dx - b.dx, a.dy - b.dy, a.dz - b.dz);
}
KOKKOS_INLINE_FUNCTION Dual4 operator*(const Dual4 &a, const Dual4 &b) {
  return Dual4(a.v * b.v,
               a.dt * b.v + a.v * b.dt,
               a.dx * b.v + a.v * b.dx,
               a.dy * b.v + a.v * b.dy,
               a.dz * b.v + a.v * b.dz);
}
KOKKOS_INLINE_FUNCTION Dual4 operator/(const Dual4 &a, const Dual4 &b) {
  const Real ib = 1.0 / b.v;
  const Real ib2 = ib * ib;
  return Dual4(a.v * ib,
               (a.dt * b.v - a.v * b.dt) * ib2,
               (a.dx * b.v - a.v * b.dx) * ib2,
               (a.dy * b.v - a.v * b.dy) * ib2,
               (a.dz * b.v - a.v * b.dz) * ib2);
}
KOKKOS_INLINE_FUNCTION Dual4 operator+(const Real a, const Dual4 &b) { return Dual4(a) + b; }
KOKKOS_INLINE_FUNCTION Dual4 operator+(const Dual4 &a, const Real b) { return a + Dual4(b); }
KOKKOS_INLINE_FUNCTION Dual4 operator-(const Real a, const Dual4 &b) { return Dual4(a) - b; }
KOKKOS_INLINE_FUNCTION Dual4 operator-(const Dual4 &a, const Real b) { return a - Dual4(b); }
KOKKOS_INLINE_FUNCTION Dual4 operator*(const Real a, const Dual4 &b) { return Dual4(a) * b; }
KOKKOS_INLINE_FUNCTION Dual4 operator*(const Dual4 &a, const Real b) { return a * Dual4(b); }
KOKKOS_INLINE_FUNCTION Dual4 operator/(const Real a, const Dual4 &b) { return Dual4(a) / b; }
KOKKOS_INLINE_FUNCTION Dual4 operator/(const Dual4 &a, const Real b) {
  const Real ib = 1.0 / b;
  return Dual4(a.v * ib, a.dt * ib, a.dx * ib, a.dy * ib, a.dz * ib);
}
KOKKOS_INLINE_FUNCTION Dual4 dsqrt(const Dual4 &a) {
  const Real s = sqrt(fmax(a.v, 1.0e-300));
  const Real is = (a.v > 1.0e-300) ? (0.5 / s) : 0.0;
  return Dual4(s, a.dt * is, a.dx * is, a.dy * is, a.dz * is);
}
KOKKOS_INLINE_FUNCTION Real dpart(const Dual4 &a, const int dir) {
  return (dir == 0) ? a.dx : ((dir == 1) ? a.dy : a.dz);
}
KOKKOS_INLINE_FUNCTION Real PolyC4(const Real xi) { return dyngr::PolyC4Visc(xi); }

//----------------------------------------------------------------------------------------
//! 1D radial dual number (val, dr) for exact analytical disk pressure gradient dP_eq/dr.
struct Dual1 {
  Real v, dr;
  KOKKOS_INLINE_FUNCTION Dual1() : v(0.0), dr(0.0) {}
  KOKKOS_INLINE_FUNCTION explicit Dual1(Real val) : v(val), dr(0.0) {}
  KOKKOS_INLINE_FUNCTION Dual1(Real val, Real deriv) : v(val), dr(deriv) {}
};

KOKKOS_INLINE_FUNCTION Dual1 operator+(const Dual1 &a, const Dual1 &b) {
  return Dual1(a.v + b.v, a.dr + b.dr);
}
KOKKOS_INLINE_FUNCTION Dual1 operator-(const Dual1 &a, const Dual1 &b) {
  return Dual1(a.v - b.v, a.dr - b.dr);
}
KOKKOS_INLINE_FUNCTION Dual1 operator*(const Dual1 &a, const Dual1 &b) {
  return Dual1(a.v * b.v, a.dr * b.v + a.v * b.dr);
}
KOKKOS_INLINE_FUNCTION Dual1 operator/(const Dual1 &a, const Dual1 &b) {
  const Real ib = 1.0 / b.v;
  return Dual1(a.v * ib, (a.dr * b.v - a.v * b.dr) * ib * ib);
}
KOKKOS_INLINE_FUNCTION Dual1 operator+(Real a, const Dual1 &b) { return Dual1(a) + b; }
KOKKOS_INLINE_FUNCTION Dual1 operator+(const Dual1 &a, Real b) { return a + Dual1(b); }
KOKKOS_INLINE_FUNCTION Dual1 operator-(Real a, const Dual1 &b) { return Dual1(a) - b; }
KOKKOS_INLINE_FUNCTION Dual1 operator-(const Dual1 &a, Real b) { return a - Dual1(b); }
KOKKOS_INLINE_FUNCTION Dual1 operator*(Real a, const Dual1 &b) { return Dual1(a) * b; }
KOKKOS_INLINE_FUNCTION Dual1 operator*(const Dual1 &a, Real b) { return a * Dual1(b); }
KOKKOS_INLINE_FUNCTION Dual1 operator/(Real a, const Dual1 &b) { return Dual1(a) / b; }
KOKKOS_INLINE_FUNCTION Dual1 operator/(const Dual1 &a, Real b) {
  const Real ib = 1.0 / b;
  return Dual1(a.v * ib, a.dr * ib);
}
KOKKOS_INLINE_FUNCTION Dual1 d1sqrt(const Dual1 &a) {
  const Real s = sqrt(fmax(a.v, 1.0e-300));
  const Real is = (a.v > 1.0e-300) ? (0.5 / s) : 0.0;
  return Dual1(s, a.dr * is);
}
KOKKOS_INLINE_FUNCTION Dual1 d1tanh(const Dual1 &a) {
  const Real th = tanh(a.v);
  return Dual1(th, (1.0 - th * th) * a.dr);
}
KOKKOS_INLINE_FUNCTION Dual1 d1pow(const Dual1 &a, Real p) {
  const Real pv = pow(fmax(a.v, 1.0e-300), p);
  const Real d = (a.v > 1.0e-300) ? (p * pv / a.v) : 0.0;
  return Dual1(pv, d * a.dr);
}
KOKKOS_INLINE_FUNCTION Dual1 d1exp(const Dual1 &a) {
  const Real ev = exp(a.v);
  return Dual1(ev, ev * a.dr);
}

//----------------------------------------------------------------------------------------
//! Plain POD parameters copied by value into device lambdas.
struct EmriDiskParams {
  Real mass_ratio;
  Real q_mass;
  Real m_tot;
  Real a1;
  Real r_orb;
  Real phi0;
  Real ecc;
  Real chi0;
  emri_geo::KerrEccTable ecc_tbl;
  Real omega_orb;
  Real t_orb;
  Real t_ramp_orbits;
  Real t_ramp;
  Real soft_1;
  Real soft_2;
  Real r_exc1;
  Real r_flux_exc1;
  Real r_hill;

  // Disk equilibrium parameters
  Real h_over_r;
  Real rho_scale;
  Real sigma_slope;
  Real r_edge;
  Real w_edge;
  Real r_cut;
  Real n_cut;
  Real r_isco;
  Real r_temp_soft;
  Real rho_cav;
  Real rho_atm;
  Real gamma_adi;
  Real dfloor;
  Real dexcise;
  Real texcise;
  bool bh_excise;

  // Viscosity, cooling, damping buffer & optional secondary sink
  Real visc_alpha;
  Real visc_nu0;
  Real beta_cool;
  Real r_damp;
  Real r_feed;
  Real r_outer;
  Real damp_rate;
  bool const_mdot_feed;
  bool sink_2_enable;
  Real sink_2_radius;
  Real sink_2_rate;
  int sink_2_mode;
  bool sink_diag_enable;
  bool radprof_enable;
  int radprof_nbin;
  Real radprof_rmin;
  Real radprof_rmax;
  int radprof_stride;

  // Dynamic AMR radii and target levels
  Real r_lev1;
  Real r_lev2;
  Real r_lev3;
  Real r_lev4;
  int bh1_level;
  int bh2_level;
  Real r_track1;
  Real r_track2;
  Real r_track1_l6;
  Real r_track2_l6;
  Real amr_hyst;
};

EmriDiskParams g_ed;

struct OrbitDualState {
  Dual4 m1, m2;
  Dual4 x1[3], v1[3];
  Dual4 x2[3], v2[3];
  Real phi;
  Real chi;
  Real r_rel;
  Real vr_rel;
};

//----------------------------------------------------------------------------------------
//! Exact circular or equatorial eccentric Kerr geodesic kinematics in ingoing
//! Kerr-Schild coordinates with optional C^4 mass-ratio ramp.
KOKKOS_INLINE_FUNCTION
void EvalOrbitDual(const EmriDiskParams &ed, const Real t, OrbitDualState &st) {
  Real f = 1.0, df = 0.0, d2f = 0.0;
  if (ed.q_mass <= 0.0) {
    f = 0.0;
  } else if (ed.t_ramp > 0.0) {
    if (t <= 0.0) {
      f = 0.0;
    } else if (t < ed.t_ramp) {
      const Real xi = t / ed.t_ramp;
      const Real omx = 1.0 - xi;
      const Real xi2 = xi * xi;
      const Real xi3 = xi2 * xi;
      const Real omx3 = omx * omx * omx;
      f = PolyC4(xi);
      df = 630.0 * (xi3 * xi) * (omx3 * omx) / ed.t_ramp;
      d2f = 2520.0 * xi3 * omx3 * (1.0 - 2.0 * xi) / (ed.t_ramp * ed.t_ramp);
    }
  }

  const Real q0 = ed.q_mass;
  const Real q = q0 * f;
  const Real dq = q0 * df;
  const Real d2q = q0 * d2f;

  const Real inv_1pq = 1.0 / (1.0 + q);
  const Real inv_1pq2 = inv_1pq * inv_1pq;
  const Real inv_1pq3 = inv_1pq2 * inv_1pq;

  // m1(t) = M_tot / (1 + q), m2(t) = M_tot * q / (1 + q)
  const Real m1_v = ed.m_tot * inv_1pq;
  const Real m1_dt = -ed.m_tot * dq * inv_1pq2;
  const Real m2_v = ed.m_tot * q * inv_1pq;
  const Real m2_dt = ed.m_tot * dq * inv_1pq2;
  st.m1 = Dual4(m1_v, m1_dt, 0.0, 0.0, 0.0);
  st.m2 = Dual4(m2_v, m2_dt, 0.0, 0.0, 0.0);

  if (ed.ecc > 0.0) {
    // Barycentric weights w1 = q/(1+q), w2 = 1/(1+q) and exact time derivatives
    const Real w1 = q * inv_1pq;
    const Real dw1 = dq * inv_1pq2;
    const Real d2w1 = (d2q * (1.0 + q) - 2.0 * dq * dq) * inv_1pq3;
    const Real w2 = inv_1pq;
    const Real dw2 = -dw1;
    const Real d2w2 = -d2w1;

    Real r_v = 0.0, dr_dt = 0.0, d2r_dt2 = 0.0;
    Real phi_ks = 0.0, dphi_dt = 0.0, d2phi_dt2 = 0.0, chi_unw = 0.0;
    Real xr = 0.0, yr = 0.0, vxr = 0.0, vyr = 0.0, axr = 0.0, ayr = 0.0;
    emri_geo::EvalKerrEccState(ed.ecc_tbl, t,
                               r_v, dr_dt, d2r_dt2,
                               phi_ks, dphi_dt, d2phi_dt2,
                               chi_unw, xr, yr, vxr, vyr, axr, ayr);
    st.phi = phi_ks;
    st.chi = chi_unw;
    st.r_rel = r_v;
    st.vr_rel = dr_dt;

    // x1 = -w1 * x_rel
    const Real x1x = -w1 * xr;
    const Real x1y = -w1 * yr;
    const Real v1x = -(dw1 * xr + w1 * vxr);
    const Real v1y = -(dw1 * yr + w1 * vyr);
    const Real a1x = -(d2w1 * xr + 2.0 * dw1 * vxr + w1 * axr);
    const Real a1y = -(d2w1 * yr + 2.0 * dw1 * vyr + w1 * ayr);
    st.x1[0] = Dual4(x1x, v1x, 0.0, 0.0, 0.0);
    st.x1[1] = Dual4(x1y, v1y, 0.0, 0.0, 0.0);
    st.x1[2] = Dual4(0.0);
    st.v1[0] = Dual4(v1x, a1x, 0.0, 0.0, 0.0);
    st.v1[1] = Dual4(v1y, a1y, 0.0, 0.0, 0.0);
    st.v1[2] = Dual4(0.0);

    // x2 = +w2 * x_rel
    const Real x2x = w2 * xr;
    const Real x2y = w2 * yr;
    const Real v2x = dw2 * xr + w2 * vxr;
    const Real v2y = dw2 * yr + w2 * vyr;
    const Real a2x = d2w2 * xr + 2.0 * dw2 * vxr + w2 * axr;
    const Real a2y = d2w2 * yr + 2.0 * dw2 * vyr + w2 * ayr;
    st.x2[0] = Dual4(x2x, v2x, 0.0, 0.0, 0.0);
    st.x2[1] = Dual4(x2y, v2y, 0.0, 0.0, 0.0);
    st.x2[2] = Dual4(0.0);
    st.v2[0] = Dual4(v2x, a2x, 0.0, 0.0, 0.0);
    st.v2[1] = Dual4(v2y, a2y, 0.0, 0.0, 0.0);
    st.v2[2] = Dual4(0.0);
    return;
  }

  // COM-frame radial distances r1 = R0 * q / (1 + q), r2 = R0 / (1 + q)
  const Real r1_v = ed.r_orb * q * inv_1pq;
  const Real dr1 = ed.r_orb * dq * inv_1pq2;
  const Real d2r1 = ed.r_orb * (d2q * (1.0 + q) - 2.0 * dq * dq) * inv_1pq3;

  const Real r2_v = ed.r_orb * inv_1pq;
  const Real dr2 = -dr1;
  const Real d2r2 = -d2r1;

  const Real phi = ed.phi0 + ed.omega_orb * t;
  st.phi = phi;
  st.chi = 0.0;
  st.r_rel = ed.r_orb;
  st.vr_rel = 0.0;
  const Real cp = cos(phi);
  const Real sp = sin(phi);
  const Real w = ed.omega_orb;
  const Real w2 = w * w;

  // x1 = -r1 * (cp, sp, 0)
  const Real x1x = -r1_v * cp;
  const Real x1y = -r1_v * sp;
  const Real v1x = -(dr1 * cp - r1_v * w * sp);
  const Real v1y = -(dr1 * sp + r1_v * w * cp);
  const Real a1x = -((d2r1 - r1_v * w2) * cp - 2.0 * dr1 * w * sp);
  const Real a1y = -((d2r1 - r1_v * w2) * sp + 2.0 * dr1 * w * cp);

  st.x1[0] = Dual4(x1x, v1x, 0.0, 0.0, 0.0);
  st.x1[1] = Dual4(x1y, v1y, 0.0, 0.0, 0.0);
  st.x1[2] = Dual4(0.0);
  st.v1[0] = Dual4(v1x, a1x, 0.0, 0.0, 0.0);
  st.v1[1] = Dual4(v1y, a1y, 0.0, 0.0, 0.0);
  st.v1[2] = Dual4(0.0);

  // x2 = +r2 * (cp, sp, 0)
  const Real x2x = r2_v * cp;
  const Real x2y = r2_v * sp;
  const Real v2x = dr2 * cp - r2_v * w * sp;
  const Real v2y = dr2 * sp + r2_v * w * cp;
  const Real a2x = (d2r2 - r2_v * w2) * cp - 2.0 * dr2 * w * sp;
  const Real a2y = (d2r2 - r2_v * w2) * sp + 2.0 * dr2 * w * cp;

  st.x2[0] = Dual4(x2x, v2x, 0.0, 0.0, 0.0);
  st.x2[1] = Dual4(x2y, v2y, 0.0, 0.0, 0.0);
  st.x2[2] = Dual4(0.0);
  st.v2[0] = Dual4(v2x, a2x, 0.0, 0.0, 0.0);
  st.v2[1] = Dual4(v2y, a2y, 0.0, 0.0, 0.0);
  st.v2[2] = Dual4(0.0);
}

//----------------------------------------------------------------------------------------
//! Evaluate boosted (optionally spinning and Plummer-softened) Kerr-Schild 4-metric
//! perturbation h_{mu nu} = 2 H l_mu l_nu as Dual4, plus rest-frame radius r_ks.
KOKKOS_INLINE_FUNCTION
void EvalSoftSksPert(const Dual4 xc[3], const Dual4 vc[3], const Dual4 &mc,
                     const Real chi_z, const Real soft, const Real x, const Real y,
                     const Real z, Dual4 h_munu[4][4], Dual4 &r_ks) {
  const Dual4 v2 = vc[0] * vc[0] + vc[1] * vc[1] + vc[2] * vc[2];
  const Dual4 one_mv2 = 1.0 - v2;
  const Dual4 gamma = 1.0 / dsqrt((one_mv2.v > 1.0e-12) ? one_mv2 : Dual4(1.0e-12));
  const Dual4 gfac = (gamma * gamma) / (gamma + 1.0);

  const Dual4 d[3] = {
    Dual4(x, 0.0, 1.0, 0.0, 0.0) - xc[0],
    Dual4(y, 0.0, 0.0, 1.0, 0.0) - xc[1],
    Dual4(z, 0.0, 0.0, 0.0, 1.0) - xc[2]
  };
  const Dual4 vd = vc[0] * d[0] + vc[1] * d[1] + vc[2] * d[2];
  Dual4 xb[3];
  for (int a = 0; a < 3; ++a) {
    // d[a] already encodes -xc[a] with exact dx_c/dt = vc[a], matching -gamma * vc * t.
    xb[a] = d[a] + gfac * vd * vc[a];
  }

  const Dual4 rho2 = xb[0] * xb[0] + xb[1] * xb[1] + xb[2] * xb[2];
  const Dual4 a_spin_z = mc * chi_z;
  const Dual4 a2 = a_spin_z * a_spin_z;
  const Dual4 soft2(soft * soft);

  Dual4 as(0.0);
  if (fabs(chi_z) > 1.0e-14 && mc.v > 0.0) {
    as = a_spin_z * xb[2];
    const Dual4 w = rho2 - a2 + soft2;
    const Dual4 disc = w * w + 4.0 * as * as;
    const Dual4 r2 = 0.5 * (w + dsqrt(disc));
    r_ks = dsqrt(r2 + soft2);
  } else {
    r_ks = dsqrt(rho2 + soft2);
  }

  const Dual4 r2p = r_ks * r_ks;
  const Dual4 H = (mc * r2p * r_ks) / (r2p * r2p + as * as);

  // Rest-frame spatial covector lbar_i (equals null covector outside soft core)
  const Dual4 axx[3] = {
    -a_spin_z * xb[1],
    a_spin_z * xb[0],
    Dual4(0.0)
  };
  const Dual4 denom = r2p + a2;
  const Dual4 spin_vec[3] = {Dual4(0.0), Dual4(0.0), a_spin_z};
  Dual4 lbar[3];
  for (int i = 0; i < 3; ++i) {
    lbar[i] = (r_ks * xb[i] - axx[i] + (as * spin_vec[i]) / r_ks) / denom;
  }

  // Lorentz boost covector lbar_mu = (1, lbar_i) to lab frame
  const Dual4 vl = vc[0] * lbar[0] + vc[1] * lbar[1] + vc[2] * lbar[2];
  Dual4 l4[4];
  l4[0] = gamma * (1.0 - vl);
  for (int i = 0; i < 3; ++i) {
    l4[1 + i] = lbar[i] + gfac * vl * vc[i] - gamma * vc[i];
  }

  const Dual4 twoH = 2.0 * H;
  for (int mu = 0; mu < 4; ++mu) {
    for (int nu = mu; nu < 4; ++nu) {
      const Dual4 val = twoH * l4[mu] * l4[nu];
      h_munu[mu][nu] = val;
      h_munu[nu][mu] = val;
    }
  }
}

//----------------------------------------------------------------------------------------
//! Evaluate exact Lorentz-boosted Plummer-softened Isotropic Schwarzschild 4-metric
//! perturbation h_{mu nu} = (A + B) U_mu U_nu + B eta_{mu nu} as Dual4, plus r_iso.
//! Rest-frame isotropic gauge has g_{0i} = 0 (time-reversal symmetric, zero O(q) KS
//! clock-tilt artifact in axisymmetric torque integrals) and exact Schwarzschild 1PN/GR.
KOKKOS_INLINE_FUNCTION
void EvalSoftIsoPert(const Dual4 xc[3], const Dual4 vc[3], const Dual4 &mc,
                     const Real soft, const Real x, const Real y, const Real z,
                     Dual4 h_munu[4][4], Dual4 &r_iso) {
  const Dual4 v2 = vc[0] * vc[0] + vc[1] * vc[1] + vc[2] * vc[2];
  const Dual4 one_mv2 = 1.0 - v2;
  const Dual4 gamma = 1.0 / dsqrt((one_mv2.v > 1.0e-12) ? one_mv2 : Dual4(1.0e-12));
  const Dual4 gfac = (gamma * gamma) / (gamma + 1.0);

  const Dual4 d[3] = {
    Dual4(x, 0.0, 1.0, 0.0, 0.0) - xc[0],
    Dual4(y, 0.0, 0.0, 1.0, 0.0) - xc[1],
    Dual4(z, 0.0, 0.0, 0.0, 1.0) - xc[2]
  };
  const Dual4 vd = vc[0] * d[0] + vc[1] * d[1] + vc[2] * d[2];
  Dual4 xb[3];
  for (int a = 0; a < 3; ++a) {
    xb[a] = d[a] + gfac * vd * vc[a];
  }

  const Dual4 rho2 = xb[0] * xb[0] + xb[1] * xb[1] + xb[2] * xb[2];
  const Dual4 soft2(soft * soft);
  r_iso = dsqrt(rho2 + soft2);

  const Dual4 phi = 0.5 * mc / r_iso;
  const Dual4 one_p = 1.0 + phi;
  const Dual4 op2 = one_p * one_p;
  const Dual4 A = (4.0 * phi) / op2;
  const Dual4 B = op2 * op2 - 1.0;
  const Dual4 AB = A + B;

  const Dual4 u_cov[4] = {-gamma, gamma * vc[0], gamma * vc[1], gamma * vc[2]};
  for (int mu = 0; mu < 4; ++mu) {
    for (int nu = mu; nu < 4; ++nu) {
      Dual4 val = AB * u_cov[mu] * u_cov[nu];
      if (mu == nu) {
        val += (mu == 0) ? (-B) : B;
      }
      h_munu[mu][nu] = val;
      h_munu[nu][mu] = val;
    }
  }
}

//----------------------------------------------------------------------------------------
//! Decompose superposed 4-metric Dual4 g_{mu nu} into exact 3+1 ADM fields.
KOKKOS_INLINE_FUNCTION
void Decompose4MetricToADM(const Dual4 g[4][4], Real &alpha_out, Real beta_u_out[3],
                           Real &psi4_out, Real g_dd_out[6], Real K_dd_out[6]) {
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  for (int a = 0; a < 3; ++a) {
    for (int b = a; b < 3; ++b) {
      g_dd_out[ix[a][b]] = g[1 + a][1 + b].v;
    }
  }

  const Real detg = adm::SpatialDet(g_dd_out[0], g_dd_out[1], g_dd_out[2],
                                    g_dd_out[3], g_dd_out[4], g_dd_out[5]);
  psi4_out = pow(fmax(detg, 1.0e-30), 1.0 / 3.0);

  Real guu[3][3];
  Real uxx, uxy, uxz, uyy, uyz, uzz;
  adm::SpatialInv(1.0 / fmax(detg, 1.0e-30),
                  g_dd_out[0], g_dd_out[1], g_dd_out[2],
                  g_dd_out[3], g_dd_out[4], g_dd_out[5],
                  &uxx, &uxy, &uxz, &uyy, &uyz, &uzz);
  guu[0][0] = uxx; guu[0][1] = uxy; guu[0][2] = uxz;
  guu[1][0] = uxy; guu[1][1] = uyy; guu[1][2] = uyz;
  guu[2][0] = uxz; guu[2][1] = uyz; guu[2][2] = uzz;

  const Real beta_d[3] = {g[0][1].v, g[0][2].v, g[0][3].v};
  Real b2 = 0.0;
  for (int i = 0; i < 3; ++i) {
    Real bi = 0.0;
    for (int j = 0; j < 3; ++j) {
      bi += guu[i][j] * beta_d[j];
    }
    beta_u_out[i] = bi;
    b2 += beta_d[i] * bi;
  }

  alpha_out = sqrt(fmax(b2 - g[0][0].v, 1.0e-12));

  // Christoffel symbols of 3-metric using exact Dual4 spatial derivatives
  Real Gam_udd[3][3][3];
  for (int c = 0; c < 3; ++c) {
    for (int a = 0; a < 3; ++a) {
      for (int b = a; b < 3; ++b) {
        Real s = 0.0;
        for (int e = 0; e < 3; ++e) {
          const Real dg_bae = dpart(g[1 + b][1 + e], a);
          const Real dg_abe = dpart(g[1 + a][1 + e], b);
          const Real dg_eab = dpart(g[1 + a][1 + b], e);
          s += 0.5 * guu[c][e] * (dg_bae + dg_abe - dg_eab);
        }
        Gam_udd[c][a][b] = s;
        Gam_udd[c][b][a] = s;
      }
    }
  }

  // Exact extrinsic curvature K_ij = (D_i beta_j + D_j beta_i - dt gamma_ij) / (2 alpha)
  const Real ialp2 = 0.5 / alpha_out;
  for (int a = 0; a < 3; ++a) {
    for (int b = a; b < 3; ++b) {
      Real db = dpart(g[0][1 + b], a) + dpart(g[0][1 + a], b) - g[1 + a][1 + b].dt;
      for (int e = 0; e < 3; ++e) {
        db -= 2.0 * Gam_udd[e][a][b] * beta_d[e];
      }
      K_dd_out[ix[a][b]] = ialp2 * db;
    }
  }
}

//----------------------------------------------------------------------------------------
//! Exact relativistic equatorial disk radial profile (rho_eq, T_eq, P_eq, G_p = dP/(rho h dr)).
KOKKOS_INLINE_FUNCTION
void EvalDiskProfile(const EmriDiskParams &ed, const Real r_cyl, Real &rho_eq, Real &t_eq,
                     Real &p_eq, Real &g_p) {
  const Real r_eval = fmax(r_cyl, 0.5 * ed.m_tot);
  const Dual1 rd(r_eval, 1.0);
  const Dual1 reff = d1sqrt(rd * rd + ed.r_temp_soft * ed.r_temp_soft);
  const Dual1 td = (1.0 / ed.gamma_adi) * (ed.h_over_r * ed.h_over_r) * (ed.m_tot / reff);

  Dual1 rho_tot;
  if (ed.r_cut > 0.0) {
    // Power-law disk with inner exponential cutoff exp(-(r_cut/r)^n_cut) between horizon and ISCO
    const Dual1 rho_pl = ed.rho_scale * d1pow(reff / ed.r_orb, -ed.sigma_slope);
    const Dual1 u_cut = d1pow(Dual1(ed.r_cut) / rd, ed.n_cut);
    const Dual1 f_cut = (u_cut.v > 60.0) ? Dual1(0.0, 0.0) : d1exp(Dual1(0.0) - u_cut);
    rho_tot = rho_pl * f_cut;
  } else if (ed.r_edge <= 0.0) {
    // Pure planet-disk power-law profile extending smoothly to the center (no inner cutoff)
    rho_tot = ed.rho_scale * d1pow(reff / ed.r_orb, -ed.sigma_slope);
  } else {
    const Dual1 xi = (rd - ed.r_edge) / ed.w_edge;
    const Dual1 f_in = 0.5 * (1.0 + d1tanh(xi));
    const Dual1 rho_c = ed.rho_cav * d1pow(rd / ed.r_edge, -1.5);
    const Dual1 rho_d = ed.rho_scale * d1pow(rd / ed.r_orb, -ed.sigma_slope);
    rho_tot = rho_c * (1.0 - f_in) + rho_d * f_in;
  }
  if (rho_tot.v < ed.rho_atm) {
    rho_tot = Dual1(ed.rho_atm, 0.0);
  }
  const Dual1 pd = rho_tot * td;
  const Real h_eq = 1.0 + (ed.gamma_adi / (ed.gamma_adi - 1.0)) * td.v;

  rho_eq = rho_tot.v;
  t_eq = td.v;
  p_eq = pd.v;
  g_p = pd.dr / (fmax(rho_eq * h_eq, 1.0e-30));
}

//----------------------------------------------------------------------------------------
//! Exact relativistic equilibrium state (rho_eq, P_eq, normal-frame velocity u_tilde_eq)
//! in the primary BH's Kerr-Schild coordinates at (x, y, 0).
KOKKOS_INLINE_FUNCTION
void EvalDiskEquilibrium(const EmriDiskParams &ed, const Real x, const Real y,
                         const Real beta_u_local[3], Real &rho_eq, Real &p_eq,
                         Real u_tilde_eq[3]) {
  const Real rad = sqrt(x * x + y * y);
  Real t_eq = 0.0, g_p = 0.0;
  EvalDiskProfile(ed, rad, rho_eq, t_eq, p_eq, g_p);

  const Real m = ed.m_tot;
  const Real a = m * ed.a1;
  const Real a2 = a * a;
  const Real r_bl = sqrt(fmax(rad * rad - a2, 1.0e-12));

  const Real r_trans_hi = (ed.r_cut > 0.0) ? ed.r_isco : (ed.r_isco + 0.5 * m);
  const Real r_plug = (ed.r_cut > 0.0) ? (2.0 * m) : (2.5 * m);

  Real w_taper = 1.0;
  Real r_orb_eval = r_bl;
  Real x_eval = x, y_eval = y;
  Real beta_eval[3] = {beta_u_local[0], beta_u_local[1], beta_u_local[2]};

  // Convert dP/dR (Kerr-Schild cylindrical R) to dP/dr_BL via dR/dr_BL = r_BL / R
  // (identically 1 for Schwarzschild a1 = 0).
  Real rad_for_gp = rad;
  if (r_bl < r_trans_hi) {
    const Real zeta = fmin(1.0, fmax(0.0, (r_bl - r_plug) / fmax(r_trans_hi - r_plug, 1.0e-6)));
    w_taper = PolyC4(zeta);
    if (w_taper <= 0.0) {
      u_tilde_eq[0] = 0.0;
      u_tilde_eq[1] = 0.0;
      u_tilde_eq[2] = 0.0;
      return;
    }
    r_orb_eval = r_trans_hi;
    const Real rad_eval = sqrt(r_orb_eval * r_orb_eval + a2);
    rad_for_gp = rad_eval;
    const Real inv_rad = 1.0 / fmax(rad, 1.0e-12);
    x_eval = x * rad_eval * inv_rad;
    y_eval = y * rad_eval * inv_rad;

    Real rho_tmp, t_tmp, p_tmp;
    EvalDiskProfile(ed, rad_eval, rho_tmp, t_tmp, p_tmp, g_p);

    // Local Kerr-Schild shift at (x_eval, y_eval, 0) for seamless transition across r_isco
    const Real f_ks = 2.0 * m / r_orb_eval;
    const Real denom_ks = r_orb_eval * r_orb_eval + a2;
    const Real l1 = (r_orb_eval * x_eval + a * y_eval) / denom_ks;
    const Real l2 = (r_orb_eval * y_eval - a * x_eval) / denom_ks;
    const Real alp2_ks = 1.0 / (1.0 + f_ks);
    beta_eval[0] = f_ks * alp2_ks * l1;
    beta_eval[1] = f_ks * alp2_ks * l2;
    beta_eval[2] = 0.0;
  }
  // Exact Boyer-Lindquist radial pressure gradient factor: dP/dr_BL = (r_BL / R) dP/dR
  g_p *= r_orb_eval / fmax(rad_for_gp, 1.0e-12);

  // Exact Boyer-Lindquist equatorial metric and radial derivatives at r_orb_eval
  const Real inv_r = 1.0 / r_orb_eval;
  const Real inv_r2 = inv_r * inv_r;
  const Real g_tt = -(1.0 - 2.0 * m * inv_r);
  const Real g_tp = -2.0 * m * a * inv_r;
  const Real g_pp = r_orb_eval * r_orb_eval + a2 + 2.0 * m * a2 * inv_r;

  const Real dg_tt = -2.0 * m * inv_r2;
  const Real dg_tp = +2.0 * m * a * inv_r2;
  const Real dg_pp = 2.0 * r_orb_eval - 2.0 * m * a2 * inv_r2;

  // Radial force balance: A Omega^2 + 2 B Omega + C = 0
  // where 0.5 * (g_tt' + 2 Omega g_tp' + Omega^2 g_pp') + G_p * (g_tt + 2 Omega g_tp + Omega^2 g_pp) = 0
  const Real A = 0.5 * dg_pp + g_p * g_pp;
  const Real B = 0.5 * dg_tp + g_p * g_tp;
  const Real C = 0.5 * dg_tt + g_p * g_tt;
  const Real disc = fmax(B * B - A * C, 0.0);
  const Real omega = (-B + sqrt(disc)) / A;

  const Real norm_neg = fmax(-(g_tt + 2.0 * omega * g_tp + omega * omega * g_pp), 1.0e-8);
  const Real ut = 1.0 / sqrt(norm_neg);
  Real vr_visc = 0.0;
  if (ed.visc_nu0 > 0.0 || ed.visc_alpha > 0.0) {
    const Real r_eff_v = sqrt(r_orb_eval * r_orb_eval + ed.r_temp_soft * ed.r_temp_soft);
    const Real nu_eq = (ed.visc_nu0 > 0.0)
        ? ed.visc_nu0
        : (ed.visc_alpha * ed.h_over_r * ed.h_over_r * sqrt(ed.m_tot * r_eff_v));
    const Real s_nu = (ed.visc_nu0 > 0.0) ? 0.0 : 0.5;
    vr_visc = -3.0 * nu_eq * fmax(0.5 + s_nu - ed.sigma_slope, 0.0) /
              (fmax(r_orb_eval, 2.0 * m) * ut);
  }
  const Real inv_re = 1.0 / fmax(sqrt(x_eval * x_eval + y_eval * y_eval), 1.0e-12);
  const Real ux_ks = (-y_eval * omega + x_eval * inv_re * vr_visc) * ut;
  const Real uy_ks = ( x_eval * omega + y_eval * inv_re * vr_visc) * ut;

  u_tilde_eq[0] = w_taper * (ux_ks + ut * beta_eval[0]);
  u_tilde_eq[1] = w_taper * (uy_ks + ut * beta_eval[1]);
  u_tilde_eq[2] = 0.0;
}

//----------------------------------------------------------------------------------------
//! Update ADM fields and moving BH1 horizon/FOFC excision masks at time pmbp->padm->adm_time.
void SetADMVariablesEmriDisk(MeshBlockPack *pmbp) {
  const EmriDiskParams ed = g_ed;
  const Real t = pmbp->padm->adm_time;

  OrbitDualState st;
  EvalOrbitDual(ed, t, st);
  if (pmbp->pdyngr != nullptr && pmbp->pdyngr->HasViscIS()) {
    pmbp->pdyngr->SetViscBH1(st.x1[0].v, st.x1[1].v, st.m1.v);
  }

  auto &adm = pmbp->padm->adm;
  auto &size = pmbp->pmb->mb_size;
  auto &indcs = pmbp->pmesh->mb_indcs;
  const int ng = indcs.ng;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmb = pmbp->nmb_thispack;
  const int n1 = indcs.nx1 + 2 * ng;
  const int n2 = (indcs.nx2 > 1) ? (indcs.nx2 + 2 * ng) : 1;
  const int n3 = (indcs.nx3 > 1) ? (indcs.nx3 + 2 * ng) : 1;

  const bool do_excise = pmbp->pcoord->coord_data.bh_excise && ed.bh_excise;
  auto exc_floor = pmbp->pcoord->excision_floor;
  auto exc_flux = pmbp->pcoord->excision_flux;

  par_for("emri_disk_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real &x1min = size.d_view(m).x1min;
    const Real &x1max = size.d_view(m).x1max;
    const Real x1v = CellCenterX(i - is, indcs.nx1, x1min, x1max);

    const Real &x2min = size.d_view(m).x2min;
    const Real &x2max = size.d_view(m).x2max;
    const Real x2v = CellCenterX(j - js, indcs.nx2, x2min, x2max);

    const Real &x3min = size.d_view(m).x3min;
    const Real &x3max = size.d_view(m).x3max;
    const Real x3v = (indcs.nx3 > 1) ? CellCenterX(k - ks, indcs.nx3, x3min, x3max) : 0.0;

    Dual4 g[4][4];
    for (int mu = 0; mu < 4; ++mu) {
      for (int nu = 0; nu < 4; ++nu) {
        g[mu][nu] = (mu == nu) ? Dual4((mu == 0) ? -1.0 : 1.0) : Dual4(0.0);
      }
    }

    Dual4 h1[4][4], r_ks1;
    EvalSoftSksPert(st.x1, st.v1, st.m1, ed.a1, ed.soft_1, x1v, x2v, x3v, h1, r_ks1);
    for (int mu = 0; mu < 4; ++mu) {
      for (int nu = 0; nu < 4; ++nu) {
        g[mu][nu] += h1[mu][nu];
      }
    }

    if (st.m2.v > 0.0) {
      Dual4 h2[4][4], r_ks2;
      EvalSoftIsoPert(st.x2, st.v2, st.m2, ed.soft_2, x1v, x2v, x3v, h2, r_ks2);
      for (int mu = 0; mu < 4; ++mu) {
        for (int nu = 0; nu < 4; ++nu) {
          g[mu][nu] += h2[mu][nu];
        }
      }
    }

    Real alpha_v = 1.0, psi4_v = 1.0;
    Real beta_u[3], g_dd[6], K_dd[6];
    Decompose4MetricToADM(g, alpha_v, beta_u, psi4_v, g_dd, K_dd);

    adm.alpha(m, k, j, i) = alpha_v;
    adm.beta_u(m, 0, k, j, i) = beta_u[0];
    adm.beta_u(m, 1, k, j, i) = beta_u[1];
    adm.beta_u(m, 2, k, j, i) = beta_u[2];
    adm.psi4(m, k, j, i) = psi4_v;

    adm.g_dd(m, 0, 0, k, j, i) = g_dd[0];
    adm.g_dd(m, 0, 1, k, j, i) = g_dd[1];
    adm.g_dd(m, 0, 2, k, j, i) = g_dd[2];
    adm.g_dd(m, 1, 1, k, j, i) = g_dd[3];
    adm.g_dd(m, 1, 2, k, j, i) = g_dd[4];
    adm.g_dd(m, 2, 2, k, j, i) = g_dd[5];

    adm.vK_dd(m, 0, 0, k, j, i) = K_dd[0];
    adm.vK_dd(m, 0, 1, k, j, i) = K_dd[1];
    adm.vK_dd(m, 0, 2, k, j, i) = K_dd[2];
    adm.vK_dd(m, 1, 1, k, j, i) = K_dd[3];
    adm.vK_dd(m, 1, 2, k, j, i) = K_dd[4];
    adm.vK_dd(m, 2, 2, k, j, i) = K_dd[5];

    if (do_excise) {
      exc_floor(m, k, j, i) = (r_ks1.v <= ed.r_exc1 * st.m1.v);
      exc_flux(m, k, j, i) = (r_ks1.v <= ed.r_flux_exc1 * st.m1.v);
    }
  });
}

//----------------------------------------------------------------------------------------
//! Evaluate secondary BH2 background 4-velocity U_2^mu and covector U_{2 mu}
//! normalized in the primary Kerr-Schild background metric g^{(1)}_{mu nu}(x_2).
KOKKOS_INLINE_FUNCTION
void EvalBH2FourVel(const EmriDiskParams &ed, const OrbitDualState &st,
                    Real U2_u[4], Real U2_d[4]) {
  Dual4 h1[4][4], r1_dummy;
  EvalSoftSksPert(st.x1, st.v1, st.m1, ed.a1, ed.soft_1,
                  st.x2[0].v, st.x2[1].v, 0.0, h1, r1_dummy);
  Real g1[4][4];
  for (int mu = 0; mu < 4; ++mu) {
    for (int nu = 0; nu < 4; ++nu) {
      g1[mu][nu] = h1[mu][nu].v + ((mu == nu) ? ((mu == 0) ? -1.0 : 1.0) : 0.0);
    }
  }
  const Real v4[4] = {1.0, st.v2[0].v, st.v2[1].v, 0.0};
  Real norm_neg = 0.0;
  for (int mu = 0; mu < 4; ++mu) {
    for (int nu = 0; nu < 4; ++nu) {
      norm_neg -= g1[mu][nu] * v4[mu] * v4[nu];
    }
  }
  const Real u2t = 1.0 / sqrt(fmax(norm_neg, 1.0e-8));
  for (int mu = 0; mu < 4; ++mu) {
    U2_u[mu] = u2t * v4[mu];
  }
  for (int mu = 0; mu < 4; ++mu) {
    Real val = 0.0;
    for (int nu = 0; nu < 4; ++nu) {
      val += g1[mu][nu] * U2_u[nu];
    }
    U2_d[mu] = val;
  }
}

//----------------------------------------------------------------------------------------
//! Shared 4D-covariant isentropic secondary sink helper (mode=0: covariant isentropic;
//! mode=1: torque-free comparison).
//! Pass bdt > 0 for step-integrated update in source terms; bdt <= 0 for instantaneous rate.
KOKKOS_INLINE_FUNCTION
bool EvalSink2Rates(const EmriDiskParams &ed, const OrbitDualState &st,
                    const Real U2_u[4], const Real U2_d[4],
                    const Real x1v, const Real x2v,
                    const Real g00, const Real g01, const Real g02,
                    const Real g11, const Real g12, const Real g22,
                    const Real alpha, const Real bx, const Real by, const Real bz,
                    const Real rho, const Real ux, const Real uy, const Real uz,
                    const Real press, const Real u_cov[3], const Real W,
                    const Real vol, const Real gm1, const Real bdt,
                    Real &dD, Real &dSx, Real &dSy, Real &dSz, Real &dTau,
                    Real &dm2_grav, Real &f_drain_out,
                    Real &vx_star, Real &vy_star,
                    Real &u2hat_dx, Real &u2hat_dy,
                    Real &u0_cov_out, Real &u2hat_d0_out) {
  dD = 0.0;
  dSx = 0.0;
  dSy = 0.0;
  dSz = 0.0;
  dTau = 0.0;
  dm2_grav = 0.0;
  f_drain_out = 0.0;
  vx_star = 0.0;
  vy_star = 0.0;
  u2hat_dx = U2_d[1];
  u2hat_dy = U2_d[2];
  u0_cov_out = 0.0;
  u2hat_d0_out = U2_d[0];
  if (!ed.sink_2_enable || st.m2.v <= 0.0 || ed.sink_2_radius <= 0.0) return false;
  const Real dx2 = x1v - st.x2[0].v;
  const Real dy2 = x2v - st.x2[1].v;
  const Real u2_dot_dx = U2_d[1] * dx2 + U2_d[2] * dy2;
  const Real r_perp2_sq = g00 * dx2 * dx2 + 2.0 * g01 * dx2 * dy2 + g11 * dy2 * dy2 +
                          u2_dot_dx * u2_dot_dx;
  const Real r_perp2 = sqrt(fmax(r_perp2_sq, 0.0));
  const Real rho_sink_floor = 10.0 * ed.dfloor;
  if (r_perp2 >= ed.sink_2_radius || rho <= rho_sink_floor) return false;

  const Real qrad = r_perp2 / ed.sink_2_radius;
  const Real w_s = (1.0 - qrad * qrad) * (1.0 - qrad * qrad);
  // Proper-time drainage rate lambda_s mapped to coordinate time by alpha / W
  const Real g_sink_coord = (alpha / fmax(W, 1.0)) * ed.sink_2_rate * ed.omega_orb * w_s;
  const Real excess_frac = 1.0 - rho_sink_floor / rho;
  Real fac = (bdt > 0.0) ? (excess_frac * (1.0 - exp(-g_sink_coord * bdt)))
                         : (excess_frac * g_sink_coord);
  if (bdt > 0.0) {
    fac = fmin(fac, 0.5 * excess_frac);
  }
  f_drain_out = fac;

  const Real vx = alpha * ux / W - bx;
  const Real vy = alpha * uy / W - by;
  const Real vz = alpha * uz / W - bz;
  Real vx_s = vx, vy_s = vy, vz_s = vz;
  Real u_cov_s[3] = {u_cov[0], u_cov[1], u_cov[2]};
  Real W_s = W;

  const Real r2 = sqrt(dx2 * dx2 + dy2 * dy2);
  if (ed.sink_2_mode == 1 && r2 > 1.0e-12) {
    const Real phix = -dy2 / r2;
    const Real phiy = dx2 / r2;
    const Real dvphi = (vx - st.v2[0].v) * phix + (vy - st.v2[1].v) * phiy;
    vx_s = vx - dvphi * phix;
    vy_s = vy - dvphi * phiy;
    vz_s = vz;

    const Real ialp = 1.0 / fmax(alpha, 1.0e-12);
    Real vbx = (vx_s + bx) * ialp;
    Real vby = (vy_s + by) * ialp;
    Real vbz = (vz_s + bz) * ialp;
    Real vb2 = g00 * vbx * vbx + 2.0 * g01 * vbx * vby + 2.0 * g02 * vbx * vbz +
               g11 * vby * vby + 2.0 * g12 * vby * vbz + g22 * vbz * vbz;
    if (vb2 > 0.90) {
      const Real scl = sqrt(0.90 / vb2);
      vbx *= scl;
      vby *= scl;
      vbz *= scl;
      vb2 = 0.90;
    }
    W_s = 1.0 / sqrt(fmax(1.0 - vb2, 1.0e-6));
    const Real utx = W_s * vbx;
    const Real uty = W_s * vby;
    const Real utz = W_s * vbz;
    u_cov_s[0] = g00 * utx + g01 * uty + g02 * utz;
    u_cov_s[1] = g01 * utx + g11 * uty + g12 * utz;
    u_cov_s[2] = g02 * utx + g12 * uty + g22 * utz;
  }

  const Real h_cur = 1.0 + (ed.gamma_adi / gm1) * (press / fmax(rho, 1.0e-30));
  const Real u0_cov = -alpha * W + bx * u_cov[0] + by * u_cov[1] + bz * u_cov[2];

  // Locally normalize secondary reference four-velocity in full local metric g_{mu nu}(x)
  // so Gamma_rel = -Uhat_2^mu u_mu >= 1 without clamping and comoving offset vanishes to 1e-16.
  const Real b_d[3] = {
    g00 * bx + g01 * by + g02 * bz,
    g01 * bx + g11 * by + g12 * bz,
    g02 * bx + g12 * by + g22 * bz
  };
  const Real g00_4 = -alpha * alpha + bx * b_d[0] + by * b_d[1] + bz * b_d[2];
  const Real V0 = g00_4 * U2_u[0] + b_d[0] * U2_u[1] + b_d[1] * U2_u[2] + b_d[2] * U2_u[3];
  const Real V1 = b_d[0] * U2_u[0] + g00 * U2_u[1] + g01 * U2_u[2] + g02 * U2_u[3];
  const Real V2 = b_d[1] * U2_u[0] + g01 * U2_u[1] + g11 * U2_u[2] + g12 * U2_u[3];
  const Real V3 = b_d[2] * U2_u[0] + g02 * U2_u[1] + g12 * U2_u[2] + g22 * U2_u[3];
  const Real neg_norm = fmax(-(U2_u[0] * V0 + U2_u[1] * V1 + U2_u[2] * V2 + U2_u[3] * V3), 1.0e-12);
  const Real inv_n = 1.0 / sqrt(neg_norm);
  const Real u2hat_u[4] = {inv_n * U2_u[0], inv_n * U2_u[1], inv_n * U2_u[2], inv_n * U2_u[3]};
  u2hat_dx = inv_n * V1;
  u2hat_dy = inv_n * V2;
  u0_cov_out = u0_cov;
  u2hat_d0_out = inv_n * V0;
  const Real gamma_rel = -(u2hat_u[0] * u0_cov + u2hat_u[1] * u_cov[0] +
                           u2hat_u[2] * u_cov[1] + u2hat_u[3] * u_cov[2]);

  // Exact 4D-covariant isentropic source law:
  //   nabla_mu(rho u^mu) = -lambda_s rho,  nabla_mu T^{mu nu} = -lambda_s rho h u^nu.
  // Identical algebraic structure for both finite substep (bdt > 0) and instantaneous
  // diagnostics (bdt <= 0), guaranteeing exact flux-balance closure and zero comoving offset.
  dD = vol * fac * rho * W;
  dSx = dD * h_cur * u_cov_s[0];
  dSy = dD * h_cur * u_cov_s[1];
  dSz = dD * h_cur * u_cov_s[2];
  dTau = (ed.sink_2_mode == 0) ? (dD * (h_cur * W_s - 1.0))
                               : (dD * (h_cur * W_s - 1.0) - vol * fac * press);
  dm2_grav = gamma_rel * dD * h_cur;
  vx_star = vx_s;
  vy_star = vy_s;
  return true;
}

//----------------------------------------------------------------------------------------
//! Shared GR + Newtonian gravitational force and exact Killing Lie-derivative torque
//! densities from secondary perturbation h^{(2)}_{mu nu} (including viscous stress Pi^{mu nu}).
KOKKOS_INLINE_FUNCTION
void EvalGRGravForce2(const EmriDiskParams &ed, const OrbitDualState &st,
                      const Real x1v, const Real x2v,
                      const Real sdetg, const Real alpha,
                      const Real bx, const Real by, const Real bz,
                      const Real uxx, const Real uxy, const Real uxz,
                      const Real uyy, const Real uyz, const Real uzz,
                      const Real rho, const Real ux, const Real uy, const Real uz,
                      const Real press, const Real W, const Real h_ent,
                      const Real Pi4[4][4],
                      Real &fx_gas, Real &fy_gas,
                      Real &dT_bh2, Real &dT_gas_extract, Real &dT_newt,
                      Real &dP_bh2, Real &dP_gas_extract, Real &dP_newt) {
  fx_gas = 0.0;
  fy_gas = 0.0;
  dT_bh2 = 0.0;
  dT_gas_extract = 0.0;
  dT_newt = 0.0;
  dP_bh2 = 0.0;
  dP_gas_extract = 0.0;
  dP_newt = 0.0;
  if (st.m2.v <= 0.0) return;

  const Real u0 = W / alpha;
  const Real u4[4] = {u0, ux - u0 * bx, uy - u0 * by, uz - u0 * bz};
  const Real ialp2 = 1.0 / (alpha * alpha);
  const Real gu[4][4] = {
    {-ialp2, bx * ialp2, by * ialp2, bz * ialp2},
    {bx * ialp2, uxx - bx * bx * ialp2, uxy - bx * by * ialp2, uxz - bx * bz * ialp2},
    {by * ialp2, uxy - by * bx * ialp2, uyy - by * by * ialp2, uyz - by * bz * ialp2},
    {bz * ialp2, uxz - bz * bx * ialp2, uyz - bz * by * ialp2, uzz - bz * bz * ialp2}
  };
  const Real rhoh_loc = rho * h_ent;
  Real T4[4][4];
  for (int mu = 0; mu < 4; ++mu) {
    for (int nu = mu; nu < 4; ++nu) {
      const Real tv = rhoh_loc * u4[mu] * u4[nu] + press * gu[mu][nu] + Pi4[mu][nu];
      T4[mu][nu] = tv;
      T4[nu][mu] = tv;
    }
  }

  Dual4 h2[4][4], r_ks2;
  EvalSoftIsoPert(st.x2, st.v2, st.m2, ed.soft_2, x1v, x2v, 0.0, h2, r_ks2);

  const Real vol4 = 0.5 * alpha * sdetg;
  Real p2_dt = 0.0;
  for (int mu = 0; mu < 4; ++mu) {
    for (int nu = 0; nu < 4; ++nu) {
      fx_gas += vol4 * T4[mu][nu] * h2[mu][nu].dx;
      fy_gas += vol4 * T4[mu][nu] * h2[mu][nu].dy;
      p2_dt += vol4 * T4[mu][nu] * h2[mu][nu].dt;
    }
  }

  // Exact azimuthal Killing Lie-derivative rotation term for h^{(2)}:
  //   2 * T^{mu nu} * h^{(2)}_{lambda nu} * d_mu xi^lambda = 2 * sum_nu (T^{1 nu} h_{2 nu} - T^{2 nu} h_{1 nu})
  Real rot_sum = 0.0;
  for (int nu = 0; nu < 4; ++nu) {
    rot_sum += 2.0 * (T4[1][nu] * h2[2][nu].v - T4[2][nu] * h2[1][nu].v);
  }

  dT_bh2 = -(st.x2[0].v * fy_gas - st.x2[1].v * fx_gas);
  dT_gas_extract = -(x1v * fy_gas - x2v * fx_gas) - vol4 * rot_sum;
  dP_bh2 = -(st.v2[0].v * fx_gas + st.v2[1].v * fy_gas);
  dP_gas_extract = p2_dt;

  // Include exact barycentric primary reflex Killing terms for h^{(1)}
  // whenever BH1 is displaced from the origin (q > 0), closing Killing balance exactly.
  if (st.m1.v > 0.0 && (st.x1[0].v * st.x1[0].v + st.x1[1].v * st.x1[1].v) > 1.0e-24) {
    Dual4 h1[4][4], r_ks1;
    EvalSoftSksPert(st.x1, st.v1, st.m1, ed.a1, ed.soft_1, x1v, x2v, 0.0, h1, r_ks1);
    Real f1x = 0.0, f1y = 0.0, p1_dt = 0.0;
    for (int mu = 0; mu < 4; ++mu) {
      for (int nu = 0; nu < 4; ++nu) {
        f1x += vol4 * T4[mu][nu] * h1[mu][nu].dx;
        f1y += vol4 * T4[mu][nu] * h1[mu][nu].dy;
        p1_dt += vol4 * T4[mu][nu] * h1[mu][nu].dt;
      }
    }
    Real rot1_sum = 0.0;
    for (int nu = 0; nu < 4; ++nu) {
      rot1_sum += 2.0 * (T4[1][nu] * h1[2][nu].v - T4[2][nu] * h1[1][nu].v);
    }
    dT_gas_extract -= (x1v * f1y - x2v * f1x) + vol4 * rot1_sum;
    dP_gas_extract += p1_dt;
  }

  const Real dx2 = x1v - st.x2[0].v;
  const Real dy2 = x2v - st.x2[1].v;
  const Real r2 = sqrt(dx2 * dx2 + dy2 * dy2);
  const Real r_soft2 = sqrt(r2 * r2 + ed.soft_2 * ed.soft_2);
  const Real inv_rsoft3 = 1.0 / (r_soft2 * r_soft2 * r_soft2);
  const Real D_cons = sdetg * rho * W;
  dT_newt = D_cons * st.m2.v * (st.x2[0].v * x2v - st.x2[1].v * x1v) * inv_rsoft3;
  dP_newt = D_cons * st.m2.v * (st.v2[0].v * dx2 + st.v2[1].v * dy2) * inv_rsoft3;
}

//----------------------------------------------------------------------------------------
//----------------------------------------------------------------------------------------
//! Strictly non-negative 2D shear-viscous dissipation rate Pi_{ij} d_j v_i >= 0.
KOKKOS_INLINE_FUNCTION
Real EvalViscDiss2D(const Real eta_f, const Real ux_x, const Real uy_x,
                    const Real ux_y, const Real uy_y) {
  const Real d_xy = uy_x + ux_y;
  const Real d_diff = ux_x - uy_y;
  return eta_f * ((2.0 / 3.0) * (ux_x * ux_x + uy_y * uy_y + d_diff * d_diff) + d_xy * d_xy);
}

//----------------------------------------------------------------------------------------
//! User source terms: covariant beta-cooling, outer wave-damping sponge, optional sink_2.
void EmriDisk2DSrcTerms(Mesh *pm, const Real bdt) {
  if (bdt <= 0.0) return;
  const EmriDiskParams ed = g_ed;
  MeshBlockPack *pmbp = pm->pmb_pack;
  const Real t = pmbp->padm->adm_time;

  OrbitDualState st;
  EvalOrbitDual(ed, t, st);

  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmbp->nmb_thispack;
  auto &size = pmbp->pmb->mb_size;

  auto &w0 = pmbp->pmhd->w0;
  auto &u0 = pmbp->pmhd->u0;
  auto &adm = pmbp->padm->adm;
  auto exc_floor = pmbp->pcoord->excision_floor;
  const bool check_exc = pmbp->pcoord->coord_data.bh_excise;
  const Real gm1 = ed.gamma_adi - 1.0;
  const Real omega_damp = sqrt(ed.m_tot / (ed.r_damp * ed.r_damp * ed.r_damp));
  const int nmhd = pmbp->pmhd->nmhd;
  const dyngr::GRViscISParams visc_is = pmbp->pdyngr->GetViscISParams();
  Real U2_u[4] = {1.0, 0.0, 0.0, 0.0};
  Real U2_d[4] = {-1.0, 0.0, 0.0, 0.0};
  if (st.m2.v > 0.0) {
    EvalBH2FourVel(ed, st, U2_u, U2_d);
  }
  const Real u2u0 = U2_u[0], u2u1 = U2_u[1], u2u2 = U2_u[2], u2u3 = U2_u[3];
  const Real u2d0 = U2_d[0], u2d1 = U2_d[1], u2d2 = U2_d[2], u2d3 = U2_d[3];

  par_for("emri_disk_srcs", DevExeSpace(), 0, nmb - 1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    if (check_exc && exc_floor(m, k, j, i)) return;

    const Real x1v = CellCenterX(i - is, indcs.nx1, size.d_view(m).x1min, size.d_view(m).x1max);
    const Real x2v = CellCenterX(j - js, indcs.nx2, size.d_view(m).x2min, size.d_view(m).x2max);
    const Real r_cyl = sqrt(x1v * x1v + x2v * x2v);

    const Real g00 = adm.g_dd(m, 0, 0, k, j, i);
    const Real g01 = adm.g_dd(m, 0, 1, k, j, i);
    const Real g02 = adm.g_dd(m, 0, 2, k, j, i);
    const Real g11 = adm.g_dd(m, 1, 1, k, j, i);
    const Real g12 = adm.g_dd(m, 1, 2, k, j, i);
    const Real g22 = adm.g_dd(m, 2, 2, k, j, i);
    const Real detg = adm::SpatialDet(g00, g01, g02, g11, g12, g22);
    const Real vol = sqrt(fmax(detg, 1.0e-30));
    const Real alpha = adm.alpha(m, k, j, i);

    const Real rho = w0(m, IDN, k, j, i);
    const Real ux = w0(m, IVX, k, j, i);
    const Real uy = w0(m, IVY, k, j, i);
    const Real uz = w0(m, IVZ, k, j, i);
    const Real press = w0(m, IPR, k, j, i);

    const Real u_cov[3] = {
      g00 * ux + g01 * uy + g02 * uz,
      g01 * ux + g11 * uy + g12 * uz,
      g02 * ux + g12 * uy + g22 * uz
    };
    const Real usq = fmax(ux * u_cov[0] + uy * u_cov[1] + uz * u_cov[2], 0.0);
    const Real W = sqrt(1.0 + usq);

    // 1. Covariant rest-frame beta-cooling thermostat (keeps 4-velocity direction unchanged)
    if (ed.beta_cool > 0.0 && rho > 10.0 * ed.dfloor && r_cyl > 2.2 * st.m1.v) {
      Real rho_eq_dummy = 0.0, t_eq = 0.0, p_eq_dummy = 0.0, gp_dummy = 0.0;
      EvalDiskProfile(ed, r_cyl, rho_eq_dummy, t_eq, p_eq_dummy, gp_dummy);
      const Real u_int = press / gm1;
      const Real u_int_eq = (rho * t_eq) / gm1;
      const Real r_cool = fmax(r_cyl, 2.2 * ed.m_tot);
      const Real t_cool = ed.beta_cool * r_cool * sqrt(r_cool / ed.m_tot);
      const Real exp_fac = 1.0 - exp(-alpha * bdt / fmax(W * t_cool, 1.0e-30));
      const Real dE_vol = (u_int - u_int_eq) * exp_fac;
      u0(m, IEN, k, j, i) -= vol * dE_vol * W * W;
      u0(m, IM1, k, j, i) -= vol * dE_vol * W * u_cov[0];
      u0(m, IM2, k, j, i) -= vol * dE_vol * W * u_cov[1];
      u0(m, IM3, k, j, i) -= vol * dE_vol * W * u_cov[2];
    }

    // 2. Outer wave-damping & constant-Mdot mass-feeding collar (r > r_damp)
    if (r_cyl > ed.r_damp && ed.damp_rate > 0.0) {
      const Real r_top = ed.const_mdot_feed ? ed.r_feed : ed.r_outer;
      const Real s_ramp = fmin(1.0, (r_cyl - ed.r_damp) / fmax(r_top - ed.r_damp, 1.0e-6));
      const Real omega_ref = ed.const_mdot_feed ? ed.omega_orb : omega_damp;
      const Real gamma_d = ed.damp_rate * omega_ref * s_ramp * s_ramp;
      const Real rel_fac = 1.0 - exp(-gamma_d * bdt);

      Real rho_eq = 0.0, p_eq = 0.0, ut_eq[3] = {0.0, 0.0, 0.0};
      const Real beta_loc[3] = {
        adm.beta_u(m, 0, k, j, i),
        adm.beta_u(m, 1, k, j, i),
        adm.beta_u(m, 2, k, j, i)
      };
      EvalDiskEquilibrium(ed, x1v, x2v, beta_loc, rho_eq, p_eq, ut_eq);

      // Current ideal conserved densities (from stage primitives w0); leave viscous
      // slots undamped in the collar so IMEX maintains smooth physical Keplerian shear
      // across r_damp with zero stress jump.
      const Real h_cur = 1.0 + (ed.gamma_adi / gm1) * (press / fmax(rho, 1.0e-30));
      const Real D_cur = rho * W;
      const Real rhohW_cur = rho * h_cur * W;
      const Real tau_cur = rhohW_cur * W - press - D_cur;
      const Real S_cur[3] = {rhohW_cur * u_cov[0], rhohW_cur * u_cov[1], rhohW_cur * u_cov[2]};

      // Target equilibrium ideal conserved densities
      const Real ueq_cov[3] = {
        g00 * ut_eq[0] + g01 * ut_eq[1] + g02 * ut_eq[2],
        g01 * ut_eq[0] + g11 * ut_eq[1] + g12 * ut_eq[2],
        g02 * ut_eq[0] + g12 * ut_eq[1] + g22 * ut_eq[2]
      };
      const Real W_eq = sqrt(1.0 + fmax(ut_eq[0] * ueq_cov[0] + ut_eq[1] * ueq_cov[1] +
                                        ut_eq[2] * ueq_cov[2], 0.0));
      const Real h_eq = 1.0 + (ed.gamma_adi / gm1) * (p_eq / fmax(rho_eq, 1.0e-30));
      const Real D_eq = rho_eq * W_eq;
      const Real rhohW_eq = rho_eq * h_eq * W_eq;
      const Real tau_eq = rhohW_eq * W_eq - p_eq - D_eq;
      const Real S_eq[3] = {rhohW_eq * ueq_cov[0], rhohW_eq * ueq_cov[1], rhohW_eq * ueq_cov[2]};

      u0(m, IDN, k, j, i) -= vol * rel_fac * (D_cur - D_eq);
      u0(m, IM1, k, j, i) -= vol * rel_fac * (S_cur[0] - S_eq[0]);
      u0(m, IM2, k, j, i) -= vol * rel_fac * (S_cur[1] - S_eq[1]);
      u0(m, IM3, k, j, i) -= vol * rel_fac * (S_cur[2] - S_eq[2]);
      u0(m, IEN, k, j, i) -= vol * rel_fac * (tau_cur - tau_eq);
    }

    // 3. Optional 4D-covariant secondary sink accretion (mode=0: covariant isentropic)
    if (ed.sink_2_enable && st.m2.v > 0.0 && ed.sink_2_radius > 0.0) {
      const Real bx_loc = adm.beta_u(m, 0, k, j, i);
      const Real by_loc = adm.beta_u(m, 1, k, j, i);
      const Real bz_loc = adm.beta_u(m, 2, k, j, i);
      const Real U2_u_l[4] = {u2u0, u2u1, u2u2, u2u3};
      const Real U2_d_l[4] = {u2d0, u2d1, u2d2, u2d3};
      Real T_scal_s[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
      if (visc_is.enable) {
        const int nvisc = visc_is.is_2d ? 4 : 6;
        for (int s = 0; s < nvisc; ++s) {
          T_scal_s[s] = w0(m, nmhd + visc_is.scal_offset + s, k, j, i);
        }
      }
      Real dD_s, dSx_s, dSy_s, dSz_s, dTau_s, dm2_dummy, f_drain_s, vxs_dummy, vys_dummy;
      Real u2h_dx_d, u2h_dy_d, u0_cov_d, u2h_d0_d;
      if (EvalSink2Rates(ed, st, U2_u_l, U2_d_l, x1v, x2v,
                         g00, g01, g02, g11, g12, g22,
                         alpha, bx_loc, by_loc, bz_loc, rho, ux, uy, uz, press,
                         u_cov, W, vol, gm1, bdt,
                         dD_s, dSx_s, dSy_s, dSz_s, dTau_s,
                         dm2_dummy, f_drain_s, vxs_dummy, vys_dummy,
                         u2h_dx_d, u2h_dy_d, u0_cov_d, u2h_d0_d)) {
        u0(m, IDN, k, j, i) -= dD_s;
        u0(m, IM1, k, j, i) -= dSx_s;
        u0(m, IM2, k, j, i) -= dSy_s;
        u0(m, IM3, k, j, i) -= dSz_s;
        u0(m, IEN, k, j, i) -= dTau_s;
        if (visc_is.enable) {
          // Keep T_{ij} invariant during mass drainage: Delta(D T_{ij}) = Delta D * T_{ij}
          const int nvisc = visc_is.is_2d ? 4 : 6;
          for (int s = 0; s < nvisc; ++s) {
            const int idx_s = nmhd + visc_is.scal_offset + s;
            u0(m, idx_s, k, j, i) -= dD_s * T_scal_s[s];
          }
        }
      }
    }

    // 4. Legacy explicit 2D flat viscosity (disabled whenever SKS-2017 gr_visc_is=true)
    if (!visc_is.enable && (ed.visc_nu0 > 0.0 || ed.visc_alpha > 0.0)) {
      const Real dx1_c = size.d_view(m).dx1;
      const Real dx2_c = size.d_view(m).dx2;
      const Real idx1 = 1.0 / dx1_c;
      const Real idx2 = 1.0 / dx2_c;

      Real vx_s[3][3], vy_s[3][3], eta_s[3][3];
      for (int dj = -1; dj <= 1; ++dj) {
        const int jj = j + dj;
        const Real y_l = CellCenterX(jj - js, indcs.nx2, size.d_view(m).x2min, size.d_view(m).x2max);
        for (int di = -1; di <= 1; ++di) {
          const int ii = i + di;
          if (check_exc && exc_floor(m, k, jj, ii)) {
            vx_s[dj + 1][di + 1] = 0.0;
            vy_s[dj + 1][di + 1] = 0.0;
            eta_s[dj + 1][di + 1] = 0.0;
            continue;
          }
          const Real x_l = CellCenterX(ii - is, indcs.nx1, size.d_view(m).x1min, size.d_view(m).x1max);
          const Real r1_l = sqrt((x_l - st.x1[0].v) * (x_l - st.x1[0].v) +
                                 (y_l - st.x1[1].v) * (y_l - st.x1[1].v));
          const Real w_hor = PolyC4((r1_l - 2.0 * st.m1.v) / fmax(0.8 * st.m1.v, 1.0e-6));

          const Real g00_l = adm.g_dd(m, 0, 0, k, jj, ii);
          const Real g01_l = adm.g_dd(m, 0, 1, k, jj, ii);
          const Real g02_l = adm.g_dd(m, 0, 2, k, jj, ii);
          const Real g11_l = adm.g_dd(m, 1, 1, k, jj, ii);
          const Real g12_l = adm.g_dd(m, 1, 2, k, jj, ii);
          const Real g22_l = adm.g_dd(m, 2, 2, k, jj, ii);
          const Real detg_l = adm::SpatialDet(g00_l, g01_l, g02_l, g11_l, g12_l, g22_l);
          const Real vol_l = sqrt(fmax(detg_l, 1.0e-30));
          const Real alp_l = adm.alpha(m, k, jj, ii);
          const Real bx_l = adm.beta_u(m, 0, k, jj, ii);
          const Real by_l = adm.beta_u(m, 1, k, jj, ii);

          const Real rho_l = w0(m, IDN, k, jj, ii);
          const Real ux_l = w0(m, IVX, k, jj, ii);
          const Real uy_l = w0(m, IVY, k, jj, ii);
          const Real uz_l = w0(m, IVZ, k, jj, ii);
          const Real pr_l = w0(m, IPR, k, jj, ii);
          const Real usq_l = g00_l * ux_l * ux_l + 2.0 * g01_l * ux_l * uy_l +
                             2.0 * g02_l * ux_l * uz_l + g11_l * uy_l * uy_l +
                             2.0 * g12_l * uy_l * uz_l + g22_l * uz_l * uz_l;
          const Real W_l = sqrt(1.0 + fmax(usq_l, 0.0));
          const Real h_l = 1.0 + (ed.gamma_adi / gm1) * (pr_l / fmax(rho_l, 1.0e-30));

          vx_s[dj + 1][di + 1] = alp_l * ux_l / W_l - bx_l;
          vy_s[dj + 1][di + 1] = alp_l * uy_l / W_l - by_l;
          if (rho_l > 2.0 * ed.dfloor && w_hor > 0.0) {
            const Real r_eff_l = sqrt(x_l * x_l + y_l * y_l + ed.r_temp_soft * ed.r_temp_soft);
            const Real nu_l = (ed.visc_nu0 > 0.0)
                ? ed.visc_nu0
                : (ed.visc_alpha * ed.h_over_r * ed.h_over_r * sqrt(ed.m_tot * r_eff_l));
            eta_s[dj + 1][di + 1] = alp_l * vol_l * rho_l * h_l * W_l * nu_l * w_hor;
          } else {
            eta_s[dj + 1][di + 1] = 0.0;
          }
        }
      }

      // Face i+1/2 (between [1][1] and [1][2])
      const Real eta_xp = 0.5 * (eta_s[1][1] + eta_s[1][2]);
      const Real dvx_dx_p = (vx_s[1][2] - vx_s[1][1]) * idx1;
      const Real dvy_dx_p = (vy_s[1][2] - vy_s[1][1]) * idx1;
      const Real dvx_dy_xp = 0.25 * ((vx_s[2][1] - vx_s[0][1]) + (vx_s[2][2] - vx_s[0][2])) * idx2;
      const Real dvy_dy_xp = 0.25 * ((vy_s[2][1] - vy_s[0][1]) + (vy_s[2][2] - vy_s[0][2])) * idx2;
      const Real div_xp = dvx_dx_p + dvy_dy_xp;
      const Real Pixx_p = eta_xp * (2.0 * dvx_dx_p - (2.0 / 3.0) * div_xp);
      const Real Pixy_p = eta_xp * (dvy_dx_p + dvx_dy_xp);

      // Face i-1/2 (between [1][0] and [1][1])
      const Real eta_xm = 0.5 * (eta_s[1][0] + eta_s[1][1]);
      const Real dvx_dx_m = (vx_s[1][1] - vx_s[1][0]) * idx1;
      const Real dvy_dx_m = (vy_s[1][1] - vy_s[1][0]) * idx1;
      const Real dvx_dy_xm = 0.25 * ((vx_s[2][0] - vx_s[0][0]) + (vx_s[2][1] - vx_s[0][1])) * idx2;
      const Real dvy_dy_xm = 0.25 * ((vy_s[2][0] - vy_s[0][0]) + (vy_s[2][1] - vy_s[0][1])) * idx2;
      const Real div_xm = dvx_dx_m + dvy_dy_xm;
      const Real Pixx_m = eta_xm * (2.0 * dvx_dx_m - (2.0 / 3.0) * div_xm);
      const Real Pixy_m = eta_xm * (dvy_dx_m + dvx_dy_xm);

      // Face j+1/2 (between [1][1] and [2][1])
      const Real eta_yp = 0.5 * (eta_s[1][1] + eta_s[2][1]);
      const Real dvx_dy_p = (vx_s[2][1] - vx_s[1][1]) * idx2;
      const Real dvy_dy_p = (vy_s[2][1] - vy_s[1][1]) * idx2;
      const Real dvx_dx_yp = 0.25 * ((vx_s[1][2] - vx_s[1][0]) + (vx_s[2][2] - vx_s[2][0])) * idx1;
      const Real dvy_dx_yp = 0.25 * ((vy_s[1][2] - vy_s[1][0]) + (vy_s[2][2] - vy_s[2][0])) * idx1;
      const Real div_yp = dvx_dx_yp + dvy_dy_p;
      const Real Piyx_p = eta_yp * (dvx_dy_p + dvy_dx_yp);
      const Real Piyy_p = eta_yp * (2.0 * dvy_dy_p - (2.0 / 3.0) * div_yp);

      // Face j-1/2 (between [0][1] and [1][1])
      const Real eta_ym = 0.5 * (eta_s[0][1] + eta_s[1][1]);
      const Real dvx_dy_m = (vx_s[1][1] - vx_s[0][1]) * idx2;
      const Real dvy_dy_m = (vy_s[1][1] - vy_s[0][1]) * idx2;
      const Real dvx_dx_ym = 0.25 * ((vx_s[0][2] - vx_s[0][0]) + (vx_s[1][2] - vx_s[1][0])) * idx1;
      const Real dvy_dx_ym = 0.25 * ((vy_s[0][2] - vy_s[0][0]) + (vy_s[1][2] - vy_s[1][0])) * idx1;
      const Real div_ym = dvx_dx_ym + dvy_dy_m;
      const Real Piyx_m = eta_ym * (dvx_dy_m + dvy_dx_ym);
      const Real Piyy_m = eta_ym * (2.0 * dvy_dy_m - (2.0 / 3.0) * div_ym);

      const Real dSx_visc = bdt * ((Pixx_p - Pixx_m) * idx1 + (Piyx_p - Piyx_m) * idx2);
      const Real dSy_visc = bdt * ((Pixy_p - Pixy_m) * idx1 + (Piyy_p - Piyy_m) * idx2);

      // Exact GR thermodynamic viscous energy update:
      //   d(tau) - (u_tilde^i / W) * d(S_i) = rho * T * ds.
      //   Evaluating mechanical work with the normal-frame velocity u_tilde^i / W
      //   and adding the strictly non-negative face-averaged dissipation Q_visc >= 0
      //   eliminates the Kerr-Schild shift -(beta^r/alpha) d_r Pi_{rr} instability.
      const Real Q_visc = 0.25 * (
          EvalViscDiss2D(eta_xp, dvx_dx_p, dvy_dx_p, dvx_dy_xp, dvy_dy_xp) +
          EvalViscDiss2D(eta_xm, dvx_dx_m, dvy_dx_m, dvx_dy_xm, dvy_dy_xm) +
          EvalViscDiss2D(eta_yp, dvx_dx_yp, dvy_dx_yp, dvx_dy_p, dvy_dy_p) +
          EvalViscDiss2D(eta_ym, dvx_dx_ym, dvy_dx_ym, dvx_dy_m, dvy_dy_m));

      u0(m, IM1, k, j, i) += dSx_visc;
      u0(m, IM2, k, j, i) += dSy_visc;
      u0(m, IEN, k, j, i) += (ux / W) * dSx_visc + (uy / W) * dSy_visc + bdt * Q_visc;
    }
  });
}

//----------------------------------------------------------------------------------------
//! Dynamic 2D AMR tracker following both primary horizon (x1) and orbiting secondary (x2).
void EmriDisk2DRefinement(MeshBlockPack *pmbp) {
  const EmriDiskParams ed = g_ed;
  Mesh *pmesh = pmbp->pmesh;
  auto &refine_flag = pmesh->pmr->refine_flag;
  auto &size = pmbp->pmb->mb_size;
  const int nmb = pmbp->nmb_thispack;
  const int mbs = pmesh->gids_eachrank[global_variable::my_rank];

  OrbitDualState st;
  EvalOrbitDual(ed, pmesh->time, st);
  const Real x1_c = st.x1[0].v, y1_c = st.x1[1].v;
  const Real x2_c = st.x2[0].v, y2_c = st.x2[1].v;
  const Real hyst = fmax(ed.amr_hyst, 1.0);

  for (int m = 0; m < nmb; ++m) {
    const int m_glob = m + mbs;
    const int lev = pmesh->lloc_eachmb[m_glob].level - pmesh->root_level;
    const Real x1min = size.h_view(m).x1min, x1max = size.h_view(m).x1max;
    const Real x2min = size.h_view(m).x2min, x2max = size.h_view(m).x2max;

    auto dist_to_mb = [&](const Real px, const Real py) -> Real {
      Real dx = 0.0;
      if (px < x1min) dx = x1min - px;
      else if (px > x1max) dx = px - x1max;
      Real dy = 0.0;
      if (py < x2min) dy = x2min - py;
      else if (py > x2max) dy = py - x2max;
      return sqrt(dx * dx + dy * dy);
    };

    const Real d0 = dist_to_mb(0.0, 0.0);
    const Real d1 = dist_to_mb(x1_c, y1_c);
    const Real d2 = dist_to_mb(x2_c, y2_c);

    auto eval_target_level = [&](const Real scale) -> int {
      int req = 0;
      if (ed.r_lev1 > 0.0 && d0 <= scale * ed.r_lev1) req = std::max(req, 1);
      if (ed.r_lev2 > 0.0 && d0 <= scale * ed.r_lev2) req = std::max(req, 2);
      if (ed.r_lev3 > 0.0 && d0 <= scale * ed.r_lev3) req = std::max(req, 3);
      if (ed.r_lev4 > 0.0 && d0 <= scale * ed.r_lev4) req = std::max(req, 4);

      if (ed.bh1_level >= 1 && d1 <= scale * ed.r_track1) {
        req = std::max(req, std::min(ed.bh1_level, 5));
      }
      if (ed.bh1_level >= 6) {
        if (d1 <= scale * 2.0 * ed.r_track1_l6) req = std::max(req, 5);
        if (d1 <= scale * ed.r_track1_l6) req = std::max(req, 6);
      }

      if (ed.q_mass > 0.0) {
        if (ed.bh2_level >= 1 && d2 <= scale * ed.r_track2) {
          req = std::max(req, std::min(ed.bh2_level, 5));
        }
        if (ed.bh2_level >= 6) {
          if (d2 <= scale * 2.0 * ed.r_track2_l6) req = std::max(req, 5);
          if (d2 <= scale * ed.r_track2_l6) req = std::max(req, 6);
        }
      }
      return req;
    };

    const int req_ref = eval_target_level(1.0);
    const int req_keep = eval_target_level(hyst);

    if (lev < req_ref) {
      refine_flag.h_view(m_glob) = 1;
    } else if (lev > req_keep) {
      refine_flag.h_view(m_glob) = -1;
    } else {
      refine_flag.h_view(m_glob) = 0;
    }
  }

  refine_flag.template modify<HostMemSpace>();
  refine_flag.template sync<DevExeSpace>();
}

KOKKOS_INLINE_FUNCTION
void EvalADMCoordVelXY(const adm::ADM::ADM_vars &adm,
                       const DvceArray5D<Real> &w0,
                       const int m, const int k, const int jj, const int ii,
                       Real &vx_o, Real &vy_o) {
  const Real g00_l = adm.g_dd(m, 0, 0, k, jj, ii);
  const Real g01_l = adm.g_dd(m, 0, 1, k, jj, ii);
  const Real g02_l = adm.g_dd(m, 0, 2, k, jj, ii);
  const Real g11_l = adm.g_dd(m, 1, 1, k, jj, ii);
  const Real g12_l = adm.g_dd(m, 1, 2, k, jj, ii);
  const Real g22_l = adm.g_dd(m, 2, 2, k, jj, ii);
  const Real alp_l = adm.alpha(m, k, jj, ii);
  const Real bx_l = adm.beta_u(m, 0, k, jj, ii);
  const Real by_l = adm.beta_u(m, 1, k, jj, ii);
  const Real ux_l = w0(m, IVX, k, jj, ii);
  const Real uy_l = w0(m, IVY, k, jj, ii);
  const Real uz_l = w0(m, IVZ, k, jj, ii);
  const Real usq_l = g00_l * ux_l * ux_l + 2.0 * g01_l * ux_l * uy_l +
                     2.0 * g02_l * ux_l * uz_l + g11_l * uy_l * uy_l +
                     2.0 * g12_l * uy_l * uz_l + g22_l * uz_l * uz_l;
  const Real W_l = sqrt(1.0 + fmax(usq_l, 0.0));
  vx_o = alp_l * ux_l / W_l - bx_l;
  vy_o = alp_l * uy_l / W_l - by_l;
}

//----------------------------------------------------------------------------------------
//! Optional extended diagnostics: Newtonian + GR gravitational & accretion torques
//! (emri_disk.sink_diag.hst) and radial angular momentum profiles (emri_disk.radprof.dat).
void EmriDisk2DSinkDiagAndRadProf(Mesh *pm, const OrbitDualState &st,
                                  const array_sum::GlobalSum &base_sum) {
  const EmriDiskParams ed = g_ed;
  if (!ed.sink_diag_enable && !ed.radprof_enable) return;

  MeshBlockPack *pmbp = pm->pmb_pack;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, ie = indcs.ie, nx1 = indcs.nx1;
  const int js = indcs.js, je = indcs.je, nx2 = indcs.nx2;
  const int ks = indcs.ks, ke = indcs.ke, nx3 = indcs.nx3;
  const int nmb = pmbp->nmb_thispack;
  const int nmkji = nmb * nx3 * nx2 * nx1;
  const int nkji = nx3 * nx2 * nx1;
  const int nji = nx2 * nx1;

  auto &size = pmbp->pmb->mb_size;
  auto &w0 = pmbp->pmhd->w0;
  auto &adm = pmbp->padm->adm;
  auto exc_floor = pmbp->pcoord->excision_floor;
  const bool check_exc = pmbp->pcoord->coord_data.bh_excise;
  const Real gm1 = ed.gamma_adi - 1.0;
  const int nmhd = pmbp->pmhd->nmhd;
  const dyngr::GRViscISParams visc_is = pmbp->pdyngr->GetViscISParams();
  Real U2_u[4] = {1.0, 0.0, 0.0, 0.0};
  Real U2_d[4] = {-1.0, 0.0, 0.0, 0.0};
  if (st.m2.v > 0.0) {
    EvalBH2FourVel(ed, st, U2_u, U2_d);
  }
  const Real u2u0 = U2_u[0], u2u1 = U2_u[1], u2u2 = U2_u[2], u2u3 = U2_u[3];
  const Real u2d0 = U2_d[0], u2d1 = U2_d[1], u2d2 = U2_d[2], u2d3 = U2_d[3];

  // 1. Extended scalar sink + Newtonian/GR torque diagnostics
  if (ed.sink_diag_enable) {
    Real base_glob[NREDUCTION_VARIABLES];
    for (int n = 0; n < NREDUCTION_VARIABLES; ++n) {
      base_glob[n] = base_sum.the_array[n];
    }

    EmriSinkDiagSum sink_sum;
    Kokkos::parallel_reduce("emri_disk_sink_diag", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int &idx, EmriSinkDiagSum &lsum) {
      const int m = idx / nkji;
      const int k = (idx - m * nkji) / nji + ks;
      const int j = (idx - m * nkji - (k - ks) * nji) / nx1 + js;
      const int i = (idx - m * nkji - (k - ks) * nji - (j - js) * nx1) + is;

      EmriSinkDiagSum v;
      for (int n = 0; n < 28; ++n) {
        v.the_array[n] = 0.0;
      }

      if (check_exc && exc_floor(m, k, j, i)) {
        lsum += v;
        return;
      }

      const Real x1v = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real x2v = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real dA = size.d_view(m).dx1 * size.d_view(m).dx2;
      const Real r_cyl = sqrt(x1v * x1v + x2v * x2v);
      const Real dx1 = x1v - st.x1[0].v;
      const Real dy1 = x2v - st.x1[1].v;
      const Real r1 = sqrt(dx1 * dx1 + dy1 * dy1);
      if (r1 <= 2.0 * st.m1.v || r_cyl >= ed.r_damp) {
        lsum += v;
        return;
      }

      const Real dx2 = x1v - st.x2[0].v;
      const Real dy2 = x2v - st.x2[1].v;
      const Real r2 = sqrt(dx2 * dx2 + dy2 * dy2);

      const Real g00 = adm.g_dd(m, 0, 0, k, j, i);
      const Real g01 = adm.g_dd(m, 0, 1, k, j, i);
      const Real g02 = adm.g_dd(m, 0, 2, k, j, i);
      const Real g11 = adm.g_dd(m, 1, 1, k, j, i);
      const Real g12 = adm.g_dd(m, 1, 2, k, j, i);
      const Real g22 = adm.g_dd(m, 2, 2, k, j, i);
      const Real detg = adm::SpatialDet(g00, g01, g02, g11, g12, g22);
      const Real sdetg = sqrt(fmax(detg, 1.0e-30));
      const Real alpha = adm.alpha(m, k, j, i);
      const Real bx = adm.beta_u(m, 0, k, j, i);
      const Real by = adm.beta_u(m, 1, k, j, i);
      const Real bz = adm.beta_u(m, 2, k, j, i);

      Real uxx, uxy, uxz, uyy, uyz, uzz;
      adm::SpatialInv(1.0 / fmax(detg, 1.0e-30), g00, g01, g02, g11, g12, g22,
                      &uxx, &uxy, &uxz, &uyy, &uyz, &uzz);

      const Real rho = w0(m, IDN, k, j, i);
      const Real ux = w0(m, IVX, k, j, i);
      const Real uy = w0(m, IVY, k, j, i);
      const Real uz = w0(m, IVZ, k, j, i);
      const Real press = w0(m, IPR, k, j, i);
      const Real u_cov[3] = {
        g00 * ux + g01 * uy + g02 * uz,
        g01 * ux + g11 * uy + g12 * uz,
        g02 * ux + g12 * uy + g22 * uz
      };
      const Real W = sqrt(1.0 + fmax(ux * u_cov[0] + uy * u_cov[1] + uz * u_cov[2], 0.0));
      const Real h_ent = 1.0 + (ed.gamma_adi / gm1) * (press / fmax(rho, 1.0e-30));
      const Real D_cons = sdetg * rho * W;

      if (st.m2.v > 0.0) {
        Real T_scal[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
        Real Pi4[4][4] = {{0.0}};
        if (visc_is.enable) {
          const int nvisc = visc_is.is_2d ? 4 : 6;
          for (int s = 0; s < nvisc; ++s) {
            T_scal[s] = w0(m, nmhd + visc_is.scal_offset + s, k, j, i);
          }
          const Real g3d[6] = {g00, g01, g02, g11, g12, g22};
          const Real g3u[6] = {uxx, uxy, uxz, uyy, uyz, uzz};
          const Real uu_loc[3] = {ux, uy, uz};
          const Real beta_loc[3] = {bx, by, bz};
          Real eta_v = 0.0, Ev = 0.0, Sv[3], ttf[3][3], Piuu[3][3], Piud[3][3];
          dyngr::ComputeViscStress3p1(visc_is, rho, h_ent, uu_loc, g3d, g3u, T_scal,
                                      x1v, x2v, 0.0, eta_v, ttf, Ev, Sv, Piuu, Piud);
          dyngr::ComputeViscT4uu(alpha, beta_loc, Ev, Sv, g3u, Piuu, Pi4);
        }

        Real fx_gas, fy_gas, dT_bh2, dT_gas_ex, dT_newt_a;
        Real dP_bh2, dP_gas_ex, dP_newt_a;
        EvalGRGravForce2(ed, st, x1v, x2v, sdetg, alpha, bx, by, bz,
                         uxx, uxy, uxz, uyy, uyz, uzz,
                         rho, ux, uy, uz, press, W, h_ent, Pi4,
                         fx_gas, fy_gas, dT_bh2, dT_gas_ex, dT_newt_a,
                         dP_bh2, dP_gas_ex, dP_newt_a);
        const Real dT_newt = dT_newt_a * dA;
        const Real r_cut = fmax(0.5 * ed.r_hill, 0.25 * ed.h_over_r * ed.r_orb);
        const Real w_cut = 1.0 - exp(-(r2 * r2) / (r_cut * r_cut));
        v.the_array[0] = dT_newt * w_cut;
        if (r2 > 0.5 * ed.r_hill) {
          if (r_cyl < st.r_rel) {
            v.the_array[1] = dT_newt;
          } else {
            v.the_array[2] = dT_newt;
          }
        }
        v.the_array[12] = dT_gas_ex * dA;
        v.the_array[17] = dT_gas_ex * w_cut * dA;
        v.the_array[18] = dP_gas_ex * dA;
        v.the_array[19] = dP_gas_ex * w_cut * dA;
        v.the_array[20] = dP_bh2 * w_cut * dA;
        v.the_array[21] = dP_newt_a * dA;
        v.the_array[22] = dP_newt_a * w_cut * dA;

        const Real U2_u_l[4] = {u2u0, u2u1, u2u2, u2u3};
        const Real U2_d_l[4] = {u2d0, u2d1, u2d2, u2d3};
        const Real u2_dot_dx = u2d1 * dx2 + u2d2 * dy2;
        const Real r_perp2 = sqrt(fmax(g00 * dx2 * dx2 + 2.0 * g01 * dx2 * dy2 + g11 * dy2 * dy2 +
                                       u2_dot_dx * u2_dot_dx, 0.0));
        if (ed.sink_2_radius > 0.0 && r_perp2 < ed.sink_2_radius) {
          v.the_array[11] = D_cons * dA;
        }

        Real dD_s, dSx_s, dSy_s, dSz_s, dTau_s, dm2_grav, f_dr_dummy, vx_st, vy_st;
        Real u2h_dx, u2h_dy, u0_cov_s, u2h_d0;
        if (EvalSink2Rates(ed, st, U2_u_l, U2_d_l, x1v, x2v,
                           g00, g01, g02, g11, g12, g22,
                           alpha, bx, by, bz, rho, ux, uy, uz, press,
                           u_cov, W, sdetg, gm1, -1.0,
                           dD_s, dSx_s, dSy_s, dSz_s, dTau_s,
                           dm2_grav, f_dr_dummy, vx_st, vy_st,
                           u2h_dx, u2h_dy, u0_cov_s, u2h_d0)) {
          const Real v2x = st.v2[0].v;
          const Real v2y = st.v2[1].v;
          v.the_array[3] = dSx_s * dA;
          v.the_array[4] = dSy_s * dA;
          // Exact zero-offset relativistic spin accretion torque using locally normalized Uhat_{2i}
          v.the_array[5] = (dx2 * (dSy_s - dm2_grav * u2h_dy) - dy2 * (dSx_s - dm2_grav * u2h_dx)) * dA;
          v.the_array[6] = dD_s * vx_st * dA;
          v.the_array[7] = dD_s * vy_st * dA;
          v.the_array[8] = dD_s * (dx2 * (vy_st - v2y) - dy2 * (vx_st - v2x)) * dA;
          v.the_array[9] = (x1v * dSy_s - x2v * dSx_s) * dA;
          v.the_array[10] = dD_s * (x1v * vy_st - x2v * vx_st) * dA;
          v.the_array[13] = dD_s * dA;
          v.the_array[14] = dm2_grav * dA;
          v.the_array[15] = dm2_grav * u2h_dx * dA;
          v.the_array[16] = dm2_grav * u2h_dy * dA;
          // Exact orbital and zero-offset relativistic & Newtonian excess accretion power
          const Real dE_kill_s = -dD_s * h_ent * u0_cov_s;
          v.the_array[23] = dE_kill_s * dA;
          v.the_array[24] = (dE_kill_s + dm2_grav * u2h_d0) * dA;
          v.the_array[25] = dD_s * (v2x * (vx_st - v2x) + v2y * (vy_st - v2y)) * dA;
        }
      }

      lsum += v;
    }, Kokkos::Sum<EmriSinkDiagSum>(sink_sum));

    Real rho_sink_max_loc = 0.0;
    if (ed.sink_2_radius > 0.0 && st.m2.v > 0.0) {
      Kokkos::parallel_reduce("emri_disk_sink_rmax", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
      KOKKOS_LAMBDA(const int &idx, Real &l_rmax) {
        const int m = idx / nkji;
        const int k = (idx - m * nkji) / nji + ks;
        const int j = (idx - m * nkji - (k - ks) * nji) / nx1 + js;
        const int i = (idx - m * nkji - (k - ks) * nji - (j - js) * nx1) + is;
        if (check_exc && exc_floor(m, k, j, i)) return;
        const Real x1v = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
        const Real x2v = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
        const Real dx2 = x1v - st.x2[0].v;
        const Real dy2 = x2v - st.x2[1].v;
        if (dx2 * dx2 + dy2 * dy2 < ed.sink_2_radius * ed.sink_2_radius) {
          l_rmax = fmax(l_rmax, w0(m, IDN, k, j, i));
        }
      }, Kokkos::Max<Real>(rho_sink_max_loc));
    }

#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, base_glob, NREDUCTION_VARIABLES, MPI_ATHENA_REAL, MPI_SUM,
                  MPI_COMM_WORLD);
    MPI_Allreduce(MPI_IN_PLACE, sink_sum.the_array, 28, MPI_ATHENA_REAL, MPI_SUM,
                  MPI_COMM_WORLD);
    MPI_Allreduce(MPI_IN_PLACE, &rho_sink_max_loc, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif

    if (global_variable::my_rank == 0) {
      const Real x2 = st.x2[0].v;
      const Real y2 = st.x2[1].v;
      const Real v2x = st.v2[0].v;
      const Real v2y = st.v2[1].v;
      const Real mdot2 = sink_sum.the_array[13];
      const Real mdot2_grav = sink_sum.the_array[14];
      const Real sdotx = sink_sum.the_array[3];
      const Real sdoty = sink_sum.the_array[4];
      const Real pdotx = sink_sum.the_array[6];
      const Real pdoty = sink_sum.the_array[7];

      const Real t_acc_orb_gr = x2 * sdoty - y2 * sdotx;
      // Exact zero-offset relativistic excess accretion torque subtracting int(dm2_grav * Uhat_{2i})
      const Real t_acc_exc_gr = x2 * (sdoty - sink_sum.the_array[16]) -
                                y2 * (sdotx - sink_sum.the_array[15]);
      const Real t_acc_spin_gr = sink_sum.the_array[5];
      const Real t_acc_orb_newt = x2 * pdoty - y2 * pdotx;
      const Real t_acc_exc_newt = x2 * (pdoty - mdot2 * v2y) - y2 * (pdotx - mdot2 * v2x);
      const Real t_acc_spin_newt = sink_sum.the_array[8];

      FILE *fp = std::fopen("emri_disk.sink_diag.hst", "a");
      if (fp != nullptr) {
        if (std::ftell(fp) == 0) {
          std::fprintf(
              fp,
              "# EMRI 2D covariant sink + Newtonian/GR torque & power diagnostics (sink_2_mode=%d)\n"
              "# [1]=time [2]=dt [3]=Mdot_bh1 [4]=Mdot_sink2 [5]=T_grav_tot [6]=T_grav_cut "
              "[7]=T_newt_tot [8]=T_newt_cut [9]=T_newt_in [10]=T_newt_out "
              "[11]=T_acc_orb_gr [12]=T_acc_exc_gr [13]=T_acc_spin_gr "
              "[14]=T_acc_orb_newt [15]=T_acc_exc_newt [16]=T_acc_spin_newt "
              "[17]=T_sink_tot_gr [18]=T_sink_tot_newt [19]=M_sink_zone "
              "[20]=M_hill [21]=rho_sink_max [22]=Mdot_sink2_grav "
              "[23]=T_grav_gas_tot [24]=T_grav_gas_cut [25]=P_grav_gas_tot [26]=P_grav_gas_cut "
              "[27]=P_grav_cut [28]=P_newt_tot [29]=P_newt_cut "
              "[30]=P_acc_orb_gr [31]=P_acc_exc_gr [32]=P_acc_exc_newt "
              "[33]=r_rel [34]=chi_orb [35]=vr_rel [36]=phi_ks\n",
              ed.sink_2_mode);
        }
        std::fprintf(
            fp,
            "%20.15e %20.15e %20.15e %20.15e %20.15e %20.15e "
            "%20.15e %20.15e %20.15e %20.15e "
            "%20.15e %20.15e %20.15e "
            "%20.15e %20.15e %20.15e "
            "%20.15e %20.15e %20.15e %20.15e %20.15e %20.15e "
            "%20.15e %20.15e %20.15e %20.15e %20.15e %20.15e %20.15e "
            "%20.15e %20.15e %20.15e %20.15e %20.15e %20.15e %20.15e\n",
            pm->time, pm->dt, base_glob[4], mdot2, base_glob[6], base_glob[9],
            base_glob[10], sink_sum.the_array[0], sink_sum.the_array[1], sink_sum.the_array[2],
            t_acc_orb_gr, t_acc_exc_gr, t_acc_spin_gr,
            t_acc_orb_newt, t_acc_exc_newt, t_acc_spin_newt,
            sink_sum.the_array[9], sink_sum.the_array[10], sink_sum.the_array[11],
            base_glob[2], rho_sink_max_loc, mdot2_grav,
            sink_sum.the_array[12], sink_sum.the_array[17],
            sink_sum.the_array[18], sink_sum.the_array[19],
            sink_sum.the_array[20], sink_sum.the_array[21], sink_sum.the_array[22],
            sink_sum.the_array[23], sink_sum.the_array[24], sink_sum.the_array[25],
            st.r_rel, st.chi, st.vr_rel, st.phi);
        std::fclose(fp);
      }
    }
  }

  // 2. Radial angular momentum & mass flux profiles (emri_disk.radprof.dat)
  if (ed.radprof_enable) {
    static int radprof_call_count = 0;
    const int stride = (ed.radprof_stride > 0) ? ed.radprof_stride : 1;
    const bool do_radprof = (radprof_call_count % stride) == 0;
    radprof_call_count++;
    if (do_radprof) {
      const int nbin = (ed.radprof_nbin >= 8) ? ed.radprof_nbin : 160;
      const Real rmin = ed.radprof_rmin;
      const Real rmax = (ed.radprof_rmax > rmin) ? ed.radprof_rmax : ed.r_damp;
      const Real dlnr = log(rmax / rmin) / static_cast<Real>(nbin);

      Kokkos::View<Real *[13], DevExeSpace> d_prof("emri_radprof", nbin);
      Kokkos::deep_copy(d_prof, 0.0);

      par_for("emri_disk_radprof", DevExeSpace(), 0, nmb - 1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        if (check_exc && exc_floor(m, k, j, i)) return;
        const Real x1v = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
        const Real x2v = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
        const Real r_cyl = sqrt(x1v * x1v + x2v * x2v);
        if (r_cyl < rmin || r_cyl >= rmax) return;
        const Real dx1 = x1v - st.x1[0].v;
        const Real dy1 = x2v - st.x1[1].v;
        const Real r1 = sqrt(dx1 * dx1 + dy1 * dy1);
        if (r1 <= 2.0 * st.m1.v) return;

        int b = static_cast<int>(floor(log(r_cyl / rmin) / dlnr));
        if (b < 0) b = 0;
        if (b >= nbin) b = nbin - 1;

        const Real dx1_c = size.d_view(m).dx1;
        const Real dx2_c = size.d_view(m).dx2;
        const Real dA = dx1_c * dx2_c;

        const Real g00 = adm.g_dd(m, 0, 0, k, j, i);
        const Real g01 = adm.g_dd(m, 0, 1, k, j, i);
        const Real g02 = adm.g_dd(m, 0, 2, k, j, i);
        const Real g11 = adm.g_dd(m, 1, 1, k, j, i);
        const Real g12 = adm.g_dd(m, 1, 2, k, j, i);
        const Real g22 = adm.g_dd(m, 2, 2, k, j, i);
        const Real detg = adm::SpatialDet(g00, g01, g02, g11, g12, g22);
        const Real sdetg = sqrt(fmax(detg, 1.0e-30));
        const Real alpha = adm.alpha(m, k, j, i);
        const Real bx = adm.beta_u(m, 0, k, j, i);
        const Real by = adm.beta_u(m, 1, k, j, i);
        const Real bz = adm.beta_u(m, 2, k, j, i);

        Real uxx, uxy, uxz, uyy, uyz, uzz;
        adm::SpatialInv(1.0 / fmax(detg, 1.0e-30), g00, g01, g02, g11, g12, g22,
                        &uxx, &uxy, &uxz, &uyy, &uyz, &uzz);

        const Real rho = w0(m, IDN, k, j, i);
        const Real ux = w0(m, IVX, k, j, i);
        const Real uy = w0(m, IVY, k, j, i);
        const Real uz = w0(m, IVZ, k, j, i);
        const Real press = w0(m, IPR, k, j, i);
        const Real u_cov[3] = {
          g00 * ux + g01 * uy + g02 * uz,
          g01 * ux + g11 * uy + g12 * uz,
          g02 * ux + g12 * uy + g22 * uz
        };
        const Real W = sqrt(1.0 + fmax(ux * u_cov[0] + uy * u_cov[1] + uz * u_cov[2], 0.0));
        const Real h_ent = 1.0 + (ed.gamma_adi / gm1) * (press / fmax(rho, 1.0e-30));
        const Real D_cons = sdetg * rho * W;
        const Real rhohW = sdetg * rho * h_ent * W;
        const Real Sx = rhohW * u_cov[0];
        const Real Sy = rhohW * u_cov[1];

        const Real vx = alpha * ux / W - bx;
        const Real vy = alpha * uy / W - by;
        const Real inv_r = 1.0 / fmax(r_cyl, 1.0e-12);
        const Real vr_cyl = (x1v * vx + x2v * vy) * inv_r;
        const Real vphi_cyl = (-x2v * vx + x1v * vy) * inv_r;

        // Exact 4D-covariant SKS-2017 viscous angular momentum flux -r_hat_j (x F^j_{S_y,v} - y F^j_{S_x,v})
        Real r_Pi_rphi = 0.0;
        Real T_scal_rp[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
        Real Pi4_rp[4][4] = {{0.0}};
        if (visc_is.enable) {
          const int nvisc = visc_is.is_2d ? 4 : 6;
          for (int s = 0; s < nvisc; ++s) {
            T_scal_rp[s] = w0(m, nmhd + visc_is.scal_offset + s, k, j, i);
          }
          const Real g3d[6] = {g00, g01, g02, g11, g12, g22};
          const Real g3u[6] = {uxx, uxy, uxz, uyy, uyz, uzz};
          const Real uu_loc[3] = {ux, uy, uz};
          const Real beta_loc[3] = {bx, by, bz};
          Real eta_v = 0.0, Ev = 0.0, Sv[3], ttf[3][3], Piuu[3][3], Piud[3][3];
          dyngr::ComputeViscStress3p1(visc_is, rho, h_ent, uu_loc, g3d, g3u, T_scal_rp,
                                      x1v, x2v, 0.0, eta_v, ttf, Ev, Sv, Piuu, Piud);
          dyngr::ComputeViscT4uu(alpha, beta_loc, Ev, Sv, g3u, Piuu, Pi4_rp);
          const Real vt_loc[3] = {ux / W, uy / W, uz / W};
          Real fSx[3], fSy[3], fTx = 0.0, fTy = 0.0;
          dyngr::ComputeViscFluxDir(0, alpha, beta_loc, vt_loc, Sv, Piud, fSx, fTx);
          dyngr::ComputeViscFluxDir(1, alpha, beta_loc, vt_loc, Sv, Piud, fSy, fTy);
          const Real vol_a = alpha * sdetg;
          const Real F_x_phi = vol_a * (x1v * fSx[1] - x2v * fSx[0]);
          const Real F_y_phi = vol_a * (x1v * fSy[1] - x2v * fSy[0]);
          // Inward-positive convention matching Jdot_adv (outward viscous transport => negative)
          r_Pi_rphi = -(x1v * F_x_phi + x2v * F_y_phi) * inv_r;
        } else if ((ed.visc_nu0 > 0.0 || ed.visc_alpha > 0.0) && rho > 2.0 * ed.dfloor) {
          const Real w_hor = PolyC4((r1 - 2.0 * st.m1.v) / fmax(0.8 * st.m1.v, 1.0e-6));
          const bool nb_exc = check_exc && (exc_floor(m, k, j, i + 1) ||
                                            exc_floor(m, k, j, i - 1) ||
                                            exc_floor(m, k, j + 1, i) ||
                                            exc_floor(m, k, j - 1, i));
          if (w_hor > 0.0 && !nb_exc) {
            Real vx_ip, vy_ip, vx_im, vy_im, vx_jp, vy_jp, vx_jm, vy_jm;
            EvalADMCoordVelXY(adm, w0, m, k, j, i + 1, vx_ip, vy_ip);
            EvalADMCoordVelXY(adm, w0, m, k, j, i - 1, vx_im, vy_im);
            EvalADMCoordVelXY(adm, w0, m, k, j + 1, i, vx_jp, vy_jp);
            EvalADMCoordVelXY(adm, w0, m, k, j - 1, i, vx_jm, vy_jm);
            const Real dvx_dx = 0.5 * (vx_ip - vx_im) / dx1_c;
            const Real dvy_dx = 0.5 * (vy_ip - vy_im) / dx1_c;
            const Real dvx_dy = 0.5 * (vx_jp - vx_jm) / dx2_c;
            const Real dvy_dy = 0.5 * (vy_jp - vy_jm) / dx2_c;
            const Real div_v = dvx_dx + dvy_dy;
            const Real r_eff_l = sqrt(x1v * x1v + x2v * x2v + ed.r_temp_soft * ed.r_temp_soft);
            const Real nu_l = (ed.visc_nu0 > 0.0)
                ? ed.visc_nu0
                : (ed.visc_alpha * ed.h_over_r * ed.h_over_r * sqrt(ed.m_tot * r_eff_l));
            const Real eta_l = alpha * sdetg * rho * h_ent * W * nu_l * w_hor;
            const Real Pixx = eta_l * (2.0 * dvx_dx - (2.0 / 3.0) * div_v);
            const Real Piyy = eta_l * (2.0 * dvy_dy - (2.0 / 3.0) * div_v);
            const Real Pixy = eta_l * (dvy_dx + dvx_dy);
            r_Pi_rphi = ((x1v * x1v - x2v * x2v) * Pixy + x1v * x2v * (Piyy - Pixx)) * inv_r;
          }
        }

        Real fx_gas = 0.0, fy_gas = 0.0, dT_bh2 = 0.0, dT_gas_ex = 0.0, dT_newt_a = 0.0;
        Real dP_bh2_rp = 0.0, dP_gas_ex_rp = 0.0, dP_newt_rp = 0.0;
        if (st.m2.v > 0.0) {
          EvalGRGravForce2(ed, st, x1v, x2v, sdetg, alpha, bx, by, bz,
                           uxx, uxy, uxz, uyy, uyz, uzz,
                           rho, ux, uy, uz, press, W, h_ent, Pi4_rp,
                           fx_gas, fy_gas, dT_bh2, dT_gas_ex, dT_newt_a,
                           dP_bh2_rp, dP_gas_ex_rp, dP_newt_rp);
        }

        const Real U2_u_l[4] = {u2u0, u2u1, u2u2, u2u3};
        const Real U2_d_l[4] = {u2d0, u2d1, u2d2, u2d3};
        Real dD_s = 0.0, dSx_s = 0.0, dSy_s = 0.0, dSz_s = 0.0, dTau_s = 0.0;
        Real dm2_dummy = 0.0, fdr_dummy = 0.0, vxs_dummy = 0.0, vys_dummy = 0.0;
        Real u2h_dx_rp = 0.0, u2h_dy_rp = 0.0, u0_cov_rp = 0.0, u2h_d0_rp = 0.0;
        EvalSink2Rates(ed, st, U2_u_l, U2_d_l, x1v, x2v,
                       g00, g01, g02, g11, g12, g22,
                       alpha, bx, by, bz, rho, ux, uy, uz, press,
                       u_cov, W, sdetg, gm1, -1.0,
                       dD_s, dSx_s, dSy_s, dSz_s, dTau_s,
                       dm2_dummy, fdr_dummy, vxs_dummy, vys_dummy,
                       u2h_dx_rp, u2h_dy_rp, u0_cov_rp, u2h_d0_rp);

        // Local radiative angular momentum loss from covariant beta-cooling
        Real dJ_cool = 0.0;
        if (ed.beta_cool > 0.0 && rho > 10.0 * ed.dfloor && r_cyl > 2.2 * st.m1.v) {
          Real rho_eq_d = 0.0, t_eq = 0.0, p_eq_d = 0.0, gp_d = 0.0;
          EvalDiskProfile(ed, r_cyl, rho_eq_d, t_eq, p_eq_d, gp_d);
          const Real u_int = press / gm1;
          const Real u_int_eq = (rho * t_eq) / gm1;
          const Real r_cool = fmax(r_cyl, 2.2 * ed.m_tot);
          const Real t_cool = ed.beta_cool * r_cool * sqrt(r_cool / ed.m_tot);
          const Real L_cool = (u_int - u_int_eq) / fmax(t_cool, 1.0e-30);
          dJ_cool = alpha * sdetg * L_cool * (x1v * u_cov[1] - x2v * u_cov[0]) * dA;
        }

        Kokkos::atomic_add(&d_prof(b, 0), dA);
        Kokkos::atomic_add(&d_prof(b, 1), D_cons * dA);
        Kokkos::atomic_add(&d_prof(b, 2), -D_cons * vr_cyl * dA);
        Kokkos::atomic_add(&d_prof(b, 3), -(x1v * Sy - x2v * Sx) * vr_cyl * dA);
        Kokkos::atomic_add(&d_prof(b, 4), -D_cons * (x1v * vy - x2v * vx) * vr_cyl * dA);
        Kokkos::atomic_add(&d_prof(b, 5), r_Pi_rphi * dA);
        Kokkos::atomic_add(&d_prof(b, 6), dT_bh2 * dA);
        Kokkos::atomic_add(&d_prof(b, 7), dT_gas_ex * dA);
        Kokkos::atomic_add(&d_prof(b, 8), dT_newt_a * dA);
        Kokkos::atomic_add(&d_prof(b, 9), (x1v * dSy_s - x2v * dSx_s) * dA);
        Kokkos::atomic_add(&d_prof(b, 10), dD_s * dA);
        Kokkos::atomic_add(&d_prof(b, 11), D_cons * vphi_cyl * dA);
        Kokkos::atomic_add(&d_prof(b, 12), dJ_cool);
      });

      auto h_prof = Kokkos::create_mirror_view_and_copy(HostMemSpace(), d_prof);
#if MPI_PARALLEL_ENABLED
      MPI_Allreduce(MPI_IN_PLACE, h_prof.data(), nbin * 13, MPI_ATHENA_REAL, MPI_SUM,
                    MPI_COMM_WORLD);
#endif
      if (global_variable::my_rank == 0) {
        FILE *fp = std::fopen("emri_disk.radprof.dat", "a");
        if (fp != nullptr) {
          if (std::ftell(fp) == 0) {
            std::fprintf(
                fp,
                "# EMRI 2D radial Killing angular momentum & mass flux profiles\n"
                "# [1]=r_mid [2]=dr [3]=Sigma_avg [4]=Mdot_in [5]=Jdot_adv [6]=Jdot_adv_newt "
                "[7]=Jdot_visc [8]=dT_grav_dr [9]=dT_grav_gas_dr [10]=dT_newt_dr "
                "[11]=dT_sink_dr [12]=dMdot_sink_dr [13]=Jdot_grav_cum [14]=Jdot_newt_cum "
                "[15]=Jdot_sink_cum [16]=vphi_avg [17]=Jdot_cool_cum\n");
          }
          std::fprintf(fp, "# time=%.12e dt=%.12e orb=%.6f nbin=%d\n",
                       pm->time, pm->dt, pm->time / ed.t_orb, nbin);
          Real j_grav_cum = 0.0;
          Real j_newt_cum = 0.0;
          Real j_sink_cum = 0.0;
          Real j_cool_cum = 0.0;
          for (int b = 0; b < nbin; ++b) {
            const Real r_lo = rmin * exp(dlnr * static_cast<Real>(b));
            const Real r_hi = rmin * exp(dlnr * static_cast<Real>(b + 1));
            const Real r_mid = sqrt(r_lo * r_hi);
            const Real dr = r_hi - r_lo;
            const Real inv_dr = 1.0 / fmax(dr, 1.0e-30);

            const Real area_b = h_prof(b, 0);
            const Real mass_b = h_prof(b, 1);
            const Real sig_avg = (area_b > 0.0) ? (mass_b / area_b) : 0.0;
            const Real mdot_in = h_prof(b, 2) * inv_dr;
            const Real j_adv = h_prof(b, 3) * inv_dr;
            const Real j_adv_newt = h_prof(b, 4) * inv_dr;
            const Real j_visc = h_prof(b, 5) * inv_dr;
            const Real dt_grav_dr = h_prof(b, 6) * inv_dr;
            const Real dt_grav_gas_dr = h_prof(b, 7) * inv_dr;
            const Real dt_newt_dr = h_prof(b, 8) * inv_dr;
            const Real dt_sink_dr = h_prof(b, 9) * inv_dr;
            const Real dmdot_sink_dr = h_prof(b, 10) * inv_dr;
            j_grav_cum += h_prof(b, 7);
            j_newt_cum += h_prof(b, 8);
            j_sink_cum += h_prof(b, 9);
            j_cool_cum += h_prof(b, 12);
            const Real vphi_avg = (mass_b > 0.0) ? (h_prof(b, 11) / mass_b) : 0.0;

            std::fprintf(
                fp,
                "%.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e %.8e\n",
                r_mid, dr, sig_avg, mdot_in, j_adv, j_adv_newt, j_visc,
                dt_grav_dr, dt_grav_gas_dr, dt_newt_dr, dt_sink_dr, dmdot_sink_dr,
                j_grav_cum, j_newt_cum, j_sink_cum, vphi_avg, j_cool_cum);
          }
          std::fclose(fp);
        }
      }
    }
  }
}

//----------------------------------------------------------------------------------------
//! Physics & numerical diagnostics history output (19 MPI-safe columns).
void EmriDisk2DHistory(HistoryData *pdata, Mesh *pm) {
  const EmriDiskParams ed = g_ed;
  MeshBlockPack *pmbp = pm->pmb_pack;

  pdata->nhist = 20;
  pdata->label[0] = "M_disk";
  pdata->label[1] = "Lz_disk";
  pdata->label[2] = "M_hill";
  pdata->label[3] = "M_gap";
  pdata->label[4] = "Mdot_bh1";
  pdata->label[5] = "Mdot_sink2";
  pdata->label[6] = "T_grav_tot";
  pdata->label[7] = "T_grav_in";
  pdata->label[8] = "T_grav_out";
  pdata->label[9] = "T_grav_cut";
  pdata->label[10] = "T_newt_tot";
  pdata->label[11] = "P_grav_tot";
  pdata->label[12] = "hr_num";
  pdata->label[13] = "rho_max";
  pdata->label[14] = "W_max";
  pdata->label[15] = "ncell_flr";
  pdata->label[16] = "nmb_tot";
  pdata->label[17] = "x2_pos";
  pdata->label[18] = "y2_pos";
  pdata->label[19] = "Mdot_out";

  OrbitDualState st;
  EvalOrbitDual(ed, pm->time, st);

  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, nx1 = indcs.nx1;
  const int js = indcs.js, nx2 = indcs.nx2;
  const int ks = indcs.ks, nx3 = indcs.nx3;
  const int nmb = pmbp->nmb_thispack;
  const int nmkji = nmb * nx3 * nx2 * nx1;
  const int nkji = nx3 * nx2 * nx1;
  const int nji = nx2 * nx1;

  auto &size = pmbp->pmb->mb_size;
  auto &w0 = pmbp->pmhd->w0;
  auto &adm = pmbp->padm->adm;
  auto exc_floor = pmbp->pcoord->excision_floor;
  const bool check_exc = pmbp->pcoord->coord_data.bh_excise;
  const Real gm1 = ed.gamma_adi - 1.0;
  const int nmhd = pmbp->pmhd->nmhd;
  const dyngr::GRViscISParams visc_is = pmbp->pdyngr->GetViscISParams();
  Real U2_u[4] = {1.0, 0.0, 0.0, 0.0};
  Real U2_d[4] = {-1.0, 0.0, 0.0, 0.0};
  if (st.m2.v > 0.0) {
    EvalBH2FourVel(ed, st, U2_u, U2_d);
  }
  const Real u2u0 = U2_u[0], u2u1 = U2_u[1], u2u2 = U2_u[2], u2u3 = U2_u[3];
  const Real u2d0 = U2_d[0], u2d1 = U2_d[1], u2d2 = U2_d[2], u2d3 = U2_d[3];

  const Real w_gap = fmax(2.0 * ed.r_hill, 2.0 * ed.h_over_r * ed.r_orb);
  const Real r_flux = 2.5 * fmax(st.m1.v, 0.5 * ed.m_tot);
  const Real dr_flux = 0.5 * fmax(st.m1.v, 0.5 * ed.m_tot);
  const Real r_out_flux = 0.85 * ed.r_damp;
  const Real dr_out_flux = 4.0 * ed.m_tot;

  array_sum::GlobalSum sum_loc;
  Kokkos::parallel_reduce("emri_disk_hist_sum", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int &idx, array_sum::GlobalSum &lsum) {
    const int m = idx / nkji;
    const int k = (idx - m * nkji) / nji + ks;
    const int j = (idx - m * nkji - (k - ks) * nji) / nx1 + js;
    const int i = (idx - m * nkji - (k - ks) * nji - (j - js) * nx1) + is;

    array_sum::GlobalSum v;
    for (int n = 0; n < NREDUCTION_VARIABLES; ++n) {
      v.the_array[n] = 0.0;
    }

    if (check_exc && exc_floor(m, k, j, i)) {
      lsum += v;
      return;
    }

    const Real x1v = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
    const Real x2v = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
    const Real dA = size.d_view(m).dx1 * size.d_view(m).dx2;

    const Real r_cyl = sqrt(x1v * x1v + x2v * x2v);
    const Real dx1 = x1v - st.x1[0].v;
    const Real dy1 = x2v - st.x1[1].v;
    const Real r1 = sqrt(dx1 * dx1 + dy1 * dy1);

    const Real dx2 = x1v - st.x2[0].v;
    const Real dy2 = x2v - st.x2[1].v;
    const Real r2 = sqrt(dx2 * dx2 + dy2 * dy2);

    if (r1 <= 2.0 * st.m1.v || r_cyl >= ed.r_damp) {
      lsum += v;
      return;
    }

    const Real g00 = adm.g_dd(m, 0, 0, k, j, i);
    const Real g01 = adm.g_dd(m, 0, 1, k, j, i);
    const Real g02 = adm.g_dd(m, 0, 2, k, j, i);
    const Real g11 = adm.g_dd(m, 1, 1, k, j, i);
    const Real g12 = adm.g_dd(m, 1, 2, k, j, i);
    const Real g22 = adm.g_dd(m, 2, 2, k, j, i);
    const Real detg = adm::SpatialDet(g00, g01, g02, g11, g12, g22);
    const Real sdetg = sqrt(fmax(detg, 1.0e-30));
    const Real alpha = adm.alpha(m, k, j, i);
    const Real bx = adm.beta_u(m, 0, k, j, i);
    const Real by = adm.beta_u(m, 1, k, j, i);
    const Real bz = adm.beta_u(m, 2, k, j, i);

    Real uxx, uxy, uxz, uyy, uyz, uzz;
    adm::SpatialInv(1.0 / fmax(detg, 1.0e-30), g00, g01, g02, g11, g12, g22,
                    &uxx, &uxy, &uxz, &uyy, &uyz, &uzz);

    const Real rho = w0(m, IDN, k, j, i);
    const Real ux = w0(m, IVX, k, j, i);
    const Real uy = w0(m, IVY, k, j, i);
    const Real uz = w0(m, IVZ, k, j, i);
    const Real press = w0(m, IPR, k, j, i);

    const Real u_cov[3] = {
      g00 * ux + g01 * uy + g02 * uz,
      g01 * ux + g11 * uy + g12 * uz,
      g02 * ux + g12 * uy + g22 * uz
    };
    const Real W = sqrt(1.0 + fmax(ux * u_cov[0] + uy * u_cov[1] + uz * u_cov[2], 0.0));
    const Real h_ent = 1.0 + (ed.gamma_adi / gm1) * (press / fmax(rho, 1.0e-30));
    const Real D_cons = sdetg * rho * W;
    const Real rhohW = sdetg * rho * h_ent * W;
    const Real Sx = rhohW * u_cov[0];
    const Real Sy = rhohW * u_cov[1];

    v.the_array[0] = D_cons * dA;                         // M_disk
    v.the_array[1] = (x1v * Sy - x2v * Sx) * dA;          // Lz_disk
    if (ed.q_mass > 0.0 && r2 <= ed.r_hill) {
      v.the_array[2] = D_cons * dA;                       // M_hill
    }
    if (ed.q_mass > 0.0 && fabs(r_cyl - ed.r_orb) <= w_gap) {
      v.the_array[3] = D_cons * dA;                       // M_gap
    }

    // Accretion rate onto primary BH across annulus r1 in [r_flux - dr/2, r_flux + dr/2]
    if (fabs(r1 - r_flux) <= 0.5 * dr_flux) {
      const Real vx_coord = alpha * ux / W - bx;
      const Real vy_coord = alpha * uy / W - by;
      const Real vx_rel = vx_coord - st.v1[0].v;
      const Real vy_rel = vy_coord - st.v1[1].v;
      const Real vr_rel = (dx1 * vx_rel + dy1 * vy_rel) / fmax(r1, 1.0e-12);
      v.the_array[4] = -(D_cons * vr_rel * dA) / dr_flux;
    }

    // Outer disk mass-feeding inflow rate across annulus r in [r_out_flux - dr/2, r_out_flux + dr/2]
    if (fabs(r_cyl - r_out_flux) <= 0.5 * dr_out_flux) {
      const Real vx_coord = alpha * ux / W - bx;
      const Real vy_coord = alpha * uy / W - by;
      const Real vr_cyl = (x1v * vx_coord + x2v * vy_coord) / fmax(r_cyl, 1.0e-12);
      v.the_array[19] = -(D_cons * vr_cyl * dA) / dr_out_flux;
    }

    // Secondary sink accretion rate (4D-covariant proper-time rate)
    Real T_scal_h[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
    Real Pi4_h[4][4] = {{0.0}};
    if (visc_is.enable) {
      const int nvisc = visc_is.is_2d ? 4 : 6;
      for (int s = 0; s < nvisc; ++s) {
        T_scal_h[s] = w0(m, nmhd + visc_is.scal_offset + s, k, j, i);
      }
      const Real g3d[6] = {g00, g01, g02, g11, g12, g22};
      const Real g3u[6] = {uxx, uxy, uxz, uyy, uyz, uzz};
      const Real uu_loc[3] = {ux, uy, uz};
      const Real beta_loc[3] = {bx, by, bz};
      Real eta_v = 0.0, Ev = 0.0, Sv[3], ttf[3][3], Piuu[3][3], Piud[3][3];
      dyngr::ComputeViscStress3p1(visc_is, rho, h_ent, uu_loc, g3d, g3u, T_scal_h,
                                  x1v, x2v, 0.0, eta_v, ttf, Ev, Sv, Piuu, Piud);
      dyngr::ComputeViscT4uu(alpha, beta_loc, Ev, Sv, g3u, Piuu, Pi4_h);
    }

    if (ed.sink_2_enable && st.m2.v > 0.0 && ed.sink_2_radius > 0.0) {
      const Real U2_u_l[4] = {u2u0, u2u1, u2u2, u2u3};
      const Real U2_d_l[4] = {u2d0, u2d1, u2d2, u2d3};
      Real dD_s, dSx_s, dSy_s, dSz_s, dTau_s, dm2_g, fdr_d, vxs_d, vys_d;
      Real u2h_dx_h, u2h_dy_h, u0_cov_h, u2h_d0_h;
      if (EvalSink2Rates(ed, st, U2_u_l, U2_d_l, x1v, x2v,
                         g00, g01, g02, g11, g12, g22,
                         alpha, bx, by, bz, rho, ux, uy, uz, press,
                         u_cov, W, sdetg, gm1, -1.0,
                         dD_s, dSx_s, dSy_s, dSz_s, dTau_s,
                         dm2_g, fdr_d, vxs_d, vys_d,
                         u2h_dx_h, u2h_dy_h, u0_cov_h, u2h_d0_h)) {
        v.the_array[5] = dD_s * dA;
      }
    }

    // Exact GR gravitational torque & power on secondary from h^{(2)}_{mu nu} (incl. Pi^{mu nu})
    if (st.m2.v > 0.0) {
      Real fx_gas = 0.0, fy_gas = 0.0, dT_bh2 = 0.0, dT_gas_ex = 0.0, dT_newt_a = 0.0;
      Real dP_bh2 = 0.0, dP_gas_ex = 0.0, dP_newt_a = 0.0;
      EvalGRGravForce2(ed, st, x1v, x2v, sdetg, alpha, bx, by, bz,
                       uxx, uxy, uxz, uyy, uyz, uzz,
                       rho, ux, uy, uz, press, W, h_ent, Pi4_h,
                       fx_gas, fy_gas, dT_bh2, dT_gas_ex, dT_newt_a,
                       dP_bh2, dP_gas_ex, dP_newt_a);

      const Real dT = dT_bh2 * dA;
      const Real dP = dP_bh2 * dA;
      v.the_array[6] = dT;
      if (r2 > 0.5 * ed.r_hill) {
        if (r_cyl < st.r_rel) {
          v.the_array[7] = dT;
        } else {
          v.the_array[8] = dT;
        }
      }
      const Real r_cut = fmax(0.5 * ed.r_hill, 0.25 * ed.h_over_r * ed.r_orb);
      const Real w_cut = 1.0 - exp(-(r2 * r2) / (r_cut * r_cut));
      v.the_array[9] = dT * w_cut;
      v.the_array[10] = dT_newt_a * dA;
      v.the_array[11] = dP;
    }

    // Mass-weighted c_s / v_K numerator
    const Real cs = sqrt(ed.gamma_adi * press / fmax(rho * h_ent, 1.0e-30));
    const Real r_eff = sqrt(r_cyl * r_cyl + ed.r_temp_soft * ed.r_temp_soft);
    const Real vK = sqrt(ed.m_tot / r_eff);
    v.the_array[12] = D_cons * (cs / vK) * dA;

    if (rho <= 2.0 * ed.dfloor) {
      v.the_array[15] = 1.0;
    }

    lsum += v;
  }, Kokkos::Sum<array_sum::GlobalSum>(sum_loc));

  Real rho_max_loc = 0.0, W_max_loc = 1.0;
  Kokkos::parallel_reduce("emri_disk_hist_max", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int &idx, Real &l_rmax, Real &l_wmax) {
    const int m = idx / nkji;
    const int k = (idx - m * nkji) / nji + ks;
    const int j = (idx - m * nkji - (k - ks) * nji) / nx1 + js;
    const int i = (idx - m * nkji - (k - ks) * nji - (j - js) * nx1) + is;
    if (check_exc && exc_floor(m, k, j, i)) return;

    const Real x1v = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
    const Real x2v = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
    const Real dx1 = x1v - st.x1[0].v;
    const Real dy1 = x2v - st.x1[1].v;
    const Real r1 = sqrt(dx1 * dx1 + dy1 * dy1);
    if (r1 <= 2.0 * st.m1.v) return;

    const Real rho = w0(m, IDN, k, j, i);
    const Real ux = w0(m, IVX, k, j, i);
    const Real uy = w0(m, IVY, k, j, i);
    const Real uz = w0(m, IVZ, k, j, i);
    const Real g00 = adm.g_dd(m, 0, 0, k, j, i);
    const Real g01 = adm.g_dd(m, 0, 1, k, j, i);
    const Real g02 = adm.g_dd(m, 0, 2, k, j, i);
    const Real g11 = adm.g_dd(m, 1, 1, k, j, i);
    const Real g12 = adm.g_dd(m, 1, 2, k, j, i);
    const Real g22 = adm.g_dd(m, 2, 2, k, j, i);
    const Real usq = g00 * ux * ux + 2.0 * g01 * ux * uy + 2.0 * g02 * ux * uz +
                     g11 * uy * uy + 2.0 * g12 * uy * uz + g22 * uz * uz;
    const Real W = sqrt(1.0 + fmax(usq, 0.0));
    l_rmax = fmax(l_rmax, rho);
    l_wmax = fmax(l_wmax, W);
  }, Kokkos::Max<Real>(rho_max_loc), Kokkos::Max<Real>(W_max_loc));

#if MPI_PARALLEL_ENABLED
  MPI_Allreduce(MPI_IN_PLACE, &rho_max_loc, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE, &W_max_loc, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif

  for (int n = 0; n < 13; ++n) {
    pdata->hdata[n] = sum_loc.the_array[n];
  }
  pdata->hdata[13] = (global_variable::my_rank == 0) ? rho_max_loc : 0.0;
  pdata->hdata[14] = (global_variable::my_rank == 0) ? W_max_loc : 0.0;
  pdata->hdata[15] = sum_loc.the_array[15];
  pdata->hdata[16] = (global_variable::my_rank == 0) ? static_cast<Real>(pm->nmb_total) : 0.0;
  pdata->hdata[17] = (global_variable::my_rank == 0) ? st.x2[0].v : 0.0;
  pdata->hdata[18] = (global_variable::my_rank == 0) ? st.x2[1].v : 0.0;
  pdata->hdata[19] = sum_loc.the_array[19];

  if (ed.sink_diag_enable || ed.radprof_enable) {
    EmriDisk2DSinkDiagAndRadProf(pm, st, sum_loc);
  }
}

}  // namespace

//----------------------------------------------------------------------------------------
//! \fn ProblemGenerator::EmriDisk2D()
//! \brief Problem generator for 2D equatorial relativistic EMRI-disk interaction.
void ProblemGenerator::EmriDisk2D(ParameterInput *pin, const bool restart) {
  MeshBlockPack *pmbp = pmy_mesh_->pmb_pack;
  if (!pmbp->pcoord->is_dynamical_relativistic || pmbp->pmhd == nullptr ||
      pmbp->padm == nullptr || !pmy_mesh_->two_d || pmy_mesh_->three_d) {
    if (global_variable::my_rank == 0) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
                << "emri_disk_2d requires 2D (nx3=1) Dynamical GRMHD (<adm> + <mhd>)"
                << std::endl;
    }
    std::exit(EXIT_FAILURE);
  }

  g_ed.mass_ratio = pin->GetOrAddReal("problem", "mass_ratio", 100.0);
  g_ed.q_mass = (g_ed.mass_ratio > 0.0) ? (1.0 / g_ed.mass_ratio) : 0.0;
  g_ed.m_tot = pin->GetOrAddReal("problem", "m_tot", 1.0);
  g_ed.a1 = pin->GetOrAddReal("problem", "a1", 0.0);
  g_ed.r_orb = pin->GetOrAddReal("problem", "r_orb", 10.0);
  g_ed.phi0 = pin->GetOrAddReal("problem", "phi0", 0.0);
  g_ed.ecc = pin->GetOrAddReal("problem", "ecc", 0.0);
  g_ed.chi0 = pin->GetOrAddReal("problem", "chi0", 0.0);
  if (g_ed.ecc < 0.0 || g_ed.ecc >= 1.0) {
    if (global_variable::my_rank == 0) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
                << "emri_disk_2d requires 0 <= ecc < 1, got ecc=" << g_ed.ecc << std::endl;
    }
    std::exit(EXIT_FAILURE);
  }
  if (g_ed.ecc > 0.0) {
    std::string geo_err;
    if (!emri_geo::InitKerrEccTable(g_ed.m_tot, g_ed.a1, g_ed.r_orb, g_ed.ecc,
                                    g_ed.phi0, g_ed.chi0, g_ed.ecc_tbl, &geo_err)) {
      if (global_variable::my_rank == 0) {
        std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
                  << "InitKerrEccTable failed: " << geo_err << std::endl;
      }
      std::exit(EXIT_FAILURE);
    }
    g_ed.omega_orb = g_ed.ecc_tbl.omega_phi;
    g_ed.t_orb = g_ed.ecc_tbl.t_phi;
  } else {
    g_ed.omega_orb = sqrt(g_ed.m_tot) /
                     (pow(g_ed.r_orb, 1.5) + g_ed.a1 * pow(g_ed.m_tot, 1.5));
    g_ed.t_orb = 2.0 * M_PI / g_ed.omega_orb;
  }
  g_ed.t_ramp_orbits = pin->GetOrAddReal("problem", "t_ramp_orbits", 1.0);
  g_ed.t_ramp = g_ed.t_ramp_orbits * g_ed.t_orb;

  g_ed.h_over_r = pin->GetOrAddReal("problem", "h_over_r", 0.07);
  g_ed.soft_1 = pin->GetOrAddReal("problem", "soft_1", 1.0e-4 * g_ed.m_tot);
  const Real soft2_in = pin->GetOrAddReal("problem", "soft_2", -1.0);
  g_ed.soft_2 = (soft2_in > 0.0) ? soft2_in : (0.5 * g_ed.h_over_r * g_ed.r_orb);
  g_ed.r_exc1 = pin->GetOrAddReal("problem", "r_exc1", 1.15);
  g_ed.r_flux_exc1 = pin->GetOrAddReal("problem", "r_flux_exc1", 1.40);
  g_ed.r_hill = (g_ed.q_mass > 0.0) ? (g_ed.r_orb * pow(g_ed.q_mass / 3.0, 1.0 / 3.0)) : 0.0;

  g_ed.rho_scale = pin->GetOrAddReal("problem", "rho_scale", 1.0);
  g_ed.sigma_slope = pin->GetOrAddReal("problem", "sigma_slope", 0.5);
  g_ed.r_edge = pin->GetOrAddReal("problem", "r_edge", 0.0);
  g_ed.w_edge = pin->GetOrAddReal("problem", "w_edge", 0.8);
  g_ed.r_cut = pin->GetOrAddReal("problem", "r_cut", 2.5);
  g_ed.n_cut = pin->GetOrAddReal("problem", "n_cut", 4.0);
  g_ed.r_isco = pin->GetOrAddReal("problem", "r_isco", 6.0);
  g_ed.r_temp_soft = pin->GetOrAddReal("problem", "r_temp_soft", 1.0);
  g_ed.rho_cav = pin->GetOrAddReal("problem", "rho_cav", 1.0e-3);
  g_ed.rho_atm = pin->GetOrAddReal("problem", "rho_atm", 1.0e-5);
  g_ed.gamma_adi = pmbp->pmhd->peos->eos_data.gamma;
  g_ed.dfloor = pin->GetOrAddReal("mhd", "dfloor", 1.0e-7);
  g_ed.bh_excise = pmbp->pcoord->coord_data.bh_excise;
  g_ed.dexcise = g_ed.bh_excise ? pmbp->pcoord->coord_data.dexcise : g_ed.dfloor;
  g_ed.texcise = g_ed.bh_excise ? pmbp->pcoord->coord_data.texcise : 1.0e-5;

  g_ed.visc_alpha = pin->GetOrAddReal("problem", "visc_alpha", 0.0);
  g_ed.visc_nu0 = pin->GetOrAddReal("problem", "visc_nu0", 0.0);
  if (pmbp->pdyngr != nullptr && pmbp->pdyngr->HasViscIS()) {
    const dyngr::GRViscISParams vp = pmbp->pdyngr->GetViscISParams();
    if (g_ed.visc_nu0 <= 0.0 && vp.visc_nu0 > 0.0) g_ed.visc_nu0 = vp.visc_nu0;
    if (g_ed.visc_alpha <= 0.0 && vp.visc_alpha > 0.0) g_ed.visc_alpha = vp.visc_alpha;
  }
  g_ed.beta_cool = pin->GetOrAddReal("problem", "beta_cool", 0.1);
  g_ed.r_damp = pin->GetOrAddReal("problem", "r_damp", 96.0);
  g_ed.r_feed = pin->GetOrAddReal("problem", "r_feed", 116.0);
  g_ed.r_outer = pin->GetOrAddReal("problem", "r_outer", 128.0);
  g_ed.damp_rate = pin->GetOrAddReal("problem", "damp_rate", 1.0);
  g_ed.const_mdot_feed = pin->GetOrAddBoolean("problem", "const_mdot_feed", false);
  g_ed.sink_2_enable = pin->GetOrAddBoolean("problem", "sink_2_enable", false);
  g_ed.sink_2_radius = pin->GetOrAddReal("problem", "sink_2_radius", 0.35);
  g_ed.sink_2_rate = pin->GetOrAddReal("problem", "sink_2_rate", 0.5);
  g_ed.sink_2_mode = pin->GetOrAddInteger("problem", "sink_2_mode", 0);
  g_ed.sink_diag_enable = pin->GetOrAddBoolean("problem", "sink_diag_enable", false);
  g_ed.radprof_enable = pin->GetOrAddBoolean("problem", "radprof_enable", false);
  g_ed.radprof_nbin = pin->GetOrAddInteger("problem", "radprof_nbin", 160);
  g_ed.radprof_rmin = pin->GetOrAddReal("problem", "radprof_rmin", 2.05);
  const Real rp_rmax_in = pin->GetOrAddReal("problem", "radprof_rmax", -1.0);
  g_ed.radprof_rmax = (rp_rmax_in > g_ed.radprof_rmin) ? rp_rmax_in : g_ed.r_damp;
  g_ed.radprof_stride = pin->GetOrAddInteger("problem", "radprof_stride", 20);

  g_ed.r_lev1 = pin->GetOrAddReal("problem", "r_lev1", 64.0);
  g_ed.r_lev2 = pin->GetOrAddReal("problem", "r_lev2", 36.0);
  g_ed.r_lev3 = pin->GetOrAddReal("problem", "r_lev3", 22.0);
  g_ed.r_lev4 = pin->GetOrAddReal("problem", "r_lev4", 14.5);
  g_ed.bh1_level = pin->GetOrAddInteger("problem", "bh1_level", 5);
  g_ed.bh2_level = pin->GetOrAddInteger("problem", "bh2_level", 5);
  g_ed.r_track1 = pin->GetOrAddReal("problem", "r_track1", 4.5);
  const Real rt2_in = pin->GetOrAddReal("problem", "r_track2", -1.0);
  g_ed.r_track2 = (rt2_in > 0.0) ? rt2_in : std::max(2.5 * g_ed.r_hill, 2.5);
  g_ed.r_track1_l6 = pin->GetOrAddReal("problem", "r_track1_l6", 3.0);
  const Real rt2_l6_in = pin->GetOrAddReal("problem", "r_track2_l6", -1.0);
  g_ed.r_track2_l6 = (rt2_l6_in > 0.0) ? rt2_l6_in : std::max(1.5 * g_ed.r_hill, 1.25);
  g_ed.amr_hyst = pin->GetOrAddReal("problem", "amr_hyst", 1.25);

  // Enroll ADM setter, AMR criterion, user sources, and history BEFORE restart check
  pmbp->padm->SetADMVariables = &SetADMVariablesEmriDisk;
  user_ref_func = &EmriDisk2DRefinement;
  user_srcs_func = &EmriDisk2DSrcTerms;
  user_hist_func = &EmriDisk2DHistory;

  if (restart) {
    pmbp->padm->adm_time = pmy_mesh_->time;
    SetADMVariablesEmriDisk(pmbp);
    return;
  }

  // Evaluate t = 0 ADM metric and moving excision masks first
  pmbp->padm->adm_time = 0.0;
  SetADMVariablesEmriDisk(pmbp);

  // Zero magnetic fields (pure GR hydro limit of DynGRMHD)
  Kokkos::deep_copy(pmbp->pmhd->b0.x1f, 0.0);
  Kokkos::deep_copy(pmbp->pmhd->b0.x2f, 0.0);
  Kokkos::deep_copy(pmbp->pmhd->b0.x3f, 0.0);
  Kokkos::deep_copy(pmbp->pmhd->bcc0, 0.0);

  auto &indcs = pmy_mesh_->mb_indcs;
  const int ng = indcs.ng;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1 + 2 * ng;
  const int n2 = (indcs.nx2 > 1) ? (indcs.nx2 + 2 * ng) : 1;
  const int n3 = (indcs.nx3 > 1) ? (indcs.nx3 + 2 * ng) : 1;
  const int nmb = pmbp->nmb_thispack;
  auto &size = pmbp->pmb->mb_size;
  auto &w0 = pmbp->pmhd->w0;
  auto &adm = pmbp->padm->adm;
  auto exc_floor = pmbp->pcoord->excision_floor;
  const int nscal = pmbp->pmhd->nscalars;
  const int nmhd = pmbp->pmhd->nmhd;
  const EmriDiskParams ed = g_ed;
  const dyngr::GRViscISParams visc_is = pmbp->pdyngr->GetViscISParams();

  par_for("emri_disk_init", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real x1v = CellCenterX(i - is, indcs.nx1, size.d_view(m).x1min, size.d_view(m).x1max);
    const Real x2v = CellCenterX(j - js, indcs.nx2, size.d_view(m).x2min, size.d_view(m).x2max);
    if (ed.bh_excise && exc_floor(m, k, j, i)) {
      w0(m, IDN, k, j, i) = ed.dexcise;
      w0(m, IVX, k, j, i) = 0.0;
      w0(m, IVY, k, j, i) = 0.0;
      w0(m, IVZ, k, j, i) = 0.0;
      w0(m, IPR, k, j, i) = ed.dexcise * ed.texcise;
    } else {
      const Real beta_loc[3] = {
        adm.beta_u(m, 0, k, j, i),
        adm.beta_u(m, 1, k, j, i),
        adm.beta_u(m, 2, k, j, i)
      };
      Real rho_eq = 0.0, p_eq = 0.0, ut_eq[3] = {0.0, 0.0, 0.0};
      EvalDiskEquilibrium(ed, x1v, x2v, beta_loc, rho_eq, p_eq, ut_eq);
      w0(m, IDN, k, j, i) = rho_eq;
      w0(m, IVX, k, j, i) = ut_eq[0];
      w0(m, IVY, k, j, i) = ut_eq[1];
      w0(m, IVZ, k, j, i) = ut_eq[2];
      w0(m, IPR, k, j, i) = p_eq;
    }
    for (int r = 0; r < nscal; ++r) {
      w0(m, nmhd + r, k, j, i) = 0.0;
    }
    if (visc_is.enable) {
      // Smooth zero-stress initial state: tau^0_{ab}(0) = 0 => T_{ab}(0) = -zeta * Delta_{ab}(0)
      Real nu_l = 0.0, zeta_l = 0.0, dz_l[3], wh_l = 0.0;
      dyngr::EvalNuZetaAndGrad(visc_is, x1v, x2v, 0.0, nu_l, zeta_l, dz_l, wh_l);
      const Real g_mat[3][3] = {
        {adm.g_dd(m, 0, 0, k, j, i), adm.g_dd(m, 0, 1, k, j, i), adm.g_dd(m, 0, 2, k, j, i)},
        {adm.g_dd(m, 0, 1, k, j, i), adm.g_dd(m, 1, 1, k, j, i), adm.g_dd(m, 1, 2, k, j, i)},
        {adm.g_dd(m, 0, 2, k, j, i), adm.g_dd(m, 1, 2, k, j, i), adm.g_dd(m, 2, 2, k, j, i)}
      };
      const Real uu_i[3] = {w0(m, IVX, k, j, i), w0(m, IVY, k, j, i), w0(m, IVZ, k, j, i)};
      Real u_d[3];
      for (int a = 0; a < 3; ++a) {
        u_d[a] = g_mat[a][0] * uu_i[0] + g_mat[a][1] * uu_i[1] + g_mat[a][2] * uu_i[2];
      }
      Real T0_dd[3][3];
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          T0_dd[a][b] = -zeta_l * (g_mat[a][b] + u_d[a] * u_d[b]);
        }
      }
      Real T0_sc[6];
      dyngr::PackAuxTensor(visc_is.is_2d, T0_dd, T0_sc);
      const int nvisc = visc_is.is_2d ? 4 : 6;
      for (int s = 0; s < nvisc; ++s) {
        w0(m, nmhd + visc_is.scal_offset + s, k, j, i) = T0_sc[s];
      }
    }
  });

  // Convert initialized primitives to conserved variables across full meshblock (incl. ghosts)
  pmbp->pdyngr->PrimToConInit(0, n1 - 1, 0, n2 - 1, 0, n3 - 1);

  if (global_variable::my_rank == 0) {
    std::cout << "[emri_disk_2d] Initialized Q=" << g_ed.mass_ratio
              << " (q=" << g_ed.q_mass << "), r_orb=" << g_ed.r_orb
              << ", ecc=" << g_ed.ecc << ", T_orb=" << g_ed.t_orb
              << ", soft_2=" << g_ed.soft_2
              << ", r_hill=" << g_ed.r_hill << ", r_track2=" << g_ed.r_track2
              << ", bh1_level=" << g_ed.bh1_level << ", bh2_level=" << g_ed.bh2_level
              << std::endl;
    if (g_ed.ecc > 0.0) {
      std::cout << "[emri_disk_2d] Eccentric Kerr geodesic: p=" << g_ed.ecc_tbl.p
                << ", e=" << g_ed.ecc_tbl.ecc << ", a1=" << g_ed.ecc_tbl.a1
                << ", r_p=" << g_ed.ecc_tbl.r_peri << ", r_a=" << g_ed.ecc_tbl.r_apo
                << ", a_semi=" << g_ed.ecc_tbl.a_semi
                << ", E=" << g_ed.ecc_tbl.geo_E << ", L=" << g_ed.ecc_tbl.geo_L
                << ", T_rad=" << g_ed.ecc_tbl.t_rad << ", T_phi=" << g_ed.ecc_tbl.t_phi
                << ", dPhi_r=" << g_ed.ecc_tbl.dphi_rad
                << ", fourier_err=" << g_ed.ecc_tbl.max_fourier_err << std::endl;
    }
  }
}
