#ifndef PARTICLES_NRPIC_SKS_HPP_
#define PARTICLES_NRPIC_SKS_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_sks.hpp
//! \brief Boosted 3D Superposed Kerr-Schild (SKS) conformal background geometry and
//! Cook-Pfeiffer horizon / Turducken stuffing utilities for the AthenaK XCTS solver.
//!
//! Computes exact lab-frame ADM quantities (gamma_ij, K_ij, K, alpha, beta^i) and
//! exact spatial/temporal derivatives for up to kSksMaxBH arbitrarily spinning and
//! Lorentz-boosted black holes using forward-mode 4D dual-number differentiation
//! (Dual4), eliminating hand-derived Christoffel/boost algebra errors.

#include <cmath>

#include "athena.hpp"
#include "coordinates/adm.hpp"

namespace particles {
namespace nrpic_sks {

constexpr int kSksMaxBH = 8;

//----------------------------------------------------------------------------------------
//! \struct Dual4
//! \brief Forward-mode 4D first-order dual number: value + (d_t, d_x, d_y, d_z).

struct Dual4 {
  Real v, dt, dx, dy, dz;

  KOKKOS_INLINE_FUNCTION
  Dual4() : v(0.0), dt(0.0), dx(0.0), dy(0.0), dz(0.0) {}

  KOKKOS_INLINE_FUNCTION
  Dual4(const Real val) : v(val), dt(0.0), dx(0.0), dy(0.0), dz(0.0) {}

  KOKKOS_INLINE_FUNCTION
  Dual4(const Real val, const Real a_dt, const Real a_dx, const Real a_dy,
        const Real a_dz)
      : v(val), dt(a_dt), dx(a_dx), dy(a_dy), dz(a_dz) {}

  KOKKOS_INLINE_FUNCTION
  Dual4 operator-() const { return Dual4(-v, -dt, -dx, -dy, -dz); }

  KOKKOS_INLINE_FUNCTION
  Dual4& operator+=(const Dual4 &o) {
    v += o.v; dt += o.dt; dx += o.dx; dy += o.dy; dz += o.dz;
    return *this;
  }

  KOKKOS_INLINE_FUNCTION
  Dual4& operator-=(const Dual4 &o) {
    v -= o.v; dt -= o.dt; dx -= o.dx; dy -= o.dy; dz -= o.dz;
    return *this;
  }
};

KOKKOS_INLINE_FUNCTION
Dual4 operator+(const Dual4 &a, const Dual4 &b) {
  return Dual4(a.v + b.v, a.dt + b.dt, a.dx + b.dx, a.dy + b.dy, a.dz + b.dz);
}

KOKKOS_INLINE_FUNCTION
Dual4 operator-(const Dual4 &a, const Dual4 &b) {
  return Dual4(a.v - b.v, a.dt - b.dt, a.dx - b.dx, a.dy - b.dy, a.dz - b.dz);
}

KOKKOS_INLINE_FUNCTION
Dual4 operator*(const Dual4 &a, const Dual4 &b) {
  return Dual4(a.v * b.v,
               a.dt * b.v + a.v * b.dt,
               a.dx * b.v + a.v * b.dx,
               a.dy * b.v + a.v * b.dy,
               a.dz * b.v + a.v * b.dz);
}

KOKKOS_INLINE_FUNCTION
Dual4 operator/(const Dual4 &a, const Dual4 &b) {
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

KOKKOS_INLINE_FUNCTION
Dual4 dsqrt(const Dual4 &a) {
  const Real s = sqrt(fmax(a.v, 1.0e-300));
  const Real is = (a.v > 1.0e-300) ? (0.5 / s) : 0.0;
  return Dual4(s, a.dt * is, a.dx * is, a.dy * is, a.dz * is);
}

KOKKOS_INLINE_FUNCTION
Dual4 dexp(const Dual4 &a) {
  const Real e = exp(a.v);
  return Dual4(e, e * a.dt, e * a.dx, e * a.dy, e * a.dz);
}

KOKKOS_INLINE_FUNCTION
Real dpart(const Dual4 &a, const int dir) {
  return (dir == 0) ? a.dx : ((dir == 1) ? a.dy : a.dz);
}

//----------------------------------------------------------------------------------------
//! \struct SksBH & SksSet
//! \brief Plain aggregates describing boosted, spinning Kerr-Schild black holes.

struct SksBH {
  Real x[3];       // center position
  Real mass;       // Christodoulou / Kerr mass M_A
  Real spin[3];    // Kerr spin vector a_A = M_A * chi_A (length < M_A)
  Real vel[3];     // boost velocity v_A (|v_A| < 1)
  Real att_w;      // Gaussian attenuation width w_A (<= 0: unattenuated W = 1)
  Real rplus;      // outer horizon Kerr-Schild radius M_A + sqrt(M_A^2 - |a_A|^2)
  Real rexc;       // excision Kerr-Schild radius
  Real rstuff;     // Turducken stuffing radius
  Real om_h[3];    // Kerr horizon angular velocity a_A / (2 M_A r_+)
};

struct SksSet {
  int n;           // number of black holes (0 for pure flat background)
  SksBH bh[kSksMaxBH];
};

//! C^4 smooth step on xi in [0, 1] (0 at xi<=0, 1 at xi>=1, derivatives 1..4 vanish at 0,1)
KOKKOS_INLINE_FUNCTION
Real PolyC4(const Real xi) {
  if (xi <= 0.0) return 0.0;
  if (xi >= 1.0) return 1.0;
  const Real x2 = xi * xi;
  return x2 * x2 * xi * (126.0 - 420.0 * xi + 540.0 * x2 - 315.0 * x2 * xi +
                         70.0 * x2 * x2);
}

//! Kerr-Schild radius r_KS and its Cartesian spatial gradient at lab point (x, y, z)
//! for a single boosted spinning BH. Returns r_KS and sets grad_r[0..2].
KOKKOS_INLINE_FUNCTION
Real SksRadiusAndGrad(const SksBH &bh, const Real x, const Real y, const Real z,
                      Real grad_r[3]) {
  const Real v2 = bh.vel[0] * bh.vel[0] + bh.vel[1] * bh.vel[1] + bh.vel[2] * bh.vel[2];
  const Real gamma = 1.0 / sqrt(fmax(1.0 - v2, 1.0e-12));
  const Real gfac = (gamma * gamma) / (gamma + 1.0);

  Dual4 d[3] = {
    Dual4(x - bh.x[0], 0.0, 1.0, 0.0, 0.0),
    Dual4(y - bh.x[1], 0.0, 0.0, 1.0, 0.0),
    Dual4(z - bh.x[2], 0.0, 0.0, 0.0, 1.0)
  };
  Dual4 t(0.0, 1.0, 0.0, 0.0, 0.0);
  Dual4 vd = bh.vel[0] * d[0] + bh.vel[1] * d[1] + bh.vel[2] * d[2];
  Dual4 xb[3];
  for (int a = 0; a < 3; ++a) {
    xb[a] = d[a] + gfac * vd * bh.vel[a] - gamma * bh.vel[a] * t;
  }

  const Dual4 rho2 = xb[0] * xb[0] + xb[1] * xb[1] + xb[2] * xb[2];
  const Real a2 = bh.spin[0] * bh.spin[0] + bh.spin[1] * bh.spin[1] +
                    bh.spin[2] * bh.spin[2];
  Dual4 r_ks;
  const Real eps = 1.0e-6 * fmax(bh.mass, 1.0e-6);
  if (a2 > 1.0e-28 * bh.mass * bh.mass) {
    const Dual4 as = bh.spin[0] * xb[0] + bh.spin[1] * xb[1] + bh.spin[2] * xb[2];
    const Dual4 w = rho2 - a2;
    const Dual4 disc = w * w + 4.0 * as * as;
    const Dual4 disc_s = (disc.v > 1.0e-28 * bh.mass * bh.mass * bh.mass * bh.mass)
                             ? dsqrt(disc)
                             : Dual4(1.0e-14 * bh.mass * bh.mass);
    const Dual4 r2 = 0.5 * (w + disc_s);
    if (r2.v > eps * eps) {
      r_ks = dsqrt(r2);
    } else {
      r_ks = 0.5 * (eps + r2 / eps);
    }
  } else {
    if (rho2.v > eps * eps) {
      r_ks = dsqrt(rho2);
    } else {
      r_ks = 0.5 * (eps + rho2 / eps);
    }
  }
  grad_r[0] = r_ks.dx;
  grad_r[1] = r_ks.dy;
  grad_r[2] = r_ks.dz;
  return r_ks.v;
}

//! Minimum Kerr-Schild radius over all BHs and its owning BH index (returns 1e300 if n==0)
KOKKOS_INLINE_FUNCTION
Real SksMinRadiusRatio(const SksSet &set, const Real x, const Real y, const Real z,
                       int &owner, Real &r_ks_out, Real grad_r[3]) {
  owner = -1;
  r_ks_out = 1.0e300;
  Real min_ratio = 1.0e300;
  grad_r[0] = grad_r[1] = grad_r[2] = 0.0;
  for (int c = 0; c < set.n; ++c) {
    Real gr[3];
    const Real r_ks = SksRadiusAndGrad(set.bh[c], x, y, z, gr);
    const Real ratio = r_ks / fmax(set.bh[c].rexc, 1.0e-12);
    if (ratio < min_ratio) {
      min_ratio = ratio;
      owner = c;
      r_ks_out = r_ks;
      grad_r[0] = gr[0];
      grad_r[1] = gr[1];
      grad_r[2] = gr[2];
    }
  }
  return min_ratio;
}

//----------------------------------------------------------------------------------------
//! \fn void SksEvalSingle
//! \brief Evaluates exact boosted, spinning Kerr-Schild ADM fields (gamma_ij, K_ij, K,
//! alpha, beta^i) with exact 4D Dual4 derivatives at lab coordinates (x, y, z).

KOKKOS_INLINE_FUNCTION
void SksEvalSingle(const SksBH &bh, const Real x, const Real y, const Real z,
                   Dual4 g_dd[6], Dual4 &alpha, Dual4 beta_u[3], Dual4 K_dd[6],
                   Dual4 &trK, Dual4 &r_ks) {
  const Real v2 = bh.vel[0] * bh.vel[0] + bh.vel[1] * bh.vel[1] + bh.vel[2] * bh.vel[2];
  const Real gamma = 1.0 / sqrt(fmax(1.0 - v2, 1.0e-12));
  const Real gfac = (gamma * gamma) / (gamma + 1.0);

  Dual4 d[3] = {
    Dual4(x - bh.x[0], 0.0, 1.0, 0.0, 0.0),
    Dual4(y - bh.x[1], 0.0, 0.0, 1.0, 0.0),
    Dual4(z - bh.x[2], 0.0, 0.0, 0.0, 1.0)
  };
  Dual4 t(0.0, 1.0, 0.0, 0.0, 0.0);
  Dual4 vd = bh.vel[0] * d[0] + bh.vel[1] * d[1] + bh.vel[2] * d[2];
  Dual4 xb[3];
  for (int a = 0; a < 3; ++a) {
    xb[a] = d[a] + gfac * vd * bh.vel[a] - gamma * bh.vel[a] * t;
  }

  const Dual4 rho2 = xb[0] * xb[0] + xb[1] * xb[1] + xb[2] * xb[2];
  const Real a2 = bh.spin[0] * bh.spin[0] + bh.spin[1] * bh.spin[1] +
                    bh.spin[2] * bh.spin[2];
  const Real eps = 1.0e-6 * fmax(bh.mass, 1.0e-6);
  Dual4 as(0.0);
  if (a2 > 1.0e-28 * bh.mass * bh.mass) {
    as = bh.spin[0] * xb[0] + bh.spin[1] * xb[1] + bh.spin[2] * xb[2];
    const Dual4 w = rho2 - a2;
    const Dual4 disc = w * w + 4.0 * as * as;
    const Dual4 disc_s = (disc.v > 1.0e-28 * bh.mass * bh.mass * bh.mass * bh.mass)
                             ? dsqrt(disc)
                             : Dual4(1.0e-14 * bh.mass * bh.mass);
    const Dual4 r2 = 0.5 * (w + disc_s);
    r_ks = (r2.v > eps * eps) ? dsqrt(r2) : (0.5 * (eps + r2 / eps));
  } else {
    r_ks = (rho2.v > eps * eps) ? dsqrt(rho2) : (0.5 * (eps + rho2 / eps));
  }

  const Dual4 r2p = r_ks * r_ks;
  const Dual4 H = (bh.mass * r2p * r_ks) / (r2p * r2p + as * as);

  // Rest-frame spatial null covector:
  //   lbar = (r * xb - a x xb + (a . xb) * a / r) / (r^2 + a^2)
  // Matches cartesian_ks.hpp for a = (0, 0, a_z).
  const Dual4 axx[3] = {
    bh.spin[1] * xb[2] - bh.spin[2] * xb[1],
    bh.spin[2] * xb[0] - bh.spin[0] * xb[2],
    bh.spin[0] * xb[1] - bh.spin[1] * xb[0]
  };
  const Dual4 denom = r2p + a2;
  Dual4 lbar[3];
  for (int i = 0; i < 3; ++i) {
    lbar[i] = (r_ks * xb[i] - axx[i] + (as * bh.spin[i]) / r_ks) / denom;
  }

  // Lorentz boost covector lbar_mu = (1, lbar_i) back to lab frame
  const Dual4 vl = bh.vel[0] * lbar[0] + bh.vel[1] * lbar[1] + bh.vel[2] * lbar[2];
  const Dual4 l0 = gamma * (1.0 - vl);
  Dual4 l[3];
  for (int i = 0; i < 3; ++i) {
    l[i] = lbar[i] + gfac * vl * bh.vel[i] - gamma * bh.vel[i];
  }

  // Metric, lapse, and shift (all Dual4 -> exact partial_t and partial_i!)
  const Dual4 twoH = 2.0 * H;
  const Dual4 alp2 = 1.0 / (1.0 + twoH * l0 * l0);
  alpha = dsqrt(alp2);
  const Dual4 bfac = twoH * l0 * alp2;
  Dual4 beta_d[3];
  for (int i = 0; i < 3; ++i) {
    beta_d[i] = twoH * l0 * l[i];
    beta_u[i] = bfac * l[i];
  }
  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  for (int i = 0; i < 3; ++i) {
    for (int j = i; j < 3; ++j) {
      g_dd[ix[i][j]] = ((i == j) ? 1.0 : 0.0) + twoH * l[i] * l[j];
    }
  }

  // Real-valued inverse metric and Christoffel symbols for exact K_ij = (D_i beta_j + D_j beta_i - dt gamma_ij)/(2 alpha)
  Real guu[3][3];
  for (int i = 0; i < 3; ++i) {
    for (int j = 0; j < 3; ++j) {
      guu[i][j] = ((i == j) ? 1.0 : 0.0) - twoH.v * alp2.v * l[i].v * l[j].v;
    }
  }
  Real Gam_udd[3][3][3];
  for (int c = 0; c < 3; ++c) {
    for (int a = 0; a < 3; ++a) {
      for (int b = a; b < 3; ++b) {
        Real s = 0.0;
        for (int e = 0; e < 3; ++e) {
          const Real dg_bae = dpart(g_dd[ix[b][e]], a);
          const Real dg_abe = dpart(g_dd[ix[a][e]], b);
          const Real dg_eab = dpart(g_dd[ix[a][b]], e);
          s += 0.5 * guu[c][e] * (dg_bae + dg_abe - dg_eab);
        }
        Gam_udd[c][a][b] = s;
        Gam_udd[c][b][a] = s;
      }
    }
  }
  const Real ialp2 = 0.5 / alpha.v;
  Real kval[6];
  for (int a = 0; a < 3; ++a) {
    for (int b = a; b < 3; ++b) {
      Real db = dpart(beta_d[b], a) + dpart(beta_d[a], b) - g_dd[ix[a][b]].dt;
      for (int e = 0; e < 3; ++e) {
        db -= 2.0 * Gam_udd[e][a][b] * beta_d[e].v;
      }
      kval[ix[a][b]] = ialp2 * db;
    }
  }
  Real trk_val = 0.0;
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      trk_val += guu[a][b] * kval[ix[a][b]];
    }
  }
  for (int v = 0; v < 6; ++v) { K_dd[v] = Dual4(kval[v]); }
  trK = Dual4(trk_val);
}

//----------------------------------------------------------------------------------------
//! \struct SksBgPoint
//! \brief Conformal background geometry and first derivatives at one spatial point.

struct SksBgPoint {
  Real gdd[6];       // bar_gamma_ij (xx, xy, xz, yy, yz, zz)
  Real guu[6];       // bar_gamma^ij
  Real detg;         // det(bar_gamma)
  Real dgdd[3][6];   // d_k bar_gamma_ij
  Real Gam[3][6];    // bar_Gamma^c_{ab} (c in 0..2, ab in 0..5)
  Real trK;          // K
  Real alp;          // alpha_bg
  Real dalp[3];      // d_k alpha_bg
  Real bet[3];       // beta_bg^i
  Real dbet[3][3];   // dbet[k][i] = d_k beta_bg^i
};

//! Evaluates superposed conformal background (flat when set.n == 0) at (x, y, z).
KOKKOS_INLINE_FUNCTION
void SksEvalBackground(const SksSet &set, const Real x, const Real y, const Real z,
                       SksBgPoint &out) {
  Dual4 g[6];
  for (int v = 0; v < 6; ++v) {
    g[v] = (v == 0 || v == 3 || v == 5) ? Dual4(1.0) : Dual4(0.0);
  }
  Dual4 alp(1.0);
  Dual4 bet[3] = {Dual4(0.0), Dual4(0.0), Dual4(0.0)};
  Real trK_tot = 0.0;

  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  for (int c = 0; c < set.n; ++c) {
    Dual4 gs[6], as, bs[3], ks[6], tk, rk;
    SksEvalSingle(set.bh[c], x, y, z, gs, as, bs, ks, tk, rk);
    Dual4 W(1.0);
    if (set.bh[c].att_w > 0.0) {
      const Dual4 arg = -(rk * rk) / (set.bh[c].att_w * set.bh[c].att_w);
      W = dexp(arg);
    }
    for (int v = 0; v < 6; ++v) {
      const Real delta_v = (v == 0 || v == 3 || v == 5) ? 1.0 : 0.0;
      g[v] += W * (gs[v] - delta_v);
    }
    alp += W * (as - 1.0);
    for (int a = 0; a < 3; ++a) {
      bet[a] += W * bs[a];
    }
    trK_tot += W.v * tk.v;
  }

  for (int v = 0; v < 6; ++v) {
    out.gdd[v] = g[v].v;
    out.dgdd[0][v] = g[v].dx;
    out.dgdd[1][v] = g[v].dy;
    out.dgdd[2][v] = g[v].dz;
  }
  out.detg = adm::SpatialDet(out.gdd[0], out.gdd[1], out.gdd[2],
                             out.gdd[3], out.gdd[4], out.gdd[5]);
  adm::SpatialInv(1.0 / out.detg, out.gdd[0], out.gdd[1], out.gdd[2],
                  out.gdd[3], out.gdd[4], out.gdd[5],
                  &out.guu[0], &out.guu[1], &out.guu[2],
                  &out.guu[3], &out.guu[4], &out.guu[5]);
  for (int c = 0; c < 3; ++c) {
    for (int a = 0; a < 3; ++a) {
      for (int b = a; b < 3; ++b) {
        Real s = 0.0;
        for (int e = 0; e < 3; ++e) {
          s += 0.5 * out.guu[ix[c][e]] *
               (out.dgdd[a][ix[b][e]] + out.dgdd[b][ix[a][e]] - out.dgdd[e][ix[a][b]]);
        }
        out.Gam[c][ix[a][b]] = s;
      }
    }
  }
  out.trK = trK_tot;
  out.alp = alp.v;
  out.dalp[0] = alp.dx;
  out.dalp[1] = alp.dy;
  out.dalp[2] = alp.dz;
  for (int i = 0; i < 3; ++i) {
    out.bet[i] = bet[i].v;
    out.dbet[0][i] = bet[i].dx;
    out.dbet[1][i] = bet[i].dy;
    out.dbet[2][i] = bet[i].dz;
  }
}

//! Evaluates analytic spatial derivatives of K, bar_R, bar_D^2(alpha_bg),
//! bar_D_j(B0^{ij}), bar_C^{ij}_l, and d_j(bar_C^{ij}_l) at (x, y, z) using a
//! 4th-order centered micro-stencil (step h = 5e-3 * L_scale).
//! Also evaluates the Cook-Pfeiffer horizon normal bar_s^i and its divergence if owner >= 0.
KOKKOS_INLINE_FUNCTION
void SksEvalAuxDerivs(const SksSet &set, const Real x, const Real y, const Real z,
                      const Real omega[3], const Real adot, const Real cm[3],
                      const Real v_shift[3], const int owner, const Real h_step,
                      Real dK[3], Real &barR, Real &lap_alp, Real div_B0[3],
                      Real C_mat[18], Real div_C[9], Real s_up[3], Real &div_s) {
  dK[0] = dK[1] = dK[2] = 0.0;
  barR = 0.0;
  lap_alp = 0.0;
  div_B0[0] = div_B0[1] = div_B0[2] = 0.0;
  for (int q = 0; q < 18; ++q) { C_mat[q] = 0.0; }
  for (int q = 0; q < 9; ++q) { div_C[q] = 0.0; }
  s_up[0] = s_up[1] = s_up[2] = 0.0;
  div_s = 0.0;

  if (set.n == 0 && omega[0] == 0.0 && omega[1] == 0.0 && omega[2] == 0.0 &&
      adot == 0.0) {
    return;
  }

  SksBgPoint p0;
  SksEvalBackground(set, x, y, z, p0);

  const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
  auto fill_C_and_B0 = [&](const SksBgPoint &bg, const Real px, const Real py,
                           const Real pz, Real B0[6], Real C[18]) {
    // Frame velocity beta_frame^i = (Omega x (x - x_cm))^i + adot * (x - x_cm)^i
    const Real dx = px - cm[0], dy = py - cm[1], dz = pz - cm[2];
    const Real btot[3] = {
      bg.bet[0] + v_shift[0] + (omega[1] * dz - omega[2] * dy) + adot * dx,
      bg.bet[1] + v_shift[1] + (omega[2] * dx - omega[0] * dz) + adot * dy,
      bg.bet[2] + v_shift[2] + (omega[0] * dy - omega[1] * dx) + adot * dz
    };
    const Real db_tot[3][3] = {
      {bg.dbet[0][0] + adot, bg.dbet[0][1] + omega[2], bg.dbet[0][2] - omega[1]},
      {bg.dbet[1][0] - omega[2], bg.dbet[1][1] + adot, bg.dbet[1][2] + omega[0]},
      {bg.dbet[2][0] + omega[1], bg.dbet[2][1] - omega[0], bg.dbet[2][2] + adot}
    };
    // D_k btot^j = db_tot[k][j] + Gam^j_{kl} btot^l
    Real D_b[3][3];
    for (int k = 0; k < 3; ++k) {
      for (int j = 0; j < 3; ++j) {
        Real s = db_tot[k][j];
        for (int l = 0; l < 3; ++l) {
          s += bg.Gam[j][ix[k][l]] * btot[l];
        }
        D_b[k][j] = s;
      }
    }
    const Real div_b = D_b[0][0] + D_b[1][1] + D_b[2][2];
    for (int i = 0; i < 3; ++i) {
      for (int j = i; j < 3; ++j) {
        Real val = -(2.0 / 3.0) * bg.guu[ix[i][j]] * div_b;
        for (int k = 0; k < 3; ++k) {
          val += bg.guu[ix[i][k]] * D_b[k][j] + bg.guu[ix[j][k]] * D_b[k][i];
        }
        B0[ix[i][j]] = val;
      }
    }
    // C^{ij}_l = (bar_g^{ik} bar_Gam^j_{kl} + bar_g^{jk} bar_Gam^i_{kl}
    //             - (2/3) bar_g^{ij} bar_Gam^k_{kl})
    // Stored as C[ab * 3 + l] for ab in 0..5, l in 0..2.
    Real tr_gam[3] = {0.0, 0.0, 0.0};
    for (int l = 0; l < 3; ++l) {
      for (int k = 0; k < 3; ++k) {
        tr_gam[l] += bg.Gam[k][ix[k][l]];
      }
    }
    for (int i = 0; i < 3; ++i) {
      for (int j = i; j < 3; ++j) {
        const int ab = ix[i][j];
        for (int l = 0; l < 3; ++l) {
          Real cv = -(2.0 / 3.0) * bg.guu[ab] * tr_gam[l];
          for (int k = 0; k < 3; ++k) {
            cv += bg.guu[ix[i][k]] * bg.Gam[j][ix[k][l]] +
                  bg.guu[ix[j][k]] * bg.Gam[i][ix[k][l]];
          }
          C[ab * 3 + l] = cv;
        }
      }
    }
  };

  Real B0_c[6];
  fill_C_and_B0(p0, x, y, z, B0_c, C_mat);

  auto eval_s_vec = [&](const Real px, const Real py, const Real pz, Real su[3]) {
    if (owner < 0) {
      su[0] = su[1] = su[2] = 0.0;
      return;
    }
    SksBgPoint bg;
    SksEvalBackground(set, px, py, pz, bg);
    Real gr[3];
    (void)SksRadiusAndGrad(set.bh[owner], px, py, pz, gr);
    Real raw[3] = {0.0, 0.0, 0.0};
    Real norm2 = 0.0;
    for (int i = 0; i < 3; ++i) {
      for (int j = 0; j < 3; ++j) {
        raw[i] += bg.guu[ix[i][j]] * gr[j];
      }
      norm2 += raw[i] * gr[i];
    }
    const Real invn = 1.0 / sqrt(fmax(norm2, 1.0e-30));
    for (int i = 0; i < 3; ++i) { su[i] = raw[i] * invn; }
  };

  if (owner >= 0) {
    eval_s_vec(x, y, z, s_up);
  }

  // 4th-order centered micro-stencil derivatives along x, y, z
  const Real ih = 1.0 / h_step;
  const Real c1[4] = {1.0 / 12.0, -2.0 / 3.0, 2.0 / 3.0, -1.0 / 12.0};
  const int off[4] = {-2, -1, 1, 2};

  Real dGam[3][3][6];
  Real d_dalp[3][3];
  Real dB0[3][6];
  Real dC[3][18];
  Real ds_up[3][3];
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) { d_dalp[a][b] = 0.0; ds_up[a][b] = 0.0; }
    for (int b = 0; b < 6; ++b) { dB0[a][b] = 0.0; }
    for (int b = 0; b < 18; ++b) { dC[a][b] = 0.0; }
    for (int c = 0; c < 3; ++c) {
      for (int ab = 0; ab < 6; ++ab) { dGam[a][c][ab] = 0.0; }
    }
  }

  for (int dir = 0; dir < 3; ++dir) {
    for (int s = 0; s < 4; ++s) {
      const Real shift = static_cast<Real>(off[s]) * h_step;
      const Real px = x + ((dir == 0) ? shift : 0.0);
      const Real py = y + ((dir == 1) ? shift : 0.0);
      const Real pz = z + ((dir == 2) ? shift : 0.0);
      SksBgPoint ps;
      SksEvalBackground(set, px, py, pz, ps);
      const Real w = c1[s] * ih;
      dK[dir] += w * ps.trK;
      for (int b = 0; b < 3; ++b) { d_dalp[dir][b] += w * ps.dalp[b]; }
      for (int c = 0; c < 3; ++c) {
        for (int ab = 0; ab < 6; ++ab) {
          dGam[dir][c][ab] += w * ps.Gam[c][ab];
        }
      }
      Real B0_s[6], C_s[18];
      fill_C_and_B0(ps, px, py, pz, B0_s, C_s);
      for (int ab = 0; ab < 6; ++ab) { dB0[dir][ab] += w * B0_s[ab]; }
      for (int q = 0; q < 18; ++q) { dC[dir][q] += w * C_s[q]; }
      if (owner >= 0) {
        Real ss[3];
        eval_s_vec(px, py, pz, ss);
        for (int i = 0; i < 3; ++i) { ds_up[dir][i] += w * ss[i]; }
      }
    }
  }

  // Conformal Ricci scalar bar_R = bar_g^{ab} (d_c Gam^c_{ab} - d_b Gam^c_{ac}
  //                                          + Gam^c_{cd} Gam^d_{ab} - Gam^c_{bd} Gam^d_{ac})
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      Real r_ab = 0.0;
      for (int c = 0; c < 3; ++c) {
        r_ab += dGam[c][c][ix[a][b]] - dGam[b][c][ix[a][c]];
        for (int d = 0; d < 3; ++d) {
          r_ab += p0.Gam[c][ix[c][d]] * p0.Gam[d][ix[a][b]]
                - p0.Gam[c][ix[b][d]] * p0.Gam[d][ix[a][c]];
        }
      }
      barR += p0.guu[ix[a][b]] * r_ab;
    }
  }

  // Conformal Laplacian bar_D^2 alpha_bg = bar_g^{ij} (d_i d_j alpha - Gam^k_{ij} d_k alpha)
  for (int i = 0; i < 3; ++i) {
    for (int j = 0; j < 3; ++j) {
      Real dd = 0.5 * (d_dalp[i][j] + d_dalp[j][i]);
      for (int k = 0; k < 3; ++k) {
        dd -= p0.Gam[k][ix[i][j]] * p0.dalp[k];
      }
      lap_alp += p0.guu[ix[i][j]] * dd;
    }
  }

  // Covariant divergence bar_D_j B0^{ij} = d_j B0^{ij} + Gam^i_{jl} B0^{lj} + Gam^j_{jl} B0^{il}
  for (int i = 0; i < 3; ++i) {
    Real dv = 0.0;
    for (int j = 0; j < 3; ++j) {
      dv += dB0[j][ix[i][j]];
      for (int l = 0; l < 3; ++l) {
        dv += p0.Gam[i][ix[j][l]] * B0_c[ix[l][j]] +
              p0.Gam[j][ix[j][l]] * B0_c[ix[i][l]];
      }
    }
    div_B0[i] = dv;
  }

  // Divergence of connection-matrix C^{ij}_l: div_C[i*3 + l] = d_j C^{ij}_l + Gam^i_{jm} C^{mj}_l + Gam^j_{jm} C^{im}_l
  // Notice: bar_D_j(C^{ij}_l u^l) = (bar_D_j C^{ij}_l) u^l + C^{ij}_l d_j u^l
  // (where (bar_D_j C^{ij}_l) treats l as an ordinary component index of C_mat!
  // Wait: let's verify!
  // Since B_u^{ij} = L_flat(u)^{ij} + C^{ij}_l u^l is a true rank-2 tensor,
  // bar_D_j B_u^{ij} = d_j(B_u^{ij}) + Gam^i_{jm} B_u^{mj} + Gam^j_{jm} B_u^{im}.
  // Expanding d_j(C^{ij}_l u^l) = (d_j C^{ij}_l) u^l + C^{ij}_l d_j u^l,
  // and adding Gam^i_{jm} C^{mj}_l u^l + Gam^j_{jm} C^{im}_l u^l gives EXACT bar_D_j B_u^{ij}!)
  for (int i = 0; i < 3; ++i) {
    for (int l = 0; l < 3; ++l) {
      Real dc = 0.0;
      for (int j = 0; j < 3; ++j) {
        dc += dC[j][ix[i][j] * 3 + l];
        for (int m = 0; m < 3; ++m) {
          dc += p0.Gam[i][ix[j][m]] * C_mat[ix[m][j] * 3 + l] +
                p0.Gam[j][ix[j][m]] * C_mat[ix[i][m] * 3 + l];
        }
      }
      div_C[i * 3 + l] = dc;
    }
  }

  // Conformal divergence bar_D_i bar_s^i = d_i s^i + Gam^i_{ij} s^j
  if (owner >= 0) {
    Real ds = 0.0;
    for (int i = 0; i < 3; ++i) {
      ds += ds_up[i][i];
      for (int j = 0; j < 3; ++j) {
        ds += p0.Gam[i][ix[i][j]] * s_up[j];
      }
    }
    div_s = ds;
  }
}

}  // namespace nrpic_sks
}  // namespace particles

#endif  // PARTICLES_NRPIC_SKS_HPP_

