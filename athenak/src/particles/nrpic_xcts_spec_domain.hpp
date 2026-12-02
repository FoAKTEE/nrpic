#ifndef PARTICLES_NRPIC_XCTS_SPEC_DOMAIN_HPP_
#define PARTICLES_NRPIC_XCTS_SPEC_DOMAIN_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_xcts_spec_domain.hpp
//! \brief Conforming multi-block spectral / Interior-Penalty DG domain infrastructure
//! for the GPU-accelerated SpECTRE-style XCTS initial-data solver:
//!   - Legendre-Gauss-Lobatto (LGL) nodes, weights, differentiation & p-MG interp matrices
//!   - 3D forward-mode AD (Dual3) for exact curvilinear coordinate Jacobians & normals
//!   - Right-handed Equiangular Cubed-Sphere wedges, Oblate+Boosted Kerr-Schild horizon
//!     shells, Filled Cubes, Double-Cube Binary Envelopes, Log & Inverse (1/r) Outer Shells
//!   - Single-BH, Binary-BH / EMRI, and Flat Box conforming builders + uniform h-refine
//!   - Exact 4-corner geometric face matcher, startup conformity verifier & fast GPU
//!     inverse map EvalSpectralAtPoint

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

#include "athena.hpp"
#include "particles/nrpic_sks.hpp"

namespace particles {
namespace nrpic_xcts_spec {

constexpr int kSpecMaxN = 16;

//----------------------------------------------------------------------------------------
//! \struct Dual3
//! \brief 3D first-order forward-mode dual number (v, d/dxi0, d/dxi1, d/dxi2).

struct Dual3 {
  Real v, d0, d1, d2;

  KOKKOS_INLINE_FUNCTION
  Dual3() : v(0.0), d0(0.0), d1(0.0), d2(0.0) {}

  KOKKOS_INLINE_FUNCTION
  Dual3(const Real val) : v(val), d0(0.0), d1(0.0), d2(0.0) {}

  KOKKOS_INLINE_FUNCTION
  Dual3(const Real val, const Real a0, const Real a1, const Real a2)
      : v(val), d0(a0), d1(a1), d2(a2) {}

  KOKKOS_INLINE_FUNCTION Dual3 operator-() const { return Dual3(-v, -d0, -d1, -d2); }
};

KOKKOS_INLINE_FUNCTION Dual3 operator+(const Dual3 &a, const Dual3 &b) {
  return Dual3(a.v + b.v, a.d0 + b.d0, a.d1 + b.d1, a.d2 + b.d2);
}
KOKKOS_INLINE_FUNCTION Dual3 operator-(const Dual3 &a, const Dual3 &b) {
  return Dual3(a.v - b.v, a.d0 - b.d0, a.d1 - b.d1, a.d2 - b.d2);
}
KOKKOS_INLINE_FUNCTION Dual3 operator*(const Dual3 &a, const Dual3 &b) {
  return Dual3(a.v * b.v, a.d0 * b.v + a.v * b.d0, a.d1 * b.v + a.v * b.d1,
               a.d2 * b.v + a.v * b.d2);
}
KOKKOS_INLINE_FUNCTION Dual3 operator/(const Dual3 &a, const Dual3 &b) {
  const Real ib = 1.0 / b.v, ib2 = ib * ib;
  return Dual3(a.v * ib, (a.d0 * b.v - a.v * b.d0) * ib2,
               (a.d1 * b.v - a.v * b.d1) * ib2, (a.d2 * b.v - a.v * b.d2) * ib2);
}
KOKKOS_INLINE_FUNCTION Dual3 operator+(const Real a, const Dual3 &b) { return Dual3(a) + b; }
KOKKOS_INLINE_FUNCTION Dual3 operator+(const Dual3 &a, const Real b) { return a + Dual3(b); }
KOKKOS_INLINE_FUNCTION Dual3 operator-(const Real a, const Dual3 &b) { return Dual3(a) - b; }
KOKKOS_INLINE_FUNCTION Dual3 operator-(const Dual3 &a, const Real b) { return a - Dual3(b); }
KOKKOS_INLINE_FUNCTION Dual3 operator*(const Real a, const Dual3 &b) { return Dual3(a) * b; }
KOKKOS_INLINE_FUNCTION Dual3 operator*(const Dual3 &a, const Real b) { return a * Dual3(b); }
KOKKOS_INLINE_FUNCTION Dual3 operator/(const Real a, const Dual3 &b) { return Dual3(a) / b; }
KOKKOS_INLINE_FUNCTION Dual3 operator/(const Dual3 &a, const Real b) {
  const Real ib = 1.0 / b;
  return Dual3(a.v * ib, a.d0 * ib, a.d1 * ib, a.d2 * ib);
}
KOKKOS_INLINE_FUNCTION Dual3 d3sqrt(const Dual3 &a) {
  const Real s = sqrt(fmax(a.v, 1.0e-300));
  const Real is = (a.v > 1.0e-300) ? (0.5 / s) : 0.0;
  return Dual3(s, a.d0 * is, a.d1 * is, a.d2 * is);
}
KOKKOS_INLINE_FUNCTION Dual3 d3exp(const Dual3 &a) {
  const Real e = exp(a.v);
  return Dual3(e, e * a.d0, e * a.d1, e * a.d2);
}
KOKKOS_INLINE_FUNCTION Dual3 d3tan(const Dual3 &a) {
  const Real t = tan(a.v), sec2 = 1.0 + t * t;
  return Dual3(t, sec2 * a.d0, sec2 * a.d1, sec2 * a.d2);
}

//----------------------------------------------------------------------------------------
//! \brief LGL quadrature nodes, weights, barycentric weights, differentiation & interp.

inline void ComputeLegendre(const int p, const Real x, Real &Pn, Real &dPn) {
  if (p == 0) { Pn = 1.0; dPn = 0.0; return; }
  if (p == 1) { Pn = x;   dPn = 1.0; return; }
  Real p0 = 1.0, p1 = x;
  for (int k = 2; k <= p; ++k) {
    const Real pk = ((2 * k - 1) * x * p1 - (k - 1) * p0) / static_cast<Real>(k);
    p0 = p1;
    p1 = pk;
  }
  Pn = p1;
  if (std::fabs(1.0 - x * x) < 1.0e-15) {
    const Real sgn = (x > 0.0) ? 1.0 : ((p % 2 == 0) ? -1.0 : 1.0);
    dPn = sgn * 0.5 * static_cast<Real>(p * (p + 1));
  } else {
    dPn = static_cast<Real>(p) * (p0 - x * p1) / (1.0 - x * x);
  }
}

inline void ComputeLGL(const int N, Real xi[kSpecMaxN], Real w[kSpecMaxN],
                       Real bary[kSpecMaxN], Real D[kSpecMaxN][kSpecMaxN]) {
  const int p = N - 1;
  xi[0] = -1.0;
  xi[N - 1] = 1.0;
  for (int j = 1; j < N - 1; ++j) {
    // Accurate initial guess from Chebyshev-Gauss-Lobatto + interior shift
    Real x = -std::cos(M_PI * static_cast<Real>(j) / static_cast<Real>(p));
    for (int it = 0; it < 25; ++it) {
      Real P0, dP0, Pm1, dPm1, Pp1, dPp1;
      ComputeLegendre(p, x, P0, dP0);
      ComputeLegendre(p - 1, x, Pm1, dPm1);
      ComputeLegendre(p + 1, x, Pp1, dPp1);
      // Roots of (1 - x^2) P_p'(x) = p*(p+1)/(2p+1)*(P_{p-1} - P_{p+1})
      // Use derivative relation d/dx[P_p'] = (2x P_p' - p(p+1) P_p) / (1 - x^2)
      const Real d2P0 = (2.0 * x * dP0 - static_cast<Real>(p * (p + 1)) * P0) /
                        (1.0 - x * x);
      const Real dx = -dP0 / d2P0;
      x += dx;
      if (std::fabs(dx) < 1.0e-15) break;
    }
    xi[j] = x;
  }
  for (int j = 0; j < N; ++j) {
    Real P0, dP0;
    ComputeLegendre(p, xi[j], P0, dP0);
    w[j] = 2.0 / (static_cast<Real>(N * p) * P0 * P0);
  }
  for (int j = 0; j < N; ++j) {
    Real prod = 1.0;
    for (int k = 0; k < N; ++k) {
      if (k != j) prod *= (xi[j] - xi[k]);
    }
    bary[j] = 1.0 / prod;
  }
  for (int i = 0; i < N; ++i) {
    for (int j = 0; j < N; ++j) {
      if (i != j) {
        D[i][j] = (bary[j] / bary[i]) / (xi[i] - xi[j]);
      } else {
        D[i][j] = 0.0;
      }
    }
    Real row_sum = 0.0;
    for (int j = 0; j < N; ++j) {
      if (j != i) row_sum += D[i][j];
    }
    D[i][i] = -row_sum;
  }
}

inline void BuildInterp1D(const int N_src, const Real xi_src[kSpecMaxN],
                          const Real bary_src[kSpecMaxN], const int N_dst,
                          const Real xi_dst[kSpecMaxN],
                          Real P[kSpecMaxN][kSpecMaxN]) {
  for (int i = 0; i < N_dst; ++i) {
    const Real x = xi_dst[i];
    int match = -1;
    for (int j = 0; j < N_src; ++j) {
      if (std::fabs(x - xi_src[j]) < 1.0e-14) { match = j; break; }
    }
    if (match >= 0) {
      for (int j = 0; j < N_src; ++j) { P[i][j] = (j == match) ? 1.0 : 0.0; }
      continue;
    }
    Real sum_w = 0.0;
    for (int j = 0; j < N_src; ++j) {
      const Real v = bary_src[j] / (x - xi_src[j]);
      P[i][j] = v;
      sum_w += v;
    }
    const Real inv_s = 1.0 / sum_w;
    for (int j = 0; j < N_src; ++j) { P[i][j] *= inv_s; }
  }
}

KOKKOS_INLINE_FUNCTION
void EvalBary1D(const int N, const Real xi[kSpecMaxN], const Real bary[kSpecMaxN],
                const Real x, Real phi[kSpecMaxN], Real dphi[kSpecMaxN]) {
  int match = -1;
  for (int j = 0; j < N; ++j) {
    if (fabs(x - xi[j]) < 1.0e-14) { match = j; break; }
  }
  if (match >= 0) {
    for (int j = 0; j < N; ++j) {
      phi[j] = (j == match) ? 1.0 : 0.0;
      dphi[j] = (j == match) ? 0.0 : (bary[j] / bary[match]) / (xi[match] - xi[j]);
    }
    Real dsum = 0.0;
    for (int j = 0; j < N; ++j) {
      if (j != match) dsum += dphi[j];
    }
    dphi[match] = -dsum;
    return;
  }
  Real S = 0.0, dS = 0.0;
  Real u[kSpecMaxN], du[kSpecMaxN];
  for (int j = 0; j < N; ++j) {
    const Real inv = 1.0 / (x - xi[j]);
    u[j] = bary[j] * inv;
    du[j] = -u[j] * inv;
    S += u[j];
    dS += du[j];
  }
  const Real iS = 1.0 / S;
  const Real f = dS * iS;
  for (int j = 0; j < N; ++j) {
    phi[j] = u[j] * iS;
    dphi[j] = (du[j] - phi[j] * dS) * iS;
  }
  (void)f;
}

//----------------------------------------------------------------------------------------
//! \enum ElemMapType, FaceBCType & Parametric Element Descriptor

enum ElemMapType {
  kMapShell = 0,       // Spherical cubed-sphere wedge (optionally inner oblate/boosted KS)
  kMapSphereCube = 1,  // Inner sphere (or oblate KS) to outer cube [-L, L]^3 wedge
  kMapCubeShell = 2,   // Inner cube [-r_in, r_in]^3 to outer cube [-r_out, r_out]^3 wedge
  kMapFilledCube = 3,  // Equiangular central cube [-r_c, r_c]^3
  kMapEnvelope = 4     // Double-cube outer face -> enclosing sphere R_env
};

enum FaceBCType {
  kFaceInterior = 0,
  kFaceOuterDirichlet = 1,
  kFaceHorizon = 2
};

struct ElemSpec {
  int map_type = kMapShell;
  int wedge = 0;       // 0..5 cube face index, or 0..9 envelope index
  int radial_kind = 0; // 0: linear, 1: log, 2: inverse 1/r
  int has_ks_inner = 0;
  int bh_owner = -1;
  Real rin = 1.0, rout = 2.0;
  Real center[3] = {0.0, 0.0, 0.0};
  // Rotation columns (local -> lab) and binary frame offset/half-sep
  Real rot0[3] = {1.0, 0.0, 0.0};
  Real rot1[3] = {0.0, 1.0, 0.0};
  Real rot2[3] = {0.0, 0.0, 1.0};
  Real box_half = 1.0;        // Cube half-size L (or double-cube transverse half L)
  Real inner_cube_off[3] = {0.0, 0.0, 0.0}; // For kMapEnvelope: cube center offset in rot frame
  // KS inner surface shape (for innermost shell around a BH)
  Real ks_rexc = 2.0;
  Real ks_spin[3] = {0.0, 0.0, 0.0}; // in lab coords
  Real ks_vel[3]  = {0.0, 0.0, 0.0}; // in lab coords
  // Parent sub-box for h-refinement
  Real xi_min[3] = {-1.0, -1.0, -1.0};
  Real xi_max[3] = { 1.0,  1.0,  1.0};
  // Bounding box (padded slightly for fast point-in-element screening)
  Real bb_min[3] = {0.0, 0.0, 0.0};
  Real bb_max[3] = {0.0, 0.0, 0.0};
  int region_tag = 0; // 0=shell, 1=bhA, 2=compB, 3=env/outer
};

struct FaceSpec {
  int elem = 0;
  int face = 0;         // 0..5
  int bc_type = kFaceInterior;
  int bh_id = -1;
  int nbr_elem = -1;
  int nbr_face = -1;
  int swap_uv = 0;      // 0: (u',v') = (u,v), 1: (u',v') = (v,u)
  int flip_u = 0;       // 0/1 sign flip on neighbor's first face axis
  int flip_v = 0;       // 0/1 sign flip on neighbor's second face axis
};

// Right-handed equiangular cube-face parametrization c_f(u, v) in [-1, 1]^3
// Verified (dc/dxi0 x dc/dxi1) . n_face > 0 for all f = 0..5.
KOKKOS_INLINE_FUNCTION
void CubeFaceDual3(const int wedge, const Dual3 &xi0, const Dual3 &xi1, Dual3 c[3]) {
  const Dual3 u = d3tan((0.25 * M_PI) * xi0);
  const Dual3 v = d3tan((0.25 * M_PI) * xi1);
  if (wedge == 0)      { c[0] = Dual3( 1.0); c[1] =  u;          c[2] =  v; }
  else if (wedge == 1) { c[0] = Dual3(-1.0); c[1] = -u;          c[2] =  v; }
  else if (wedge == 2) { c[0] = -u;          c[1] = Dual3( 1.0); c[2] =  v; }
  else if (wedge == 3) { c[0] =  u;          c[1] = Dual3(-1.0); c[2] =  v; }
  else if (wedge == 4) { c[0] =  u;          c[1] =  v;          c[2] = Dual3( 1.0); }
  else                 { c[0] =  u;          c[1] = -v;          c[2] = Dual3(-1.0); }
}

KOKKOS_INLINE_FUNCTION
void WedgeUnitDir(const ElemSpec &es, const Dual3 &xi0, const Dual3 &xi1, Dual3 nhat[3]) {
  Dual3 c[3];
  if (es.map_type == kMapEnvelope) {
    CubeFaceDual3(es.wedge, xi0, xi1, c);
    // Double-cube point in local frame
    Dual3 loc[3];
    for (int a = 0; a < 3; ++a) {
      loc[a] = es.inner_cube_off[a] + es.box_half * c[a];
    }
    // Rotate to lab unit vector
    Dual3 p[3];
    for (int i = 0; i < 3; ++i) {
      p[i] = es.rot0[i] * loc[0] + es.rot1[i] * loc[1] + es.rot2[i] * loc[2];
    }
    const Dual3 r = d3sqrt(p[0]*p[0] + p[1]*p[1] + p[2]*p[2]);
    for (int i = 0; i < 3; ++i) { nhat[i] = p[i] / r; }
  } else {
    CubeFaceDual3(es.wedge, xi0, xi1, c);
    const Dual3 norm = d3sqrt(c[0]*c[0] + c[1]*c[1] + c[2]*c[2]);
    for (int i = 0; i < 3; ++i) { nhat[i] = c[i] / norm; }
  }
}

//! Maps reference coordinates xi[0..2] in [-1, 1]^3 on element es to exact 3D lab position Dual3 x[0..2]
KOKKOS_INLINE_FUNCTION
void ElemMapPoint(const ElemSpec &es, const Real xi_in[3], Dual3 x[3]) {
  const Real half[3] = {0.5 * (es.xi_max[0] - es.xi_min[0]),
                        0.5 * (es.xi_max[1] - es.xi_min[1]),
                        0.5 * (es.xi_max[2] - es.xi_min[2])};
  const Real mid[3]  = {0.5 * (es.xi_min[0] + es.xi_max[0]),
                        0.5 * (es.xi_min[1] + es.xi_max[1]),
                        0.5 * (es.xi_min[2] + es.xi_max[2])};
  const Dual3 xi0(mid[0] + half[0] * xi_in[0], half[0], 0.0, 0.0);
  const Dual3 xi1(mid[1] + half[1] * xi_in[1], 0.0, half[1], 0.0);
  const Dual3 xi2(mid[2] + half[2] * xi_in[2], 0.0, 0.0, half[2]);

  if (es.map_type == kMapFilledCube) {
    const Dual3 lx = es.rout * d3tan((0.25 * M_PI) * xi0);
    const Dual3 ly = es.rout * d3tan((0.25 * M_PI) * xi1);
    const Dual3 lz = es.rout * d3tan((0.25 * M_PI) * xi2);
    x[0] = es.center[0] + es.rot0[0]*lx + es.rot1[0]*ly + es.rot2[0]*lz;
    x[1] = es.center[1] + es.rot0[1]*lx + es.rot1[1]*ly + es.rot2[1]*lz;
    x[2] = es.center[2] + es.rot0[2]*lx + es.rot1[2]*ly + es.rot2[2]*lz;
    return;
  }

  auto radial_map = [&](const Dual3 &zeta) -> Dual3 {
    if (es.radial_kind == 1) {
      const Real ln_ratio = log(es.rout / es.rin);
      return es.rin * d3exp(0.5 * ln_ratio * (1.0 + zeta));
    } else if (es.radial_kind == 2) {
      const Real c0 = 0.5 * (1.0 / es.rin + 1.0 / es.rout);
      const Real c1 = 0.5 * (1.0 / es.rout - 1.0 / es.rin);
      return 1.0 / (c0 + c1 * zeta);
    } else {
      return 0.5 * (es.rin + es.rout) + 0.5 * (es.rout - es.rin) * zeta;
    }
  };

  if (es.map_type == kMapShell) {
    Dual3 c[3];
    CubeFaceDual3(es.wedge, xi0, xi1, c);
    // Rotate cube unit direction only if local rotation is non-identity (all shells in spherical outer frame use same rot!)
    Dual3 p_loc[3];
    for (int i = 0; i < 3; ++i) {
      p_loc[i] = es.rot0[i] * c[0] + es.rot1[i] * c[1] + es.rot2[i] * c[2];
    }
    const Dual3 nm = d3sqrt(p_loc[0]*p_loc[0] + p_loc[1]*p_loc[1] + p_loc[2]*p_loc[2]);
    const Dual3 nhat[3] = {p_loc[0] / nm, p_loc[1] / nm, p_loc[2] / nm};
    const Dual3 r = radial_map(xi2);
    if (!es.has_ks_inner) {
      for (int i = 0; i < 3; ++i) { x[i] = es.center[i] + r * nhat[i]; }
      return;
    }
    // Inner KS shell: blend exact oblate Kerr-Schild + Lorentz contraction from zeta=-1 to round sphere at zeta=+1
    const Dual3 s_b = 0.5 * (1.0 - xi2);
    const Dual3 av[3] = {s_b * es.ks_spin[0], s_b * es.ks_spin[1], s_b * es.ks_spin[2]};
    const Dual3 a2 = av[0]*av[0] + av[1]*av[1] + av[2]*av[2];
    const Dual3 vv[3] = {s_b * es.ks_vel[0], s_b * es.ks_vel[1], s_b * es.ks_vel[2]};
    const Dual3 v2 = vv[0]*vv[0] + vv[1]*vv[1] + vv[2]*vv[2];
    const Dual3 gam = 1.0 / d3sqrt(1.0 - v2);
    const Dual3 ginv_fac = gam / (gam + 1.0); // Lorentz contraction: d = xb - (gam/(gam+1))*(v.xb)*v?
    // Wait: verify exact inverse of xb = d + (gam^2/(gam+1))*(v.d)*v!
    // Dot with v: (v.xb) = (v.d) * [1 + v2 * gam^2/(gam+1)] = gam * (v.d), because 1 + (1 - 1/gam^2)*gam^2/(gam+1) = 1 + (gam-1) = gam!
    // Hence (v.d) = (v.xb)/gam, so d = xb - [gam/(gam+1)] * (v.xb) * v! EXACT INVERSE!
    // Now rest-frame oblate KS surface at radius r_KS = r along rest direction nhat:
    // xb_rest = sqrt(r^2 + a^2) * n_perp + r * n_par, where x_rest^2/(r^2+a^2)_perp + x_rest_par^2/r^2 == 1 -> exact r_KS == r!
    // Note: decompose av[3] = |a| * a_hat safely when |a| -> 0!
    // Notice sqrt(r^2+a^2)*(n - (n.ah)ah) + r*(n.ah)ah = sqrt(r^2+a^2)*n - (sqrt(r^2+a^2)-r)*(n.a)*a / a^2!
    // Wait: write (sqrt(r^2+a^2) - r) / a^2 = 1 / (sqrt(r^2+a^2) + r)!! ZERO division by a^2!! Smooth at a=0!!
    const Dual3 r2p = r * r;
    const Dual3 r_eq = d3sqrt(r2p + a2);
    const Dual3 a_dot_n = av[0]*nhat[0] + av[1]*nhat[1] + av[2]*nhat[2];
    const Dual3 c_obl = a_dot_n / (r_eq + r);
    Dual3 xb[3];
    for (int i = 0; i < 3; ++i) {
      xb[i] = r_eq * nhat[i] - c_obl * av[i];
    }
    const Dual3 vdotx = vv[0]*xb[0] + vv[1]*xb[1] + vv[2]*xb[2];
    for (int i = 0; i < 3; ++i) {
      x[i] = es.center[i] + xb[i] - ginv_fac * vdotx * vv[i];
    }
    return;
  }

  if (es.map_type == kMapSphereCube || es.map_type == kMapCubeShell) {
    Dual3 c[3];
    CubeFaceDual3(es.wedge, xi0, xi1, c);
    Dual3 clab[3];
    for (int i = 0; i < 3; ++i) {
      clab[i] = es.rot0[i]*c[0] + es.rot1[i]*c[1] + es.rot2[i]*c[2];
    }
    Dual3 pin[3], pout[3];
    if (es.map_type == kMapSphereCube) {
      const Dual3 nm = d3sqrt(clab[0]*clab[0] + clab[1]*clab[1] + clab[2]*clab[2]);
      for (int i = 0; i < 3; ++i) {
        pin[i]  = es.rin * (clab[i] / nm);
        pout[i] = es.rout * clab[i];
      }
    } else {
      for (int i = 0; i < 3; ++i) {
        pin[i]  = es.rin * clab[i];
        pout[i] = es.rout * clab[i];
      }
    }
    const Dual3 w0 = 0.5 * (1.0 - xi2), w1 = 0.5 * (1.0 + xi2);
    for (int i = 0; i < 3; ++i) {
      x[i] = es.center[i] + w0 * pin[i] + w1 * pout[i];
    }
    return;
  }

  // kMapEnvelope: Double-cube exposed face -> Sphere (es.rout), OR shell around envelope
  // Use es.radial_kind: if radial_kind == 0 and rin <= 0 -> transitions from cube face to R_env;
  // otherwise spherical radial shell using exact envelope unit direction!
  Dual3 c[3];
  CubeFaceDual3(es.wedge, xi0, xi1, c);
  Dual3 loc[3], p_in[3];
  for (int a = 0; a < 3; ++a) { loc[a] = es.inner_cube_off[a] + es.box_half * c[a]; }
  for (int i = 0; i < 3; ++i) {
    p_in[i] = es.rot0[i]*loc[0] + es.rot1[i]*loc[1] + es.rot2[i]*loc[2];
  }
  const Dual3 r_in_norm = d3sqrt(p_in[0]*p_in[0] + p_in[1]*p_in[1] + p_in[2]*p_in[2]);
  const Dual3 n_env[3] = {p_in[0] / r_in_norm, p_in[1] / r_in_norm, p_in[2] / r_in_norm};
  if (es.rin <= 0.0) {
    // Transition from double-cube face to R_env = es.rout
    const Dual3 w0 = 0.5 * (1.0 - xi2), w1 = 0.5 * (1.0 + xi2);
    for (int i = 0; i < 3; ++i) {
      x[i] = es.center[i] + w0 * p_in[i] + w1 * es.rout * n_env[i];
    }
  } else {
    const Dual3 r = radial_map(xi2);
    for (int i = 0; i < 3; ++i) {
      x[i] = es.center[i] + r * n_env[i];
    }
  }
}

//----------------------------------------------------------------------------------------
//! \struct SpecDomain
//! \brief Complete multi-block conforming domain + precomputed GPU/host MG hierarchy.

struct SpecLevelGeom {
  int N = 10;
  int n_elem = 0;
  int n_faces = 0;
  Real xi[kSpecMaxN], w[kSpecMaxN], bary[kSpecMaxN], D[kSpecMaxN][kSpecMaxN];
  // Volume geometry: [elem, k, j, i, slot]
  //   slot 0..2: x, y, z
  //   slot 3..11: invJ[dir_xi * 3 + dir_x] = d(xi_m) / d(x_i)
  //   slot 12: detJ (> 0)
  DvceArray5D<Real> vgeom;
  // Face geometry: [elem, f, i_v, i_u, slot]
  //   slot 0..2: x, y, z
  //   slot 3..5: outward unit Euclidean normal n_hat[0..2]
  //   slot 6: surface Jacobian J_f
  //   slot 7: h_perp = detJ / J_f (at face)
  //   slot 8..16: invJ[m*3 + i] at face node
  DvceArray5D<Real> fgeom;
  // Prolongation P_from_prev[i_fine][j_coarse] if level > 0
  Real P_prev[kSpecMaxN][kSpecMaxN];
};

struct SpecPartLoc {
  int elem_p = -1;
  Real xi_p[3] = {0.0, 0.0, 0.0};
  Real bg_guu[6] = {1.0, 0.0, 0.0, 1.0, 0.0, 1.0};
  Real bg_alp = 1.0;
  Real bg_bcor0[3] = {0.0, 0.0, 0.0};
};

struct SpecDomain {
  std::vector<ElemSpec> elems_h;
  std::vector<FaceSpec> faces_h; // 6 * n_elem
  DvceArray1D<ElemSpec> elems_d;
  DvceArray1D<FaceSpec> faces_d;

  int n_levels = 1;
  std::vector<int> level_N;
  std::vector<SpecLevelGeom> levels;
  std::vector<SpecPartLoc> part_locs;

  // Domain self-test metrics
  Real min_detJ = 0.0;
  Real max_face_mismatch = 0.0;
  Real max_normal_mismatch = 0.0;
  Real max_ks_horizon_err = 0.0;
  Real r_trans = 100.0;
  Real r_out = 1.0e9;

  // Center/frame metadata for O(1) point lookup
  int mode = 0; // 0: single BH, 1: binary (BBH or EMRI), 2: flat box
  Real mid[3] = {0, 0, 0}, b_rot0[3] = {1, 0, 0}, b_rot1[3] = {0, 1, 0}, b_rot2[3] = {0, 0, 1};
};

// Inverse 3x3 Jacobian helper
KOKKOS_INLINE_FUNCTION
Real Inv3x3(const Real J[3][3], Real invJ[3][3]) {
  const Real c00 = J[1][1]*J[2][2] - J[1][2]*J[2][1];
  const Real c01 = J[1][2]*J[2][0] - J[1][0]*J[2][2];
  const Real c02 = J[1][0]*J[2][1] - J[1][1]*J[2][0];
  const Real det = J[0][0]*c00 + J[0][1]*c01 + J[0][2]*c02;
  const Real id = 1.0 / det;
  // Row 0 of J^{-1} = col 0 of adj(J)/det -> note (d xi_m / d x_i):
  // Let J[i][m] = dx^i / dxi^m. Then invJ[m][i] = dxi^m / dx^i!
  invJ[0][0] = (J[1][1]*J[2][2] - J[1][2]*J[2][1]) * id;
  invJ[0][1] = (J[0][2]*J[2][1] - J[0][1]*J[2][2]) * id;
  invJ[0][2] = (J[0][1]*J[1][2] - J[0][2]*J[1][1]) * id;
  invJ[1][0] = (J[1][2]*J[2][0] - J[1][0]*J[2][2]) * id;
  invJ[1][1] = (J[0][0]*J[2][2] - J[0][2]*J[2][0]) * id;
  invJ[1][2] = (J[0][2]*J[1][0] - J[0][0]*J[1][2]) * id;
  invJ[2][0] = (J[1][0]*J[2][1] - J[1][1]*J[2][0]) * id;
  invJ[2][1] = (J[0][1]*J[2][0] - J[0][0]*J[2][1]) * id;
  invJ[2][2] = (J[0][0]*J[1][1] - J[0][1]*J[1][0]) * id;
  return det;
}

//! Find element index + reference coords xi[0..2] for any Cartesian lab point p[0..2]
KOKKOS_INLINE_FUNCTION
bool FindElementAndXi(const DvceArray1D<ElemSpec> &elems, const int n_elem,
                      const Real px, const Real py, const Real pz,
                      int &e_out, Real xi_out[3], const int hint_elem = -1) {
  auto newton_in_elem = [&](const int e, Real xi[3]) -> bool {
    const ElemSpec es = elems(e);
    if (px < es.bb_min[0] || px > es.bb_max[0] ||
        py < es.bb_min[1] || py > es.bb_max[1] ||
        pz < es.bb_min[2] || pz > es.bb_max[2]) {
      return false;
    }
    xi[0] = xi[1] = xi[2] = 0.0;
    // Fast directional pre-filter + smart initial zeta for radial/1/r shells
    if (es.map_type == kMapShell || es.map_type == kMapEnvelope) {
      Dual3 xmid[3];
      ElemMapPoint(es, xi, xmid);
      const Real dm[3] = {px - es.center[0], py - es.center[1], pz - es.center[2]};
      const Real xm[3] = {xmid[0].v - es.center[0], xmid[1].v - es.center[1], xmid[2].v - es.center[2]};
      const Real dnorm = sqrt(dm[0]*dm[0] + dm[1]*dm[1] + dm[2]*dm[2]);
      const Real xnorm = sqrt(xm[0]*xm[0] + xm[1]*xm[1] + xm[2]*xm[2]);
      if (dnorm > 0.0 && xnorm > 0.0) {
        const Real cos_a = (dm[0]*xm[0] + dm[1]*xm[1] + dm[2]*xm[2]) / (dnorm * xnorm);
        if (cos_a < 0.15) return false;
        if (es.radial_kind == 2 && es.rin > 0.0) {
          if (dnorm < 0.90 * es.rin || dnorm > 1.05 * es.rout) return false;
          const Real c0 = 0.5 * (1.0 / es.rin + 1.0 / es.rout);
          const Real c1 = 0.5 * (1.0 / es.rout - 1.0 / es.rin);
          const Real z_glob = ((1.0 / dnorm) - c0) / c1;
          const Real z_loc = (2.0 * z_glob - (es.xi_min[2] + es.xi_max[2])) /
                             (es.xi_max[2] - es.xi_min[2]);
          xi[2] = fmax(-1.0, fmin(1.0, z_loc));
        }
      }
    }
    const Real r_scale = fmax(1.0, sqrt(px*px + py*py + pz*pz));
    const Real xi2_max = (es.radial_kind == 2) ? 1.00001 : 1.08;
    bool conv = false;
    for (int it = 0; it < 16; ++it) {
      Dual3 xd[3];
      ElemMapPoint(es, xi, xd);
      const Real res[3] = {px - xd[0].v, py - xd[1].v, pz - xd[2].v};
      const Real err = sqrt(res[0]*res[0] + res[1]*res[1] + res[2]*res[2]);
      if (err <= 1.0e-12 * r_scale) { conv = true; break; }
      const Real J[3][3] = {
        {xd[0].d0, xd[0].d1, xd[0].d2},
        {xd[1].d0, xd[1].d1, xd[1].d2},
        {xd[2].d0, xd[2].d1, xd[2].d2}
      };
      Real iJ[3][3];
      const Real det = Inv3x3(J, iJ);
      if (fabs(det) < 1.0e-30) return false;
      Real step[3] = {0.0, 0.0, 0.0};
      for (int m = 0; m < 3; ++m) {
        step[m] = iJ[m][0]*res[0] + iJ[m][1]*res[1] + iJ[m][2]*res[2];
      }
      const Real sn = fmax(fabs(step[0]), fmax(fabs(step[1]), fabs(step[2])));
      const Real dam = (sn > 0.65) ? (0.65 / sn) : 1.0;
      xi[0] = fmax(-1.20, fmin(1.20, xi[0] + dam * step[0]));
      xi[1] = fmax(-1.20, fmin(1.20, xi[1] + dam * step[1]));
      xi[2] = fmax(-1.08, fmin(xi2_max, xi[2] + dam * step[2]));
    }
    if (!conv) {
      Dual3 xd[3];
      ElemMapPoint(es, xi, xd);
      const Real res[3] = {px - xd[0].v, py - xd[1].v, pz - xd[2].v};
      const Real err = sqrt(res[0]*res[0] + res[1]*res[1] + res[2]*res[2]);
      if (err > 1.0e-9 * r_scale) return false;
    }
    return (xi[0] >= -1.0005 && xi[0] <= 1.0005 &&
            xi[1] >= -1.0005 && xi[1] <= 1.0005 &&
            xi[2] >= -1.0005 && xi[2] <= 1.0005);
  };

  if (hint_elem >= 0 && hint_elem < n_elem) {
    if (newton_in_elem(hint_elem, xi_out)) { e_out = hint_elem; return true; }
  }
  Real best_dist = 1.0e30;
  int best_e = -1;
  Real best_xi[3] = {0, 0, 0};
  for (int e = 0; e < n_elem; ++e) {
    if (e == hint_elem) continue;
    Real xit[3];
    if (newton_in_elem(e, xit)) {
      const Real ov = fmax(0.0, fmax(fabs(xit[0]) - 1.0,
                                     fmax(fabs(xit[1]) - 1.0, fabs(xit[2]) - 1.0)));
      if (ov <= 1.0e-7) {
        e_out = e;
        xi_out[0] = fmax(-1.0, fmin(1.0, xit[0]));
        xi_out[1] = fmax(-1.0, fmin(1.0, xit[1]));
        xi_out[2] = fmax(-1.0, fmin(1.0, xit[2]));
        return true;
      }
      if (ov < best_dist) {
        best_dist = ov;
        best_e = e;
        best_xi[0] = xit[0]; best_xi[1] = xit[1]; best_xi[2] = xit[2];
      }
    }
  }
  if (best_e >= 0) {
    e_out = best_e;
    xi_out[0] = fmax(-1.0, fmin(1.0, best_xi[0]));
    xi_out[1] = fmax(-1.0, fmin(1.0, best_xi[1]));
    xi_out[2] = fmax(-1.0, fmin(1.0, best_xi[2]));
    return true;
  }
  return false;
}

//! Evaluates 3D barycentric spectral field U[0..4] and its physical gradients dU[0..4][0..2]
KOKKOS_INLINE_FUNCTION
void EvalSpectralAtXi(const int N, const Real xi_n[kSpecMaxN], const Real bary_n[kSpecMaxN],
                      const ElemSpec &es, const DvceArray5D<Real> &U, const int e,
                      const Real xi[3], Real val[5], Real dval_phys[5][3]) {
  Real ph0[kSpecMaxN], dp0[kSpecMaxN], ph1[kSpecMaxN], dp1[kSpecMaxN],
       ph2[kSpecMaxN], dp2[kSpecMaxN];
  EvalBary1D(N, xi_n, bary_n, xi[0], ph0, dp0);
  EvalBary1D(N, xi_n, bary_n, xi[1], ph1, dp1);
  EvalBary1D(N, xi_n, bary_n, xi[2], ph2, dp2);

  Dual3 xd[3];
  ElemMapPoint(es, xi, xd);
  const Real J[3][3] = {
    {xd[0].d0, xd[0].d1, xd[0].d2},
    {xd[1].d0, xd[1].d1, xd[1].d2},
    {xd[2].d0, xd[2].d1, xd[2].d2}
  };
  Real iJ[3][3];
  (void)Inv3x3(J, iJ);

  for (int c = 0; c < 5; ++c) {
    Real v = 0.0, dv0 = 0.0, dv1 = 0.0, dv2 = 0.0;
    for (int k = 0; k < N; ++k) {
      Real v_kj = 0.0, d0_kj = 0.0, d1_kj = 0.0;
      for (int j = 0; j < N; ++j) {
        Real v_i = 0.0, d0_i = 0.0;
        for (int i = 0; i < N; ++i) {
          const Real uval = U(e, c, k, j, i);
          v_i  += ph0[i] * uval;
          d0_i += dp0[i] * uval;
        }
        v_kj  += ph1[j] * v_i;
        d0_kj += ph1[j] * d0_i;
        d1_kj += dp1[j] * v_i;
      }
      v   += ph2[k] * v_kj;
      dv0 += ph2[k] * d0_kj;
      dv1 += ph2[k] * d1_kj;
      dv2 += dp2[k] * v_kj;
    }
    val[c] = v;
    for (int i = 0; i < 3; ++i) {
      dval_phys[c][i] = iJ[0][i] * dv0 + iJ[1][i] * dv1 + iJ[2][i] * dv2;
    }
  }
}

//----------------------------------------------------------------------------------------
//! \brief Host builders for Single-BH, Binary (BBH / EMRI), and Flat-Matter Domains.

inline void AppendHRefined(std::vector<ElemSpec> &dst, const ElemSpec &base, const int href) {
  if (href <= 0) {
    dst.push_back(base);
    return;
  }
  for (int kz = 0; kz < 2; ++kz) {
    for (int jy = 0; jy < 2; ++jy) {
      for (int ix = 0; ix < 2; ++ix) {
        ElemSpec e = base;
        e.xi_min[0] = (ix == 0) ? -1.0 : 0.0; e.xi_max[0] = (ix == 0) ? 0.0 : 1.0;
        e.xi_min[1] = (jy == 0) ? -1.0 : 0.0; e.xi_max[1] = (jy == 0) ? 0.0 : 1.0;
        e.xi_min[2] = (kz == 0) ? -1.0 : 0.0; e.xi_max[2] = (kz == 0) ? 0.0 : 1.0;
        if (base.has_ks_inner && kz > 0) {
          // Wait: kz==1 corresponds to zeta in [0, 1], where ElemMapPoint STILL uses xi2 in [0,1] -> smoothly keeps s_b=(1-xi2)/2!
          // Keep has_ks_inner=base.has_ks_inner so both children follow parent's smooth map!
        }
        dst.push_back(e);
      }
    }
  }
}

inline void ComputeElemBBox(ElemSpec &es) {
  for (int d = 0; d < 3; ++d) { es.bb_min[d] = 1.0e300; es.bb_max[d] = -1.0e300; }
  for (int k = 0; k <= 4; ++k) {
    for (int j = 0; j <= 4; ++j) {
      for (int i = 0; i <= 4; ++i) {
        const Real xi[3] = {-1.0 + 0.5*i, -1.0 + 0.5*j, -1.0 + 0.5*k};
        Dual3 xd[3];
        ElemMapPoint(es, xi, xd);
        for (int d = 0; d < 3; ++d) {
          es.bb_min[d] = std::min(es.bb_min[d], xd[d].v);
          es.bb_max[d] = std::max(es.bb_max[d], xd[d].v);
        }
      }
    }
  }
  for (int d = 0; d < 3; ++d) {
    const Real pad = 0.02 * std::max(1.0, es.bb_max[d] - es.bb_min[d]);
    es.bb_min[d] -= pad;
    es.bb_max[d] += pad;
  }
}

inline void BuildSpecDomain(const nrpic_sks::SksSet &sks,
                            const bool has_compact_matter,
                            const Real matter_x[3], const Real matter_sigma,
                            const int n_fine, const int nshells, const int href,
                            const Real r_out_in, SpecDomain &dom,
                            const Real r_trans_fixed = -1.0) {
  dom.elems_h.clear();
  dom.faces_h.clear();
  dom.r_out = std::max(r_out_in, 1.0e3);

  auto make_bh_sphere_rad = [&](const nrpic_sks::SksBH &bh, const Real max_r) -> Real {
    const Real a2 = bh.spin[0]*bh.spin[0] + bh.spin[1]*bh.spin[1] + bh.spin[2]*bh.spin[2];
    const Real r_eq = std::sqrt(bh.rexc * bh.rexc + a2);
    return std::min(max_r, std::max(1.8 * r_eq, 2.2 * bh.rexc));
  };

  if (sks.n == 0) {
    // Pure matter on flat background (Flat_Gaussian_Clump, etc.)
    dom.mode = 2;
    for (int d = 0; d < 3; ++d) { dom.mid[d] = has_compact_matter ? matter_x[d] : 0.0; }
    const Real sig = (matter_sigma > 0.0) ? matter_sigma : 0.5;
    const Real r_c = std::max(2.6 * sig, 1.0);
    // Central cube
    {
      ElemSpec e;
      e.map_type = kMapFilledCube;
      e.rout = r_c;
      for (int d = 0; d < 3; ++d) { e.center[d] = dom.mid[d]; }
      AppendHRefined(dom.elems_h, e, href);
    }
    // Cube-to-cube shells up to r_cube = 6.0 * r_c
    Real rc0 = r_c;
    for (int sh = 0; sh < std::max(1, nshells - 1); ++sh) {
      const Real rc1 = rc0 * 2.5;
      for (int w = 0; w < 6; ++w) {
        ElemSpec e;
        e.map_type = kMapCubeShell; e.wedge = w;
        e.rin = rc0; e.rout = rc1;
        for (int d = 0; d < 3; ++d) { e.center[d] = dom.mid[d]; }
        AppendHRefined(dom.elems_h, e, href);
      }
      rc0 = rc1;
    }
    // Transition cube-to-sphere wedge
    const Real r_sph = 2.0 * rc0;
    for (int w = 0; w < 6; ++w) {
      // Inner cube [-rc0, rc0]^3 -> Outer sphere R = r_sph:
      // Parametrize with kMapCubeShell style? No, invert kMapSphereCube? No! If SphereCube went sphere->cube,
      // here we want inner cube -> outer sphere so radial xi2 points OUTWARD!
      // Reuse kMapEnvelope with inner_cube_off = 0 and box_half = rc0, rin = -1, rout = r_sph!
      ElemSpec e;
      e.map_type = kMapEnvelope; e.wedge = w;
      e.rin = -1.0; e.rout = r_sph; e.box_half = rc0;
      for (int d = 0; d < 3; ++d) { e.center[d] = dom.mid[d]; e.inner_cube_off[d] = 0.0; }
      AppendHRefined(dom.elems_h, e, href);
    }
    // Log shell to r_trans, then 1/r outer shell to r_out
    dom.r_trans = std::max(100.0, 10.0 * r_sph);
    for (int w = 0; w < 6; ++w) {
      ElemSpec e;
      e.map_type = kMapEnvelope; e.wedge = w; e.radial_kind = 1;
      e.box_half = rc0; e.rin = r_sph; e.rout = dom.r_trans;
      for (int d = 0; d < 3; ++d) { e.center[d] = dom.mid[d]; e.inner_cube_off[d] = 0.0; }
      AppendHRefined(dom.elems_h, e, href);
    }
    for (int w = 0; w < 6; ++w) {
      ElemSpec e;
      e.map_type = kMapEnvelope; e.wedge = w; e.radial_kind = 2;
      e.box_half = rc0; e.rin = dom.r_trans; e.rout = dom.r_out;
      for (int d = 0; d < 3; ++d) { e.center[d] = dom.mid[d]; e.inner_cube_off[d] = 0.0; }
      AppendHRefined(dom.elems_h, e, href);
    }
  } else if (sks.n == 1 && !has_compact_matter) {
    // Vacuum single Kerr-Schild BH: concentric cubed-sphere shells out to R_out = 1e9
    dom.mode = 0;
    const nrpic_sks::SksBH &bh = sks.bh[0];
    for (int d = 0; d < 3; ++d) { dom.mid[d] = bh.x[d]; }
    const Real r_1 = make_bh_sphere_rad(bh, 1.0e6);
    const Real r_mid = std::max(15.0 * bh.mass, 4.0 * r_1);
    dom.r_trans = (r_trans_fixed > 0.0) ? std::max(r_trans_fixed, 2.0 * r_mid)
                                        : std::max(150.0 * bh.mass, 6.0 * r_mid);

    std::vector<std::array<Real, 3>> layers; // {rin, rout, kind+ks}
    layers.push_back({bh.rexc, r_1, 1.0});   // innermost oblate+boosted KS shell
    for (int sh = 1; sh < nshells; ++sh) {
      const Real f0 = static_cast<Real>(sh - 1) / std::max(1, nshells - 1);
      const Real f1 = static_cast<Real>(sh) / std::max(1, nshells - 1);
      const Real ra = r_1 * std::pow(r_mid / r_1, f0);
      const Real rb = r_1 * std::pow(r_mid / r_1, f1);
      layers.push_back({ra, rb, 0.0});
    }
    if (nshells == 1) {
      layers.push_back({r_1, r_mid, 0.0});
    }
    layers.push_back({r_mid, dom.r_trans, 10.0});     // log wavezone shell
    layers.push_back({dom.r_trans, dom.r_out, 20.0}); // 1/r outer compactified shell

    for (size_t il = 0; il < layers.size(); ++il) {
      const Real ra = layers[il][0], rb = layers[il][1];
      const int code = static_cast<int>(layers[il][2]);
      for (int w = 0; w < 6; ++w) {
        ElemSpec e;
        e.map_type = kMapShell; e.wedge = w;
        e.rin = ra; e.rout = rb;
        e.radial_kind = (il == 0) ? 0 : ((code == 20) ? 2 : 1);
        e.has_ks_inner = (il == 0) ? 1 : 0;
        e.bh_owner = 0;
        e.ks_rexc = bh.rexc;
        for (int d = 0; d < 3; ++d) {
          e.center[d] = bh.x[d];
          e.ks_spin[d] = bh.spin[d];
          e.ks_vel[d]  = bh.vel[d];
        }
        AppendHRefined(dom.elems_h, e, href);
      }
    }
  } else {
    // Binary Domain: either 2 BHs (BBH) OR 1 BH + compact matter clump (EMRI)!
    dom.mode = 1;
    const nrpic_sks::SksBH &bhA = sks.bh[0];
    const Real xA[3] = {bhA.x[0], bhA.x[1], bhA.x[2]};
    const Real xB[3] = {(sks.n >= 2) ? sks.bh[1].x[0] : matter_x[0],
                        (sks.n >= 2) ? sks.bh[1].x[1] : matter_x[1],
                        (sks.n >= 2) ? sks.bh[1].x[2] : matter_x[2]};
    const Real dvec[3] = {xB[0] - xA[0], xB[1] - xA[1], xB[2] - xA[2]};
    const Real D = std::sqrt(dvec[0]*dvec[0] + dvec[1]*dvec[1] + dvec[2]*dvec[2]);
    if (D < 2.2 * bhA.rexc) {
      std::cout << "### FATAL ERROR: Binary separation D=" << D
                << " too small for BH excision!" << std::endl;
      std::exit(EXIT_FAILURE);
    }
    const Real L = 0.5 * D;
    for (int d = 0; d < 3; ++d) { dom.mid[d] = 0.5 * (xA[d] + xB[d]); }

    // Orthonormal basis with e0 pointing A -> B
    Real e0[3] = {dvec[0] / D, dvec[1] / D, dvec[2] / D};
    Real up[3] = {0.0, 0.0, 1.0};
    if (std::fabs(e0[2]) > 0.9) { up[0] = 0.0; up[1] = 1.0; up[2] = 0.0; }
    // e1 = up x e0
    Real e1[3] = {up[1]*e0[2] - up[2]*e0[1],
                  up[2]*e0[0] - up[0]*e0[2],
                  up[0]*e0[1] - up[1]*e0[0]};
    const Real n1 = std::sqrt(e1[0]*e1[0] + e1[1]*e1[1] + e1[2]*e1[2]);
    for (int d = 0; d < 3; ++d) { e1[d] /= n1; }
    // e2 = e0 x e1
    Real e2[3] = {e0[1]*e1[2] - e0[2]*e1[1],
                  e0[2]*e1[0] - e0[0]*e1[2],
                  e0[0]*e1[1] - e0[1]*e1[0]};
    for (int d = 0; d < 3; ++d) {
      dom.b_rot0[d] = e0[d]; dom.b_rot1[d] = e1[d]; dom.b_rot2[d] = e2[d];
    }

    auto set_rot = [&](ElemSpec &e) {
      for (int d = 0; d < 3; ++d) {
        e.rot0[d] = e0[d]; e.rot1[d] = e1[d]; e.rot2[d] = e2[d];
      }
    };

    auto add_bh_in_cube = [&](const int bh_id, const nrpic_sks::SksBH &bh) {
      const Real a2 = bh.spin[0]*bh.spin[0] + bh.spin[1]*bh.spin[1] + bh.spin[2]*bh.spin[2];
      const Real r_eq = std::sqrt(bh.rexc * bh.rexc + a2);
      const Real r_obl_min = (r_eq * r_eq) / std::max(bh.rexc, 1.0e-12);
      const Real r_sph_out = std::min(0.82 * L, std::max(0.55 * L, std::max(1.30 * r_eq, 1.32 * r_obl_min)));
      if (r_sph_out >= 0.88 * L || r_eq >= 0.85 * L) {
        std::cout << "### FATAL ERROR: BH " << bh_id << " (r_eq=" << r_eq
                  << ") does not fit inside binary half-cube L=" << L << std::endl;
        std::exit(EXIT_FAILURE);
      }
      const Real r_inner1 = std::min(0.88 * r_sph_out, std::max(1.12 * r_obl_min, std::max(1.35 * r_eq, 1.55 * bh.rexc)));
      std::vector<Real> rs;
      rs.push_back(bh.rexc);
      rs.push_back(r_inner1);
      for (int sh = 1; sh < nshells; ++sh) {
        const Real t = static_cast<Real>(sh) / std::max(1, nshells - 1);
        rs.push_back(r_inner1 * std::pow(r_sph_out / r_inner1, t));
      }
      if (nshells == 1 && r_sph_out > r_inner1 * 1.05) { rs.push_back(r_sph_out); }

      for (size_t il = 0; il + 1 < rs.size(); ++il) {
        for (int w = 0; w < 6; ++w) {
          ElemSpec e;
          set_rot(e);
          e.map_type = kMapShell; e.wedge = w;
          e.rin = rs[il]; e.rout = rs[il + 1];
          e.radial_kind = (il == 0) ? 0 : 1;
          e.has_ks_inner = (il == 0) ? 1 : 0;
          e.bh_owner = bh_id;
          e.ks_rexc = bh.rexc;
          for (int d = 0; d < 3; ++d) {
            e.center[d] = bh.x[d];
            e.ks_spin[d] = bh.spin[d];
            e.ks_vel[d]  = bh.vel[d];
          }
          AppendHRefined(dom.elems_h, e, href);
        }
      }
      // Transition sphere (rs.back()) -> Cube (L)
      for (int w = 0; w < 6; ++w) {
        ElemSpec e;
        set_rot(e);
        e.map_type = kMapSphereCube; e.wedge = w;
        e.rin = rs.back(); e.rout = L;
        e.bh_owner = bh_id;
        for (int d = 0; d < 3; ++d) { e.center[d] = bh.x[d]; }
        AppendHRefined(dom.elems_h, e, href);
      }
    };

    // Cube A around BH 0
    add_bh_in_cube(0, bhA);

    // Cube B around BH 1 (BBH) or compact EMRI particle
    if (sks.n >= 2) {
      add_bh_in_cube(1, sks.bh[1]);
    } else {
      const Real sig = (matter_sigma > 0.0) ? matter_sigma : 0.16;
      const Real rc_core = std::min(0.40 * L, std::max(2.5 * sig, 0.25));
      {
        ElemSpec e;
        set_rot(e);
        e.map_type = kMapFilledCube;
        e.rout = rc_core;
        for (int d = 0; d < 3; ++d) { e.center[d] = xB[d]; }
        AppendHRefined(dom.elems_h, e, href);
      }
      const int n_cshells = std::max(2, nshells + 1);
      Real ra = rc_core;
      for (int sh = 1; sh <= n_cshells; ++sh) {
        const Real rb = rc_core * std::pow(L / rc_core, static_cast<Real>(sh) / n_cshells);
        for (int w = 0; w < 6; ++w) {
          ElemSpec e;
          set_rot(e);
          e.map_type = kMapCubeShell; e.wedge = w;
          e.rin = ra; e.rout = rb;
          for (int d = 0; d < 3; ++d) { e.center[d] = xB[d]; }
          AppendHRefined(dom.elems_h, e, href);
        }
        ra = rb;
      }
    }

    // 10 Exposed Double-Cube Outer Faces -> Enclosing Sphere R_env = 3.2 * L -> Wavezone -> 1/r Outer Shell
    // Cube A center in rotated frame: (-L, 0, 0), exposed wedges: 1(-X), 2(+Y), 3(-Y), 4(+Z), 5(-Z)
    // Cube B center in rotated frame: (+L, 0, 0), exposed wedges: 0(+X), 2(+Y), 3(-Y), 4(+Z), 5(-Z)
    const int exp_cube[10]  = {0, 0, 0, 0, 0,  1, 1, 1, 1, 1};
    const int exp_wedge[10] = {1, 2, 3, 4, 5,  0, 2, 3, 4, 5};
    const Real R_env = 3.2 * L;
    const Real M_tot = (sks.n >= 2) ? (sks.bh[0].mass + sks.bh[1].mass) : bhA.mass;
    dom.r_trans = (r_trans_fixed > 0.0) ? r_trans_fixed : std::max(180.0 * M_tot, 18.0 * L);
    const Real R_mid = std::sqrt(R_env * dom.r_trans);

    std::vector<std::array<Real, 3>> outer_layers;
    outer_layers.push_back({-1.0, R_env, 0.0});
    if (dom.r_trans / R_env > 6.5) {
      outer_layers.push_back({R_env, R_mid, 1.0});
      outer_layers.push_back({R_mid, dom.r_trans, 1.0});
    } else {
      outer_layers.push_back({R_env, dom.r_trans, 1.0});
    }
    outer_layers.push_back({dom.r_trans, dom.r_out, 2.0});

    for (size_t il = 0; il < outer_layers.size(); ++il) {
      for (int q = 0; q < 10; ++q) {
        ElemSpec e;
        set_rot(e);
        e.map_type = kMapEnvelope;
        e.wedge = exp_wedge[q];
        e.box_half = L;
        e.inner_cube_off[0] = (exp_cube[q] == 0) ? -L : +L;
        e.inner_cube_off[1] = 0.0;
        e.inner_cube_off[2] = 0.0;
        e.rin  = outer_layers[il][0];
        e.rout = outer_layers[il][1];
        e.radial_kind = static_cast<int>(outer_layers[il][2]);
        for (int d = 0; d < 3; ++d) { e.center[d] = dom.mid[d]; }
        AppendHRefined(dom.elems_h, e, href);
      }
    }
  }

  const int ne = static_cast<int>(dom.elems_h.size());
  for (int e = 0; e < ne; ++e) { ComputeElemBBox(dom.elems_h[e]); }

  // Helper to map (f, u, v) -> xi[3]
  auto face_uv_to_xi = [](const int f, const Real u, const Real v, Real xi[3]) {
    const int dperp = f / 2;
    const Real sgn = (f % 2 == 0) ? -1.0 : 1.0;
    if (dperp == 0)      { xi[0] = sgn; xi[1] = u;   xi[2] = v; }
    else if (dperp == 1) { xi[0] = u;   xi[1] = sgn; xi[2] = v; }
    else                 { xi[0] = u;   xi[1] = v;   xi[2] = sgn; }
  };

  struct FacePts {
    Real p[6][3]; // 4 corners + midpoint + off-center test point (0.37, -0.41)
  };
  const Real us[6] = {-1.0,  1.0, -1.0, 1.0, 0.0,  0.37};
  const Real vs[6] = {-1.0, -1.0,  1.0, 1.0, 0.0, -0.41};
  std::vector<FacePts> fpts(6 * ne);
  for (int e = 0; e < ne; ++e) {
    for (int f = 0; f < 6; ++f) {
      for (int q = 0; q < 6; ++q) {
        Real xi[3];
        face_uv_to_xi(f, us[q], vs[q], xi);
        Dual3 xd[3];
        ElemMapPoint(dom.elems_h[e], xi, xd);
        fpts[6 * e + f].p[q][0] = xd[0].v;
        fpts[6 * e + f].p[q][1] = xd[1].v;
        fpts[6 * e + f].p[q][2] = xd[2].v;
      }
    }
  }

  // Match interior faces & assign Horizon / Outer boundary conditions
  dom.faces_h.resize(6 * ne);
  for (int e = 0; e < ne; ++e) {
    for (int f = 0; f < 6; ++f) {
      FaceSpec &fs = dom.faces_h[6 * e + f];
      fs.elem = e; fs.face = f;
      fs.bc_type = kFaceInterior;
      fs.nbr_elem = -1; fs.nbr_face = -1;
    }
  }

  dom.max_face_mismatch = 0.0;
  for (int e1 = 0; e1 < ne; ++e1) {
    for (int f1 = 0; f1 < 6; ++f1) {
      FaceSpec &fs1 = dom.faces_h[6 * e1 + f1];
      if (fs1.nbr_elem >= 0) continue;
      // Scale for tolerance check at face midpoint
      const Real *m1 = fpts[6 * e1 + f1].p[4];
      const Real r1 = std::sqrt(m1[0]*m1[0] + m1[1]*m1[1] + m1[2]*m1[2]);
      const Real tol = 1.0e-8 * std::max(1.0, r1);
      bool found = false;
      for (int e2 = e1 + 1; e2 < ne && !found; ++e2) {
        for (int f2 = 0; f2 < 6 && !found; ++f2) {
          if (dom.faces_h[6 * e2 + f2].nbr_elem >= 0) continue;
          const Real *m2 = fpts[6 * e2 + f2].p[4];
          const Real dm = std::fabs(m1[0]-m2[0]) + std::fabs(m1[1]-m2[1]) + std::fabs(m1[2]-m2[2]);
          if (dm > 3.0 * tol) continue;
          // Test all 8 symmetries using point 5 (0.37, -0.41) + corners
          for (int sw = 0; sw < 2 && !found; ++sw) {
            for (int fu = 0; fu < 2 && !found; ++fu) {
              for (int fv = 0; fv < 2 && !found; ++fv) {
                Real maxd = 0.0;
                bool ok = true;
                for (int q = 0; q < 6; ++q) {
                  Real u1 = us[q], v1 = vs[q];
                  Real u2 = sw ? v1 : u1;
                  Real v2 = sw ? u1 : v1;
                  if (fu) u2 = -u2;
                  if (fv) v2 = -v2;
                  Real xi2[3];
                  face_uv_to_xi(f2, u2, v2, xi2);
                  Dual3 xd2[3];
                  ElemMapPoint(dom.elems_h[e2], xi2, xd2);
                  const Real d = std::sqrt((fpts[6*e1+f1].p[q][0] - xd2[0].v) *
                                           (fpts[6*e1+f1].p[q][0] - xd2[0].v) +
                                           (fpts[6*e1+f1].p[q][1] - xd2[1].v) *
                                           (fpts[6*e1+f1].p[q][1] - xd2[1].v) +
                                           (fpts[6*e1+f1].p[q][2] - xd2[2].v) *
                                           (fpts[6*e1+f1].p[q][2] - xd2[2].v));
                  maxd = std::max(maxd, d);
                  if (d > tol) { ok = false; break; }
                }
                if (ok) {
                  dom.max_face_mismatch = std::max(dom.max_face_mismatch, maxd / std::max(1.0, r1));
                  fs1.bc_type = kFaceInterior;
                  fs1.nbr_elem = e2; fs1.nbr_face = f2;
                  fs1.swap_uv = sw; fs1.flip_u = fu; fs1.flip_v = fv;
                  FaceSpec &fs2 = dom.faces_h[6 * e2 + f2];
                  fs2.bc_type = kFaceInterior;
                  fs2.nbr_elem = e1; fs2.nbr_face = f1;
                  fs2.swap_uv = sw;
                  // Inverse permutation of (u2, v2) -> (u1, v1):
                  // If sw==0: u1 = (-1)^fu u2, v1 = (-1)^fv v2 -> same fu, fv.
                  // If sw==1: u2 = (-1)^fu v1, v2 = (-1)^fv u1 -> u1 = (-1)^fv v2, v1 = (-1)^fu u2 -> flip_u2 = fv, flip_v2 = fu!
                  fs2.flip_u = sw ? fv : fu;
                  fs2.flip_v = sw ? fu : fv;
                  found = true;
                }
              }
            }
          }
        }
      }
      if (!found) {
        // Classify boundary face: Horizon (f == 4 on KS inner shell with xi_min[2] == -1) or Outer Dirichlet
        const ElemSpec &es1 = dom.elems_h[e1];
        if (es1.has_ks_inner && f1 == 4 && es1.xi_min[2] < -0.5) {
          fs1.bc_type = kFaceHorizon;
          fs1.bh_id = es1.bh_owner;
        } else if (es1.radial_kind == 2 && f1 == 5 && es1.xi_max[2] > 0.5) {
          fs1.bc_type = kFaceOuterDirichlet;
        } else {
          std::cout << "### FATAL ERROR in nrpic_xcts_spec_domain.hpp: unmatched face ("
                    << e1 << ", " << f1 << ") at x=(" << m1[0] << "," << m1[1] << ","
                    << m1[2] << ")" << std::endl;
          std::exit(EXIT_FAILURE);
        }
      }
    }
  }

  // Upload elements and faces to GPU
  dom.elems_d = DvceArray1D<ElemSpec>("xcts_spec_elems", ne);
  auto eh = Kokkos::create_mirror_view(dom.elems_d);
  for (int e = 0; e < ne; ++e) { eh(e) = dom.elems_h[e]; }
  Kokkos::deep_copy(dom.elems_d, eh);

  dom.faces_d = DvceArray1D<FaceSpec>("xcts_spec_faces", 6 * ne);
  auto fh = Kokkos::create_mirror_view(dom.faces_d);
  for (size_t q = 0; q < dom.faces_h.size(); ++q) { fh(q) = dom.faces_h[q]; }
  Kokkos::deep_copy(dom.faces_d, fh);

  // Build p-Multigrid level hierarchy: coarse N=4, optional mid, fine=n_fine
  dom.level_N.clear();
  dom.level_N.push_back(4);
  if (n_fine >= 8) {
    const int n_mid = std::max(5, std::min(n_fine - 2, (4 + n_fine) / 2));
    if (n_mid > 4 && n_mid < n_fine) { dom.level_N.push_back(n_mid); }
  }
  if (n_fine > dom.level_N.back()) { dom.level_N.push_back(n_fine); }
  dom.n_levels = static_cast<int>(dom.level_N.size());
  dom.levels.resize(dom.n_levels);

  for (int lvl = 0; lvl < dom.n_levels; ++lvl) {
    SpecLevelGeom &lg = dom.levels[lvl];
    lg.N = dom.level_N[lvl];
    lg.n_elem = ne;
    lg.n_faces = 6 * ne;
    ComputeLGL(lg.N, lg.xi, lg.w, lg.bary, lg.D);
    if (lvl > 0) {
      BuildInterp1D(dom.levels[lvl - 1].N, dom.levels[lvl - 1].xi,
                    dom.levels[lvl - 1].bary, lg.N, lg.xi, lg.P_prev);
    }

    const int N = lg.N;
    lg.vgeom = DvceArray5D<Real>("xcts_vgeom", ne, N, N, N, 13);
    lg.fgeom = DvceArray5D<Real>("xcts_fgeom", ne, 6, N, N, 17);

    auto vg = Kokkos::create_mirror_view(lg.vgeom);
    auto fg = Kokkos::create_mirror_view(lg.fgeom);
    Real min_dj = 1.0e300;
    Real max_ksh = 0.0;
    Real max_nm = 0.0;

    for (int e = 0; e < ne; ++e) {
      const ElemSpec &es = dom.elems_h[e];
      for (int k = 0; k < N; ++k) {
        for (int j = 0; j < N; ++j) {
          for (int i = 0; i < N; ++i) {
            const Real xi3[3] = {lg.xi[i], lg.xi[j], lg.xi[k]};
            Dual3 xd[3];
            ElemMapPoint(es, xi3, xd);
            const Real J[3][3] = {
              {xd[0].d0, xd[0].d1, xd[0].d2},
              {xd[1].d0, xd[1].d1, xd[1].d2},
              {xd[2].d0, xd[2].d1, xd[2].d2}
            };
            Real iJ[3][3];
            const Real det = Inv3x3(J, iJ);
            if (lvl == dom.n_levels - 1) { min_dj = std::min(min_dj, det); }
            vg(e, k, j, i, 0) = xd[0].v;
            vg(e, k, j, i, 1) = xd[1].v;
            vg(e, k, j, i, 2) = xd[2].v;
            for (int m = 0; m < 3; ++m) {
              for (int d = 0; d < 3; ++d) {
                vg(e, k, j, i, 3 + m * 3 + d) = iJ[m][d];
              }
            }
            vg(e, k, j, i, 12) = det;
          }
        }
      }

      for (int f = 0; f < 6; ++f) {
        const int dperp = f / 2;
        const Real sgn = (f % 2 == 0) ? -1.0 : 1.0;
        const FaceSpec &fs = dom.faces_h[6 * e + f];
        for (int iv = 0; iv < N; ++iv) {
          for (int iu = 0; iu < N; ++iu) {
            Real xi3[3];
            face_uv_to_xi(f, lg.xi[iu], lg.xi[iv], xi3);
            Dual3 xd[3];
            ElemMapPoint(es, xi3, xd);
            const Real J[3][3] = {
              {xd[0].d0, xd[0].d1, xd[0].d2},
              {xd[1].d0, xd[1].d1, xd[1].d2},
              {xd[2].d0, xd[2].d1, xd[2].d2}
            };
            Real iJ[3][3];
            const Real det = Inv3x3(J, iJ);
            Real Nv[3];
            for (int d = 0; d < 3; ++d) { Nv[d] = sgn * det * iJ[dperp][d]; }
            const Real Jf = std::sqrt(Nv[0]*Nv[0] + Nv[1]*Nv[1] + Nv[2]*Nv[2]);
            const Real hp = det / Jf;
            fg(e, f, iv, iu, 0) = xd[0].v;
            fg(e, f, iv, iu, 1) = xd[1].v;
            fg(e, f, iv, iu, 2) = xd[2].v;
            fg(e, f, iv, iu, 3) = Nv[0] / Jf;
            fg(e, f, iv, iu, 4) = Nv[1] / Jf;
            fg(e, f, iv, iu, 5) = Nv[2] / Jf;
            fg(e, f, iv, iu, 6) = Jf;
            fg(e, f, iv, iu, 7) = hp;
            for (int m = 0; m < 3; ++m) {
              for (int d = 0; d < 3; ++d) {
                fg(e, f, iv, iu, 8 + m * 3 + d) = iJ[m][d];
              }
            }
            if (lvl == dom.n_levels - 1 && fs.bc_type == kFaceHorizon && fs.bh_id >= 0) {
              Real gr_d[3];
              const Real rk = nrpic_sks::SksRadiusAndGrad(
                  sks.bh[fs.bh_id], xd[0].v, xd[1].v, xd[2].v, gr_d);
              max_ksh = std::max(max_ksh, std::fabs(rk - sks.bh[fs.bh_id].rexc));
            }
          }
        }
      }
    }

    if (lvl == dom.n_levels - 1) {
      for (int e = 0; e < ne; ++e) {
        for (int f = 0; f < 6; ++f) {
          const FaceSpec &fs = dom.faces_h[6 * e + f];
          if (fs.bc_type != kFaceInterior) continue;
          for (int iv = 0; iv < N; ++iv) {
            for (int iu = 0; iu < N; ++iu) {
              const int ju = fs.flip_u ? (N - 1 - (fs.swap_uv ? iv : iu))
                                       : (fs.swap_uv ? iv : iu);
              const int jv = fs.flip_v ? (N - 1 - (fs.swap_uv ? iu : iv))
                                       : (fs.swap_uv ? iu : iv);
              const Real dn = std::sqrt(
                  (fg(e, f, iv, iu, 3) + fg(fs.nbr_elem, fs.nbr_face, jv, ju, 3)) *
                  (fg(e, f, iv, iu, 3) + fg(fs.nbr_elem, fs.nbr_face, jv, ju, 3)) +
                  (fg(e, f, iv, iu, 4) + fg(fs.nbr_elem, fs.nbr_face, jv, ju, 4)) *
                  (fg(e, f, iv, iu, 4) + fg(fs.nbr_elem, fs.nbr_face, jv, ju, 4)) +
                  (fg(e, f, iv, iu, 5) + fg(fs.nbr_elem, fs.nbr_face, jv, ju, 5)) *
                  (fg(e, f, iv, iu, 5) + fg(fs.nbr_elem, fs.nbr_face, jv, ju, 5)));
              max_nm = std::max(max_nm, dn);
            }
          }
        }
      }
      dom.min_detJ = min_dj;
      dom.max_ks_horizon_err = max_ksh;
      dom.max_normal_mismatch = max_nm;
    }

    Kokkos::deep_copy(lg.vgeom, vg);
    Kokkos::deep_copy(lg.fgeom, fg);
  }

  if (!(dom.min_detJ > 0.0) || dom.max_face_mismatch > 1.0e-9 ||
      dom.max_normal_mismatch > 1.0e-9 || dom.max_ks_horizon_err > 1.0e-10) {
    std::cout << "### FATAL ERROR: Spectral DG domain conformity / Jacobian check failed: "
              << "min_detJ=" << dom.min_detJ
              << ", max_face_mismatch=" << dom.max_face_mismatch
              << ", max_normal_mismatch=" << dom.max_normal_mismatch
              << ", max_ks_hor_err=" << dom.max_ks_horizon_err << std::endl;
    std::exit(EXIT_FAILURE);
  }
}

}  // namespace nrpic_xcts_spec
}  // namespace particles

#endif  // PARTICLES_NRPIC_XCTS_SPEC_DOMAIN_HPP_
