//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell_bcs.cpp
//! \brief Physical boundary conditions for curved-space Maxwell variables (polar/axial
//! reflection parities, polynomial extrapolation, optional 1/r^q ghost falloff) and
//! outgoing curved-space Sommerfeld RHS boundary conditions.

#include <algorithm>
#include <cmath>

#include "athena.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "z4c/z4c.hpp"
#include "utils/finite_diff.hpp"
#include "maxwell/maxwell.hpp"

namespace maxwell {

namespace {

//----------------------------------------------------------------------------------------
//! Reflection parity sign for Maxwell component n across coordinate plane normal to axis
//! dir in {0, 1, 2}.
//!   calE^i: polar vector (normal odd, tangential even)
//!   calB^i: axial pseudovector (normal even, tangential odd)
//!   Psi:    true scalar (even)
//!   Phi:    pseudoscalar (odd)
KOKKOS_INLINE_FUNCTION
Real ReflectSign(const int dir, const int n) {
  if (n == Maxwell::I_EM_PSI) return 1.0;
  if (n == Maxwell::I_EM_PHI) return -1.0;
  if (n >= Maxwell::I_EM_EX && n <= Maxwell::I_EM_EZ) {
    return ((n - Maxwell::I_EM_EX) == dir) ? -1.0 : 1.0;
  }
  // calB^i
  return ((n - Maxwell::I_EM_BX) == dir) ? 1.0 : -1.0;
}

//----------------------------------------------------------------------------------------
//! One-sided polynomial extrapolation of order p in {1, 2, 3, 4}
KOKKOS_INLINE_FUNCTION
Real ExtrapolateOrder(const DvceArray5D<Real> &u, const int order,
                      const int m, const int n,
                      const int k, const int j, const int i,
                      const int offz, const int offy, const int offx,
                      const int delta) {
  const Real f0 = u(m, n, k, j, i);
  if (order <= 1) return f0;
  const Real f1 = u(m, n, k + offz, j + offy, i + offx);
  if (order == 2) {
    return f0 + static_cast<Real>(delta) * (f0 - f1);
  }
  const Real f2 = u(m, n, k + 2*offz, j + 2*offy, i + 2*offx);
  const Real d = static_cast<Real>(delta);
  if (order == 3) {
    return 0.5 * (f0 * (1.0 + d) * (2.0 + d)
                  + d * (f2 + d * f2 - 2.0 * f1 * (2.0 + d)));
  }
  const Real f3 = u(m, n, k + 3*offz, j + 3*offy, i + 3*offx);
  return (-3.0 * f1 * d * (2.0 + d) * (3.0 + d)
          + f0 * (1.0 + d) * (2.0 + d) * (3.0 + d)
          + d * (1.0 + d) * (-f3 * (2.0 + d) + 3.0 * f2 * (3.0 + d))) / 6.0;
}

KOKKOS_INLINE_FUNCTION
Real LagrangeWeight(const int p, const int s, const int g) {
  Real w = 1.0;
  for (int l = 0; l < p; ++l) {
    if (l == s) continue;
    w *= static_cast<Real>(g + l) / static_cast<Real>(l - s);
  }
  return w;
}

KOKKOS_INLINE_FUNCTION
Real PowR(const Real r, const Real q) {
  if (q == 0.0) return 1.0;
  if (q == 1.0) return r;
  if (q == 2.0) return r * r;
  return pow(r, q);
}

KOKKOS_INLINE_FUNCTION
bool IsOutflowType(const BoundaryFlag bf) {
  return bf == BoundaryFlag::outflow
      || bf == BoundaryFlag::diode
      || bf == BoundaryFlag::vacuum;
}

//----------------------------------------------------------------------------------------
//! Apply curved-space outgoing Sommerfeld condition to u_rhs at one active boundary cell.
//!   d_t f = -v_s (s^a d_a f + q f / r) + beta^a d_a f   (plus -alpha kappa f for Psi/Phi)
//! Uses 2nd-order centered Dx<2> (matching z4c_Sbc.cpp for boundary stability).
KOKKOS_INLINE_FUNCTION
void MaxwellSommerfeldCell(const DvceArray5D<Real> &u0_,
                           const DvceArray5D<Real> &u_rhs_,
                           const RegionIndcs &indcs,
                           const DualArray1D<RegionSize> &size,
                           const bool multi_d, const bool three_d,
                           const bool has_z4c, const bool has_adm,
                           const z4c::Z4c::Z4c_vars &z4c_v,
                           const adm::ADM::ADM_vars &adm_v,
                           const Real exp_oopsi4, const Real chi_floor,
                           const bool clean_e, const bool clean_b,
                           const Real kappa_e, const Real kappa_b,
                           const Real ch_speed,
                           const Real q_em, const Real q_psi,
                           const int m, const int k, const int j, const int i) {
  const RegionSize &sz = size.d_view(m);
  const Real x1v = CellCenterX(i - indcs.is, indcs.nx1, sz.x1min, sz.x1max);
  const Real x2v = multi_d ? CellCenterX(j - indcs.js, indcs.nx2, sz.x2min, sz.x2max) : 0.0;
  const Real x3v = three_d ? CellCenterX(k - indcs.ks, indcs.nx3, sz.x3min, sz.x3max) : 0.0;

  const Real r = sqrt(x1v*x1v + x2v*x2v + x3v*x3v);
  if (r < 1.0e-12) return;
  const Real s_u[3] = {x1v / r, x2v / r, x3v / r};

  const Real idx[3] = {
    1.0 / sz.dx1,
    multi_d ? (1.0 / sz.dx2) : 0.0,
    three_d ? (1.0 / sz.dx3) : 0.0
  };

  // Metric-consistent outgoing light speed v_em = |alpha| sqrt(gamma^{ab} s_a s_b)
  // and shift advection beta^a
  Real alpha = 1.0;
  Real v_em = 1.0;
  Real b_u[3] = {0.0, 0.0, 0.0};

  if (has_z4c) {
    const Real gt_xx = z4c_v.g_dd(m, 0, 0, k, j, i);
    const Real gt_xy = z4c_v.g_dd(m, 0, 1, k, j, i);
    const Real gt_xz = z4c_v.g_dd(m, 0, 2, k, j, i);
    const Real gt_yy = z4c_v.g_dd(m, 1, 1, k, j, i);
    const Real gt_yz = z4c_v.g_dd(m, 1, 2, k, j, i);
    const Real gt_zz = z4c_v.g_dd(m, 2, 2, k, j, i);
    const Real det_gt = adm::SpatialDet(gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz);
    const Real inv_det = 1.0 / fmax(det_gt, 1.0e-30);
    Real gtxx_u, gtxy_u, gtxz_u, gtyy_u, gtyz_u, gtzz_u;
    adm::SpatialInv(inv_det, gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz,
                    &gtxx_u, &gtxy_u, &gtxz_u, &gtyy_u, &gtyz_u, &gtzz_u);
    const Real chi_g = fmax(z4c_v.chi(m, k, j, i), chi_floor);
    const Real oopsi4 = pow(chi_g, exp_oopsi4);
    const Real gt_ss = gtxx_u*s_u[0]*s_u[0] + gtyy_u*s_u[1]*s_u[1] + gtzz_u*s_u[2]*s_u[2]
                     + 2.0*(gtxy_u*s_u[0]*s_u[1] + gtxz_u*s_u[0]*s_u[2]
                            + gtyz_u*s_u[1]*s_u[2]);
    alpha = z4c_v.alpha(m, k, j, i);
    v_em = fabs(alpha) * sqrt(fmax(oopsi4 * gt_ss, 0.0));
    b_u[0] = z4c_v.beta_u(m, 0, k, j, i);
    b_u[1] = z4c_v.beta_u(m, 1, k, j, i);
    b_u[2] = z4c_v.beta_u(m, 2, k, j, i);
  } else if (has_adm) {
    const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
    const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
    const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
    const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
    const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
    const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
    const Real det_g = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
    const Real inv_det = 1.0 / fmax(det_g, 1.0e-30);
    Real gxx_u, gxy_u, gxz_u, gyy_u, gyz_u, gzz_u;
    adm::SpatialInv(inv_det, gxx, gxy, gxz, gyy, gyz, gzz,
                    &gxx_u, &gxy_u, &gxz_u, &gyy_u, &gyz_u, &gzz_u);
    const Real g_ss = gxx_u*s_u[0]*s_u[0] + gyy_u*s_u[1]*s_u[1] + gzz_u*s_u[2]*s_u[2]
                    + 2.0*(gxy_u*s_u[0]*s_u[1] + gxz_u*s_u[0]*s_u[2]
                           + gyz_u*s_u[1]*s_u[2]);
    alpha = adm_v.alpha(m, k, j, i);
    v_em = fabs(alpha) * sqrt(fmax(g_ss, 0.0));
    b_u[0] = adm_v.beta_u(m, 0, k, j, i);
    b_u[1] = adm_v.beta_u(m, 1, k, j, i);
    b_u[2] = adm_v.beta_u(m, 2, k, j, i);
  }

  for (int n = 0; n < Maxwell::nmaxwell; ++n) {
    if (n == Maxwell::I_EM_PSI && !clean_e) {
      u_rhs_(m, n, k, j, i) = 0.0;
      continue;
    }
    if (n == Maxwell::I_EM_PHI && !clean_b) {
      u_rhs_(m, n, k, j, i) = 0.0;
      continue;
    }
    const Real df0 = Dx<2>(0, idx, u0_, m, n, k, j, i);
    const Real df1 = multi_d ? Dx<2>(1, idx, u0_, m, n, k, j, i) : 0.0;
    const Real df2 = three_d ? Dx<2>(2, idx, u0_, m, n, k, j, i) : 0.0;

    const Real ds = s_u[0]*df0 + s_u[1]*df1 + s_u[2]*df2;
    const Real db = b_u[0]*df0 + b_u[1]*df1 + b_u[2]*df2;
    const Real f = u0_(m, n, k, j, i);

    const bool is_clean = (n == Maxwell::I_EM_PSI || n == Maxwell::I_EM_PHI);
    const Real v = is_clean ? (fabs(ch_speed) * v_em) : v_em;
    const Real q = is_clean ? q_psi : q_em;

    Real rval = -v * (ds + q * f / r) + db;
    if (n == Maxwell::I_EM_PSI) rval -= alpha * kappa_e * f;
    if (n == Maxwell::I_EM_PHI) rval -= alpha * kappa_b * f;
    u_rhs_(m, n, k, j, i) = rval;
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ApplyBCsToArray
//! \brief Apply physical BCs (reflect / outflow polynomial extrapolation / inflow) to
//! either the fine u0 array or coarse_u0 array, followed by optional 1/r^q ghost_falloff.

void Maxwell::ApplyBCsToArray(DvceArray5D<Real> u, bool coarse) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &mb_bcs = pmy_pack->pmb->mb_bcs;
  auto &u_in = pbval_u->u_in;

  const int ng = indcs.ng;
  const int nx1 = coarse ? indcs.cnx1 : indcs.nx1;
  const int nx2 = coarse ? indcs.cnx2 : indcs.nx2;
  const int nx3 = coarse ? indcs.cnx3 : indcs.nx3;
  const int is = coarse ? indcs.cis : indcs.is, ie = coarse ? indcs.cie : indcs.ie;
  const int js = coarse ? indcs.cjs : indcs.js, je = coarse ? indcs.cje : indcs.je;
  const int ks = coarse ? indcs.cks : indcs.ks, ke = coarse ? indcs.cke : indcs.ke;

  const int n1 = nx1 + 2 * ng;
  const int n2 = (nx2 > 1) ? (nx2 + 2 * ng) : 1;
  const int n3 = (nx3 > 1) ? (nx3 + 2 * ng) : 1;
  const int nvar = u.extent_int(1);
  const int nmb = pmy_pack->nmb_thispack;

  const int ord1 = std::min(opt.extrap_order, nx1);
  const int ord2 = std::min(opt.extrap_order, nx2);
  const int ord3 = std::min(opt.extrap_order, nx3);

  // x1 faces
  if (pm->mesh_bcs[BoundaryFace::inner_x1] != BoundaryFlag::periodic &&
      pm->mesh_bcs[BoundaryFace::inner_x1] != BoundaryFlag::shear_periodic) {
    par_for("maxwell_bc_x1", DevExeSpace(), 0, nmb - 1, 0, nvar - 1, 0, n3 - 1, 0, n2 - 1,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j) {
      switch (mb_bcs.d_view(m, BoundaryFace::inner_x1)) {
        case BoundaryFlag::reflect: {
          const Real sgn = ReflectSign(0, n);
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, j, is - g - 1) = sgn * u(m, n, k, j, is + g);
          }
          break;
        }
        case BoundaryFlag::diode:
        case BoundaryFlag::outflow:
        case BoundaryFlag::vacuum:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, j, is - g - 1) =
                ExtrapolateOrder(u, ord1, m, n, k, j, is, 0, 0, 1, g + 1);
          }
          break;
        case BoundaryFlag::inflow:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, j, is - g - 1) = u_in.d_view(n, BoundaryFace::inner_x1);
          }
          break;
        default:
          break;
      }

      switch (mb_bcs.d_view(m, BoundaryFace::outer_x1)) {
        case BoundaryFlag::reflect: {
          const Real sgn = ReflectSign(0, n);
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, j, ie + g + 1) = sgn * u(m, n, k, j, ie - g);
          }
          break;
        }
        case BoundaryFlag::diode:
        case BoundaryFlag::outflow:
        case BoundaryFlag::vacuum:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, j, ie + g + 1) =
                ExtrapolateOrder(u, ord1, m, n, k, j, ie, 0, 0, -1, g + 1);
          }
          break;
        case BoundaryFlag::inflow:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, j, ie + g + 1) = u_in.d_view(n, BoundaryFace::outer_x1);
          }
          break;
        default:
          break;
      }
    });
  }

  if (pm->one_d) {
    if (opt.ghost_falloff) GhostFalloff(u, coarse);
    return;
  }

  // x2 faces
  if (pm->mesh_bcs[BoundaryFace::inner_x2] != BoundaryFlag::periodic) {
    par_for("maxwell_bc_x2", DevExeSpace(), 0, nmb - 1, 0, nvar - 1, 0, n3 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int i) {
      switch (mb_bcs.d_view(m, BoundaryFace::inner_x2)) {
        case BoundaryFlag::reflect: {
          const Real sgn = ReflectSign(1, n);
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, js - g - 1, i) = sgn * u(m, n, k, js + g, i);
          }
          break;
        }
        case BoundaryFlag::diode:
        case BoundaryFlag::outflow:
        case BoundaryFlag::vacuum:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, js - g - 1, i) =
                ExtrapolateOrder(u, ord2, m, n, k, js, i, 0, 1, 0, g + 1);
          }
          break;
        case BoundaryFlag::inflow:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, js - g - 1, i) = u_in.d_view(n, BoundaryFace::inner_x2);
          }
          break;
        default:
          break;
      }

      switch (mb_bcs.d_view(m, BoundaryFace::outer_x2)) {
        case BoundaryFlag::reflect: {
          const Real sgn = ReflectSign(1, n);
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, je + g + 1, i) = sgn * u(m, n, k, je - g, i);
          }
          break;
        }
        case BoundaryFlag::diode:
        case BoundaryFlag::outflow:
        case BoundaryFlag::vacuum:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, je + g + 1, i) =
                ExtrapolateOrder(u, ord2, m, n, k, je, i, 0, -1, 0, g + 1);
          }
          break;
        case BoundaryFlag::inflow:
          for (int g = 0; g < ng; ++g) {
            u(m, n, k, je + g + 1, i) = u_in.d_view(n, BoundaryFace::outer_x2);
          }
          break;
        default:
          break;
      }
    });
  }

  if (pm->two_d) {
    if (opt.ghost_falloff) GhostFalloff(u, coarse);
    return;
  }

  // x3 faces
  if (pm->mesh_bcs[BoundaryFace::inner_x3] != BoundaryFlag::periodic) {
    par_for("maxwell_bc_x3", DevExeSpace(), 0, nmb - 1, 0, nvar - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int n, const int j, const int i) {
      switch (mb_bcs.d_view(m, BoundaryFace::inner_x3)) {
        case BoundaryFlag::reflect: {
          const Real sgn = ReflectSign(2, n);
          for (int g = 0; g < ng; ++g) {
            u(m, n, ks - g - 1, j, i) = sgn * u(m, n, ks + g, j, i);
          }
          break;
        }
        case BoundaryFlag::diode:
        case BoundaryFlag::outflow:
        case BoundaryFlag::vacuum:
          for (int g = 0; g < ng; ++g) {
            u(m, n, ks - g - 1, j, i) =
                ExtrapolateOrder(u, ord3, m, n, ks, j, i, 1, 0, 0, g + 1);
          }
          break;
        case BoundaryFlag::inflow:
          for (int g = 0; g < ng; ++g) {
            u(m, n, ks - g - 1, j, i) = u_in.d_view(n, BoundaryFace::inner_x3);
          }
          break;
        default:
          break;
      }

      switch (mb_bcs.d_view(m, BoundaryFace::outer_x3)) {
        case BoundaryFlag::reflect: {
          const Real sgn = ReflectSign(2, n);
          for (int g = 0; g < ng; ++g) {
            u(m, n, ke + g + 1, j, i) = sgn * u(m, n, ke - g, j, i);
          }
          break;
        }
        case BoundaryFlag::diode:
        case BoundaryFlag::outflow:
        case BoundaryFlag::vacuum:
          for (int g = 0; g < ng; ++g) {
            u(m, n, ke + g + 1, j, i) =
                ExtrapolateOrder(u, ord3, m, n, ke, j, i, -1, 0, 0, g + 1);
          }
          break;
        case BoundaryFlag::inflow:
          for (int g = 0; g < ng; ++g) {
            u(m, n, ke + g + 1, j, i) = u_in.d_view(n, BoundaryFace::outer_x3);
          }
          break;
        default:
          break;
      }
    });
  }

  if (opt.ghost_falloff) {
    GhostFalloff(u, coarse);
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::GhostFalloff
//! \brief Overwrite outflow/diode/vacuum ghosts with 1/r^q weighted Lagrange extrapolation

void Maxwell::GhostFalloff(DvceArray5D<Real> u, bool coarse) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &mb_bcs = pmy_pack->pmb->mb_bcs;
  auto &size = pmy_pack->pmb->mb_size;

  const int ng = indcs.ng;
  const int nx1 = coarse ? indcs.cnx1 : indcs.nx1;
  const int nx2 = coarse ? indcs.cnx2 : indcs.nx2;
  const int nx3 = coarse ? indcs.cnx3 : indcs.nx3;
  const int is = coarse ? indcs.cis : indcs.is, ie = coarse ? indcs.cie : indcs.ie;
  const int js = coarse ? indcs.cjs : indcs.js, je = coarse ? indcs.cje : indcs.je;
  const int ks = coarse ? indcs.cks : indcs.ks, ke = coarse ? indcs.cke : indcs.ke;

  const int n1 = nx1 + 2 * ng;
  const int n2 = (nx2 > 1) ? (nx2 + 2 * ng) : 1;
  const int n3 = (nx3 > 1) ? (nx3 + 2 * ng) : 1;
  const int nvar = u.extent_int(1);
  const int nmb = pmy_pack->nmb_thispack;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const Real q_em = opt.sommerfeld_power;
  const Real q_psi = opt.sommerfeld_power_psi;

  const int p1 = std::min(opt.extrap_order, nx1);
  const int p2 = std::min(opt.extrap_order, nx2);
  const int p3 = std::min(opt.extrap_order, nx3);

  // x1 faces
  if (IsOutflowType(pm->mesh_bcs[BoundaryFace::inner_x1]) ||
      IsOutflowType(pm->mesh_bcs[BoundaryFace::outer_x1])) {
    par_for("maxwell_falloff_x1", DevExeSpace(), 0, nmb - 1, 0, nvar - 1, 0, n3 - 1, 0, n2 - 1,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j) {
      const Real q = (n < I_EM_PSI) ? q_em : q_psi;
      const RegionSize &sz = size.d_view(m);
      const Real y = multi_d ? CellCenterX(j - js, nx2, sz.x2min, sz.x2max) : 0.0;
      const Real z = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;
      for (int side = 0; side < 2; ++side) {
        const BoundaryFlag bf = mb_bcs.d_view(m, side == 0 ? BoundaryFace::inner_x1
                                                           : BoundaryFace::outer_x1);
        if (!IsOutflowType(bf)) continue;
        const int i0 = (side == 0) ? is : ie;
        const int step = (side == 0) ? 1 : -1;
        Real G[4];
        for (int s = 0; s < p1; ++s) {
          const int ii = i0 + s * step;
          const Real x = CellCenterX(ii - is, nx1, sz.x1min, sz.x1max);
          const Real r = sqrt(fmax(x*x + y*y + z*z, 1.0e-30));
          G[s] = u(m, n, k, j, ii) * PowR(r, q);
        }
        for (int g = 1; g <= ng; ++g) {
          const int ig = i0 - g * step;
          const Real x = CellCenterX(ig - is, nx1, sz.x1min, sz.x1max);
          const Real r = sqrt(fmax(x*x + y*y + z*z, 1.0e-30));
          Real Gg = 0.0;
          for (int s = 0; s < p1; ++s) Gg += LagrangeWeight(p1, s, g) * G[s];
          u(m, n, k, j, ig) = Gg / PowR(r, q);
        }
      }
    });
  }

  if (pm->one_d) return;

  // x2 faces
  if (IsOutflowType(pm->mesh_bcs[BoundaryFace::inner_x2]) ||
      IsOutflowType(pm->mesh_bcs[BoundaryFace::outer_x2])) {
    par_for("maxwell_falloff_x2", DevExeSpace(), 0, nmb - 1, 0, nvar - 1, 0, n3 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int i) {
      const Real q = (n < I_EM_PSI) ? q_em : q_psi;
      const RegionSize &sz = size.d_view(m);
      const Real x = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
      const Real z = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;
      for (int side = 0; side < 2; ++side) {
        const BoundaryFlag bf = mb_bcs.d_view(m, side == 0 ? BoundaryFace::inner_x2
                                                           : BoundaryFace::outer_x2);
        if (!IsOutflowType(bf)) continue;
        const int j0 = (side == 0) ? js : je;
        const int step = (side == 0) ? 1 : -1;
        Real G[4];
        for (int s = 0; s < p2; ++s) {
          const int jj = j0 + s * step;
          const Real y = CellCenterX(jj - js, nx2, sz.x2min, sz.x2max);
          const Real r = sqrt(fmax(x*x + y*y + z*z, 1.0e-30));
          G[s] = u(m, n, k, jj, i) * PowR(r, q);
        }
        for (int g = 1; g <= ng; ++g) {
          const int jg = j0 - g * step;
          const Real y = CellCenterX(jg - js, nx2, sz.x2min, sz.x2max);
          const Real r = sqrt(fmax(x*x + y*y + z*z, 1.0e-30));
          Real Gg = 0.0;
          for (int s = 0; s < p2; ++s) Gg += LagrangeWeight(p2, s, g) * G[s];
          u(m, n, k, jg, i) = Gg / PowR(r, q);
        }
      }
    });
  }

  if (pm->two_d) return;

  // x3 faces
  if (IsOutflowType(pm->mesh_bcs[BoundaryFace::inner_x3]) ||
      IsOutflowType(pm->mesh_bcs[BoundaryFace::outer_x3])) {
    par_for("maxwell_falloff_x3", DevExeSpace(), 0, nmb - 1, 0, nvar - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int n, const int j, const int i) {
      const Real q = (n < I_EM_PSI) ? q_em : q_psi;
      const RegionSize &sz = size.d_view(m);
      const Real x = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
      const Real y = CellCenterX(j - js, nx2, sz.x2min, sz.x2max);
      for (int side = 0; side < 2; ++side) {
        const BoundaryFlag bf = mb_bcs.d_view(m, side == 0 ? BoundaryFace::inner_x3
                                                           : BoundaryFace::outer_x3);
        if (!IsOutflowType(bf)) continue;
        const int k0 = (side == 0) ? ks : ke;
        const int step = (side == 0) ? 1 : -1;
        Real G[4];
        for (int s = 0; s < p3; ++s) {
          const int kk = k0 + s * step;
          const Real z = CellCenterX(kk - ks, nx3, sz.x3min, sz.x3max);
          const Real r = sqrt(fmax(x*x + y*y + z*z, 1.0e-30));
          G[s] = u(m, n, kk, j, i) * PowR(r, q);
        }
        for (int g = 1; g <= ng; ++g) {
          const int kg = k0 - g * step;
          const Real z = CellCenterX(kg - ks, nx3, sz.x3min, sz.x3max);
          const Real r = sqrt(fmax(x*x + y*y + z*z, 1.0e-30));
          Real Gg = 0.0;
          for (int s = 0; s < p3; ++s) Gg += LagrangeWeight(p3, s, g) * G[s];
          u(m, n, kg, j, i) = Gg / PowR(r, q);
        }
      }
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::MaxwellBoundaryRHS
//! \brief Apply outgoing Sommerfeld RHS BC on outermost active cells of outflow/diode/
//! vacuum faces (and user faces if user_Sbc = true).

TaskStatus Maxwell::MaxwellBoundaryRHS(Driver *pdriver, int stage) {
  Mesh *pm = pmy_pack->pmesh;
  auto &mb_bcs = pmy_pack->pmb->mb_bcs;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;

  const bool user_sbc = opt.user_Sbc;
  auto face_som = [&](BoundaryFlag bf) {
    return IsOutflowType(bf) || (bf == BoundaryFlag::user && user_sbc);
  };

  const bool do_x1 = face_som(pm->mesh_bcs[BoundaryFace::inner_x1]) ||
                     face_som(pm->mesh_bcs[BoundaryFace::outer_x1]);
  const bool do_x2 = pm->multi_d && (face_som(pm->mesh_bcs[BoundaryFace::inner_x2]) ||
                                     face_som(pm->mesh_bcs[BoundaryFace::outer_x2]));
  const bool do_x3 = pm->three_d && (face_som(pm->mesh_bcs[BoundaryFace::inner_x3]) ||
                                     face_som(pm->mesh_bcs[BoundaryFace::outer_x3]));
  if (!do_x1 && !do_x2 && !do_x3) return TaskStatus::complete;

  const int nmb = pmy_pack->nmb_thispack;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;

  auto &u0_ = u0;
  auto &u_rhs_ = u_rhs;
  const bool clean_e = opt.clean_e;
  const bool clean_b = opt.clean_b;
  const Real kappa_e = opt.kappa_e;
  const Real kappa_b = opt.kappa_b;
  const Real ch_speed = opt.ch_speed;
  const Real q_em = opt.sommerfeld_power;
  const Real q_psi = opt.sommerfeld_power_psi;

  const bool has_z4c = (pmy_pack->pz4c != nullptr);
  const bool has_adm = (!has_z4c && pmy_pack->padm != nullptr);
  z4c::Z4c::Z4c_vars z4c_v;
  Real exp_oopsi4 = 1.0;
  Real chi_floor = 1.0e-30;
  if (has_z4c) {
    z4c_v = pmy_pack->pz4c->z4c;
    exp_oopsi4 = -4.0 / pmy_pack->pz4c->opt.chi_psi_power;
    chi_floor = std::max(pmy_pack->pz4c->opt.chi_div_floor, static_cast<Real>(1.0e-30));
  }
  adm::ADM::ADM_vars adm_v;
  if (has_adm) {
    adm_v = pmy_pack->padm->adm;
  }

  if (do_x1) {
    par_for("maxwell_sbc_x1", DevExeSpace(), 0, nmb - 1, ks, ke, js, je,
    KOKKOS_LAMBDA(const int m, const int k, const int j) {
      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x1);
      if (IsOutflowType(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        MaxwellSommerfeldCell(u0_, u_rhs_, indcs, size, multi_d, three_d,
                              has_z4c, has_adm, z4c_v, adm_v, exp_oopsi4, chi_floor,
                              clean_e, clean_b, kappa_e, kappa_b, ch_speed,
                              q_em, q_psi, m, k, j, is);
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x1);
      if (IsOutflowType(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        MaxwellSommerfeldCell(u0_, u_rhs_, indcs, size, multi_d, three_d,
                              has_z4c, has_adm, z4c_v, adm_v, exp_oopsi4, chi_floor,
                              clean_e, clean_b, kappa_e, kappa_b, ch_speed,
                              q_em, q_psi, m, k, j, ie);
      }
    });
  }

  if (do_x2) {
    par_for("maxwell_sbc_x2", DevExeSpace(), 0, nmb - 1, ks, ke, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x2);
      if (IsOutflowType(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        MaxwellSommerfeldCell(u0_, u_rhs_, indcs, size, multi_d, three_d,
                              has_z4c, has_adm, z4c_v, adm_v, exp_oopsi4, chi_floor,
                              clean_e, clean_b, kappa_e, kappa_b, ch_speed,
                              q_em, q_psi, m, k, js, i);
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x2);
      if (IsOutflowType(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        MaxwellSommerfeldCell(u0_, u_rhs_, indcs, size, multi_d, three_d,
                              has_z4c, has_adm, z4c_v, adm_v, exp_oopsi4, chi_floor,
                              clean_e, clean_b, kappa_e, kappa_b, ch_speed,
                              q_em, q_psi, m, k, je, i);
      }
    });
  }

  if (do_x3) {
    par_for("maxwell_sbc_x3", DevExeSpace(), 0, nmb - 1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x3);
      if (IsOutflowType(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        MaxwellSommerfeldCell(u0_, u_rhs_, indcs, size, multi_d, three_d,
                              has_z4c, has_adm, z4c_v, adm_v, exp_oopsi4, chi_floor,
                              clean_e, clean_b, kappa_e, kappa_b, ch_speed,
                              q_em, q_psi, m, ks, j, i);
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x3);
      if (IsOutflowType(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        MaxwellSommerfeldCell(u0_, u_rhs_, indcs, size, multi_d, three_d,
                              has_z4c, has_adm, z4c_v, adm_v, exp_oopsi4, chi_floor,
                              clean_e, clean_b, kappa_e, kappa_b, ch_speed,
                              q_em, q_psi, m, ke, j, i);
      }
    });
  }

  return TaskStatus::complete;
}

} // namespace maxwell
