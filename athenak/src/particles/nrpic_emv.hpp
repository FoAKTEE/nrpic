#ifndef PARTICLES_NRPIC_EMV_HPP_
#define PARTICLES_NRPIC_EMV_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_emv.hpp
//! \brief Device-portable kernels and options for relativistic charged kinetic particles
//! in curved 3+1 Einstein-Maxwell-Vlasov (EMV) spacetimes:
//!   - 1/alpha-free covariant Lorentz force in canonical Darboux (x^i, u_i) coordinates
//!     with C^2 quintic Hermite, cubic Hermite, cubic B-spline, and trilinear field
//!     reconstruction of (calE^i, calB^i, alpha, beta^i, gamma_ij)
//!   - Symplectic 2-stage 4th-order Gauss-Legendre (GL4) and 1-stage 2nd-order implicit
//!     midpoint pushers with automatic symplectic subcycling for stiff cyclotron motion
//!   - Optional Well-Balanced Majumdar-Papapetrou extremal force splitting for |Q|/M -> 1
//!   - Exact cell-split ray-integral Esirkepov / Villasenor-Buneman charge-conserving
//!     current deposition satisfying discrete continuity to machine precision across
//!     periodic, MeshBlock, and AMR interfaces.

#include <cmath>

#include "athena.hpp"
#include "mesh/mesh.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_mesh.hpp"

#if defined(__CUDACC__)
#define NRPIC_DEV_NOINLINE __noinline__
#else
#define NRPIC_DEV_NOINLINE
#endif

namespace nrpic {

//----------------------------------------------------------------------------------------
//! \struct EmPoint
//! \brief Densitized electromagnetic flux vector densities at one spacetime point:
//!   E[i] = calE^i = sqrt(gamma) E^i,   B[i] = calB^i = sqrt(gamma) B^i.

struct EmPoint {
  Real E[3];
  Real B[3];
};

//----------------------------------------------------------------------------------------
//! \fn LinearWeights
//! \brief Trilinear 1D weights and derivatives for offsets {0, 1}, s in [0, 1).

KOKKOS_INLINE_FUNCTION
void LinearWeights(const Real s, Real w[2], Real dw[2]) {
  w[0] = 1.0 - s;
  w[1] = s;
  dw[0] = -1.0;
  dw[1] = 1.0;
}

//----------------------------------------------------------------------------------------
//! \fn BlendAdm
//! \brief Linear time blend out = (1 - tau) * p0 + tau * p1 for all ADM fields & derivs.

KOKKOS_INLINE_FUNCTION
void BlendAdm(const AdmPoint &p0, const AdmPoint &p1, const Real tau, AdmPoint &out) {
  const Real w0 = 1.0 - tau;
  const Real w1 = tau;
  out.alp = w0*p0.alp + w1*p1.alp;
  for (int i = 0; i < 3; ++i) {
    out.beta[i] = w0*p0.beta[i] + w1*p1.beta[i];
    out.dalp[i] = w0*p0.dalp[i] + w1*p1.dalp[i];
    for (int j = 0; j < 3; ++j) {
      out.g[i][j]     = w0*p0.g[i][j]     + w1*p1.g[i][j];
      out.dbeta[i][j] = w0*p0.dbeta[i][j] + w1*p1.dbeta[i][j];
      for (int k = 0; k < 3; ++k) {
        out.dg[i][j][k] = w0*p0.dg[i][j][k] + w1*p1.dg[i][j][k];
      }
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn BlendEm
//! \brief Linear time blend out = (1 - tau) * e0 + tau * e1 for densitized EM fields.

KOKKOS_INLINE_FUNCTION
void BlendEm(const EmPoint &e0, const EmPoint &e1, const Real tau, EmPoint &out) {
  const Real w0 = 1.0 - tau;
  const Real w1 = tau;
  for (int i = 0; i < 3; ++i) {
    out.E[i] = w0*e0.E[i] + w1*e1.E[i];
    out.B[i] = w0*e0.B[i] + w1*e1.B[i];
  }
}

KOKKOS_INLINE_FUNCTION
void BlendEmQuadratic(const EmPoint &em1, const EmPoint &e0, const EmPoint &e1,
                      const Real tau, const Real dt_ratio, EmPoint &out) {
  Real wm1, w0, w1;
  QuadraticTimeWeights(tau, dt_ratio, wm1, w0, w1);
  for (int i = 0; i < 3; ++i) {
    out.E[i] = wm1*em1.E[i] + w0*e0.E[i] + w1*e1.E[i];
    out.B[i] = wm1*em1.B[i] + w0*e0.B[i] + w1*e1.B[i];
  }
}

//----------------------------------------------------------------------------------------
//! \struct EmriPunctureData
//! \brief Local C^4 Detweiler-Whiting / split-metric singular self-field subtraction hook
//! for EMRI accuracy. Uses factored Riemann-normal spatial distance
//!   s^2 = M_{ij} dx^i dx^j >= 0,   M_{ij} = gamma_{ij}(z) + u_i u_j  (det M = gamma W^2)
//! so s_pos is strictly real and positive definite even inside horizons and ergospheres.

struct EmriPunctureData {
  bool active = false;
  Real z[3] = {0.0, 0.0, 0.0};
  Real u[3] = {0.0, 0.0, 0.0};
  Real M_dd[3][3] = {{1.0, 0.0, 0.0}, {0.0, 1.0, 0.0}, {0.0, 0.0, 1.0}};
  Real g_dd[3][3] = {{1.0, 0.0, 0.0}, {0.0, 1.0, 0.0}, {0.0, 0.0, 1.0}};
  Real v_coord[3] = {0.0, 0.0, 0.0};
  Real alp_bg = 1.0;
  Real mass = 0.0;
  Real r_in = 1.0;
  Real r_out = 3.0;
  Real r_soft = 0.05;

  KOKKOS_INLINE_FUNCTION
  void EvalSingular(const Real x[3], Real hs[NRM_NVAR]) const {
    for (int n = 0; n < NRM_NVAR; ++n) { hs[n] = 0.0; }
    if (!active || !(mass > 0.0)) return;
    const Real dx[3] = {x[0] - z[0], x[1] - z[1], x[2] - z[2]};
    Real s2 = 0.0;
    for (int i = 0; i < 3; ++i) {
      for (int j = 0; j < 3; ++j) {
        s2 += M_dd[i][j] * dx[i] * dx[j];
      }
    }
    const Real s_raw = sqrt(fmax(s2, 0.0));
    if (s_raw >= r_out) return;
    Real chi, dchi, d2chi;
    WindowC4(s_raw, r_in, r_out, chi, dchi, d2chi);
    if (chi <= 0.0) return;

    const Real s_eff = sqrt(fmax(s2, 0.0) + r_soft * r_soft);
    const Real fac = chi * mass / s_eff;
    // Leading boosted Detweiler-Whiting / isotropic 1/s singular self-field:
    //   delta_alpha^S = -alpha_bg * m_p / s
    //   delta_beta^{i,S} = -2 (m_p / s) v^i
    //   delta_gamma_{ij}^S = 2 (m_p / s) (gamma_{ij} + 2 u_i u_j)
    hs[NRM_ALP] = -alp_bg * fac;
    hs[NRM_BX]  = -2.0 * fac * v_coord[0];
    hs[NRM_BY]  = -2.0 * fac * v_coord[1];
    hs[NRM_BZ]  = -2.0 * fac * v_coord[2];
    hs[NRM_GXX] =  2.0 * fac * (g_dd[0][0] + 2.0 * u[0] * u[0]);
    hs[NRM_GXY] =  2.0 * fac * (g_dd[0][1] + 2.0 * u[0] * u[1]);
    hs[NRM_GXZ] =  2.0 * fac * (g_dd[0][2] + 2.0 * u[0] * u[2]);
    hs[NRM_GYY] =  2.0 * fac * (g_dd[1][1] + 2.0 * u[1] * u[1]);
    hs[NRM_GYZ] =  2.0 * fac * (g_dd[1][2] + 2.0 * u[1] * u[2]);
    hs[NRM_GZZ] =  2.0 * fac * (g_dd[2][2] + 2.0 * u[2] * u[2]);
  }
};

//----------------------------------------------------------------------------------------
//! \struct EmvMeshMetric
//! \brief 3+1 ADM metric functor supporting linear, cubic Hermite, sharpened cubic
//! B-spline, C^2 quintic Hermite, and exact variational adjoint B-spline ITD (TSC p=2,
//! PCS p=3) spatial interpolation, 2-level linear or 3-level quadratic time coupling,
//! and optional C^4 EMRI puncture self-field subtraction.

struct EmvMeshMetric {
  DvceArray5D<Real> m_prev, m0, m1;
  int m = 0;
  Real xmin[3] = {0.0, 0.0, 0.0};
  Real idx[3]  = {1.0, 1.0, 1.0};
  int ist[3]   = {0, 0, 0};
  int ncell[3] = {1, 1, 1};
  bool is_static = true;
  bool has_prev = false;
  Real dt_ratio = 1.0;
  EmvInterp interp = EmvInterp::quintic;
  EmriPunctureData punc;

  KOKKOS_INLINE_FUNCTION
  bool IsStatic() const { return is_static; }

  KOKKOS_INLINE_FUNCTION
  Real NodeVal(const DvceArray5D<Real> &a, const int n,
               const int k, const int j, const int i) const {
    Real val = a(m, n, k, j, i);
    if (punc.active) {
      const Real xn[3] = {
        xmin[0] + (static_cast<Real>(i - ist[0]) + 0.5) / idx[0],
        xmin[1] + (static_cast<Real>(j - ist[1]) + 0.5) / idx[1],
        xmin[2] + (static_cast<Real>(k - ist[2]) + 0.5) / idx[2]
      };
      Real hs[NRM_NVAR];
      punc.EvalSingular(xn, hs);
      val -= hs[n];
    }
    return val;
  }

  NRPIC_DEV_NOINLINE KOKKOS_FUNCTION
  void Gather(const DvceArray5D<Real> &a, const Real x[3], AdmPoint &p) const {
    int ib[3];
    Real v[NRM_NVAR], dv[3][NRM_NVAR];

    if (interp == EmvInterp::quintic && ncell[0] >= 6 && ncell[1] >= 6 && ncell[2] >= 6) {
      Real w[3][6], dw[3][6];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 2) ? 2 : i0;
        i0 = (i0 > ncell[d] - 4) ? (ncell[d] - 4) : i0;
        ib[d] = i0;
        QuinticHermiteWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw[d]);
        for (int n = 0; n < 6; ++n) { dw[d][n] *= idx[d]; }
      }
      for (int n = 0; n < NRM_NVAR; ++n) {
        Real vz = 0.0, dvxz = 0.0, dvyz = 0.0, dvzz = 0.0;
        for (int c = 0; c < 6; ++c) {
          const int k = ib[2] + c - 2;
          Real vy = 0.0, dvxy = 0.0, dvyy = 0.0;
          for (int b = 0; b < 6; ++b) {
            const int j = ib[1] + b - 2;
            Real vx = 0.0, dvxx = 0.0;
            for (int aa = 0; aa < 6; ++aa) {
              const Real val = NodeVal(a, n, k, j, ib[0] + aa - 2);
              vx   += w[0][aa]*val;
              dvxx += dw[0][aa]*val;
            }
            vy   += w[1][b]*vx;
            dvxy += w[1][b]*dvxx;
            dvyy += dw[1][b]*vx;
          }
          vz   += w[2][c]*vy;
          dvxz += w[2][c]*dvxy;
          dvyz += w[2][c]*dvyy;
          dvzz += dw[2][c]*vy;
        }
        v[n] = vz;
        dv[0][n] = dvxz; dv[1][n] = dvyz; dv[2][n] = dvzz;
      }
    } else if (interp == EmvInterp::bspline_itd_tsc &&
               ncell[0] >= 3 && ncell[1] >= 3 && ncell[2] >= 3) {
      // Exact C^1 quadratic B-spline ITD (variational adjoint to CloudWeights nb=3)
      Real w[3][3], dw[3][3];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi + 0.5));
        i0 = (i0 < 1) ? 1 : i0;
        i0 = (i0 > ncell[d] - 2) ? (ncell[d] - 2) : i0;
        ib[d] = i0;
        QuadraticBSplineWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw[d]);
        for (int n = 0; n < 3; ++n) { dw[d][n] *= idx[d]; }
      }
      for (int n = 0; n < NRM_NVAR; ++n) {
        Real vz = 0.0, dvxz = 0.0, dvyz = 0.0, dvzz = 0.0;
        for (int c = 0; c < 3; ++c) {
          const int k = ib[2] + c - 1;
          Real vy = 0.0, dvxy = 0.0, dvyy = 0.0;
          for (int b = 0; b < 3; ++b) {
            const int j = ib[1] + b - 1;
            Real vx = 0.0, dvxx = 0.0;
            for (int aa = 0; aa < 3; ++aa) {
              const Real val = NodeVal(a, n, k, j, ib[0] + aa - 1);
              vx   += w[0][aa]*val;
              dvxx += dw[0][aa]*val;
            }
            vy   += w[1][b]*vx;
            dvxy += w[1][b]*dvxx;
            dvyy += dw[1][b]*vx;
          }
          vz   += w[2][c]*vy;
          dvxz += w[2][c]*dvxy;
          dvyz += w[2][c]*dvyy;
          dvzz += dw[2][c]*vy;
        }
        v[n] = vz;
        dv[0][n] = dvxz; dv[1][n] = dvyz; dv[2][n] = dvzz;
      }
    } else if (interp == EmvInterp::linear) {
      Real w[3][2], dw[3][2];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 0) ? 0 : i0;
        i0 = (i0 > ncell[d] - 2) ? (ncell[d] - 2) : i0;
        ib[d] = i0;
        LinearWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw[d]);
        for (int n = 0; n < 2; ++n) { dw[d][n] *= idx[d]; }
      }
      for (int n = 0; n < NRM_NVAR; ++n) {
        Real vz = 0.0, dvxz = 0.0, dvyz = 0.0, dvzz = 0.0;
        for (int c = 0; c < 2; ++c) {
          const int k = ib[2] + c;
          Real vy = 0.0, dvxy = 0.0, dvyy = 0.0;
          for (int b = 0; b < 2; ++b) {
            const int j = ib[1] + b;
            Real vx = 0.0, dvxx = 0.0;
            for (int aa = 0; aa < 2; ++aa) {
              const Real val = NodeVal(a, n, k, j, ib[0] + aa);
              vx   += w[0][aa]*val;
              dvxx += dw[0][aa]*val;
            }
            vy   += w[1][b]*vx;
            dvxy += w[1][b]*dvxx;
            dvyy += dw[1][b]*vx;
          }
          vz   += w[2][c]*vy;
          dvxz += w[2][c]*dvxy;
          dvyz += w[2][c]*dvyy;
          dvzz += dw[2][c]*vy;
        }
        v[n] = vz;
        dv[0][n] = dvxz; dv[1][n] = dvyz; dv[2][n] = dvzz;
      }
    } else {
      Real w[3][4], dw[3][4];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 1) ? 1 : i0;
        i0 = (i0 > ncell[d] - 3) ? (ncell[d] - 3) : i0;
        ib[d] = i0;
        if (interp == EmvInterp::bspline || interp == EmvInterp::bspline_itd_pcs) {
          BSplineWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw[d]);
        } else {
          HermiteWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw[d]);
        }
        for (int n = 0; n < 4; ++n) { dw[d][n] *= idx[d]; }
      }
      for (int n = 0; n < NRM_NVAR; ++n) {
        Real vz = 0.0, dvxz = 0.0, dvyz = 0.0, dvzz = 0.0;
        for (int c = 0; c < 4; ++c) {
          const int k = ib[2] + c - 1;
          Real vy = 0.0, dvxy = 0.0, dvyy = 0.0;
          for (int b = 0; b < 4; ++b) {
            const int j = ib[1] + b - 1;
            Real vx = 0.0, dvxx = 0.0;
            for (int aa = 0; aa < 4; ++aa) {
              const Real val = NodeVal(a, n, k, j, ib[0] + aa - 1);
              vx   += w[0][aa]*val;
              dvxx += dw[0][aa]*val;
            }
            vy   += w[1][b]*vx;
            dvxy += w[1][b]*dvxx;
            dvyy += dw[1][b]*vx;
          }
          vz   += w[2][c]*vy;
          dvxz += w[2][c]*dvxy;
          dvyz += w[2][c]*dvyy;
          dvzz += dw[2][c]*vy;
        }
        v[n] = vz;
        dv[0][n] = dvxz; dv[1][n] = dvyz; dv[2][n] = dvzz;
      }
    }

    p.alp     = v[NRM_ALP];
    p.beta[0] = v[NRM_BX];  p.beta[1] = v[NRM_BY];  p.beta[2] = v[NRM_BZ];
    p.g[0][0] = v[NRM_GXX]; p.g[0][1] = v[NRM_GXY]; p.g[0][2] = v[NRM_GXZ];
    p.g[1][1] = v[NRM_GYY]; p.g[1][2] = v[NRM_GYZ]; p.g[2][2] = v[NRM_GZZ];
    p.g[1][0] = p.g[0][1];  p.g[2][0] = p.g[0][2];  p.g[2][1] = p.g[1][2];
    for (int d = 0; d < 3; ++d) {
      p.dalp[d]     = dv[d][NRM_ALP];
      p.dbeta[d][0] = dv[d][NRM_BX];
      p.dbeta[d][1] = dv[d][NRM_BY];
      p.dbeta[d][2] = dv[d][NRM_BZ];
      p.dg[d][0][0] = dv[d][NRM_GXX]; p.dg[d][0][1] = dv[d][NRM_GXY];
      p.dg[d][0][2] = dv[d][NRM_GXZ]; p.dg[d][1][1] = dv[d][NRM_GYY];
      p.dg[d][1][2] = dv[d][NRM_GYZ]; p.dg[d][2][2] = dv[d][NRM_GZZ];
      p.dg[d][1][0] = p.dg[d][0][1];  p.dg[d][2][0] = p.dg[d][0][2];
      p.dg[d][2][1] = p.dg[d][1][2];
    }
  }

  NRPIC_DEV_NOINLINE KOKKOS_FUNCTION
  void EvalAt(const Real tau, const Real x[3], AdmPoint &p) const {
    if (is_static || tau >= 1.0) {
      Gather(m1, x, p);
    } else if (tau <= 0.0) {
      Gather(m0, x, p);
    } else if (has_prev) {
      AdmPoint pm1, p0, p1;
      Gather(m_prev, x, pm1);
      Gather(m0, x, p0);
      Gather(m1, x, p1);
      BlendAdmQuadratic(pm1, p0, p1, tau, dt_ratio, p);
    } else {
      AdmPoint p0, p1;
      Gather(m0, x, p0);
      Gather(m1, x, p1);
      BlendAdm(p0, p1, tau, p);
    }
  }

  NRPIC_DEV_NOINLINE KOKKOS_FUNCTION
  void EvalDtGamma(const Real tau, const Real x[3], const Real dt_step,
                   Real dtg[3][3]) const {
    if (is_static || !(fabs(dt_step) > 1.0e-300)) {
      for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) { dtg[i][j] = 0.0; }
      }
      return;
    }
    const Real inv_dt = 1.0 / dt_step;
    if (has_prev) {
      AdmPoint pm1, p0, p1;
      Gather(m_prev, x, pm1);
      Gather(m0, x, p0);
      Gather(m1, x, p1);
      Real dm1, d0, d1;
      QuadraticTimeDerivWeights(tau, dt_ratio, dm1, d0, d1);
      for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) {
          dtg[i][j] = (dm1*pm1.g[i][j] + d0*p0.g[i][j] + d1*p1.g[i][j]) * inv_dt;
        }
      }
    } else {
      AdmPoint p0, p1;
      Gather(m0, x, p0);
      Gather(m1, x, p1);
      for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) {
          dtg[i][j] = (p1.g[i][j] - p0.g[i][j]) * inv_dt;
        }
      }
    }
  }
};

//----------------------------------------------------------------------------------------
//! \struct EmvAnalyticMetricAdapter
//! \brief Wraps any static analytic metric functor (KerrSchildCart, KerrSchildSph,
//! BoyerLindquist, LatticeMetric) to satisfy the EvalAt(tau, x, AdmPoint&) interface.

template <class BaseMetricT>
struct EmvAnalyticMetricAdapter {
  BaseMetricT base;

  KOKKOS_INLINE_FUNCTION
  bool IsStatic() const { return base.IsStatic(); }

  KOKKOS_INLINE_FUNCTION
  void EvalAt(const Real, const Real x[3], AdmPoint &p) const {
    base(0, x, p);
  }

  KOKKOS_INLINE_FUNCTION
  void EvalDtGamma(const Real, const Real[3], const Real, Real dtg[3][3]) const {
    for (int i = 0; i < 3; ++i) {
      for (int j = 0; j < 3; ++j) { dtg[i][j] = 0.0; }
    }
  }
};

//----------------------------------------------------------------------------------------
//! \struct EmvMeshField
//! \brief Interpolates densitized electromagnetic fields (calE^i, calB^i) from two or
//! three time levels (e_prev, e0, e1) on a MeshBlock using linear, cubic Hermite,
//! sharpened cubic B-spline, C^2 quintic Hermite, or variational adjoint B-spline ITD
//! (TSC p=2, PCS p=3) reconstruction, plus optional face-centered DEC field gathering.

struct EmvMeshField {
  DvceArray5D<Real> e_prev, e0, e1;
  DvceArray4D<Real> ef0_x1f, ef0_x2f, ef0_x3f;
  DvceArray4D<Real> ef1_x1f, ef1_x2f, ef1_x3f;
  DvceArray4D<Real> bf0_x1f, bf0_x2f, bf0_x3f;
  DvceArray4D<Real> bf1_x1f, bf1_x2f, bf1_x3f;
  int m = 0;
  Real xmin[3] = {0.0, 0.0, 0.0};
  Real idx[3]  = {1.0, 1.0, 1.0};
  int ist[3]   = {0, 0, 0};
  int ncell[3] = {1, 1, 1};
  int var_idx[6] = {0, 1, 2, 3, 4, 5};  // slot indices of Ex, Ey, Ez, Bx, By, Bz
  bool active = false;
  bool is_static = true;
  bool has_prev = false;
  bool dec_staggered = false;
  Real dt_ratio = 1.0;
  EmvInterp interp = EmvInterp::quintic;

  NRPIC_DEV_NOINLINE KOKKOS_FUNCTION
  Real GatherFace1(const DvceArray4D<Real> &farr, const int dir, const Real x[3]) const {
    // Face-centered component dir lies at face coord xi_f = (x[dir]-xmin[dir])*idx[dir]
    // and cell-center coords xi_c = (x[t]-xmin[t])*idx[t] - 0.5 along transverse axes.
    int ib[3];
    Real w[3][4], dw_unused[4];
    const int npts = (interp == EmvInterp::linear) ? 2
                   : ((interp == EmvInterp::bspline_itd_tsc) ? 3 : 4);
    for (int d = 0; d < 3; ++d) {
      const Real xi = (x[d] - xmin[d])*idx[d] - ((d == dir) ? 0.0 : 0.5);
      const int nmax = ncell[d] + ((d == dir) ? 1 : 0);
      if (npts == 2) {
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 0) ? 0 : ((i0 > nmax - 2) ? (nmax - 2) : i0);
        ib[d] = i0;
        LinearWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
      } else if (npts == 3) {
        int i0 = ist[d] + static_cast<int>(floor(xi + 0.5));
        i0 = (i0 < 1) ? 1 : ((i0 > nmax - 2) ? (nmax - 2) : i0);
        ib[d] = i0 - 1;
        QuadraticBSplineWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
      } else {
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 1) ? 1 : ((i0 > nmax - 3) ? (nmax - 3) : i0);
        ib[d] = i0 - 1;
        if (interp == EmvInterp::bspline || interp == EmvInterp::bspline_itd_pcs) {
          BSplineWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
        } else {
          HermiteWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
        }
      }
    }
    Real vz = 0.0;
    for (int c = 0; c < npts; ++c) {
      const int k = ib[2] + c;
      Real vy = 0.0;
      for (int b = 0; b < npts; ++b) {
        const int j = ib[1] + b;
        Real vx = 0.0;
        for (int aa = 0; aa < npts; ++aa) {
          vx += w[0][aa] * farr(m, k, j, ib[0] + aa);
        }
        vy += w[1][b] * vx;
      }
      vz += w[2][c] * vy;
    }
    return vz;
  }

  KOKKOS_INLINE_FUNCTION
  void GatherFaces(const int level, const Real x[3], EmPoint &ep) const {
    if (level == 0) {
      ep.E[0] = GatherFace1(ef0_x1f, 0, x);
      ep.E[1] = GatherFace1(ef0_x2f, 1, x);
      ep.E[2] = GatherFace1(ef0_x3f, 2, x);
      ep.B[0] = GatherFace1(bf0_x1f, 0, x);
      ep.B[1] = GatherFace1(bf0_x2f, 1, x);
      ep.B[2] = GatherFace1(bf0_x3f, 2, x);
    } else {
      ep.E[0] = GatherFace1(ef1_x1f, 0, x);
      ep.E[1] = GatherFace1(ef1_x2f, 1, x);
      ep.E[2] = GatherFace1(ef1_x3f, 2, x);
      ep.B[0] = GatherFace1(bf1_x1f, 0, x);
      ep.B[1] = GatherFace1(bf1_x2f, 1, x);
      ep.B[2] = GatherFace1(bf1_x3f, 2, x);
    }
  }

  NRPIC_DEV_NOINLINE KOKKOS_FUNCTION
  void Gather(const DvceArray5D<Real> &a, const Real x[3], EmPoint &ep) const {
    int ib[3];
    Real v[6];

    if (interp == EmvInterp::quintic && ncell[0] >= 6 && ncell[1] >= 6 && ncell[2] >= 6) {
      Real w[3][6], dw_unused[6];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 2) ? 2 : i0;
        i0 = (i0 > ncell[d] - 4) ? (ncell[d] - 4) : i0;
        ib[d] = i0;
        QuinticHermiteWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
      }
      for (int q = 0; q < 6; ++q) {
        const int nv = var_idx[q];
        Real vz = 0.0;
        for (int c = 0; c < 6; ++c) {
          const int k = ib[2] + c - 2;
          Real vy = 0.0;
          for (int b = 0; b < 6; ++b) {
            const int j = ib[1] + b - 2;
            Real vx = 0.0;
            for (int aa = 0; aa < 6; ++aa) {
              vx += w[0][aa]*a(m, nv, k, j, ib[0] + aa - 2);
            }
            vy += w[1][b]*vx;
          }
          vz += w[2][c]*vy;
        }
        v[q] = vz;
      }
    } else if (interp == EmvInterp::bspline_itd_tsc &&
               ncell[0] >= 3 && ncell[1] >= 3 && ncell[2] >= 3) {
      Real w[3][3], dw_unused[3];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi + 0.5));
        i0 = (i0 < 1) ? 1 : i0;
        i0 = (i0 > ncell[d] - 2) ? (ncell[d] - 2) : i0;
        ib[d] = i0;
        QuadraticBSplineWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
      }
      for (int q = 0; q < 6; ++q) {
        const int nv = var_idx[q];
        Real vz = 0.0;
        for (int c = 0; c < 3; ++c) {
          const int k = ib[2] + c - 1;
          Real vy = 0.0;
          for (int b = 0; b < 3; ++b) {
            const int j = ib[1] + b - 1;
            Real vx = 0.0;
            for (int aa = 0; aa < 3; ++aa) {
              vx += w[0][aa]*a(m, nv, k, j, ib[0] + aa - 1);
            }
            vy += w[1][b]*vx;
          }
          vz += w[2][c]*vy;
        }
        v[q] = vz;
      }
    } else if (interp == EmvInterp::linear) {
      Real w[3][2], dw_unused[2];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 0) ? 0 : i0;
        i0 = (i0 > ncell[d] - 2) ? (ncell[d] - 2) : i0;
        ib[d] = i0;
        LinearWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
      }
      for (int q = 0; q < 6; ++q) {
        const int nv = var_idx[q];
        Real vz = 0.0;
        for (int c = 0; c < 2; ++c) {
          const int k = ib[2] + c;
          Real vy = 0.0;
          for (int b = 0; b < 2; ++b) {
            const int j = ib[1] + b;
            Real vx = 0.0;
            for (int aa = 0; aa < 2; ++aa) {
              vx += w[0][aa]*a(m, nv, k, j, ib[0] + aa);
            }
            vy += w[1][b]*vx;
          }
          vz += w[2][c]*vy;
        }
        v[q] = vz;
      }
    } else {
      Real w[3][4], dw_unused[4];
      for (int d = 0; d < 3; ++d) {
        const Real xi = (x[d] - xmin[d])*idx[d] - 0.5;
        int i0 = ist[d] + static_cast<int>(floor(xi));
        i0 = (i0 < 1) ? 1 : i0;
        i0 = (i0 > ncell[d] - 3) ? (ncell[d] - 3) : i0;
        ib[d] = i0;
        if (interp == EmvInterp::bspline || interp == EmvInterp::bspline_itd_pcs) {
          BSplineWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
        } else {
          HermiteWeights(xi - static_cast<Real>(i0 - ist[d]), w[d], dw_unused);
        }
      }
      for (int q = 0; q < 6; ++q) {
        const int nv = var_idx[q];
        Real vz = 0.0;
        for (int c = 0; c < 4; ++c) {
          const int k = ib[2] + c - 1;
          Real vy = 0.0;
          for (int b = 0; b < 4; ++b) {
            const int j = ib[1] + b - 1;
            Real vx = 0.0;
            for (int aa = 0; aa < 4; ++aa) {
              vx += w[0][aa]*a(m, nv, k, j, ib[0] + aa - 1);
            }
            vy += w[1][b]*vx;
          }
          vz += w[2][c]*vy;
        }
        v[q] = vz;
      }
    }

    ep.E[0] = v[0]; ep.E[1] = v[1]; ep.E[2] = v[2];
    ep.B[0] = v[3]; ep.B[1] = v[4]; ep.B[2] = v[5];
  }

  NRPIC_DEV_NOINLINE KOKKOS_FUNCTION
  void EvalAt(const Real tau, const Real x[3], EmPoint &ep) const {
    if (!active) {
      ep.E[0] = 0.0; ep.E[1] = 0.0; ep.E[2] = 0.0;
      ep.B[0] = 0.0; ep.B[1] = 0.0; ep.B[2] = 0.0;
      return;
    }
    if (dec_staggered) {
      if (is_static || tau >= 1.0) {
        GatherFaces(1, x, ep);
      } else if (tau <= 0.0) {
        GatherFaces(0, x, ep);
      } else {
        EmPoint p0, p1;
        GatherFaces(0, x, p0);
        GatherFaces(1, x, p1);
        BlendEm(p0, p1, tau, ep);
      }
      return;
    }
    if (is_static || tau >= 1.0) {
      Gather(e1, x, ep);
    } else if (tau <= 0.0) {
      Gather(e0, x, ep);
    } else if (has_prev) {
      EmPoint pm1, p0, p1;
      Gather(e_prev, x, pm1);
      Gather(e0, x, p0);
      Gather(e1, x, p1);
      BlendEmQuadratic(pm1, p0, p1, tau, dt_ratio, ep);
    } else {
      EmPoint p0, p1;
      Gather(e0, x, p0);
      Gather(e1, x, p1);
      BlendEm(p0, p1, tau, ep);
    }
  }
};

//----------------------------------------------------------------------------------------
//! \struct EmvZeroField
//! \brief Zero EM field functor for neutral / analytic-metric tests without Maxwell.

struct EmvZeroField {
  static constexpr bool active = false;
  KOKKOS_INLINE_FUNCTION
  void EvalAt(const Real, const Real[3], EmPoint &ep) const {
    ep.E[0] = 0.0; ep.E[1] = 0.0; ep.E[2] = 0.0;
    ep.B[0] = 0.0; ep.B[1] = 0.0; ep.B[2] = 0.0;
  }
};

//----------------------------------------------------------------------------------------
//! \struct EmvMpBackground
//! \brief Optional Well-Balanced Majumdar-Papapetrou extremal equilibrium background.
//! In equilibrium mode, subtracts the exact continuum-zero static MP discretization
//! residual (f_grav_eq + s_mp * frakE_eq) evaluated at the initial equilibrium slice,
//! preserving arbitrary 3D isotropic or horizon-penetrating RN extremal equilibria to
//! machine precision while leaving dynamical perturbations and detuned |q/m| != 1 exact.

struct EmvMpBackground {
  bool active = false;
  EmvMpMode mode = EmvMpMode::equilibrium;
  Real sign_override = 0.0;
  Real center[3] = {0.0, 0.0, 0.0};
  EmvMeshMetric met_eq;
  EmvMeshField em_eq;
};

struct EmvMpNone {
  static constexpr bool active = false;
};

//----------------------------------------------------------------------------------------
//! \fn EmvApplyMpCorrection
//! \brief Applies Well-Balanced Majumdar-Papapetrou force splitting (no-op for EmvMpNone).

KOKKOS_INLINE_FUNCTION
void EmvApplyMpCorrection(const EmvMpNone &, const AdmPoint &, const Real[3],
                          const Real[3], const Real, const Real, Real[3]) {}

KOKKOS_INLINE_FUNCTION
void EmvApplyMpCorrection(const EmvMpBackground &mpbg, const AdmPoint &ap,
                          const Real x[3], const Real E_d[3], const Real eps,
                          const Real qm, Real du_dt[3]) {
  if (!mpbg.active || eps < 0.5) return;

  if (mpbg.mode == EmvMpMode::equilibrium || mpbg.mode == EmvMpMode::gpg_extremal) {
    AdmPoint ape;
    EmPoint eme;
    mpbg.met_eq.EvalAt(1.0, x, ape);
    mpbg.em_eq.EvalAt(1.0, x, eme);

    Real gie[3][3];
    const Real dete = Inv3Sym(ape.g, gie);
    if (!(dete > 1.0e-300)) return;
    const Real isge = 1.0 / sqrt(dete);
    Real Eeq_d[3];
    for (int i = 0; i < 3; ++i) {
      Eeq_d[i] = (ape.g[i][0]*eme.E[0] + ape.g[i][1]*eme.E[1]
                  + ape.g[i][2]*eme.E[2])*isge;
    }

    Real beta2 = 0.0;
    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        beta2 += ape.g[a][b]*ape.beta[a]*ape.beta[b];
      }
    }

    Real fg_eq[3], fE_eq[3];
    Real taper = 1.0;
    if (beta2 < 1.0e-28) {
      // Zero-shift isotropic MP equilibrium: 100% 1/alpha-free down to alpha -> 0
      for (int i = 0; i < 3; ++i) {
        fg_eq[i] = -ape.dalp[i];
        fE_eq[i] = ape.alp*Eeq_d[i];
      }
    } else {
      // Horizon-penetrating shifted stationary RN / GPG equilibrium:
      // Smooth C^2 taper across f_stat = alpha^2 - beta^2 -> 0 so particles cross r_+
      // smoothly even as |Q|/M -> 0.9999 without discontinuous force steps.
      const Real f_stat = ape.alp*ape.alp - beta2;
      if (f_stat <= 1.0e-10) return;
      const Real t_raw = (f_stat - 1.0e-10) / 1.0e-4;
      const Real t_c = (t_raw <= 0.0) ? 0.0 : ((t_raw >= 1.0) ? 1.0 : t_raw);
      taper = t_c*t_c*t_c*(10.0 + t_c*(-15.0 + 6.0*t_c));
      const Real inv_sqrt_f = 1.0 / sqrt(f_stat);
      const Real W_eq = ape.alp * inv_sqrt_f;
      const Real iW_eq = 1.0 / fmax(W_eq, 1.0e-300);
      Real uup_eq[3] = {
        ape.beta[0]*inv_sqrt_f, ape.beta[1]*inv_sqrt_f, ape.beta[2]*inv_sqrt_f
      };
      Real u_eq[3];
      for (int i = 0; i < 3; ++i) {
        u_eq[i] = ape.g[i][0]*uup_eq[0] + ape.g[i][1]*uup_eq[1] + ape.g[i][2]*uup_eq[2];
      }
      const Real bxB[3] = {
        ape.beta[1]*eme.B[2] - ape.beta[2]*eme.B[1],
        ape.beta[2]*eme.B[0] - ape.beta[0]*eme.B[2],
        ape.beta[0]*eme.B[1] - ape.beta[1]*eme.B[0]
      };
      for (int i = 0; i < 3; ++i) {
        Real geo = 0.0;
        for (int l = 0; l < 3; ++l) {
          for (int m = 0; m < 3; ++m) {
            geo += uup_eq[l]*uup_eq[m]*ape.dg[i][l][m];
          }
        }
        Real fg = -W_eq*ape.dalp[i] + 0.5*ape.alp*geo*iW_eq;
        for (int j = 0; j < 3; ++j) {
          fg += u_eq[j]*ape.dbeta[i][j];
        }
        fg_eq[i] = fg;
        fE_eq[i] = ape.alp*Eeq_d[i] + bxB[i];
      }
    }

    Real smp = mpbg.sign_override;
    if (smp == 0.0) {
      const Real dot = fg_eq[0]*fE_eq[0] + fg_eq[1]*fE_eq[1] + fg_eq[2]*fE_eq[2];
      smp = (dot <= 0.0) ? 1.0 : -1.0;
    }
    for (int i = 0; i < 3; ++i) {
      du_dt[i] -= taper * (fg_eq[i] + smp*fE_eq[i]);
    }
  } else if (mpbg.mode == EmvMpMode::tetrad_mp) {
    // Dynamical 3D conformal Majumdar-Papapetrou well-balanced splitting:
    // Uses exact conformal relation alpha_MP = chi^{1/2} = (det gamma)^{-1/6} ->
    //   d_i ln(alpha_MP) = -(1/6) gamma^{ab} d_i gamma_{ab}
    // to pair (-d_i alpha + s_mp alpha E_i) against the exact conformal throat defect
    // without requiring a static background table or spherical symmetry.
    Real gi[3][3];
    const Real det = Inv3Sym(ap.g, gi);
    if (!(det > 1.0e-300)) return;
    Real smp = mpbg.sign_override;
    if (smp == 0.0) {
      const Real dot = ap.dalp[0]*E_d[0] + ap.dalp[1]*E_d[1] + ap.dalp[2]*E_d[2];
      smp = (dot >= 0.0) ? 1.0 : -1.0;
    }
    // For exact isotropic MP (alpha = psi^-2, gamma_ij = psi^4 delta_ij, E_i = s_mp d_i ln alpha):
    //   d_i alpha + (alpha/6) gamma^{ab} d_i gamma_{ab} == 0 identically!
    // Replace naive (-d_i alpha + qm alpha E_i) with
    //   (qm - smp)*alpha*E_i + (smp*alpha*E_i + (alpha/6)*tr(g^{-1} d_i g)) - (d_i alpha + (alpha/6)*tr(g^{-1} d_i g))
    // which preserves the exact continuum sum identically while isolating the MP defect!
    for (int i = 0; i < 3; ++i) {
      Real tr_dg = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          tr_dg += gi[a][b] * ap.dg[i][a][b];
        }
      }
      const Real dalp_conf = -(ap.alp / 6.0) * tr_dg;
      const Real naive_i = -ap.dalp[i] + qm * ap.alp * E_d[i];
      const Real wb_i = (qm - smp) * ap.alp * E_d[i]
                      + (smp * ap.alp * E_d[i] - dalp_conf)
                      - (ap.dalp[i] - dalp_conf);
      du_dt[i] += (wb_i - naive_i);
    }
  } else {
    // Local algebraic spherical Bonnor-Majumdar-Papapetrou splitting (polar slices):
    // replaces radial (-d_r alpha + q_m alpha E_r) by
    //   alpha * [ (q_m - s_mp) E_r - (a^2 / (2 r)) * (1 - (1/a + s_mp r E_r / a)^2) ]
    const Real dx[3] = {
      x[0] - mpbg.center[0], x[1] - mpbg.center[1], x[2] - mpbg.center[2]
    };
    const Real r = sqrt(dx[0]*dx[0] + dx[1]*dx[1] + dx[2]*dx[2]);
    if (r < 1.0e-12) return;
    const Real n[3] = {dx[0]/r, dx[1]/r, dx[2]/r};
    Real grr = 0.0;
    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        grr += ap.g[a][b]*n[a]*n[b];
      }
    }
    if (!(grr > 0.0)) return;
    const Real a_rad = sqrt(grr);
    const Real da_r = ap.dalp[0]*n[0] + ap.dalp[1]*n[1] + ap.dalp[2]*n[2];
    const Real E_r  = E_d[0]*n[0] + E_d[1]*n[1] + E_d[2]*n[2];
    Real smp = mpbg.sign_override;
    if (smp == 0.0) {
      smp = (da_r*E_r >= 0.0) ? 1.0 : -1.0;
    }
    const Real naive_r = -da_r + qm*ap.alp*E_r;
    const Real qenc_over_r = smp*r*E_r/a_rad;
    const Real term = 1.0/a_rad + qenc_over_r;
    const Real mp_defect = 1.0 - term*term;
    const Real wb_r = ap.alp*((qm - smp)*E_r - (0.5*grr/r)*mp_defect);
    const Real delta_r = wb_r - naive_r;
    for (int i = 0; i < 3; ++i) {
      du_dt[i] += delta_r*n[i];
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn EmvEvalRHS
//! \brief Evaluates 1/alpha-free canonical Darboux (x^i, u_i) equations of motion:
//!   dx^i/dt = alpha * gamma^{ij} u_j / W - beta^i,
//!   du_i/dt = -W d_i alpha + u_j d_i beta^j + (alpha / (2 W)) u^l u^m d_i gamma_{lm}
//!             + (q/m) * (frakE_i + eps_{ijk} xdot^j B^k),
//! using the exact cancellation
//!   frakE_i + eps_{ijk} xdot^j B^k = alpha * (E_i + eps_tilde_{ijk} (u^j / W) calB^k),
//! which is strictly free of 1/alpha divisions and immune to beta x B cancellation as
//! alpha -> 0.

template <class MetricT, class EmFieldT, class MpBgT>
KOKKOS_INLINE_FUNCTION
void EmvEvalRHS(const MetricT &met, const EmFieldT &emf, const MpBgT &mpbg,
                const Real tau, const Real x[3], const Real u[3],
                const Real eps, const Real qm,
                Real dx_dt[3], Real du_dt[3], Real &alp_out, Real &W_out,
                Real &omega_c_out) {
  AdmPoint ap;
  met.EvalAt(tau, x, ap);

  Real gi[3][3];
  const Real det = Inv3Sym(ap.g, gi);
  const Real sg = (det > 1.0e-300) ? sqrt(det) : 1.0e-150;
  const Real isg = 1.0 / sg;

  Real uup[3];
  const Real W = LorentzFactorEps(gi, u, eps, uup);
  const Real W_safe = (W > 1.0e-300) ? W : 1.0e-300;
  const Real iW = 1.0 / W_safe;

  // Eulerian 3-velocity v_kin^i = u^i / W and coordinate velocity xdot^i = alpha v^i - beta^i
  const Real vkin[3] = {uup[0]*iW, uup[1]*iW, uup[2]*iW};
  for (int i = 0; i < 3; ++i) {
    dx_dt[i] = ap.alp*vkin[i] - ap.beta[i];
  }

  // Geodesic force in canonical Darboux covector momentum u_i
  for (int i = 0; i < 3; ++i) {
    Real geo = 0.0;
    for (int l = 0; l < 3; ++l) {
      for (int m = 0; m < 3; ++m) {
        geo += uup[l]*uup[m]*ap.dg[i][l][m];
      }
    }
    Real fg = -W*ap.dalp[i] + 0.5*ap.alp*geo*iW;
    for (int j = 0; j < 3; ++j) {
      fg += u[j]*ap.dbeta[i][j];
    }
    du_dt[i] = fg;
  }

  omega_c_out = 0.0;
  if (qm != 0.0 || mpbg.active) {
    EmPoint em;
    emf.EvalAt(tau, x, em);

    // Reconstruct kinetic 3-fields E^i = calE^i / sqrt(gamma), E_i = gamma_{il} E^l
    const Real E_u[3] = {em.E[0]*isg, em.E[1]*isg, em.E[2]*isg};
    Real E_d[3];
    for (int i = 0; i < 3; ++i) {
      E_d[i] = ap.g[i][0]*E_u[0] + ap.g[i][1]*E_u[1] + ap.g[i][2]*E_u[2];
    }

    if (qm != 0.0) {
      const Real vxB[3] = {
        vkin[1]*em.B[2] - vkin[2]*em.B[1],
        vkin[2]*em.B[0] - vkin[0]*em.B[2],
        vkin[0]*em.B[1] - vkin[1]*em.B[0]
      };
      for (int i = 0; i < 3; ++i) {
        du_dt[i] += qm*ap.alp*(E_d[i] + vxB[i]);
      }

      Real B2 = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          B2 += ap.g[a][b]*em.B[a]*em.B[b];
        }
      }
      const Real Bmag = sqrt(fmax(B2, 0.0))*isg;
      omega_c_out = fabs(qm)*fabs(ap.alp)*Bmag*iW;
    }

    EmvApplyMpCorrection(mpbg, ap, x, E_d, eps, qm, du_dt);
  }

  alp_out = ap.alp;
  W_out   = W_safe;
}

//----------------------------------------------------------------------------------------
//! \fn PushMidpointEmv
//! \brief Symplectic 1-stage 2nd-order implicit midpoint (GL2) pusher in canonical
//! Darboux (x^i, u_i) coordinates with curved-space Lorentz force and automatic
//! symplectic subcycling for stiff cyclotron motion.
//! Returns max iterations used (negative if any substep failed to converge).

template <class MetricT, class EmFieldT, class MpBgT>
KOKKOS_INLINE_FUNCTION
int PushMidpointEmv(const MetricT &met, const EmFieldT &emf, const MpBgT &mpbg,
                    const Real dt, const Real tol, const int maxit,
                    const int max_subcycles, Real x[3], Real u[3],
                    const Real eps, const Real qm, Real &dtau) {
  Real kx0[3], ku0[3], alp0 = 1.0, W0 = 1.0, oc0 = 0.0;
  EmvEvalRHS(met, emf, mpbg, 0.0, x, u, eps, qm, kx0, ku0, alp0, W0, oc0);

  int nsub = 1;
  if (oc0*fabs(dt) > 0.5 && max_subcycles > 1) {
    nsub = static_cast<int>(ceil(oc0*fabs(dt)/0.5));
    if (nsub > max_subcycles) nsub = max_subcycles;
    if (nsub < 1) nsub = 1;
  }

  const Real h = dt / static_cast<Real>(nsub);
  const Real dtau_fac = 1.0 / static_cast<Real>(nsub);
  dtau = 0.0;
  int max_it_used = 0;
  bool all_conv = true;

  for (int sub = 0; sub < nsub; ++sub) {
    const Real t_mid = (static_cast<Real>(sub) + 0.5)*dtau_fac;
    const Real x0[3] = {x[0], x[1], x[2]};
    const Real u0[3] = {u[0], u[1], u[2]};

    Real kxm[3], kum[3], alpm = 1.0, Wm = 1.0, ocm = 0.0;
    if (sub == 0) {
      for (int i = 0; i < 3; ++i) { kxm[i] = kx0[i]; kum[i] = ku0[i]; }
    } else {
      EmvEvalRHS(met, emf, mpbg, static_cast<Real>(sub)*dtau_fac,
                 x0, u0, eps, qm, kxm, kum, alpm, Wm, ocm);
    }
    Real x1[3] = {x0[0] + h*kxm[0], x0[1] + h*kxm[1], x0[2] + h*kxm[2]};
    Real u1[3] = {u0[0] + h*kum[0], u0[1] + h*kum[1], u0[2] + h*kum[2]};

    int it = 0;
    bool conv = false;
    while (it < maxit) {
      ++it;
      const Real xb[3] = {0.5*(x0[0] + x1[0]), 0.5*(x0[1] + x1[1]), 0.5*(x0[2] + x1[2])};
      const Real ub[3] = {0.5*(u0[0] + u1[0]), 0.5*(u0[1] + u1[1]), 0.5*(u0[2] + u1[2])};
      EmvEvalRHS(met, emf, mpbg, t_mid, xb, ub, eps, qm, kxm, kum, alpm, Wm, ocm);

      Real err = 0.0;
      for (int i = 0; i < 3; ++i) {
        const Real xn = x0[i] + h*kxm[i];
        const Real un = u0[i] + h*kum[i];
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
      x[i] = x1[i];
      u[i] = u1[i];
    }
    dtau += h*alpm/Wm;
  }

  return all_conv ? max_it_used : -max_it_used;
}

//----------------------------------------------------------------------------------------
//! \fn PushGL4Emv
//! \brief Symplectic 2-stage 4th-order Gauss-Legendre (GL4) implicit Runge-Kutta pusher
//! in canonical Darboux (x^i, u_i) coordinates with curved-space Lorentz force and
//! automatic symplectic subcycling for stiff cyclotron motion.
//! Preserves canonical 2-form dx^i ^ dP_i and time-reversibility to machine precision.
//! Returns max iterations used (negative if any substep failed to converge).

template <class MetricT, class EmFieldT, class MpBgT>
KOKKOS_INLINE_FUNCTION
int PushGL4Emv(const MetricT &met, const EmFieldT &emf, const MpBgT &mpbg,
               const Real dt, const Real tol, const int maxit,
               const int max_subcycles, Real x[3], Real u[3],
               const Real eps, const Real qm, Real &dtau) {
  constexpr Real kSqrt3Over6 = 0.28867513459481288225457439025098;
  constexpr Real kC1  = 0.5  - kSqrt3Over6;
  constexpr Real kC2  = 0.5  + kSqrt3Over6;
  constexpr Real kA11 = 0.25;
  constexpr Real kA12 = 0.25 - kSqrt3Over6;
  constexpr Real kA21 = 0.25 + kSqrt3Over6;
  constexpr Real kA22 = 0.25;

  Real kx0[3], ku0[3], alp0 = 1.0, W0 = 1.0, oc0 = 0.0;
  EmvEvalRHS(met, emf, mpbg, 0.0, x, u, eps, qm, kx0, ku0, alp0, W0, oc0);

  int nsub = 1;
  if (oc0*fabs(dt) > 0.5 && max_subcycles > 1) {
    nsub = static_cast<int>(ceil(oc0*fabs(dt)/0.5));
    if (nsub > max_subcycles) nsub = max_subcycles;
    if (nsub < 1) nsub = 1;
  }

  const Real h = dt / static_cast<Real>(nsub);
  const Real inv_nsub = 1.0 / static_cast<Real>(nsub);
  dtau = 0.0;
  int max_it_used = 0;
  bool all_conv = true;

  for (int sub = 0; sub < nsub; ++sub) {
    const Real t_sub0 = static_cast<Real>(sub)*inv_nsub;
    const Real tau1 = t_sub0 + kC1*inv_nsub;
    const Real tau2 = t_sub0 + kC2*inv_nsub;
    const Real x0[3] = {x[0], x[1], x[2]};
    const Real u0[3] = {u[0], u[1], u[2]};

    Real k1x[3], k1u[3], k2x[3], k2u[3];
    Real alp1 = 1.0, W1 = 1.0, alp2 = 1.0, W2 = 1.0, oc_tmp = 0.0;

    if (sub > 0) {
      EmvEvalRHS(met, emf, mpbg, t_sub0, x0, u0, eps, qm, kx0, ku0, alp0, W0, oc0);
    }
    // Predictor for stages 1 and 2
    Real x1[3], u1[3], x2[3], u2[3];
    for (int i = 0; i < 3; ++i) {
      x1[i] = x0[i] + (kC1*h)*kx0[i];
      u1[i] = u0[i] + (kC1*h)*ku0[i];
      x2[i] = x0[i] + (kC2*h)*kx0[i];
      u2[i] = u0[i] + (kC2*h)*ku0[i];
    }
    EmvEvalRHS(met, emf, mpbg, tau1, x1, u1, eps, qm, k1x, k1u, alp1, W1, oc_tmp);
    EmvEvalRHS(met, emf, mpbg, tau2, x2, u2, eps, qm, k2x, k2u, alp2, W2, oc_tmp);

    int it = 0;
    bool conv = false;
    while (it < maxit) {
      ++it;
      for (int i = 0; i < 3; ++i) {
        x1[i] = x0[i] + h*(kA11*k1x[i] + kA12*k2x[i]);
        u1[i] = u0[i] + h*(kA11*k1u[i] + kA12*k2u[i]);
        x2[i] = x0[i] + h*(kA21*k1x[i] + kA22*k2x[i]);
        u2[i] = u0[i] + h*(kA21*k1u[i] + kA22*k2u[i]);
      }
      Real nk1x[3], nk1u[3], nk2x[3], nk2u[3];
      EmvEvalRHS(met, emf, mpbg, tau1, x1, u1, eps, qm, nk1x, nk1u, alp1, W1, oc_tmp);
      EmvEvalRHS(met, emf, mpbg, tau2, x2, u2, eps, qm, nk2x, nk2u, alp2, W2, oc_tmp);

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
      x[i] = x0[i] + 0.5*h*(k1x[i] + k2x[i]);
      u[i] = u0[i] + 0.5*h*(k1u[i] + k2u[i]);
    }
    dtau += 0.5*h*(alp1/W1 + alp2/W2);
  }

  return all_conv ? max_it_used : -max_it_used;
}

//----------------------------------------------------------------------------------------
//! \struct EsirkepovGeometry
//! \brief Mesh parameters needed by the cell-split ray-integral Esirkepov depositor.

struct EsirkepovGeometry {
  int is, js, ks, ie, je, ke;
  Real gmin[3];
  Real dmin[3];
  Real dlen[3];
  bool per[3];
};

//----------------------------------------------------------------------------------------
//! \fn EsirkepovAddChargeCIC
//! \brief Deposits a single particle's densitized charge q_p onto rho_view (active cells
//! of the owning leaf MeshBlocks) using exact CIC trilinear (Whitney 0-form) weights on
//! lattice level ldep with spacing h[3]. Matches the exact primal-vertex knot planes used
//! by EsirkepovRayDeposit so discrete continuity holds to machine precision.

template <class SizeViewT, class LevViewT>
KOKKOS_INLINE_FUNCTION
void EsirkepovAddChargeCIC(const EsirkepovGeometry &eg, const SizeViewT &sz,
                           const LevViewT &lev, const int nmb, const int hint,
                           const Real xp[3], const Real h[3], const int ldep,
                           const Real qp, const DvceArray4D<Real> &rho_view) {
  Real xb[3], wt[3][2];
  for (int d = 0; d < 3; ++d) {
    const Real xi = (xp[d] - eg.gmin[d])/h[d] - 0.5;
    const Real fl = floor(xi);
    const Real sd = xi - fl;
    wt[d][0] = 1.0 - sd;
    wt[d][1] = sd;
    xb[d] = eg.gmin[d] + (fl + 0.5)*h[d];
  }

  int hb = hint;
  for (int c = 0; c < 8; ++c) {
    const int c1 = c & 1;
    const int c2 = (c >> 1) & 1;
    const int c3 = (c >> 2) & 1;
    const Real w = wt[0][c1]*wt[1][c2]*wt[2][c3];
    if (w == 0.0) continue;
    const Real xf = WrapCoord(xb[0] + c1*h[0], eg.dmin[0], eg.dlen[0], eg.per[0]);
    const Real yf = WrapCoord(xb[1] + c2*h[1], eg.dmin[1], eg.dlen[1], eg.per[1]);
    const Real zf = WrapCoord(xb[2] + c3*h[2], eg.dmin[2], eg.dlen[2], eg.per[2]);
    const int mb = FindBlock(sz, nmb, hb, xf, yf, zf);
    if (mb < 0) continue;
    hb = mb;
    const int kd = lev(mb) - ldep;
    if (kd <= 0) {
      int i = eg.is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
      int j = eg.js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
      int k = eg.ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
      i = (i < eg.is) ? eg.is : ((i > eg.ie) ? eg.ie : i);
      j = (j < eg.js) ? eg.js : ((j > eg.je) ? eg.je : j);
      k = (k < eg.ks) ? eg.ks : ((k > eg.ke) ? eg.ke : k);
      const Real wv = (qp*w)/(sz(mb).dx1*sz(mb).dx2*sz(mb).dx3);
      Kokkos::atomic_add(&rho_view(mb, k, j, i), wv);
    } else {
      const int nsub = 1 << kd;
      const Real wv = (qp*w)/(h[0]*h[1]*h[2]);
      const int i0 = eg.is + static_cast<int>(
          floor((xf - 0.5*h[0] - sz(mb).x1min)/sz(mb).dx1 + 0.5));
      const int j0 = eg.js + static_cast<int>(
          floor((yf - 0.5*h[1] - sz(mb).x2min)/sz(mb).dx2 + 0.5));
      const int k0 = eg.ks + static_cast<int>(
          floor((zf - 0.5*h[2] - sz(mb).x3min)/sz(mb).dx3 + 0.5));
      for (int kk = 0; kk < nsub; ++kk) {
        const int k = k0 + kk;
        if (k < eg.ks || k > eg.ke) continue;
        for (int jj = 0; jj < nsub; ++jj) {
          const int j = j0 + jj;
          if (j < eg.js || j > eg.je) continue;
          for (int ii = 0; ii < nsub; ++ii) {
            const int i = i0 + ii;
            if (i < eg.is || i > eg.ie) continue;
            Kokkos::atomic_add(&rho_view(mb, k, j, i), wv);
          }
        }
      }
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn EsirkepovAddFaceFlux
//! \brief Adds integrated current I_flux (charge/time) crossing from lattice cell L
//! (centered at posL) to adjacent lattice cell R (centered at posR) along axis dir into
//! the face-centered current array jface (x1f, x2f, x3f). Exact across same-block,
//! cross-block, periodic, and 2:1 AMR boundaries (both kd <= 0 and kd > 0).

template <class SizeViewT, class LevViewT>
KOKKOS_INLINE_FUNCTION
void EsirkepovAddFaceFlux(const EsirkepovGeometry &eg, const SizeViewT &sz,
                          const LevViewT &lev, const int nmb, int &hint,
                          const int dir, const Real h[3], const int ldep,
                          const Real posL[3], const Real posR[3], const Real I_flux,
                          const DvceFaceFld4D<Real> &jface) {
  if (I_flux == 0.0) return;

  const Real xL = WrapCoord(posL[0], eg.dmin[0], eg.dlen[0], eg.per[0]);
  const Real yL = WrapCoord(posL[1], eg.dmin[1], eg.dlen[1], eg.per[1]);
  const Real zL = WrapCoord(posL[2], eg.dmin[2], eg.dlen[2], eg.per[2]);
  const Real xR = WrapCoord(posR[0], eg.dmin[0], eg.dlen[0], eg.per[0]);
  const Real yR = WrapCoord(posR[1], eg.dmin[1], eg.dlen[1], eg.per[1]);
  const Real zR = WrapCoord(posR[2], eg.dmin[2], eg.dlen[2], eg.per[2]);

  const int mbL = FindBlock(sz, nmb, hint, xL, yL, zL);
  if (mbL >= 0) hint = mbL;
  const int mbR = FindBlock(sz, nmb, hint, xR, yR, zR);
  if (mbR >= 0) hint = mbR;
  if (mbL < 0 && mbR < 0) return;

  const int kdL = (mbL >= 0) ? (lev(mbL) - ldep) : 0;
  const int kdR = (mbR >= 0) ? (lev(mbR) - ldep) : 0;

  if (kdL <= 0 && kdR <= 0) {
    int iL = 0, jL = 0, kL = 0, iR = 0, jR = 0, kR = 0;
    if (mbL >= 0) {
      iL = eg.is + static_cast<int>(floor((xL - sz(mbL).x1min)/sz(mbL).dx1));
      jL = eg.js + static_cast<int>(floor((yL - sz(mbL).x2min)/sz(mbL).dx2));
      kL = eg.ks + static_cast<int>(floor((zL - sz(mbL).x3min)/sz(mbL).dx3));
      iL = (iL < eg.is) ? eg.is : ((iL > eg.ie) ? eg.ie : iL);
      jL = (jL < eg.js) ? eg.js : ((jL > eg.je) ? eg.je : jL);
      kL = (kL < eg.ks) ? eg.ks : ((kL > eg.ke) ? eg.ke : kL);
    }
    if (mbR >= 0) {
      iR = eg.is + static_cast<int>(floor((xR - sz(mbR).x1min)/sz(mbR).dx1));
      jR = eg.js + static_cast<int>(floor((yR - sz(mbR).x2min)/sz(mbR).dx2));
      kR = eg.ks + static_cast<int>(floor((zR - sz(mbR).x3min)/sz(mbR).dx3));
      iR = (iR < eg.is) ? eg.is : ((iR > eg.ie) ? eg.ie : iR);
      jR = (jR < eg.js) ? eg.js : ((jR > eg.je) ? eg.je : jR);
      kR = (kR < eg.ks) ? eg.ks : ((kR > eg.ke) ? eg.ke : kR);
    }
    // Both lattice cells inside the exact same coarse leaf cell: zero net face flux
    if (mbL >= 0 && mbR >= 0 && mbL == mbR && iL == iR && jL == jR && kL == kR) {
      return;
    }

    if (dir == 0) {
      const bool shared = (mbL >= 0 && mbR >= 0 && mbL == mbR &&
                           iR == iL + 1 && jL == jR && kL == kR);
      if (mbL >= 0) {
        const Real areaL = sz(mbL).dx2*sz(mbL).dx3;
        Kokkos::atomic_add(&jface.x1f(mbL, kL, jL, iL + 1), I_flux/areaL);
      }
      if (mbR >= 0 && !shared) {
        const Real areaR = sz(mbR).dx2*sz(mbR).dx3;
        Kokkos::atomic_add(&jface.x1f(mbR, kR, jR, iR), I_flux/areaR);
      }
    } else if (dir == 1) {
      const bool shared = (mbL >= 0 && mbR >= 0 && mbL == mbR &&
                           iL == iR && jR == jL + 1 && kL == kR);
      if (mbL >= 0) {
        const Real areaL = sz(mbL).dx1*sz(mbL).dx3;
        Kokkos::atomic_add(&jface.x2f(mbL, kL, jL + 1, iL), I_flux/areaL);
      }
      if (mbR >= 0 && !shared) {
        const Real areaR = sz(mbR).dx1*sz(mbR).dx3;
        Kokkos::atomic_add(&jface.x2f(mbR, kR, jR, iR), I_flux/areaR);
      }
    } else {
      const bool shared = (mbL >= 0 && mbR >= 0 && mbL == mbR &&
                           iL == iR && jL == jR && kR == kL + 1);
      if (mbL >= 0) {
        const Real areaL = sz(mbL).dx1*sz(mbL).dx2;
        Kokkos::atomic_add(&jface.x3f(mbL, kL + 1, jL, iL), I_flux/areaL);
      }
      if (mbR >= 0 && !shared) {
        const Real areaR = sz(mbR).dx1*sz(mbR).dx2;
        Kokkos::atomic_add(&jface.x3f(mbR, kR, jR, iR), I_flux/areaR);
      }
    }
    return;
  }

  // Finer-leaf subcell case (kdL > 0 or kdR > 0 under capped deposit_max_level):
  // linear internal flux ramp matching uniform subcell charge density exactly.
  const Real f_lat = (dir == 0) ? (I_flux/(h[1]*h[2]))
                   : ((dir == 1) ? (I_flux/(h[0]*h[2])) : (I_flux/(h[0]*h[1])));
  int i0L = 0, j0L = 0, k0L = 0, nsubL = 1;
  int i0R = 0, j0R = 0, k0R = 0, nsubR = 1;
  if (mbL >= 0) {
    if (kdL > 0) {
      nsubL = 1 << kdL;
      i0L = eg.is + static_cast<int>(floor((xL - 0.5*h[0] - sz(mbL).x1min)/sz(mbL).dx1 + 0.5));
      j0L = eg.js + static_cast<int>(floor((yL - 0.5*h[1] - sz(mbL).x2min)/sz(mbL).dx2 + 0.5));
      k0L = eg.ks + static_cast<int>(floor((zL - 0.5*h[2] - sz(mbL).x3min)/sz(mbL).dx3 + 0.5));
    } else {
      i0L = eg.is + static_cast<int>(floor((xL - sz(mbL).x1min)/sz(mbL).dx1));
      j0L = eg.js + static_cast<int>(floor((yL - sz(mbL).x2min)/sz(mbL).dx2));
      k0L = eg.ks + static_cast<int>(floor((zL - sz(mbL).x3min)/sz(mbL).dx3));
      i0L = (i0L < eg.is) ? eg.is : ((i0L > eg.ie) ? eg.ie : i0L);
      j0L = (j0L < eg.js) ? eg.js : ((j0L > eg.je) ? eg.je : j0L);
      k0L = (k0L < eg.ks) ? eg.ks : ((k0L > eg.ke) ? eg.ke : k0L);
    }
  }
  if (mbR >= 0) {
    if (kdR > 0) {
      nsubR = 1 << kdR;
      i0R = eg.is + static_cast<int>(floor((xR - 0.5*h[0] - sz(mbR).x1min)/sz(mbR).dx1 + 0.5));
      j0R = eg.js + static_cast<int>(floor((yR - 0.5*h[1] - sz(mbR).x2min)/sz(mbR).dx2 + 0.5));
      k0R = eg.ks + static_cast<int>(floor((zR - 0.5*h[2] - sz(mbR).x3min)/sz(mbR).dx3 + 0.5));
    } else {
      i0R = eg.is + static_cast<int>(floor((xR - sz(mbR).x1min)/sz(mbR).dx1));
      j0R = eg.js + static_cast<int>(floor((yR - sz(mbR).x2min)/sz(mbR).dx2));
      k0R = eg.ks + static_cast<int>(floor((zR - sz(mbR).x3min)/sz(mbR).dx3));
      i0R = (i0R < eg.is) ? eg.is : ((i0R > eg.ie) ? eg.ie : i0R);
      j0R = (j0R < eg.js) ? eg.js : ((j0R > eg.je) ? eg.je : j0R);
      k0R = (k0R < eg.ks) ? eg.ks : ((k0R > eg.ke) ? eg.ke : k0R);
    }
  }

  if (dir == 0) {
    const bool shared_bndry = (mbL >= 0 && mbR >= 0 && mbL == mbR &&
                               kdL == kdR && i0R == i0L + nsubL &&
                               j0L == j0R && k0L == k0R);
    if (mbL >= 0) {
      const Real fL = (kdL > 0) ? f_lat : (I_flux/(sz(mbL).dx2*sz(mbL).dx3));
      const Real rL = 1.0 / static_cast<Real>(nsubL);
      for (int kk = 0; kk < nsubL; ++kk) {
        const int k = k0L + kk; if (k < eg.ks || k > eg.ke) continue;
        for (int jj = 0; jj < nsubL; ++jj) {
          const int j = j0L + jj; if (j < eg.js || j > eg.je) continue;
          for (int ii = 0; ii < nsubL; ++ii) {
            const int i = i0L + ii; if (i < eg.is || i > eg.ie) continue;
            Kokkos::atomic_add(&jface.x1f(mbL, k, j, i + 1),
                               fL*static_cast<Real>(ii + 1)*rL);
          }
        }
      }
    }
    if (mbR >= 0) {
      const Real fR = (kdR > 0) ? f_lat : (I_flux/(sz(mbR).dx2*sz(mbR).dx3));
      const Real rR = 1.0 / static_cast<Real>(nsubR);
      const int ii_start = shared_bndry ? 1 : 0;
      for (int kk = 0; kk < nsubR; ++kk) {
        const int k = k0R + kk; if (k < eg.ks || k > eg.ke) continue;
        for (int jj = 0; jj < nsubR; ++jj) {
          const int j = j0R + jj; if (j < eg.js || j > eg.je) continue;
          for (int ii = ii_start; ii < nsubR; ++ii) {
            const int i = i0R + ii; if (i < eg.is || i > eg.ie) continue;
            Kokkos::atomic_add(&jface.x1f(mbR, k, j, i),
                               fR*static_cast<Real>(nsubR - ii)*rR);
          }
        }
      }
    }
  } else if (dir == 1) {
    const bool shared_bndry = (mbL >= 0 && mbR >= 0 && mbL == mbR &&
                               kdL == kdR && i0L == i0R &&
                               j0R == j0L + nsubL && k0L == k0R);
    if (mbL >= 0) {
      const Real fL = (kdL > 0) ? f_lat : (I_flux/(sz(mbL).dx1*sz(mbL).dx3));
      const Real rL = 1.0 / static_cast<Real>(nsubL);
      for (int kk = 0; kk < nsubL; ++kk) {
        const int k = k0L + kk; if (k < eg.ks || k > eg.ke) continue;
        for (int jj = 0; jj < nsubL; ++jj) {
          const int j = j0L + jj; if (j < eg.js || j > eg.je) continue;
          for (int ii = 0; ii < nsubL; ++ii) {
            const int i = i0L + ii; if (i < eg.is || i > eg.ie) continue;
            Kokkos::atomic_add(&jface.x2f(mbL, k, j + 1, i),
                               fL*static_cast<Real>(jj + 1)*rL);
          }
        }
      }
    }
    if (mbR >= 0) {
      const Real fR = (kdR > 0) ? f_lat : (I_flux/(sz(mbR).dx1*sz(mbR).dx3));
      const Real rR = 1.0 / static_cast<Real>(nsubR);
      const int jj_start = shared_bndry ? 1 : 0;
      for (int kk = 0; kk < nsubR; ++kk) {
        const int k = k0R + kk; if (k < eg.ks || k > eg.ke) continue;
        for (int jj = jj_start; jj < nsubR; ++jj) {
          const int j = j0R + jj; if (j < eg.js || j > eg.je) continue;
          for (int ii = 0; ii < nsubR; ++ii) {
            const int i = i0R + ii; if (i < eg.is || i > eg.ie) continue;
            Kokkos::atomic_add(&jface.x2f(mbR, k, j, i),
                               fR*static_cast<Real>(nsubR - jj)*rR);
          }
        }
      }
    }
  } else {
    const bool shared_bndry = (mbL >= 0 && mbR >= 0 && mbL == mbR &&
                               kdL == kdR && i0L == i0R &&
                               j0L == j0R && k0R == k0L + nsubL);
    if (mbL >= 0) {
      const Real fL = (kdL > 0) ? f_lat : (I_flux/(sz(mbL).dx1*sz(mbL).dx2));
      const Real rL = 1.0 / static_cast<Real>(nsubL);
      for (int kk = 0; kk < nsubL; ++kk) {
        const int k = k0L + kk; if (k < eg.ks || k > eg.ke) continue;
        for (int jj = 0; jj < nsubL; ++jj) {
          const int j = j0L + jj; if (j < eg.js || j > eg.je) continue;
          for (int ii = 0; ii < nsubL; ++ii) {
            const int i = i0L + ii; if (i < eg.is || i > eg.ie) continue;
            Kokkos::atomic_add(&jface.x3f(mbL, k + 1, j, i),
                               fL*static_cast<Real>(kk + 1)*rL);
          }
        }
      }
    }
    if (mbR >= 0) {
      const Real fR = (kdR > 0) ? f_lat : (I_flux/(sz(mbR).dx1*sz(mbR).dx2));
      const Real rR = 1.0 / static_cast<Real>(nsubR);
      const int kk_start = shared_bndry ? 1 : 0;
      for (int kk = kk_start; kk < nsubR; ++kk) {
        const int k = k0R + kk; if (k < eg.ks || k > eg.ke) continue;
        for (int jj = 0; jj < nsubR; ++jj) {
          const int j = j0R + jj; if (j < eg.js || j > eg.je) continue;
          for (int ii = 0; ii < nsubR; ++ii) {
            const int i = i0R + ii; if (i < eg.is || i > eg.ie) continue;
            Kokkos::atomic_add(&jface.x3f(mbR, k, j, i),
                               fR*static_cast<Real>(nsubR - kk)*rR);
          }
        }
      }
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn EsirkepovRayDeposit
//! \brief Exact 3D cell-split ray-integral Esirkepov / Villasenor-Buneman current
//! deposition along straight trajectory segment x0 -> x1_unwrapped over interval dt.
//! Splits the ray at all cell-center knot planes u_d = (x_d - gmin_d)/h_d - 0.5 in Z
//! and integrates the Whitney 1-cochain flux exactly via the Simpson rule
//!   du_d * (bar_A * bar_B + (1/12) * dA * dB)
//! on every cell-contained sub-segment, guaranteeing exact discrete charge continuity
//!   (rho_Q^{n+1} - rho_Q^n)/dt + div_face(jface) == 0
//! to floating-point roundoff (~1e-15).

template <class SizeViewT, class LevViewT>
KOKKOS_INLINE_FUNCTION
void EsirkepovRayDeposit(const EsirkepovGeometry &eg, const SizeViewT &sz,
                         const LevViewT &lev, const int nmb, const int hint,
                         const Real x0[3], const Real x1[3], const Real h[3],
                         const int ldep, const Real qp, const Real dt,
                         const DvceFaceFld4D<Real> &jface) {
  if (qp == 0.0 || dt <= 0.0) return;

  const Real u0[3] = {
    (x0[0] - eg.gmin[0])/h[0] - 0.5,
    (x0[1] - eg.gmin[1])/h[1] - 0.5,
    (x0[2] - eg.gmin[2])/h[2] - 0.5
  };
  const Real u1[3] = {
    (x1[0] - eg.gmin[0])/h[0] - 0.5,
    (x1[1] - eg.gmin[1])/h[1] - 0.5,
    (x1[2] - eg.gmin[2])/h[2] - 0.5
  };
  const Real du[3] = {u1[0] - u0[0], u1[1] - u0[1], u1[2] - u0[2]};
  if (fabs(du[0]) + fabs(du[1]) + fabs(du[2]) == 0.0) return;

  // Collect all knot-plane crossing parameters s in (0, 1)
  constexpr int kMaxCuts = 64;
  Real cuts[kMaxCuts];
  int ncut = 0;
  cuts[ncut++] = 0.0;
  for (int d = 0; d < 3; ++d) {
    if (fabs(du[d]) < 1.0e-15) continue;
    const Real ulo = fmin(u0[d], u1[d]);
    const Real uhi = fmax(u0[d], u1[d]);
    const int mlo = static_cast<int>(ceil(ulo));
    const int mhi = static_cast<int>(floor(uhi));
    for (int m = mlo; m <= mhi; ++m) {
      const Real s = (static_cast<Real>(m) - u0[d]) / du[d];
      if (s > 1.0e-14 && s < 1.0 - 1.0e-14 && ncut < kMaxCuts - 1) {
        cuts[ncut++] = s;
      }
    }
  }
  cuts[ncut++] = 1.0;

  // In-place insertion sort
  for (int i = 1; i < ncut; ++i) {
    const Real key = cuts[i];
    int j = i - 1;
    while (j >= 0 && cuts[j] > key) {
      cuts[j + 1] = cuts[j];
      --j;
    }
    cuts[j + 1] = key;
  }

  // Deduplicate coinciding crossings
  int nd = 1;
  for (int i = 1; i < ncut; ++i) {
    if (cuts[i] - cuts[nd - 1] > 1.0e-14) {
      cuts[nd++] = cuts[i];
    }
  }
  cuts[nd - 1] = 1.0;

  const Real q_over_dt = qp / dt;
  int hb = hint;

  for (int seg = 0; seg < nd - 1; ++seg) {
    const Real sa = cuts[seg];
    const Real sb = cuts[seg + 1];
    Real ua[3], ub[3], umid[3], xbase[3], xa[3], xb[3], dl[3], xbar[3];
    for (int d = 0; d < 3; ++d) {
      ua[d]   = u0[d] + sa*du[d];
      ub[d]   = u0[d] + sb*du[d];
      umid[d] = 0.5*(ua[d] + ub[d]);
      const Real fl = floor(umid[d]);
      xbase[d] = eg.gmin[d] + (fl + 0.5)*h[d];
      xa[d]   = ua[d] - fl;
      xb[d]   = ub[d] - fl;
      dl[d]   = xb[d] - xa[d];
      xbar[d] = 0.5*(xa[d] + xb[d]);
    }

    // x-edges: (c0x, c0y + a, c0z + b) -> (c0x + 1, c0y + a, c0z + b)
    if (dl[0] != 0.0) {
      for (int a = 0; a < 2; ++a) {
        const Real ay  = (a == 0) ? (1.0 - xbar[1]) : xbar[1];
        const Real day = (a == 0) ? -dl[1] : dl[1];
        for (int b = 0; b < 2; ++b) {
          const Real bz  = (b == 0) ? (1.0 - xbar[2]) : xbar[2];
          const Real dbz = (b == 0) ? -dl[2] : dl[2];
          const Real Ix = q_over_dt*dl[0]*(ay*bz + (day*dbz)/12.0);
          const Real pL[3] = {xbase[0],        xbase[1] + a*h[1], xbase[2] + b*h[2]};
          const Real pR[3] = {xbase[0] + h[0], xbase[1] + a*h[1], xbase[2] + b*h[2]};
          EsirkepovAddFaceFlux(eg, sz, lev, nmb, hb, 0, h, ldep, pL, pR, Ix, jface);
        }
      }
    }

    // y-edges: (c0x + a, c0y, c0z + b) -> (c0x + a, c0y + 1, c0z + b)
    if (dl[1] != 0.0) {
      for (int a = 0; a < 2; ++a) {
        const Real ax  = (a == 0) ? (1.0 - xbar[0]) : xbar[0];
        const Real dax = (a == 0) ? -dl[0] : dl[0];
        for (int b = 0; b < 2; ++b) {
          const Real bz  = (b == 0) ? (1.0 - xbar[2]) : xbar[2];
          const Real dbz = (b == 0) ? -dl[2] : dl[2];
          const Real Iy = q_over_dt*dl[1]*(ax*bz + (dax*dbz)/12.0);
          const Real pL[3] = {xbase[0] + a*h[0], xbase[1],        xbase[2] + b*h[2]};
          const Real pR[3] = {xbase[0] + a*h[0], xbase[1] + h[1], xbase[2] + b*h[2]};
          EsirkepovAddFaceFlux(eg, sz, lev, nmb, hb, 1, h, ldep, pL, pR, Iy, jface);
        }
      }
    }

    // z-edges: (c0x + a, c0y + b, c0z) -> (c0x + a, c0y + b, c0z + 1)
    if (dl[2] != 0.0) {
      for (int a = 0; a < 2; ++a) {
        const Real ax  = (a == 0) ? (1.0 - xbar[0]) : xbar[0];
        const Real dax = (a == 0) ? -dl[0] : dl[0];
        for (int b = 0; b < 2; ++b) {
          const Real by  = (b == 0) ? (1.0 - xbar[1]) : xbar[1];
          const Real dby = (b == 0) ? -dl[1] : dl[1];
          const Real Iz = q_over_dt*dl[2]*(ax*by + (dax*dby)/12.0);
          const Real pL[3] = {xbase[0] + a*h[0], xbase[1] + b*h[1], xbase[2]};
          const Real pR[3] = {xbase[0] + a*h[0], xbase[1] + b*h[1], xbase[2] + h[2]};
          EsirkepovAddFaceFlux(eg, sz, lev, nmb, hb, 2, h, ldep, pL, pR, Iz, jface);
        }
      }
    }
  }
}

} // namespace nrpic

// Include comoving/Eulerian orthonormal tetrad pushers (uses EmPoint & EmvApplyMpCorrection)
#include "particles/nrpic_tetrad.hpp"

#endif // PARTICLES_NRPIC_EMV_HPP_
