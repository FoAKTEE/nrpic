//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell_diag.cpp
//! \brief Divergence constraint fields (u_div), global diagnostic norms (MPI-safe),
//! and ASCII history output (<basename>.maxwell.hst).

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>

#include "athena.hpp"
#include "globals.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "utils/finite_diff.hpp"
#include "maxwell/maxwell.hpp"

#if MPI_PARALLEL_ENABLED
#include <mpi.h>
#endif

namespace maxwell {

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ComputeDivergencesT
//! \brief Fill u_div on active cells with discrete Gauss and div-B constraint residuals:
//!   u_div(I_EMDIV_E) = d_i calE^i - 4 pi rho_Q
//!   u_div(I_EMDIV_B) = d_i calB^i

template <int FD_NG>
void Maxwell::ComputeDivergencesT() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const Real four_pi = 4.0 * M_PI;

  auto &u0_ = u0;
  auto &u_j_ = u_j;
  auto &u_div_ = u_div;

  par_for("maxwell_compute_div", DevExeSpace(), 0, nmb - 1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real idx[3] = {
      1.0 / size.d_view(m).dx1,
      multi_d ? (1.0 / size.d_view(m).dx2) : 0.0,
      three_d ? (1.0 / size.d_view(m).dx3) : 0.0
    };
    const Real divE = Dx<FD_NG>(0, idx, u0_, m, I_EM_EX, k, j, i)
                    + (multi_d ? Dx<FD_NG>(1, idx, u0_, m, I_EM_EY, k, j, i) : 0.0)
                    + (three_d ? Dx<FD_NG>(2, idx, u0_, m, I_EM_EZ, k, j, i) : 0.0);
    const Real divB = Dx<FD_NG>(0, idx, u0_, m, I_EM_BX, k, j, i)
                    + (multi_d ? Dx<FD_NG>(1, idx, u0_, m, I_EM_BY, k, j, i) : 0.0)
                    + (three_d ? Dx<FD_NG>(2, idx, u0_, m, I_EM_BZ, k, j, i) : 0.0);
    u_div_(m, I_EMDIV_E, k, j, i) = divE - four_pi * u_j_(m, I_EMJ_RHOQ, k, j, i);
    u_div_(m, I_EMDIV_B, k, j, i) = divB;
  });
}

void Maxwell::ComputeDivergences() {
  if (opt.dec_staggered) {
    ComputeDecDivergences();
    return;
  }
  switch (fd_ng) {
    case 2: ComputeDivergencesT<2>(); break;
    case 3: ComputeDivergencesT<3>(); break;
    case 4: ComputeDivergencesT<4>(); break;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ComputeDiagnostics
//! \brief Compute global L2/max/RMS constraint norms, cleaning amplitudes, EM energy,
//! and total charge across all active cells (with optional chi excision and MPI reduce).

void Maxwell::ComputeDiagnostics() {
  ComputeDivergences();

  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int nkji = nx3 * nx2 * nx1;
  const int nji = nx2 * nx1;
  const int nmkji = nmb * nkji;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const Real inv_8pi = 1.0 / (8.0 * M_PI);

  auto &u0_ = u0;
  auto &u_j_ = u_j;
  auto &u_div_ = u_div;

  const bool has_z4c = (pmy_pack->pz4c != nullptr);
  const bool has_adm = (!has_z4c && pmy_pack->padm != nullptr);
  const Real excise_chi = has_z4c ? opt.excise_chi : 0.0;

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

  array_sum::GlobalSum sum;
  Real max_dE = 0.0, max_dB = 0.0, max_psi = 0.0, max_phi = 0.0;

  Kokkos::parallel_reduce("maxwell_diag", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int idx, array_sum::GlobalSum &lsum,
                Real &lmE, Real &lmB, Real &lmPsi, Real &lmPhi) {
    const int m = idx / nkji;
    int rem = idx - m * nkji;
    const int k = rem / nji + ks;
    rem -= (k - ks) * nji;
    const int j = rem / nx1 + js;
    const int i = rem - (j - js) * nx1 + is;

    const RegionSize &sz = size.d_view(m);
    const Real dV = sz.dx1 * (multi_d ? sz.dx2 : 1.0) * (three_d ? sz.dx3 : 1.0);
    const Real rhoq = u_j_(m, I_EMJ_RHOQ, k, j, i);

    if (has_z4c && excise_chi > 0.0 && z4c_v.chi(m, k, j, i) < excise_chi) {
      array_sum::GlobalSum vq;
      vq.the_array[0] = 0.0; vq.the_array[1] = 0.0; vq.the_array[2] = 0.0;
      vq.the_array[3] = 0.0; vq.the_array[4] = 0.0; vq.the_array[5] = dV * rhoq;
      vq.the_array[6] = 0.0;
      for (int n = 7; n < NREDUCTION_VARIABLES; ++n) { vq.the_array[n] = 0.0; }
      lsum += vq;
      return;
    }

    const Real Ex = u0_(m, I_EM_EX, k, j, i);
    const Real Ey = u0_(m, I_EM_EY, k, j, i);
    const Real Ez = u0_(m, I_EM_EZ, k, j, i);
    const Real Bx = u0_(m, I_EM_BX, k, j, i);
    const Real By = u0_(m, I_EM_BY, k, j, i);
    const Real Bz = u0_(m, I_EM_BZ, k, j, i);
    const Real Psi = u0_(m, I_EM_PSI, k, j, i);
    const Real Phi = u0_(m, I_EM_PHI, k, j, i);

    const Real dE = u_div_(m, I_EMDIV_E, k, j, i);
    const Real dB = u_div_(m, I_EMDIV_B, k, j, i);

    // Proper EM energy density integrand: sqrt(gamma) E^{EM}
    // = (1 / (8 pi sqrt(gamma))) gamma_{ab} (calE^a calE^b + calB^a calB^b)
    Real dens_E_em = 0.0;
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
      const Real sqrt_g = pow(chi_g, exp_psi6) * sqrt(fmax(det_gt, 1.0e-30));
      const Real cE2 = gt_xx*Ex*Ex + gt_yy*Ey*Ey + gt_zz*Ez*Ez
                     + 2.0*(gt_xy*Ex*Ey + gt_xz*Ex*Ez + gt_yz*Ey*Ez);
      const Real cB2 = gt_xx*Bx*Bx + gt_yy*By*By + gt_zz*Bz*Bz
                     + 2.0*(gt_xy*Bx*By + gt_xz*Bx*Bz + gt_yz*By*Bz);
      dens_E_em = inv_8pi * (psi4 / fmax(sqrt_g, 1.0e-30)) * (cE2 + cB2);
    } else if (has_adm) {
      const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
      const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
      const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
      const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
      const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
      const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
      const Real det_g = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
      const Real sqrt_g = sqrt(fmax(det_g, 1.0e-30));
      const Real cE2 = gxx*Ex*Ex + gyy*Ey*Ey + gzz*Ez*Ez
                     + 2.0*(gxy*Ex*Ey + gxz*Ex*Ez + gyz*Ey*Ez);
      const Real cB2 = gxx*Bx*Bx + gyy*By*By + gzz*Bz*Bz
                     + 2.0*(gxy*Bx*By + gxz*Bx*Bz + gyz*By*Bz);
      dens_E_em = inv_8pi * (cE2 + cB2) / fmax(sqrt_g, 1.0e-30);
    } else {
      dens_E_em = inv_8pi * (Ex*Ex + Ey*Ey + Ez*Ez + Bx*Bx + By*By + Bz*Bz);
    }

    array_sum::GlobalSum v;
    v.the_array[0] = dV * (Ex*Ex + Ey*Ey + Ez*Ez);
    v.the_array[1] = dV * (Bx*Bx + By*By + Bz*Bz);
    v.the_array[2] = dV * dE * dE;
    v.the_array[3] = dV * dB * dB;
    v.the_array[4] = dV * dens_E_em;
    v.the_array[5] = dV * rhoq;
    v.the_array[6] = dV;
    for (int n = 7; n < NREDUCTION_VARIABLES; ++n) {
      v.the_array[n] = 0.0;
    }
    lsum += v;
    lmE   = fmax(lmE, fabs(dE));
    lmB   = fmax(lmB, fabs(dB));
    lmPsi = fmax(lmPsi, fabs(Psi));
    lmPhi = fmax(lmPhi, fabs(Phi));
  }, Kokkos::Sum<array_sum::GlobalSum>(sum),
     Kokkos::Max<Real>(max_dE), Kokkos::Max<Real>(max_dB),
     Kokkos::Max<Real>(max_psi), Kokkos::Max<Real>(max_phi));

  Real sums[7];
  for (int n = 0; n < 7; ++n) sums[n] = sum.the_array[n];
  Real maxs[4] = {max_dE, max_dB, max_psi, max_phi};

#if MPI_PARALLEL_ENABLED
  MPI_Allreduce(MPI_IN_PLACE, sums, 7, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE, maxs, 4, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif

  diag.norm_E   = std::sqrt(std::max(static_cast<Real>(0.0), sums[0]));
  diag.norm_B   = std::sqrt(std::max(static_cast<Real>(0.0), sums[1]));
  diag.max_divE = maxs[0];
  diag.rms_divE = (sums[6] > 0.0)
                    ? std::sqrt(std::max(static_cast<Real>(0.0), sums[2]) / sums[6]) : 0.0;
  diag.max_divB = maxs[1];
  diag.rms_divB = (sums[6] > 0.0)
                    ? std::sqrt(std::max(static_cast<Real>(0.0), sums[3]) / sums[6]) : 0.0;
  diag.max_Psi  = maxs[2];
  diag.max_Phi  = maxs[3];
  diag.E_em     = sums[4];
  diag.Q_tot    = sums[5];
  diag.vol      = sums[6];
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::WriteHistory
//! \brief Write one record to <basename>.maxwell.hst on rank 0

void Maxwell::WriteHistory(Real time, int ncycle, bool header) {
  ComputeDiagnostics();
  if (global_variable::my_rank != 0) return;

  const std::string fname = basename + ".maxwell.hst";
  std::FILE *fp = std::fopen(fname.c_str(), header ? "w" : "a");
  if (fp == nullptr) {
    std::cout << "### FATAL ERROR in maxwell_diag.cpp: cannot open " << fname << std::endl;
    std::exit(EXIT_FAILURE);
  }
  if (header) {
    std::fprintf(fp, "# curved-space Maxwell history\n");
    std::fprintf(fp, "# [1]=time [2]=cycle [3]=norm_E [4]=norm_B [5]=max_divE "
                     "[6]=rms_divE [7]=max_divB [8]=rms_divB [9]=max_Psi [10]=max_Phi "
                     "[11]=E_em [12]=Q_tot\n");
  }
  std::fprintf(fp, "%.17e %d %.17e %.17e %.17e %.17e %.17e %.17e %.17e %.17e "
                   "%.17e %.17e\n",
               time, ncycle, diag.norm_E, diag.norm_B,
               diag.max_divE, diag.rms_divE, diag.max_divB, diag.rms_divB,
               diag.max_Psi, diag.max_Phi, diag.E_em, diag.Q_tot);
  std::fclose(fp);
}

// Explicit template instantiations
template void Maxwell::ComputeDivergencesT<2>();
template void Maxwell::ComputeDivergencesT<3>();
template void Maxwell::ComputeDivergencesT<4>();

} // namespace maxwell
