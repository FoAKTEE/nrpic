//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell_rhs.cpp
//! \brief Curved-space 3+1 Maxwell RHS with two-pass constitutive curls (exact discrete
//! div(curl) == 0), exact weight-+1 vector-density Lie shift derivative, covariant
//! hyperbolic divergence cleaning (Psi, Phi), and Kreiss-Oliger dissipation.
//!
//! Supports all three spacetime backends seamlessly:
//!   1. Dynamic Z4c  (pmy_pack->pz4c != nullptr): reads stage metric from pz4c->z4c
//!   2. Static ADM   (pz4c == nullptr && padm != nullptr): reads padm->adm
//!   3. Flat Minkowski (pz4c == nullptr && padm == nullptr)

#include <cmath>

#include "athena.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "utils/finite_diff.hpp"
#include "maxwell/maxwell.hpp"

namespace maxwell {

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ComputeConstitutive
//! \brief Pass 1: compute constitutive 1-forms (frakE_k, H_k) across all cells
//! (interior + ghost cells) so that centered FD curls in Pass 2 satisfy discrete
//! D_i(eps^{ijk} D_j V_k) == 0 identically on arbitrary curved spacetimes.
//!   frakE_k = (alpha / sqrt(gamma)) gamma_{kl} calE^l + eps_{klm} beta^l calB^m
//!   H_k     = (alpha / sqrt(gamma)) gamma_{kl} calB^l - eps_{klm} beta^l calE^m

void Maxwell::ComputeConstitutive() {
  const int nmb = pmy_pack->nmb_thispack;
  const int n3 = u0.extent_int(2);
  const int n2 = u0.extent_int(3);
  const int n1 = u0.extent_int(4);
  auto &u0_ = u0;
  auto &u_aux_ = u_aux;

  if (pmy_pack->pz4c != nullptr) {
    auto &z4c = pmy_pack->pz4c->z4c;
    const Real chi_psi_power = pmy_pack->pz4c->opt.chi_psi_power;
    const Real chi_floor = std::max(pmy_pack->pz4c->opt.chi_div_floor,
                                    static_cast<Real>(1.0e-30));
    const Real exp_psi4 = 4.0 / chi_psi_power;
    const Real exp_psi6 = 6.0 / chi_psi_power;

    par_for("maxwell_constitutive_z4c", DevExeSpace(),
            0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real gt_xx = z4c.g_dd(m, 0, 0, k, j, i);
      const Real gt_xy = z4c.g_dd(m, 0, 1, k, j, i);
      const Real gt_xz = z4c.g_dd(m, 0, 2, k, j, i);
      const Real gt_yy = z4c.g_dd(m, 1, 1, k, j, i);
      const Real gt_yz = z4c.g_dd(m, 1, 2, k, j, i);
      const Real gt_zz = z4c.g_dd(m, 2, 2, k, j, i);
      const Real det_gt = adm::SpatialDet(gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz);
      const Real chi_g = fmax(z4c.chi(m, k, j, i), chi_floor);
      const Real psi4 = pow(chi_g, exp_psi4);
      const Real sqrt_g = pow(chi_g, exp_psi6) * sqrt(fmax(det_gt, 1.0e-30));
      const Real alpha = z4c.alpha(m, k, j, i);
      const Real fac = alpha * psi4 / sqrt_g;

      const Real bx = z4c.beta_u(m, 0, k, j, i);
      const Real by = z4c.beta_u(m, 1, k, j, i);
      const Real bz = z4c.beta_u(m, 2, k, j, i);

      const Real Ex = u0_(m, I_EM_EX, k, j, i);
      const Real Ey = u0_(m, I_EM_EY, k, j, i);
      const Real Ez = u0_(m, I_EM_EZ, k, j, i);
      const Real Bx = u0_(m, I_EM_BX, k, j, i);
      const Real By = u0_(m, I_EM_BY, k, j, i);
      const Real Bz = u0_(m, I_EM_BZ, k, j, i);

      u_aux_(m, I_AUX_EX, k, j, i) = fac * (gt_xx*Ex + gt_xy*Ey + gt_xz*Ez)
                                   + (by*Bz - bz*By);
      u_aux_(m, I_AUX_EY, k, j, i) = fac * (gt_xy*Ex + gt_yy*Ey + gt_yz*Ez)
                                   + (bz*Bx - bx*Bz);
      u_aux_(m, I_AUX_EZ, k, j, i) = fac * (gt_xz*Ex + gt_yz*Ey + gt_zz*Ez)
                                   + (bx*By - by*Bx);

      u_aux_(m, I_AUX_HX, k, j, i) = fac * (gt_xx*Bx + gt_xy*By + gt_xz*Bz)
                                   - (by*Ez - bz*Ey);
      u_aux_(m, I_AUX_HY, k, j, i) = fac * (gt_xy*Bx + gt_yy*By + gt_yz*Bz)
                                   - (bz*Ex - bx*Ez);
      u_aux_(m, I_AUX_HZ, k, j, i) = fac * (gt_xz*Bx + gt_yz*By + gt_zz*Bz)
                                   - (bx*Ey - by*Ex);
    });
  } else if (pmy_pack->padm != nullptr) {
    auto &adm_v = pmy_pack->padm->adm;
    par_for("maxwell_constitutive_adm", DevExeSpace(),
            0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
      const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
      const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
      const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
      const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
      const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
      const Real det_g = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
      const Real sqrt_g = sqrt(fmax(det_g, 1.0e-30));
      const Real alpha = adm_v.alpha(m, k, j, i);
      const Real fac = alpha / sqrt_g;

      const Real bx = adm_v.beta_u(m, 0, k, j, i);
      const Real by = adm_v.beta_u(m, 1, k, j, i);
      const Real bz = adm_v.beta_u(m, 2, k, j, i);

      const Real Ex = u0_(m, I_EM_EX, k, j, i);
      const Real Ey = u0_(m, I_EM_EY, k, j, i);
      const Real Ez = u0_(m, I_EM_EZ, k, j, i);
      const Real Bx = u0_(m, I_EM_BX, k, j, i);
      const Real By = u0_(m, I_EM_BY, k, j, i);
      const Real Bz = u0_(m, I_EM_BZ, k, j, i);

      u_aux_(m, I_AUX_EX, k, j, i) = fac * (gxx*Ex + gxy*Ey + gxz*Ez)
                                   + (by*Bz - bz*By);
      u_aux_(m, I_AUX_EY, k, j, i) = fac * (gxy*Ex + gyy*Ey + gyz*Ez)
                                   + (bz*Bx - bx*Bz);
      u_aux_(m, I_AUX_EZ, k, j, i) = fac * (gxz*Ex + gyz*Ey + gzz*Ez)
                                   + (bx*By - by*Bx);

      u_aux_(m, I_AUX_HX, k, j, i) = fac * (gxx*Bx + gxy*By + gxz*Bz)
                                   - (by*Ez - bz*Ey);
      u_aux_(m, I_AUX_HY, k, j, i) = fac * (gxy*Bx + gyy*By + gyz*Bz)
                                   - (bz*Ex - bx*Ez);
      u_aux_(m, I_AUX_HZ, k, j, i) = fac * (gxz*Bx + gyz*By + gzz*Bz)
                                   - (bx*Ey - by*Ex);
    });
  } else {
    // Flat Minkowski background: alpha = 1, beta^i = 0, gamma_{ij} = delta_{ij}
    par_for("maxwell_constitutive_flat", DevExeSpace(),
            0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      u_aux_(m, I_AUX_EX, k, j, i) = u0_(m, I_EM_EX, k, j, i);
      u_aux_(m, I_AUX_EY, k, j, i) = u0_(m, I_EM_EY, k, j, i);
      u_aux_(m, I_AUX_EZ, k, j, i) = u0_(m, I_EM_EZ, k, j, i);
      u_aux_(m, I_AUX_HX, k, j, i) = u0_(m, I_EM_BX, k, j, i);
      u_aux_(m, I_AUX_HY, k, j, i) = u0_(m, I_EM_BY, k, j, i);
      u_aux_(m, I_AUX_HZ, k, j, i) = u0_(m, I_EM_BZ, k, j, i);
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::CalcRHST
//! \brief Pass 2: high-order centered FD curls of (frakE_k, H_k), Lie shift constraint
//! terms, current source -4 pi calJ^i, and covariant hyperbolic divergence cleaning.

template <int FD_NG>
void Maxwell::CalcRHST(Driver *pdriver, int stage) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;

  auto &u0_ = u0;
  auto &u_aux_ = u_aux;
  auto &u_j_ = u_j;
  auto &u_rhs_ = u_rhs;

  const bool clean_e = opt.clean_e;
  const bool clean_b = opt.clean_b;
  const bool use_lie = opt.use_lie_shift;
  const Real kappa_e = opt.kappa_e;
  const Real kappa_b = opt.kappa_b;
  const Real ch2 = opt.ch_speed * opt.ch_speed;
  const Real four_pi = 4.0 * M_PI;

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
  const Real exp_oopsi4 = -4.0 / chi_psi_power;
  const Real exp_psi6 = 6.0 / chi_psi_power;

  par_for("maxwell_rhs_loop", DevExeSpace(), 0, nmb - 1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real idx[3] = {
      1.0 / size.d_view(m).dx1,
      multi_d ? (1.0 / size.d_view(m).dx2) : 0.0,
      three_d ? (1.0 / size.d_view(m).dx3) : 0.0
    };

    // Metric quantities at active cell
    Real alpha = 1.0;
    Real sqrt_g = 1.0;
    Real bx = 0.0, by = 0.0, bz = 0.0;
    Real guu[3][3] = {{1.0, 0.0, 0.0}, {0.0, 1.0, 0.0}, {0.0, 0.0, 1.0}};

    if (has_z4c) {
      const Real gt_xx = z4c_v.g_dd(m, 0, 0, k, j, i);
      const Real gt_xy = z4c_v.g_dd(m, 0, 1, k, j, i);
      const Real gt_xz = z4c_v.g_dd(m, 0, 2, k, j, i);
      const Real gt_yy = z4c_v.g_dd(m, 1, 1, k, j, i);
      const Real gt_yz = z4c_v.g_dd(m, 1, 2, k, j, i);
      const Real gt_zz = z4c_v.g_dd(m, 2, 2, k, j, i);
      const Real det_gt = adm::SpatialDet(gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz);
      const Real inv_det = 1.0 / fmax(det_gt, 1.0e-30);
      const Real chi_g = fmax(z4c_v.chi(m, k, j, i), chi_floor);
      const Real oopsi4 = pow(chi_g, exp_oopsi4);
      sqrt_g = pow(chi_g, exp_psi6) * sqrt(fmax(det_gt, 1.0e-30));
      alpha = z4c_v.alpha(m, k, j, i);
      bx = z4c_v.beta_u(m, 0, k, j, i);
      by = z4c_v.beta_u(m, 1, k, j, i);
      bz = z4c_v.beta_u(m, 2, k, j, i);

      Real gtxx_u, gtxy_u, gtxz_u, gtyy_u, gtyz_u, gtzz_u;
      adm::SpatialInv(inv_det, gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz,
                      &gtxx_u, &gtxy_u, &gtxz_u, &gtyy_u, &gtyz_u, &gtzz_u);
      guu[0][0] = oopsi4 * gtxx_u;
      guu[0][1] = guu[1][0] = oopsi4 * gtxy_u;
      guu[0][2] = guu[2][0] = oopsi4 * gtxz_u;
      guu[1][1] = oopsi4 * gtyy_u;
      guu[1][2] = guu[2][1] = oopsi4 * gtyz_u;
      guu[2][2] = oopsi4 * gtzz_u;
    } else if (has_adm) {
      const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
      const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
      const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
      const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
      const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
      const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
      const Real det_g = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
      const Real inv_det = 1.0 / fmax(det_g, 1.0e-30);
      sqrt_g = sqrt(fmax(det_g, 1.0e-30));
      alpha = adm_v.alpha(m, k, j, i);
      bx = adm_v.beta_u(m, 0, k, j, i);
      by = adm_v.beta_u(m, 1, k, j, i);
      bz = adm_v.beta_u(m, 2, k, j, i);

      Real gxx_u, gxy_u, gxz_u, gyy_u, gyz_u, gzz_u;
      adm::SpatialInv(inv_det, gxx, gxy, gxz, gyy, gyz, gzz,
                      &gxx_u, &gxy_u, &gxz_u, &gyy_u, &gyz_u, &gzz_u);
      guu[0][0] = gxx_u;
      guu[0][1] = guu[1][0] = gxy_u;
      guu[0][2] = guu[2][0] = gxz_u;
      guu[1][1] = gyy_u;
      guu[1][2] = guu[2][1] = gyz_u;
      guu[2][2] = gzz_u;
    }

    // Curls of constitutive covectors (frakE_k, H_k)
    const Real dHy_x = Dx<FD_NG>(0, idx, u_aux_, m, I_AUX_HY, k, j, i);
    const Real dHz_x = Dx<FD_NG>(0, idx, u_aux_, m, I_AUX_HZ, k, j, i);
    const Real dEy_x = Dx<FD_NG>(0, idx, u_aux_, m, I_AUX_EY, k, j, i);
    const Real dEz_x = Dx<FD_NG>(0, idx, u_aux_, m, I_AUX_EZ, k, j, i);

    const Real dHx_y = multi_d ? Dx<FD_NG>(1, idx, u_aux_, m, I_AUX_HX, k, j, i) : 0.0;
    const Real dHz_y = multi_d ? Dx<FD_NG>(1, idx, u_aux_, m, I_AUX_HZ, k, j, i) : 0.0;
    const Real dEx_y = multi_d ? Dx<FD_NG>(1, idx, u_aux_, m, I_AUX_EX, k, j, i) : 0.0;
    const Real dEz_y = multi_d ? Dx<FD_NG>(1, idx, u_aux_, m, I_AUX_EZ, k, j, i) : 0.0;

    const Real dHx_z = three_d ? Dx<FD_NG>(2, idx, u_aux_, m, I_AUX_HX, k, j, i) : 0.0;
    const Real dHy_z = three_d ? Dx<FD_NG>(2, idx, u_aux_, m, I_AUX_HY, k, j, i) : 0.0;
    const Real dEx_z = three_d ? Dx<FD_NG>(2, idx, u_aux_, m, I_AUX_EX, k, j, i) : 0.0;
    const Real dEy_z = three_d ? Dx<FD_NG>(2, idx, u_aux_, m, I_AUX_EY, k, j, i) : 0.0;

    const Real curlH_x = dHz_y - dHy_z;
    const Real curlH_y = dHx_z - dHz_x;
    const Real curlH_z = dHy_x - dHx_y;

    const Real curlE_x = dEz_y - dEy_z;
    const Real curlE_y = dEx_z - dEz_x;
    const Real curlE_z = dEy_x - dEx_y;

    // Divergences of densitized (calE^i, calB^i)
    const Real divE = Dx<FD_NG>(0, idx, u0_, m, I_EM_EX, k, j, i)
                    + (multi_d ? Dx<FD_NG>(1, idx, u0_, m, I_EM_EY, k, j, i) : 0.0)
                    + (three_d ? Dx<FD_NG>(2, idx, u0_, m, I_EM_EZ, k, j, i) : 0.0);
    const Real divB = Dx<FD_NG>(0, idx, u0_, m, I_EM_BX, k, j, i)
                    + (multi_d ? Dx<FD_NG>(1, idx, u0_, m, I_EM_BY, k, j, i) : 0.0)
                    + (three_d ? Dx<FD_NG>(2, idx, u0_, m, I_EM_BZ, k, j, i) : 0.0);

    const Real rhoq = u_j_(m, I_EMJ_RHOQ, k, j, i);
    const Real CE = divE - four_pi * rhoq;

    // Cleaning scalar gradients
    Real dPsi[3] = {0.0, 0.0, 0.0};
    Real dPhi[3] = {0.0, 0.0, 0.0};
    if (clean_e) {
      dPsi[0] = Dx<FD_NG>(0, idx, u0_, m, I_EM_PSI, k, j, i);
      if (multi_d) dPsi[1] = Dx<FD_NG>(1, idx, u0_, m, I_EM_PSI, k, j, i);
      if (three_d) dPsi[2] = Dx<FD_NG>(2, idx, u0_, m, I_EM_PSI, k, j, i);
    }
    if (clean_b) {
      dPhi[0] = Dx<FD_NG>(0, idx, u0_, m, I_EM_PHI, k, j, i);
      if (multi_d) dPhi[1] = Dx<FD_NG>(1, idx, u0_, m, I_EM_PHI, k, j, i);
      if (three_d) dPhi[2] = Dx<FD_NG>(2, idx, u0_, m, I_EM_PHI, k, j, i);
    }

    const Real asg = alpha * sqrt_g;
    const Real a_osg = alpha / sqrt_g;
    const Real lie_ce = use_lie ? CE : 0.0;
    const Real lie_cb = use_lie ? divB : 0.0;

    Real gPsi_u[3] = {0.0, 0.0, 0.0};
    Real gPhi_u[3] = {0.0, 0.0, 0.0};
    if (clean_e) {
      for (int a = 0; a < 3; ++a) {
        gPsi_u[a] = guu[a][0]*dPsi[0] + guu[a][1]*dPsi[1] + guu[a][2]*dPsi[2];
      }
    }
    if (clean_b) {
      for (int a = 0; a < 3; ++a) {
        gPhi_u[a] = guu[a][0]*dPhi[0] + guu[a][1]*dPhi[1] + guu[a][2]*dPhi[2];
      }
    }

    // Assemble field and cleaning-scalar RHS
    u_rhs_(m, I_EM_EX, k, j, i) = curlH_x + bx * lie_ce
                                - four_pi * u_j_(m, I_EMJ_JX, k, j, i) - asg * gPsi_u[0];
    u_rhs_(m, I_EM_EY, k, j, i) = curlH_y + by * lie_ce
                                - four_pi * u_j_(m, I_EMJ_JY, k, j, i) - asg * gPsi_u[1];
    u_rhs_(m, I_EM_EZ, k, j, i) = curlH_z + bz * lie_ce
                                - four_pi * u_j_(m, I_EMJ_JZ, k, j, i) - asg * gPsi_u[2];

    u_rhs_(m, I_EM_BX, k, j, i) = -curlE_x + bx * lie_cb - asg * gPhi_u[0];
    u_rhs_(m, I_EM_BY, k, j, i) = -curlE_y + by * lie_cb - asg * gPhi_u[1];
    u_rhs_(m, I_EM_BZ, k, j, i) = -curlE_z + bz * lie_cb - asg * gPhi_u[2];

    if (clean_e) {
      u_rhs_(m, I_EM_PSI, k, j, i) = (bx*dPsi[0] + by*dPsi[1] + bz*dPsi[2])
                                   - ch2 * a_osg * CE
                                   - alpha * kappa_e * u0_(m, I_EM_PSI, k, j, i);
    } else {
      u_rhs_(m, I_EM_PSI, k, j, i) = 0.0;
    }
    if (clean_b) {
      u_rhs_(m, I_EM_PHI, k, j, i) = (bx*dPhi[0] + by*dPhi[1] + bz*dPhi[2])
                                   - ch2 * a_osg * divB
                                   - alpha * kappa_b * u0_(m, I_EM_PHI, k, j, i);
    } else {
      u_rhs_(m, I_EM_PHI, k, j, i) = 0.0;
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::AddDissipationT
//! \brief Pass 3: add Kreiss-Oliger artificial dissipation along active dimensions

template <int DISS_NG>
void Maxwell::AddDissipationT() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const bool clean_e = opt.clean_e;
  const bool clean_b = opt.clean_b;
  const Real diss_ = diss;
  auto &u0_ = u0;
  auto &u_rhs_ = u_rhs;

  par_for("maxwell_KO_dissipation", DevExeSpace(),
          0, nmb - 1, 0, nmaxwell - 1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    if ((n == I_EM_PSI && !clean_e) || (n == I_EM_PHI && !clean_b)) return;
    const Real idx[3] = {
      1.0 / size.d_view(m).dx1,
      multi_d ? (1.0 / size.d_view(m).dx2) : 0.0,
      three_d ? (1.0 / size.d_view(m).dx3) : 0.0
    };
    Real d_tot = Diss<DISS_NG>(0, idx, u0_, m, n, k, j, i);
    if (multi_d) d_tot += Diss<DISS_NG>(1, idx, u0_, m, n, k, j, i);
    if (three_d) d_tot += Diss<DISS_NG>(2, idx, u0_, m, n, k, j, i);
    u_rhs_(m, n, k, j, i) += d_tot * diss_;
  });
}

// Explicit template instantiations
template void Maxwell::CalcRHST<2>(Driver *pdriver, int stage);
template void Maxwell::CalcRHST<3>(Driver *pdriver, int stage);
template void Maxwell::CalcRHST<4>(Driver *pdriver, int stage);

template void Maxwell::AddDissipationT<2>();
template void Maxwell::AddDissipationT<3>();
template void Maxwell::AddDissipationT<4>();

} // namespace maxwell
