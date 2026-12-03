//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell_dec.cpp
//! \brief Staggered Discrete Exterior Calculus (DEC) / Constrained-Transport (CT) solver
//! for 3+1 curved-spacetime Maxwell equations (Einstein-Maxwell-Vlasov / EMV).
//!
//! Lattice & exact discrete conservation properties:
//!   - Densitized magnetic flux calB^d (`b_face`) and electric displacement flux calE^d
//!     (`e_face`) live on primal cell faces:
//!       x1f(m,k,j,i) at (x_{i-1/2}, y_j, z_k),
//!       x2f(m,k,j,i) at (x_i, y_{j-1/2}, z_k),
//!       x3f(m,k,j,i) at (x_i, y_j, z_{k-1/2}),
//!     matching `Particles::emv_jface` and `EsirkepovRayDeposit` 1-to-1.
//!   - Covariant electric 1-form frakE_k (`efld_edge`) and magnetizing 1-form H_k
//!     (`hfld_edge`) live on cell edges (`x1e`, `x2e`, `x3e`) and are synchronized across
//!     same-level and 2:1 AMR MeshBlock boundaries via `MeshBoundaryValuesFC` edge-flux
//!     averaging/restriction (`PackAndSendFluxFC` / `RecvAndUnpackFluxFC`).
//!   - Because discrete coboundaries satisfy d_2 d_1 == 0 identically on curved dynamic
//!     spacetimes and LLF Riemann jump stabilization resides strictly inside single-valued
//!     edge 1-forms:
//!       1) div_face(b_face) == 0 is preserved to machine roundoff (~1e-16) at every RK
//!          stage and across MPI / 2:1 AMR interfaces;
//!       2) d_t(div_face(e_face) - 4*pi*rho_Q) == 0 holds locally at every cell center
//!          whenever stage face currents `j_face` telescope the exact Esirkepov ray
//!          integral, eliminating Dedner Psi/Phi dominance near |Q|/M -> 1.

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <string>

#include "athena.hpp"
#include "globals.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "bvals/bvals.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "z4c/z4c.hpp"
#include "maxwell/maxwell.hpp"

#if MPI_PARALLEL_ENABLED
#include <mpi.h>
#endif

namespace maxwell {

namespace {

//----------------------------------------------------------------------------------------
//! 1D interpolation from integer grid m-2, m-1, m, m+1 to half-integer m - 1/2 (InterpM)
//! and from half-integer m-1, m, m+1, m+2 to integer m (InterpP).
//! Uses 4-point 4th-order stencil (-1, 7, 7, -1)/12 when ho == true, else 2-point (1,1)/2.
//! Note: D^+ InterpM == InterpP D^- identically, preserving curl(grad phi) == 0!
KOKKOS_INLINE_FUNCTION
Real Interp4(const Real fm1, const Real f0, const Real fp1, const Real fp2,
             const bool ho) {
  if (!ho) return 0.5 * (f0 + fp1);
  return (-fm1 + 7.0 * (f0 + fp1) - fp2) * (1.0 / 12.0);
}

KOKKOS_INLINE_FUNCTION
Real InterpX1M(const DvceArray4D<Real> &a, const int m, const int k, const int j,
               const int i, const bool ho) {
  return ho ? Interp4(a(m, k, j, i - 2), a(m, k, j, i - 1),
                      a(m, k, j, i),     a(m, k, j, i + 1), true)
            : 0.5 * (a(m, k, j, i - 1) + a(m, k, j, i));
}

KOKKOS_INLINE_FUNCTION
Real InterpX1P(const DvceArray4D<Real> &a, const int m, const int k, const int j,
               const int i, const bool ho) {
  return ho ? Interp4(a(m, k, j, i - 1), a(m, k, j, i),
                      a(m, k, j, i + 1), a(m, k, j, i + 2), true)
            : 0.5 * (a(m, k, j, i) + a(m, k, j, i + 1));
}

KOKKOS_INLINE_FUNCTION
Real InterpX2M(const DvceArray4D<Real> &a, const int m, const int k, const int j,
               const int i, const bool multi_d, const bool ho) {
  if (!multi_d) return a(m, k, j, i);
  return ho ? Interp4(a(m, k, j - 2, i), a(m, k, j - 1, i),
                      a(m, k, j, i),     a(m, k, j + 1, i), true)
            : 0.5 * (a(m, k, j - 1, i) + a(m, k, j, i));
}

KOKKOS_INLINE_FUNCTION
Real InterpX2P(const DvceArray4D<Real> &a, const int m, const int k, const int j,
               const int i, const bool multi_d, const bool ho) {
  if (!multi_d) return a(m, k, j, i);
  return ho ? Interp4(a(m, k, j - 1, i), a(m, k, j, i),
                      a(m, k, j + 1, i), a(m, k, j + 2, i), true)
            : 0.5 * (a(m, k, j, i) + a(m, k, j + 1, i));
}

KOKKOS_INLINE_FUNCTION
Real InterpX3M(const DvceArray4D<Real> &a, const int m, const int k, const int j,
               const int i, const bool three_d, const bool ho) {
  if (!three_d) return a(m, k, j, i);
  return ho ? Interp4(a(m, k - 2, j, i), a(m, k - 1, j, i),
                      a(m, k, j, i),     a(m, k + 1, j, i), true)
            : 0.5 * (a(m, k - 1, j, i) + a(m, k, j, i));
}

KOKKOS_INLINE_FUNCTION
Real InterpX3P(const DvceArray4D<Real> &a, const int m, const int k, const int j,
               const int i, const bool three_d, const bool ho) {
  if (!three_d) return a(m, k, j, i);
  return ho ? Interp4(a(m, k - 1, j, i), a(m, k, j, i),
                      a(m, k + 1, j, i), a(m, k + 2, j, i), true)
            : 0.5 * (a(m, k, j, i) + a(m, k + 1, j, i));
}

//----------------------------------------------------------------------------------------
//! Reconstructed jump U_R - U_L across cell interface m - 1/2 along x1, x2, or x3.
//!   - 4th-order mode (ho == true, ng >= 2): cubic-upwind jump (-U_{i+1}+3U_i-3U_{i-1}+U_{i-2})/6,
//!     which equals -(dx^3/6) d^3U/dx^3 on smooth waves (preserving O(dx^4) accuracy!)
//!     while strongly damping Nyquist (-1)^i checkerboard modes ((4/3)*(U_i - U_{i-1})).
//!   - 2nd-order mode (ho == false, ng >= 2): MC-limited PLM jump.
//!   - ng == 1 fallback: 1st-order jump U_i - U_{i-1}.
KOKKOS_INLINE_FUNCTION
Real MonCen(const Real dl, const Real dr) {
  if (dl * dr <= 0.0) return 0.0;
  const Real a = 2.0 * fmin(fabs(dl), fabs(dr));
  const Real b = 0.5 * fabs(dl + dr);
  return copysign(fmin(a, b), dl + dr);
}

KOKKOS_INLINE_FUNCTION
Real Jump1D(const Real um2, const Real um1, const Real u0, const Real up1,
            const bool has_ng2, const bool ho) {
  if (!has_ng2) return u0 - um1;
  if (ho) {
    return (-up1 + 3.0 * (u0 - um1) + um2) * (1.0 / 6.0);
  }
  const Real sl = MonCen(um1 - um2, u0 - um1);
  const Real sr = MonCen(u0 - um1, up1 - u0);
  const Real ul = um1 + 0.5 * sl;
  const Real ur = u0  - 0.5 * sr;
  return ur - ul;
}

KOKKOS_INLINE_FUNCTION
Real JumpX1(const DvceArray4D<Real> &a, const int m, const int k, const int j,
            const int i, const bool has_ng2, const bool ho) {
  if (!has_ng2) return a(m, k, j, i) - a(m, k, j, i - 1);
  return Jump1D(a(m, k, j, i - 2), a(m, k, j, i - 1),
                a(m, k, j, i),     a(m, k, j, i + 1), true, ho);
}

KOKKOS_INLINE_FUNCTION
Real JumpX2(const DvceArray4D<Real> &a, const int m, const int k, const int j,
            const int i, const bool multi_d, const bool has_ng2, const bool ho) {
  if (!multi_d) return 0.0;
  if (!has_ng2) return a(m, k, j, i) - a(m, k, j - 1, i);
  return Jump1D(a(m, k, j - 2, i), a(m, k, j - 1, i),
                a(m, k, j, i),     a(m, k, j + 1, i), true, ho);
}

KOKKOS_INLINE_FUNCTION
Real JumpX3(const DvceArray4D<Real> &a, const int m, const int k, const int j,
            const int i, const bool three_d, const bool has_ng2, const bool ho) {
  if (!three_d) return 0.0;
  if (!has_ng2) return a(m, k, j, i) - a(m, k - 1, j, i);
  return Jump1D(a(m, k - 2, j, i), a(m, k - 1, j, i),
                a(m, k, j, i),     a(m, k + 1, j, i), true, ho);
}

//----------------------------------------------------------------------------------------
//! Local 3+1 metric helper at cell (m, k, j, i) returning alpha, beta^a, physical
//! gamma_{ab}, and coordinate light speeds c_a = |alpha| sqrt(gamma^{aa}) + |beta^a|.
struct LocalMetric {
  Real alpha;
  Real inv_sqrt_gamma;
  Real beta_u[3];
  Real g_dd[3][3];
  Real c_max[3];
};

KOKKOS_INLINE_FUNCTION
LocalMetric LoadCellMetric(const bool has_z4c, const bool has_adm,
                           const z4c::Z4c::Z4c_vars &z4c_v,
                           const adm::ADM::ADM_vars &adm_v,
                           const Real exp_psi4, const Real exp_psi6,
                           const Real chi_floor,
                           const int m, const int k, const int j, const int i) {
  LocalMetric lm;
  if (has_z4c) {
    const Real gt_xx = z4c_v.g_dd(m, 0, 0, k, j, i);
    const Real gt_xy = z4c_v.g_dd(m, 0, 1, k, j, i);
    const Real gt_xz = z4c_v.g_dd(m, 0, 2, k, j, i);
    const Real gt_yy = z4c_v.g_dd(m, 1, 1, k, j, i);
    const Real gt_yz = z4c_v.g_dd(m, 1, 2, k, j, i);
    const Real gt_zz = z4c_v.g_dd(m, 2, 2, k, j, i);
    const Real det_gt = fmax(adm::SpatialDet(gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz),
                             1.0e-30);
    const Real chi_g = fmax(z4c_v.chi(m, k, j, i), chi_floor);
    const Real psi4 = pow(chi_g, exp_psi4);
    const Real sqrt_g = fmax(pow(chi_g, exp_psi6) * sqrt(det_gt), 1.0e-30);

    lm.alpha = z4c_v.alpha(m, k, j, i);
    lm.inv_sqrt_gamma = 1.0 / sqrt_g;
    lm.beta_u[0] = z4c_v.beta_u(m, 0, k, j, i);
    lm.beta_u[1] = z4c_v.beta_u(m, 1, k, j, i);
    lm.beta_u[2] = z4c_v.beta_u(m, 2, k, j, i);
    lm.g_dd[0][0] = psi4 * gt_xx; lm.g_dd[0][1] = psi4 * gt_xy; lm.g_dd[0][2] = psi4 * gt_xz;
    lm.g_dd[1][0] = psi4 * gt_xy; lm.g_dd[1][1] = psi4 * gt_yy; lm.g_dd[1][2] = psi4 * gt_yz;
    lm.g_dd[2][0] = psi4 * gt_xz; lm.g_dd[2][1] = psi4 * gt_yz; lm.g_dd[2][2] = psi4 * gt_zz;

    const Real oopsi4_det = 1.0 / fmax(psi4 * det_gt, 1.0e-30);
    const Real g11_u = (gt_yy * gt_zz - gt_yz * gt_yz) * oopsi4_det;
    const Real g22_u = (gt_xx * gt_zz - gt_xz * gt_xz) * oopsi4_det;
    const Real g33_u = (gt_xx * gt_yy - gt_xy * gt_xy) * oopsi4_det;
    const Real aabs = fabs(lm.alpha);
    lm.c_max[0] = aabs * sqrt(fmax(g11_u, 0.0)) + fabs(lm.beta_u[0]);
    lm.c_max[1] = aabs * sqrt(fmax(g22_u, 0.0)) + fabs(lm.beta_u[1]);
    lm.c_max[2] = aabs * sqrt(fmax(g33_u, 0.0)) + fabs(lm.beta_u[2]);
  } else if (has_adm) {
    const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
    const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
    const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
    const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
    const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
    const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
    const Real det_g = fmax(adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz), 1.0e-30);

    lm.alpha = adm_v.alpha(m, k, j, i);
    lm.inv_sqrt_gamma = 1.0 / sqrt(det_g);
    lm.beta_u[0] = adm_v.beta_u(m, 0, k, j, i);
    lm.beta_u[1] = adm_v.beta_u(m, 1, k, j, i);
    lm.beta_u[2] = adm_v.beta_u(m, 2, k, j, i);
    lm.g_dd[0][0] = gxx; lm.g_dd[0][1] = gxy; lm.g_dd[0][2] = gxz;
    lm.g_dd[1][0] = gxy; lm.g_dd[1][1] = gyy; lm.g_dd[1][2] = gyz;
    lm.g_dd[2][0] = gxz; lm.g_dd[2][1] = gyz; lm.g_dd[2][2] = gzz;

    const Real inv_det = 1.0 / det_g;
    const Real g11_u = (gyy * gzz - gyz * gyz) * inv_det;
    const Real g22_u = (gxx * gzz - gxz * gxz) * inv_det;
    const Real g33_u = (gxx * gyy - gxy * gxy) * inv_det;
    const Real aabs = fabs(lm.alpha);
    lm.c_max[0] = aabs * sqrt(fmax(g11_u, 0.0)) + fabs(lm.beta_u[0]);
    lm.c_max[1] = aabs * sqrt(fmax(g22_u, 0.0)) + fabs(lm.beta_u[1]);
    lm.c_max[2] = aabs * sqrt(fmax(g33_u, 0.0)) + fabs(lm.beta_u[2]);
  } else {
    lm.alpha = 1.0;
    lm.inv_sqrt_gamma = 1.0;
    lm.beta_u[0] = 0.0; lm.beta_u[1] = 0.0; lm.beta_u[2] = 0.0;
    lm.g_dd[0][0] = 1.0; lm.g_dd[0][1] = 0.0; lm.g_dd[0][2] = 0.0;
    lm.g_dd[1][0] = 0.0; lm.g_dd[1][1] = 1.0; lm.g_dd[1][2] = 0.0;
    lm.g_dd[2][0] = 0.0; lm.g_dd[2][1] = 0.0; lm.g_dd[2][2] = 1.0;
    lm.c_max[0] = 1.0; lm.c_max[1] = 1.0; lm.c_max[2] = 1.0;
  }
  return lm;
}

KOKKOS_INLINE_FUNCTION
bool IsDecOutflow(const BoundaryFlag bf) {
  return bf == BoundaryFlag::outflow
      || bf == BoundaryFlag::diode
      || bf == BoundaryFlag::vacuum;
}

KOKKOS_INLINE_FUNCTION
Real ExtrapFace1D(const DvceArray4D<Real> &f, const int ord,
                  const int m, const int k, const int j, const int i,
                  const int oz, const int oy, const int ox, const int delta) {
  const Real f0 = f(m, k, j, i);
  if (ord <= 1) return f0;
  const Real f1 = f(m, k + oz, j + oy, i + ox);
  const Real d = static_cast<Real>(delta);
  if (ord == 2) return f0 + d * (f0 - f1);
  const Real f2 = f(m, k + 2 * oz, j + 2 * oy, i + 2 * ox);
  if (ord == 3) {
    return 0.5 * (f0 * (1.0 + d) * (2.0 + d)
                  + d * (f2 + d * f2 - 2.0 * f1 * (2.0 + d)));
  }
  const Real f3 = f(m, k + 3 * oz, j + 3 * oy, i + 3 * ox);
  return (-3.0 * f1 * d * (2.0 + d) * (3.0 + d)
          + f0 * (1.0 + d) * (2.0 + d) * (3.0 + d)
          + d * (1.0 + d) * (-f3 * (2.0 + d) + 3.0 * f2 * (3.0 + d))) / 6.0;
}

KOKKOS_INLINE_FUNCTION
Real DecPowR(const Real r, const Real q) {
  if (q == 0.0) return 1.0;
  if (q == 1.0) return r;
  if (q == 2.0) return r * r;
  return pow(r, q);
}

KOKKOS_INLINE_FUNCTION
Real DecLagrangeWeight(const int p, const int s, const int g) {
  Real w = 1.0;
  for (int l = 0; l < p; ++l) {
    if (l == s) continue;
    w *= static_cast<Real>(g + l) / static_cast<Real>(l - s);
  }
  return w;
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::EnsureDecBuffers
//! \brief Allocate or resize staggered face/edge fields and FC boundary handlers.

void Maxwell::EnsureDecBuffers() {
  if (!opt.dec_staggered) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int ng = indcs.ng;
  const int nmb = std::max(pmy_pack->nmb_thispack, pm->nmb_maxperrank);
  const int n1 = indcs.nx1 + 2 * ng;
  const int n2 = (indcs.nx2 > 1) ? (indcs.nx2 + 2 * ng) : 1;
  const int n3 = (indcs.nx3 > 1) ? (indcs.nx3 + 2 * ng) : 1;

  auto realloc_face = [&](DvceFaceFld4D<Real> &f) {
    if (f.x1f.extent_int(0) < nmb || f.x1f.extent_int(3) != n1 + 1 ||
        f.x1f.extent_int(2) != n2 || f.x1f.extent_int(1) != n3) {
      Kokkos::realloc(f.x1f, nmb, n3, n2, n1 + 1);
      Kokkos::realloc(f.x2f, nmb, n3, n2 + 1, n1);
      Kokkos::realloc(f.x3f, nmb, n3 + 1, n2, n1);
      Kokkos::deep_copy(DevExeSpace(), f.x1f, 0.0);
      Kokkos::deep_copy(DevExeSpace(), f.x2f, 0.0);
      Kokkos::deep_copy(DevExeSpace(), f.x3f, 0.0);
    }
  };

  realloc_face(e_face);
  realloc_face(b_face);
  realloc_face(e_face_1);
  realloc_face(b_face_1);
  realloc_face(e_face_old);
  realloc_face(b_face_old);
  realloc_face(j_face);

  if (efld_edge.x1e.extent_int(0) < nmb || efld_edge.x1e.extent_int(3) != n1 ||
      efld_edge.x1e.extent_int(2) != n2 + 1 || efld_edge.x1e.extent_int(1) != n3 + 1) {
    Kokkos::realloc(efld_edge.x1e, nmb, n3 + 1, n2 + 1, n1);
    Kokkos::realloc(efld_edge.x2e, nmb, n3 + 1, n2, n1 + 1);
    Kokkos::realloc(efld_edge.x3e, nmb, n3, n2 + 1, n1 + 1);
    Kokkos::realloc(hfld_edge.x1e, nmb, n3 + 1, n2 + 1, n1);
    Kokkos::realloc(hfld_edge.x2e, nmb, n3 + 1, n2, n1 + 1);
    Kokkos::realloc(hfld_edge.x3e, nmb, n3, n2 + 1, n1 + 1);
    Kokkos::deep_copy(DevExeSpace(), efld_edge.x1e, 0.0);
    Kokkos::deep_copy(DevExeSpace(), efld_edge.x2e, 0.0);
    Kokkos::deep_copy(DevExeSpace(), efld_edge.x3e, 0.0);
    Kokkos::deep_copy(DevExeSpace(), hfld_edge.x1e, 0.0);
    Kokkos::deep_copy(DevExeSpace(), hfld_edge.x2e, 0.0);
    Kokkos::deep_copy(DevExeSpace(), hfld_edge.x3e, 0.0);
  }

  if (pm->multilevel) {
    const int cn1 = indcs.cnx1 + 2 * ng;
    const int cn2 = (indcs.cnx2 > 1) ? (indcs.cnx2 + 2 * ng) : 1;
    const int cn3 = (indcs.cnx3 > 1) ? (indcs.cnx3 + 2 * ng) : 1;
    auto realloc_cface = [&](DvceFaceFld4D<Real> &cf) {
      if (cf.x1f.extent_int(0) < nmb || cf.x1f.extent_int(3) != cn1 + 1 ||
          cf.x1f.extent_int(2) != cn2 || cf.x1f.extent_int(1) != cn3) {
        Kokkos::realloc(cf.x1f, nmb, cn3, cn2, cn1 + 1);
        Kokkos::realloc(cf.x2f, nmb, cn3, cn2 + 1, cn1);
        Kokkos::realloc(cf.x3f, nmb, cn3 + 1, cn2, cn1);
        Kokkos::deep_copy(DevExeSpace(), cf.x1f, 0.0);
        Kokkos::deep_copy(DevExeSpace(), cf.x2f, 0.0);
        Kokkos::deep_copy(DevExeSpace(), cf.x3f, 0.0);
      }
    };
    realloc_cface(coarse_e_face);
    realloc_cface(coarse_b_face);
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::InitDecFromCellCentered
//! \brief Initialize staggered `e_face` and `b_face` on active + ghost faces from cell-
//! centered `u0` (whose ghosts have already been synchronized).

void Maxwell::InitDecFromCellCentered() {
  if (!opt.dec_staggered) return;
  EnsureDecBuffers();
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int ng = indcs.ng;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const bool ho = (fd_ng >= 3 && ng >= 2);

  auto u = u0;
  auto ef = e_face;
  auto bf = b_face;

  par_for("maxwell_dec_init_x1f", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    ef.x1f(m, k, j, i) = ho
        ? Interp4(u(m, I_EM_EX, k, j, i - 2), u(m, I_EM_EX, k, j, i - 1),
                  u(m, I_EM_EX, k, j, i),     u(m, I_EM_EX, k, j, i + 1), true)
        : 0.5 * (u(m, I_EM_EX, k, j, i - 1) + u(m, I_EM_EX, k, j, i));
    bf.x1f(m, k, j, i) = ho
        ? Interp4(u(m, I_EM_BX, k, j, i - 2), u(m, I_EM_BX, k, j, i - 1),
                  u(m, I_EM_BX, k, j, i),     u(m, I_EM_BX, k, j, i + 1), true)
        : 0.5 * (u(m, I_EM_BX, k, j, i - 1) + u(m, I_EM_BX, k, j, i));
  });

  par_for("maxwell_dec_init_x2f", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    if (!multi_d) {
      ef.x2f(m, k, j, i) = u(m, I_EM_EY, k, 0, i);
      bf.x2f(m, k, j, i) = u(m, I_EM_BY, k, 0, i);
    } else {
      ef.x2f(m, k, j, i) = ho
          ? Interp4(u(m, I_EM_EY, k, j - 2, i), u(m, I_EM_EY, k, j - 1, i),
                    u(m, I_EM_EY, k, j, i),     u(m, I_EM_EY, k, j + 1, i), true)
          : 0.5 * (u(m, I_EM_EY, k, j - 1, i) + u(m, I_EM_EY, k, j, i));
      bf.x2f(m, k, j, i) = ho
          ? Interp4(u(m, I_EM_BY, k, j - 2, i), u(m, I_EM_BY, k, j - 1, i),
                    u(m, I_EM_BY, k, j, i),     u(m, I_EM_BY, k, j + 1, i), true)
          : 0.5 * (u(m, I_EM_BY, k, j - 1, i) + u(m, I_EM_BY, k, j, i));
    }
  });

  par_for("maxwell_dec_init_x3f", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    if (!three_d) {
      ef.x3f(m, k, j, i) = u(m, I_EM_EZ, 0, j, i);
      bf.x3f(m, k, j, i) = u(m, I_EM_BZ, 0, j, i);
    } else {
      ef.x3f(m, k, j, i) = ho
          ? Interp4(u(m, I_EM_EZ, k - 2, j, i), u(m, I_EM_EZ, k - 1, j, i),
                    u(m, I_EM_EZ, k, j, i),     u(m, I_EM_EZ, k + 1, j, i), true)
          : 0.5 * (u(m, I_EM_EZ, k - 1, j, i) + u(m, I_EM_EZ, k, j, i));
      bf.x3f(m, k, j, i) = ho
          ? Interp4(u(m, I_EM_BZ, k - 2, j, i), u(m, I_EM_BZ, k - 1, j, i),
                    u(m, I_EM_BZ, k, j, i),     u(m, I_EM_BZ, k + 1, j, i), true)
          : 0.5 * (u(m, I_EM_BZ, k - 1, j, i) + u(m, I_EM_BZ, k, j, i));
    }
  });

  // Average shared active faces across same-level and coarse-fine neighbors so initial
  // interpolated faces agree bit-for-bit on shared boundaries.
  {
    const bool saved_j = j_face_ready_;
    auto jf = j_face;
    Kokkos::deep_copy(DevExeSpace(), jf.x1f, ef.x1f);
    Kokkos::deep_copy(DevExeSpace(), jf.x2f, ef.x2f);
    Kokkos::deep_copy(DevExeSpace(), jf.x3f, ef.x3f);
    SyncCurrentFaces();
    Kokkos::deep_copy(DevExeSpace(), ef.x1f, jf.x1f);
    Kokkos::deep_copy(DevExeSpace(), ef.x2f, jf.x2f);
    Kokkos::deep_copy(DevExeSpace(), ef.x3f, jf.x3f);

    Kokkos::deep_copy(DevExeSpace(), jf.x1f, bf.x1f);
    Kokkos::deep_copy(DevExeSpace(), jf.x2f, bf.x2f);
    Kokkos::deep_copy(DevExeSpace(), jf.x3f, bf.x3f);
    SyncCurrentFaces();
    Kokkos::deep_copy(DevExeSpace(), bf.x1f, jf.x1f);
    Kokkos::deep_copy(DevExeSpace(), bf.x2f, jf.x2f);
    Kokkos::deep_copy(DevExeSpace(), bf.x3f, jf.x3f);

    Kokkos::deep_copy(DevExeSpace(), jf.x1f, 0.0);
    Kokkos::deep_copy(DevExeSpace(), jf.x2f, 0.0);
    Kokkos::deep_copy(DevExeSpace(), jf.x3f, 0.0);
    j_face_ready_ = saved_j;
  }

  dec_faces_initialized_ = true;
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::SyncCellFromFaces
//! \brief Synchronize cell-averaged `u0` (Ex..Bz, Psi=0, Phi=0) from `(e_face, b_face)`.

void Maxwell::SyncCellFromFaces(bool active_only) {
  if (!opt.dec_staggered) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int ng = indcs.ng;
  const int il = active_only ? indcs.is : 0;
  const int iu = active_only ? indcs.ie : (indcs.nx1 + 2 * ng - 1);
  const int jl = active_only ? indcs.js : 0;
  const int ju = active_only ? indcs.je : ((indcs.nx2 > 1) ? (indcs.nx2 + 2 * ng - 1) : 0);
  const int kl = active_only ? indcs.ks : 0;
  const int ku = active_only ? indcs.ke : ((indcs.nx3 > 1) ? (indcs.nx3 + 2 * ng - 1) : 0);
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;

  auto u = u0;
  auto ef = e_face;
  auto bf = b_face;

  par_for("maxwell_dec_sync_cc", DevExeSpace(), 0, nmb1, kl, ku, jl, ju, il, iu,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    u(m, I_EM_EX, k, j, i) = 0.5 * (ef.x1f(m, k, j, i) + ef.x1f(m, k, j, i + 1));
    u(m, I_EM_EY, k, j, i) = multi_d
        ? 0.5 * (ef.x2f(m, k, j, i) + ef.x2f(m, k, j + 1, i))
        : ef.x2f(m, k, 0, i);
    u(m, I_EM_EZ, k, j, i) = three_d
        ? 0.5 * (ef.x3f(m, k, j, i) + ef.x3f(m, k + 1, j, i))
        : ef.x3f(m, 0, j, i);

    u(m, I_EM_BX, k, j, i) = 0.5 * (bf.x1f(m, k, j, i) + bf.x1f(m, k, j, i + 1));
    u(m, I_EM_BY, k, j, i) = multi_d
        ? 0.5 * (bf.x2f(m, k, j, i) + bf.x2f(m, k, j + 1, i))
        : bf.x2f(m, k, 0, i);
    u(m, I_EM_BZ, k, j, i) = three_d
        ? 0.5 * (bf.x3f(m, k, j, i) + bf.x3f(m, k + 1, j, i))
        : bf.x3f(m, 0, j, i);

    u(m, I_EM_PSI, k, j, i) = 0.0;
    u(m, I_EM_PHI, k, j, i) = 0.0;
  });
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ZeroCurrentFaces
//! \brief Zero staggered face-current register `j_face` and mark it active.

void Maxwell::ZeroCurrentFaces() {
  EnsureDecBuffers();
  Kokkos::deep_copy(DevExeSpace(), j_face.x1f, 0.0);
  Kokkos::deep_copy(DevExeSpace(), j_face.x2f, 0.0);
  Kokkos::deep_copy(DevExeSpace(), j_face.x3f, 0.0);
  j_face_ready_ = true;
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::SyncCurrentFaces
//! \brief Ensure shared active MeshBlock faces of `j_face` agree bit-for-bit across
//! same-level neighbors (via commutative IEEE-754 0.5*(a+b) averaging) and 2:1 coarse-
//! fine neighbors (via area-weighted fine-to-coarse restriction).

void Maxwell::SyncCurrentFaces() {
  if (!opt.dec_staggered) return;
  EnsureDecBuffers();
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int ng = indcs.ng;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  const int nmb1 = nmb - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;

  auto jf = j_face;
  auto nghbr = pmy_pack->pmb->nghbr.d_view;
  auto mblev = pmy_pack->pmb->mb_lev.d_view;

  // Allocate temporary 4-component CC exchange scratch in dec_proj_work (exact nemj=4)
  const int nmb_alloc = std::max(nmb, pm->nmb_maxperrank);
  const int n1 = indcs.nx1 + 2 * ng;
  const int n2 = (indcs.nx2 > 1) ? (indcs.nx2 + 2 * ng) : 1;
  const int n3 = (indcs.nx3 > 1) ? (indcs.nx3 + 2 * ng) : 1;
  if (dec_proj_work.extent_int(0) < nmb_alloc || dec_proj_work.extent_int(1) != nemj ||
      dec_proj_work.extent_int(4) != n1) {
    Kokkos::realloc(dec_proj_work, nmb_alloc, nemj, n3, n2, n1);
  }
  if (pm->multilevel) {
    const int cn1 = indcs.cnx1 + 2 * ng;
    const int cn2 = (indcs.cnx2 > 1) ? (indcs.cnx2 + 2 * ng) : 1;
    const int cn3 = (indcs.cnx3 > 1) ? (indcs.cnx3 + 2 * ng) : 1;
    if (coarse_dec_proj.extent_int(0) < nmb_alloc || coarse_dec_proj.extent_int(1) != nemj ||
        coarse_dec_proj.extent_int(4) != cn1) {
      Kokkos::realloc(coarse_dec_proj, nmb_alloc, nemj, cn3, cn2, cn1);
    }
  }

  DvceArray5D<Real> &wk = dec_proj_work;
  DvceArray5D<Real> &cwk = coarse_dec_proj;

  // Pass 1: same-level shared face averaging for x1f (slots 0,1) and x2f (slots 2,3)
  Kokkos::deep_copy(DevExeSpace(), wk, 0.0);
  par_for("maxwell_jfsync_pack12", DevExeSpace(), 0, nmb1, ks, ke, js, je,
  KOKKOS_LAMBDA(const int m, const int k, const int j) {
    wk(m, 0, k, j, is) = jf.x1f(m, k, j, is);
    wk(m, 1, k, j, ie) = jf.x1f(m, k, j, ie + 1);
  });
  if (multi_d) {
    par_for("maxwell_jfsync_pack2", DevExeSpace(), 0, nmb1, ks, ke, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      wk(m, 2, k, js, i) = jf.x2f(m, k, js, i);
      wk(m, 3, k, je, i) = jf.x2f(m, k, je + 1, i);
    });
  }
  (void) pbval_j->InitRecv(nemj);
  (void) pbval_j->PackAndSendCC(wk, cwk);
  (void) pbval_j->ClearSend();
  (void) pbval_j->ClearRecv();
  (void) pbval_j->RecvAndUnpackCC(wk, cwk);

  par_for("maxwell_jfsync_avg1", DevExeSpace(), 0, nmb1, ks, ke, js, je,
  KOKKOS_LAMBDA(const int m, const int k, const int j) {
    // Neighbor 0 = inner_x1 same-level, Neighbor 4 = outer_x1 same-level
    if (nghbr(m, 0).gid >= 0 && nghbr(m, 0).lev == mblev(m)) {
      jf.x1f(m, k, j, is) = 0.5 * (jf.x1f(m, k, j, is) + wk(m, 1, k, j, is - 1));
    }
    if (nghbr(m, 4).gid >= 0 && nghbr(m, 4).lev == mblev(m)) {
      jf.x1f(m, k, j, ie + 1) = 0.5 * (jf.x1f(m, k, j, ie + 1) + wk(m, 0, k, j, ie + 1));
    }
  });
  if (multi_d) {
    par_for("maxwell_jfsync_avg2", DevExeSpace(), 0, nmb1, ks, ke, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      // Neighbor 8 = inner_x2 same-level, Neighbor 12 = outer_x2 same-level
      if (nghbr(m, 8).gid >= 0 && nghbr(m, 8).lev == mblev(m)) {
        jf.x2f(m, k, js, i) = 0.5 * (jf.x2f(m, k, js, i) + wk(m, 3, k, js - 1, i));
      }
      if (nghbr(m, 12).gid >= 0 && nghbr(m, 12).lev == mblev(m)) {
        jf.x2f(m, k, je + 1, i) = 0.5 * (jf.x2f(m, k, je + 1, i) + wk(m, 2, k, je + 1, i));
      }
    });
  }

  // Pass 2: same-level shared face averaging for x3f (slots 0,1) in 3D
  if (three_d) {
    Kokkos::deep_copy(DevExeSpace(), wk, 0.0);
    par_for("maxwell_jfsync_pack3", DevExeSpace(), 0, nmb1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      wk(m, 0, ks, j, i) = jf.x3f(m, ks, j, i);
      wk(m, 1, ke, j, i) = jf.x3f(m, ke + 1, j, i);
    });
    (void) pbval_j->InitRecv(nemj);
    (void) pbval_j->PackAndSendCC(wk, cwk);
    (void) pbval_j->ClearSend();
    (void) pbval_j->ClearRecv();
    (void) pbval_j->RecvAndUnpackCC(wk, cwk);

    par_for("maxwell_jfsync_avg3", DevExeSpace(), 0, nmb1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      // Neighbor 24 = inner_x3 same-level, Neighbor 28 = outer_x3 same-level
      if (nghbr(m, 24).gid >= 0 && nghbr(m, 24).lev == mblev(m)) {
        jf.x3f(m, ks, j, i) = 0.5 * (jf.x3f(m, ks, j, i) + wk(m, 1, ks - 1, j, i));
      }
      if (nghbr(m, 28).gid >= 0 && nghbr(m, 28).lev == mblev(m)) {
        jf.x3f(m, ke + 1, j, i) = 0.5 * (jf.x3f(m, ke + 1, j, i) + wk(m, 0, ke + 1, j, i));
      }
    });
  }

  // Pass 3: 2:1 fine-to-coarse boundary restriction onto coarse active faces
  if (pm->multilevel) {
    const int nx1 = indcs.nx1;
    const int nx2 = indcs.nx2;
    const int nx3 = indcs.nx3;
    DvceArray5D<Real> bx1("dec_jbx1", nmb_alloc, 1, nx3, nx2, 2);
    DvceArray5D<Real> bx2("dec_jbx2", nmb_alloc, 1, nx3, 2, nx1);
    DvceArray5D<Real> bx3("dec_jbx3", nmb_alloc, 1, 2, nx2, nx1);
    // Note: PackAndSendBndryFluxCC expects (m, v, side, k-ks, j-js) layout!
    Kokkos::realloc(bx1, nmb_alloc, 1, 2, nx3, nx2);
    Kokkos::realloc(bx2, nmb_alloc, 1, 2, nx3, nx1);
    Kokkos::realloc(bx3, nmb_alloc, 1, 2, nx2, nx1);

    par_for("maxwell_jfsync_bflx1", DevExeSpace(), 0, nmb1, ks, ke, js, je,
    KOKKOS_LAMBDA(const int m, const int k, const int j) {
      bx1(m, 0, 0, k - ks, j - js) = jf.x1f(m, k, j, is);
      bx1(m, 0, 1, k - ks, j - js) = jf.x1f(m, k, j, ie + 1);
    });
    if (multi_d) {
      par_for("maxwell_jfsync_bflx2", DevExeSpace(), 0, nmb1, ks, ke, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int i) {
        bx2(m, 0, 0, k - ks, i - is) = jf.x2f(m, k, js, i);
        bx2(m, 0, 1, k - ks, i - is) = jf.x2f(m, k, je + 1, i);
      });
    }
    if (three_d) {
      par_for("maxwell_jfsync_bflx3", DevExeSpace(), 0, nmb1, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int j, const int i) {
        bx3(m, 0, 0, j - js, i - is) = jf.x3f(m, ks, j, i);
        bx3(m, 0, 1, j - js, i - is) = jf.x3f(m, ke + 1, j, i);
      });
    }

    RefluxCurrentBoundary(bx1, bx2, bx3);

    par_for("maxwell_jfsync_ubflx1", DevExeSpace(), 0, nmb1, ks, ke, js, je,
    KOKKOS_LAMBDA(const int m, const int k, const int j) {
      jf.x1f(m, k, j, is)     = bx1(m, 0, 0, k - ks, j - js);
      jf.x1f(m, k, j, ie + 1) = bx1(m, 0, 1, k - ks, j - js);
    });
    if (multi_d) {
      par_for("maxwell_jfsync_ubflx2", DevExeSpace(), 0, nmb1, ks, ke, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int i) {
        jf.x2f(m, k, js, i)     = bx2(m, 0, 0, k - ks, i - is);
        jf.x2f(m, k, je + 1, i) = bx2(m, 0, 1, k - ks, i - is);
      });
    }
    if (three_d) {
      par_for("maxwell_jfsync_ubflx3", DevExeSpace(), 0, nmb1, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int j, const int i) {
        jf.x3f(m, ks, j, i)     = bx3(m, 0, 0, j - js, i - is);
        jf.x3f(m, ke + 1, j, i) = bx3(m, 0, 1, j - js, i - is);
      });
    }
  }

  j_face_ready_ = true;
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ComputeDecEdges
//! \brief Compute curved-spacetime edge 1-forms `efld_edge` (frakE_k) and `hfld_edge`
//! (H_k) from staggered `(e_face, b_face)` and stage metric, including 4th-order / PLM
//! LLF Riemann jump stabilization strictly inside single-valued edge 1-forms.

void Maxwell::ComputeDecEdges() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int ng = indcs.ng;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const bool has_ng2 = (ng >= 2);
  const bool ho = (fd_ng >= 3 && ng >= 2);

  const bool has_z4c = (pmy_pack->pz4c != nullptr);
  const bool has_adm = (!has_z4c && pmy_pack->padm != nullptr);
  z4c::Z4c::Z4c_vars z4c_v;
  Real exp_psi4 = -1.0, exp_psi6 = -1.5, chi_floor = 1.0e-30;
  if (has_z4c) {
    z4c_v = pmy_pack->pz4c->z4c;
    const Real cpp = pmy_pack->pz4c->opt.chi_psi_power;
    exp_psi4 = 4.0 / cpp;
    exp_psi6 = 6.0 / cpp;
    chi_floor = std::max(pmy_pack->pz4c->opt.chi_div_floor, static_cast<Real>(1.0e-30));
  }
  adm::ADM::ADM_vars adm_v;
  if (has_adm) {
    adm_v = pmy_pack->padm->adm;
  }

  auto ef = e_face;
  auto bf = b_face;
  auto ee = efld_edge;
  auto he = hfld_edge;

  const Real w_1d = 0.5 * opt.dec_upwind;
  const Real w_2d = 0.25 * opt.dec_upwind;

  // ---- Edge x1e(m, k, j, i) at (x_i, y_{j-1/2}, z_{k-1/2}): active in 2D/3D
  if (multi_d) {
    const int ke_e1 = three_d ? (ke + 1) : ke;
    const Real w_e1 = three_d ? w_2d : w_1d;
    par_for("maxwell_dec_x1e", DevExeSpace(), 0, nmb1, ks, ke_e1, js, je + 1, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      // Average metric over cells meeting at (x_i, y_{j-1/2}, z_{k-1/2})
      Real alp = 1.0, isg = 1.0;
      Real b_u[3] = {0.0, 0.0, 0.0};
      Real g1[3] = {1.0, 0.0, 0.0};
      Real c2 = 1.0, c3 = 1.0;
      if (has_z4c || has_adm) {
        alp = 0.0; isg = 0.0;
        g1[0] = 0.0; g1[1] = 0.0; g1[2] = 0.0;
        c2 = 0.0; c3 = 0.0;
        const int nk_av = three_d ? 2 : 1;
        const Real wt = three_d ? 0.25 : 0.5;
        for (int dk = 0; dk < nk_av; ++dk) {
          const int kk = three_d ? (k - 1 + dk) : k;
          for (int dj = 0; dj < 2; ++dj) {
            const LocalMetric lm = LoadCellMetric(
                has_z4c, has_adm, z4c_v, adm_v, exp_psi4, exp_psi6, chi_floor,
                m, kk, j - 1 + dj, i);
            alp += wt * lm.alpha;
            isg += wt * lm.inv_sqrt_gamma;
            for (int d = 0; d < 3; ++d) {
              b_u[d] += wt * lm.beta_u[d];
              g1[d]  += wt * lm.g_dd[0][d];
            }
            c2 += wt * lm.c_max[1];
            c3 += wt * lm.c_max[2];
          }
        }
      }

      // Staggered face fields interpolated symmetrically to (x_i, y_{j-1/2}, z_{k-1/2}):
      // x2f is at (x_i, y_{j-1/2}, z_k) -> interpolate only in z!
      // x3f is at (x_i, y_j, z_{k-1/2}) -> interpolate only in y!
      // x1f is at (x_{i-1/2}, y_j, z_k) -> interpolate in x (+1/2), y (-1/2), z (-1/2)!
      const Real E2 = InterpX3M(ef.x2f, m, k, j, i, three_d, ho);
      const Real B2 = InterpX3M(bf.x2f, m, k, j, i, three_d, ho);
      const Real E3 = InterpX2M(ef.x3f, m, k, j, i, true, ho);
      const Real B3 = InterpX2M(bf.x3f, m, k, j, i, true, ho);

      Real E1 = 0.0, B1 = 0.0;
      if (g1[0] != 0.0) {
        if (!three_d) {
          const Real e1_jm = InterpX1P(ef.x1f, m, k, j - 1, i, ho);
          const Real e1_jp = InterpX1P(ef.x1f, m, k, j,     i, ho);
          const Real b1_jm = InterpX1P(bf.x1f, m, k, j - 1, i, ho);
          const Real b1_jp = InterpX1P(bf.x1f, m, k, j,     i, ho);
          if (ho) {
            const Real e1_jm2 = InterpX1P(ef.x1f, m, k, j - 2, i, true);
            const Real e1_jp2 = InterpX1P(ef.x1f, m, k, j + 1, i, true);
            const Real b1_jm2 = InterpX1P(bf.x1f, m, k, j - 2, i, true);
            const Real b1_jp2 = InterpX1P(bf.x1f, m, k, j + 1, i, true);
            E1 = Interp4(e1_jm2, e1_jm, e1_jp, e1_jp2, true);
            B1 = Interp4(b1_jm2, b1_jm, b1_jp, b1_jp2, true);
          } else {
            E1 = 0.5 * (e1_jm + e1_jp);
            B1 = 0.5 * (b1_jm + b1_jp);
          }
        } else if (!ho) {
          E1 = 0.25 * (InterpX1P(ef.x1f, m, k - 1, j - 1, i, false) +
                       InterpX1P(ef.x1f, m, k - 1, j,     i, false) +
                       InterpX1P(ef.x1f, m, k,     j - 1, i, false) +
                       InterpX1P(ef.x1f, m, k,     j,     i, false));
          B1 = 0.25 * (InterpX1P(bf.x1f, m, k - 1, j - 1, i, false) +
                       InterpX1P(bf.x1f, m, k - 1, j,     i, false) +
                       InterpX1P(bf.x1f, m, k,     j - 1, i, false) +
                       InterpX1P(bf.x1f, m, k,     j,     i, false));
        } else {
          Real ez[4], bz[4];
          for (int s = 0; s < 4; ++s) {
            const int kk = k - 2 + s;
            ez[s] = Interp4(InterpX1P(ef.x1f, m, kk, j - 2, i, true),
                            InterpX1P(ef.x1f, m, kk, j - 1, i, true),
                            InterpX1P(ef.x1f, m, kk, j,     i, true),
                            InterpX1P(ef.x1f, m, kk, j + 1, i, true), true);
            bz[s] = Interp4(InterpX1P(bf.x1f, m, kk, j - 2, i, true),
                            InterpX1P(bf.x1f, m, kk, j - 1, i, true),
                            InterpX1P(bf.x1f, m, kk, j,     i, true),
                            InterpX1P(bf.x1f, m, kk, j + 1, i, true), true);
          }
          E1 = Interp4(ez[0], ez[1], ez[2], ez[3], true);
          B1 = Interp4(bz[0], bz[1], bz[2], bz[3], true);
        }
      }

      const Real fac = alp * isg;
      Real frakE1 = fac * (g1[0] * E1 + g1[1] * E2 + g1[2] * E3)
                  + (b_u[1] * B3 - b_u[2] * B2);
      Real H1     = fac * (g1[0] * B1 + g1[1] * B2 + g1[2] * B3)
                  - (b_u[1] * E3 - b_u[2] * E2);

      if (w_e1 != 0.0) {
        const Real dB3_y = JumpX2(bf.x3f, m, k, j, i, true, has_ng2, ho);
        const Real dE3_y = JumpX2(ef.x3f, m, k, j, i, true, has_ng2, ho);
        frakE1 += w_e1 * c2 * dB3_y;
        H1     -= w_e1 * c2 * dE3_y;
        if (three_d) {
          const Real dB2_z = JumpX3(bf.x2f, m, k, j, i, true, has_ng2, ho);
          const Real dE2_z = JumpX3(ef.x2f, m, k, j, i, true, has_ng2, ho);
          frakE1 -= w_e1 * c3 * dB2_z;
          H1     += w_e1 * c3 * dE2_z;
        }
      }

      ee.x1e(m, k, j, i) = frakE1;
      he.x1e(m, k, j, i) = H1;
    });
  }

  // ---- Edge x2e(m, k, j, i) at (x_{i-1/2}, y_j, z_{k-1/2}): active in 1D/2D/3D
  {
    const int ke_e2 = three_d ? (ke + 1) : ke;
    const Real w_e2 = three_d ? w_2d : w_1d;
    par_for("maxwell_dec_x2e", DevExeSpace(), 0, nmb1, ks, ke_e2, js, je, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      Real alp = 1.0, isg = 1.0;
      Real b_u[3] = {0.0, 0.0, 0.0};
      Real g2[3] = {0.0, 1.0, 0.0};
      Real c1 = 1.0, c3 = 1.0;
      if (has_z4c || has_adm) {
        alp = 0.0; isg = 0.0;
        g2[0] = 0.0; g2[1] = 0.0; g2[2] = 0.0;
        c1 = 0.0; c3 = 0.0;
        const int nk_av = three_d ? 2 : 1;
        const Real wt = three_d ? 0.25 : 0.5;
        for (int dk = 0; dk < nk_av; ++dk) {
          const int kk = three_d ? (k - 1 + dk) : k;
          for (int di = 0; di < 2; ++di) {
            const LocalMetric lm = LoadCellMetric(
                has_z4c, has_adm, z4c_v, adm_v, exp_psi4, exp_psi6, chi_floor,
                m, kk, j, i - 1 + di);
            alp += wt * lm.alpha;
            isg += wt * lm.inv_sqrt_gamma;
            for (int d = 0; d < 3; ++d) {
              b_u[d] += wt * lm.beta_u[d];
              g2[d]  += wt * lm.g_dd[1][d];
            }
            c1 += wt * lm.c_max[0];
            c3 += wt * lm.c_max[2];
          }
        }
      }

      // x1f is at (x_{i-1/2}, y_j, z_k) -> interpolate only in z!
      // x3f is at (x_i, y_j, z_{k-1/2}) -> interpolate only in x!
      // x2f is at (x_i, y_{j-1/2}, z_k) -> interpolate in x (-1/2), y (+1/2), z (-1/2)!
      const Real E1 = InterpX3M(ef.x1f, m, k, j, i, three_d, ho);
      const Real B1 = InterpX3M(bf.x1f, m, k, j, i, three_d, ho);
      const Real E3 = InterpX1M(ef.x3f, m, k, j, i, ho);
      const Real B3 = InterpX1M(bf.x3f, m, k, j, i, ho);

      Real E2 = 0.0, B2 = 0.0;
      if (!multi_d) {
        E2 = InterpX1M(ef.x2f, m, k, 0, i, ho);
        B2 = InterpX1M(bf.x2f, m, k, 0, i, ho);
      } else if (!three_d) {
        if (!ho) {
          E2 = 0.5 * (InterpX1M(ef.x2f, m, k, j,     i, false) +
                      InterpX1M(ef.x2f, m, k, j + 1, i, false));
          B2 = 0.5 * (InterpX1M(bf.x2f, m, k, j,     i, false) +
                      InterpX1M(bf.x2f, m, k, j + 1, i, false));
        } else {
          E2 = Interp4(InterpX1M(ef.x2f, m, k, j - 1, i, true),
                       InterpX1M(ef.x2f, m, k, j,     i, true),
                       InterpX1M(ef.x2f, m, k, j + 1, i, true),
                       InterpX1M(ef.x2f, m, k, j + 2, i, true), true);
          B2 = Interp4(InterpX1M(bf.x2f, m, k, j - 1, i, true),
                       InterpX1M(bf.x2f, m, k, j,     i, true),
                       InterpX1M(bf.x2f, m, k, j + 1, i, true),
                       InterpX1M(bf.x2f, m, k, j + 2, i, true), true);
        }
      } else if (!ho) {
        E2 = 0.25 * (InterpX1M(ef.x2f, m, k - 1, j,     i, false) +
                     InterpX1M(ef.x2f, m, k - 1, j + 1, i, false) +
                     InterpX1M(ef.x2f, m, k,     j,     i, false) +
                     InterpX1M(ef.x2f, m, k,     j + 1, i, false));
        B2 = 0.25 * (InterpX1M(bf.x2f, m, k - 1, j,     i, false) +
                     InterpX1M(bf.x2f, m, k - 1, j + 1, i, false) +
                     InterpX1M(bf.x2f, m, k,     j,     i, false) +
                     InterpX1M(bf.x2f, m, k,     j + 1, i, false));
      } else {
        Real ez[4], bz[4];
        for (int s = 0; s < 4; ++s) {
          const int kk = k - 2 + s;
          ez[s] = Interp4(InterpX1M(ef.x2f, m, kk, j - 1, i, true),
                          InterpX1M(ef.x2f, m, kk, j,     i, true),
                          InterpX1M(ef.x2f, m, kk, j + 1, i, true),
                          InterpX1M(ef.x2f, m, kk, j + 2, i, true), true);
          bz[s] = Interp4(InterpX1M(bf.x2f, m, kk, j - 1, i, true),
                          InterpX1M(bf.x2f, m, kk, j,     i, true),
                          InterpX1M(bf.x2f, m, kk, j + 1, i, true),
                          InterpX1M(bf.x2f, m, kk, j + 2, i, true), true);
        }
        E2 = Interp4(ez[0], ez[1], ez[2], ez[3], true);
        B2 = Interp4(bz[0], bz[1], bz[2], bz[3], true);
      }

      const Real fac = alp * isg;
      Real frakE2 = fac * (g2[0] * E1 + g2[1] * E2 + g2[2] * E3)
                  + (b_u[2] * B1 - b_u[0] * B3);
      Real H2     = fac * (g2[0] * B1 + g2[1] * B2 + g2[2] * B3)
                  - (b_u[2] * E1 - b_u[0] * E3);

      if (w_e2 != 0.0) {
        const Real dB3_x = JumpX1(bf.x3f, m, k, j, i, has_ng2, ho);
        const Real dE3_x = JumpX1(ef.x3f, m, k, j, i, has_ng2, ho);
        frakE2 -= w_e2 * c1 * dB3_x;
        H2     += w_e2 * c1 * dE3_x;
        if (three_d) {
          const Real dB1_z = JumpX3(bf.x1f, m, k, j, i, true, has_ng2, ho);
          const Real dE1_z = JumpX3(ef.x1f, m, k, j, i, true, has_ng2, ho);
          frakE2 += w_e2 * c3 * dB1_z;
          H2     -= w_e2 * c3 * dE1_z;
        }
      }

      ee.x2e(m, k, j, i) = frakE2;
      he.x2e(m, k, j, i) = H2;
    });
  }

  // ---- Edge x3e(m, k, j, i) at (x_{i-1/2}, y_{j-1/2}, z_k): active in 1D/2D/3D
  {
    const int je_e3 = multi_d ? (je + 1) : je;
    const Real w_e3 = multi_d ? w_2d : w_1d;
    par_for("maxwell_dec_x3e", DevExeSpace(), 0, nmb1, ks, ke, js, je_e3, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      Real alp = 1.0, isg = 1.0;
      Real b_u[3] = {0.0, 0.0, 0.0};
      Real g3[3] = {0.0, 0.0, 1.0};
      Real c1 = 1.0, c2 = 1.0;
      if (has_z4c || has_adm) {
        alp = 0.0; isg = 0.0;
        g3[0] = 0.0; g3[1] = 0.0; g3[2] = 0.0;
        c1 = 0.0; c2 = 0.0;
        const int nj_av = multi_d ? 2 : 1;
        const Real wt = multi_d ? 0.25 : 0.5;
        for (int dj = 0; dj < nj_av; ++dj) {
          const int jj = multi_d ? (j - 1 + dj) : j;
          for (int di = 0; di < 2; ++di) {
            const LocalMetric lm = LoadCellMetric(
                has_z4c, has_adm, z4c_v, adm_v, exp_psi4, exp_psi6, chi_floor,
                m, k, jj, i - 1 + di);
            alp += wt * lm.alpha;
            isg += wt * lm.inv_sqrt_gamma;
            for (int d = 0; d < 3; ++d) {
              b_u[d] += wt * lm.beta_u[d];
              g3[d]  += wt * lm.g_dd[2][d];
            }
            c1 += wt * lm.c_max[0];
            c2 += wt * lm.c_max[1];
          }
        }
      }

      // x1f is at (x_{i-1/2}, y_j, z_k) -> interpolate only in y!
      // x2f is at (x_i, y_{j-1/2}, z_k) -> interpolate only in x!
      // x3f is at (x_i, y_j, z_{k-1/2}) -> interpolate in x (-1/2), y (-1/2), z (+1/2)!
      const Real E1 = InterpX2M(ef.x1f, m, k, j, i, multi_d, ho);
      const Real B1 = InterpX2M(bf.x1f, m, k, j, i, multi_d, ho);
      const Real E2 = InterpX1M(ef.x2f, m, k, j, i, ho);
      const Real B2 = InterpX1M(bf.x2f, m, k, j, i, ho);

      Real E3 = 0.0, B3 = 0.0;
      if (!multi_d) {
        E3 = InterpX1M(ef.x3f, m, 0, 0, i, ho);
        B3 = InterpX1M(bf.x3f, m, 0, 0, i, ho);
      } else if (!three_d) {
        if (!ho) {
          E3 = 0.5 * (InterpX1M(ef.x3f, m, 0, j - 1, i, false) +
                      InterpX1M(ef.x3f, m, 0, j,     i, false));
          B3 = 0.5 * (InterpX1M(bf.x3f, m, 0, j - 1, i, false) +
                      InterpX1M(bf.x3f, m, 0, j,     i, false));
        } else {
          E3 = Interp4(InterpX1M(ef.x3f, m, 0, j - 2, i, true),
                       InterpX1M(ef.x3f, m, 0, j - 1, i, true),
                       InterpX1M(ef.x3f, m, 0, j,     i, true),
                       InterpX1M(ef.x3f, m, 0, j + 1, i, true), true);
          B3 = Interp4(InterpX1M(bf.x3f, m, 0, j - 2, i, true),
                       InterpX1M(bf.x3f, m, 0, j - 1, i, true),
                       InterpX1M(bf.x3f, m, 0, j,     i, true),
                       InterpX1M(bf.x3f, m, 0, j + 1, i, true), true);
        }
      } else if (!ho) {
        E3 = 0.25 * (InterpX1M(ef.x3f, m, k,     j - 1, i, false) +
                     InterpX1M(ef.x3f, m, k,     j,     i, false) +
                     InterpX1M(ef.x3f, m, k + 1, j - 1, i, false) +
                     InterpX1M(ef.x3f, m, k + 1, j,     i, false));
        B3 = 0.25 * (InterpX1M(bf.x3f, m, k,     j - 1, i, false) +
                     InterpX1M(bf.x3f, m, k,     j,     i, false) +
                     InterpX1M(bf.x3f, m, k + 1, j - 1, i, false) +
                     InterpX1M(bf.x3f, m, k + 1, j,     i, false));
      } else {
        Real ez[4], bz[4];
        for (int s = 0; s < 4; ++s) {
          const int kk = k - 1 + s;
          ez[s] = Interp4(InterpX1M(ef.x3f, m, kk, j - 2, i, true),
                          InterpX1M(ef.x3f, m, kk, j - 1, i, true),
                          InterpX1M(ef.x3f, m, kk, j,     i, true),
                          InterpX1M(ef.x3f, m, kk, j + 1, i, true), true);
          bz[s] = Interp4(InterpX1M(bf.x3f, m, kk, j - 2, i, true),
                          InterpX1M(bf.x3f, m, kk, j - 1, i, true),
                          InterpX1M(bf.x3f, m, kk, j,     i, true),
                          InterpX1M(bf.x3f, m, kk, j + 1, i, true), true);
        }
        E3 = Interp4(ez[0], ez[1], ez[2], ez[3], true);
        B3 = Interp4(bz[0], bz[1], bz[2], bz[3], true);
      }

      const Real fac = alp * isg;
      Real frakE3 = fac * (g3[0] * E1 + g3[1] * E2 + g3[2] * E3)
                  + (b_u[0] * B2 - b_u[1] * B1);
      Real H3     = fac * (g3[0] * B1 + g3[1] * B2 + g3[2] * B3)
                  - (b_u[0] * E2 - b_u[1] * E1);

      if (w_e3 != 0.0) {
        const Real dB2_x = JumpX1(bf.x2f, m, k, j, i, has_ng2, ho);
        const Real dE2_x = JumpX1(ef.x2f, m, k, j, i, has_ng2, ho);
        frakE3 += w_e3 * c1 * dB2_x;
        H3     -= w_e3 * c1 * dE2_x;
        if (multi_d) {
          const Real dB1_y = JumpX2(bf.x1f, m, k, j, i, true, has_ng2, ho);
          const Real dE1_y = JumpX2(ef.x1f, m, k, j, i, true, has_ng2, ho);
          frakE3 -= w_e3 * c2 * dB1_y;
          H3     += w_e3 * c2 * dE1_y;
        }
      }

      ee.x3e(m, k, j, i) = frakE3;
      he.x3e(m, k, j, i) = H3;
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ApplyDecSommerfeldEdges
//! \brief Outgoing Silver-Muller / LLF absorbing radiation BC on physical outflow domain
//! edges (`efld_edge`, `hfld_edge`), preserving exact interior div_h B == 0 and
//! div_h E == 4*pi*rho_Q while absorbing outgoing waves and keeping static 1/r^q Coulomb
//! fields reflectionless.

void Maxwell::ApplyDecSommerfeldEdges() {
  if (!opt.dec_staggered || !opt.sommerfeld) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &mb_bcs = pmy_pack->pmb->mb_bcs;
  auto &size = pmy_pack->pmb->mb_size;
  const bool user_sbc = opt.user_Sbc;

  auto is_som = [&](BoundaryFlag bf) {
    return IsDecOutflow(bf) || (bf == BoundaryFlag::user && user_sbc);
  };
  const bool do_x1 = is_som(pm->mesh_bcs[BoundaryFace::inner_x1]) ||
                     is_som(pm->mesh_bcs[BoundaryFace::outer_x1]);
  const bool do_x2 = pm->multi_d && (is_som(pm->mesh_bcs[BoundaryFace::inner_x2]) ||
                                     is_som(pm->mesh_bcs[BoundaryFace::outer_x2]));
  const bool do_x3 = pm->three_d && (is_som(pm->mesh_bcs[BoundaryFace::inner_x3]) ||
                                     is_som(pm->mesh_bcs[BoundaryFace::outer_x3]));
  if (!do_x1 && !do_x2 && !do_x3) return;

  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const Real q_em = opt.sommerfeld_power;

  auto ef = e_face;
  auto bf = b_face;
  auto ee = efld_edge;
  auto he = hfld_edge;

  // On physical outflow faces, enforce Silver-Muller outgoing impedance relation on the
  // dynamic (non-monopole) tangential fields using 1-point 1/r^q asymptotic exterior
  // reference so static 1/r^2 Coulomb fields have zero jump while outgoing radiation
  // passes cleanly without incoming reflection.
  if (do_x1) {
    const int je_e3 = multi_d ? (je + 1) : je;
    const int ke_e2 = three_d ? (ke + 1) : ke;
    par_for("maxwell_dec_sbc_x1_e3", DevExeSpace(), 0, nmb1, ks, ke, js, je_e3,
    KOKKOS_LAMBDA(const int m, const int k, const int j) {
      const RegionSize &sz = size.d_view(m);
      const Real y = multi_d ? LeftEdgeX(j - js, nx2, sz.x2min, sz.x2max) : 0.0;
      const Real z = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;

      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x1);
      if (IsDecOutflow(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        const Real x_in  = CellCenterX(0,  nx1, sz.x1min, sz.x1max);
        const Real x_ext = CellCenterX(-1, nx1, sz.x1min, sz.x1max);
        const Real r_in  = sqrt(fmax(x_in*x_in + y*y + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x_ext*x_ext + y*y + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B2_in = bf.x2f(m, k, j, is);
        const Real E2_in = ef.x2f(m, k, j, is);
        const Real E3_in = InterpX2M(ef.x3f, m, k, j, is, multi_d, false);
        const Real B3_in = InterpX2M(bf.x3f, m, k, j, is, multi_d, false);
        ee.x3e(m, k, j, is) = 0.5 * (1.0 + fall) * E3_in + 0.5 * B2_in;
        he.x3e(m, k, j, is) = 0.5 * B3_in - 0.5 * (1.0 - fall) * E2_in;
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x1);
      if (IsDecOutflow(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        const Real x_in  = CellCenterX(nx1 - 1, nx1, sz.x1min, sz.x1max);
        const Real x_ext = CellCenterX(nx1,     nx1, sz.x1min, sz.x1max);
        const Real r_in  = sqrt(fmax(x_in*x_in + y*y + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x_ext*x_ext + y*y + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B2_in = bf.x2f(m, k, j, ie);
        const Real E2_in = ef.x2f(m, k, j, ie);
        const Real E3_in = InterpX2M(ef.x3f, m, k, j, ie, multi_d, false);
        const Real B3_in = InterpX2M(bf.x3f, m, k, j, ie, multi_d, false);
        ee.x3e(m, k, j, ie + 1) = 0.5 * (1.0 + fall) * E3_in - 0.5 * B2_in;
        he.x3e(m, k, j, ie + 1) = 0.5 * B3_in + 0.5 * (1.0 - fall) * E2_in;
      }
    });

    par_for("maxwell_dec_sbc_x1_e2", DevExeSpace(), 0, nmb1, ks, ke_e2, js, je,
    KOKKOS_LAMBDA(const int m, const int k, const int j) {
      const RegionSize &sz = size.d_view(m);
      const Real y = multi_d ? CellCenterX(j - js, nx2, sz.x2min, sz.x2max) : 0.0;
      const Real z = three_d ? LeftEdgeX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;

      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x1);
      if (IsDecOutflow(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        const Real x_in  = CellCenterX(0,  nx1, sz.x1min, sz.x1max);
        const Real x_ext = CellCenterX(-1, nx1, sz.x1min, sz.x1max);
        const Real r_in  = sqrt(fmax(x_in*x_in + y*y + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x_ext*x_ext + y*y + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B3_in = bf.x3f(m, k, j, is);
        const Real E3_in = ef.x3f(m, k, j, is);
        const Real E2_in = InterpX3M(ef.x2f, m, k, j, is, three_d, false);
        const Real B2_in = InterpX3M(bf.x2f, m, k, j, is, three_d, false);
        ee.x2e(m, k, j, is) = 0.5 * (1.0 + fall) * E2_in - 0.5 * B3_in;
        he.x2e(m, k, j, is) = 0.5 * B2_in + 0.5 * (1.0 - fall) * E3_in;
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x1);
      if (IsDecOutflow(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        const Real x_in  = CellCenterX(nx1 - 1, nx1, sz.x1min, sz.x1max);
        const Real x_ext = CellCenterX(nx1,     nx1, sz.x1min, sz.x1max);
        const Real r_in  = sqrt(fmax(x_in*x_in + y*y + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x_ext*x_ext + y*y + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B3_in = bf.x3f(m, k, j, ie);
        const Real E3_in = ef.x3f(m, k, j, ie);
        const Real E2_in = InterpX3M(ef.x2f, m, k, j, ie, three_d, false);
        const Real B2_in = InterpX3M(bf.x2f, m, k, j, ie, three_d, false);
        ee.x2e(m, k, j, ie + 1) = 0.5 * (1.0 + fall) * E2_in + 0.5 * B3_in;
        he.x2e(m, k, j, ie + 1) = 0.5 * B2_in - 0.5 * (1.0 - fall) * E3_in;
      }
    });
  }

  if (do_x2) {
    const int ke_e1 = three_d ? (ke + 1) : ke;
    par_for("maxwell_dec_sbc_x2_e1", DevExeSpace(), 0, nmb1, ks, ke_e1, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      const RegionSize &sz = size.d_view(m);
      const Real x = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
      const Real z = three_d ? LeftEdgeX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;

      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x2);
      if (IsDecOutflow(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        const Real y_in  = CellCenterX(0,  nx2, sz.x2min, sz.x2max);
        const Real y_ext = CellCenterX(-1, nx2, sz.x2min, sz.x2max);
        const Real r_in  = sqrt(fmax(x*x + y_in*y_in + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y_ext*y_ext + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B3_in = bf.x3f(m, k, js, i);
        const Real E3_in = ef.x3f(m, k, js, i);
        const Real E1_in = InterpX1P(ef.x1f, m, three_d ? fmin(k, ke) : 0, js, i, false);
        const Real B1_in = InterpX1P(bf.x1f, m, three_d ? fmin(k, ke) : 0, js, i, false);
        ee.x1e(m, k, js, i) = 0.5 * (1.0 + fall) * E1_in + 0.5 * B3_in;
        he.x1e(m, k, js, i) = 0.5 * B1_in - 0.5 * (1.0 - fall) * E3_in;
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x2);
      if (IsDecOutflow(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        const Real y_in  = CellCenterX(nx2 - 1, nx2, sz.x2min, sz.x2max);
        const Real y_ext = CellCenterX(nx2,     nx2, sz.x2min, sz.x2max);
        const Real r_in  = sqrt(fmax(x*x + y_in*y_in + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y_ext*y_ext + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B3_in = bf.x3f(m, k, je, i);
        const Real E3_in = ef.x3f(m, k, je, i);
        const Real E1_in = InterpX1P(ef.x1f, m, three_d ? fmin(k, ke) : 0, je, i, false);
        const Real B1_in = InterpX1P(bf.x1f, m, three_d ? fmin(k, ke) : 0, je, i, false);
        ee.x1e(m, k, je + 1, i) = 0.5 * (1.0 + fall) * E1_in - 0.5 * B3_in;
        he.x1e(m, k, je + 1, i) = 0.5 * B1_in + 0.5 * (1.0 - fall) * E3_in;
      }
    });

    par_for("maxwell_dec_sbc_x2_e3", DevExeSpace(), 0, nmb1, ks, ke, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      const RegionSize &sz = size.d_view(m);
      const Real x = LeftEdgeX(i - is, nx1, sz.x1min, sz.x1max);
      const Real z = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;

      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x2);
      if (IsDecOutflow(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        const Real y_in  = CellCenterX(0,  nx2, sz.x2min, sz.x2max);
        const Real y_ext = CellCenterX(-1, nx2, sz.x2min, sz.x2max);
        const Real r_in  = sqrt(fmax(x*x + y_in*y_in + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y_ext*y_ext + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B1_in = bf.x1f(m, k, js, i);
        const Real E1_in = ef.x1f(m, k, js, i);
        const Real E3_in = InterpX1M(ef.x3f, m, k, js, i, false);
        const Real B3_in = InterpX1M(bf.x3f, m, k, js, i, false);
        ee.x3e(m, k, js, i) = 0.5 * (1.0 + fall) * E3_in - 0.5 * B1_in;
        he.x3e(m, k, js, i) = 0.5 * B3_in + 0.5 * (1.0 - fall) * E1_in;
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x2);
      if (IsDecOutflow(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        const Real y_in  = CellCenterX(nx2 - 1, nx2, sz.x2min, sz.x2max);
        const Real y_ext = CellCenterX(nx2,     nx2, sz.x2min, sz.x2max);
        const Real r_in  = sqrt(fmax(x*x + y_in*y_in + z*z, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y_ext*y_ext + z*z, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B1_in = bf.x1f(m, k, je, i);
        const Real E1_in = ef.x1f(m, k, je, i);
        const Real E3_in = InterpX1M(ef.x3f, m, k, je, i, false);
        const Real B3_in = InterpX1M(bf.x3f, m, k, je, i, false);
        ee.x3e(m, k, je + 1, i) = 0.5 * (1.0 + fall) * E3_in + 0.5 * B1_in;
        he.x3e(m, k, je + 1, i) = 0.5 * B3_in - 0.5 * (1.0 - fall) * E1_in;
      }
    });
  }

  if (do_x3) {
    par_for("maxwell_dec_sbc_x3_e1", DevExeSpace(), 0, nmb1, js, je + 1, is, ie,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      const RegionSize &sz = size.d_view(m);
      const Real x = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
      const Real y = LeftEdgeX(j - js, nx2, sz.x2min, sz.x2max);

      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x3);
      if (IsDecOutflow(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        const Real z_in  = CellCenterX(0,  nx3, sz.x3min, sz.x3max);
        const Real z_ext = CellCenterX(-1, nx3, sz.x3min, sz.x3max);
        const Real r_in  = sqrt(fmax(x*x + y*y + z_in*z_in, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y*y + z_ext*z_ext, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B2_in = bf.x2f(m, ks, j, i);
        const Real E2_in = ef.x2f(m, ks, j, i);
        const Real E1_in = InterpX1P(ef.x1f, m, ks, fmin(j, je), i, false);
        const Real B1_in = InterpX1P(bf.x1f, m, ks, fmin(j, je), i, false);
        ee.x1e(m, ks, j, i) = 0.5 * (1.0 + fall) * E1_in - 0.5 * B2_in;
        he.x1e(m, ks, j, i) = 0.5 * B1_in + 0.5 * (1.0 - fall) * E2_in;
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x3);
      if (IsDecOutflow(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        const Real z_in  = CellCenterX(nx3 - 1, nx3, sz.x3min, sz.x3max);
        const Real z_ext = CellCenterX(nx3,     nx3, sz.x3min, sz.x3max);
        const Real r_in  = sqrt(fmax(x*x + y*y + z_in*z_in, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y*y + z_ext*z_ext, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B2_in = bf.x2f(m, ke, j, i);
        const Real E2_in = ef.x2f(m, ke, j, i);
        const Real E1_in = InterpX1P(ef.x1f, m, ke, fmin(j, je), i, false);
        const Real B1_in = InterpX1P(bf.x1f, m, ke, fmin(j, je), i, false);
        ee.x1e(m, ke + 1, j, i) = 0.5 * (1.0 + fall) * E1_in + 0.5 * B2_in;
        he.x1e(m, ke + 1, j, i) = 0.5 * B1_in - 0.5 * (1.0 - fall) * E2_in;
      }
    });

    par_for("maxwell_dec_sbc_x3_e2", DevExeSpace(), 0, nmb1, js, je, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      const RegionSize &sz = size.d_view(m);
      const Real x = LeftEdgeX(i - is, nx1, sz.x1min, sz.x1max);
      const Real y = CellCenterX(j - js, nx2, sz.x2min, sz.x2max);

      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x3);
      if (IsDecOutflow(b_in) || (b_in == BoundaryFlag::user && user_sbc)) {
        const Real z_in  = CellCenterX(0,  nx3, sz.x3min, sz.x3max);
        const Real z_ext = CellCenterX(-1, nx3, sz.x3min, sz.x3max);
        const Real r_in  = sqrt(fmax(x*x + y*y + z_in*z_in, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y*y + z_ext*z_ext, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B1_in = bf.x1f(m, ks, j, i);
        const Real E1_in = ef.x1f(m, ks, j, i);
        const Real E2_in = InterpX1M(ef.x2f, m, ks, j, i, false);
        const Real B2_in = InterpX1M(bf.x2f, m, ks, j, i, false);
        ee.x2e(m, ks, j, i) = 0.5 * (1.0 + fall) * E2_in + 0.5 * B1_in;
        he.x2e(m, ks, j, i) = 0.5 * B2_in - 0.5 * (1.0 - fall) * E1_in;
      }
      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x3);
      if (IsDecOutflow(b_out) || (b_out == BoundaryFlag::user && user_sbc)) {
        const Real z_in  = CellCenterX(nx3 - 1, nx3, sz.x3min, sz.x3max);
        const Real z_ext = CellCenterX(nx3,     nx3, sz.x3min, sz.x3max);
        const Real r_in  = sqrt(fmax(x*x + y*y + z_in*z_in, 1.0e-30));
        const Real r_ext = sqrt(fmax(x*x + y*y + z_ext*z_ext, 1.0e-30));
        const Real fall = DecPowR(r_in / r_ext, q_em);
        const Real B1_in = bf.x1f(m, ke, j, i);
        const Real E1_in = ef.x1f(m, ke, j, i);
        const Real E2_in = InterpX1M(ef.x2f, m, ke, j, i, false);
        const Real B2_in = InterpX1M(bf.x2f, m, ke, j, i, false);
        ee.x2e(m, ke + 1, j, i) = 0.5 * (1.0 + fall) * E2_in - 0.5 * B1_in;
        he.x2e(m, ke + 1, j, i) = 0.5 * B2_in + 0.5 * (1.0 - fall) * E1_in;
      }
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::SendEdge / RecvEdge
//! \brief Synchronize edge 1-forms `efld_edge` and `hfld_edge` across same-level and
//! 2:1 fine-coarse MeshBlock boundaries via `MeshBoundaryValuesFC`.

TaskStatus Maxwell::SendEdge(Driver *pdrive, int stage) {
  if (!opt.dec_staggered || !opt.evolve) return TaskStatus::complete;
  edge_b_unpacked_ = false;
  edge_e_unpacked_ = false;
  TaskStatus ts = pbval_b->PackAndSendFluxFC(efld_edge);
  if (ts != TaskStatus::complete) return ts;
  return pbval_e->PackAndSendFluxFC(hfld_edge);
}

TaskStatus Maxwell::RecvEdge(Driver *pdrive, int stage) {
  if (!opt.dec_staggered || !opt.evolve) return TaskStatus::complete;
  if (!edge_b_unpacked_) {
    TaskStatus ts = pbval_b->RecvAndUnpackFluxFC(efld_edge);
    if (ts != TaskStatus::complete) return ts;
    edge_b_unpacked_ = true;
  }
  if (!edge_e_unpacked_) {
    TaskStatus ts = pbval_e->RecvAndUnpackFluxFC(hfld_edge);
    if (ts != TaskStatus::complete) return ts;
    edge_e_unpacked_ = true;
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::UpdateDecFaces
//! \brief Exact 2S-RK staggered curl update for `b_face` (-curl_edge(efld_edge)) and
//! `e_face` (+curl_edge(hfld_edge) - 4*pi*j_face).

void Maxwell::UpdateDecFaces(Driver *pdriver, int stage) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;

  const Real gam0 = pdriver->gam0[stage - 1];
  const Real gam1 = pdriver->gam1[stage - 1];
  const Real beta_dt = pdriver->beta[stage - 1] * pm->dt;
  const Real four_pi = 4.0 * M_PI;

  auto &mbsize = pmy_pack->pmb->mb_size;
  auto ef0 = e_face;
  auto ef1 = e_face_1;
  auto bf0 = b_face;
  auto bf1 = b_face_1;
  auto ee = efld_edge;
  auto he = hfld_edge;
  auto jf = j_face;
  auto uj = u_j;

  // Determine whether `j_face` has been populated directly (via ZeroCurrentFaces /
  // SyncCurrentFaces or non-zero ray deposit) or if fallback interpolation from `u_j`
  // should be used (e.g., standalone analytical / B-spline current sources).
  bool use_jface = j_face_ready_;
  if (!use_jface) {
    Real max_jf = 0.0;
    const int ntot1 = static_cast<int>(jf.x1f.size());
    auto j1 = jf.x1f;
    auto j2 = jf.x2f;
    auto j3 = jf.x3f;
    Kokkos::parallel_reduce("maxwell_dec_chk_jf",
                            Kokkos::RangePolicy<>(DevExeSpace(), 0, ntot1),
    KOKKOS_LAMBDA(const int idx, Real &lmax) {
      lmax = fmax(lmax, fabs(j1.data()[idx]));
    }, Kokkos::Max<Real>(max_jf));
    if (max_jf == 0.0) {
      const int ntot2 = static_cast<int>(jf.x2f.size());
      Kokkos::parallel_reduce("maxwell_dec_chk_jf2",
                              Kokkos::RangePolicy<>(DevExeSpace(), 0, ntot2),
      KOKKOS_LAMBDA(const int idx, Real &lmax) {
        lmax = fmax(lmax, fabs(j2.data()[idx]));
      }, Kokkos::Max<Real>(max_jf));
    }
    if (max_jf == 0.0) {
      const int ntot3 = static_cast<int>(jf.x3f.size());
      Kokkos::parallel_reduce("maxwell_dec_chk_jf3",
                              Kokkos::RangePolicy<>(DevExeSpace(), 0, ntot3),
      KOKKOS_LAMBDA(const int idx, Real &lmax) {
        lmax = fmax(lmax, fabs(j3.data()[idx]));
      }, Kokkos::Max<Real>(max_jf));
    }
#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, &max_jf, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif
    use_jface = (max_jf > 0.0);
  }

  // ---- x1f update: k in [ks, ke], j in [js, je], i in [is, ie+1]
  par_for("maxwell_dec_rk_x1f", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    Real curl_e = 0.0, curl_h = 0.0;
    if (multi_d) {
      const Real idx2 = 1.0 / mbsize.d_view(m).dx2;
      curl_e += (ee.x3e(m, k, j + 1, i) - ee.x3e(m, k, j, i)) * idx2;
      curl_h += (he.x3e(m, k, j + 1, i) - he.x3e(m, k, j, i)) * idx2;
    }
    if (three_d) {
      const Real idx3 = 1.0 / mbsize.d_view(m).dx3;
      curl_e -= (ee.x2e(m, k + 1, j, i) - ee.x2e(m, k, j, i)) * idx3;
      curl_h -= (he.x2e(m, k + 1, j, i) - he.x2e(m, k, j, i)) * idx3;
    }
    const Real jx = use_jface ? jf.x1f(m, k, j, i)
                              : 0.5 * (uj(m, I_EMJ_JX, k, j, i - 1) + uj(m, I_EMJ_JX, k, j, i));
    bf0.x1f(m, k, j, i) = gam0 * bf0.x1f(m, k, j, i) + gam1 * bf1.x1f(m, k, j, i)
                        - beta_dt * curl_e;
    ef0.x1f(m, k, j, i) = gam0 * ef0.x1f(m, k, j, i) + gam1 * ef1.x1f(m, k, j, i)
                        + beta_dt * (curl_h - four_pi * jx);
  });

  // ---- x2f update: k in [ks, ke], j in [js, je+1], i in [is, ie]
  par_for("maxwell_dec_rk_x2f", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real idx1 = 1.0 / mbsize.d_view(m).dx1;
    Real curl_e = -(ee.x3e(m, k, j, i + 1) - ee.x3e(m, k, j, i)) * idx1;
    Real curl_h = -(he.x3e(m, k, j, i + 1) - he.x3e(m, k, j, i)) * idx1;
    if (three_d) {
      const Real idx3 = 1.0 / mbsize.d_view(m).dx3;
      curl_e += (ee.x1e(m, k + 1, j, i) - ee.x1e(m, k, j, i)) * idx3;
      curl_h += (he.x1e(m, k + 1, j, i) - he.x1e(m, k, j, i)) * idx3;
    }
    const Real jy = use_jface ? jf.x2f(m, k, j, i)
        : (multi_d ? 0.5 * (uj(m, I_EMJ_JY, k, j - 1, i) + uj(m, I_EMJ_JY, k, j, i))
                   : uj(m, I_EMJ_JY, k, 0, i));
    bf0.x2f(m, k, j, i) = gam0 * bf0.x2f(m, k, j, i) + gam1 * bf1.x2f(m, k, j, i)
                        - beta_dt * curl_e;
    ef0.x2f(m, k, j, i) = gam0 * ef0.x2f(m, k, j, i) + gam1 * ef1.x2f(m, k, j, i)
                        + beta_dt * (curl_h - four_pi * jy);
  });

  // ---- x3f update: k in [ks, ke+1], j in [js, je], i in [is, ie]
  par_for("maxwell_dec_rk_x3f", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real idx1 = 1.0 / mbsize.d_view(m).dx1;
    Real curl_e = (ee.x2e(m, k, j, i + 1) - ee.x2e(m, k, j, i)) * idx1;
    Real curl_h = (he.x2e(m, k, j, i + 1) - he.x2e(m, k, j, i)) * idx1;
    if (multi_d) {
      const Real idx2 = 1.0 / mbsize.d_view(m).dx2;
      curl_e -= (ee.x1e(m, k, j + 1, i) - ee.x1e(m, k, j, i)) * idx2;
      curl_h -= (he.x1e(m, k, j + 1, i) - he.x1e(m, k, j, i)) * idx2;
    }
    const Real jz = use_jface ? jf.x3f(m, k, j, i)
        : (three_d ? 0.5 * (uj(m, I_EMJ_JZ, k - 1, j, i) + uj(m, I_EMJ_JZ, k, j, i))
                   : uj(m, I_EMJ_JZ, 0, j, i));
    bf0.x3f(m, k, j, i) = gam0 * bf0.x3f(m, k, j, i) + gam1 * bf1.x3f(m, k, j, i)
                        - beta_dt * curl_e;
    ef0.x3f(m, k, j, i) = gam0 * ef0.x3f(m, k, j, i) + gam1 * ef1.x3f(m, k, j, i)
                        + beta_dt * (curl_h - four_pi * jz);
  });
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ApplyDecFaceBCs
//! \brief Apply physical BCs to `(ef, bf)` on either the fine or coarse mesh:
//!   - `reflect`: exact polar-vector parities for `ef` (normal odd / 0 on mirror,
//!     tangential even) and axial-pseudovector parities for `bf` (normal even,
//!     tangential odd);
//!   - `outflow`/`diode`/`vacuum`: polynomial extrapolation (or 1/r^q `ghost_falloff`)
//!     on tangential faces, and exact divergence-free ghost marching on normal `bf` faces
//!     in multi-D (polynomial / 1/r^q on `ef` and 1D `bf`);
//!   - `inflow`: constant inflow states from `pbval_u->u_in`.

void Maxwell::ApplyDecFaceBCs(DvceFaceFld4D<Real> &ef, DvceFaceFld4D<Real> &bf,
                              bool coarse) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &mb_bcs = pmy_pack->pmb->mb_bcs;
  auto &size = pmy_pack->pmb->mb_size;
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
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;

  const int ord1 = std::min(opt.extrap_order, nx1);
  const int ord2 = std::min(opt.extrap_order, nx2);
  const int ord3 = std::min(opt.extrap_order, nx3);
  const bool falloff = opt.ghost_falloff;
  const Real q_em = opt.sommerfeld_power;

  // ---- x1 physical boundaries
  if (pm->mesh_bcs[BoundaryFace::inner_x1] != BoundaryFlag::periodic &&
      pm->mesh_bcs[BoundaryFace::inner_x1] != BoundaryFlag::shear_periodic) {
    par_for("maxwell_dec_bc_x1_tan", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j) {
      const RegionSize &sz = size.d_view(m);
      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x1);
      if (b_in == BoundaryFlag::reflect) {
        ef.x1f(m, k, j, is) = 0.0;
        for (int g = 0; g < ng; ++g) {
          ef.x1f(m, k, j, is - g - 1) = -ef.x1f(m, k, j, is + g + 1);
          bf.x1f(m, k, j, is - g - 1) =  bf.x1f(m, k, j, is + g + 1);
          ef.x2f(m, k, j, is - g - 1) =  ef.x2f(m, k, j, is + g);
          bf.x2f(m, k, j, is - g - 1) = -bf.x2f(m, k, j, is + g);
          if (j == n2 - 1) {
            ef.x2f(m, k, j + 1, is - g - 1) =  ef.x2f(m, k, j + 1, is + g);
            bf.x2f(m, k, j + 1, is - g - 1) = -bf.x2f(m, k, j + 1, is + g);
          }
          ef.x3f(m, k, j, is - g - 1) =  ef.x3f(m, k, j, is + g);
          bf.x3f(m, k, j, is - g - 1) = -bf.x3f(m, k, j, is + g);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, j, is - g - 1) =  ef.x3f(m, k + 1, j, is + g);
            bf.x3f(m, k + 1, j, is - g - 1) = -bf.x3f(m, k + 1, j, is + g);
          }
        }
      } else if (IsDecOutflow(b_in)) {
        for (int g = 0; g < ng; ++g) {
          ef.x1f(m, k, j, is - g - 1) =
              ExtrapFace1D(ef.x1f, ord1, m, k, j, is, 0, 0, 1, g + 1);
          if (!multi_d) {
            bf.x1f(m, k, j, is - g - 1) = bf.x1f(m, k, j, is);
          }
          ef.x2f(m, k, j, is - g - 1) =
              ExtrapFace1D(ef.x2f, ord1, m, k, j, is, 0, 0, 1, g + 1);
          bf.x2f(m, k, j, is - g - 1) =
              ExtrapFace1D(bf.x2f, ord1, m, k, j, is, 0, 0, 1, g + 1);
          if (j == n2 - 1) {
            ef.x2f(m, k, j + 1, is - g - 1) =
                ExtrapFace1D(ef.x2f, ord1, m, k, j + 1, is, 0, 0, 1, g + 1);
            bf.x2f(m, k, j + 1, is - g - 1) =
                ExtrapFace1D(bf.x2f, ord1, m, k, j + 1, is, 0, 0, 1, g + 1);
          }
          ef.x3f(m, k, j, is - g - 1) =
              ExtrapFace1D(ef.x3f, ord1, m, k, j, is, 0, 0, 1, g + 1);
          bf.x3f(m, k, j, is - g - 1) =
              ExtrapFace1D(bf.x3f, ord1, m, k, j, is, 0, 0, 1, g + 1);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, j, is - g - 1) =
                ExtrapFace1D(ef.x3f, ord1, m, k + 1, j, is, 0, 0, 1, g + 1);
            bf.x3f(m, k + 1, j, is - g - 1) =
                ExtrapFace1D(bf.x3f, ord1, m, k + 1, j, is, 0, 0, 1, g + 1);
          }
        }
        if (falloff) {
          const Real y_c = multi_d ? CellCenterX(j - js, nx2, sz.x2min, sz.x2max) : 0.0;
          const Real z_c = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;
          Real G[4];
          for (int s = 0; s < ord1; ++s) {
            const Real x = LeftEdgeX(s, nx1, sz.x1min, sz.x1max);
            const Real r = sqrt(fmax(x*x + y_c*y_c + z_c*z_c, 1.0e-30));
            G[s] = ef.x1f(m, k, j, is + s) * DecPowR(r, q_em);
          }
          for (int g = 1; g <= ng; ++g) {
            const Real x = LeftEdgeX(-g, nx1, sz.x1min, sz.x1max);
            const Real r = sqrt(fmax(x*x + y_c*y_c + z_c*z_c, 1.0e-30));
            Real Gg = 0.0;
            for (int s = 0; s < ord1; ++s) Gg += DecLagrangeWeight(ord1, s, g) * G[s];
            ef.x1f(m, k, j, is - g) = Gg / DecPowR(r, q_em);
          }
        }
      } else if (b_in == BoundaryFlag::inflow) {
        for (int g = 0; g < ng; ++g) {
          ef.x1f(m, k, j, is - g - 1) = u_in.d_view(I_EM_EX, BoundaryFace::inner_x1);
          bf.x1f(m, k, j, is - g - 1) = u_in.d_view(I_EM_BX, BoundaryFace::inner_x1);
          ef.x2f(m, k, j, is - g - 1) = u_in.d_view(I_EM_EY, BoundaryFace::inner_x1);
          bf.x2f(m, k, j, is - g - 1) = u_in.d_view(I_EM_BY, BoundaryFace::inner_x1);
          if (j == n2 - 1) {
            ef.x2f(m, k, j + 1, is - g - 1) = u_in.d_view(I_EM_EY, BoundaryFace::inner_x1);
            bf.x2f(m, k, j + 1, is - g - 1) = u_in.d_view(I_EM_BY, BoundaryFace::inner_x1);
          }
          ef.x3f(m, k, j, is - g - 1) = u_in.d_view(I_EM_EZ, BoundaryFace::inner_x1);
          bf.x3f(m, k, j, is - g - 1) = u_in.d_view(I_EM_BZ, BoundaryFace::inner_x1);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, j, is - g - 1) = u_in.d_view(I_EM_EZ, BoundaryFace::inner_x1);
            bf.x3f(m, k + 1, j, is - g - 1) = u_in.d_view(I_EM_BZ, BoundaryFace::inner_x1);
          }
        }
      }

      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x1);
      if (b_out == BoundaryFlag::reflect) {
        ef.x1f(m, k, j, ie + 1) = 0.0;
        for (int g = 0; g < ng; ++g) {
          ef.x1f(m, k, j, ie + g + 2) = -ef.x1f(m, k, j, ie - g);
          bf.x1f(m, k, j, ie + g + 2) =  bf.x1f(m, k, j, ie - g);
          ef.x2f(m, k, j, ie + g + 1) =  ef.x2f(m, k, j, ie - g);
          bf.x2f(m, k, j, ie + g + 1) = -bf.x2f(m, k, j, ie - g);
          if (j == n2 - 1) {
            ef.x2f(m, k, j + 1, ie + g + 1) =  ef.x2f(m, k, j + 1, ie - g);
            bf.x2f(m, k, j + 1, ie + g + 1) = -bf.x2f(m, k, j + 1, ie - g);
          }
          ef.x3f(m, k, j, ie + g + 1) =  ef.x3f(m, k, j, ie - g);
          bf.x3f(m, k, j, ie + g + 1) = -bf.x3f(m, k, j, ie - g);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, j, ie + g + 1) =  ef.x3f(m, k + 1, j, ie - g);
            bf.x3f(m, k + 1, j, ie + g + 1) = -bf.x3f(m, k + 1, j, ie - g);
          }
        }
      } else if (IsDecOutflow(b_out)) {
        for (int g = 0; g < ng; ++g) {
          ef.x1f(m, k, j, ie + g + 2) =
              ExtrapFace1D(ef.x1f, ord1, m, k, j, ie + 1, 0, 0, -1, g + 1);
          if (!multi_d) {
            bf.x1f(m, k, j, ie + g + 2) = bf.x1f(m, k, j, ie + 1);
          }
          ef.x2f(m, k, j, ie + g + 1) =
              ExtrapFace1D(ef.x2f, ord1, m, k, j, ie, 0, 0, -1, g + 1);
          bf.x2f(m, k, j, ie + g + 1) =
              ExtrapFace1D(bf.x2f, ord1, m, k, j, ie, 0, 0, -1, g + 1);
          if (j == n2 - 1) {
            ef.x2f(m, k, j + 1, ie + g + 1) =
                ExtrapFace1D(ef.x2f, ord1, m, k, j + 1, ie, 0, 0, -1, g + 1);
            bf.x2f(m, k, j + 1, ie + g + 1) =
                ExtrapFace1D(bf.x2f, ord1, m, k, j + 1, ie, 0, 0, -1, g + 1);
          }
          ef.x3f(m, k, j, ie + g + 1) =
              ExtrapFace1D(ef.x3f, ord1, m, k, j, ie, 0, 0, -1, g + 1);
          bf.x3f(m, k, j, ie + g + 1) =
              ExtrapFace1D(bf.x3f, ord1, m, k, j, ie, 0, 0, -1, g + 1);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, j, ie + g + 1) =
                ExtrapFace1D(ef.x3f, ord1, m, k + 1, j, ie, 0, 0, -1, g + 1);
            bf.x3f(m, k + 1, j, ie + g + 1) =
                ExtrapFace1D(bf.x3f, ord1, m, k + 1, j, ie, 0, 0, -1, g + 1);
          }
        }
        if (falloff) {
          const Real y_c = multi_d ? CellCenterX(j - js, nx2, sz.x2min, sz.x2max) : 0.0;
          const Real z_c = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;
          Real G[4];
          for (int s = 0; s < ord1; ++s) {
            const Real x = LeftEdgeX(nx1 - s, nx1, sz.x1min, sz.x1max);
            const Real r = sqrt(fmax(x*x + y_c*y_c + z_c*z_c, 1.0e-30));
            G[s] = ef.x1f(m, k, j, ie + 1 - s) * DecPowR(r, q_em);
          }
          for (int g = 1; g <= ng; ++g) {
            const Real x = LeftEdgeX(nx1 + g, nx1, sz.x1min, sz.x1max);
            const Real r = sqrt(fmax(x*x + y_c*y_c + z_c*z_c, 1.0e-30));
            Real Gg = 0.0;
            for (int s = 0; s < ord1; ++s) Gg += DecLagrangeWeight(ord1, s, g) * G[s];
            ef.x1f(m, k, j, ie + 1 + g) = Gg / DecPowR(r, q_em);
          }
        }
      } else if (b_out == BoundaryFlag::inflow) {
        for (int g = 0; g < ng; ++g) {
          ef.x1f(m, k, j, ie + g + 2) = u_in.d_view(I_EM_EX, BoundaryFace::outer_x1);
          bf.x1f(m, k, j, ie + g + 2) = u_in.d_view(I_EM_BX, BoundaryFace::outer_x1);
          ef.x2f(m, k, j, ie + g + 1) = u_in.d_view(I_EM_EY, BoundaryFace::outer_x1);
          bf.x2f(m, k, j, ie + g + 1) = u_in.d_view(I_EM_BY, BoundaryFace::outer_x1);
          if (j == n2 - 1) {
            ef.x2f(m, k, j + 1, ie + g + 1) = u_in.d_view(I_EM_EY, BoundaryFace::outer_x1);
            bf.x2f(m, k, j + 1, ie + g + 1) = u_in.d_view(I_EM_BY, BoundaryFace::outer_x1);
          }
          ef.x3f(m, k, j, ie + g + 1) = u_in.d_view(I_EM_EZ, BoundaryFace::outer_x1);
          bf.x3f(m, k, j, ie + g + 1) = u_in.d_view(I_EM_BZ, BoundaryFace::outer_x1);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, j, ie + g + 1) = u_in.d_view(I_EM_EZ, BoundaryFace::outer_x1);
            bf.x3f(m, k + 1, j, ie + g + 1) = u_in.d_view(I_EM_BZ, BoundaryFace::outer_x1);
          }
        }
      }
    });

    // Exact div_h B = 0 ghost march for bf.x1f on outflow faces in 2D/3D
    if (multi_d) {
      par_for("maxwell_dec_bc_x1_divb", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1,
      KOKKOS_LAMBDA(const int m, const int k, const int j) {
        const RegionSize &sz = size.d_view(m);
        const Real dx1 = coarse ? (2.0 * sz.dx1) : sz.dx1;
        const Real idx2 = 1.0 / (coarse ? (2.0 * sz.dx2) : sz.dx2);
        const Real idx3 = three_d ? (1.0 / (coarse ? (2.0 * sz.dx3) : sz.dx3)) : 0.0;
        if (IsDecOutflow(mb_bcs.d_view(m, BoundaryFace::inner_x1))) {
          for (int g = 1; g <= ng; ++g) {
            const int ic = is - g;
            Real div_t = (bf.x2f(m, k, j + 1, ic) - bf.x2f(m, k, j, ic)) * idx2;
            if (three_d) div_t += (bf.x3f(m, k + 1, j, ic) - bf.x3f(m, k, j, ic)) * idx3;
            bf.x1f(m, k, j, ic) = bf.x1f(m, k, j, ic + 1) + dx1 * div_t;
          }
        }
        if (IsDecOutflow(mb_bcs.d_view(m, BoundaryFace::outer_x1))) {
          for (int g = 1; g <= ng; ++g) {
            const int ic = ie + g;
            Real div_t = (bf.x2f(m, k, j + 1, ic) - bf.x2f(m, k, j, ic)) * idx2;
            if (three_d) div_t += (bf.x3f(m, k + 1, j, ic) - bf.x3f(m, k, j, ic)) * idx3;
            bf.x1f(m, k, j, ic + 1) = bf.x1f(m, k, j, ic) - dx1 * div_t;
          }
        }
      });
    }
  }

  if (pm->one_d) return;

  // ---- x2 physical boundaries
  if (pm->mesh_bcs[BoundaryFace::inner_x2] != BoundaryFlag::periodic) {
    par_for("maxwell_dec_bc_x2_tan", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      const RegionSize &sz = size.d_view(m);
      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x2);
      if (b_in == BoundaryFlag::reflect) {
        ef.x2f(m, k, js, i) = 0.0;
        for (int g = 0; g < ng; ++g) {
          ef.x2f(m, k, js - g - 1, i) = -ef.x2f(m, k, js + g + 1, i);
          bf.x2f(m, k, js - g - 1, i) =  bf.x2f(m, k, js + g + 1, i);
          ef.x1f(m, k, js - g - 1, i) =  ef.x1f(m, k, js + g, i);
          bf.x1f(m, k, js - g - 1, i) = -bf.x1f(m, k, js + g, i);
          if (i == n1 - 1) {
            ef.x1f(m, k, js - g - 1, i + 1) =  ef.x1f(m, k, js + g, i + 1);
            bf.x1f(m, k, js - g - 1, i + 1) = -bf.x1f(m, k, js + g, i + 1);
          }
          ef.x3f(m, k, js - g - 1, i) =  ef.x3f(m, k, js + g, i);
          bf.x3f(m, k, js - g - 1, i) = -bf.x3f(m, k, js + g, i);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, js - g - 1, i) =  ef.x3f(m, k + 1, js + g, i);
            bf.x3f(m, k + 1, js - g - 1, i) = -bf.x3f(m, k + 1, js + g, i);
          }
        }
      } else if (IsDecOutflow(b_in)) {
        for (int g = 0; g < ng; ++g) {
          ef.x2f(m, k, js - g - 1, i) =
              ExtrapFace1D(ef.x2f, ord2, m, k, js, i, 0, 1, 0, g + 1);
          ef.x1f(m, k, js - g - 1, i) =
              ExtrapFace1D(ef.x1f, ord2, m, k, js, i, 0, 1, 0, g + 1);
          bf.x1f(m, k, js - g - 1, i) =
              ExtrapFace1D(bf.x1f, ord2, m, k, js, i, 0, 1, 0, g + 1);
          if (i == n1 - 1) {
            ef.x1f(m, k, js - g - 1, i + 1) =
                ExtrapFace1D(ef.x1f, ord2, m, k, js, i + 1, 0, 1, 0, g + 1);
            bf.x1f(m, k, js - g - 1, i + 1) =
                ExtrapFace1D(bf.x1f, ord2, m, k, js, i + 1, 0, 1, 0, g + 1);
          }
          ef.x3f(m, k, js - g - 1, i) =
              ExtrapFace1D(ef.x3f, ord2, m, k, js, i, 0, 1, 0, g + 1);
          bf.x3f(m, k, js - g - 1, i) =
              ExtrapFace1D(bf.x3f, ord2, m, k, js, i, 0, 1, 0, g + 1);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, js - g - 1, i) =
                ExtrapFace1D(ef.x3f, ord2, m, k + 1, js, i, 0, 1, 0, g + 1);
            bf.x3f(m, k + 1, js - g - 1, i) =
                ExtrapFace1D(bf.x3f, ord2, m, k + 1, js, i, 0, 1, 0, g + 1);
          }
        }
        if (falloff) {
          const Real x_c = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
          const Real z_c = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;
          Real G[4];
          for (int s = 0; s < ord2; ++s) {
            const Real y = LeftEdgeX(s, nx2, sz.x2min, sz.x2max);
            const Real r = sqrt(fmax(x_c*x_c + y*y + z_c*z_c, 1.0e-30));
            G[s] = ef.x2f(m, k, js + s, i) * DecPowR(r, q_em);
          }
          for (int g = 1; g <= ng; ++g) {
            const Real y = LeftEdgeX(-g, nx2, sz.x2min, sz.x2max);
            const Real r = sqrt(fmax(x_c*x_c + y*y + z_c*z_c, 1.0e-30));
            Real Gg = 0.0;
            for (int s = 0; s < ord2; ++s) Gg += DecLagrangeWeight(ord2, s, g) * G[s];
            ef.x2f(m, k, js - g, i) = Gg / DecPowR(r, q_em);
          }
        }
      } else if (b_in == BoundaryFlag::inflow) {
        for (int g = 0; g < ng; ++g) {
          ef.x2f(m, k, js - g - 1, i) = u_in.d_view(I_EM_EY, BoundaryFace::inner_x2);
          bf.x2f(m, k, js - g - 1, i) = u_in.d_view(I_EM_BY, BoundaryFace::inner_x2);
          ef.x1f(m, k, js - g - 1, i) = u_in.d_view(I_EM_EX, BoundaryFace::inner_x2);
          bf.x1f(m, k, js - g - 1, i) = u_in.d_view(I_EM_BX, BoundaryFace::inner_x2);
          if (i == n1 - 1) {
            ef.x1f(m, k, js - g - 1, i + 1) = u_in.d_view(I_EM_EX, BoundaryFace::inner_x2);
            bf.x1f(m, k, js - g - 1, i + 1) = u_in.d_view(I_EM_BX, BoundaryFace::inner_x2);
          }
          ef.x3f(m, k, js - g - 1, i) = u_in.d_view(I_EM_EZ, BoundaryFace::inner_x2);
          bf.x3f(m, k, js - g - 1, i) = u_in.d_view(I_EM_BZ, BoundaryFace::inner_x2);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, js - g - 1, i) = u_in.d_view(I_EM_EZ, BoundaryFace::inner_x2);
            bf.x3f(m, k + 1, js - g - 1, i) = u_in.d_view(I_EM_BZ, BoundaryFace::inner_x2);
          }
        }
      }

      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x2);
      if (b_out == BoundaryFlag::reflect) {
        ef.x2f(m, k, je + 1, i) = 0.0;
        for (int g = 0; g < ng; ++g) {
          ef.x2f(m, k, je + g + 2, i) = -ef.x2f(m, k, je - g, i);
          bf.x2f(m, k, je + g + 2, i) =  bf.x2f(m, k, je - g, i);
          ef.x1f(m, k, je + g + 1, i) =  ef.x1f(m, k, je - g, i);
          bf.x1f(m, k, je + g + 1, i) = -bf.x1f(m, k, je - g, i);
          if (i == n1 - 1) {
            ef.x1f(m, k, je + g + 1, i + 1) =  ef.x1f(m, k, je - g, i + 1);
            bf.x1f(m, k, je + g + 1, i + 1) = -bf.x1f(m, k, je - g, i + 1);
          }
          ef.x3f(m, k, je + g + 1, i) =  ef.x3f(m, k, je - g, i);
          bf.x3f(m, k, je + g + 1, i) = -bf.x3f(m, k, je - g, i);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, je + g + 1, i) =  ef.x3f(m, k + 1, je - g, i);
            bf.x3f(m, k + 1, je + g + 1, i) = -bf.x3f(m, k + 1, je - g, i);
          }
        }
      } else if (IsDecOutflow(b_out)) {
        for (int g = 0; g < ng; ++g) {
          ef.x2f(m, k, je + g + 2, i) =
              ExtrapFace1D(ef.x2f, ord2, m, k, je + 1, i, 0, -1, 0, g + 1);
          ef.x1f(m, k, je + g + 1, i) =
              ExtrapFace1D(ef.x1f, ord2, m, k, je, i, 0, -1, 0, g + 1);
          bf.x1f(m, k, je + g + 1, i) =
              ExtrapFace1D(bf.x1f, ord2, m, k, je, i, 0, -1, 0, g + 1);
          if (i == n1 - 1) {
            ef.x1f(m, k, je + g + 1, i + 1) =
                ExtrapFace1D(ef.x1f, ord2, m, k, je, i + 1, 0, -1, 0, g + 1);
            bf.x1f(m, k, je + g + 1, i + 1) =
                ExtrapFace1D(bf.x1f, ord2, m, k, je, i + 1, 0, -1, 0, g + 1);
          }
          ef.x3f(m, k, je + g + 1, i) =
              ExtrapFace1D(ef.x3f, ord2, m, k, je, i, 0, -1, 0, g + 1);
          bf.x3f(m, k, je + g + 1, i) =
              ExtrapFace1D(bf.x3f, ord2, m, k, je, i, 0, -1, 0, g + 1);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, je + g + 1, i) =
                ExtrapFace1D(ef.x3f, ord2, m, k + 1, je, i, 0, -1, 0, g + 1);
            bf.x3f(m, k + 1, je + g + 1, i) =
                ExtrapFace1D(bf.x3f, ord2, m, k + 1, je, i, 0, -1, 0, g + 1);
          }
        }
        if (falloff) {
          const Real x_c = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
          const Real z_c = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;
          Real G[4];
          for (int s = 0; s < ord2; ++s) {
            const Real y = LeftEdgeX(nx2 - s, nx2, sz.x2min, sz.x2max);
            const Real r = sqrt(fmax(x_c*x_c + y*y + z_c*z_c, 1.0e-30));
            G[s] = ef.x2f(m, k, je + 1 - s, i) * DecPowR(r, q_em);
          }
          for (int g = 1; g <= ng; ++g) {
            const Real y = LeftEdgeX(nx2 + g, nx2, sz.x2min, sz.x2max);
            const Real r = sqrt(fmax(x_c*x_c + y*y + z_c*z_c, 1.0e-30));
            Real Gg = 0.0;
            for (int s = 0; s < ord2; ++s) Gg += DecLagrangeWeight(ord2, s, g) * G[s];
            ef.x2f(m, k, je + 1 + g, i) = Gg / DecPowR(r, q_em);
          }
        }
      } else if (b_out == BoundaryFlag::inflow) {
        for (int g = 0; g < ng; ++g) {
          ef.x2f(m, k, je + g + 2, i) = u_in.d_view(I_EM_EY, BoundaryFace::outer_x2);
          bf.x2f(m, k, je + g + 2, i) = u_in.d_view(I_EM_BY, BoundaryFace::outer_x2);
          ef.x1f(m, k, je + g + 1, i) = u_in.d_view(I_EM_EX, BoundaryFace::outer_x2);
          bf.x1f(m, k, je + g + 1, i) = u_in.d_view(I_EM_BX, BoundaryFace::outer_x2);
          if (i == n1 - 1) {
            ef.x1f(m, k, je + g + 1, i + 1) = u_in.d_view(I_EM_EX, BoundaryFace::outer_x2);
            bf.x1f(m, k, je + g + 1, i + 1) = u_in.d_view(I_EM_BX, BoundaryFace::outer_x2);
          }
          ef.x3f(m, k, je + g + 1, i) = u_in.d_view(I_EM_EZ, BoundaryFace::outer_x2);
          bf.x3f(m, k, je + g + 1, i) = u_in.d_view(I_EM_BZ, BoundaryFace::outer_x2);
          if (k == n3 - 1) {
            ef.x3f(m, k + 1, je + g + 1, i) = u_in.d_view(I_EM_EZ, BoundaryFace::outer_x2);
            bf.x3f(m, k + 1, je + g + 1, i) = u_in.d_view(I_EM_BZ, BoundaryFace::outer_x2);
          }
        }
      }
    });

    par_for("maxwell_dec_bc_x2_divb", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      const RegionSize &sz = size.d_view(m);
      const Real dx2 = coarse ? (2.0 * sz.dx2) : sz.dx2;
      const Real idx1 = 1.0 / (coarse ? (2.0 * sz.dx1) : sz.dx1);
      const Real idx3 = three_d ? (1.0 / (coarse ? (2.0 * sz.dx3) : sz.dx3)) : 0.0;
      if (IsDecOutflow(mb_bcs.d_view(m, BoundaryFace::inner_x2))) {
        for (int g = 1; g <= ng; ++g) {
          const int jc = js - g;
          Real div_t = (bf.x1f(m, k, jc, i + 1) - bf.x1f(m, k, jc, i)) * idx1;
          if (three_d) div_t += (bf.x3f(m, k + 1, jc, i) - bf.x3f(m, k, jc, i)) * idx3;
          bf.x2f(m, k, jc, i) = bf.x2f(m, k, jc + 1, i) + dx2 * div_t;
        }
      }
      if (IsDecOutflow(mb_bcs.d_view(m, BoundaryFace::outer_x2))) {
        for (int g = 1; g <= ng; ++g) {
          const int jc = je + g;
          Real div_t = (bf.x1f(m, k, jc, i + 1) - bf.x1f(m, k, jc, i)) * idx1;
          if (three_d) div_t += (bf.x3f(m, k + 1, jc, i) - bf.x3f(m, k, jc, i)) * idx3;
          bf.x2f(m, k, jc + 1, i) = bf.x2f(m, k, jc, i) - dx2 * div_t;
        }
      }
    });
  }

  if (pm->two_d) return;

  // ---- x3 physical boundaries
  if (pm->mesh_bcs[BoundaryFace::inner_x3] != BoundaryFlag::periodic) {
    par_for("maxwell_dec_bc_x3_tan", DevExeSpace(), 0, nmb1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      const RegionSize &sz = size.d_view(m);
      const BoundaryFlag b_in = mb_bcs.d_view(m, BoundaryFace::inner_x3);
      if (b_in == BoundaryFlag::reflect) {
        ef.x3f(m, ks, j, i) = 0.0;
        for (int g = 0; g < ng; ++g) {
          ef.x3f(m, ks - g - 1, j, i) = -ef.x3f(m, ks + g + 1, j, i);
          bf.x3f(m, ks - g - 1, j, i) =  bf.x3f(m, ks + g + 1, j, i);
          ef.x1f(m, ks - g - 1, j, i) =  ef.x1f(m, ks + g, j, i);
          bf.x1f(m, ks - g - 1, j, i) = -bf.x1f(m, ks + g, j, i);
          if (i == n1 - 1) {
            ef.x1f(m, ks - g - 1, j, i + 1) =  ef.x1f(m, ks + g, j, i + 1);
            bf.x1f(m, ks - g - 1, j, i + 1) = -bf.x1f(m, ks + g, j, i + 1);
          }
          ef.x2f(m, ks - g - 1, j, i) =  ef.x2f(m, ks + g, j, i);
          bf.x2f(m, ks - g - 1, j, i) = -bf.x2f(m, ks + g, j, i);
          if (j == n2 - 1) {
            ef.x2f(m, ks - g - 1, j + 1, i) =  ef.x2f(m, ks + g, j + 1, i);
            bf.x2f(m, ks - g - 1, j + 1, i) = -bf.x2f(m, ks + g, j + 1, i);
          }
        }
      } else if (IsDecOutflow(b_in)) {
        for (int g = 0; g < ng; ++g) {
          ef.x3f(m, ks - g - 1, j, i) =
              ExtrapFace1D(ef.x3f, ord3, m, ks, j, i, 1, 0, 0, g + 1);
          ef.x1f(m, ks - g - 1, j, i) =
              ExtrapFace1D(ef.x1f, ord3, m, ks, j, i, 1, 0, 0, g + 1);
          bf.x1f(m, ks - g - 1, j, i) =
              ExtrapFace1D(bf.x1f, ord3, m, ks, j, i, 1, 0, 0, g + 1);
          if (i == n1 - 1) {
            ef.x1f(m, ks - g - 1, j, i + 1) =
                ExtrapFace1D(ef.x1f, ord3, m, ks, j, i + 1, 1, 0, 0, g + 1);
            bf.x1f(m, ks - g - 1, j, i + 1) =
                ExtrapFace1D(bf.x1f, ord3, m, ks, j, i + 1, 1, 0, 0, g + 1);
          }
          ef.x2f(m, ks - g - 1, j, i) =
              ExtrapFace1D(ef.x2f, ord3, m, ks, j, i, 1, 0, 0, g + 1);
          bf.x2f(m, ks - g - 1, j, i) =
              ExtrapFace1D(bf.x2f, ord3, m, ks, j, i, 1, 0, 0, g + 1);
          if (j == n2 - 1) {
            ef.x2f(m, ks - g - 1, j + 1, i) =
                ExtrapFace1D(ef.x2f, ord3, m, ks, j + 1, i, 1, 0, 0, g + 1);
            bf.x2f(m, ks - g - 1, j + 1, i) =
                ExtrapFace1D(bf.x2f, ord3, m, ks, j + 1, i, 1, 0, 0, g + 1);
          }
        }
        if (falloff) {
          const Real x_c = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
          const Real y_c = CellCenterX(j - js, nx2, sz.x2min, sz.x2max);
          Real G[4];
          for (int s = 0; s < ord3; ++s) {
            const Real z = LeftEdgeX(s, nx3, sz.x3min, sz.x3max);
            const Real r = sqrt(fmax(x_c*x_c + y_c*y_c + z*z, 1.0e-30));
            G[s] = ef.x3f(m, ks + s, j, i) * DecPowR(r, q_em);
          }
          for (int g = 1; g <= ng; ++g) {
            const Real z = LeftEdgeX(-g, nx3, sz.x3min, sz.x3max);
            const Real r = sqrt(fmax(x_c*x_c + y_c*y_c + z*z, 1.0e-30));
            Real Gg = 0.0;
            for (int s = 0; s < ord3; ++s) Gg += DecLagrangeWeight(ord3, s, g) * G[s];
            ef.x3f(m, ks - g, j, i) = Gg / DecPowR(r, q_em);
          }
        }
      } else if (b_in == BoundaryFlag::inflow) {
        for (int g = 0; g < ng; ++g) {
          ef.x3f(m, ks - g - 1, j, i) = u_in.d_view(I_EM_EZ, BoundaryFace::inner_x3);
          bf.x3f(m, ks - g - 1, j, i) = u_in.d_view(I_EM_BZ, BoundaryFace::inner_x3);
          ef.x1f(m, ks - g - 1, j, i) = u_in.d_view(I_EM_EX, BoundaryFace::inner_x3);
          bf.x1f(m, ks - g - 1, j, i) = u_in.d_view(I_EM_BX, BoundaryFace::inner_x3);
          if (i == n1 - 1) {
            ef.x1f(m, ks - g - 1, j, i + 1) = u_in.d_view(I_EM_EX, BoundaryFace::inner_x3);
            bf.x1f(m, ks - g - 1, j, i + 1) = u_in.d_view(I_EM_BX, BoundaryFace::inner_x3);
          }
          ef.x2f(m, ks - g - 1, j, i) = u_in.d_view(I_EM_EY, BoundaryFace::inner_x3);
          bf.x2f(m, ks - g - 1, j, i) = u_in.d_view(I_EM_BY, BoundaryFace::inner_x3);
          if (j == n2 - 1) {
            ef.x2f(m, ks - g - 1, j + 1, i) = u_in.d_view(I_EM_EY, BoundaryFace::inner_x3);
            bf.x2f(m, ks - g - 1, j + 1, i) = u_in.d_view(I_EM_BY, BoundaryFace::inner_x3);
          }
        }
      }

      const BoundaryFlag b_out = mb_bcs.d_view(m, BoundaryFace::outer_x3);
      if (b_out == BoundaryFlag::reflect) {
        ef.x3f(m, ke + 1, j, i) = 0.0;
        for (int g = 0; g < ng; ++g) {
          ef.x3f(m, ke + g + 2, j, i) = -ef.x3f(m, ke - g, j, i);
          bf.x3f(m, ke + g + 2, j, i) =  bf.x3f(m, ke - g, j, i);
          ef.x1f(m, ke + g + 1, j, i) =  ef.x1f(m, ke - g, j, i);
          bf.x1f(m, ke + g + 1, j, i) = -bf.x1f(m, ke - g, j, i);
          if (i == n1 - 1) {
            ef.x1f(m, ke + g + 1, j, i + 1) =  ef.x1f(m, ke - g, j, i + 1);
            bf.x1f(m, ke + g + 1, j, i + 1) = -bf.x1f(m, ke - g, j, i + 1);
          }
          ef.x2f(m, ke + g + 1, j, i) =  ef.x2f(m, ke - g, j, i);
          bf.x2f(m, ke + g + 1, j, i) = -bf.x2f(m, ke - g, j, i);
          if (j == n2 - 1) {
            ef.x2f(m, ke + g + 1, j + 1, i) =  ef.x2f(m, ke - g, j + 1, i);
            bf.x2f(m, ke + g + 1, j + 1, i) = -bf.x2f(m, ke - g, j + 1, i);
          }
        }
      } else if (IsDecOutflow(b_out)) {
        for (int g = 0; g < ng; ++g) {
          ef.x3f(m, ke + g + 2, j, i) =
              ExtrapFace1D(ef.x3f, ord3, m, ke + 1, j, i, -1, 0, 0, g + 1);
          ef.x1f(m, ke + g + 1, j, i) =
              ExtrapFace1D(ef.x1f, ord3, m, ke, j, i, -1, 0, 0, g + 1);
          bf.x1f(m, ke + g + 1, j, i) =
              ExtrapFace1D(bf.x1f, ord3, m, ke, j, i, -1, 0, 0, g + 1);
          if (i == n1 - 1) {
            ef.x1f(m, ke + g + 1, j, i + 1) =
                ExtrapFace1D(ef.x1f, ord3, m, ke, j, i + 1, -1, 0, 0, g + 1);
            bf.x1f(m, ke + g + 1, j, i + 1) =
                ExtrapFace1D(bf.x1f, ord3, m, ke, j, i + 1, -1, 0, 0, g + 1);
          }
          ef.x2f(m, ke + g + 1, j, i) =
              ExtrapFace1D(ef.x2f, ord3, m, ke, j, i, -1, 0, 0, g + 1);
          bf.x2f(m, ke + g + 1, j, i) =
              ExtrapFace1D(bf.x2f, ord3, m, ke, j, i, -1, 0, 0, g + 1);
          if (j == n2 - 1) {
            ef.x2f(m, ke + g + 1, j + 1, i) =
                ExtrapFace1D(ef.x2f, ord3, m, ke, j + 1, i, -1, 0, 0, g + 1);
            bf.x2f(m, ke + g + 1, j + 1, i) =
                ExtrapFace1D(bf.x2f, ord3, m, ke, j + 1, i, -1, 0, 0, g + 1);
          }
        }
        if (falloff) {
          const Real x_c = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
          const Real y_c = CellCenterX(j - js, nx2, sz.x2min, sz.x2max);
          Real G[4];
          for (int s = 0; s < ord3; ++s) {
            const Real z = LeftEdgeX(nx3 - s, nx3, sz.x3min, sz.x3max);
            const Real r = sqrt(fmax(x_c*x_c + y_c*y_c + z*z, 1.0e-30));
            G[s] = ef.x3f(m, ke + 1 - s, j, i) * DecPowR(r, q_em);
          }
          for (int g = 1; g <= ng; ++g) {
            const Real z = LeftEdgeX(nx3 + g, nx3, sz.x3min, sz.x3max);
            const Real r = sqrt(fmax(x_c*x_c + y_c*y_c + z*z, 1.0e-30));
            Real Gg = 0.0;
            for (int s = 0; s < ord3; ++s) Gg += DecLagrangeWeight(ord3, s, g) * G[s];
            ef.x3f(m, ke + 1 + g, j, i) = Gg / DecPowR(r, q_em);
          }
        }
      } else if (b_out == BoundaryFlag::inflow) {
        for (int g = 0; g < ng; ++g) {
          ef.x3f(m, ke + g + 2, j, i) = u_in.d_view(I_EM_EZ, BoundaryFace::outer_x3);
          bf.x3f(m, ke + g + 2, j, i) = u_in.d_view(I_EM_BZ, BoundaryFace::outer_x3);
          ef.x1f(m, ke + g + 1, j, i) = u_in.d_view(I_EM_EX, BoundaryFace::outer_x3);
          bf.x1f(m, ke + g + 1, j, i) = u_in.d_view(I_EM_BX, BoundaryFace::outer_x3);
          if (i == n1 - 1) {
            ef.x1f(m, ke + g + 1, j, i + 1) = u_in.d_view(I_EM_EX, BoundaryFace::outer_x3);
            bf.x1f(m, ke + g + 1, j, i + 1) = u_in.d_view(I_EM_BX, BoundaryFace::outer_x3);
          }
          ef.x2f(m, ke + g + 1, j, i) = u_in.d_view(I_EM_EY, BoundaryFace::outer_x3);
          bf.x2f(m, ke + g + 1, j, i) = u_in.d_view(I_EM_BY, BoundaryFace::outer_x3);
          if (j == n2 - 1) {
            ef.x2f(m, ke + g + 1, j + 1, i) = u_in.d_view(I_EM_EY, BoundaryFace::outer_x3);
            bf.x2f(m, ke + g + 1, j + 1, i) = u_in.d_view(I_EM_BY, BoundaryFace::outer_x3);
          }
        }
      }
    });

    par_for("maxwell_dec_bc_x3_divb", DevExeSpace(), 0, nmb1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      const RegionSize &sz = size.d_view(m);
      const Real dx3 = coarse ? (2.0 * sz.dx3) : sz.dx3;
      const Real idx1 = 1.0 / (coarse ? (2.0 * sz.dx1) : sz.dx1);
      const Real idx2 = 1.0 / (coarse ? (2.0 * sz.dx2) : sz.dx2);
      if (IsDecOutflow(mb_bcs.d_view(m, BoundaryFace::inner_x3))) {
        for (int g = 1; g <= ng; ++g) {
          const int kc = ks - g;
          const Real div_t = (bf.x1f(m, kc, j, i + 1) - bf.x1f(m, kc, j, i)) * idx1
                           + (bf.x2f(m, kc, j + 1, i) - bf.x2f(m, kc, j, i)) * idx2;
          bf.x3f(m, kc, j, i) = bf.x3f(m, kc + 1, j, i) + dx3 * div_t;
        }
      }
      if (IsDecOutflow(mb_bcs.d_view(m, BoundaryFace::outer_x3))) {
        for (int g = 1; g <= ng; ++g) {
          const int kc = ke + g;
          const Real div_t = (bf.x1f(m, kc, j, i + 1) - bf.x1f(m, kc, j, i)) * idx1
                           + (bf.x2f(m, kc, j + 1, i) - bf.x2f(m, kc, j, i)) * idx2;
          bf.x3f(m, kc + 1, j, i) = bf.x3f(m, kc, j, i) - dx3 * div_t;
        }
      }
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ComputeDecDivergences
//! \brief Exact discrete face-flux divergences on active cells:
//!   u_div(I_EMDIV_E) = div_face(e_face) - 4 pi rho_Q
//!   u_div(I_EMDIV_B) = div_face(b_face)

void Maxwell::ComputeDecDivergences() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const Real four_pi = 4.0 * M_PI;

  auto ef = e_face;
  auto bf = b_face;
  auto uj = u_j;
  auto ud = u_div;

  par_for("maxwell_dec_div", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const RegionSize &sz = size.d_view(m);
    Real divE = (ef.x1f(m, k, j, i + 1) - ef.x1f(m, k, j, i)) / sz.dx1;
    Real divB = (bf.x1f(m, k, j, i + 1) - bf.x1f(m, k, j, i)) / sz.dx1;
    if (multi_d) {
      divE += (ef.x2f(m, k, j + 1, i) - ef.x2f(m, k, j, i)) / sz.dx2;
      divB += (bf.x2f(m, k, j + 1, i) - bf.x2f(m, k, j, i)) / sz.dx2;
    }
    if (three_d) {
      divE += (ef.x3f(m, k + 1, j, i) - ef.x3f(m, k, j, i)) / sz.dx3;
      divB += (bf.x3f(m, k + 1, j, i) - bf.x3f(m, k, j, i)) / sz.dx3;
    }
    ud(m, I_EMDIV_E, k, j, i) = divE - four_pi * uj(m, I_EMJ_RHOQ, k, j, i);
    ud(m, I_EMDIV_B, k, j, i) = divB;
  });
}

//----------------------------------------------------------------------------------------
//! Internal helper: MPI- & SMR/AMR-consistent BiCGSTAB Hodge/Poisson projection
//!   div_face(F - grad_face(phi)) == target_rhs
//! i.e., -div_face(grad_face(phi)) = target_rhs - div_face(F) = b,
//! where A(phi) = -div_face(grad_face(phi)) uses `pbval_j` ghost communication +
//! `RefluxCurrentBoundary` across 2:1 AMR jumps so A(phi) is the EXACT divergence of the
//! face correction applied to `F`!

namespace {

void ApplyProjBCs(MeshBlockPack *ppack, DvceArray5D<Real> &u, const int slot,
                  const Real reflect_sgn, const bool coarse) {
  Mesh *pm = ppack->pmesh;
  if (pm->strictly_periodic) return;
  auto &indcs = pm->mb_indcs;
  auto &mb_bcs = ppack->pmb->mb_bcs;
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
  const int nmb1 = ppack->nmb_thispack - 1;

  if (pm->mesh_bcs[BoundaryFace::inner_x1] != BoundaryFlag::periodic &&
      pm->mesh_bcs[BoundaryFace::inner_x1] != BoundaryFlag::shear_periodic) {
    par_for("dec_proj_bc_x1", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j) {
      const BoundaryFlag bi = mb_bcs.d_view(m, BoundaryFace::inner_x1);
      if (bi != BoundaryFlag::block && bi != BoundaryFlag::periodic &&
          bi != BoundaryFlag::undef) {
        const Real s = (bi == BoundaryFlag::reflect) ? reflect_sgn : -1.0;
        for (int g = 0; g < ng; ++g) u(m, slot, k, j, is - g - 1) = s * u(m, slot, k, j, is + g);
      }
      const BoundaryFlag bo = mb_bcs.d_view(m, BoundaryFace::outer_x1);
      if (bo != BoundaryFlag::block && bo != BoundaryFlag::periodic &&
          bo != BoundaryFlag::undef) {
        const Real s = (bo == BoundaryFlag::reflect) ? reflect_sgn : -1.0;
        for (int g = 0; g < ng; ++g) u(m, slot, k, j, ie + g + 1) = s * u(m, slot, k, j, ie - g);
      }
    });
  }
  if (pm->one_d) return;

  if (pm->mesh_bcs[BoundaryFace::inner_x2] != BoundaryFlag::periodic) {
    par_for("dec_proj_bc_x2", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int i) {
      const BoundaryFlag bi = mb_bcs.d_view(m, BoundaryFace::inner_x2);
      if (bi != BoundaryFlag::block && bi != BoundaryFlag::periodic &&
          bi != BoundaryFlag::undef) {
        const Real s = (bi == BoundaryFlag::reflect) ? reflect_sgn : -1.0;
        for (int g = 0; g < ng; ++g) u(m, slot, k, js - g - 1, i) = s * u(m, slot, k, js + g, i);
      }
      const BoundaryFlag bo = mb_bcs.d_view(m, BoundaryFace::outer_x2);
      if (bo != BoundaryFlag::block && bo != BoundaryFlag::periodic &&
          bo != BoundaryFlag::undef) {
        const Real s = (bo == BoundaryFlag::reflect) ? reflect_sgn : -1.0;
        for (int g = 0; g < ng; ++g) u(m, slot, k, je + g + 1, i) = s * u(m, slot, k, je - g, i);
      }
    });
  }
  if (pm->two_d) return;

  if (pm->mesh_bcs[BoundaryFace::inner_x3] != BoundaryFlag::periodic) {
    par_for("dec_proj_bc_x3", DevExeSpace(), 0, nmb1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int j, const int i) {
      const BoundaryFlag bi = mb_bcs.d_view(m, BoundaryFace::inner_x3);
      if (bi != BoundaryFlag::block && bi != BoundaryFlag::periodic &&
          bi != BoundaryFlag::undef) {
        const Real s = (bi == BoundaryFlag::reflect) ? reflect_sgn : -1.0;
        for (int g = 0; g < ng; ++g) u(m, slot, ks - g - 1, j, i) = s * u(m, slot, ks + g, j, i);
      }
      const BoundaryFlag bo = mb_bcs.d_view(m, BoundaryFace::outer_x3);
      if (bo != BoundaryFlag::block && bo != BoundaryFlag::periodic &&
          bo != BoundaryFlag::undef) {
        const Real s = (bo == BoundaryFlag::reflect) ? reflect_sgn : -1.0;
        for (int g = 0; g < ng; ++g) u(m, slot, ke + g + 1, j, i) = s * u(m, slot, ke - g, j, i);
      }
    });
  }
}

void ProjectFaceField(MeshBlockPack *ppack, Maxwell *pmx,
                      DvceFaceFld4D<Real> &fld, const bool subtract_rhoq,
                      const Real reflect_sgn) {
  Mesh *pm = ppack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = ppack->pmb->mb_size;
  const int ng = indcs.ng;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = ppack->nmb_thispack;
  const int nmb1 = nmb - 1;
  const int nmb_alloc = std::max(nmb, pm->nmb_maxperrank);
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const Real four_pi = 4.0 * M_PI;

  const int n1 = nx1 + 2 * ng;
  const int n2 = (nx2 > 1) ? (nx2 + 2 * ng) : 1;
  const int n3 = (nx3 > 1) ? (nx3 + 2 * ng) : 1;

  // Contiguous LayoutRight workspaces (freed automatically when projection completes):
  //   comm_u slots: 0 = x (solution phi), 1 = p, 2 = s, 3 = pad (matches nemj = 4)
  //   wk slots:     0 = r, 1 = rhat, 2 = v, 3 = t
  DvceArray5D<Real> comm_u("dec_proj_comm_u", nmb_alloc, 4, n3, n2, n1);
  DvceArray5D<Real> comm_cu("dec_proj_comm_cu", 1, 1, 1, 1, 1);
  DvceArray5D<Real> wk("dec_proj_biwk", nmb_alloc, 4, n3, n2, n1);
  Kokkos::deep_copy(DevExeSpace(), comm_u, 0.0);
  Kokkos::deep_copy(DevExeSpace(), wk, 0.0);

  if (pm->multilevel) {
    const int cn1 = indcs.cnx1 + 2 * ng;
    const int cn2 = (indcs.cnx2 > 1) ? (indcs.cnx2 + 2 * ng) : 1;
    const int cn3 = (indcs.cnx3 > 1) ? (indcs.cnx3 + 2 * ng) : 1;
    Kokkos::realloc(comm_cu, nmb_alloc, 4, cn3, cn2, cn1);
    Kokkos::deep_copy(DevExeSpace(), comm_cu, 0.0);
  }

  DvceFaceFld4D<Real> gflx("dec_proj_gflx", nmb_alloc, n3, n2, n1);
  DvceArray5D<Real> bx1("dec_pbx1", 1, 1, 1, 1, 1);
  DvceArray5D<Real> bx2("dec_pbx2", 1, 1, 1, 1, 1);
  DvceArray5D<Real> bx3("dec_pbx3", 1, 1, 1, 1, 1);
  if (pm->multilevel) {
    Kokkos::realloc(bx1, nmb_alloc, 1, 2, nx3, nx2);
    Kokkos::realloc(bx2, nmb_alloc, 1, 2, nx3, nx1);
    Kokkos::realloc(bx3, nmb_alloc, 1, 2, nx2, nx1);
  }

  // Compute negative face gradient g = -grad_face(comm_u(:, slot_in)) and A*u = div_face(g) -> wk(:, slot_out)
  auto compute_grad_and_div = [&](const int slot_in, const int slot_out,
                                  const bool only_flux) {
    if (pm->multilevel) {
      pm->pmr->RestrictCC(comm_u, comm_cu, false);
    }
    (void) pmx->pbval_j->InitRecv(4);
    (void) pmx->pbval_j->PackAndSendCC(comm_u, comm_cu);
    (void) pmx->pbval_j->ClearSend();
    (void) pmx->pbval_j->ClearRecv();
    (void) pmx->pbval_j->RecvAndUnpackCC(comm_u, comm_cu);
    if (pm->multilevel) {
      pmx->pbval_j->FillCoarseInBndryCC(comm_u, comm_cu, false);
      ApplyProjBCs(ppack, comm_cu, slot_in, reflect_sgn, true);
      pmx->pbval_j->ProlongateCC(comm_u, comm_cu, false);
    }
    ApplyProjBCs(ppack, comm_u, slot_in, reflect_sgn, false);

    par_for("dec_proj_gx1", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      gflx.x1f(m, k, j, i) =
          -(comm_u(m, slot_in, k, j, i) - comm_u(m, slot_in, k, j, i - 1)) / size.d_view(m).dx1;
    });
    if (multi_d) {
      par_for("dec_proj_gx2", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        gflx.x2f(m, k, j, i) =
            -(comm_u(m, slot_in, k, j, i) - comm_u(m, slot_in, k, j - 1, i)) / size.d_view(m).dx2;
      });
    }
    if (three_d) {
      par_for("dec_proj_gx3", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        gflx.x3f(m, k, j, i) =
            -(comm_u(m, slot_in, k, j, i) - comm_u(m, slot_in, k - 1, j, i)) / size.d_view(m).dx3;
      });
    }

    if (pm->multilevel) {
      par_for("dec_proj_pb1", DevExeSpace(), 0, nmb1, ks, ke, js, je,
      KOKKOS_LAMBDA(const int m, const int k, const int j) {
        bx1(m, 0, 0, k - ks, j - js) = gflx.x1f(m, k, j, is);
        bx1(m, 0, 1, k - ks, j - js) = gflx.x1f(m, k, j, ie + 1);
      });
      if (multi_d) {
        par_for("dec_proj_pb2", DevExeSpace(), 0, nmb1, ks, ke, is, ie,
        KOKKOS_LAMBDA(const int m, const int k, const int i) {
          bx2(m, 0, 0, k - ks, i - is) = gflx.x2f(m, k, js, i);
          bx2(m, 0, 1, k - ks, i - is) = gflx.x2f(m, k, je + 1, i);
        });
      }
      if (three_d) {
        par_for("dec_proj_pb3", DevExeSpace(), 0, nmb1, js, je, is, ie,
        KOKKOS_LAMBDA(const int m, const int j, const int i) {
          bx3(m, 0, 0, j - js, i - is) = gflx.x3f(m, ks, j, i);
          bx3(m, 0, 1, j - js, i - is) = gflx.x3f(m, ke + 1, j, i);
        });
      }
      pmx->RefluxCurrentBoundary(bx1, bx2, bx3);
      par_for("dec_proj_upb1", DevExeSpace(), 0, nmb1, ks, ke, js, je,
      KOKKOS_LAMBDA(const int m, const int k, const int j) {
        gflx.x1f(m, k, j, is)     = bx1(m, 0, 0, k - ks, j - js);
        gflx.x1f(m, k, j, ie + 1) = bx1(m, 0, 1, k - ks, j - js);
      });
      if (multi_d) {
        par_for("dec_proj_upb2", DevExeSpace(), 0, nmb1, ks, ke, is, ie,
        KOKKOS_LAMBDA(const int m, const int k, const int i) {
          gflx.x2f(m, k, js, i)     = bx2(m, 0, 0, k - ks, i - is);
          gflx.x2f(m, k, je + 1, i) = bx2(m, 0, 1, k - ks, i - is);
        });
      }
      if (three_d) {
        par_for("dec_proj_upb3", DevExeSpace(), 0, nmb1, js, je, is, ie,
        KOKKOS_LAMBDA(const int m, const int j, const int i) {
          gflx.x3f(m, ks, j, i)     = bx3(m, 0, 0, j - js, i - is);
          gflx.x3f(m, ke + 1, j, i) = bx3(m, 0, 1, j - js, i - is);
        });
      }
    }

    if (!only_flux) {
      par_for("dec_proj_div", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        const RegionSize &sz = size.d_view(m);
        Real dv = (gflx.x1f(m, k, j, i + 1) - gflx.x1f(m, k, j, i)) / sz.dx1;
        if (multi_d) dv += (gflx.x2f(m, k, j + 1, i) - gflx.x2f(m, k, j, i)) / sz.dx2;
        if (three_d) dv += (gflx.x3f(m, k + 1, j, i) - gflx.x3f(m, k, j, i)) / sz.dx3;
        wk(m, slot_out, k, j, i) = dv;
      });
    }
  };

  const int nkji = nx3 * nx2 * nx1;
  const int nji = nx2 * nx1;
  const int nmkji = nmb * nkji;

  auto dot_vol = [&](const DvceArray5D<Real> &va, const int sa,
                     const DvceArray5D<Real> &vb, const int sb) -> Real {
    Real val = 0.0;
    Kokkos::parallel_reduce("dec_proj_dot", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int idx, Real &lsum) {
      const int m = idx / nkji;
      int rem = idx - m * nkji;
      const int k = rem / nji + ks;
      rem -= (k - ks) * nji;
      const int j = rem / nx1 + js;
      const int i = rem - (j - js) * nx1 + is;
      const RegionSize &sz = size.d_view(m);
      const Real dV = sz.dx1 * (multi_d ? sz.dx2 : 1.0) * (three_d ? sz.dx3 : 1.0);
      lsum += dV * va(m, sa, k, j, i) * vb(m, sb, k, j, i);
    }, Kokkos::Sum<Real>(val));
#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, &val, 1, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
#endif
    return val;
  };

  auto max_abs = [&](const DvceArray5D<Real> &va, const int sa) -> Real {
    Real val = 0.0;
    Kokkos::parallel_reduce("dec_proj_max", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int idx, Real &lmax) {
      const int m = idx / nkji;
      int rem = idx - m * nkji;
      const int k = rem / nji + ks;
      rem -= (k - ks) * nji;
      const int j = rem / nx1 + js;
      const int i = rem - (j - js) * nx1 + is;
      lmax = fmax(lmax, fabs(va(m, sa, k, j, i)));
    }, Kokkos::Max<Real>(val));
#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, &val, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif
    return val;
  };

  auto remove_nullspace = [&](DvceArray5D<Real> &va, const int sa) {
    if (!pm->strictly_periodic) return;
    Real sv[2] = {0.0, 0.0};
    Kokkos::parallel_reduce("dec_proj_mean", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int idx, Real &s_num, Real &s_den) {
      const int m = idx / nkji;
      int rem = idx - m * nkji;
      const int k = rem / nji + ks;
      rem -= (k - ks) * nji;
      const int j = rem / nx1 + js;
      const int i = rem - (j - js) * nx1 + is;
      const RegionSize &sz = size.d_view(m);
      const Real dV = sz.dx1 * (multi_d ? sz.dx2 : 1.0) * (three_d ? sz.dx3 : 1.0);
      s_num += dV * va(m, sa, k, j, i);
      s_den += dV;
    }, Kokkos::Sum<Real>(sv[0]), Kokkos::Sum<Real>(sv[1]));
#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, sv, 2, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
#endif
    if (sv[1] > 0.0) {
      const Real mean = sv[0] / sv[1];
      par_for("dec_proj_sub_mean", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        va(m, sa, k, j, i) -= mean;
      });
    }
  };

  // Assemble initial residual r = target_rhs - div_face(fld) in wk(:,0):
  // comm_u: 0 = x, 1 = p, 2 = s;  wk: 0 = r, 1 = rhat, 2 = v, 3 = t
  auto uj = pmx->u_j;
  par_for("dec_proj_init_r", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const RegionSize &sz = size.d_view(m);
    Real divf = (fld.x1f(m, k, j, i + 1) - fld.x1f(m, k, j, i)) / sz.dx1;
    if (multi_d) divf += (fld.x2f(m, k, j + 1, i) - fld.x2f(m, k, j, i)) / sz.dx2;
    if (three_d) divf += (fld.x3f(m, k + 1, j, i) - fld.x3f(m, k, j, i)) / sz.dx3;
    const Real target = subtract_rhoq ? (four_pi * uj(m, Maxwell::I_EMJ_RHOQ, k, j, i))
                                      : 0.0;
    const Real r0 = target - divf;
    wk(m, 0, k, j, i) = r0;
    wk(m, 1, k, j, i) = r0;
  });

  remove_nullspace(wk, 0);
  par_for("dec_proj_cp_rhat", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    wk(m, 1, k, j, i) = wk(m, 0, k, j, i);
  });

  const Real r0_max = max_abs(wk, 0);
  if (r0_max <= pmx->opt.dec_proj_tol) return;

  Real rho_prev = 1.0, alpha_cg = 1.0, omega = 1.0;
  const int max_it = std::max(1, pmx->opt.dec_proj_iters);
  const Real tol = pmx->opt.dec_proj_tol;

  for (int it = 0; it < max_it; ++it) {
    const Real rho = dot_vol(wk, 1, wk, 0);
    if (std::fabs(rho) < 1.0e-300) break;
    if (it == 0) {
      par_for("dec_proj_p0", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        comm_u(m, 1, k, j, i) = wk(m, 0, k, j, i);
      });
    } else {
      if (std::fabs(omega) < 1.0e-300) break;
      const Real beta = (rho / rho_prev) * (alpha_cg / omega);
      par_for("dec_proj_p", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        comm_u(m, 1, k, j, i) = wk(m, 0, k, j, i)
                              + beta * (comm_u(m, 1, k, j, i) - omega * wk(m, 2, k, j, i));
      });
    }

    // v = A * p (comm_u slot 1 -> wk slot 2)
    compute_grad_and_div(1, 2, false);
    remove_nullspace(wk, 2);

    const Real rhat_v = dot_vol(wk, 1, wk, 2);
    if (std::fabs(rhat_v) < 1.0e-300) break;
    alpha_cg = rho / rhat_v;

    // s = r - alpha * v (comm_u slot 2)
    par_for("dec_proj_s", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      comm_u(m, 2, k, j, i) = wk(m, 0, k, j, i) - alpha_cg * wk(m, 2, k, j, i);
    });

    if (max_abs(comm_u, 2) <= tol) {
      par_for("dec_proj_xfinal1", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        comm_u(m, 0, k, j, i) += alpha_cg * comm_u(m, 1, k, j, i);
      });
      break;
    }

    // t = A * s (comm_u slot 2 -> wk slot 3)
    compute_grad_and_div(2, 3, false);
    remove_nullspace(wk, 3);

    const Real tt = dot_vol(wk, 3, wk, 3);
    if (tt <= 1.0e-300) {
      par_for("dec_proj_xfinal2", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        comm_u(m, 0, k, j, i) += alpha_cg * comm_u(m, 1, k, j, i);
      });
      break;
    }
    omega = dot_vol(wk, 3, comm_u, 2) / tt;

    par_for("dec_proj_xr", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      comm_u(m, 0, k, j, i) += alpha_cg * comm_u(m, 1, k, j, i) + omega * comm_u(m, 2, k, j, i);
      wk(m, 0, k, j, i)      = comm_u(m, 2, k, j, i) - omega * wk(m, 3, k, j, i);
    });
    remove_nullspace(comm_u, 0);
    remove_nullspace(wk, 0);

    if (max_abs(wk, 0) <= tol) break;
    rho_prev = rho;
  }

  // Evaluate exact refluxed face gradient g = -grad_face(x) on comm_u slot 0 and add to `fld`
  compute_grad_and_div(0, 2, true);
  par_for("dec_proj_add1", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    fld.x1f(m, k, j, i) += gflx.x1f(m, k, j, i);
  });
  if (multi_d) {
    par_for("dec_proj_add2", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      fld.x2f(m, k, j, i) += gflx.x2f(m, k, j, i);
    });
  }
  if (three_d) {
    par_for("dec_proj_add3", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      fld.x3f(m, k, j, i) += gflx.x3f(m, k, j, i);
    });
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ProjectGaussLaw / ProjectDivB
//! \brief Project staggered `e_face` onto div_face(e_face) == 4*pi*rho_Q and `b_face`
//! onto div_face(b_face) == 0 to machine precision.

void Maxwell::ProjectGaussLaw() {
  if (!opt.dec_staggered) return;
  EnsureDecBuffers();
  ProjectFaceField(pmy_pack, this, e_face, true, 1.0);
}

void Maxwell::ProjectDivB() {
  if (!opt.dec_staggered) return;
  EnsureDecBuffers();
  ProjectFaceField(pmy_pack, this, b_face, false, -1.0);
}

} // namespace maxwell
