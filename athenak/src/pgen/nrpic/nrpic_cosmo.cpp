//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_cosmo.cpp
//! \brief Problem generator for cosmological initial data on a periodic, uniform mesh:
//!   gamma_ij = psi^4 delta_ij,
//!   K_ij     = psi^-2 Ahat_ij + (1/3) psi^4 delta_ij K,
//!   beta^i   = 0,
//! with the conformal factor psi, the trace K, the conformal traceless part Ahat_ij and
//! the lapse given per cell.  <problem> id selects where they come from:
//!   flrw   homogeneous flat universe: psi = 1, Ahat_ij = 0, K = -3 hubble, alpha = 1
//!   file   read from <problem> id_file (cosmo/ic writes it), a binary file with
//!            8 bytes "NRCOSMO1", 3 int64 (n1, n2, n3),
//!            9 arrays of n3*n2*n1 doubles, first index fastest:
//!            psi, K, alpha, Ahat_xx, Ahat_xy, Ahat_xz, Ahat_yy, Ahat_yz, Ahat_zz,
//!          given at the cell centres of the root mesh, which must have n1 x n2 x n3
//!          cells; on refined MeshBlocks the fields are interpolated (cubic)
//! The matter is carried by the particles of the nrpic module (<particles>
//! particle_file); its sources are deposited after this function returns.
//!
//! Radiation fluid (source item C1; tracks/core/interfaces/fluid_cosmo.md).  With an
//! <mhd> block in the input (the fluid of dyn_grmhd, evolved with Z4c) the matter is a
//! perfect fluid instead of particles, and nothing below is read without that block:
//!   flrw   the fluid at rest with the energy density 3 hubble^2/(8 pi), B = 0
//!   file   the file must be of the second format,
//!            8 bytes "NRCOSMO2", 3 int64 (n1, n2, n3),
//!            19 arrays of n3*n2*n1 doubles, first index fastest:
//!            psi, K, alpha, Ahat_xx .. Ahat_zz (as NRCOSMO1),
//!            gt_xx, gt_xy, gt_xz, gt_yy, gt_yz, gt_zz   conformal metric,
//!            rho                                        energy density, fluid frame,
//!            u_x, u_y, u_z                              covariant W v_i,
//!          with gamma_ij = psi^4 gt_ij and K_ij = psi^-2 Ahat_ij + (1/3) psi^4 gt_ij K.
//!          (n1, n2, n3) are the cell numbers of the root mesh, or each 2^p times as
//!          many (p per direction): the values then sit at the cell centres of that
//!          finer mesh over the same box, and every MeshBlock cell that is not one of
//!          them is interpolated (cubic, periodic), the root cells included.
//!          After the interpolation gt_ij is divided by det(gt)^(1/3) and Ahat_ij loses
//!          its trace with respect to gt_ij, in every cell.
//! The fluid is the ideal gas of dyn_grmhd (<mhd> dyn_eos = ideal) with a tracer rest
//! mass: rest-mass density D = fluid_tracer (rho/fluid_rho_ref)^(3/4) (uniform entropy
//! per tracer; exponent 1/gamma for another gamma), pressure (gamma - 1)(rho - D), so
//! that the energy density of the code, D + p/(gamma - 1), is rho; primitive velocity
//! W v^i = gamma^ij u_j.  <problem> fluid_tracer (default 1e-8 fluid_rho_ref),
//! fluid_rho_ref (default 3 hubble^2/(8 pi)), fluid_any_gamma (default false: <mhd>
//! gamma must be 4/3 within 1e-12).  With <problem> user_hist = true the history file
//! <basename>.user.hst records the lapse, chi and the energy density (CosmoFluidHistory).
//!
//! Robustness test of Daverio, Dirian & Mitsou (arXiv:1904.07841, Sec. IV A): with
//! <problem> noise_amp > 0 every evolved field receives white noise, drawn uniformly and
//! independently per cell and component from (-A, A):
//!   alpha, chi and K are multiplied by 1 + eps        (A = noise_amp),
//!   the conformal metric receives  + eps_ij           (A = noise_amp),
//!   Atilde_ij receives  + eps_ij                      (A = noise_atilde),
//!   Theta receives  + eps                             (A = noise_theta),
//!   Gamma^i receives  + eps^i                         (A = noise_gamma).
//! The last three default to noise_amp; they carry units and are set by the caller.

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "z4c/z4c.hpp"
#include "eos/eos.hpp"
#include "mhd/mhd.hpp"
#include "dyn_grmhd/dyn_grmhd.hpp"
#include "outputs/outputs.hpp"
#include "pgen/pgen.hpp"
#include "particles/nrpic_cosmo_ext.hpp"

namespace {

void CosmoFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in nrpic_cosmo.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

//! gamma - 1 of the fluid's ideal gas, for the record of CosmoFluidHistory
Real cosmo_fluid_gm1 = 1.0/3.0;

//----------------------------------------------------------------------------------------
//! \fn CosmoFluidHistory
//! \brief record of a run with the radiation fluid (<problem> user_hist = true), over
//! the active cells of all MeshBlocks; means are weighted with the coordinate volume:
//!   alpha-min, alpha-max, alpha-mean, chi-mean, chi-min,
//!   rho-min, rho-max, rho-mean          rho = D + p/(gamma - 1), fluid frame
//!   rhoa4-mean                          mean of rho/chi^2 (constant in a homogeneous
//!                                       radiation universe, chi = a^-2)
//!   W-max                               largest Lorentz factor
//!   D-min                               smallest rest-mass density of the tracer

void CosmoFluidHistory(HistoryData *pdata, Mesh *pm) {
  pdata->nhist = 11;
  pdata->label[0] = "alpha-min";
  pdata->label[1] = "alpha-max";
  pdata->label[2] = "alpha-mean";
  pdata->label[3] = "chi-mean";
  pdata->label[4] = "chi-min";
  pdata->label[5] = "rho-min";
  pdata->label[6] = "rho-max";
  pdata->label[7] = "rho-mean";
  pdata->label[8] = "rhoa4-mean";
  pdata->label[9] = "W-max";
  pdata->label[10] = "D-min";

  MeshBlockPack *pmbp = pm->pmb_pack;
  auto &w0_ = pmbp->pmhd->w0;
  auto &adm = pmbp->padm->adm;
  auto &z4c = pmbp->pz4c->z4c;
  auto &size = pmbp->pmb->mb_size;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmkji = (pmbp->nmb_thispack)*nx3*nx2*nx1;
  const int nkji = nx3*nx2*nx1;
  const int nji = nx2*nx1;
  const Real igm1 = 1.0/cosmo_fluid_gm1;
  const Real vtot = (pm->mesh_size.x1max - pm->mesh_size.x1min)*
                    (pm->mesh_size.x2max - pm->mesh_size.x2min)*
                    (pm->mesh_size.x3max - pm->mesh_size.x3min);
  const Real big = std::numeric_limits<Real>::max();
  Real amin = big, amax = -big, cmin = big, rmin = big, rmax = -big, wmax = -big;
  Real dmin = big;
  Real asum = 0.0, csum = 0.0, rsum = 0.0, r4sum = 0.0;
  Kokkos::parallel_reduce("nrpic_cosmo_fluid_hist",
  Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int &idx, Real &l_amin, Real &l_amax, Real &l_cmin, Real &l_rmin,
                Real &l_rmax, Real &l_wmax, Real &l_dmin, Real &l_asum, Real &l_csum,
                Real &l_rsum, Real &l_r4sum) {
    int m = (idx)/nkji;
    int k = (idx - m*nkji)/nji;
    int j = (idx - m*nkji - k*nji)/nx1;
    int i = (idx - m*nkji - k*nji - j*nx1) + is;
    k += ks;
    j += js;
    const Real dv = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3/vtot;
    const Real alp = adm.alpha(m,k,j,i);
    const Real chi = z4c.chi(m,k,j,i);
    const Real rho = w0_(m,IDN,k,j,i) + igm1*w0_(m,IPR,k,j,i);
    Real usq = 0.0;
    for (int a=0; a<3; ++a) {
      for (int b=0; b<3; ++b) {
        usq += adm.g_dd(m,a,b,k,j,i)*w0_(m,IVX+a,k,j,i)*w0_(m,IVX+b,k,j,i);
      }
    }
    l_amin = fmin(l_amin, alp);
    l_amax = fmax(l_amax, alp);
    l_cmin = fmin(l_cmin, chi);
    l_rmin = fmin(l_rmin, rho);
    l_rmax = fmax(l_rmax, rho);
    l_wmax = fmax(l_wmax, sqrt(1.0 + usq));
    l_dmin = fmin(l_dmin, w0_(m,IDN,k,j,i));
    l_asum += dv*alp;
    l_csum += dv*chi;
    l_rsum += dv*rho;
    l_r4sum += dv*rho/(chi*chi);
  }, Kokkos::Min<Real>(amin), Kokkos::Max<Real>(amax), Kokkos::Min<Real>(cmin),
     Kokkos::Min<Real>(rmin), Kokkos::Max<Real>(rmax), Kokkos::Max<Real>(wmax),
     Kokkos::Min<Real>(dmin), asum, csum, rsum, r4sum);

  // the history output adds the ranks' values; extrema are reduced here and kept on
  // rank 0 only
#if MPI_PARALLEL_ENABLED
  Real vmin[4] = {amin, cmin, rmin, dmin}, vmax[3] = {amax, rmax, wmax};
  if (global_variable::my_rank == 0) {
    MPI_Reduce(MPI_IN_PLACE, vmin, 4, MPI_ATHENA_REAL, MPI_MIN, 0, MPI_COMM_WORLD);
    MPI_Reduce(MPI_IN_PLACE, vmax, 3, MPI_ATHENA_REAL, MPI_MAX, 0, MPI_COMM_WORLD);
    amin = vmin[0]; cmin = vmin[1]; rmin = vmin[2]; dmin = vmin[3];
    amax = vmax[0]; rmax = vmax[1]; wmax = vmax[2];
  } else {
    MPI_Reduce(vmin, vmin, 4, MPI_ATHENA_REAL, MPI_MIN, 0, MPI_COMM_WORLD);
    MPI_Reduce(vmax, vmax, 3, MPI_ATHENA_REAL, MPI_MAX, 0, MPI_COMM_WORLD);
    amin = 0.0; cmin = 0.0; rmin = 0.0; dmin = 0.0;
    amax = 0.0; rmax = 0.0; wmax = 0.0;
  }
#endif
  pdata->hdata[0] = amin;
  pdata->hdata[1] = amax;
  pdata->hdata[2] = asum;
  pdata->hdata[3] = csum;
  pdata->hdata[4] = cmin;
  pdata->hdata[5] = rmin;
  pdata->hdata[6] = rmax;
  pdata->hdata[7] = rsum;
  pdata->hdata[8] = r4sum;
  pdata->hdata[9] = wmax;
  pdata->hdata[10] = dmin;
}

//! uniform deviate in (-1, 1) from the global index of a cell, the index of a field
//! component and a seed (splitmix64); the same in a ghost cell and in its periodic image
KOKKOS_INLINE_FUNCTION
Real CosmoNoise(const std::uint64_t cell, const std::uint64_t comp,
                const std::uint64_t seed) {
  std::uint64_t z = cell*0x9E3779B97F4A7C15ULL + comp*0xBF58476D1CE4E5B9ULL
                    + seed*0x94D049BB133111EBULL + 0x2545F4914F6CDD1DULL;
  z = (z ^ (z >> 30))*0xBF58476D1CE4E5B9ULL;
  z = (z ^ (z >> 27))*0x94D049BB133111EBULL;
  z = z ^ (z >> 31);
  // 53 random bits to [0, 1), then to (-1, 1)
  const Real u = static_cast<Real>(z >> 11)*(1.0/9007199254740992.0);
  return 2.0*u - 1.0;
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void ProblemGenerator::NrpicCosmology
//! \brief initial data of an expanding periodic universe for the Z4c evolution

void ProblemGenerator::NrpicCosmology(ParameterInput *pin, const bool restart) {
  // adaptive refinement (<amr_criterion0> method = user): criteria of <z4c_amr> and of
  // <particles_amr>, see particles/nrpic_refine.cpp
  user_ref_func = nrpic::CosmoRefine;
  nrpic::CosmoRefineInit(pin, pmy_mesh_, restart);
  // radiation fluid (source item C1): present exactly when the input has <mhd>.  The
  // record of <problem> user_hist = true is enrolled on a fresh start and on a restart.
  const bool fluid = (pmy_mesh_->pmb_pack->pdyngr != nullptr);
  if (fluid) {
    cosmo_fluid_gm1 = pin->GetReal("mhd", "gamma") - 1.0;
    user_hist_func = CosmoFluidHistory;
  }
  if (restart) return;

  MeshBlockPack *pmbp = pmy_mesh_->pmb_pack;
  auto &indcs = pmy_mesh_->mb_indcs;
  if (pmbp->pz4c == nullptr) {
    CosmoFatal("nrpic_cosmo requires a <z4c> block");
  }

  const std::string id = pin->GetOrAddString("problem", "id", "flrw");
  const Real hubble = pin->GetOrAddReal("problem", "hubble", 1.0);
  const bool from_file = (id.compare("file") == 0);
  if (!from_file && id.compare("flrw") != 0) {
    CosmoFatal("<problem> id = '" + id + "' not recognized (flrw or file)");
  }
  // ---- the fluid: stops and keys, read only with <mhd> (the parameter dump of an input
  // without the block does not change)
  Real fl_gamma = 4.0/3.0, fl_rho_ref = 1.0, fl_tracer = 0.0, fl_nexp = 0.75;
  if (fluid) {
    if (pmbp->ppart != nullptr) {
      CosmoFatal("<mhd> and <particles> together: nrpic_cosmo starts either the fluid or "
                 "the particles; the combination is not implemented and was never run");
    }
    // the update of the fluid (mhd/mhd_tasks.cpp CopyCons, mhd/mhd_update.cpp) has no
    // second register for the four-stage scheme, which Z4c has: with rk4 the fluid would
    // be advanced with coefficients that do not form a Runge-Kutta scheme
    if (pin->GetString("time", "integrator").compare("rk4") == 0) {
      CosmoFatal("<time> integrator = rk4 with <mhd>: the fluid module implements rk1, "
                 "rk2 and rk3 only (no register for the 2S four-stage scheme); use rk3");
    }
    if (pmbp->pdyngr->eos_policy != DynGRMHD_EOS::eos_ideal) {
      CosmoFatal("<mhd> dyn_eos must be ideal: the radiation fluid of nrpic_cosmo is the "
                 "ideal gas with a tracer rest mass");
    }
    fl_gamma = pin->GetReal("mhd", "gamma");
    const bool any_gamma = pin->GetOrAddBoolean("problem", "fluid_any_gamma", false);
    const bool rad_gamma = (std::fabs(fl_gamma - 4.0/3.0) <= 1.0e-12);
    if (!rad_gamma && !any_gamma) {
      CosmoFatal("<mhd> gamma = " + std::to_string(fl_gamma) + " is not 4/3 within 1e-12:"
                 " the fluid of nrpic_cosmo is radiation (set gamma = 1.3333333333333333,"
                 " or <problem> fluid_any_gamma = true for another ideal gas)");
    }
    if (fl_gamma <= 1.0 || fl_gamma >= 2.0) {
      CosmoFatal("<mhd> gamma must lie between 1 and 2");
    }
    fl_nexp = rad_gamma ? 0.75 : 1.0/fl_gamma;
    fl_rho_ref = pin->GetOrAddReal("problem", "fluid_rho_ref",
                                   3.0*hubble*hubble/(8.0*M_PI));
    fl_tracer = pin->GetOrAddReal("problem", "fluid_tracer", 1.0e-8*fl_rho_ref);
    if (!(fl_rho_ref > 0.0) || !(fl_tracer > 0.0)) {
      CosmoFatal("<problem> fluid_rho_ref and fluid_tracer must be positive");
    }
    if (fl_tracer >= fl_rho_ref) {
      CosmoFatal("<problem> fluid_tracer must be below fluid_rho_ref: the pressure is "
                 "(gamma - 1)(rho - D) and must stay positive");
    }
  }
  // uniform shift (tests): the homogeneous universe in coordinates that move with the
  // constant velocity -beta^i; read only if present
  Real shift[3] = {0.0, 0.0, 0.0};
  if (pin->DoesParameterExist("problem", "shift_x1")) {
    shift[0] = pin->GetReal("problem", "shift_x1");
  }
  if (pin->DoesParameterExist("problem", "shift_x2")) {
    shift[1] = pin->GetReal("problem", "shift_x2");
  }
  if (pin->DoesParameterExist("problem", "shift_x3")) {
    shift[2] = pin->GetReal("problem", "shift_x3");
  }
  const Real sh0 = shift[0], sh1 = shift[1], sh2 = shift[2];

  // mesh as a whole: the file holds one value per cell of the uniform mesh
  const int g1 = pmy_mesh_->mesh_indcs.nx1;
  const int g2 = pmy_mesh_->mesh_indcs.nx2;
  const int g3 = pmy_mesh_->mesh_indcs.nx3;
  const Real gx1 = pmy_mesh_->mesh_size.x1min;
  const Real gx2 = pmy_mesh_->mesh_size.x2min;
  const Real gx3 = pmy_mesh_->mesh_size.x3min;
  const Real gd1 = (pmy_mesh_->mesh_size.x1max - gx1)/static_cast<Real>(g1);
  const Real gd2 = (pmy_mesh_->mesh_size.x2max - gx2)/static_cast<Real>(g2);
  const Real gd3 = (pmy_mesh_->mesh_size.x3max - gx3)/static_cast<Real>(g3);

  const size_t ncell = static_cast<size_t>(g1)*g2*g3;
  // number of arrays of the file: 9 (NRCOSMO1) or 19 (NRCOSMO2, with the conformal
  // metric and the fluid)
  const int nfv = (from_file && fluid) ? 19 : 9;
  // cells of the file per direction: those of the root mesh; an NRCOSMO2 file may hold
  // 2^p times as many per direction (the same box, values at the cell centres of that
  // finer mesh), so that refined MeshBlocks start from data of their own resolution
  int f1 = g1, f2 = g2, f3 = g3;
  DvceArray2D<Real> fld("cosmo_fld", nfv, (from_file && !fluid) ? ncell : 1);
  if (from_file) {
    const std::string fname = pin->GetString("problem", "id_file");
    std::FILE *fp = std::fopen(fname.c_str(), "rb");
    if (fp == nullptr) CosmoFatal("cannot open " + fname);
    char magic[9] = {0};
    std::int64_t n[3] = {0, 0, 0};
    if (std::fread(magic, 1, 8, fp) != 8) {
      CosmoFatal("bad magic in " + fname);
    }
    const bool magic2 = (std::strncmp(magic, "NRCOSMO2", 8) == 0);
    if (magic2 && !fluid) {
      CosmoFatal(fname + " has the format NRCOSMO2 (metric and fluid), but the input has "
                 "no <mhd> block: nothing would carry its matter");
    }
    if (fluid && std::strncmp(magic, "NRCOSMO1", 8) == 0) {
      CosmoFatal(fname + " has the format NRCOSMO1, which holds no matter: with an <mhd> "
                 "block <problem> id = file needs a file of the format NRCOSMO2");
    }
    if (std::strncmp(magic, fluid ? "NRCOSMO2" : "NRCOSMO1", 8) != 0) {
      CosmoFatal("bad magic in " + fname);
    }
    if (std::fread(n, sizeof(std::int64_t), 3, fp) != 3) {
      CosmoFatal("the fields in " + fname + " do not have the cell numbers of the mesh");
    }
    if (!fluid) {
      if (n[0] != g1 || n[1] != g2 || n[2] != g3) {
        CosmoFatal("the fields in " + fname + " do not have the cell numbers of the mesh");
      }
    } else {
      const int gm[3] = {g1, g2, g3};
      for (int d=0; d<3; ++d) {
        std::int64_t q = (n[d] >= gm[d] && n[d] % gm[d] == 0) ? n[d]/gm[d] : 0;
        if (q <= 0 || (q & (q - 1)) != 0 || n[d] > 16384) {
          CosmoFatal("the fields in " + fname + " have " + std::to_string(n[0]) + " x "
                     + std::to_string(n[1]) + " x " + std::to_string(n[2]) + " cells: "
                     "each number must be that of the root mesh times a power of two");
        }
      }
      f1 = static_cast<int>(n[0]);
      f2 = static_cast<int>(n[1]);
      f3 = static_cast<int>(n[2]);
      Kokkos::realloc(fld, nfv, static_cast<size_t>(f1)*f2*f3);
    }
    const size_t fcell = static_cast<size_t>(f1)*f2*f3;
    std::vector<double> buf(fcell);
    auto fh = Kokkos::create_mirror_view(fld);
    for (int v=0; v<nfv; ++v) {
      if (std::fread(buf.data(), sizeof(double), fcell, fp) != fcell) {
        CosmoFatal(fname + " is truncated");
      }
      for (size_t c=0; c<fcell; ++c) { fh(v,c) = buf[c]; }
    }
    if (fluid) {
      // exactly 19 arrays: a longer file was written for another layout
      char extra = 0;
      if (std::fread(&extra, 1, 1, fp) == 1) {
        CosmoFatal(fname + " holds more than the 19 arrays of NRCOSMO2");
      }
      // the energy density must be positive and the conformal factor too
      for (size_t c=0; c<fcell; ++c) {
        if (!(fh(15,c) > 0.0) || !(fh(0,c) > 0.0)) {
          CosmoFatal(fname + ": psi and rho must be positive in every cell");
        }
      }
    }
    std::fclose(fp);
    Kokkos::deep_copy(fld, fh);
  }
  // spacing of the file's mesh (the fluid kernel)
  const Real fd1 = (pmy_mesh_->mesh_size.x1max - gx1)/static_cast<Real>(f1);
  const Real fd2 = (pmy_mesh_->mesh_size.x2max - gx2)/static_cast<Real>(f2);
  const Real fd3 = (pmy_mesh_->mesh_size.x3max - gx3)/static_cast<Real>(f3);

  // ---- ADM variables on all cells, including ghost cells (periodic images)
  auto &size = pmbp->pmb->mb_size;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ng = indcs.ng;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2*ng, n2 = nx2 + 2*ng, n3 = nx3 + 2*ng;
  const int nmb = pmbp->nmb_thispack;
  auto &adm = pmbp->padm->adm;
  // Without the fluid the kernel below is that of release core-v0.14, untouched; the
  // fluid has its own kernel after it.
  if (!fluid) {
  par_for("nrpic_cosmo", DevExeSpace(), 0, nmb-1, 0, n3-1, 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    Real psi = 1.0, trk = -3.0*hubble, alp = 1.0;
    Real ah[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
    if (from_file) {
      const Real x = CellCenterX(i-is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j-js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k-ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      // Position in units of the cells of the file, measured from the first cell
      // centre.  At a cell centre of the root mesh the value of the file is taken; on
      // refined MeshBlocks the fields are interpolated with cubic Lagrange polynomials
      // through the four nearest cell centres per direction (periodic).
      const Real xi = (x - gx1)/gd1 - 0.5;
      const Real yi = (y - gx2)/gd2 - 0.5;
      const Real zi = (z - gx3)/gd3 - 0.5;
      Real fx = floor(xi + 1.0e-9), fy = floor(yi + 1.0e-9), fz = floor(zi + 1.0e-9);
      const Real s[3] = {xi - fx, yi - fy, zi - fz};
      const int i0[3] = {static_cast<int>(fx), static_cast<int>(fy), static_cast<int>(fz)};
      const int gn[3] = {g1, g2, g3};
      Real val[9] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
      if (fabs(s[0]) < 1.0e-8 && fabs(s[1]) < 1.0e-8 && fabs(s[2]) < 1.0e-8) {
        const int ig = ((i0[0] % g1) + g1) % g1;
        const int jg = ((i0[1] % g2) + g2) % g2;
        const int kg = ((i0[2] % g3) + g3) % g3;
        const size_t c = (static_cast<size_t>(kg)*g2 + jg)*g1 + ig;
        for (int v=0; v<9; ++v) { val[v] = fld(v,c); }
      } else {
        Real w[3][4];
        int idx[3][4];
        for (int d=0; d<3; ++d) {
          const Real t = s[d];
          w[d][0] = -t*(t - 1.0)*(t - 2.0)/6.0;
          w[d][1] = (t + 1.0)*(t - 1.0)*(t - 2.0)/2.0;
          w[d][2] = -(t + 1.0)*t*(t - 2.0)/2.0;
          w[d][3] = (t + 1.0)*t*(t - 1.0)/6.0;
          for (int q=0; q<4; ++q) {
            idx[d][q] = (((i0[d] - 1 + q) % gn[d]) + gn[d]) % gn[d];
          }
        }
        for (int c3=0; c3<4; ++c3) {
          for (int c2=0; c2<4; ++c2) {
            for (int c1=0; c1<4; ++c1) {
              const size_t c = (static_cast<size_t>(idx[2][c3])*g2 + idx[1][c2])*g1
                               + idx[0][c1];
              const Real ww = w[0][c1]*w[1][c2]*w[2][c3];
              for (int v=0; v<9; ++v) { val[v] += ww*fld(v,c); }
            }
          }
        }
      }
      psi = val[0];
      trk = val[1];
      alp = val[2];
      for (int v=0; v<6; ++v) { ah[v] = val[3+v]; }
    }
    const Real psi2 = psi*psi;
    const Real psi4 = psi2*psi2;
    adm.psi4(m,k,j,i) = psi4;
    int v = 0;
    for (int a=0; a<3; ++a) {
      adm.beta_u(m,a,k,j,i) = (a == 0) ? sh0 : ((a == 1) ? sh1 : sh2);
      for (int b=a; b<3; ++b) {
        const Real dab = (a == b) ? 1.0 : 0.0;
        adm.g_dd(m,a,b,k,j,i) = psi4*dab;
        adm.vK_dd(m,a,b,k,j,i) = ah[v]/psi2 + psi4*dab*trk/3.0;
        ++v;
      }
    }
    adm.alpha(m,k,j,i) = alp;
  });
  } else {
    // ---- with the fluid: the same fields, the conformal metric gt_ij of the file
    // (NRCOSMO2), and the fluid's energy density rho and covariant velocity u_i.  rho and
    // u_i of every cell wait in the primitive array (slots IEN and IVX..IVZ) until the
    // metric of the evolved variables is back (below).
    auto w0f = pmbp->pmhd->w0;
    const Real rho_b = 3.0*hubble*hubble/(8.0*M_PI);
    par_for("nrpic_cosmo_fluid_adm", DevExeSpace(), 0, nmb-1, 0, n3-1, 0, n2-1, 0, n1-1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      Real psi = 1.0, trk = -3.0*hubble, alp = 1.0;
      Real ah[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
      Real gt[6] = {1.0, 0.0, 0.0, 1.0, 0.0, 1.0};
      Real rho = rho_b;
      Real ud[3] = {0.0, 0.0, 0.0};
      if (from_file) {
        const Real x = CellCenterX(i-is, nx1, size.d_view(m).x1min,
                                   size.d_view(m).x1max);
        const Real y = CellCenterX(j-js, nx2, size.d_view(m).x2min,
                                   size.d_view(m).x2max);
        const Real z = CellCenterX(k-ks, nx3, size.d_view(m).x3min,
                                   size.d_view(m).x3max);
        // as in the kernel above, in units of the cells of the file's mesh (f1 x f2 x
        // f3, the root mesh or 2^p times finer): the value of the file where the cell
        // centre is one of its own, cubic Lagrange interpolation (periodic) elsewhere
        const Real xi = (x - gx1)/fd1 - 0.5;
        const Real yi = (y - gx2)/fd2 - 0.5;
        const Real zi = (z - gx3)/fd3 - 0.5;
        Real fx = floor(xi + 1.0e-9), fy = floor(yi + 1.0e-9), fz = floor(zi + 1.0e-9);
        const Real s[3] = {xi - fx, yi - fy, zi - fz};
        const int i0[3] = {static_cast<int>(fx), static_cast<int>(fy),
                           static_cast<int>(fz)};
        const int gn[3] = {f1, f2, f3};
        Real val[19];
        for (int v=0; v<19; ++v) { val[v] = 0.0; }
        if (fabs(s[0]) < 1.0e-8 && fabs(s[1]) < 1.0e-8 && fabs(s[2]) < 1.0e-8) {
          const int ig = ((i0[0] % f1) + f1) % f1;
          const int jg = ((i0[1] % f2) + f2) % f2;
          const int kg = ((i0[2] % f3) + f3) % f3;
          const size_t c = (static_cast<size_t>(kg)*f2 + jg)*f1 + ig;
          for (int v=0; v<19; ++v) { val[v] = fld(v,c); }
        } else {
          Real w[3][4];
          int idx[3][4];
          for (int d=0; d<3; ++d) {
            const Real t = s[d];
            w[d][0] = -t*(t - 1.0)*(t - 2.0)/6.0;
            w[d][1] = (t + 1.0)*(t - 1.0)*(t - 2.0)/2.0;
            w[d][2] = -(t + 1.0)*t*(t - 2.0)/2.0;
            w[d][3] = (t + 1.0)*t*(t - 1.0)/6.0;
            for (int q=0; q<4; ++q) {
              idx[d][q] = (((i0[d] - 1 + q) % gn[d]) + gn[d]) % gn[d];
            }
          }
          for (int c3=0; c3<4; ++c3) {
            for (int c2=0; c2<4; ++c2) {
              for (int c1=0; c1<4; ++c1) {
                const size_t c = (static_cast<size_t>(idx[2][c3])*f2 + idx[1][c2])*f1
                                 + idx[0][c1];
                const Real ww = w[0][c1]*w[1][c2]*w[2][c3];
                for (int v=0; v<19; ++v) { val[v] += ww*fld(v,c); }
              }
            }
          }
        }
        psi = val[0];
        trk = val[1];
        alp = val[2];
        for (int v=0; v<6; ++v) { ah[v] = val[3+v]; }
        for (int v=0; v<6; ++v) { gt[v] = val[9+v]; }
        rho = val[15];
        for (int a=0; a<3; ++a) { ud[a] = val[16+a]; }
        // unit determinant of the conformal metric, so that the volume element is
        // psi^6; then Ahat_ij without its trace with respect to it, so that the trace
        // of K_ij is K
        const Real det = adm::SpatialDet(gt[0], gt[1], gt[2], gt[3], gt[4], gt[5]);
        const Real cb = 1.0/cbrt(det);
        for (int v=0; v<6; ++v) { gt[v] *= cb; }
        Real gu[6];
        const Real det1 = adm::SpatialDet(gt[0], gt[1], gt[2], gt[3], gt[4], gt[5]);
        adm::SpatialInv(1.0/det1, gt[0], gt[1], gt[2], gt[3], gt[4], gt[5],
                        &gu[0], &gu[1], &gu[2], &gu[3], &gu[4], &gu[5]);
        const Real tr = gu[0]*ah[0] + gu[3]*ah[3] + gu[5]*ah[5]
                        + 2.0*(gu[1]*ah[1] + gu[2]*ah[2] + gu[4]*ah[4]);
        for (int v=0; v<6; ++v) { ah[v] -= gt[v]*tr/3.0; }
      }
      const Real psi2 = psi*psi;
      const Real psi4 = psi2*psi2;
      adm.psi4(m,k,j,i) = psi4;
      int v = 0;
      for (int a=0; a<3; ++a) {
        adm.beta_u(m,a,k,j,i) = (a == 0) ? sh0 : ((a == 1) ? sh1 : sh2);
        for (int b=a; b<3; ++b) {
          adm.g_dd(m,a,b,k,j,i) = psi4*gt[v];
          adm.vK_dd(m,a,b,k,j,i) = ah[v]/psi2 + psi4*gt[v]*trk/3.0;
          ++v;
        }
      }
      adm.alpha(m,k,j,i) = alp;
      w0f(m,IDN,k,j,i) = 0.0;
      w0f(m,IEN,k,j,i) = rho;
      w0f(m,IVX,k,j,i) = ud[0];
      w0f(m,IVY,k,j,i) = ud[1];
      w0f(m,IVZ,k,j,i) = ud[2];
    });
  }

  // ---- Z4c variables and constraints (the matter sources are deposited later)
  switch (indcs.ng) {
    case 2: pmbp->pz4c->ADMToZ4c<2>(pmbp, pin); break;
    case 3: pmbp->pz4c->ADMToZ4c<3>(pmbp, pin); break;
    case 4: pmbp->pz4c->ADMToZ4c<4>(pmbp, pin); break;
  }
  // ---- white noise on the evolved fields
  const Real namp = pin->GetOrAddReal("problem", "noise_amp", 0.0);
  if (namp > 0.0) {
    const Real nat = pin->GetOrAddReal("problem", "noise_atilde", namp);
    const Real nth = pin->GetOrAddReal("problem", "noise_theta", namp);
    const Real ngm = pin->GetOrAddReal("problem", "noise_gamma", namp);
    const std::uint64_t seed = static_cast<std::uint64_t>(
        pin->GetOrAddInteger("problem", "noise_seed", 1));
    auto u0 = pmbp->pz4c->u0;
    const int ichi = z4c::Z4c::I_Z4C_CHI, igxx = z4c::Z4c::I_Z4C_GXX;
    const int ikh = z4c::Z4c::I_Z4C_KHAT, iaxx = z4c::Z4c::I_Z4C_AXX;
    const int igam = z4c::Z4c::I_Z4C_GAMX, ith = z4c::Z4c::I_Z4C_THETA;
    const int ial = z4c::Z4c::I_Z4C_ALPHA;
    par_for("nrpic_cosmo_noise", DevExeSpace(), 0, nmb-1, 0, n3-1, 0, n2-1, 0, n1-1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i-is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j-js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k-ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      int ig = static_cast<int>(floor((x - gx1)/gd1));
      int jg = static_cast<int>(floor((y - gx2)/gd2));
      int kg = static_cast<int>(floor((z - gx3)/gd3));
      ig = ((ig % g1) + g1) % g1;
      jg = ((jg % g2) + g2) % g2;
      kg = ((kg % g3) + g3) % g3;
      const std::uint64_t c = (static_cast<std::uint64_t>(kg)*g2 + jg)*g1 + ig;
      u0(m,ial,k,j,i) *= 1.0 + namp*CosmoNoise(c, 0, seed);
      u0(m,ichi,k,j,i) *= 1.0 + namp*CosmoNoise(c, 1, seed);
      u0(m,ikh,k,j,i) *= 1.0 + namp*CosmoNoise(c, 2, seed);
      u0(m,ith,k,j,i) += nth*CosmoNoise(c, 3, seed);
      for (int a=0; a<3; ++a) {
        u0(m,igam+a,k,j,i) += ngm*CosmoNoise(c, 4+a, seed);
      }
      for (int a=0; a<6; ++a) {
        u0(m,igxx+a,k,j,i) += namp*CosmoNoise(c, 7+a, seed);
        u0(m,iaxx+a,k,j,i) += nat*CosmoNoise(c, 13+a, seed);
      }
    });
  }
  pmbp->pz4c->Z4cToADM(pmbp);
  if (fluid) {
    // ---- primitive variables of the fluid from rho and u_i, with the metric the
    // evolution starts from (that of the Z4c variables).  Rest-mass density of the
    // tracer D = fluid_tracer (rho/fluid_rho_ref)^(1/gamma); internal energy density
    // rho - D, turned into the pressure (gamma - 1)(rho - D) by the equation of state of
    // dyn_grmhd, whose energy density D + p/(gamma - 1) is then rho; W v^i = gamma^ij u_j.
    auto w0_ = pmbp->pmhd->w0;
    const Real tr_ = fl_tracer, rr_ = fl_rho_ref, ne_ = fl_nexp;
    par_for("nrpic_cosmo_fluid_prim", DevExeSpace(), 0, nmb-1, 0, n3-1, 0, n2-1, 0, n1-1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real rho = w0_(m,IEN,k,j,i);
      const Real ud[3] = {w0_(m,IVX,k,j,i), w0_(m,IVY,k,j,i), w0_(m,IVZ,k,j,i)};
      const Real dn = tr_*pow(rho/rr_, ne_);
      const Real det = adm::SpatialDet(adm.g_dd(m,0,0,k,j,i), adm.g_dd(m,0,1,k,j,i),
                                       adm.g_dd(m,0,2,k,j,i), adm.g_dd(m,1,1,k,j,i),
                                       adm.g_dd(m,1,2,k,j,i), adm.g_dd(m,2,2,k,j,i));
      Real gu[6];
      adm::SpatialInv(1.0/det, adm.g_dd(m,0,0,k,j,i), adm.g_dd(m,0,1,k,j,i),
                      adm.g_dd(m,0,2,k,j,i), adm.g_dd(m,1,1,k,j,i),
                      adm.g_dd(m,1,2,k,j,i), adm.g_dd(m,2,2,k,j,i),
                      &gu[0], &gu[1], &gu[2], &gu[3], &gu[4], &gu[5]);
      w0_(m,IDN,k,j,i) = dn;
      w0_(m,IVX,k,j,i) = gu[0]*ud[0] + gu[1]*ud[1] + gu[2]*ud[2];
      w0_(m,IVY,k,j,i) = gu[1]*ud[0] + gu[3]*ud[1] + gu[4]*ud[2];
      w0_(m,IVZ,k,j,i) = gu[2]*ud[0] + gu[4]*ud[1] + gu[5]*ud[2];
      w0_(m,IEN,k,j,i) = rho - dn;
    });
    pmbp->pdyngr->ConvertInternalEnergyToPressure(0, n1-1, 0, n2-1, 0, n3-1);
    // no magnetic field
    Kokkos::deep_copy(pmbp->pmhd->b0.x1f, 0.0);
    Kokkos::deep_copy(pmbp->pmhd->b0.x2f, 0.0);
    Kokkos::deep_copy(pmbp->pmhd->b0.x3f, 0.0);
    Kokkos::deep_copy(pmbp->pmhd->bcc0, 0.0);
    // conserved variables and the sources E, S_i, S_ij of the spacetime
    pmbp->pdyngr->PrimToConInit(0, n1-1, 0, n2-1, 0, n3-1);
  }
  switch (indcs.ng) {
    case 2: pmbp->pz4c->ADMConstraints<2>(pmbp); break;
    case 3: pmbp->pz4c->ADMConstraints<3>(pmbp); break;
    case 4: pmbp->pz4c->ADMConstraints<4>(pmbp); break;
  }
  if (fluid && global_variable::my_rank == 0) {
    std::printf("NRPIC: radiation fluid of nrpic_cosmo, gamma = %.16g, fluid_rho_ref = "
                "%.16e, fluid_tracer = %.16e\n", fl_gamma, fl_rho_ref, fl_tracer);
  }
  if (global_variable::my_rank == 0) {
    std::cout << "NRPIC: cosmological initial data, id = " << id << std::endl;
  }
  return;
}
