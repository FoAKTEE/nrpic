//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell_tmunu.cpp
//! \brief Electromagnetic stress-energy tensor assembly (E^{EM}, S_i^{EM}, S_{ij}^{EM})
//! accumulating additively into Tmunu::u_tmunu_tot alongside particles, DynGRMHD, and/or
//! ScalarField across all three Tmunu source modes (u_tmunu, step_density, stage_extrap).

#include <algorithm>
#include <cmath>

#include "athena.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "scalar_field/scalar_field.hpp"
#include "maxwell/maxwell.hpp"

namespace maxwell {

namespace {

// Exact positivity/causality limiter matching z4c/z4c_calcrhs.cpp for Scheme A
// stage-accurate particle stress-energy reconstruction.
KOKKOS_INLINE_FUNCTION
Real StageSourceLimiter(const Real e0, const Real de, const Real s0[3], const Real ds[3],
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
    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        s2 += oopsi4 * g_uu[a][b] * s_s[a] * s_s[b];
      }
    }
    if (e_s >= 0.0 && s2 <= (1.0 + 1.0e-12) * e_s * e_s) return theta;
    theta *= 0.5;
  }
  const Real e_s = e0 + theta * cs * de;
  const Real s_s[3] = {s0[0] + theta * cs * ds[0],
                       s0[1] + theta * cs * ds[1],
                       s0[2] + theta * cs * ds[2]};
  Real s2 = 0.0;
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      s2 += oopsi4 * g_uu[a][b] * s_s[a] * s_s[b];
    }
  }
  return (e_s >= 0.0 && s2 <= (1.0 + 1.0e-12) * e_s * e_s) ? theta : 0.0;
}

// Compute undensitized electromagnetic ADM stress-energy components from densitized
// (calE^i, calB^i) and physical 3-metric gamma_{ij} with volume element sqrt_g.
KOKKOS_INLINE_FUNCTION
void ComputeEMStressEnergy(const Real calE[3], const Real calB[3],
                           const Real gam[3][3], const Real sqrt_g,
                           Real &E_em, Real S_em[3], Real Sij_em[6]) {
  const Real inv_sg = 1.0 / fmax(sqrt_g, 1.0e-30);
  const Real Eu[3] = {calE[0] * inv_sg, calE[1] * inv_sg, calE[2] * inv_sg};
  const Real Bu[3] = {calB[0] * inv_sg, calB[1] * inv_sg, calB[2] * inv_sg};

  Real Ed[3] = {0.0, 0.0, 0.0};
  Real Bd[3] = {0.0, 0.0, 0.0};
  for (int a = 0; a < 3; ++a) {
    Ed[a] = gam[a][0]*Eu[0] + gam[a][1]*Eu[1] + gam[a][2]*Eu[2];
    Bd[a] = gam[a][0]*Bu[0] + gam[a][1]*Bu[1] + gam[a][2]*Bu[2];
  }

  const Real E2 = Ed[0]*Eu[0] + Ed[1]*Eu[1] + Ed[2]*Eu[2];
  const Real B2 = Bd[0]*Bu[0] + Bd[1]*Bu[1] + Bd[2]*Bu[2];
  const Real inv_4pi = 1.0 / (4.0 * M_PI);
  const Real inv_8pi = 0.5 * inv_4pi;

  // Energy density E^{EM} = (E^2 + B^2) / (8 pi)
  E_em = inv_8pi * (E2 + B2);

  // Covariant Poynting momentum density S_i^{EM} = eps_{ijk} calE^j calB^k / (4 pi sqrt(g))
  const Real poynt_fac = inv_4pi * inv_sg;
  S_em[0] = poynt_fac * (calE[1]*calB[2] - calE[2]*calB[1]);
  S_em[1] = poynt_fac * (calE[2]*calB[0] - calE[0]*calB[2]);
  S_em[2] = poynt_fac * (calE[0]*calB[1] - calE[1]*calB[0]);

  // Spatial stress tensor S_{ij}^{EM} = (1/(4 pi)) [ (1/2) gamma_{ij} (E^2+B^2) - E_i E_j - B_i B_j ]
  const Real half_u2 = 0.5 * (E2 + B2);
  Sij_em[0] = inv_4pi * (half_u2 * gam[0][0] - Ed[0]*Ed[0] - Bd[0]*Bd[0]); // xx
  Sij_em[1] = inv_4pi * (half_u2 * gam[0][1] - Ed[0]*Ed[1] - Bd[0]*Bd[1]); // xy
  Sij_em[2] = inv_4pi * (half_u2 * gam[0][2] - Ed[0]*Ed[2] - Bd[0]*Bd[2]); // xz
  Sij_em[3] = inv_4pi * (half_u2 * gam[1][1] - Ed[1]*Ed[1] - Bd[1]*Bd[1]); // yy
  Sij_em[4] = inv_4pi * (half_u2 * gam[1][2] - Ed[1]*Ed[2] - Bd[1]*Bd[2]); // yz
  Sij_em[5] = inv_4pi * (half_u2 * gam[2][2] - Ed[2]*Ed[2] - Bd[2]*Bd[2]); // zz
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::AddTmunuEM
//! \brief Compute T^{EM}_{mu nu} on active cells and add (+=) or overwrite (=) into u_tm

void Maxwell::AddTmunuEM(DvceArray5D<Real> &u_tm, const bool overwrite) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;

  auto &u0_ = u0;
  auto u_tm_ = u_tm;

  const bool has_z4c = (pmy_pack->pz4c != nullptr);
  const bool has_adm = (!has_z4c && pmy_pack->padm != nullptr);
  z4c::Z4c::Z4c_vars z4c_v;
  Real chi_psi_power = -4.0;
  Real chi_floor = 1.0e-30;
  if (has_z4c) {
    z4c_v = pmy_pack->pz4c->z4c;
    chi_psi_power = pmy_pack->pz4c->opt.chi_psi_power;
    chi_floor = std::max(pmy_pack->pz4c->opt.chi_div_floor, static_cast<Real>(1.0e-30));
  }
  adm::ADM::ADM_vars adm_v;
  if (has_adm) {
    adm_v = pmy_pack->padm->adm;
  }
  const Real exp_psi4 = 4.0 / chi_psi_power;
  const Real exp_psi6 = 6.0 / chi_psi_power;

  par_for("maxwell_add_tmunu", DevExeSpace(), 0, nmb - 1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    Real gam[3][3] = {{1.0, 0.0, 0.0}, {0.0, 1.0, 0.0}, {0.0, 0.0, 1.0}};
    Real sqrt_g = 1.0;

    if (has_z4c) {
      const Real gt_xx = z4c_v.g_dd(m, 0, 0, k, j, i);
      const Real gt_xy = z4c_v.g_dd(m, 0, 1, k, j, i);
      const Real gt_xz = z4c_v.g_dd(m, 0, 2, k, j, i);
      const Real gt_yy = z4c_v.g_dd(m, 1, 1, k, j, i);
      const Real gt_yz = z4c_v.g_dd(m, 1, 2, k, j, i);
      const Real gt_zz = z4c_v.g_dd(m, 2, 2, k, j, i);
      const Real det_gt = adm::SpatialDet(gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz);
      const Real chi_g = fmax(z4c_v.chi(m, k, j, i), chi_floor);
      const Real psi4 = pow(chi_g, exp_psi4);
      sqrt_g = pow(chi_g, exp_psi6) * sqrt(fmax(det_gt, 1.0e-30));
      gam[0][0] = psi4 * gt_xx;
      gam[0][1] = gam[1][0] = psi4 * gt_xy;
      gam[0][2] = gam[2][0] = psi4 * gt_xz;
      gam[1][1] = psi4 * gt_yy;
      gam[1][2] = gam[2][1] = psi4 * gt_yz;
      gam[2][2] = psi4 * gt_zz;
    } else if (has_adm) {
      const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
      const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
      const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
      const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
      const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
      const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
      const Real det_g = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
      sqrt_g = sqrt(fmax(det_g, 1.0e-30));
      gam[0][0] = gxx;
      gam[0][1] = gam[1][0] = gxy;
      gam[0][2] = gam[2][0] = gxz;
      gam[1][1] = gyy;
      gam[1][2] = gam[2][1] = gyz;
      gam[2][2] = gzz;
    }

    const Real calE[3] = {
      u0_(m, I_EM_EX, k, j, i), u0_(m, I_EM_EY, k, j, i), u0_(m, I_EM_EZ, k, j, i)
    };
    const Real calB[3] = {
      u0_(m, I_EM_BX, k, j, i), u0_(m, I_EM_BY, k, j, i), u0_(m, I_EM_BZ, k, j, i)
    };

    Real E_em = 0.0;
    Real S_em[3] = {0.0, 0.0, 0.0};
    Real Sij_em[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
    ComputeEMStressEnergy(calE, calB, gam, sqrt_g, E_em, S_em, Sij_em);

    if (overwrite) {
      u_tm_(m, Tmunu::I_Tmunu_Sxx, k, j, i) = Sij_em[0];
      u_tm_(m, Tmunu::I_Tmunu_Sxy, k, j, i) = Sij_em[1];
      u_tm_(m, Tmunu::I_Tmunu_Sxz, k, j, i) = Sij_em[2];
      u_tm_(m, Tmunu::I_Tmunu_Syy, k, j, i) = Sij_em[3];
      u_tm_(m, Tmunu::I_Tmunu_Syz, k, j, i) = Sij_em[4];
      u_tm_(m, Tmunu::I_Tmunu_Szz, k, j, i) = Sij_em[5];
      u_tm_(m, Tmunu::I_Tmunu_E,   k, j, i) = E_em;
      u_tm_(m, Tmunu::I_Tmunu_Sx,  k, j, i) = S_em[0];
      u_tm_(m, Tmunu::I_Tmunu_Sy,  k, j, i) = S_em[1];
      u_tm_(m, Tmunu::I_Tmunu_Sz,  k, j, i) = S_em[2];
    } else {
      u_tm_(m, Tmunu::I_Tmunu_Sxx, k, j, i) += Sij_em[0];
      u_tm_(m, Tmunu::I_Tmunu_Sxy, k, j, i) += Sij_em[1];
      u_tm_(m, Tmunu::I_Tmunu_Sxz, k, j, i) += Sij_em[2];
      u_tm_(m, Tmunu::I_Tmunu_Syy, k, j, i) += Sij_em[3];
      u_tm_(m, Tmunu::I_Tmunu_Syz, k, j, i) += Sij_em[4];
      u_tm_(m, Tmunu::I_Tmunu_Szz, k, j, i) += Sij_em[5];
      u_tm_(m, Tmunu::I_Tmunu_E,   k, j, i) += E_em;
      u_tm_(m, Tmunu::I_Tmunu_Sx,  k, j, i) += S_em[0];
      u_tm_(m, Tmunu::I_Tmunu_Sy,  k, j, i) += S_em[1];
      u_tm_(m, Tmunu::I_Tmunu_Sz,  k, j, i) += S_em[2];
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::AssembleSources
//! \brief Populate Tmunu::u_tmunu_tot with total stress-energy (other matter + EM).
//! If a coupled ScalarField is present, it runs first (both in stagen via SF_SetTmunu
//! and in Z4c::ADMConstraints), so Maxwell simply accumulates (+=) T^{EM} on top of
//! u_tmunu_tot. Otherwise Maxwell loads the base matter sources (supporting u_tmunu,
//! step_density, and Scheme A stage_extrap) and adds T^{EM}.

void Maxwell::AssembleSources(const bool stage_sources, Driver *pdriver, int stage) {
  Tmunu *ptm = pmy_pack->ptmunu;
  if (ptm == nullptr) return;
  if (!ptm->use_total) {
    AddTmunuEM(ptm->u_tmunu, false);
    return;
  }

  // If coupled ScalarField already assembled (other matter + scalar field) into
  // u_tmunu_tot, accumulate EM stress-energy additively on top.
  const bool sf_coupled =
      (pmy_pack->pscalar != nullptr && pmy_pack->pscalar->opt.couple);
  if (sf_coupled) {
    AddTmunuEM(ptm->u_tmunu_tot, false);
    return;
  }

  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;

  auto &u0_ = u0;
  auto tot = ptm->u_tmunu_tot;

  const bool mstage = stage_sources && ptm->stage_extrap;
  const bool mdens = mstage || (stage_sources && ptm->step_density);
  const Real lam8 = mdens ? ptm->lambda8pi : 0.0;

  Real dt_stage = 0.0;
  DvceArray5D<Real> u_d0, u_d1;
  if (mstage) {
    u_d0 = ptm->u_tmunu_d0;
    u_d1 = ptm->u_tmunu_d1;
    const Real cs = (pdriver != nullptr && stage >= 1 && stage <= 4)
                      ? pdriver->c_stage[stage - 1] : 0.0;
    dt_stage = ptm->stage_rate_mode
                 ? (ptm->stage_tau + cs * pmy_pack->pmesh->dt)
                 : cs;
  }
  DvceArray5D<Real> u_oth = (!mstage && mdens) ? ptm->u_tmunu_step : ptm->u_tmunu;

  const bool has_z4c = (pmy_pack->pz4c != nullptr);
  const bool has_adm = (!has_z4c && pmy_pack->padm != nullptr);
  z4c::Z4c::Z4c_vars z4c_v;
  Real chi_psi_power = -4.0;
  Real chi_floor = 1.0e-30;
  if (has_z4c) {
    z4c_v = pmy_pack->pz4c->z4c;
    chi_psi_power = pmy_pack->pz4c->opt.chi_psi_power;
    chi_floor = std::max(pmy_pack->pz4c->opt.chi_div_floor, static_cast<Real>(1.0e-30));
  }
  adm::ADM::ADM_vars adm_v;
  if (has_adm) {
    adm_v = pmy_pack->padm->adm;
  }
  const Real exp_psi4 = 4.0 / chi_psi_power;
  const Real exp_oopsi4 = -4.0 / chi_psi_power;
  const Real exp_psi6 = 6.0 / chi_psi_power;

  par_for("maxwell_assemble_tmunu", DevExeSpace(), 0, nmb - 1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    Real gam[3][3] = {{1.0, 0.0, 0.0}, {0.0, 1.0, 0.0}, {0.0, 0.0, 1.0}};
    Real g_inv_conf[3][3] = {{1.0, 0.0, 0.0}, {0.0, 1.0, 0.0}, {0.0, 0.0, 1.0}};
    Real oopsi4 = 1.0;
    Real sqrt_g = 1.0;

    if (has_z4c) {
      const Real gt_xx = z4c_v.g_dd(m, 0, 0, k, j, i);
      const Real gt_xy = z4c_v.g_dd(m, 0, 1, k, j, i);
      const Real gt_xz = z4c_v.g_dd(m, 0, 2, k, j, i);
      const Real gt_yy = z4c_v.g_dd(m, 1, 1, k, j, i);
      const Real gt_yz = z4c_v.g_dd(m, 1, 2, k, j, i);
      const Real gt_zz = z4c_v.g_dd(m, 2, 2, k, j, i);
      const Real det_gt = adm::SpatialDet(gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz);
      const Real chi_g = fmax(z4c_v.chi(m, k, j, i), chi_floor);
      const Real psi4 = pow(chi_g, exp_psi4);
      oopsi4 = pow(chi_g, exp_oopsi4);
      sqrt_g = pow(chi_g, exp_psi6) * sqrt(fmax(det_gt, 1.0e-30));

      gam[0][0] = psi4 * gt_xx;
      gam[0][1] = gam[1][0] = psi4 * gt_xy;
      gam[0][2] = gam[2][0] = psi4 * gt_xz;
      gam[1][1] = psi4 * gt_yy;
      gam[1][2] = gam[2][1] = psi4 * gt_yz;
      gam[2][2] = psi4 * gt_zz;

      if (mstage) {
        const Real inv_det = 1.0 / fmax(det_gt, 1.0e-30);
        Real uxx, uxy, uxz, uyy, uyz, uzz;
        adm::SpatialInv(inv_det, gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz,
                        &uxx, &uxy, &uxz, &uyy, &uyz, &uzz);
        g_inv_conf[0][0] = uxx;
        g_inv_conf[0][1] = g_inv_conf[1][0] = uxy;
        g_inv_conf[0][2] = g_inv_conf[2][0] = uxz;
        g_inv_conf[1][1] = uyy;
        g_inv_conf[1][2] = g_inv_conf[2][1] = uyz;
        g_inv_conf[2][2] = uzz;
      }
    } else if (has_adm) {
      const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
      const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
      const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
      const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
      const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
      const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
      const Real det_g = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
      sqrt_g = sqrt(fmax(det_g, 1.0e-30));
      gam[0][0] = gxx;
      gam[0][1] = gam[1][0] = gxy;
      gam[0][2] = gam[2][0] = gxz;
      gam[1][1] = gyy;
      gam[1][2] = gam[2][1] = gyz;
      gam[2][2] = gzz;

      if (mstage) {
        const Real inv_det = 1.0 / fmax(det_g, 1.0e-30);
        Real uxx, uxy, uxz, uyy, uyz, uzz;
        adm::SpatialInv(inv_det, gxx, gxy, gxz, gyy, gyz, gzz,
                        &uxx, &uxy, &uxz, &uyy, &uyz, &uzz);
        g_inv_conf[0][0] = uxx;
        g_inv_conf[0][1] = g_inv_conf[1][0] = uxy;
        g_inv_conf[0][2] = g_inv_conf[2][0] = uxz;
        g_inv_conf[1][1] = uyy;
        g_inv_conf[1][2] = g_inv_conf[2][1] = uyz;
        g_inv_conf[2][2] = uzz;
      }
    }

    // 1. Base matter contribution (particles / hydro / vacuum energy)
    const Real mfac = mdens ? (1.0 / fmax(sqrt_g, 1.0e-30)) : 1.0;
    Real mE = 0.0;
    Real mS[3] = {0.0, 0.0, 0.0};
    Real mSij[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};

    if (mstage) {
      const int ik = k - ks, ij = j - js, ii = i - is;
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
      const Real fac_cs =
          dt_stage * StageSourceLimiter(e0, de, s0, ds, g_inv_conf, oopsi4, dt_stage);
      mE = mfac * (e0 + fac_cs * de);
      for (int a = 0; a < 3; ++a) {
        mS[a] = mfac * (s0[a] + fac_cs * ds[a]);
      }
      for (int c = 0; c < 6; ++c) {
        mSij[c] = mfac * (u_d0(m, c, ik, ij, ii) + fac_cs * u_d1(m, c, ik, ij, ii));
      }
    } else {
      mE = mfac * u_oth(m, Tmunu::I_Tmunu_E, k, j, i);
      mS[0] = mfac * u_oth(m, Tmunu::I_Tmunu_Sx, k, j, i);
      mS[1] = mfac * u_oth(m, Tmunu::I_Tmunu_Sy, k, j, i);
      mS[2] = mfac * u_oth(m, Tmunu::I_Tmunu_Sz, k, j, i);
      for (int c = 0; c < 6; ++c) {
        mSij[c] = mfac * u_oth(m, c, k, j, i);
      }
    }

    // 2. Electromagnetic stress-energy contribution
    const Real calE[3] = {
      u0_(m, I_EM_EX, k, j, i), u0_(m, I_EM_EY, k, j, i), u0_(m, I_EM_EZ, k, j, i)
    };
    const Real calB[3] = {
      u0_(m, I_EM_BX, k, j, i), u0_(m, I_EM_BY, k, j, i), u0_(m, I_EM_BZ, k, j, i)
    };

    Real E_em = 0.0;
    Real S_em[3] = {0.0, 0.0, 0.0};
    Real Sij_em[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
    ComputeEMStressEnergy(calE, calB, gam, sqrt_g, E_em, S_em, Sij_em);

    // 3. Total = base matter + vacuum energy (E += lam8, S_ij -= lam8 gamma_ij) + EM
    tot(m, Tmunu::I_Tmunu_E,   k, j, i) = mE + lam8 + E_em;
    tot(m, Tmunu::I_Tmunu_Sx,  k, j, i) = mS[0] + S_em[0];
    tot(m, Tmunu::I_Tmunu_Sy,  k, j, i) = mS[1] + S_em[1];
    tot(m, Tmunu::I_Tmunu_Sz,  k, j, i) = mS[2] + S_em[2];
    tot(m, Tmunu::I_Tmunu_Sxx, k, j, i) = mSij[0] - lam8 * gam[0][0] + Sij_em[0];
    tot(m, Tmunu::I_Tmunu_Sxy, k, j, i) = mSij[1] - lam8 * gam[0][1] + Sij_em[1];
    tot(m, Tmunu::I_Tmunu_Sxz, k, j, i) = mSij[2] - lam8 * gam[0][2] + Sij_em[2];
    tot(m, Tmunu::I_Tmunu_Syy, k, j, i) = mSij[3] - lam8 * gam[1][1] + Sij_em[3];
    tot(m, Tmunu::I_Tmunu_Syz, k, j, i) = mSij[4] - lam8 * gam[1][2] + Sij_em[4];
    tot(m, Tmunu::I_Tmunu_Szz, k, j, i) = mSij[5] - lam8 * gam[2][2] + Sij_em[5];
  });
}

} // namespace maxwell
