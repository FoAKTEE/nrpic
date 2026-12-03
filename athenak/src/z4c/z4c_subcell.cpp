//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file z4c_subcell.cpp
//! \brief A-posteriori subcell-limited / MOOD / FOFC fallback for Z4c spacetime evolution
//! (modeled on Velasco-Romero & Teyssier arXiv:2209.06597 / 2604.07339, Dumbser et al.
//! arXiv:2406.15798, and AthenaK's GPU-native `dyn_grmhd_fofc.cpp`).
//!
//! Pipeline per explicit 2S-RK stage (queued in `Z4c_Subcell` only when enabled):
//!   1. Form candidate stage state u_test = gam0*u0 + gam1*u1 + beta*dt*u_rhs_high in
//!      registers and evaluate GR Physical Admissibility (PAD: finiteness, alpha > 0,
//!      chi > 0, Sylvester positive-definiteness of gtilde_ij, bounded |Theta|) plus
//!      `moncen` Smooth-Extrema-Detection (SED) vetoed relaxed Numerical Admissibility
//!      (NAD: 3x3x3 Discrete Maximum Principle on chi, alpha, Khat).
//!   2. Fast-path exit on smooth flows: if zero troubled cells exist on this rank, return
//!      immediately (preserving exact 6th-order FD6 convergence with theta == 0).
//!   3. Construct 3D convex transition halo theta in {1, 3/4, 1/2, 1/4, 0} around
//!      troubled cells (avoiding artificial wave reflections across limiter boundaries).
//!   4. On the sparse subset of cells with theta > 0, evaluate compact 3-point FD2
//!      curvature/metric stencils, MUSCL `moncen` slope-limited upwind shift advection,
//!      conservative characteristic-scaled Rusanov stabilization on (u0 - u_punc), and
//!      Dominant-Energy-Cone (DEC) projected matter sources, blending convexly into u_rhs.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "driver/driver.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "utils/finite_diff.hpp"
#include "z4c/z4c.hpp"
#include "z4c/driftcontrol/driftcontrol.hpp"
#include "z4c/tmunu.hpp"
// after tmunu.hpp: tracker header defines NDIM
#include "z4c/compact_object_tracker.hpp"

namespace z4c {

//----------------------------------------------------------------------------------------
//! \fn void Z4c::SubcellOptions::Read
//! \brief Parse optional `<z4c>` subcell-limiting / FOFC parameters without adding keys
//! when absent (keeping parameter dumps of existing `.athinput` files unchanged).

void Z4c::SubcellOptions::Read(ParameterInput *pin) {
  if (pin->DoesParameterExist("z4c", "subcell_limit")) {
    enable = pin->GetBoolean("z4c", "subcell_limit");
  }
  if (pin->DoesParameterExist("z4c", "fofc")) {
    enable = enable || pin->GetBoolean("z4c", "fofc");
  }
  if (pin->DoesParameterExist("z4c", "subcell_alpha_min")) {
    alpha_min = pin->GetReal("z4c", "subcell_alpha_min");
  }
  if (pin->DoesParameterExist("z4c", "subcell_chi_min")) {
    chi_min = pin->GetReal("z4c", "subcell_chi_min");
  }
  if (pin->DoesParameterExist("z4c", "subcell_eps_gamma")) {
    eps_gamma = pin->GetReal("z4c", "subcell_eps_gamma");
  }
  if (pin->DoesParameterExist("z4c", "subcell_theta_max")) {
    theta_max = pin->GetReal("z4c", "subcell_theta_max");
  }
  if (pin->DoesParameterExist("z4c", "subcell_nad_rel")) {
    nad_rel = pin->GetReal("z4c", "subcell_nad_rel");
  }
  if (pin->DoesParameterExist("z4c", "subcell_nad_abs")) {
    nad_abs = pin->GetReal("z4c", "subcell_nad_abs");
  }
  if (pin->DoesParameterExist("z4c", "subcell_use_nad")) {
    use_nad = pin->GetBoolean("z4c", "subcell_use_nad");
  }
  if (pin->DoesParameterExist("z4c", "subcell_use_sed")) {
    use_sed = pin->GetBoolean("z4c", "subcell_use_sed");
  }
  if (pin->DoesParameterExist("z4c", "subcell_eta")) {
    eta_rusanov = pin->GetReal("z4c", "subcell_eta");
  } else if (pin->DoesParameterExist("z4c", "subcell_llf")) {
    eta_rusanov = pin->GetReal("z4c", "subcell_llf");
  }
  if (pin->DoesParameterExist("z4c", "subcell_halo")) {
    halo_radius = std::max(0, std::min(2, pin->GetInteger("z4c", "subcell_halo")));
  }
  if (pin->DoesParameterExist("z4c", "subcell_source_limit")) {
    limit_sources = pin->GetBoolean("z4c", "subcell_source_limit");
  }
  if (pin->DoesParameterExist("z4c", "subcell_amr_lock")) {
    amr_lock = pin->GetBoolean("z4c", "subcell_amr_lock");
  }

  if (enable && global_variable::my_rank == 0) {
    std::cout << "Z4c subcell MOOD/FOFC fallback enabled (chi_min=" << chi_min
              << ", alpha_min=" << alpha_min << ", eta=" << eta_rusanov
              << ", halo=" << halo_radius << ", sed=" << (use_sed ? 1 : 0)
              << ")" << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Z4c::EnsureSubcellBuffers

void Z4c::EnsureSubcellBuffers() {
  if (!subcell.enable) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int nmb = std::max(pmy_pack->nmb_thispack, pm->nmb_maxperrank);
  const int n1 = indcs.nx1 + 2 * indcs.ng;
  const int n2 = (indcs.nx2 > 1) ? (indcs.nx2 + 2 * indcs.ng) : 1;
  const int n3 = (indcs.nx3 > 1) ? (indcs.nx3 + 2 * indcs.ng) : 1;
  if (subcell_raw.extent_int(0) < nmb || subcell_raw.extent_int(3) != n1 ||
      subcell_raw.extent_int(2) != n2 || subcell_raw.extent_int(1) != n3) {
    Kokkos::realloc(subcell_raw, nmb, n3, n2, n1);
    Kokkos::realloc(subcell_theta, nmb, n3, n2, n1);
    Kokkos::deep_copy(DevExeSpace(), subcell_raw, 0);
    Kokkos::deep_copy(DevExeSpace(), subcell_theta, 0.0);
  }
}

namespace {

//----------------------------------------------------------------------------------------
//! Check GR Physical Admissibility (PAD) of a 22-component Z4c state vector u_cand
KOKKOS_INLINE_FUNCTION
bool CheckGRPad(const Real u_cand[Z4c::nz4c], const Real alpha_min, const Real chi_min,
                const Real eps_gamma, const Real theta_cap) {
  for (int n = 0; n < Z4c::nz4c; ++n) {
    if (!Kokkos::isfinite(u_cand[n])) return false;
  }
  if (u_cand[Z4c::I_Z4C_ALPHA] <= alpha_min) return false;
  if (u_cand[Z4c::I_Z4C_CHI]   <= chi_min)   return false;
  if (fabs(u_cand[Z4c::I_Z4C_THETA]) > theta_cap) return false;

  const Real gxx = u_cand[Z4c::I_Z4C_GXX];
  const Real gxy = u_cand[Z4c::I_Z4C_GXY];
  const Real gxz = u_cand[Z4c::I_Z4C_GXZ];
  const Real gyy = u_cand[Z4c::I_Z4C_GYY];
  const Real gyz = u_cand[Z4c::I_Z4C_GYZ];
  const Real gzz = u_cand[Z4c::I_Z4C_GZZ];
  if (gxx <= eps_gamma) return false;
  if (gxx * gyy - gxy * gxy <= eps_gamma) return false;
  const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
  if (det <= eps_gamma || fabs(det - 1.0) > 0.75) return false;
  return true;
}

//----------------------------------------------------------------------------------------
//! Monotonized central (`moncen`) slope limiter
KOKKOS_INLINE_FUNCTION
Real SubcellMonCen(const Real dl, const Real dr) {
  if (dl * dr <= 0.0) return 0.0;
  const Real a = 2.0 * fmin(fabs(dl), fabs(dr));
  const Real b = 0.5 * fabs(dl + dr);
  return copysign(fmin(a, b), dl + dr);
}

//----------------------------------------------------------------------------------------
//! Velasco-Romero & Teyssier (arXiv:2209.06597 Eq. 31 / `theory_wellposedness_subcell.md`
//! Eq. 5.4) Smooth Extrema Detector (SED) along axis `dir` at cell (k,j,i).
//! Returns true if the local extremum in component `ivar` of (u0 - u_punc) is smooth
//! (alpha_min == 1 across {c-1, c, c+1}), vetoing false NAD triggers on smooth peaks!
KOKKOS_INLINE_FUNCTION
Real EvalReg(const DvceArray5D<Real> &u0, const DvceArray5D<Real> &up,
             const bool has_punc, const int m, const int ivar,
             const int k, const int j, const int i) {
  return has_punc ? (u0(m, ivar, k, j, i) - up(m, ivar, k, j, i))
                  : u0(m, ivar, k, j, i);
}

KOKKOS_INLINE_FUNCTION
Real SmoothAlpha1D(const Real qm2, const Real qm1, const Real q0,
                   const Real qp1, const Real qp2) {
  // Centered first derivatives (up to common 1/(2 dx) scale, which cancels in ratios!)
  const Real d_m1 = q0  - qm2;
  const Real d_0  = qp1 - qm1;
  const Real d_p1 = qp2 - q0;

  const Real sc = 0.5 * (d_p1 - d_m1);
  const Real sl = d_0  - d_m1;
  const Real sr = d_p1 - d_0;

  if (fabs(sc) <= 1.0e-14 * (fabs(d_m1) + fabs(d_0) + fabs(d_p1) + 1.0e-30)) {
    return 1.0;
  }
  Real al = 1.0, ar = 1.0;
  if (sc < 0.0) {
    al = fmin(1.0, fmin(2.0 * sl, 0.0) / sc);
    ar = fmin(1.0, fmin(2.0 * sr, 0.0) / sc);
  } else {
    al = fmin(1.0, fmax(2.0 * sl, 0.0) / sc);
    ar = fmin(1.0, fmax(2.0 * sr, 0.0) / sc);
  }
  return fmin(al, ar);
}

KOKKOS_INLINE_FUNCTION
bool IsSmoothExtremum(const DvceArray5D<Real> &u0, const DvceArray5D<Real> &up,
                      const bool has_punc, const int m, const int ivar,
                      const int k, const int j, const int i,
                      const int n3, const int n2, const int n1,
                      const bool multi_d, const bool three_d) {
  // Along x1: check alpha at i-1, i, i+1 (clamping indices into [0, n1-1])
  for (int s = -1; s <= 1; ++s) {
    const int ic = i + s;
    const int im2 = (ic - 2 < 0) ? 0 : ic - 2;
    const int im1 = (ic - 1 < 0) ? 0 : ic - 1;
    const int ip1 = (ic + 1 >= n1) ? (n1 - 1) : ic + 1;
    const int ip2 = (ic + 2 >= n1) ? (n1 - 1) : ic + 2;
    const Real a = SmoothAlpha1D(
        EvalReg(u0, up, has_punc, m, ivar, k, j, im2),
        EvalReg(u0, up, has_punc, m, ivar, k, j, im1),
        EvalReg(u0, up, has_punc, m, ivar, k, j, ic),
        EvalReg(u0, up, has_punc, m, ivar, k, j, ip1),
        EvalReg(u0, up, has_punc, m, ivar, k, j, ip2));
    if (a < 1.0 - 1.0e-9) return false;
  }
  if (multi_d) {
    for (int s = -1; s <= 1; ++s) {
      const int jc = j + s;
      const int jm2 = (jc - 2 < 0) ? 0 : jc - 2;
      const int jm1 = (jc - 1 < 0) ? 0 : jc - 1;
      const int jp1 = (jc + 1 >= n2) ? (n2 - 1) : jc + 1;
      const int jp2 = (jc + 2 >= n2) ? (n2 - 1) : jc + 2;
      const Real a = SmoothAlpha1D(
          EvalReg(u0, up, has_punc, m, ivar, k, jm2, i),
          EvalReg(u0, up, has_punc, m, ivar, k, jm1, i),
          EvalReg(u0, up, has_punc, m, ivar, k, jc,  i),
          EvalReg(u0, up, has_punc, m, ivar, k, jp1, i),
          EvalReg(u0, up, has_punc, m, ivar, k, jp2, i));
      if (a < 1.0 - 1.0e-9) return false;
    }
  }
  if (three_d) {
    for (int s = -1; s <= 1; ++s) {
      const int kc = k + s;
      const int km2 = (kc - 2 < 0) ? 0 : kc - 2;
      const int km1 = (kc - 1 < 0) ? 0 : kc - 1;
      const int kp1 = (kc + 1 >= n3) ? (n3 - 1) : kc + 1;
      const int kp2 = (kc + 2 >= n3) ? (n3 - 1) : kc + 2;
      const Real a = SmoothAlpha1D(
          EvalReg(u0, up, has_punc, m, ivar, km2, j, i),
          EvalReg(u0, up, has_punc, m, ivar, km1, j, i),
          EvalReg(u0, up, has_punc, m, ivar, kc,  j, i),
          EvalReg(u0, up, has_punc, m, ivar, kp1, j, i),
          EvalReg(u0, up, has_punc, m, ivar, kp2, j, i));
      if (a < 1.0 - 1.0e-9) return false;
    }
  }
  return true;
}

//----------------------------------------------------------------------------------------
//! MUSCL / `moncen` slope-limited upwind shift advection (Eq. 5.6):
//! reduces to 1st-order monotone upwind at non-smooth extrema where slopes change sign.
KOKKOS_INLINE_FUNCTION
Real UpwindShift1D(const Real beta, const Real idx_a,
                   const Real um2, const Real um1, const Real u0,
                   const Real up1, const Real up2, const bool has_ng2) {
  if (!has_ng2) {
    return (beta > 0.0) ? (beta * idx_a * (u0 - um1))
                        : (beta * idx_a * (up1 - u0));
  }
  if (beta > 0.0) {
    const Real s_m1 = SubcellMonCen(um1 - um2, u0 - um1);
    const Real s_0  = SubcellMonCen(u0 - um1,  up1 - u0);
    const Real uL_p = u0  + 0.5 * s_0;
    const Real uL_m = um1 + 0.5 * s_m1;
    return beta * idx_a * (uL_p - uL_m);
  } else {
    const Real s_0  = SubcellMonCen(u0 - um1,  up1 - u0);
    const Real s_p1 = SubcellMonCen(up1 - u0,  up2 - up1);
    const Real uR_p = up1 - 0.5 * s_p1;
    const Real uR_m = u0  - 0.5 * s_0;
    return beta * idx_a * (uR_p - uR_m);
  }
}

KOKKOS_INLINE_FUNCTION
Real UpwindAdvectSlot(const DvceArray5D<Real> &u, const int m, const int slot,
                      const int k, const int j, const int i,
                      const Real b0, const Real b1, const Real b2,
                      const Real idx[3], const bool multi_d, const bool three_d,
                      const bool has_ng2) {
  Real adv = UpwindShift1D(
      b0, idx[0],
      has_ng2 ? u(m, slot, k, j, i - 2) : u(m, slot, k, j, i - 1),
      u(m, slot, k, j, i - 1), u(m, slot, k, j, i), u(m, slot, k, j, i + 1),
      has_ng2 ? u(m, slot, k, j, i + 2) : u(m, slot, k, j, i + 1), has_ng2);
  if (multi_d) {
    adv += UpwindShift1D(
        b1, idx[1],
        has_ng2 ? u(m, slot, k, j - 2, i) : u(m, slot, k, j - 1, i),
        u(m, slot, k, j - 1, i), u(m, slot, k, j, i), u(m, slot, k, j + 1, i),
        has_ng2 ? u(m, slot, k, j + 2, i) : u(m, slot, k, j + 1, i), has_ng2);
  }
  if (three_d) {
    adv += UpwindShift1D(
        b2, idx[2],
        has_ng2 ? u(m, slot, k - 2, j, i) : u(m, slot, k - 1, j, i),
        u(m, slot, k - 1, j, i), u(m, slot, k, j, i), u(m, slot, k + 1, j, i),
        has_ng2 ? u(m, slot, k + 2, j, i) : u(m, slot, k + 1, j, i), has_ng2);
  }
  return adv;
}

//----------------------------------------------------------------------------------------
//! Local Z4c maximum coordinate characteristic speed s_{max,a} at cell (m,k,j,i)
KOKKOS_INLINE_FUNCTION
Real LocalZ4cMaxSpeed(const DvceArray5D<Real> &u, const Real exp_oopsi4,
                      const Real chi_floor, const Z4c::Options &opt,
                      const int dir, const int m, const int k, const int j, const int i) {
  const Real gxx = u(m, Z4c::I_Z4C_GXX, k, j, i), gxy = u(m, Z4c::I_Z4C_GXY, k, j, i), gxz = u(m, Z4c::I_Z4C_GXZ, k, j, i);
  const Real gyy = u(m, Z4c::I_Z4C_GYY, k, j, i), gyz = u(m, Z4c::I_Z4C_GYZ, k, j, i), gzz = u(m, Z4c::I_Z4C_GZZ, k, j, i);
  const Real raw_det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
  const Real u_chi = u(m, Z4c::I_Z4C_CHI, k, j, i);
  const Real u_alp = u(m, Z4c::I_Z4C_ALPHA, k, j, i);
  const Real u_bet = u(m, Z4c::I_Z4C_BETAX + dir, k, j, i);
  if (!Kokkos::isfinite(raw_det + u_chi + u_alp + u_bet)) return 2.0;
  Real gt_uu = 1.0;
  if (raw_det > 1.0e-12) {
    gt_uu = ((dir == 0) ? (gyy * gzz - gyz * gyz)
           : (dir == 1) ? (gxx * gzz - gxz * gxz) : (gxx * gyy - gxy * gxy)) / raw_det;
    if (!Kokkos::isfinite(gt_uu) || gt_uu <= 0.0) gt_uu = 1.0;
  }
  const Real chi = fmax(u_chi, fmax(chi_floor, 1.0e-30));
  const Real oopsi4 = (u_chi <= 0.0 && chi_floor <= 0.0 && exp_oopsi4 > 0.0) ? 0.0 : pow(chi, exp_oopsi4);
  const Real alp = fabs(u_alp), gamma_uu = fmax(oopsi4 * gt_uu, 0.0);
  const Real f_lapse = fmax(0.0, opt.lapse_oplog * opt.lapse_harmonicf + opt.lapse_harmonic * alp +
                            ((opt.lapse_volume != 0.0) ? opt.lapse_volume / sqrt(fmax(chi, 1.0e-30)) : 0.0));
  const Real c_shift = sqrt((4.0 / 3.0) * fmax(0.0, opt.shift_ggamma + opt.shift_alpha2ggamma * alp * alp) * gt_uu);
  const Real s_max = fabs(u_bet) + fmax(fmax(alp * sqrt(gamma_uu), sqrt(alp * f_lapse * gamma_uu)), c_shift);
  return Kokkos::isfinite(s_max) ? s_max : 2.0;
}

KOKKOS_INLINE_FUNCTION
Real SubcellStageLimiter(const Real e0, const Real de, const Real s0[3], const Real ds[3],
                         const Real g_uu[3][3], const Real oopsi4, const Real cs) {
  if (cs <= 0.0 || e0 <= 0.0) return 0.0;
  Real theta = 1.0;
  if (e0 + cs * de < 0.0) {
    theta = (de < 0.0) ? fmax(0.0, e0 / (-cs * de)) : 0.0;
  }
  for (int it = 0; it < 5; ++it) {
    const Real e_s = e0 + theta * cs * de;
    const Real s_s[3] = {s0[0] + theta * cs * ds[0],
                         s0[1] + theta * cs * ds[1],
                         s0[2] + theta * cs * ds[2]};
    Real s2 = 0.0;
    for (int a = 0; a < 3; ++a)
      for (int b = 0; b < 3; ++b)
        s2 += oopsi4 * g_uu[a][b] * s_s[a] * s_s[b];
    if (e_s >= 0.0 && s2 <= (1.0 + 1.0e-12) * e_s * e_s) return theta;
    theta *= 0.5;
  }
  return 0.0;
}

KOKKOS_INLINE_FUNCTION
bool IsSomBoundaryFace(const BoundaryFlag bf, const bool user_sbc) {
  return bf == BoundaryFlag::outflow
      || bf == BoundaryFlag::diode
      || bf == BoundaryFlag::vacuum
      || (bf == BoundaryFlag::user && user_sbc);
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Z4c::SubcellFallback
//! \brief Execute a-posteriori troubled-cell detection, 3D convex halo construction, and
//! compact 3-point subcell-stabilized Z4c RHS blending.

TaskStatus Z4c::SubcellFallback(Driver *pdriver, int stage) {
  if (!subcell.enable || pdriver == nullptr || stage < 1) {
    return TaskStatus::complete;
  }
  EnsureSubcellBuffers();

  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  auto &mb_bcs = pmy_pack->pmb->mb_bcs;
  const int ng = indcs.ng;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng;
  const int n2 = (nx2 > 1) ? (nx2 + 2 * ng) : 1;
  const int n3 = (nx3 > 1) ? (nx3 + 2 * ng) : 1;
  const int nmb = pmy_pack->nmb_thispack;
  const int nmb1 = nmb - 1;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const bool has_ng2 = (ng >= 2);

  const Real gam0 = pdriver->gam0[stage - 1];
  const Real gam1 = pdriver->gam1[stage - 1];
  const Real beta_dt = pdriver->beta[stage - 1] * pm->dt;

  const bool has_punc = use_punc_ko && (u_punc.extent_int(0) >= nmb);
  auto u0_ = u0;
  auto u1_ = u1;
  auto urhs_ = u_rhs;
  auto up_ = u_punc;
  auto raw_ = subcell_raw;
  auto theta_ = subcell_theta;
  const SubcellOptions sc = subcell;
  const bool user_sbc = opt.user_Sbc;

  Kokkos::deep_copy(DevExeSpace(), raw_, 0);

  // ---- Pass 1: GR-PAD + SED-guarded relaxed-NAD detection on active cells
  const int nkji = nx3 * nx2 * nx1;
  const int nji = nx2 * nx1;
  const int nmkji = nmb * nkji;
  std::int64_t n_raw = 0;

  Kokkos::parallel_reduce("z4c_subcell_detect",
                          Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int idx, std::int64_t &lcnt) {
    const int m = idx / nkji;
    int rem = idx - m * nkji;
    const int k = rem / nji + ks;
    rem -= (k - ks) * nji;
    const int j = rem / nx1 + js;
    const int i = rem - (j - js) * nx1 + is;

    Real u_cand[nz4c];
    for (int n = 0; n < nz4c; ++n) {
      u_cand[n] = gam0 * u0_(m, n, k, j, i) + gam1 * u1_(m, n, k, j, i)
                + beta_dt * urhs_(m, n, k, j, i);
    }

    const RegionSize &sz = size.d_view(m);
    Real dxmin = sz.dx1;
    if (multi_d) dxmin = fmin(dxmin, sz.dx2);
    if (three_d) dxmin = fmin(dxmin, sz.dx3);
    const Real theta_cap = fmax(sc.theta_max, 0.5 / fmax(dxmin, 1.0e-30));

    bool bad = !CheckGRPad(u_cand, sc.alpha_min, sc.chi_min, sc.eps_gamma, theta_cap);

    // Skip NAD on outermost physical Sommerfeld boundary layer (PAD still active above!)
    if (!bad && sc.use_nad) {
      const bool on_som_bndry =
          (i == is && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::inner_x1), user_sbc)) ||
          (i == ie && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::outer_x1), user_sbc)) ||
          (multi_d && j == js && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::inner_x2), user_sbc)) ||
          (multi_d && j == je && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::outer_x2), user_sbc)) ||
          (three_d && k == ks && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::inner_x3), user_sbc)) ||
          (three_d && k == ke && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::outer_x3), user_sbc));

      if (!on_som_bndry) {
        const int vars[3] = {I_Z4C_CHI, I_Z4C_ALPHA, I_Z4C_KHAT};
        const int kd = three_d ? 1 : 0;
        const int jd = multi_d ? 1 : 0;
        for (int v = 0; v < 3 && !bad; ++v) {
          const int iv = vars[v];
          const Real q_cand = has_punc ? (u_cand[iv] - up_(m, iv, k, j, i)) : u_cand[iv];
          Real qmin =  1.0e300;
          Real qmax = -1.0e300;
          for (int dk = -kd; dk <= kd; ++dk) {
            for (int dj = -jd; dj <= jd; ++dj) {
              for (int di = -1; di <= 1; ++di) {
                const Real q0 = EvalReg(u0_, up_, has_punc, m, iv, k + dk, j + dj, i + di);
                qmin = fmin(qmin, q0);
                qmax = fmax(qmax, q0);
              }
            }
          }
          const Real delta_q = fmax(sc.nad_rel * (qmax - qmin), sc.nad_abs);
          if (q_cand < qmin - delta_q || q_cand > qmax + delta_q) {
            const bool smooth = sc.use_sed &&
                IsSmoothExtremum(u0_, up_, has_punc, m, iv, k, j, i,
                                 n3, n2, n1, multi_d, three_d);
            if (!smooth) {
              bad = true;
            }
          }
        }
      }
    }

    if (bad) {
      raw_(m, k, j, i) = 1;
      lcnt += 1;
    }
  }, Kokkos::Sum<std::int64_t>(n_raw));

  n_subcell_raw_last = n_raw;
  if (n_raw == 0) {
    Kokkos::deep_copy(DevExeSpace(), theta_, 0.0);
    n_subcell_last = 0;
    return TaskStatus::complete;
  }

  // ---- Pass 2: Build 3D smooth transition halo theta in {1, 3/4, 1/2, 1/4, 0} (Eq. 5.5)
  const int R = sc.halo_radius;
  const int Rj = multi_d ? R : 0;
  const int Rk = three_d ? R : 0;
  std::int64_t n_blend = 0;

  Kokkos::deep_copy(DevExeSpace(), theta_, 0.0);
  Kokkos::parallel_reduce("z4c_subcell_halo",
                          Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int idx, std::int64_t &lcnt) {
    const int m = idx / nkji;
    int rem = idx - m * nkji;
    const int k = rem / nji + ks;
    rem -= (k - ks) * nji;
    const int j = rem / nx1 + js;
    const int i = rem - (j - js) * nx1 + is;

    Real th = 0.0;
    for (int dk = -Rk; dk <= Rk; ++dk) {
      const int kk = k + dk;
      if (kk < ks || kk > ke) continue;
      for (int dj = -Rj; dj <= Rj; ++dj) {
        const int jj = j + dj;
        if (jj < js || jj > je) continue;
        for (int di = -R; di <= R; ++di) {
          const int ii = i + di;
          if (ii < is || ii > ie) continue;
          if (raw_(m, kk, jj, ii) == 0) continue;
          const int ax = (di < 0) ? -di : di;
          const int ay = (dj < 0) ? -dj : dj;
          const int az = (dk < 0) ? -dk : dk;
          const int dinf = (ax > ay) ? ((ax > az) ? ax : az) : ((ay > az) ? ay : az);
          const int d1 = ax + ay + az;
          Real w = 0.0;
          if (dinf == 0) {
            w = 1.0;
          } else if (dinf == 1) {
            w = (d1 == 1) ? 0.75 : 0.50;
          } else if (dinf == 2) {
            w = 0.25;
          }
          if (w > th) th = w;
        }
      }
    }
    theta_(m, k, j, i) = th;
    if (th > 0.0) lcnt += 1;
  }, Kokkos::Sum<std::int64_t>(n_blend));

  n_subcell_last = n_blend;
  n_subcell_total += n_blend;

  // ---- Prepare drift-control, GaugeExt, and matter-source descriptors matching CalcRHS
  const Real time = pm->time;
  const Options opt_v = opt;
  const GaugeExt gx = MakeGaugeExt(gext, ptracker);

  bool dc_on        = opt.enable_driftcontrol;
  int  dc_variety   = opt.dc_variety;
  Real dc_inv_s2    = 0.0;
  Real dc_inv_tau[3] = {0.0, 0.0, 0.0};
  Real dc_c[3]      = {0.0, 0.0, 0.0};
  Real dc_corr[3]   = {0.0, 0.0, 0.0};
  Real dc_target[3] = {0.0, 0.0, 0.0};
  Real dc_gsupp[3]  = {0.0, 0.0, 0.0};
  if (dc_on && pdrift_control != nullptr) {
    DriftControl *pdc = pdrift_control.get();
    Real const fixed[3] = {opt.dc_fixed_x, opt.dc_fixed_y, opt.dc_fixed_z};
    dc_inv_s2 = 1.0 / SQR(opt.dc_damping_scale);
    for (int a = 0; a < 3; ++a) {
      dc_c[a] = (opt.dc_gaussian_center == DriftControl::CenterTracker)
              ? pdc->GetPos(a) : fixed[a];
    }
    if (dc_variety == DriftControl::Relaxation) {
      for (int a = 0; a < 3; ++a) {
        dc_inv_tau[a] = 1.0 / opt.dc_relaxation_time;
        Real const e = pdc->GetPos(a) - fixed[a];
        dc_target[a] = opt.dc_kappa * e;
        if (opt.dc_gamma_suppress > 0.0) {
          Real const sc_f = 1.0 / (1.0 + opt.dc_gamma_suppress
                                       * Kokkos::fabs(e) / opt.dc_damping_scale);
          dc_gsupp[a] = opt.shift_ggamma * (1.0 - sc_f);
        }
      }
    } else if (dc_variety == DriftControl::PID) {
      for (int a = 0; a < 3; ++a) {
        Real const e = pdc->GetPos(a) - fixed[a];
        dc_corr[a] = -(opt.dc_Kp * e + opt.dc_Ki * pdc->GetIntegral(a)
                     + opt.dc_Kd * pdc->GetVel(a));
      }
    } else if (dc_variety == DriftControl::BDOB) {
      for (int a = 0; a < 3; ++a) dc_corr[a] = -pdc->GetU(a);
    } else if (dc_variety == DriftControl::DOB) {
      Real const wc2  = SQR(opt.dc_omega_c);
      Real const twzc = 2.0 * opt.dc_zeta * opt.dc_omega_c;
      for (int a = 0; a < 3; ++a) {
        Real const e    = pdc->GetPos(a) - fixed[a];
        Real const v    = pdc->GetVel(a);
        Real const fhat = pdc->GetP(a) + opt.dc_omega_o * v;
        dc_corr[a] = -(wc2 * e + twzc * v + fhat);
      }
    } else {
      Real const tau      = opt.dc_damping_time;
      Real const zeta     = opt.dc_damping_coeff;
      Real const inv_tau2 = 1.0 / SQR(tau);
      for (int a = 0; a < 3; ++a) {
        dc_corr[a] = -(2.0 * tau * zeta * pdc->GetVel(a)
                     + (pdc->GetPos(a) - fixed[a])) * inv_tau2;
      }
    }
    if (dc_variety != DriftControl::BDOB) {
      Real const dc_gain[3] = {opt.dc_gain_x, opt.dc_gain_y, opt.dc_gain_z};
      Real const dc_ramp = pdc->RampFactor(time);
      for (int a = 0; a < 3; ++a) {
        dc_corr[a]    *= dc_gain[a] * dc_ramp;
        dc_gsupp[a]   *= dc_gain[a] * dc_ramp;
        dc_inv_tau[a] *= dc_gain[a] * dc_ramp;
      }
    }
  }

  const bool is_vacuum = (pmy_pack->ptmunu == nullptr);
  Tmunu::Tmunu_vars tmunu;
  bool mdens = false, mstage = false;
  Real lam8 = 0.0, cs = 0.0, dt_stage = 0.0;
  DvceArray5D<Real> u_d0, u_d1;
  if (!is_vacuum) {
    if (pmy_pack->ptmunu->use_total) {
      tmunu = pmy_pack->ptmunu->tmunu_tot;
    } else if (pmy_pack->ptmunu->stage_extrap) {
      mstage = true;
      mdens = true;
      lam8 = pmy_pack->ptmunu->lambda8pi;
      u_d0 = pmy_pack->ptmunu->u_tmunu_d0;
      u_d1 = pmy_pack->ptmunu->u_tmunu_d1;
      cs = (stage >= 1 && stage <= 4) ? pdriver->c_stage[stage - 1] : 0.0;
      dt_stage = pmy_pack->ptmunu->stage_rate_mode
                   ? (pmy_pack->ptmunu->stage_tau + cs * pm->dt) : cs;
      tmunu = pmy_pack->ptmunu->tmunu;
    } else {
      mdens = pmy_pack->ptmunu->step_density;
      tmunu = mdens ? pmy_pack->ptmunu->tmunu_step : pmy_pack->ptmunu->tmunu;
      lam8 = mdens ? pmy_pack->ptmunu->lambda8pi : 0.0;
    }
  }

  auto z4c_v = z4c;
  const Real exp_oopsi4 = -4.0 / opt.chi_psi_power;
  const Real exp_oopsi2 = -2.0 / opt.chi_psi_power;
  const Real chi_safe_floor = std::max({opt.chi_div_floor, sc.chi_min, static_cast<Real>(1.0e-12)});

  // ---- Pass 3: Sparse compact 3-pt FD2 + MUSCL upwind + Rusanov + DEC source fallback
  par_for("z4c_subcell_rhs", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    Real th = theta_(m, k, j, i);
    if (th <= 0.0) return;

    const bool on_som_bndry =
        (i == is && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::inner_x1), user_sbc)) ||
        (i == ie && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::outer_x1), user_sbc)) ||
        (multi_d && j == js && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::inner_x2), user_sbc)) ||
        (multi_d && j == je && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::outer_x2), user_sbc)) ||
        (three_d && k == ks && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::inner_x3), user_sbc)) ||
        (three_d && k == ke && IsSomBoundaryFace(mb_bcs.d_view(m, BoundaryFace::outer_x3), user_sbc));
    // Preserve outgoing Sommerfeld RHS on boundary halo cells unless PAD itself failed
    if (on_som_bndry && raw_(m, k, j, i) == 0) return;

    const RegionSize &sz = size.d_view(m);
    const Real idx[3] = {
      1.0 / sz.dx1,
      multi_d ? (1.0 / sz.dx2) : 0.0,
      three_d ? (1.0 / sz.dx3) : 0.0
    };

    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> Gamma_u, DA_u;
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> g_uu, A_uu, AA_dd, R_dd, Rphi_dd;
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> Ddalpha_dd, Ddphi_dd;
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 3> Gamma_ddd, Gamma_udd;
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dalpha_d, ddbeta_d, dchi_d, dphi_d;
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dKhat_d, dTheta_d;
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> ddalpha_dd, ddchi_dd;
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 2> dbeta_du, dGam_du;
    AthenaPointTensor<Real, TensorSymm::SYM2,  3, 3> dg_ddd;
    AthenaPointTensor<Real, TensorSymm::ISYM2, 3, 3> ddbeta_ddu;
    AthenaPointTensor<Real, TensorSymm::SYM22, 3, 4> ddg_dddd;
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> LGam_u, Lbeta_u;
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> Lg_dd, LA_dd;

    Gamma_u.ZeroClear(); DA_u.ZeroClear(); ddbeta_d.ZeroClear();
    AA_dd.ZeroClear(); R_dd.ZeroClear(); A_uu.ZeroClear(); Gamma_udd.ZeroClear();

    // Compact 3-point 2nd-order centered derivatives (`NGHOST = 2` uses only c-1, c, c+1)
    for (int a = 0; a < 3; ++a) {
      dalpha_d(a) = Dx<2>(a, idx, z4c_v.alpha,  m, k, j, i);
      dchi_d(a)   = Dx<2>(a, idx, z4c_v.chi,    m, k, j, i);
      dKhat_d(a)  = Dx<2>(a, idx, z4c_v.vKhat,  m, k, j, i);
      dTheta_d(a) = Dx<2>(a, idx, z4c_v.vTheta, m, k, j, i);
    }
    for (int a = 0; a < 3; ++a)
      for (int b = 0; b < 3; ++b) {
        dbeta_du(b, a) = Dx<2>(b, idx, z4c_v.beta_u, m, a, k, j, i);
        dGam_du(b, a)  = Dx<2>(b, idx, z4c_v.vGam_u, m, a, k, j, i);
      }
    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b)
        for (int c = 0; c < 3; ++c)
          dg_ddd(c, a, b) = Dx<2>(c, idx, z4c_v.g_dd, m, a, b, k, j, i);

    for (int a = 0; a < 3; ++a) {
      ddalpha_dd(a, a) = Dxx<2>(a, idx, z4c_v.alpha, m, k, j, i);
      ddchi_dd(a, a)   = Dxx<2>(a, idx, z4c_v.chi,   m, k, j, i);
      for (int b = a + 1; b < 3; ++b) {
        ddalpha_dd(a, b) = Dxy<2>(a, b, idx, z4c_v.alpha, m, k, j, i);
        ddchi_dd(a, b)   = Dxy<2>(a, b, idx, z4c_v.chi,   m, k, j, i);
      }
    }
    for (int c = 0; c < 3; ++c)
      for (int a = 0; a < 3; ++a) {
        ddbeta_ddu(a, a, c) = Dxx<2>(a, idx, z4c_v.beta_u, m, c, k, j, i);
        for (int b = a + 1; b < 3; ++b)
          ddbeta_ddu(a, b, c) = Dxy<2>(a, b, idx, z4c_v.beta_u, m, c, k, j, i);
      }
    for (int c = 0; c < 3; ++c)
      for (int d = c; d < 3; ++d)
        for (int a = 0; a < 3; ++a) {
          ddg_dddd(a, a, c, d) = Dxx<2>(a, idx, z4c_v.g_dd, m, c, d, k, j, i);
          for (int b = a + 1; b < 3; ++b)
            ddg_dddd(a, b, c, d) = Dxy<2>(a, b, idx, z4c_v.g_dd, m, c, d, k, j, i);
        }

    // MUSCL / `moncen` slope-limited upwind shift Lie advection (Eq. 5.6)
    const Real bx = z4c_v.beta_u(m, 0, k, j, i);
    const Real by = z4c_v.beta_u(m, 1, k, j, i);
    const Real bz = z4c_v.beta_u(m, 2, k, j, i);
    Real Lalpha = UpwindAdvectSlot(u0_, m, I_Z4C_ALPHA, k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
    Real Lchi   = UpwindAdvectSlot(u0_, m, I_Z4C_CHI,   k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
    Real LKhat  = UpwindAdvectSlot(u0_, m, I_Z4C_KHAT,  k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
    Real LTheta = UpwindAdvectSlot(u0_, m, I_Z4C_THETA, k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
    for (int b = 0; b < 3; ++b) {
      Lbeta_u(b) = UpwindAdvectSlot(u0_, m, I_Z4C_BETAX + b, k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
      LGam_u(b)  = UpwindAdvectSlot(u0_, m, I_Z4C_GAMX  + b, k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
    }
    const int g_slots[3][3] = {
      {I_Z4C_GXX, I_Z4C_GXY, I_Z4C_GXZ},
      {I_Z4C_GXY, I_Z4C_GYY, I_Z4C_GYZ},
      {I_Z4C_GXZ, I_Z4C_GYZ, I_Z4C_GZZ}
    };
    const int a_slots[3][3] = {
      {I_Z4C_AXX, I_Z4C_AXY, I_Z4C_AXZ},
      {I_Z4C_AXY, I_Z4C_AYY, I_Z4C_AYZ},
      {I_Z4C_AXZ, I_Z4C_AYZ, I_Z4C_AZZ}
    };
    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b) {
        Lg_dd(a, b) = UpwindAdvectSlot(u0_, m, g_slots[a][b], k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
        LA_dd(a, b) = UpwindAdvectSlot(u0_, m, a_slots[a][b], k, j, i, bx, by, bz, idx, multi_d, three_d, has_ng2);
      }

    const Real K = z4c_v.vKhat(m, k, j, i) + 2.0 * z4c_v.vTheta(m, k, j, i);
    const Real detg = fmax(adm::SpatialDet(
        z4c_v.g_dd(m,0,0,k,j,i), z4c_v.g_dd(m,0,1,k,j,i), z4c_v.g_dd(m,0,2,k,j,i),
        z4c_v.g_dd(m,1,1,k,j,i), z4c_v.g_dd(m,1,2,k,j,i), z4c_v.g_dd(m,2,2,k,j,i)), 1.0e-12);
    adm::SpatialInv(1.0 / detg,
        z4c_v.g_dd(m,0,0,k,j,i), z4c_v.g_dd(m,0,1,k,j,i), z4c_v.g_dd(m,0,2,k,j,i),
        z4c_v.g_dd(m,1,1,k,j,i), z4c_v.g_dd(m,1,2,k,j,i), z4c_v.g_dd(m,2,2,k,j,i),
        &g_uu(0,0), &g_uu(0,1), &g_uu(0,2), &g_uu(1,1), &g_uu(1,2), &g_uu(2,2));

    for (int c = 0; c < 3; ++c)
      for (int a = 0; a < 3; ++a)
        for (int b = a; b < 3; ++b)
          Gamma_ddd(c, a, b) = 0.5 * (dg_ddd(a, b, c) + dg_ddd(b, a, c) - dg_ddd(c, a, b));
    for (int c = 0; c < 3; ++c)
      for (int a = 0; a < 3; ++a)
        for (int b = a; b < 3; ++b)
          for (int d = 0; d < 3; ++d)
            Gamma_udd(c, a, b) += g_uu(c, d) * Gamma_ddd(d, a, b);
    for (int a = 0; a < 3; ++a)
      for (int b = 0; b < 3; ++b)
        for (int c = 0; c < 3; ++c)
          Gamma_u(a) += g_uu(b, c) * Gamma_udd(a, b, c);

    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b) {
        for (int c = 0; c < 3; ++c) {
          R_dd(a, b) += 0.5 * (z4c_v.g_dd(m,c,a,k,j,i) * dGam_du(b, c) +
                               z4c_v.g_dd(m,c,b,k,j,i) * dGam_du(a, c) +
                               Gamma_u(c) * (Gamma_ddd(a, b, c) + Gamma_ddd(b, a, c)));
        }
        for (int c = 0; c < 3; ++c)
          for (int d = 0; d < 3; ++d)
            R_dd(a, b) -= 0.5 * g_uu(c, d) * ddg_dddd(c, d, a, b);
        for (int c = 0; c < 3; ++c)
          for (int d = 0; d < 3; ++d)
            for (int e = 0; e < 3; ++e)
              R_dd(a, b) += g_uu(c, d) * (
                  Gamma_udd(e, c, a) * Gamma_ddd(b, e, d) +
                  Gamma_udd(e, c, b) * Gamma_ddd(a, e, d) +
                  Gamma_udd(e, a, d) * Gamma_ddd(e, c, b));
      }

    const Real chi_guarded = fmax(z4c_v.chi(m, k, j, i), chi_safe_floor);
    const Real oopsi4 = pow(chi_guarded, exp_oopsi4);
    for (int a = 0; a < 3; ++a) {
      dphi_d(a) = dchi_d(a) / (chi_guarded * opt_v.chi_psi_power);
    }
    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b) {
        Ddphi_dd(a, b) = ddchi_dd(a, b) / (chi_guarded * opt_v.chi_psi_power)
                       - opt_v.chi_psi_power * dphi_d(a) * dphi_d(b);
        for (int c = 0; c < 3; ++c)
          Ddphi_dd(a, b) -= Gamma_udd(c, a, b) * dphi_d(c);
      }

    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b) {
        Rphi_dd(a, b) = 4.0 * dphi_d(a) * dphi_d(b) - 2.0 * Ddphi_dd(a, b);
        for (int c = 0; c < 3; ++c)
          for (int d = 0; d < 3; ++d)
            Rphi_dd(a, b) -= 2.0 * z4c_v.g_dd(m,a,b,k,j,i) * g_uu(c, d)
                           * (Ddphi_dd(c, d) + 2.0 * dphi_d(c) * dphi_d(d));
      }

    // Matter stress-energy with optional Dominant-Energy-Cone (DEC) projection
    Real mfac = 1.0, mE = 0.0, S = 0.0;
    Real mS_d[3] = {0.0, 0.0, 0.0};
    Real mS_dd[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
    if (!is_vacuum) {
      if (mdens) mfac = pow(chi_guarded, -6.0 / opt_v.chi_psi_power);
      if (mstage) {
        const int ik = k - ks, ij = j - js, ii = i - is;
        Real g_inv[3][3];
        for (int a = 0; a < 3; ++a)
          for (int b = 0; b < 3; ++b) g_inv[a][b] = g_uu(a, b);
        const Real e0 = u_d0(m, Tmunu::I_Tmunu_E, ik, ij, ii);
        const Real de = u_d1(m, Tmunu::I_Tmunu_E, ik, ij, ii);
        const Real s0[3] = {
          u_d0(m, Tmunu::I_Tmunu_Sx, ik, ij, ii),
          u_d0(m, Tmunu::I_Tmunu_Sy, ik, ij, ii),
          u_d0(m, Tmunu::I_Tmunu_Sz, ik, ij, ii)
        };
        const Real ds[3] = {
          u_d1(m, Tmunu::I_Tmunu_Sx, ik, ij, ii),
          u_d1(m, Tmunu::I_Tmunu_Sy, ik, ij, ii),
          u_d1(m, Tmunu::I_Tmunu_Sz, ik, ij, ii)
        };
        const Real fac_cs = dt_stage * SubcellStageLimiter(e0, de, s0, ds, g_inv, oopsi4, dt_stage);
        mE = mfac * (e0 + fac_cs * de);
        for (int a = 0; a < 3; ++a) mS_d[a] = mfac * (s0[a] + fac_cs * ds[a]);
        mS_dd[0][0] = mfac * (u_d0(m, Tmunu::I_Tmunu_Sxx, ik, ij, ii) + fac_cs * u_d1(m, Tmunu::I_Tmunu_Sxx, ik, ij, ii));
        mS_dd[0][1] = mS_dd[1][0] = mfac * (u_d0(m, Tmunu::I_Tmunu_Sxy, ik, ij, ii) + fac_cs * u_d1(m, Tmunu::I_Tmunu_Sxy, ik, ij, ii));
        mS_dd[0][2] = mS_dd[2][0] = mfac * (u_d0(m, Tmunu::I_Tmunu_Sxz, ik, ij, ii) + fac_cs * u_d1(m, Tmunu::I_Tmunu_Sxz, ik, ij, ii));
        mS_dd[1][1] = mfac * (u_d0(m, Tmunu::I_Tmunu_Syy, ik, ij, ii) + fac_cs * u_d1(m, Tmunu::I_Tmunu_Syy, ik, ij, ii));
        mS_dd[1][2] = mS_dd[2][1] = mfac * (u_d0(m, Tmunu::I_Tmunu_Syz, ik, ij, ii) + fac_cs * u_d1(m, Tmunu::I_Tmunu_Syz, ik, ij, ii));
        mS_dd[2][2] = mfac * (u_d0(m, Tmunu::I_Tmunu_Szz, ik, ij, ii) + fac_cs * u_d1(m, Tmunu::I_Tmunu_Szz, ik, ij, ii));
      } else {
        mE = mfac * tmunu.E(m, k, j, i);
        for (int a = 0; a < 3; ++a) {
          mS_d[a] = mfac * tmunu.S_d(m, a, k, j, i);
          for (int b = 0; b < 3; ++b) {
            mS_dd[a][b] = mfac * tmunu.S_dd(m, a, b, k, j, i);
          }
        }
      }

      if (sc.limit_sources) {
        if (!Kokkos::isfinite(mE) || mE < 0.0) mE = 0.0;
        for (int a = 0; a < 3; ++a) {
          if (!Kokkos::isfinite(mS_d[a])) mS_d[a] = 0.0;
          for (int b = 0; b < 3; ++b) {
            if (!Kokkos::isfinite(mS_dd[a][b])) mS_dd[a][b] = 0.0;
          }
        }
        Real s2 = 0.0;
        for (int a = 0; a < 3; ++a)
          for (int b = 0; b < 3; ++b)
            s2 += oopsi4 * g_uu(a, b) * mS_d[a] * mS_d[b];
        if (s2 > mE * mE && s2 > 0.0) {
          const Real fac_s = mE / sqrt(s2);
          for (int a = 0; a < 3; ++a) mS_d[a] *= fac_s;
        }
        Real trS = 0.0;
        for (int a = 0; a < 3; ++a)
          for (int b = 0; b < 3; ++b)
            trS += oopsi4 * g_uu(a, b) * mS_dd[a][b];
        if (fabs(trS) > 3.0 * mE) {
          const Real tr_clamped = copysign(3.0 * mE, trS);
          const Real dtr = (tr_clamped - trS) / (3.0 * fmax(oopsi4, 1.0e-30));
          for (int a = 0; a < 3; ++a)
            for (int b = 0; b < 3; ++b)
              mS_dd[a][b] += dtr * z4c_v.g_dd(m, a, b, k, j, i);
          S = tr_clamped;
        } else {
          S = trS;
        }
      } else {
        for (int a = 0; a < 3; ++a)
          for (int b = 0; b < 3; ++b)
            S += oopsi4 * g_uu(a, b) * mS_dd[a][b];
      }
    }

    Real Ddalpha = 0.0;
    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b) {
        Ddalpha_dd(a, b) = ddalpha_dd(a, b)
                         - 2.0 * (dphi_d(a) * dalpha_d(b) + dphi_d(b) * dalpha_d(a));
        for (int c = 0; c < 3; ++c) {
          Ddalpha_dd(a, b) -= Gamma_udd(c, a, b) * dalpha_d(c);
          for (int d = 0; d < 3; ++d)
            Ddalpha_dd(a, b) += 2.0 * z4c_v.g_dd(m,a,b,k,j,i) * g_uu(c, d)
                              * dphi_d(c) * dalpha_d(d);
        }
      }
    for (int a = 0; a < 3; ++a)
      for (int b = 0; b < 3; ++b)
        Ddalpha += oopsi4 * g_uu(a, b) * Ddalpha_dd(a, b);

    Real AA = 0.0;
    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b)
        for (int c = 0; c < 3; ++c)
          for (int d = 0; d < 3; ++d)
            AA_dd(a, b) += g_uu(c, d) * z4c_v.vA_dd(m,a,c,k,j,i) * z4c_v.vA_dd(m,d,b,k,j,i);
    for (int a = 0; a < 3; ++a)
      for (int b = 0; b < 3; ++b)
        AA += g_uu(a, b) * AA_dd(a, b);
    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b)
        for (int c = 0; c < 3; ++c)
          for (int d = 0; d < 3; ++d)
            A_uu(a, b) += g_uu(a, c) * g_uu(b, d) * z4c_v.vA_dd(m,c,d,k,j,i);

    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        DA_u(a) -= 1.5 * A_uu(a, b) * dchi_d(b) / chi_guarded;
        DA_u(a) -= (1.0 / 3.0) * g_uu(a, b) * (2.0 * dKhat_d(b) + dTheta_d(b));
      }
      for (int b = 0; b < 3; ++b)
        for (int c = 0; c < 3; ++c)
          DA_u(a) += Gamma_udd(a, b, c) * A_uu(b, c);
    }

    Real R_sc = 0.0;
    for (int a = 0; a < 3; ++a)
      for (int b = 0; b < 3; ++b)
        R_sc += oopsi4 * g_uu(a, b) * (R_dd(a, b) + Rphi_dd(a, b));
    const Real Ht = R_sc + (2.0 / 3.0) * SQR(K) - AA;

    Real dbeta = 0.0;
    for (int a = 0; a < 3; ++a) dbeta += dbeta_du(a, a);
    for (int a = 0; a < 3; ++a)
      for (int b = 0; b < 3; ++b)
        ddbeta_d(a) += (1.0 / 3.0) * ddbeta_ddu(a, b, b);

    Lchi += (1.0 / 6.0) * opt_v.chi_psi_power * chi_guarded * dbeta;
    for (int a = 0; a < 3; ++a) {
      LGam_u(a) += (2.0 / 3.0) * Gamma_u(a) * dbeta;
      for (int b = 0; b < 3; ++b) {
        LGam_u(a) += g_uu(a, b) * ddbeta_d(b) - Gamma_u(b) * dbeta_du(b, a);
        for (int c = 0; c < 3; ++c)
          LGam_u(a) += g_uu(b, c) * ddbeta_ddu(b, c, a);
      }
    }
    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b) {
        Lg_dd(a, b) -= (2.0 / 3.0) * z4c_v.g_dd(m,a,b,k,j,i) * dbeta;
        LA_dd(a, b) -= (2.0 / 3.0) * z4c_v.vA_dd(m,a,b,k,j,i) * dbeta;
        for (int c = 0; c < 3; ++c) {
          Lg_dd(a, b) += dbeta_du(a, c) * z4c_v.g_dd(m,b,c,k,j,i)
                       + dbeta_du(b, c) * z4c_v.g_dd(m,a,c,k,j,i);
          LA_dd(a, b) += dbeta_du(b, c) * z4c_v.vA_dd(m,a,c,k,j,i)
                       + dbeta_du(a, c) * z4c_v.vA_dd(m,b,c,k,j,i);
        }
      }

    Real rhs_low[nz4c];
    for (int n = 0; n < nz4c; ++n) rhs_low[n] = 0.0;

    const Real alp_cur = z4c_v.alpha(m, k, j, i);
    const Real kappa1 = opt_v.damp_kappa1_over_alpha
                        ? opt_v.damp_kappa1 / fmax(alp_cur, 1.0e-30) : opt_v.damp_kappa1;
    const Real kappag = opt_v.damp_kappa1_over_alpha
                        ? opt_v.damp_kappa_gam / fmax(alp_cur, 1.0e-30) : opt_v.damp_kappa_gam;

    rhs_low[I_Z4C_KHAT] = -Ddalpha + alp_cur * (AA + (1.0 / 3.0) * SQR(K))
                        + LKhat + kappa1 * (1.0 - opt_v.damp_kappa2) * alp_cur * z4c_v.vTheta(m, k, j, i);
    if (!is_vacuum) {
      rhs_low[I_Z4C_KHAT] += 4.0 * M_PI * alp_cur * (S + mE - 2.0 * lam8);
    }

    rhs_low[I_Z4C_CHI] = Lchi - (1.0 / 6.0) * opt_v.chi_psi_power * chi_guarded * alp_cur * K;
    if (opt_v.damp_ch != 0.0 || opt_v.damp_ch_dx != 0.0) {
      Real Hfull = Ht - (is_vacuum ? 0.0 : (16.0 * M_PI * (mE + lam8)));
      Real ch = opt_v.damp_ch + opt_v.damp_ch_dx * sz.dx1;
      rhs_low[I_Z4C_CHI] += 0.5 * ch * pow(chi_guarded, opt_v.damp_ch_chipow) * Hfull;
    }

    rhs_low[I_Z4C_THETA] = LTheta + alp_cur * (0.5 * Ht - (2.0 + opt_v.damp_kappa2) * kappa1 * z4c_v.vTheta(m, k, j, i));
    if (!is_vacuum) {
      rhs_low[I_Z4C_THETA] -= 8.0 * M_PI * alp_cur * (mE + lam8);
    }
    if (!opt_v.use_z4c) rhs_low[I_Z4C_THETA] = 0.0;

    for (int a = 0; a < 3; ++a) {
      Real rg = 2.0 * alp_cur * DA_u(a) + LGam_u(a)
              - 2.0 * alp_cur * (kappa1 + kappag) * (z4c_v.vGam_u(m, a, k, j, i) - Gamma_u(a));
      for (int b = 0; b < 3; ++b) {
        rg -= 2.0 * A_uu(a, b) * dalpha_d(b);
        if (!is_vacuum) rg -= 16.0 * M_PI * alp_cur * g_uu(a, b) * mS_d[b];
      }
      rhs_low[I_Z4C_GAMX + a] = rg;
    }

    for (int a = 0; a < 3; ++a)
      for (int b = a; b < 3; ++b) {
        rhs_low[g_slots[a][b]] = -2.0 * alp_cur * z4c_v.vA_dd(m,a,b,k,j,i) + Lg_dd(a, b);
        Real ra = oopsi4 * (-Ddalpha_dd(a, b) + alp_cur * (R_dd(a, b) + Rphi_dd(a, b)))
                - (1.0 / 3.0) * z4c_v.g_dd(m,a,b,k,j,i) * (-Ddalpha + alp_cur * R_sc)
                + alp_cur * (K * z4c_v.vA_dd(m,a,b,k,j,i) - 2.0 * AA_dd(a, b))
                + LA_dd(a, b);
        if (!is_vacuum) {
          ra -= 8.0 * M_PI * alp_cur * (oopsi4 * mS_dd[a][b]
                                      - (1.0 / 3.0) * S * z4c_v.g_dd(m,a,b,k,j,i));
        }
        rhs_low[a_slots[a][b]] = ra;
      }

    const Real f_l = opt_v.lapse_oplog * opt_v.lapse_harmonicf
                   + opt_v.lapse_harmonic * alp_cur
                   + ((opt_v.lapse_volume != 0.0) ? opt_v.lapse_volume / sqrt(fmax(chi_guarded, 1.0e-30)) : 0.0);
    rhs_low[I_Z4C_ALPHA] = opt_v.lapse_advect * Lalpha - f_l * alp_cur * z4c_v.vKhat(m, k, j, i);
    if (opt_v.lapse_kdriver != 0.0) {
      rhs_low[I_Z4C_ALPHA] -= opt_v.lapse_kdriver * opt_v.lapse_ref_alpha * alp_cur
                            * (z4c_v.vKhat(m, k, j, i) - opt_v.lapse_ref_khat);
    }
    if (opt_v.slow_start_lapse) {
      const Real W2 = fmax(z4c_v.chi(m, k, j, i), opt_v.chi_min_floor);
      const Real W = sqrt(W2);
      rhs_low[I_Z4C_ALPHA] += opt_v.ssl_damping_amp * (W - alp_cur)
                            * pow(W, opt_v.ssl_damping_index)
                            * exp(-0.5 * SQR(time / opt_v.ssl_damping_time));
    }

    for (int a = 0; a < 3; ++a) {
      Real rb = opt_v.shift_ggamma * z4c_v.vGam_u(m, a, k, j, i)
              + opt_v.shift_advect * Lbeta_u(a)
              - opt_v.shift_eta * z4c_v.beta_u(m, a, k, j, i)
              + opt_v.shift_alpha2ggamma * SQR(alp_cur) * z4c_v.vGam_u(m, a, k, j, i);
      for (int b = 0; b < 3; ++b) {
        rb += opt_v.shift_hh * alp_cur * chi_guarded
            * (0.5 * alp_cur * dchi_d(b) - dalpha_d(b)) * g_uu(a, b);
      }
      rhs_low[I_Z4C_BETAX + a] = rb;
    }

    const Real x1 = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
    const Real x2 = multi_d ? CellCenterX(j - js, nx2, sz.x2min, sz.x2max) : 0.0;
    const Real x3 = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;

    if (dc_on) {
      const Real r2 = SQR(x1 - dc_c[0]) + SQR(x2 - dc_c[1]) + SQR(x3 - dc_c[2]);
      const Real g = Kokkos::exp(-r2 * dc_inv_s2);
      if (dc_variety == DriftControl::Relaxation) {
        for (int a = 0; a < 3; ++a) {
          rhs_low[I_Z4C_BETAX + a] -= dc_inv_tau[a] * (z4c_v.beta_u(m, a, k, j, i) - dc_target[a]) * g;
          rhs_low[I_Z4C_BETAX + a] -= dc_gsupp[a] * z4c_v.vGam_u(m, a, k, j, i) * g;
        }
      } else {
        for (int a = 0; a < 3; ++a) rhs_low[I_Z4C_BETAX + a] -= dc_corr[a] * g;
      }
    }

    if (gx.leak_rate > 0.0) {
      rhs_low[I_Z4C_ALPHA] += gx.LapseLeak(alp_cur);
    }
    if (gx.npunc > 0) {
      const Real deta = opt_v.shift_eta * (gx.EtaFactor(x1, x2, x3) - 1.0);
      for (int a = 0; a < 3; ++a) {
        rhs_low[I_Z4C_BETAX + a] -= deta * z4c_v.beta_u(m, a, k, j, i);
      }
    }
    if (gx.gpg_on) {
      const Real chi_c = z4c_v.chi(m, k, j, i);
      const Real alp_t = gx.GPGAlphaTarget(chi_c);
      rhs_low[I_Z4C_ALPHA] += gx.gpg_eta_alpha * (alp_t - alp_cur);
      Real beta_t[3];
      gx.GPGBetaTarget(alp_t, chi_c, exp_oopsi2,
                       z4c_v.g_dd(m,0,0,k,j,i), z4c_v.g_dd(m,0,1,k,j,i), z4c_v.g_dd(m,0,2,k,j,i),
                       z4c_v.g_dd(m,1,1,k,j,i), z4c_v.g_dd(m,1,2,k,j,i), z4c_v.g_dd(m,2,2,k,j,i),
                       x1, x2, x3, beta_t);
      for (int a = 0; a < 3; ++a) {
        if (gx.gpg_replace_eta) {
          rhs_low[I_Z4C_BETAX + a] += opt_v.shift_eta * z4c_v.beta_u(m, a, k, j, i);
        }
        rhs_low[I_Z4C_BETAX + a] += gx.gpg_eta_beta * (beta_t[a] - z4c_v.beta_u(m, a, k, j, i));
      }
    }

    // Conservative characteristic-scaled Rusanov subcell flux divergence (Eq. 5.7)
    // acting strictly on the regular field u_reg = u0 - u_punc!
    if (sc.eta_rusanov > 0.0) {
      const int ndim = three_d ? 3 : (multi_d ? 2 : 1);
      for (int dir = 0; dir < ndim; ++dir) {
        const int ox = (dir == 0) ? 1 : 0;
        const int oy = (dir == 1) ? 1 : 0;
        const int oz = (dir == 2) ? 1 : 0;
        const Real s_0  = LocalZ4cMaxSpeed(u0_, exp_oopsi4, chi_safe_floor, opt_v, dir, m, k, j, i);
        const Real s_m1 = LocalZ4cMaxSpeed(u0_, exp_oopsi4, chi_safe_floor, opt_v, dir, m, k - oz, j - oy, i - ox);
        const Real s_p1 = LocalZ4cMaxSpeed(u0_, exp_oopsi4, chi_safe_floor, opt_v, dir, m, k + oz, j + oy, i + ox);
        const Real sm_p = fmax(s_0, s_p1);
        const Real sm_m = fmax(s_m1, s_0);
        const Real fac_r = 0.5 * sc.eta_rusanov * idx[dir];
        for (int n = 0; n < nz4c; ++n) {
          const Real ur_m1 = EvalReg(u0_, up_, has_punc, m, n, k - oz, j - oy, i - ox);
          const Real ur_0  = EvalReg(u0_, up_, has_punc, m, n, k,      j,      i);
          const Real ur_p1 = EvalReg(u0_, up_, has_punc, m, n, k + oz, j + oy, i + ox);
          rhs_low[n] += fac_r * (sm_p * (ur_p1 - ur_0) - sm_m * (ur_0 - ur_m1));
        }
      }
    }

    // Convex blend (Eq. 5.8) + post-blend PAD verification
    Real rhs_blend[nz4c], u_cand[nz4c];
    for (int n = 0; n < nz4c; ++n) {
      rhs_blend[n] = (1.0 - th) * urhs_(m, n, k, j, i) + th * rhs_low[n];
      u_cand[n] = gam0 * u0_(m, n, k, j, i) + gam1 * u1_(m, n, k, j, i)
                + beta_dt * rhs_blend[n];
    }

    Real dxmin = sz.dx1;
    if (multi_d) dxmin = fmin(dxmin, sz.dx2);
    if (three_d) dxmin = fmin(dxmin, sz.dx3);
    const Real theta_cap = fmax(sc.theta_max, 0.5 / fmax(dxmin, 1.0e-30));

    if (th < 1.0 && !CheckGRPad(u_cand, sc.alpha_min, sc.chi_min, sc.eps_gamma, theta_cap)) {
      th = 1.0;
      theta_(m, k, j, i) = 1.0;
      for (int n = 0; n < nz4c; ++n) {
        rhs_blend[n] = rhs_low[n];
        u_cand[n] = gam0 * u0_(m, n, k, j, i) + gam1 * u1_(m, n, k, j, i)
                  + beta_dt * rhs_blend[n];
      }
    }

    // Smooth positivity safeguard on chi & alpha if beta_dt > 0 and an unresolved
    // puncture/caustic step would still cross below PAD floor in a single stage:
    if (beta_dt > 0.0) {
      const Real chi_base = gam0 * u0_(m, I_Z4C_CHI, k, j, i)
                          + gam1 * u1_(m, I_Z4C_CHI, k, j, i);
      if (chi_base + beta_dt * rhs_blend[I_Z4C_CHI] <= sc.chi_min) {
        const Real target_chi = fmax(1.01 * sc.chi_min, 0.5 * chi_base);
        rhs_blend[I_Z4C_CHI] = (target_chi - chi_base) / beta_dt;
      }
      const Real alp_base = gam0 * u0_(m, I_Z4C_ALPHA, k, j, i)
                          + gam1 * u1_(m, I_Z4C_ALPHA, k, j, i);
      if (alp_base + beta_dt * rhs_blend[I_Z4C_ALPHA] <= sc.alpha_min) {
        const Real target_alp = fmax(1.01 * sc.alpha_min, 0.5 * alp_base);
        rhs_blend[I_Z4C_ALPHA] = (target_alp - alp_base) / beta_dt;
      }
    }

    for (int n = 0; n < nz4c; ++n) {
      urhs_(m, n, k, j, i) = rhs_blend[n];
    }
  });

  return TaskStatus::complete;
}

} // namespace z4c
