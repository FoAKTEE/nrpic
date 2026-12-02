//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_xcts.cpp
//! \brief GPU-accelerated SpECTRE-style Extended Conformal Thin Sandwich (XCTS) initial
//! data solver for the NRPIC particle module (<particles> id_xcts = true).
//!
//! Solves the five coupled nonlinear XCTS elliptic equations for:
//!   U[0] = delta_psi  (conformal factor perturbation, psi = 1 + U[0])
//!   U[1] = delta_Phi  (densitized lapse perturbation, Phi = alpha * psi = alpha_bg + U[1])
//!   U[2..4] = delta_beta^i (inertial shift perturbation, beta_inert^i = beta_bg^i + U[2+i])
//! over a conformally flat ("flat") or Boosted 3D Superposed Kerr-Schild ("sks")
//! conformal background geometry (nrpic_sks.hpp), coupled to live NRPIC / Variational
//! GR-PIC matter sources (E, S_i, S_ij) in a helical co-rotating Killing frame
//! (Omega_0, a_dot_0), with multipole far-field outer BCs (nrpic_idfar.hpp), immersed
//! Cook-Pfeiffer apparent-horizon excision BCs, right-preconditioned matrix-free
//! Newton-FGMRES(m) on the GPU preconditioned by MGGravityDriver::SolvePoisson, and
//! C^4 SPD Turducken core stuffing for smooth Z4c/BSSN moving-puncture evolution.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>
#include <Kokkos_Timer.hpp>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "mesh/mesh_refinement.hpp"
#include "bvals/bvals.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "gravity/gravity.hpp"
#include "gravity/mg_gravity.hpp"
#include "multigrid/multigrid.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_idfar.hpp"
#include "particles/nrpic_sks.hpp"

namespace particles {

namespace {

void XctsFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in nrpic_xcts.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

//! 4th/6th-order centered first derivative of component c of a 5D view
template <int ORDER>
KOKKOS_INLINE_FUNCTION
Real XctsDx(const int dir, const Real idx[3], const DvceArray5D<Real> &q,
            const int m, const int c, const int k, const int j, const int i) {
  const int sk = (dir == 2) ? 1 : 0;
  const int sj = (dir == 1) ? 1 : 0;
  const int si = (dir == 0) ? 1 : 0;
  Real out = 0.0;
  if constexpr (ORDER == 4) {
    out = (1.0 / 12.0) * (q(m, c, k - 2*sk, j - 2*sj, i - 2*si) -
                          q(m, c, k + 2*sk, j + 2*sj, i + 2*si))
        + (2.0 / 3.0)  * (q(m, c, k + sk,   j + sj,   i + si) -
                          q(m, c, k - sk,   j - sj,   i - si));
  } else {
    out = (1.0 / 60.0) * (q(m, c, k + 3*sk, j + 3*sj, i + 3*si) -
                          q(m, c, k - 3*sk, j - 3*sj, i - 3*si))
        + (3.0 / 20.0) * (q(m, c, k - 2*sk, j - 2*sj, i - 2*si) -
                          q(m, c, k + 2*sk, j + 2*sj, i + 2*si))
        + (3.0 / 4.0)  * (q(m, c, k + sk,   j + sj,   i + si) -
                          q(m, c, k - sk,   j - sj,   i - si));
  }
  return out * idx[dir];
}

//! 4th/6th-order centered second derivative of component c of a 5D view
template <int ORDER>
KOKKOS_INLINE_FUNCTION
Real XctsDxx(const int dir, const Real idx[3], const DvceArray5D<Real> &q,
             const int m, const int c, const int k, const int j, const int i) {
  const int sk = (dir == 2) ? 1 : 0;
  const int sj = (dir == 1) ? 1 : 0;
  const int si = (dir == 0) ? 1 : 0;
  Real out = 0.0;
  if constexpr (ORDER == 4) {
    out = -(1.0 / 12.0) * (q(m, c, k - 2*sk, j - 2*sj, i - 2*si) +
                           q(m, c, k + 2*sk, j + 2*sj, i + 2*si))
        +  (4.0 / 3.0)  * (q(m, c, k - sk,   j - sj,   i - si) +
                           q(m, c, k + sk,   j + sj,   i + si))
        -  2.5          *  q(m, c, k, j, i);
  } else {
    out =  (1.0 / 90.0) * (q(m, c, k - 3*sk, j - 3*sj, i - 3*si) +
                           q(m, c, k + 3*sk, j + 3*sj, i + 3*si))
        -  (3.0 / 20.0) * (q(m, c, k - 2*sk, j - 2*sj, i - 2*si) +
                           q(m, c, k + 2*sk, j + 2*sj, i + 2*si))
        +  (1.5)        * (q(m, c, k - sk,   j - sj,   i - si) +
                           q(m, c, k + sk,   j + sj,   i + si))
        -  (49.0 / 18.0)*  q(m, c, k, j, i);
  }
  return out * idx[dir] * idx[dir];
}

//! 4th/6th-order centered mixed derivative d_a d_b (a != b) of component c of a 5D view
template <int ORDER>
KOKKOS_INLINE_FUNCTION
Real XctsDxy(const int d1, const int d2, const Real idx[3], const DvceArray5D<Real> &q,
             const int m, const int c, const int k, const int j, const int i) {
  const int sk1 = (d1 == 2) ? 1 : 0, sj1 = (d1 == 1) ? 1 : 0, si1 = (d1 == 0) ? 1 : 0;
  const int sk2 = (d2 == 2) ? 1 : 0, sj2 = (d2 == 1) ? 1 : 0, si2 = (d2 == 0) ? 1 : 0;
  Real out = 0.0;
  if constexpr (ORDER == 4) {
    const int off[4] = {-2, -1, 1, 2};
    const Real w[4]  = {1.0 / 12.0, -2.0 / 3.0, 2.0 / 3.0, -1.0 / 12.0};
    for (int a = 0; a < 4; ++a) {
      for (int b = 0; b < 4; ++b) {
        out += w[a] * w[b] * q(m, c, k + off[a]*sk1 + off[b]*sk2,
                                     j + off[a]*sj1 + off[b]*sj2,
                                     i + off[a]*si1 + off[b]*si2);
      }
    }
  } else {
    const int off[6] = {-3, -2, -1, 1, 2, 3};
    const Real w[6]  = {-1.0 / 60.0, 3.0 / 20.0, -3.0 / 4.0,
                         3.0 / 4.0, -3.0 / 20.0,  1.0 / 60.0};
    for (int a = 0; a < 6; ++a) {
      for (int b = 0; b < 6; ++b) {
        out += w[a] * w[b] * q(m, c, k + off[a]*sk1 + off[b]*sk2,
                                     j + off[a]*sj1 + off[b]*sj2,
                                     i + off[a]*si1 + off[b]*si2);
      }
    }
  }
  return out * idx[d1] * idx[d2];
}

//! Trilinear interpolation at (px, py, pz) on block m, falling back to searching all
//! blocks if out of block m's valid ghost-padded range.
template <typename SizeViewT>
KOKKOS_INLINE_FUNCTION
Real SampleViewGlobal(const DvceArray5D<Real> &arr, const int comp,
                      const SizeViewT &sz, const int nmb, const int hint_mb,
                      const int is, const int js, const int ks,
                      const int nx1, const int nx2, const int nx3, const int ng,
                      const Real px, const Real py, const Real pz) {
  auto try_block = [&](const int m, const Real pad, Real &val) -> bool {
    const Real dx = sz(m).dx1, dy = sz(m).dx2, dz = sz(m).dx3;
    const Real fx = (px - sz(m).x1min) / dx - 0.5;
    const Real fy = (py - sz(m).x2min) / dy - 0.5;
    const Real fz = (pz - sz(m).x3min) / dz - 0.5;
    const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
    const Real i0f = floor(fx), j0f = floor(fy), k0f = floor(fz);
    const int i0 = is + static_cast<int>(i0f);
    const int j0 = js + static_cast<int>(j0f);
    const int k0 = ks + static_cast<int>(k0f);
    if (fx < -pad || fx > static_cast<Real>(nx1 - 1) + pad ||
        fy < -pad || fy > static_cast<Real>(nx2 - 1) + pad ||
        fz < -pad || fz > static_cast<Real>(nx3 - 1) + pad) {
      return false;
    }
    if (i0 < 0 || i0 + 1 >= n1 || j0 < 0 || j0 + 1 >= n2 || k0 < 0 || k0 + 1 >= n3) {
      return false;
    }
    const Real tx = fx - i0f, ty = fy - j0f, tz = fz - k0f;
    const Real wx0 = 1.0 - tx, wy0 = 1.0 - ty, wz0 = 1.0 - tz;
    val = wz0 * (wy0 * (wx0 * arr(m, comp, k0,   j0,   i0) +
                        tx  * arr(m, comp, k0,   j0,   i0 + 1)) +
                 ty  * (wx0 * arr(m, comp, k0,   j0+1, i0) +
                        tx  * arr(m, comp, k0,   j0+1, i0 + 1)))
        + tz  * (wy0 * (wx0 * arr(m, comp, k0+1, j0,   i0) +
                        tx  * arr(m, comp, k0+1, j0,   i0 + 1)) +
                 ty  * (wx0 * arr(m, comp, k0+1, j0+1, i0) +
                        tx  * arr(m, comp, k0+1, j0+1, i0 + 1)));
    return true;
  };

  Real val = 0.0;
  // Fast path: sample inside hint_mb with up to (ng - 1) ghost padding
  const Real gpad = static_cast<Real>(ng - 1);
  if (try_block(hint_mb, gpad, val)) return val;
  // Fallback: find active block containing point (strictly inside [0, nx])
  for (int m = 0; m < nmb; ++m) {
    if (px >= sz(m).x1min && px <= sz(m).x1max &&
        py >= sz(m).x2min && py <= sz(m).x2max &&
        pz >= sz(m).x3min && pz <= sz(m).x3max) {
      if (try_block(m, 1.0, val)) return val;
    }
  }
  // Last-resort clamp within hint_mb
  const Real dx = sz(hint_mb).dx1, dy = sz(hint_mb).dx2, dz = sz(hint_mb).dx3;
  const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
  Real fx = (px - sz(hint_mb).x1min) / dx - 0.5;
  Real fy = (py - sz(hint_mb).x2min) / dy - 0.5;
  Real fz = (pz - sz(hint_mb).x3min) / dz - 0.5;
  fx = fmax(static_cast<Real>(-ng), fmin(fx, static_cast<Real>(nx1 + ng - 2)));
  fy = fmax(static_cast<Real>(-ng), fmin(fy, static_cast<Real>(nx2 + ng - 2)));
  fz = fmax(static_cast<Real>(-ng), fmin(fz, static_cast<Real>(nx3 + ng - 2)));
  int i0 = is + static_cast<int>(floor(fx));
  int j0 = js + static_cast<int>(floor(fy));
  int k0 = ks + static_cast<int>(floor(fz));
  i0 = (i0 < 0) ? 0 : ((i0 >= n1 - 1) ? n1 - 2 : i0);
  j0 = (j0 < 0) ? 0 : ((j0 >= n2 - 1) ? n2 - 2 : j0);
  k0 = (k0 < 0) ? 0 : ((k0 >= n3 - 1) ? n3 - 2 : k0);
  const Real tx = fx - static_cast<Real>(i0 - is);
  const Real ty = fy - static_cast<Real>(j0 - js);
  const Real tz = fz - static_cast<Real>(k0 - ks);
  const Real wx0 = 1.0 - tx, wy0 = 1.0 - ty, wz0 = 1.0 - tz;
  return wz0 * (wy0 * (wx0 * arr(hint_mb, comp, k0,   j0,   i0) +
                       tx  * arr(hint_mb, comp, k0,   j0,   i0 + 1)) +
                ty  * (wx0 * arr(hint_mb, comp, k0,   j0+1, i0) +
                       tx  * arr(hint_mb, comp, k0,   j0+1, i0 + 1)))
       + tz  * (wy0 * (wx0 * arr(hint_mb, comp, k0+1, j0,   i0) +
                       tx  * arr(hint_mb, comp, k0+1, j0,   i0 + 1)) +
                ty  * (wx0 * arr(hint_mb, comp, k0+1, j0+1, i0) +
                       tx  * arr(hint_mb, comp, k0+1, j0+1, i0 + 1)));
}

//! Record for an immersed excision band cell (tag == 1) precomputed once on GPU
struct ExcBandCell {
  int m, k, j, i;
  int owner;
  Real d_surf;       // Euclidean distance along n_hat from cell center to r = r_exc
  Real x_surf[3];    // intersection point on r = r_exc
  Real n_hat[3];     // Euclidean unit outward normal grad(r_KS)/|grad(r_KS)| (collinear with xg -> x_surf)
  Real s_hat[3];     // Euclidean unit outward direction along conformal normal bar_s^i
  Real s_up[3];      // conformal unit outward normal bar_s^i at x_surf
  Real s_norm;       // Euclidean norm |bar_s|_Euc at x_surf
  Real div_s;        // conformal divergence bar_D_i bar_s^i at x_surf
  Real h1_n, h2_n;   // outward distances along n_hat (all 8 trilinear corners guaranteed tag == 0)
  Real h1_s, h2_s;   // outward distances along s_hat (all 8 trilinear corners guaranteed tag == 0)
  Real alp_surf;     // alpha_bg(x_surf)
  Real bet_surf[3];  // beta_bg^i(x_surf)
  Real gdd_surf[6];  // bar_gamma_ij(x_surf)
  Real trK_surf;     // K(x_surf)
  Real h_rot_vel[3]; // exact relativistic horizon null-generator 3-velocity on S = r_exc
};

//! Norm & diagnostics summary across all 5 XCTS equations on exterior active cells
struct XctsNorms {
  Real fmax[5] = {0, 0, 0, 0, 0};
  Real l2[5]   = {0, 0, 0, 0, 0};
  Real scale[5]= {0, 0, 0, 0, 0};
  Real hmax = 0.0, hrms = 0.0;
  Real mmax = 0.0, mrms = 0.0;
  Real psimin = 0.0, psimax = 0.0;
  Real alpmin = 0.0, alpmax = 0.0;
  Real vol = 0.0;
  Real tot_l2 = 0.0;
};

}  // namespace

//----------------------------------------------------------------------------------------
//! \fn void Particles::NrpicXctsInit
//! \brief Reads <particles> id_xcts and XCTS options; allocates boundary buffers if active.

void Particles::NrpicXctsInit(ParameterInput *pin) {
  xcts.on = false;
  if (!pin->DoesParameterExist("particles", "id_xcts")) return;
  xcts.on = pin->GetBoolean("particles", "id_xcts");
  if (!xcts.on) return;

  if (ids.on) {
    XctsFatal("cannot enable both <particles> id_solve = true and id_xcts = true");
  }
  if (global_variable::nranks > 1) {
    XctsFatal("<particles> id_xcts currently requires a single MPI rank");
  }
  Mesh *pm = pmy_pack->pmesh;
  if (nropt.metric != NrpicMetric::mesh || pmy_pack->pz4c == nullptr || nropt.newton) {
    XctsFatal("<particles> id_xcts requires metric = mesh and a <z4c> block");
  }

  const std::string sol = pin->GetOrAddString("particles", "xcts_solver", "spectral");
  if (sol == "spectral" || sol == "spec" || sol == "dg") {
    xcts.solver = 1;
  } else if (sol == "fd" || sol == "cartesian") {
    xcts.solver = 0;
  } else {
    XctsFatal("<particles> xcts_solver = '" + sol + "' not recognized (spectral or fd)");
  }

  if (xcts.solver == 0 && !pin->DoesBlockExist("gravity")) {
    XctsFatal("<particles> xcts_solver = fd requires a <gravity> block for multigrid "
              "preconditioning (four_pi_G = 1, threshold = 0; mg_bc = robin)");
  }

  const std::string bg = pin->GetOrAddString("particles", "xcts_bg", "sks");
  if (bg == "sks") {
    xcts.bg = 0;
  } else if (bg == "flat") {
    xcts.bg = 1;
  } else {
    XctsFatal("<particles> xcts_bg = '" + bg + "' not recognized (sks or flat)");
  }

  const std::string res = pin->GetOrAddString("particles", "xcts_residual", "stencil");
  if (res == "code") {
    xcts.residual = 0;
  } else if (res == "stencil") {
    xcts.residual = 1;
  } else {
    XctsFatal("<particles> xcts_residual = '" + res + "' not recognized (stencil or code)");
  }

  const int default_order = (pm->mb_indcs.ng >= 3) ? 6 : 4;
  xcts.fd_order = pin->GetOrAddInteger("particles", "xcts_fd_order", default_order);
  if (xcts.fd_order != 4 && xcts.fd_order != 6) {
    XctsFatal("<particles> xcts_fd_order must be 4 or 6");
  }
  if (xcts.fd_order == 6 && pm->mb_indcs.ng < 3) {
    XctsFatal("<particles> xcts_fd_order = 6 requires <mesh> nghost >= 3");
  }

  const std::string ah = pin->GetOrAddString("particles", "xcts_ah_bc", "cook_pfeiffer");
  if (ah == "cook_pfeiffer") {
    xcts.ah_bc = 0;
  } else if (ah == "ks_dirichlet") {
    xcts.ah_bc = 1;
  } else {
    XctsFatal("<particles> xcts_ah_bc = '" + ah + "' not recognized");
  }

  xcts.rexc_fac   = pin->GetOrAddReal("particles", "xcts_rexc_fac", 1.0);
  xcts.rstuff_fac = pin->GetOrAddReal("particles", "xcts_rstuff_fac", 0.50);
  if (!(xcts.rexc_fac > 0.2) || !(xcts.rstuff_fac > 0.0) ||
      xcts.rstuff_fac > xcts.rexc_fac) {
    XctsFatal("require 0 < xcts_rstuff_fac <= xcts_rexc_fac");
  }
  xcts.keep_gauge = pin->GetOrAddBoolean("particles", "xcts_keep_gauge", true);

  xcts.omega[0] = pin->GetOrAddReal("particles", "xcts_omega_x", 0.0);
  xcts.omega[1] = pin->GetOrAddReal("particles", "xcts_omega_y", 0.0);
  xcts.omega[2] = pin->GetOrAddReal("particles", "xcts_omega_z",
                                    pin->GetOrAddReal("particles", "xcts_omega", 0.0));
  xcts.adot     = pin->GetOrAddReal("particles", "xcts_adot", 0.0);
  xcts.cm[0]    = pin->GetOrAddReal("particles", "xcts_cm_x1", 0.0);
  xcts.cm[1]    = pin->GetOrAddReal("particles", "xcts_cm_x2", 0.0);
  xcts.cm[2]    = pin->GetOrAddReal("particles", "xcts_cm_x3", 0.0);

  xcts.tol           = pin->GetOrAddReal("particles", "xcts_tol", 1.0e-8);
  xcts.maxit         = pin->GetOrAddInteger("particles", "xcts_maxit", 25);
  xcts.lin_tol       = pin->GetOrAddReal("particles", "xcts_lin_tol", 1.0e-2);
  xcts.gmres_restart = pin->GetOrAddInteger("particles", "xcts_gmres_restart", 15);
  xcts.gmres_maxit   = pin->GetOrAddInteger("particles", "xcts_gmres_maxit", 30);
  xcts.mg_tol        = pin->GetOrAddReal("particles", "xcts_mg_tol", 1.0e-2);
  xcts.dump          = pin->GetOrAddBoolean("particles", "xcts_dump", false);
  xcts.skip_solve    = pin->GetOrAddBoolean("particles", "xcts_skip_solve", false);

  xcts.spec_n           = pin->GetOrAddInteger("particles", "xcts_spec_n", 10);
  if (xcts.spec_n < 4 || xcts.spec_n > 16) {
    XctsFatal("<particles> xcts_spec_n must be in [4, 16]");
  }
  xcts.spec_nshells     = pin->GetOrAddInteger("particles", "xcts_spec_nshells", 2);
  if (xcts.spec_nshells < 1 || xcts.spec_nshells > 6) {
    XctsFatal("<particles> xcts_spec_nshells must be in [1, 6]");
  }
  xcts.spec_href        = pin->GetOrAddInteger("particles", "xcts_spec_href", 0);
  if (xcts.spec_href < 0 || xcts.spec_href > 1) {
    XctsFatal("<particles> xcts_spec_href must be 0 or 1");
  }
  xcts.spec_rout        = pin->GetOrAddReal("particles", "xcts_spec_rout", 1.0e9);
  xcts.spec_pen         = pin->GetOrAddReal("particles", "xcts_spec_pen", 4.0);
  xcts.spec_smoother_it = pin->GetOrAddInteger("particles", "xcts_spec_smoother_it", 3);
  xcts.spec_sub_gmres   = pin->GetOrAddInteger("particles", "xcts_spec_sub_gmres", 6);
  xcts.check_jac        = pin->GetOrAddBoolean("particles", "xcts_check_jac", false);
  xcts.tune_params      = pin->GetOrAddBoolean("particles", "xcts_tune_params", false);
  xcts.tune_maxit       = pin->GetOrAddInteger("particles", "xcts_tune_maxit", 8);
  xcts.tune_tol         = pin->GetOrAddReal("particles", "xcts_tune_tol", 1.0e-7);
  xcts.tune_virial      = pin->GetOrAddBoolean("particles", "xcts_tune_virial", false);

  const std::string fr = pin->GetOrAddString("particles", "xcts_far", "multipole");
  if (fr == "multipole") {
    xcts.far = 1;
  } else if (fr == "robin") {
    xcts.far = 0;
  } else {
    XctsFatal("<particles> xcts_far = '" + fr + "' not recognized");
  }
  xcts.far_lmax = pin->GetOrAddInteger("particles", "xcts_far_lmax", 4);
  if (xcts.far_lmax < 0 || xcts.far_lmax > kIdFarLmax) {
    XctsFatal("<particles> xcts_far_lmax must be between 0 and 4");
  }
  xcts.far_radius = pin->GetOrAddReal("particles", "xcts_far_radius", 0.90);

  // Read SKS black holes from xcts_nbh / xcts_bh<c>_*, or auto-import from nrpic_cf
  xcts.nbh = 0;
  xcts.bh_data.clear();
  xcts.bh_targets.clear();
  if (xcts.bg == 0) {
    if (pin->DoesParameterExist("particles", "xcts_nbh")) {
      const int nbh = pin->GetInteger("particles", "xcts_nbh");
      if (nbh < 0 || nbh > nrpic_sks::kSksMaxBH) {
        XctsFatal("<particles> xcts_nbh must be in [0, 8]");
      }
      for (int c = 0; c < nbh; ++c) {
        const std::string pre = "xcts_bh" + std::to_string(c) + "_";
        const Real x1 = pin->GetOrAddReal("particles", pre + "x1", 0.0);
        const Real x2 = pin->GetOrAddReal("particles", pre + "x2", 0.0);
        const Real x3 = pin->GetOrAddReal("particles", pre + "x3", 0.0);
        const Real mass = pin->GetReal("particles", pre + "mass");
        Real a[3] = {0.0, 0.0, 0.0};
        if (pin->DoesParameterExist("particles", pre + "chi1") ||
            pin->DoesParameterExist("particles", pre + "chi2") ||
            pin->DoesParameterExist("particles", pre + "chi3")) {
          a[0] = mass * pin->GetOrAddReal("particles", pre + "chi1", 0.0);
          a[1] = mass * pin->GetOrAddReal("particles", pre + "chi2", 0.0);
          a[2] = mass * pin->GetOrAddReal("particles", pre + "chi3", 0.0);
        } else {
          a[0] = pin->GetOrAddReal("particles", pre + "s1", 0.0) / fmax(mass, 1.0e-12);
          a[1] = pin->GetOrAddReal("particles", pre + "s2", 0.0) / fmax(mass, 1.0e-12);
          a[2] = pin->GetOrAddReal("particles", pre + "s3", 0.0) / fmax(mass, 1.0e-12);
        }
        const Real v1 = pin->GetOrAddReal("particles", pre + "v1", 0.0);
        const Real v2 = pin->GetOrAddReal("particles", pre + "v2", 0.0);
        const Real v3 = pin->GetOrAddReal("particles", pre + "v3", 0.0);
        const Real w  = pin->GetOrAddReal("particles", pre + "w", -1.0);
        const Real rf = pin->GetOrAddReal("particles", pre + "rexc_fac", xcts.rexc_fac);
        const Real sf = pin->GetOrAddReal("particles", pre + "rstuff_fac", xcts.rstuff_fac);
        const Real row[13] = {x1, x2, x3, mass, a[0], a[1], a[2], v1, v2, v3, w, rf, sf};
        for (int q = 0; q < 13; ++q) { xcts.bh_data.push_back(row[q]); }
        const Real tm  = pin->GetOrAddReal("particles", pre + "target_mass", mass);
        const Real tc1 = pin->GetOrAddReal("particles", pre + "target_chi1", a[0] / fmax(mass, 1.0e-12));
        const Real tc2 = pin->GetOrAddReal("particles", pre + "target_chi2", a[1] / fmax(mass, 1.0e-12));
        const Real tc3 = pin->GetOrAddReal("particles", pre + "target_chi3", a[2] / fmax(mass, 1.0e-12));
        xcts.bh_targets.push_back(tm);
        xcts.bh_targets.push_back(tc1);
        xcts.bh_targets.push_back(tc2);
        xcts.bh_targets.push_back(tc3);
        ++xcts.nbh;
      }
    } else if (pin->DoesParameterExist("problem", "pgen_name") &&
               pin->GetString("problem", "pgen_name") == "nrpic_cf" &&
               pin->DoesParameterExist("problem", "ncomp")) {
      const int ncomp = pin->GetInteger("problem", "ncomp");
      for (int c = 0; c < ncomp; ++c) {
        const std::string pre = "comp" + std::to_string(c) + "_";
        if (!pin->DoesParameterExist("problem", pre + "type")) continue;
        if (pin->GetString("problem", pre + "type") != "puncture") continue;
        if (xcts.nbh >= nrpic_sks::kSksMaxBH) {
          XctsFatal("too many puncture components for xcts_nbh");
        }
        const Real x1 = pin->GetOrAddReal("problem", pre + "x1", 0.0);
        const Real x2 = pin->GetOrAddReal("problem", pre + "x2", 0.0);
        const Real x3 = pin->GetOrAddReal("problem", pre + "x3", 0.0);
        const Real m  = pin->GetReal("problem", pre + "mass");
        const Real p1 = pin->GetOrAddReal("problem", pre + "p1", 0.0);
        const Real p2 = pin->GetOrAddReal("problem", pre + "p2", 0.0);
        const Real p3 = pin->GetOrAddReal("problem", pre + "p3", 0.0);
        const Real s1 = pin->GetOrAddReal("problem", pre + "s1", 0.0);
        const Real s2 = pin->GetOrAddReal("problem", pre + "s2", 0.0);
        const Real s3 = pin->GetOrAddReal("problem", pre + "s3", 0.0);
        const Real row[13] = {x1, x2, x3, m, s1 / fmax(m, 1.0e-12),
                              s2 / fmax(m, 1.0e-12), s3 / fmax(m, 1.0e-12),
                              p1 / fmax(m, 1.0e-12), p2 / fmax(m, 1.0e-12),
                              p3 / fmax(m, 1.0e-12), -1.0,
                              xcts.rexc_fac, xcts.rstuff_fac};
        for (int q = 0; q < 13; ++q) { xcts.bh_data.push_back(row[q]); }
        xcts.bh_targets.push_back(m);
        xcts.bh_targets.push_back(s1 / fmax(m * m, 1.0e-12));
        xcts.bh_targets.push_back(s2 / fmax(m * m, 1.0e-12));
        xcts.bh_targets.push_back(s3 / fmax(m * m, 1.0e-12));
        ++xcts.nbh;
      }
    }
  }

  if (xcts.solver == 0 && pbval_ids == nullptr) {
    pbval_ids = new MeshBoundaryValuesCC(pmy_pack, pin, pm->multilevel);
    pbval_ids->InitializeBuffers(1);
    if (pm->multilevel) {
      auto &indcs = pm->mb_indcs;
      const int nmbc = std::max(pmy_pack->nmb_thispack, pm->nmb_maxperrank);
      Kokkos::realloc(ids_coarse, nmbc, 1, indcs.cnx3 + 2 * indcs.ng,
                      indcs.cnx2 + 2 * indcs.ng, indcs.cnx1 + 2 * indcs.ng);
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Particles::NrpicSolveXcts
//! \brief Solves the 5 coupled XCTS equations on GPU, verifies Kerr-Schild / surface
//! diagnostics, applies C^4 Turducken stuffing inside r_exc, and hands data to Z4c.

void Particles::NrpicSolveXcts() {
  if (!xcts.on) return;
  if (xcts.solver == 1) {
    NrpicSolveXctsSpectral();
    return;
  }

  Kokkos::Timer total_timer;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  gravity::Gravity *pg = pmy_pack->pgrav;
  if (pg == nullptr || pg->pmgd == nullptr) {
    XctsFatal("XCTS solver found no <gravity> / multigrid module");
  }
  if (nw_driver == nullptr) {
    XctsFatal("XCTS solver has no driver pointer");
  }
  if (pmy_pack->pscalar != nullptr) {
    XctsFatal("<particles> id_xcts does not support scalar_field");
  }
  MGGravityDriver *pmgd = pg->pmgd;
  if (pmgd->Threshold() != 0.0) {
    XctsFatal("<particles> id_xcts requires <gravity> threshold = 0");
  }
  const bool periodic = pm->strictly_periodic;
  const bool robin = pmgd->IsRobin();
  if (!periodic && !robin) {
    XctsFatal("<particles> id_xcts on non-periodic mesh requires <gravity> mg_bc = robin");
  }

  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int ng = indcs.ng;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
  const int nmb = pmy_pack->nmb_thispack;
  const int nmb1 = nmb - 1;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto mb_bcs = pmy_pack->pmb->mb_bcs.d_view;

  {
    auto szh = pmy_pack->pmb->mb_size.h_view;
    for (int m = 0; m < nmb; ++m) {
      if (std::fabs(szh(m).dx1 - szh(m).dx2) > 1.0e-12 * szh(m).dx1 ||
          std::fabs(szh(m).dx1 - szh(m).dx3) > 1.0e-12 * szh(m).dx1) {
        XctsFatal("<particles> id_xcts requires cubic cells");
      }
    }
  }

  const Real xo = pmgd->RobinOrigin(0);
  const Real yo = pmgd->RobinOrigin(1);
  const Real zo = pmgd->RobinOrigin(2);
  const bool multilevel = pm->multilevel;
  const bool use_code = (xcts.residual == 0);
  const bool fd6 = (xcts.fd_order == 6);
  const bool use_sks = (xcts.bg == 0 && xcts.nbh > 0);
  const Real lambda = nropt.lambda;

  bool all_open = robin;
  for (int f = 0; f < 6; ++f) {
    if (pm->mesh_bcs[f] == BoundaryFlag::periodic) { all_open = false; }
  }
  const bool use_far = (xcts.far == 1) && all_open;
  const int far_lmax = xcts.far_lmax;
  Real rfar = 0.0;
  {
    const RegionSize &ms = pm->mesh_size;
    rfar = std::min(std::min(std::min(xo - ms.x1min, ms.x1max - xo),
                             std::min(yo - ms.x2min, ms.x2max - yo)),
                    std::min(zo - ms.x3min, ms.x3max - zo));
    rfar *= xcts.far_radius;
    if (use_far && !(rfar > 0.0)) {
      XctsFatal("<particles> xcts_far = multipole requires Robin center inside mesh");
    }
  }
  const Real rfar2 = rfar * rfar;

  // Build SksSet from xcts.bh_data
  nrpic_sks::SksSet sks;
  sks.n = (xcts.bg == 0) ? xcts.nbh : 0;
  Real min_bh_mass = 1.0;
  for (int c = 0; c < nrpic_sks::kSksMaxBH; ++c) {
    nrpic_sks::SksBH &b = sks.bh[c];
    for (int a = 0; a < 3; ++a) {
      b.x[a] = 0.0; b.spin[a] = 0.0; b.vel[a] = 0.0; b.om_h[a] = 0.0;
    }
    b.mass = 1.0; b.att_w = -1.0; b.rplus = 2.0; b.rexc = 2.0; b.rstuff = 1.0;
    if (c < sks.n) {
      const Real *v = &(xcts.bh_data[13 * c]);
      b.x[0] = v[0]; b.x[1] = v[1]; b.x[2] = v[2];
      b.mass = v[3];
      b.spin[0] = v[4]; b.spin[1] = v[5]; b.spin[2] = v[6];
      b.vel[0]  = v[7]; b.vel[1]  = v[8]; b.vel[2]  = v[9];
      b.att_w   = v[10];
      const Real a2 = b.spin[0]*b.spin[0] + b.spin[1]*b.spin[1] + b.spin[2]*b.spin[2];
      if (!(b.mass > 0.0) || a2 >= b.mass * b.mass * 0.999999) {
        XctsFatal("invalid Kerr BH mass or |chi| >= 1 in xcts");
      }
      const Real v2 = b.vel[0]*b.vel[0] + b.vel[1]*b.vel[1] + b.vel[2]*b.vel[2];
      if (v2 >= 0.98) { XctsFatal("BH boost speed |v| >= sqrt(0.98) unsupported"); }
      b.rplus  = b.mass + std::sqrt(b.mass * b.mass - a2);
      b.rexc   = v[11] * b.rplus;
      b.rstuff = v[12] * b.rplus;
      const Real denom_om = 2.0 * b.mass * b.rplus;
      for (int q = 0; q < 3; ++q) { b.om_h[q] = b.spin[q] / denom_om; }
      if (c == 0 || b.mass < min_bh_mass) { min_bh_mass = b.mass; }
    }
  }
  const Real om_frame[3] = {xcts.omega[0], xcts.omega[1], xcts.omega[2]};
  const Real adot_frame  = xcts.adot;
  const Real cm_frame[3] = {xcts.cm[0], xcts.cm[1], xcts.cm[2]};
  const bool has_helical = (om_frame[0] != 0.0 || om_frame[1] != 0.0 ||
                            om_frame[2] != 0.0 || adot_frame != 0.0);
  Real bg_vel_shift[3] = {0.0, 0.0, 0.0};
  if (use_sks && !has_helical && sks.n == 1 && sks.bh[0].att_w <= 0.0) {
    for (int a = 0; a < 3; ++a) { bg_vel_shift[a] = sks.bh[0].vel[a]; }
  }
  const Real micro_h = 5.0e-3 * fmax(min_bh_mass, 1.0e-2);

  auto &adm = pmy_pack->padm->adm;
  auto &con = pz4c->con;
  DvceArray5D<Real> tm;
  const bool has_tmunu = (pmy_pack->ptmunu != nullptr);
  if (has_tmunu) { tm = pmy_pack->ptmunu->u_tmunu; }

  // ---- Work arrays
  // Solution U[5]: 0=dpsi, 1=dPhi, 2=dbx, 3=dby, 4=dbz (with ghosts)
  DvceArray5D<Real> u_sol("xcts_u", nmb, 5, n3, n2, n1);
  DvceArray5D<Real> u_pert("xcts_upert", nmb, 5, n3, n2, n1);
  DvceArray5D<Real> u_try("xcts_utry", nmb, 5, n3, n2, n1);
  DvceArray5D<Real> f_sol("xcts_f", nmb, 5, n3, n2, n1);    // full 5-eq residual (active used)
  DvceArray5D<Real> f_pert("xcts_fp", nmb, 5, n3, n2, n1);
  DvceArray5D<Real> fld1("xcts_fld1", nmb, 1, n3, n2, n1);  // scalar scratch for ghost exchange & MG
  DvceArray5D<Real> far_u("xcts_faru", nmb, 5, n3, n2, n1); // far field for U[0..4]
  DvceArray5D<Real> ftmp("xcts_ftmp", nmb, 1, n3, n2, n1);
  DvceArray5D<Real> d_sol("xcts_d", nmb, 5, n3, n2, n1);    // Newton step delta U
  Kokkos::deep_copy(u_sol, 0.0);
  Kokkos::deep_copy(far_u, 0.0);

  // Cached densitized matter on active cells: E_tilde, S_tilde[0..2], S_tr_tilde
  DvceArray5D<Real> mat_tilde("xcts_mat", nmb, 5, nx3, nx2, nx1);
  Kokkos::deep_copy(mat_tilde, 0.0);

  // Background precomputed derivatives on active cells (only when use_sks):
  // 0:K, 1..3:dK, 4:barR, 5:lap_alp, 6..8:divB0, 9..17:divC
  DvceArray5D<Real> bg_aux;
  if (use_sks) {
    bg_aux = DvceArray5D<Real>("xcts_bgaux", nmb, 18, nx3, nx2, nx1);
  }

  // Cell classification: 0 = exterior PDE, 1 = immersed excision ghost band, 2 = deep interior
  DvceArray4D<int> cell_tag("xcts_tag", nmb, n3, n2, n1);
  DvceArray4D<int> cell_own("xcts_own", nmb, n3, n2, n1);
  const Real band_cells = fd6 ? 5.6 : 4.2;
  par_for("xcts_classify", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    if (!use_sks) {
      cell_tag(m, k, j, i) = 0;
      cell_own(m, k, j, i) = -1;
      return;
    }
    const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1;
    const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2;
    const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3;
    int owner = -1;
    Real r_ks = 0.0, gr[3];
    const Real ratio = nrpic_sks::SksMinRadiusRatio(sks, x, y, z, owner, r_ks, gr);
    cell_own(m, k, j, i) = owner;
    if (ratio >= 1.0) {
      cell_tag(m, k, j, i) = 0;
    } else {
      const Real gnorm = sqrt(fmax(gr[0]*gr[0] + gr[1]*gr[1] + gr[2]*gr[2], 1.0e-12));
      const Real r_band = sks.bh[owner].rexc - band_cells * sz(m).dx1 * gnorm;
      cell_tag(m, k, j, i) = (r_ks >= r_band) ? 1 : 2;
    }
  });
  Kokkos::fence();

  // Precompute active exterior background derivatives
  if (use_sks) {
    auto bga = bg_aux;
    par_for("xcts_bgaux", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const int kk = k - ks, jj = j - js, ii = i - is;
      if (cell_tag(m, k, j, i) != 0) {
        for (int q = 0; q < 18; ++q) { bga(m, q, kk, jj, ii) = 0.0; }
        return;
      }
      const Real x = sz(m).x1min + (ii + 0.5) * sz(m).dx1;
      const Real y = sz(m).x2min + (jj + 0.5) * sz(m).dx2;
      const Real z = sz(m).x3min + (kk + 0.5) * sz(m).dx3;
      nrpic_sks::SksBgPoint bg0;
      nrpic_sks::SksEvalBackground(sks, x, y, z, bg0);
      Real dK[3], barR = 0.0, lap_alp = 0.0, divB0[3], Cmat[18], divC[9];
      Real su_d[3], divs_d = 0.0;
      nrpic_sks::SksEvalAuxDerivs(sks, x, y, z, om_frame, adot_frame, cm_frame,
                                  bg_vel_shift, -1, micro_h, dK, barR, lap_alp,
                                  divB0, Cmat, divC, su_d, divs_d);
      bga(m, 0, kk, jj, ii) = bg0.trK;
      bga(m, 1, kk, jj, ii) = dK[0];
      bga(m, 2, kk, jj, ii) = dK[1];
      bga(m, 3, kk, jj, ii) = dK[2];
      bga(m, 4, kk, jj, ii) = barR;
      bga(m, 5, kk, jj, ii) = lap_alp;
      bga(m, 6, kk, jj, ii) = divB0[0];
      bga(m, 7, kk, jj, ii) = divB0[1];
      bga(m, 8, kk, jj, ii) = divB0[2];
      for (int q = 0; q < 9; ++q) { bga(m, 9 + q, kk, jj, ii) = divC[q]; }
    });
    Kokkos::fence();
  }

  // Build compact list of tag == 1 immersed excision ghost cells on host & upload to GPU
  DvceArray1D<ExcBandCell> exc_list;
  int n_exc = 0;
  int n_bad_corners = 0;
  Real hor_cp_err_max = 0.0;
  if (use_sks) {
    auto tag_h = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), cell_tag);
    auto own_h = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), cell_own);
    auto szh   = pmy_pack->pmb->mb_size.h_view;

    auto all_corners_exterior = [&](const int hint_mb, const Real px, const Real py,
                                    const Real pz) -> bool {
      auto check_block = [&](const int m_chk, const Real pad, bool &matched) -> bool {
        const Real dx = szh(m_chk).dx1, dy = szh(m_chk).dx2, dz = szh(m_chk).dx3;
        const Real fx = (px - szh(m_chk).x1min) / dx - 0.5;
        const Real fy = (py - szh(m_chk).x2min) / dy - 0.5;
        const Real fz = (pz - szh(m_chk).x3min) / dz - 0.5;
        const Real i0f = std::floor(fx), j0f = std::floor(fy), k0f = std::floor(fz);
        const int i0 = is + static_cast<int>(i0f);
        const int j0 = js + static_cast<int>(j0f);
        const int k0 = ks + static_cast<int>(k0f);
        if (fx < -pad || fx > static_cast<Real>(nx1 - 1) + pad ||
            fy < -pad || fy > static_cast<Real>(nx2 - 1) + pad ||
            fz < -pad || fz > static_cast<Real>(nx3 - 1) + pad) {
          matched = false;
          return false;
        }
        if (i0 < 0 || i0 + 1 >= n1 || j0 < 0 || j0 + 1 >= n2 || k0 < 0 || k0 + 1 >= n3) {
          matched = false;
          return false;
        }
        matched = true;
        for (int dk = 0; dk < 2; ++dk) {
          for (int dj = 0; dj < 2; ++dj) {
            for (int di = 0; di < 2; ++di) {
              if (tag_h(m_chk, k0 + dk, j0 + dj, i0 + di) != 0) return false;
            }
          }
        }
        return true;
      };
      bool matched = false;
      const Real gpad = static_cast<Real>(ng - 1);
      const bool ok_hint = check_block(hint_mb, gpad, matched);
      if (matched) return ok_hint;
      for (int m_chk = 0; m_chk < nmb; ++m_chk) {
        if (px >= szh(m_chk).x1min && px <= szh(m_chk).x1max &&
            py >= szh(m_chk).x2min && py <= szh(m_chk).x2max &&
            pz >= szh(m_chk).x3min && pz <= szh(m_chk).x3max) {
          const bool ok_m = check_block(m_chk, 1.0, matched);
          if (matched) return ok_m;
        }
      }
      return false;
    };

    std::vector<ExcBandCell> h_exc;
    for (int m = 0; m < nmb; ++m) {
      for (int k = 0; k < n3; ++k) {
        for (int j = 0; j < n2; ++j) {
          for (int i = 0; i < n1; ++i) {
            if (tag_h(m, k, j, i) != 1) continue;
            const int ow = own_h(m, k, j, i);
            if (ow < 0 || ow >= sks.n) continue;
            ExcBandCell ec;
            ec.m = m; ec.k = k; ec.j = j; ec.i = i; ec.owner = ow;
            const nrpic_sks::SksBH &bh = sks.bh[ow];
            const Real xg = szh(m).x1min + (i - is + 0.5) * szh(m).dx1;
            const Real yg = szh(m).x2min + (j - js + 0.5) * szh(m).dx2;
            const Real zg = szh(m).x3min + (k - ks + 0.5) * szh(m).dx3;
            Real gr[3];
            (void)nrpic_sks::SksRadiusAndGrad(bh, xg, yg, zg, gr);
            const Real gnorm = std::sqrt(std::max(gr[0]*gr[0] + gr[1]*gr[1] + gr[2]*gr[2],
                                                  1.0e-30));
            const Real sdir[3] = {gr[0] / gnorm, gr[1] / gnorm, gr[2] / gnorm};
            ec.n_hat[0] = sdir[0];
            ec.n_hat[1] = sdir[1];
            ec.n_hat[2] = sdir[2];
            // Root-find r_KS(x_g + d * n_hat) == rexc
            Real d = 0.0;
            for (int it = 0; it < 6; ++it) {
              Real gr_it[3];
              const Real rk = nrpic_sks::SksRadiusAndGrad(
                  bh, xg + d * sdir[0], yg + d * sdir[1], zg + d * sdir[2], gr_it);
              const Real dr_dd = gr_it[0]*sdir[0] + gr_it[1]*sdir[1] + gr_it[2]*sdir[2];
              const Real step = (bh.rexc - rk) / std::max(dr_dd, 1.0e-12);
              d += step;
              if (std::fabs(step) < 1.0e-13 * bh.rexc) break;
            }
            ec.d_surf = std::max(d, 1.0e-12 * szh(m).dx1);
            ec.x_surf[0] = xg + ec.d_surf * sdir[0];
            ec.x_surf[1] = yg + ec.d_surf * sdir[1];
            ec.x_surf[2] = zg + ec.d_surf * sdir[2];

            nrpic_sks::SksBgPoint bgs;
            nrpic_sks::SksEvalBackground(sks, ec.x_surf[0], ec.x_surf[1], ec.x_surf[2], bgs);
            Real dK_d[3], r_d, lap_d, dB_d[3], C_d[18], dC_d[9];
            nrpic_sks::SksEvalAuxDerivs(sks, ec.x_surf[0], ec.x_surf[1], ec.x_surf[2],
                                        om_frame, adot_frame, cm_frame, bg_vel_shift,
                                        ow, micro_h, dK_d, r_d, lap_d, dB_d, C_d, dC_d,
                                        ec.s_up, ec.div_s);
            ec.s_norm = std::sqrt(std::max(ec.s_up[0]*ec.s_up[0] + ec.s_up[1]*ec.s_up[1] +
                                           ec.s_up[2]*ec.s_up[2], 1.0e-30));
            ec.s_hat[0] = ec.s_up[0] / ec.s_norm;
            ec.s_hat[1] = ec.s_up[1] / ec.s_norm;
            ec.s_hat[2] = ec.s_up[2] / ec.s_norm;

            // Choose outward sampling distances h1_n, h2_n (along n_hat) and h1_s, h2_s
            // (along s_hat) so all 8 trilinear corners lie strictly in tag == 0 cells.
            const Real dxm = szh(m).dx1;
            Real h1n = 1.85 * dxm;
            while (!all_corners_exterior(m, ec.x_surf[0] + h1n * ec.n_hat[0],
                                            ec.x_surf[1] + h1n * ec.n_hat[1],
                                            ec.x_surf[2] + h1n * ec.n_hat[2]) &&
                   h1n < 3.5 * dxm) {
              h1n += 0.15 * dxm;
            }
            Real h2n = h1n + 1.5 * dxm;
            while (!all_corners_exterior(m, ec.x_surf[0] + h2n * ec.n_hat[0],
                                            ec.x_surf[1] + h2n * ec.n_hat[1],
                                            ec.x_surf[2] + h2n * ec.n_hat[2]) &&
                   h2n < 6.0 * dxm) {
              h2n += 0.15 * dxm;
            }
            ec.h1_n = h1n;
            ec.h2_n = h2n;

            const Real cos_ns = std::max(ec.s_hat[0]*ec.n_hat[0] + ec.s_hat[1]*ec.n_hat[1] +
                                         ec.s_hat[2]*ec.n_hat[2], 0.35);
            Real h1s = 1.85 * dxm / cos_ns;
            while (!all_corners_exterior(m, ec.x_surf[0] + h1s * ec.s_hat[0],
                                            ec.x_surf[1] + h1s * ec.s_hat[1],
                                            ec.x_surf[2] + h1s * ec.s_hat[2]) &&
                   h1s < 4.5 * dxm / cos_ns) {
              h1s += 0.15 * dxm / cos_ns;
            }
            Real h2s = h1s + 1.5 * dxm / cos_ns;
            while (!all_corners_exterior(m, ec.x_surf[0] + h2s * ec.s_hat[0],
                                            ec.x_surf[1] + h2s * ec.s_hat[1],
                                            ec.x_surf[2] + h2s * ec.s_hat[2]) &&
                   h2s < 7.0 * dxm / cos_ns) {
              h2s += 0.15 * dxm / cos_ns;
            }
            ec.h1_s = h1s;
            ec.h2_s = h2s;
            if (!all_corners_exterior(m, ec.x_surf[0] + h1n * ec.n_hat[0],
                                         ec.x_surf[1] + h1n * ec.n_hat[1],
                                         ec.x_surf[2] + h1n * ec.n_hat[2]) ||
                !all_corners_exterior(m, ec.x_surf[0] + h2n * ec.n_hat[0],
                                         ec.x_surf[1] + h2n * ec.n_hat[1],
                                         ec.x_surf[2] + h2n * ec.n_hat[2]) ||
                !all_corners_exterior(m, ec.x_surf[0] + h1s * ec.s_hat[0],
                                         ec.x_surf[1] + h1s * ec.s_hat[1],
                                         ec.x_surf[2] + h1s * ec.s_hat[2]) ||
                !all_corners_exterior(m, ec.x_surf[0] + h2s * ec.s_hat[0],
                                         ec.x_surf[1] + h2s * ec.s_hat[1],
                                         ec.x_surf[2] + h2s * ec.s_hat[2])) {
              ++n_bad_corners;
            }

            ec.alp_surf = bgs.alp;
            for (int q = 0; q < 3; ++q) { ec.bet_surf[q] = bgs.bet[q]; }
            for (int q = 0; q < 6; ++q) { ec.gdd_surf[q] = bgs.gdd[q]; }
            ec.trK_surf = bgs.trK;

            // Exact special-relativistic Lorentz boost of horizon null-generator 3-velocity:
            //   rest frame k'^mu = (1, u_rest), u_rest = Omega_H x x_rest -> lab k^i / k^0
            const Real v2 = bh.vel[0]*bh.vel[0] + bh.vel[1]*bh.vel[1] + bh.vel[2]*bh.vel[2];
            const Real gam = 1.0 / std::sqrt(std::max(1.0 - v2, 1.0e-12));
            const Real gfac = (gam * gam) / (gam + 1.0);
            const Real dx_s[3] = {ec.x_surf[0] - bh.x[0],
                                  ec.x_surf[1] - bh.x[1],
                                  ec.x_surf[2] - bh.x[2]};
            const Real vdotd = bh.vel[0]*dx_s[0] + bh.vel[1]*dx_s[1] + bh.vel[2]*dx_s[2];
            const Real xb[3] = {dx_s[0] + gfac * vdotd * bh.vel[0],
                                dx_s[1] + gfac * vdotd * bh.vel[1],
                                dx_s[2] + gfac * vdotd * bh.vel[2]};
            const Real u_rest[3] = {bh.om_h[1]*xb[2] - bh.om_h[2]*xb[1],
                                    bh.om_h[2]*xb[0] - bh.om_h[0]*xb[2],
                                    bh.om_h[0]*xb[1] - bh.om_h[1]*xb[0]};
            const Real vdotu = bh.vel[0]*u_rest[0] + bh.vel[1]*u_rest[1] + bh.vel[2]*u_rest[2];
            const Real inv_k0 = 1.0 / (1.0 + vdotu);
            const Real igam = 1.0 / gam;
            const Real gf2 = gam / (gam + 1.0);
            for (int q = 0; q < 3; ++q) {
              ec.h_rot_vel[q] = (bh.vel[q] + igam * u_rest[q] + gf2 * vdotu * bh.vel[q]) * inv_k0;
            }

            // Self-test single-BH horizon Cook-Pfeiffer identity:
            //   beta_KS^i == alpha_KS * s^i - h_rot_vel^i
            Real err = 0.0;
            for (int q = 0; q < 3; ++q) {
              const Real rhs_q = ec.alp_surf * ec.s_up[q] - ec.h_rot_vel[q];
              err = std::max(err, std::fabs(ec.bet_surf[q] - rhs_q));
            }
            hor_cp_err_max = std::max(hor_cp_err_max, err);
            h_exc.push_back(ec);
          }
        }
      }
    }
    n_exc = static_cast<int>(h_exc.size());
    exc_list = DvceArray1D<ExcBandCell>("xcts_exclist", std::max(n_exc, 1));
    if (n_exc > 0) {
      auto eh = Kokkos::create_mirror_view(exc_list);
      for (int idx = 0; idx < n_exc; ++idx) { eh(idx) = h_exc[idx]; }
      Kokkos::deep_copy(exc_list, eh);
    }
  }
  DvceArray2D<Real> exc_vals("xcts_excvals", std::max(n_exc, 1), 5);

  // Optional level-boundary mask for xcts_residual == code on multilevel meshes
  DvceArray4D<Real> lbm;
  const bool use_lbm = (multilevel && use_code);
  if (use_lbm) {
    lbm = DvceArray4D<Real>("xcts_lbm", nmb, n3, n2, n1);
    auto lh = Kokkos::create_mirror_view(lbm);
    Kokkos::deep_copy(lh, 0.0);
    auto szh = pmy_pack->pmb->mb_size.h_view;
    auto &lev = pmy_pack->pmb->mb_lev;
    const int nn[3] = {nx1, nx2, nx3};
    for (int m = 0; m < nmb; ++m) {
      const Real lo[3] = {szh(m).x1min, szh(m).x2min, szh(m).x3min};
      const Real dd[3] = {szh(m).dx1, szh(m).dx2, szh(m).dx3};
      for (int o = 0; o < nmb; ++o) {
        if (lev.h_view(o) == lev.h_view(m)) continue;
        const Real lo2[3] = {szh(o).x1min, szh(o).x2min, szh(o).x3min};
        const Real hi2[3] = {szh(o).x1max, szh(o).x2max, szh(o).x3max};
        int il[3], iu[3];
        bool hit = true;
        for (int d = 0; d < 3 && hit; ++d) {
          const Real reach = (ng - 1 + 0.01) * dd[d];
          il[d] = 0; iu[d] = nn[d] - 1;
          while (il[d] <= iu[d] && lo[d] + (il[d] + 0.5)*dd[d] < lo2[d] - reach) { ++il[d]; }
          while (iu[d] >= il[d] && lo[d] + (iu[d] + 0.5)*dd[d] > hi2[d] + reach) { --iu[d]; }
          if (il[d] > iu[d]) hit = false;
        }
        if (!hit) continue;
        for (int k = il[2]; k <= iu[2]; ++k) {
          for (int j = il[1]; j <= iu[1]; ++j) {
            for (int i = il[0]; i <= iu[0]; ++i) { lh(m, ks + k, js + j, is + i) = 1.0; }
          }
        }
      }
    }
    Kokkos::deep_copy(lbm, lh);
  }

  // ---- Outer boundary & inter-block ghost exchange on 1 component of a 5D view
  auto exchange_scalar = [&](DvceArray5D<Real> &fld) {
    if (multilevel) { pm->pmr->RestrictCC(fld, ids_coarse, true); }
    (void)pbval_ids->InitRecv(1);
    (void)pbval_ids->PackAndSendCC(fld, ids_coarse);
    (void)pbval_ids->ClearSend();
    (void)pbval_ids->ClearRecv();
    (void)pbval_ids->RecvAndUnpackCC(fld, ids_coarse);
    if (multilevel) {
      if (!periodic) {
        auto cf = ids_coarse;
        const int cn1 = indcs.cnx1, cn2 = indcs.cnx2, cn3 = indcs.cnx3;
        Kokkos::parallel_for("xcts_robin_c", Kokkos::RangePolicy<DevExeSpace>(0, nmb),
        KOKKOS_LAMBDA(const int m) {
          bool face[6];
          bool any = false;
          for (int f = 0; f < 6; ++f) {
            face[f] = (mb_bcs(m, f) != BoundaryFlag::block) &&
                      (mb_bcs(m, f) != BoundaryFlag::periodic);
            any = any || face[f];
          }
          if (any) {
            MGRobinFill(cf, m, 1, ng, cn1, cn2, cn3, sz(m).x1min - xo, sz(m).x2min - yo,
                        sz(m).x3min - zo, 2.0*sz(m).dx1, 2.0*sz(m).dx2, 2.0*sz(m).dx3,
                        face, 0.0);
          }
        });
      }
      pbval_ids->ProlongateCC(fld, ids_coarse, true);
    }
  };

  auto fill_scalar_comp = [&](DvceArray5D<Real> &arr5, const int comp,
                              const bool apply_far, const int far_comp) {
    auto f1 = fld1;
    par_for("xcts_copy_in", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      f1(m, 0, k, j, i) = arr5(m, comp, k, j, i);
    });
    exchange_scalar(fld1);
    if (!periodic) {
      if (apply_far && use_far) {
        auto fa = far_u, tt = ftmp;
        par_for("xcts_far_sub", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          bool face[6];
          for (int f = 0; f < 6; ++f) {
            face[f] = (mb_bcs(m, f) != BoundaryFlag::block) &&
                      (mb_bcs(m, f) != BoundaryFlag::periodic);
          }
          const bool zone = (face[0] && i < 2*ng) || (face[1] && i >= n1 - 2*ng) ||
                            (face[2] && j < 2*ng) || (face[3] && j >= n2 - 2*ng) ||
                            (face[4] && k < 2*ng) || (face[5] && k >= n3 - 2*ng);
          if (zone) { tt(m, 0, k, j, i) = f1(m, 0, k, j, i) - fa(m, far_comp, k, j, i); }
        });
        Kokkos::parallel_for("xcts_far_rob", Kokkos::RangePolicy<DevExeSpace>(0, nmb),
        KOKKOS_LAMBDA(const int m) {
          bool face[6];
          bool any = false;
          for (int f = 0; f < 6; ++f) {
            face[f] = (mb_bcs(m, f) != BoundaryFlag::block) &&
                      (mb_bcs(m, f) != BoundaryFlag::periodic);
            any = any || face[f];
          }
          if (any) {
            MGRobinFill(tt, m, 1, ng, nx1, nx2, nx3, sz(m).x1min - xo, sz(m).x2min - yo,
                        sz(m).x3min - zo, sz(m).dx1, sz(m).dx2, sz(m).dx3, face, 0.0);
          }
        });
        par_for("xcts_far_add", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          bool face[6];
          for (int f = 0; f < 6; ++f) {
            face[f] = (mb_bcs(m, f) != BoundaryFlag::block) &&
                      (mb_bcs(m, f) != BoundaryFlag::periodic);
          }
          const bool ghost = (face[0] && i < ng) || (face[1] && i >= n1 - ng) ||
                             (face[2] && j < ng) || (face[3] && j >= n2 - ng) ||
                             (face[4] && k < ng) || (face[5] && k >= n3 - ng);
          if (ghost) { f1(m, 0, k, j, i) = tt(m, 0, k, j, i) + fa(m, far_comp, k, j, i); }
        });
      } else {
        Kokkos::parallel_for("xcts_plain_rob", Kokkos::RangePolicy<DevExeSpace>(0, nmb),
        KOKKOS_LAMBDA(const int m) {
          bool face[6];
          bool any = false;
          for (int f = 0; f < 6; ++f) {
            face[f] = (mb_bcs(m, f) != BoundaryFlag::block) &&
                      (mb_bcs(m, f) != BoundaryFlag::periodic);
            any = any || face[f];
          }
          if (any) {
            MGRobinFill(f1, m, 1, ng, nx1, nx2, nx3, sz(m).x1min - xo, sz(m).x2min - yo,
                        sz(m).x3min - zo, sz(m).dx1, sz(m).dx2, sz(m).dx3, face, 0.0);
          }
        });
      }
    }
    par_for("xcts_copy_out", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      arr5(m, comp, k, j, i) = f1(m, 0, k, j, i);
    });
  };

  // ---- Immersed Cook-Pfeiffer / KS-Dirichlet excision ghost fill for U[0..4]
  // Two-phase (compute all exc_vals from unmodified exterior U, then scatter to tag == 1)
  // so GPU threads never read cells being concurrently overwritten!
  const int ah_bc_mode = xcts.ah_bc;
  auto fill_excision_ghosts = [&](DvceArray5D<Real> &U) {
    if (!use_sks || n_exc <= 0) return;
    auto el = exc_list;
    auto ev = exc_vals;
    const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    Kokkos::parallel_for("xcts_exc_comp", Kokkos::RangePolicy<DevExeSpace>(0, n_exc),
    KOKKOS_LAMBDA(const int q) {
      const ExcBandCell ec = el(q);
      const Real d = ec.d_surf;
      const Real xn1[3] = {ec.x_surf[0] + ec.h1_n * ec.n_hat[0],
                           ec.x_surf[1] + ec.h1_n * ec.n_hat[1],
                           ec.x_surf[2] + ec.h1_n * ec.n_hat[2]};
      const Real xn2[3] = {ec.x_surf[0] + ec.h2_n * ec.n_hat[0],
                           ec.x_surf[1] + ec.h2_n * ec.n_hat[1],
                           ec.x_surf[2] + ec.h2_n * ec.n_hat[2]};
      Real Un1[5], Un2[5];
      for (int c = 0; c < 5; ++c) {
        Un1[c] = SampleViewGlobal(U, c, sz, nmb, ec.m, is, js, ks, nx1, nx2, nx3, ng,
                                  xn1[0], xn1[1], xn1[2]);
        Un2[c] = SampleViewGlobal(U, c, sz, nmb, ec.m, is, js, ks, nx1, nx2, nx3, ng,
                                  xn2[0], xn2[1], xn2[2]);
      }

      auto extrap_quad = [](const Real u0, const Real u1, const Real u2,
                            const Real h1, const Real h2, const Real dist) -> Real {
        const Real dh = h2 - h1;
        const Real l0 = ((h1 + dist) * (h2 + dist)) / (h1 * h2);
        const Real l1 = (-dist * (h2 + dist)) / (h1 * dh);
        const Real l2 = (dist * (h1 + dist)) / (h2 * dh);
        return l0 * u0 + l1 * u1 + l2 * u2;
      };

      if (ah_bc_mode == 1) {
        // Homogeneous Dirichlet delta_U = 0 on r = r_exc, collinear along n_hat
        for (int c = 0; c < 5; ++c) {
          ev(q, c) = extrap_quad(0.0, Un1[c], Un2[c], ec.h1_n, ec.h2_n, d);
        }
        return;
      }

      // Cook-Pfeiffer BC: sample along conformal normal s_hat at guaranteed exterior points
      const Real xs1[3] = {ec.x_surf[0] + ec.h1_s * ec.s_hat[0],
                           ec.x_surf[1] + ec.h1_s * ec.s_hat[1],
                           ec.x_surf[2] + ec.h1_s * ec.s_hat[2]};
      const Real xs2[3] = {ec.x_surf[0] + ec.h2_s * ec.s_hat[0],
                           ec.x_surf[1] + ec.h2_s * ec.s_hat[1],
                           ec.x_surf[2] + ec.h2_s * ec.s_hat[2]};
      Real Us1[5], Us2[5], U_ext0[5], dU_ds[5];
      const Real dh_s = ec.h2_s - ec.h1_s;
      for (int c = 0; c < 5; ++c) {
        Us1[c] = SampleViewGlobal(U, c, sz, nmb, ec.m, is, js, ks, nx1, nx2, nx3, ng,
                                  xs1[0], xs1[1], xs1[2]);
        Us2[c] = SampleViewGlobal(U, c, sz, nmb, ec.m, is, js, ks, nx1, nx2, nx3, ng,
                                  xs2[0], xs2[1], xs2[2]);
        U_ext0[c] = (ec.h2_s * Us1[c] - ec.h1_s * Us2[c]) / dh_s;
        dU_ds[c]  = (Us2[c] - Us1[c]) / dh_s;
      }
      const Real psi_s = fmax(1.0 + U_ext0[0], 0.1);
      const Real Phi_s = fmax(ec.alp_surf + U_ext0[1], 0.05);

      nrpic_sks::SksBgPoint bgs;
      nrpic_sks::SksEvalBackground(sks, ec.x_surf[0], ec.x_surf[1], ec.x_surf[2], bgs);
      const Real dxs[3] = {ec.x_surf[0] - cm_frame[0],
                           ec.x_surf[1] - cm_frame[1],
                           ec.x_surf[2] - cm_frame[2]};
      const Real bet_cor[3] = {
        bgs.bet[0] + bg_vel_shift[0] + U_ext0[2] + (om_frame[1]*dxs[2] - om_frame[2]*dxs[1]) + adot_frame*dxs[0],
        bgs.bet[1] + bg_vel_shift[1] + U_ext0[3] + (om_frame[2]*dxs[0] - om_frame[0]*dxs[2]) + adot_frame*dxs[1],
        bgs.bet[2] + bg_vel_shift[2] + U_ext0[4] + (om_frame[0]*dxs[1] - om_frame[1]*dxs[0]) + adot_frame*dxs[2]
      };
      Real s_cov[3] = {0.0, 0.0, 0.0};
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) { s_cov[a] += bgs.gdd[ix[a][b]] * ec.s_up[b]; }
      }
      const Real s_cov_dot_hat = s_cov[0]*ec.s_hat[0] + s_cov[1]*ec.s_hat[1] + s_cov[2]*ec.s_hat[2];
      const Real db_tot[3][3] = {
        {bgs.dbet[0][0] + adot_frame + dU_ds[2]*s_cov[0]/fmax(s_cov_dot_hat, 1e-12),
         bgs.dbet[0][1] + om_frame[2] + dU_ds[3]*s_cov[0]/fmax(s_cov_dot_hat, 1e-12),
         bgs.dbet[0][2] - om_frame[1] + dU_ds[4]*s_cov[0]/fmax(s_cov_dot_hat, 1e-12)},
        {bgs.dbet[1][0] - om_frame[2] + dU_ds[2]*s_cov[1]/fmax(s_cov_dot_hat, 1e-12),
         bgs.dbet[1][1] + adot_frame + dU_ds[3]*s_cov[1]/fmax(s_cov_dot_hat, 1e-12),
         bgs.dbet[1][2] + om_frame[0] + dU_ds[4]*s_cov[1]/fmax(s_cov_dot_hat, 1e-12)},
        {bgs.dbet[2][0] + om_frame[1] + dU_ds[2]*s_cov[2]/fmax(s_cov_dot_hat, 1e-12),
         bgs.dbet[2][1] - om_frame[0] + dU_ds[3]*s_cov[2]/fmax(s_cov_dot_hat, 1e-12),
         bgs.dbet[2][2] + adot_frame + dU_ds[4]*s_cov[2]/fmax(s_cov_dot_hat, 1e-12)}
      };
      Real Db[3][3];
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          Real s = db_tot[a][b];
          for (int l = 0; l < 3; ++l) { s += bgs.Gam[b][ix[a][l]] * bet_cor[l]; }
          Db[a][b] = s;
        }
      }
      const Real div_b = Db[0][0] + Db[1][1] + Db[2][2];
      Real ss_Db = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) { ss_Db += ec.s_up[a] * s_cov[b] * Db[a][b]; }
      }
      const Real mu_s = (psi_s*psi_s*psi_s*psi_s*psi_s*psi_s*psi_s) / (2.0 * Phi_s);
      const Real Abar_ss = mu_s * (2.0 * ss_Db - (2.0 / 3.0) * div_b);

      // 2nd-order non-uniform Robin BC along s_hat:
      //   s^i d_i dpsi + 0.25 * div_s * dpsi = -0.25*div_s - 0.25*psi^-3*Abar_ss + (1/6)*psi^3*K
      const Real c0 = 0.25 * ec.div_s;
      const Real gR = -0.25 * ec.div_s - 0.25 * Abar_ss / (psi_s * psi_s * psi_s)
                      + (1.0 / 6.0) * (psi_s * psi_s * psi_s) * bgs.trK;
      const Real al1 = ec.h2_s / (ec.h1_s * dh_s);
      const Real al2 = ec.h1_s / (ec.h2_s * dh_s);
      const Real al0 = al1 - al2;
      const Real dpsi0 = (gR - ec.s_norm * (al1 * Us1[0] - al2 * Us2[0])) /
                         (c0 - ec.s_norm * al0);
      const Real dPhi0 = ec.alp_surf * dpsi0;

      const Real psi_new = fmax(1.0 + dpsi0, 0.1);
      const Real Phi_new = fmax(ec.alp_surf + dPhi0, 0.05);
      const Real lapse_fac = Phi_new / (psi_new * psi_new * psi_new);

      // Collinear quadratic extrapolation along n_hat to x_g = x_surf - d * n_hat
      ev(q, 0) = extrap_quad(dpsi0, Un1[0], Un2[0], ec.h1_n, ec.h2_n, d);
      ev(q, 1) = extrap_quad(dPhi0, Un1[1], Un2[1], ec.h1_n, ec.h2_n, d);
      for (int comp_b = 0; comp_b < 3; ++comp_b) {
        const Real gD = lapse_fac * ec.s_up[comp_b] - ec.h_rot_vel[comp_b] - ec.bet_surf[comp_b];
        const int c = 2 + comp_b;
        ev(q, c) = extrap_quad(gD, Un1[c], Un2[c], ec.h1_n, ec.h2_n, d);
      }
    });
    Kokkos::parallel_for("xcts_exc_scatter", Kokkos::RangePolicy<DevExeSpace>(0, n_exc),
    KOKKOS_LAMBDA(const int q) {
      const ExcBandCell ec = el(q);
      for (int c = 0; c < 5; ++c) {
        U(ec.m, c, ec.k, ec.j, ec.i) = ev(q, c);
      }
    });
  };

  auto fill_all_U = [&](DvceArray5D<Real> &U, const bool apply_far) {
    for (int c = 0; c < 5; ++c) {
      fill_scalar_comp(U, c, apply_far, c);
    }
    fill_excision_ghosts(U);
  };

  // ---- Update multipole far-field expansion for U[0..4] from effective compact RHS
  //   c = 0, 1: lap U_c = lap(U_c) - F_c  -> IdFarEval
  //   c = 2..4: lap U_a + (1/3) d_a(div U) = s_a = [lap(U_a)+(1/3)d_a(div U)] - (2Phi/psi^7) F_{2+a}
  //             -> IdFarVector (exact Bowen-York far-field dipole/quadrupole cancellation!)
  auto update_far_fields = [&](const DvceArray5D<Real> &U, const DvceArray5D<Real> &F) {
    if (!use_far) return;
    IdFarSum mom_s[5], mom_u;
    for (int c = 0; c < 2; ++c) {
      const int cc = c;
      IdFarSum sum;
      Kokkos::parallel_reduce("xcts_moms_s",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
          {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, IdFarSum &ls) {
        if (cell_tag(m, k, j, i) != 0) return;
        const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1 - xo;
        const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2 - yo;
        const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3 - zo;
        if (x*x + y*y + z*z < rfar2) {
          const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
          const Real idx[3] = {1.0 / sz(m).dx1, 1.0 / sz(m).dx2, 1.0 / sz(m).dx3};
          const Real lap = fd6
              ? (XctsDxx<6>(0, idx, U, m, cc, k, j, i) +
                 XctsDxx<6>(1, idx, U, m, cc, k, j, i) +
                 XctsDxx<6>(2, idx, U, m, cc, k, j, i))
              : (XctsDxx<4>(0, idx, U, m, cc, k, j, i) +
                 XctsDxx<4>(1, idx, U, m, cc, k, j, i) +
                 XctsDxx<4>(2, idx, U, m, cc, k, j, i));
          const Real q = lap - F(m, cc, k, j, i);
          IdFarAccumulate(ls.the_array, q * vol, x, y, z, kIdFarLmax);
        }
      }, Kokkos::Sum<IdFarSum>(sum));
      mom_s[c] = sum;
    }
    for (int a = 0; a < 3; ++a) {
      const int aa = a;
      IdFarSum sum;
      Kokkos::parallel_reduce("xcts_moms_v",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
          {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, IdFarSum &ls) {
        if (cell_tag(m, k, j, i) != 0) return;
        const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1;
        const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2;
        const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3;
        const Real rx = x - xo, ry = y - yo, rz = z - zo;
        if (rx*rx + ry*ry + rz*rz < rfar2) {
          const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
          const Real idx[3] = {1.0 / sz(m).dx1, 1.0 / sz(m).dx2, 1.0 / sz(m).dx3};
          const Real lap = fd6
              ? (XctsDxx<6>(0, idx, U, m, 2+aa, k, j, i) +
                 XctsDxx<6>(1, idx, U, m, 2+aa, k, j, i) +
                 XctsDxx<6>(2, idx, U, m, 2+aa, k, j, i))
              : (XctsDxx<4>(0, idx, U, m, 2+aa, k, j, i) +
                 XctsDxx<4>(1, idx, U, m, 2+aa, k, j, i) +
                 XctsDxx<4>(2, idx, U, m, 2+aa, k, j, i));
          Real grad_div = fd6 ? XctsDxx<6>(aa, idx, U, m, 2+aa, k, j, i)
                              : XctsDxx<4>(aa, idx, U, m, 2+aa, k, j, i);
          for (int b = 0; b < 3; ++b) {
            if (b != aa) {
              grad_div += fd6 ? XctsDxy<6>(aa, b, idx, U, m, 2+b, k, j, i)
                              : XctsDxy<4>(aa, b, idx, U, m, 2+b, k, j, i);
            }
          }
          Real alp_bg = 1.0;
          if (use_sks) {
            nrpic_sks::SksBgPoint bg;
            nrpic_sks::SksEvalBackground(sks, x, y, z, bg);
            alp_bg = bg.alp;
          }
          const Real psi = fmax(1.0 + U(m, 0, k, j, i), 1.0e-4);
          const Real Phi = fmax(alp_bg + U(m, 1, k, j, i), 1.0e-4);
          const Real p7 = psi*psi*psi*psi*psi*psi*psi;
          const Real inv_mu = (2.0 * Phi) / p7;
          const Real s_a = (lap + (1.0 / 3.0) * grad_div) - inv_mu * F(m, 2 + aa, k, j, i);
          IdFarAccumulate(ls.the_array, s_a * vol, rx, ry, rz, kIdFarLmax);
        }
      }, Kokkos::Sum<IdFarSum>(sum));
      mom_s[2 + a] = sum;
    }
    {
      IdFarSum sum_u;
      Kokkos::parallel_reduce("xcts_moms_u",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
          {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, IdFarSum &ls) {
        if (cell_tag(m, k, j, i) != 0) return;
        const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1;
        const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2;
        const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3;
        const Real rx = x - xo, ry = y - yo, rz = z - zo;
        if (rx*rx + ry*ry + rz*rz < rfar2) {
          const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
          const Real idx[3] = {1.0 / sz(m).dx1, 1.0 / sz(m).dx2, 1.0 / sz(m).dx3};
          Real alp_bg = 1.0;
          if (use_sks) {
            nrpic_sks::SksBgPoint bg;
            nrpic_sks::SksEvalBackground(sks, x, y, z, bg);
            alp_bg = bg.alp;
          }
          const Real psi = fmax(1.0 + U(m, 0, k, j, i), 1.0e-4);
          const Real Phi = fmax(alp_bg + U(m, 1, k, j, i), 1.0e-4);
          const Real p7 = psi*psi*psi*psi*psi*psi*psi;
          const Real inv_mu = (2.0 * Phi) / p7;
          const Real rvec[3] = {rx, ry, rz};
          Real x_dot_s = 0.0;
          for (int aa = 0; aa < 3; ++aa) {
            const Real lap = fd6
                ? (XctsDxx<6>(0, idx, U, m, 2+aa, k, j, i) +
                   XctsDxx<6>(1, idx, U, m, 2+aa, k, j, i) +
                   XctsDxx<6>(2, idx, U, m, 2+aa, k, j, i))
                : (XctsDxx<4>(0, idx, U, m, 2+aa, k, j, i) +
                   XctsDxx<4>(1, idx, U, m, 2+aa, k, j, i) +
                   XctsDxx<4>(2, idx, U, m, 2+aa, k, j, i));
            Real grad_div = fd6 ? XctsDxx<6>(aa, idx, U, m, 2+aa, k, j, i)
                                : XctsDxx<4>(aa, idx, U, m, 2+aa, k, j, i);
            for (int b = 0; b < 3; ++b) {
              if (b != aa) {
                grad_div += fd6 ? XctsDxy<6>(aa, b, idx, U, m, 2+b, k, j, i)
                                : XctsDxy<4>(aa, b, idx, U, m, 2+b, k, j, i);
              }
            }
            const Real s_a = (lap + (1.0 / 3.0) * grad_div) - inv_mu * F(m, 2 + aa, k, j, i);
            x_dot_s += rvec[aa] * s_a;
          }
          IdFarAccumulate(ls.the_array, -x_dot_s * vol, rx, ry, rz, kIdFarLmax);
        }
      }, Kokkos::Sum<IdFarSum>(sum_u));
      mom_u = sum_u;
    }

    IdFarSum coeff[5], cu;
    for (int c = 0; c < 5; ++c) {
      IdFarCoefficients(mom_s[c].the_array, far_lmax, coeff[c].the_array);
    }
    IdFarCoefficients(mom_u.the_array, far_lmax, cu.the_array);

    auto fa = far_u;
    par_for("xcts_far_eval", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      bool face[6];
      for (int f = 0; f < 6; ++f) {
        face[f] = (mb_bcs(m, f) != BoundaryFlag::block) &&
                  (mb_bcs(m, f) != BoundaryFlag::periodic);
      }
      const bool zone = (face[0] && i < 2*ng) || (face[1] && i >= n1 - 2*ng) ||
                        (face[2] && j < 2*ng) || (face[3] && j >= n2 - 2*ng) ||
                        (face[4] && k < 2*ng) || (face[5] && k >= n3 - 2*ng);
      if (!zone) return;
      const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1 - xo;
      const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2 - yo;
      const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3 - zo;
      for (int c = 0; c < 2; ++c) {
        Real phi, grad[3];
        IdFarEval(coeff[c].the_array, far_lmax, x, y, z, phi, grad);
        fa(m, c, k, j, i) = phi;
      }
      Real cv[3][kIdFarN], w[3];
      for (int a = 0; a < 3; ++a) {
        for (int q = 0; q < kIdFarN; ++q) { cv[a][q] = coeff[2 + a].the_array[q]; }
      }
      IdFarVector(cv, cu.the_array, far_lmax, x, y, z, w);
      for (int a = 0; a < 3; ++a) { fa(m, 2 + a, k, j, i) = w[a]; }
    });
  };

  // ---- Write ADM fields (adm.g_dd, adm.psi4, adm.vK_dd, adm.alpha, adm.beta_u) from U
  // Note: adm.beta_u receives INERTIAL shift beta_bg^i + U[2..4] so NrpicDepositSources
  // deposits matter accurately in the lab frame!
  auto write_adm_from_U = [&](const DvceArray5D<Real> &U, const bool exterior_only,
                              const bool outer_ghosts_only = false) {
    const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    par_for("xcts_set_adm", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (outer_ghosts_only) {
        const bool pghost =
            (i < is && mb_bcs(m, 0) != BoundaryFlag::block &&
             mb_bcs(m, 0) != BoundaryFlag::periodic) ||
            (i > ie && mb_bcs(m, 1) != BoundaryFlag::block &&
             mb_bcs(m, 1) != BoundaryFlag::periodic) ||
            (j < js && mb_bcs(m, 2) != BoundaryFlag::block &&
             mb_bcs(m, 2) != BoundaryFlag::periodic) ||
            (j > je && mb_bcs(m, 3) != BoundaryFlag::block &&
             mb_bcs(m, 3) != BoundaryFlag::periodic) ||
            (k < ks && mb_bcs(m, 4) != BoundaryFlag::block &&
             mb_bcs(m, 4) != BoundaryFlag::periodic) ||
            (k > ke && mb_bcs(m, 5) != BoundaryFlag::block &&
             mb_bcs(m, 5) != BoundaryFlag::periodic);
        if (!pghost) return;
      }
      if (exterior_only && cell_tag(m, k, j, i) > 1) return;
      const Real psi = fmax(1.0 + U(m, 0, k, j, i), 1.0e-4);
      const Real p2  = psi * psi;
      const Real p4  = p2 * p2;
      const Real p7  = p4 * p2 * psi;

      nrpic_sks::SksBgPoint bg;
      if (use_sks) {
        const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1;
        const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2;
        const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3;
        nrpic_sks::SksEvalBackground(sks, x, y, z, bg);
      } else {
        for (int q = 0; q < 6; ++q) {
          bg.gdd[q] = (q == 0 || q == 3 || q == 5) ? 1.0 : 0.0;
          bg.guu[q] = bg.gdd[q];
        }
        bg.detg = 1.0;
        for (int a = 0; a < 3; ++a) {
          bg.bet[a] = 0.0;
          for (int q = 0; q < 6; ++q) { bg.Gam[a][q] = 0.0; }
          for (int b = 0; b < 3; ++b) { bg.dbet[a][b] = 0.0; }
        }
        bg.trK = 0.0; bg.alp = 1.0;
      }

      const Real Phi = fmax(bg.alp + U(m, 1, k, j, i), 1.0e-4);
      const Real alp = Phi / psi;
      adm.alpha(m, k, j, i) = alp;
      for (int a = 0; a < 3; ++a) {
        adm.beta_u(m, a, k, j, i) = bg.bet[a] + U(m, 2 + a, k, j, i);
      }
      adm.psi4(m, k, j, i) = p4 * cbrt(bg.detg);
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = p4 * bg.gdd[ix[a][b]];
        }
      }

      // Compute Abar_{ij} on cells with sufficient stencil support (at least 1 cell inside)
      // At outermost ghost layer, clamp indices for first-order gradient fallback
      const int ic = (i < ng) ? ng : ((i >= n1 - ng) ? n1 - ng - 1 : i);
      const int jc = (j < ng) ? ng : ((j >= n2 - ng) ? n2 - ng - 1 : j);
      const int kc = (k < ng) ? ng : ((k >= n3 - ng) ? n3 - ng - 1 : k);
      Real idx[3] = {1.0 / sz(m).dx1, 1.0 / sz(m).dx2, 1.0 / sz(m).dx3};
      Real du[3][3];
      for (int dir = 0; dir < 3; ++dir) {
        for (int comp_b = 0; comp_b < 3; ++comp_b) {
          du[dir][comp_b] = fd6 ? XctsDx<6>(dir, idx, U, m, 2 + comp_b, kc, jc, ic)
                                : XctsDx<4>(dir, idx, U, m, 2 + comp_b, kc, jc, ic);
        }
      }

      const Real px = sz(m).x1min + (i - is + 0.5) * sz(m).dx1 - cm_frame[0];
      const Real py = sz(m).x2min + (j - js + 0.5) * sz(m).dx2 - cm_frame[1];
      const Real pz = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3 - cm_frame[2];
      const Real bcor[3] = {
        bg.bet[0] + bg_vel_shift[0] + U(m, 2, k, j, i) + (om_frame[1]*pz - om_frame[2]*py) + adot_frame*px,
        bg.bet[1] + bg_vel_shift[1] + U(m, 3, k, j, i) + (om_frame[2]*px - om_frame[0]*pz) + adot_frame*py,
        bg.bet[2] + bg_vel_shift[2] + U(m, 4, k, j, i) + (om_frame[0]*py - om_frame[1]*px) + adot_frame*pz
      };
      const Real db[3][3] = {
        {bg.dbet[0][0] + adot_frame + du[0][0], bg.dbet[0][1] + om_frame[2] + du[0][1], bg.dbet[0][2] - om_frame[1] + du[0][2]},
        {bg.dbet[1][0] - om_frame[2] + du[1][0], bg.dbet[1][1] + adot_frame + du[1][1], bg.dbet[1][2] + om_frame[0] + du[1][2]},
        {bg.dbet[2][0] + om_frame[1] + du[2][0], bg.dbet[2][1] - om_frame[0] + du[2][1], bg.dbet[2][2] + adot_frame + du[2][2]}
      };
      Real Db[3][3];
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          Real s = db[a][b];
          for (int l = 0; l < 3; ++l) { s += bg.Gam[b][ix[a][l]] * bcor[l]; }
          Db[a][b] = s;
        }
      }
      const Real div_b = Db[0][0] + Db[1][1] + Db[2][2];
      Real Buu[6];
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          Real v = -(2.0 / 3.0) * bg.guu[ix[a][b]] * div_b;
          for (int q = 0; q < 3; ++q) {
            v += bg.guu[ix[a][q]] * Db[q][b] + bg.guu[ix[b][q]] * Db[q][a];
          }
          Buu[ix[a][b]] = v;
        }
      }
      const Real mu = p7 / (2.0 * Phi);
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          Real Aij = 0.0;
          for (int p = 0; p < 3; ++p) {
            for (int q = 0; q < 3; ++q) {
              Aij += bg.gdd[ix[a][p]] * bg.gdd[ix[b][q]] * Buu[ix[p][q]];
            }
          }
          Aij *= mu;
          adm.vK_dd(m, a, b, k, j, i) = Aij / p2 + (1.0 / 3.0) * p4 * bg.gdd[ix[a][b]] * bg.trK;
        }
      }
    });
  };

  // ---- Evaluate 5 coupled XCTS residuals F(U) on exterior active cells (tag == 0)
  // Zero on tag != 0 cells. When update_matter is true, deposits live particles onto
  // current metric and caches densitized matter (sqrt(gamma) * E, S_i, gamma^{ij} S_{ij}).
  auto eval_residual = [&](DvceArray5D<Real> &U, DvceArray5D<Real> &F,
                           const bool apply_far, const bool update_matter,
                           const bool compute_norms, XctsNorms &nm,
                           const bool compute_con = true) {
    fill_all_U(U, apply_far);
    write_adm_from_U(U, false);

    if (update_matter) {
      if (!has_tmunu) {
        Kokkos::deep_copy(DevExeSpace(), mat_tilde, 0.0);
      } else {
        if (nropt.deposit) {
          NrpicFillMetric(met1);
          if (nropt.interp_bspline) { NrpicSharpenMetric(met1, met1s); }
          e_prev_valid = false;
          tm_prev_valid = false;
          NrpicDepositSources();
          if (nropt.deposit_adaptive) { NrpicDepositSources(); }
          NrpicFilterSources();
          NrpicAddLambda();
        } else {
          Kokkos::deep_copy(DevExeSpace(), tm, 0.0);
          if (lambda != 0.0) { NrpicAddLambda(); }
        }
        auto mt = mat_tilde;
        par_for("xcts_cache_mat", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          const int kk = k - ks, jj = j - js, ii = i - is;
          const Real gxx = adm.g_dd(m, 0, 0, k, j, i), gxy = adm.g_dd(m, 0, 1, k, j, i);
          const Real gxz = adm.g_dd(m, 0, 2, k, j, i), gyy = adm.g_dd(m, 1, 1, k, j, i);
          const Real gyz = adm.g_dd(m, 1, 2, k, j, i), gzz = adm.g_dd(m, 2, 2, k, j, i);
          const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
          const Real sg = (det > 0.0) ? sqrt(det) : 1.0;
          Real uxx, uxy, uxz, uyy, uyz, uzz;
          adm::SpatialInv(1.0 / fmax(det, 1.0e-30), gxx, gxy, gxz, gyy, gyz, gzz,
                          &uxx, &uxy, &uxz, &uyy, &uyz, &uzz);
          const Real S_tr = uxx * tm(m, Tmunu::I_Tmunu_Sxx, k, j, i) +
                            uyy * tm(m, Tmunu::I_Tmunu_Syy, k, j, i) +
                            uzz * tm(m, Tmunu::I_Tmunu_Szz, k, j, i) +
                            2.0 * (uxy * tm(m, Tmunu::I_Tmunu_Sxy, k, j, i) +
                                   uxz * tm(m, Tmunu::I_Tmunu_Sxz, k, j, i) +
                                   uyz * tm(m, Tmunu::I_Tmunu_Syz, k, j, i));
          mt(m, 0, kk, jj, ii) = sg * tm(m, Tmunu::I_Tmunu_E, k, j, i);
          mt(m, 1, kk, jj, ii) = sg * tm(m, Tmunu::I_Tmunu_Sx, k, j, i);
          mt(m, 2, kk, jj, ii) = sg * tm(m, Tmunu::I_Tmunu_Sy, k, j, i);
          mt(m, 3, kk, jj, ii) = sg * tm(m, Tmunu::I_Tmunu_Sz, k, j, i);
          mt(m, 4, kk, jj, ii) = sg * S_tr;
        });
      }
    }

    const bool need_z4c_con = (compute_norms && compute_con) || use_code;
    if (need_z4c_con) {
      switch (ng) {
        case 2: pz4c->ADMToZ4c<2>(pmy_pack, nullptr); break;
        case 3: pz4c->ADMToZ4c<3>(pmy_pack, nullptr); break;
        case 4: pz4c->ADMToZ4c<4>(pmy_pack, nullptr); break;
      }
      if (multilevel) { (void)pz4c->RestrictU(nw_driver, 0); }
      (void)pz4c->InitRecv(nw_driver, -1);
      (void)pz4c->SendU(nw_driver, 0);
      (void)pz4c->ClearSend(nw_driver, -1);
      (void)pz4c->ClearRecv(nw_driver, -1);
      (void)pz4c->RecvU(nw_driver, 0);
      if (multilevel) { (void)pz4c->Prolongate(nw_driver, 0); }
      pz4c->Z4cToADM(pmy_pack);
      if (!periodic) { write_adm_from_U(U, false, true); }
      switch (ng) {
        case 2: pz4c->ADMConstraints<2>(pmy_pack); break;
        case 3: pz4c->ADMConstraints<3>(pmy_pack); break;
        case 4: pz4c->ADMConstraints<4>(pmy_pack); break;
      }
    }

    Kokkos::deep_copy(F, 0.0);
    auto bga = bg_aux;
    auto mt  = mat_tilde;
    auto lb  = lbm;
    const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};

    par_for("xcts_eval_res", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (cell_tag(m, k, j, i) != 0) return;
      const int kk = k - ks, jj = j - js, ii = i - is;
      const Real idx[3] = {1.0 / sz(m).dx1, 1.0 / sz(m).dx2, 1.0 / sz(m).dx3};

      // Load or evaluate conformal background
      nrpic_sks::SksBgPoint bg;
      Real trK = 0.0, dK[3] = {0.0, 0.0, 0.0}, barR = 0.0, lap_alp = 0.0;
      Real divB0[3] = {0.0, 0.0, 0.0}, divC[9];
      for (int q = 0; q < 9; ++q) { divC[q] = 0.0; }
      if (use_sks) {
        const Real x = sz(m).x1min + (ii + 0.5) * sz(m).dx1;
        const Real y = sz(m).x2min + (jj + 0.5) * sz(m).dx2;
        const Real z = sz(m).x3min + (kk + 0.5) * sz(m).dx3;
        nrpic_sks::SksEvalBackground(sks, x, y, z, bg);
        trK     = bga(m, 0, kk, jj, ii);
        dK[0]   = bga(m, 1, kk, jj, ii);
        dK[1]   = bga(m, 2, kk, jj, ii);
        dK[2]   = bga(m, 3, kk, jj, ii);
        barR    = bga(m, 4, kk, jj, ii);
        lap_alp = bga(m, 5, kk, jj, ii);
        divB0[0]= bga(m, 6, kk, jj, ii);
        divB0[1]= bga(m, 7, kk, jj, ii);
        divB0[2]= bga(m, 8, kk, jj, ii);
        for (int q = 0; q < 9; ++q) { divC[q] = bga(m, 9 + q, kk, jj, ii); }
      } else {
        for (int q = 0; q < 6; ++q) {
          bg.gdd[q] = (q == 0 || q == 3 || q == 5) ? 1.0 : 0.0;
          bg.guu[q] = bg.gdd[q];
        }
        bg.detg = 1.0; bg.alp = 1.0;
        for (int a = 0; a < 3; ++a) {
          bg.dalp[a] = 0.0; bg.bet[a] = 0.0;
          for (int b = 0; b < 3; ++b) { bg.dbet[a][b] = 0.0; }
          for (int q = 0; q < 6; ++q) { bg.dgdd[a][q] = 0.0; bg.Gam[a][q] = 0.0; }
        }
      }

      const Real dpsi = U(m, 0, k, j, i);
      const Real dPhi = U(m, 1, k, j, i);
      const Real psi  = fmax(1.0 + dpsi, 1.0e-4);
      const Real Phi  = fmax(bg.alp + dPhi, 1.0e-4);
      const Real p2 = psi * psi, p4 = p2 * p2, p5 = p4 * psi, p6 = p4 * p2, p7 = p6 * psi;
      const Real p8 = p4 * p4;
      const Real sbg = sqrt(fmax(bg.detg, 1.0e-30));

      // Matter density & momentum density reconstructed from densitized mt at current psi
      const Real E_m = mt(m, 0, kk, jj, ii) / (p6 * sbg);
      const Real S_d[3] = {mt(m, 1, kk, jj, ii) / (p6 * sbg),
                           mt(m, 2, kk, jj, ii) / (p6 * sbg),
                           mt(m, 3, kk, jj, ii) / (p6 * sbg)};
      const Real S_m = mt(m, 4, kk, jj, ii) / (p6 * sbg);

      // 1st and 2nd derivatives of U[0..4]
      Real d1[5][3], d2_diag[5][3], d2_mix[5][3]; // d2_mix: (xy, xz, yz)
      for (int c = 0; c < 5; ++c) {
        for (int dir = 0; dir < 3; ++dir) {
          d1[c][dir]      = fd6 ? XctsDx<6>(dir, idx, U, m, c, k, j, i)
                                : XctsDx<4>(dir, idx, U, m, c, k, j, i);
          d2_diag[c][dir] = fd6 ? XctsDxx<6>(dir, idx, U, m, c, k, j, i)
                                : XctsDxx<4>(dir, idx, U, m, c, k, j, i);
        }
        // Mixed derivatives needed for conformal Laplacian when metric != delta and for div(Lu)
        if (c >= 2 || use_sks) {
          d2_mix[c][0] = fd6 ? XctsDxy<6>(0, 1, idx, U, m, c, k, j, i)
                             : XctsDxy<4>(0, 1, idx, U, m, c, k, j, i);
          d2_mix[c][1] = fd6 ? XctsDxy<6>(0, 2, idx, U, m, c, k, j, i)
                             : XctsDxy<4>(0, 2, idx, U, m, c, k, j, i);
          d2_mix[c][2] = fd6 ? XctsDxy<6>(1, 2, idx, U, m, c, k, j, i)
                             : XctsDxy<4>(1, 2, idx, U, m, c, k, j, i);
        } else {
          d2_mix[c][0] = d2_mix[c][1] = d2_mix[c][2] = 0.0;
        }
      }

      // Conformal Laplacian bar_D^2 U_c = bar_g^{ab} (d_a d_b U_c - bar_Gam^d_{ab} d_d U_c)
      auto conf_lap = [&](const int c) -> Real {
        Real hess[3][3] = {
          {d2_diag[c][0], d2_mix[c][0], d2_mix[c][1]},
          {d2_mix[c][0],  d2_diag[c][1], d2_mix[c][2]},
          {d2_mix[c][1],  d2_mix[c][2],  d2_diag[c][2]}
        };
        Real out = 0.0;
        for (int a = 0; a < 3; ++a) {
          for (int b = 0; b < 3; ++b) {
            Real val = hess[a][b];
            for (int d = 0; d < 3; ++d) {
              val -= bg.Gam[d][ix[a][b]] * d1[c][d];
            }
            out += bg.guu[ix[a][b]] * val;
          }
        }
        return out;
      };

      // Co-rotating shift and B^{ij} = (L beta_corot)^{ij} = B0^{ij} + Bu^{ij}
      const Real px = sz(m).x1min + (ii + 0.5) * sz(m).dx1 - cm_frame[0];
      const Real py = sz(m).x2min + (jj + 0.5) * sz(m).dx2 - cm_frame[1];
      const Real pz = sz(m).x3min + (kk + 0.5) * sz(m).dx3 - cm_frame[2];
      const Real u_sh[3] = {U(m, 2, k, j, i), U(m, 3, k, j, i), U(m, 4, k, j, i)};
      const Real bcor[3] = {
        bg.bet[0] + bg_vel_shift[0] + u_sh[0] + (om_frame[1]*pz - om_frame[2]*py) + adot_frame*px,
        bg.bet[1] + bg_vel_shift[1] + u_sh[1] + (om_frame[2]*px - om_frame[0]*pz) + adot_frame*py,
        bg.bet[2] + bg_vel_shift[2] + u_sh[2] + (om_frame[0]*py - om_frame[1]*px) + adot_frame*pz
      };
      const Real db0[3][3] = {
        {bg.dbet[0][0] + adot_frame, bg.dbet[0][1] + om_frame[2], bg.dbet[0][2] - om_frame[1]},
        {bg.dbet[1][0] - om_frame[2], bg.dbet[1][1] + adot_frame, bg.dbet[1][2] + om_frame[0]},
        {bg.dbet[2][0] + om_frame[1], bg.dbet[2][1] - om_frame[0], bg.dbet[2][2] + adot_frame}
      };
      const Real b0[3] = {bcor[0] - u_sh[0], bcor[1] - u_sh[1], bcor[2] - u_sh[2]};
      Real Db0[3][3], Lflat_u[6];
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          Real s = db0[a][b];
          for (int l = 0; l < 3; ++l) { s += bg.Gam[b][ix[a][l]] * b0[l]; }
          Db0[a][b] = s;
        }
      }
      const Real div_b0 = Db0[0][0] + Db0[1][1] + Db0[2][2];
      const Real div_u_flat = d1[2][0] + d1[3][1] + d1[4][2];
      Real tr_gam[3] = {0.0, 0.0, 0.0};
      for (int l = 0; l < 3; ++l) {
        for (int a = 0; a < 3; ++a) { tr_gam[l] += bg.Gam[a][ix[a][l]]; }
      }
      Real Btot[6];
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          const int ab = ix[a][b];
          Real v0 = -(2.0 / 3.0) * bg.guu[ab] * div_b0;
          Real lf = -(2.0 / 3.0) * bg.guu[ab] * div_u_flat;
          Real cu = 0.0;
          for (int q = 0; q < 3; ++q) {
            v0 += bg.guu[ix[a][q]] * Db0[q][b] + bg.guu[ix[b][q]] * Db0[q][a];
            lf += bg.guu[ix[a][q]] * d1[2 + b][q] + bg.guu[ix[b][q]] * d1[2 + a][q];
          }
          for (int l = 0; l < 3; ++l) {
            Real cv = -(2.0 / 3.0) * bg.guu[ab] * tr_gam[l];
            for (int q = 0; q < 3; ++q) {
              cv += bg.guu[ix[a][q]] * bg.Gam[b][ix[q][l]] +
                    bg.guu[ix[b][q]] * bg.Gam[a][ix[q][l]];
            }
            cu += cv * u_sh[l];
          }
          Lflat_u[ab] = lf;
          Btot[ab] = v0 + lf + cu;
        }
      }

      const Real mu = p7 / (2.0 * Phi);
      Real A2 = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          Real A_ab = 0.0;
          for (int p = 0; p < 3; ++p) {
            for (int q = 0; q < 3; ++q) {
              A_ab += bg.gdd[ix[a][p]] * bg.gdd[ix[b][q]] * Btot[ix[p][q]];
            }
          }
          A2 += mu * mu * A_ab * Btot[ix[a][b]];
        }
      }

      // 1) Hamiltonian equation F[0]
      const Real f_psi_st = conf_lap(0) - 0.125 * barR * psi - (1.0 / 12.0) * trK * trK * p5
                          + 0.125 * A2 / p7 + 2.0 * M_PI * p5 * E_m;
      F(m, 0, k, j, i) = use_code ? (-0.125 * p5 * con.H(m, k, j, i)) : f_psi_st;

      // 2) Lapse equation F[1]
      const Real b_dK = bcor[0]*dK[0] + bcor[1]*dK[1] + bcor[2]*dK[2];
      F(m, 1, k, j, i) = conf_lap(1) + lap_alp
                       - Phi * (0.125 * barR + (5.0 / 12.0) * p4 * trK * trK
                                + 0.875 * A2 / p8 + 2.0 * M_PI * p4 * (E_m + 2.0 * S_m))
                       - p5 * b_dK;

      // 3) Momentum equations F[2..4]
      // Compact second derivatives of u_sh:
      Real d2u[3][3][3]; // [comp][dir1][dir2]
      for (int c = 0; c < 3; ++c) {
        d2u[c][0][0] = d2_diag[2 + c][0];
        d2u[c][1][1] = d2_diag[2 + c][1];
        d2u[c][2][2] = d2_diag[2 + c][2];
        d2u[c][0][1] = d2u[c][1][0] = d2_mix[2 + c][0];
        d2u[c][0][2] = d2u[c][2][0] = d2_mix[2 + c][1];
        d2u[c][1][2] = d2u[c][2][1] = d2_mix[2 + c][2];
      }
      // d_j bar_g^{ab} = - bar_g^{ac} bar_g^{bd} dg_{cd,j}
      Real dguu[3][6];
      for (int jdir = 0; jdir < 3; ++jdir) {
        if (!use_sks) {
          for (int q = 0; q < 6; ++q) { dguu[jdir][q] = 0.0; }
        } else {
          for (int a = 0; a < 3; ++a) {
            for (int b = a; b < 3; ++b) {
              Real s = 0.0;
              for (int p = 0; p < 3; ++p) {
                for (int q = 0; q < 3; ++q) {
                  s -= bg.guu[ix[a][p]] * bg.guu[ix[b][q]] * bg.dgdd[jdir][ix[p][q]];
                }
              }
              dguu[jdir][ix[a][b]] = s;
            }
          }
        }
      }
      Real dmu[3];
      for (int jdir = 0; jdir < 3; ++jdir) {
        dmu[jdir] = mu * (7.0 * d1[0][jdir] / psi - (bg.dalp[jdir] + d1[1][jdir]) / Phi);
      }

      const bool nearb = use_lbm ? (lb(m, k, j, i) > 0.5) : false;
      for (int a = 0; a < 3; ++a) {
        // bar_D_j L_flat(u)^{aj}
        Real div_Lu = 0.0;
        for (int b = 0; b < 3; ++b) {
          for (int q = 0; q < 3; ++q) {
            div_Lu += bg.guu[ix[b][q]] * d2u[a][b][q]
                    + (1.0 / 3.0) * bg.guu[ix[a][b]] * d2u[q][b][q];
            div_Lu += dguu[b][ix[b][q]] * d1[2 + a][q]
                    + dguu[b][ix[a][q]] * d1[2 + b][q]
                    - (2.0 / 3.0) * dguu[b][ix[a][b]] * d1[2 + q][q];
          }
          for (int l = 0; l < 3; ++l) {
            div_Lu += bg.Gam[a][ix[b][l]] * Lflat_u[ix[l][b]]
                    + bg.Gam[b][ix[b][l]] * Lflat_u[ix[a][l]];
          }
        }
        // bar_D_j (C^{aj}_l u^l) = divC[a*3+l] * u^l + C^{aj}_l d_j u^l
        Real div_Cu = 0.0;
        for (int l = 0; l < 3; ++l) {
          div_Cu += divC[a * 3 + l] * u_sh[l];
          for (int jdir = 0; jdir < 3; ++jdir) {
            Real C_ajl = -(2.0 / 3.0) * bg.guu[ix[a][jdir]] * tr_gam[l];
            for (int q = 0; q < 3; ++q) {
              C_ajl += bg.guu[ix[a][q]] * bg.Gam[jdir][ix[q][l]] +
                       bg.guu[ix[jdir][q]] * bg.Gam[a][ix[q][l]];
            }
            div_Cu += C_ajl * d1[2 + l][jdir];
          }
        }
        Real dmu_B = 0.0, rhs_K_S = 0.0;
        for (int jdir = 0; jdir < 3; ++jdir) {
          dmu_B += dmu[jdir] * Btot[ix[a][jdir]];
          rhs_K_S += bg.guu[ix[a][jdir]] * ((2.0 / 3.0) * dK[jdir] + 8.0 * M_PI * S_d[jdir]);
        }
        const Real div_A_st = dmu_B + mu * (divB0[a] + div_Lu + div_Cu);
        const Real f_mom_st = div_A_st - p6 * rhs_K_S;
        if (use_code && !nearb) {
          Real mc = 0.0;
          for (int b = 0; b < 3; ++b) { mc += bg.guu[ix[a][b]] * con.M_d(m, b, k, j, i); }
          F(m, 2 + a, k, j, i) = p6 * mc;
        } else {
          F(m, 2 + a, k, j, i) = f_mom_st;
        }
      }
    });

    if (compute_norms) {
      for (int c = 0; c < 5; ++c) { nm.fmax[c] = 0.0; nm.l2[c] = 0.0; nm.scale[c] = 0.0; }
      Real l2_0 = 0, l2_1 = 0, l2_2 = 0, l2_3 = 0, l2_4 = 0, svol = 0;
      Real sh = 0, sm = 0;
      Kokkos::parallel_reduce("xcts_l2",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
          {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i,
                    Real &a0, Real &a1, Real &a2, Real &a3, Real &a4,
                    Real &lh, Real &lm, Real &lv) {
        if (cell_tag(m, k, j, i) != 0) return;
        const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
        const Real f0 = F(m, 0, k, j, i), f1 = F(m, 1, k, j, i);
        const Real f2 = F(m, 2, k, j, i), f3 = F(m, 3, k, j, i), f4 = F(m, 4, k, j, i);
        a0 += f0 * f0 * vol; a1 += f1 * f1 * vol; a2 += f2 * f2 * vol;
        a3 += f3 * f3 * vol; a4 += f4 * f4 * vol;
        const Real hh = con.H(m, k, j, i);
        const Real mm = sqrt(fabs(con.M(m, k, j, i)));
        lh += hh * hh * vol;
        lm += mm * mm * vol;
        lv += vol;
      }, Kokkos::Sum<Real>(l2_0), Kokkos::Sum<Real>(l2_1), Kokkos::Sum<Real>(l2_2),
         Kokkos::Sum<Real>(l2_3), Kokkos::Sum<Real>(l2_4), Kokkos::Sum<Real>(sh),
         Kokkos::Sum<Real>(sm), Kokkos::Sum<Real>(svol));

      Real mf0 = 0, mf1 = 0, mf2 = 0, mf3 = 0, mf4 = 0;
      Real mh = 0, mmx = 0, pmn = 1e30, pmx = -1e30, amn = 1e30, amx = -1e30;
      Kokkos::parallel_reduce("xcts_max",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
          {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i,
                    Real &b0, Real &b1, Real &b2, Real &b3, Real &b4,
                    Real &bh, Real &bm, Real &lpn, Real &lpx, Real &lan, Real &lax) {
        if (cell_tag(m, k, j, i) != 0) return;
        b0 = fmax(b0, fabs(F(m, 0, k, j, i)));
        b1 = fmax(b1, fabs(F(m, 1, k, j, i)));
        b2 = fmax(b2, fabs(F(m, 2, k, j, i)));
        b3 = fmax(b3, fabs(F(m, 3, k, j, i)));
        b4 = fmax(b4, fabs(F(m, 4, k, j, i)));
        bh = fmax(bh, fabs(con.H(m, k, j, i)));
        bm = fmax(bm, sqrt(fabs(con.M(m, k, j, i))));
        lpn = fmin(lpn, 1.0 + U(m, 0, k, j, i));
        lpx = fmax(lpx, 1.0 + U(m, 0, k, j, i));
        lan = fmin(lan, adm.alpha(m, k, j, i));
        lax = fmax(lax, adm.alpha(m, k, j, i));
      }, Kokkos::Max<Real>(mf0), Kokkos::Max<Real>(mf1), Kokkos::Max<Real>(mf2),
         Kokkos::Max<Real>(mf3), Kokkos::Max<Real>(mf4), Kokkos::Max<Real>(mh),
         Kokkos::Max<Real>(mmx), Kokkos::Min<Real>(pmn), Kokkos::Max<Real>(pmx),
         Kokkos::Min<Real>(amn), Kokkos::Max<Real>(amx));

      nm.vol = svol;
      nm.fmax[0] = mf0; nm.fmax[1] = mf1; nm.fmax[2] = mf2; nm.fmax[3] = mf3; nm.fmax[4] = mf4;
      nm.l2[0] = std::sqrt(l2_0); nm.l2[1] = std::sqrt(l2_1);
      nm.l2[2] = std::sqrt(l2_2); nm.l2[3] = std::sqrt(l2_3); nm.l2[4] = std::sqrt(l2_4);
      nm.tot_l2 = std::sqrt(l2_0 + l2_1 + l2_2 + l2_3 + l2_4);
      nm.hmax = mh; nm.hrms = std::sqrt(sh / svol);
      nm.mmax = mmx; nm.mrms = std::sqrt(sm / svol);
      nm.psimin = pmn; nm.psimax = pmx;
      nm.alpmin = amn; nm.alpmax = amx;
    }
  };

  // ---- Compact active-only (nx3*nx2*nx1) inner-product / linear algebra helpers for FGMRES
  auto dot_act5 = [&](const DvceArray5D<Real> &A, const DvceArray5D<Real> &B,
                      const int a_has_ghosts, const int b_has_ghosts) -> Real {
    Real s = 0.0;
    const int ao = a_has_ghosts ? 1 : 0;
    const int bo = b_has_ghosts ? 1 : 0;
    Kokkos::parallel_reduce("xcts_dot5",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
        {0, 0, 0, 0}, {nmb, nx3, nx2, nx1}),
    KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii, Real &ls) {
      const int k = kk + ks, j = jj + js, i = ii + is;
      if (cell_tag(m, k, j, i) != 0) return;
      const int ka = kk + ao*ks, ja = jj + ao*js, ia = ii + ao*is;
      const int kb = kk + bo*ks, jb = jj + bo*js, ib = ii + bo*is;
      const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
      Real p = 0.0;
      for (int c = 0; c < 5; ++c) {
        p += A(m, c, ka, ja, ia) * B(m, c, kb, jb, ib);
      }
      ls += p * vol;
    }, Kokkos::Sum<Real>(s));
    return s;
  };

  // Block-diagonal GPU Multigrid preconditioner: solves lap z[0] = r[0], lap z[1] = r[1],
  // and continuum vector-Laplacian preconditioner for z[2..4] using MGGravityDriver!
  int cyc_mg_total = 0;
  DvceArray5D<Real> mg_rhs("xcts_mgrhs", nmb, 1, n3, n2, n1);
  DvceArray5D<Real> mg_vec("xcts_mgvec", nmb, 3, n3, n2, n1);
  DvceArray5D<Real> mg_div("xcts_mgdiv", nmb, 1, n3, n2, n1);
  DvceArray5D<Real> mg_vp ("xcts_mgvp",  nmb, 1, n3, n2, n1);

  auto mg_solve_1 = [&](const DvceArray5D<Real> &src, DvceArray5D<Real> &dst,
                        const int dst_comp, const Real fac) {
    Real s2 = 0.0, svol = 0.0;
    Kokkos::parallel_reduce("xcts_mgrs",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
        {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &ls, Real &lv) {
      const Real v = src(m, 0, k, j, i);
      const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
      ls += v * v * vol;
      lv += vol;
    }, Kokkos::Sum<Real>(s2), Kokkos::Sum<Real>(svol));
    const Real rms = std::sqrt(std::max(s2 / svol, 0.0));
    Kokkos::deep_copy(pg->phi, 0.0);
    if (rms > 0.0) {
      pmgd->SolvePoisson(nw_driver, src, 0, fac, xcts.mg_tol * rms);
      cyc_mg_total += pmgd->last_ncycle;
    }
    auto phi = pg->phi;
    par_for("xcts_mgcopy", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      dst(m, dst_comp, k - ks, j - js, i - is) = phi(m, 0, k, j, i);
    });
  };

  auto precond = [&](const DvceArray5D<Real> &r_act, DvceArray5D<Real> &z_act,
                     const DvceArray5D<Real> &U_cur) {
    // 0) z[0] = lap^{-1}(r[0]), 1) z[1] = lap^{-1}(r[1])
    for (int c = 0; c < 2; ++c) {
      Kokkos::deep_copy(mg_rhs, 0.0);
      const int cc = c;
      par_for("xcts_pc_load", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        if (cell_tag(m, k, j, i) == 0) {
          mg_rhs(m, 0, k, j, i) = r_act(m, cc, k - ks, j - js, i - is);
        }
      });
      mg_solve_1(mg_rhs, z_act, c, 1.0);
    }

    // 2..4) Rescale momentum residual by 2*Phi / psi^7 so principal part is lap + 1/3 grad div
    Kokkos::deep_copy(mg_vec, 0.0);
    par_for("xcts_pc_vload", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (cell_tag(m, k, j, i) != 0) return;
      const Real psi = fmax(1.0 + U_cur(m, 0, k, j, i), 0.1);
      Real alp_bg = 1.0;
      if (use_sks) {
        const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1;
        const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2;
        const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3;
        nrpic_sks::SksBgPoint bg;
        nrpic_sks::SksEvalBackground(sks, x, y, z, bg);
        alp_bg = bg.alp;
      }
      const Real Phi = fmax(alp_bg + U_cur(m, 1, k, j, i), 0.05);
      const Real p7 = psi*psi*psi*psi*psi*psi*psi;
      const Real inv_mu = fmin(fmax(2.0 * Phi / p7, 1.0e-3), 100.0);
      const int kk = k - ks, jj = j - js, ii = i - is;
      for (int a = 0; a < 3; ++a) {
        mg_vec(m, a, k, j, i) = inv_mu * r_act(m, 2 + a, kk, jj, ii);
      }
    });
    for (int a = 0; a < 3; ++a) { fill_scalar_comp(mg_vec, a, false, 0); }

    Kokkos::deep_copy(mg_div, 0.0);
    par_for("xcts_pc_div", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (cell_tag(m, k, j, i) != 0) return;
      auto d1_tag = [&](const int comp, const int sk, const int sj, const int si,
                        const Real h) -> Real {
        const bool ok_p = (cell_tag(m, k + sk, j + sj, i + si) == 0);
        const bool ok_m = (cell_tag(m, k - sk, j - sj, i - si) == 0);
        const Real vc = mg_vec(m, comp, k, j, i);
        if (ok_p && ok_m) {
          return (mg_vec(m, comp, k + sk, j + sj, i + si) -
                  mg_vec(m, comp, k - sk, j - sj, i - si)) / (2.0 * h);
        } else if (ok_p) {
          return (mg_vec(m, comp, k + sk, j + sj, i + si) - vc) / h;
        } else if (ok_m) {
          return (vc - mg_vec(m, comp, k - sk, j - sj, i - si)) / h;
        }
        return 0.0;
      };
      mg_div(m, 0, k, j, i) = d1_tag(0, 0, 0, 1, sz(m).dx1)
                            + d1_tag(1, 0, 1, 0, sz(m).dx2)
                            + d1_tag(2, 1, 0, 0, sz(m).dx3);
    });
    {
      Real s2 = 0.0, svol = 0.0;
      Kokkos::parallel_reduce("xcts_pc_drms",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
          {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &ls, Real &lv) {
        const Real v = mg_div(m, 0, k, j, i);
        const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
        ls += v * v * vol;
        lv += vol;
      }, Kokkos::Sum<Real>(s2), Kokkos::Sum<Real>(svol));
      const Real rms = std::sqrt(std::max(s2 / svol, 0.0));
      Kokkos::deep_copy(pg->phi, 0.0);
      if (rms > 0.0) {
        pmgd->SolvePoisson(nw_driver, mg_div, 0, 1.0, xcts.mg_tol * rms);
        cyc_mg_total += pmgd->last_ncycle;
      }
      auto phi = pg->phi;
      par_for("xcts_pc_vpcopy", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        mg_vp(m, 0, k, j, i) = phi(m, 0, k, j, i);
      });
      fill_scalar_comp(mg_vp, 0, false, 0);
    }
    for (int a = 0; a < 3; ++a) {
      const int aa = a;
      Kokkos::deep_copy(mg_rhs, 0.0);
      par_for("xcts_pc_vrhs", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        if (cell_tag(m, k, j, i) != 0) return;
        Real g = 0.0;
        if (aa == 0)      g = (mg_vp(m,0,k,j,i+1) - mg_vp(m,0,k,j,i-1)) / (2.0*sz(m).dx1);
        else if (aa == 1) g = (mg_vp(m,0,k,j+1,i) - mg_vp(m,0,k,j-1,i)) / (2.0*sz(m).dx2);
        else              g = (mg_vp(m,0,k+1,j,i) - mg_vp(m,0,k-1,j,i)) / (2.0*sz(m).dx3);
        mg_rhs(m, 0, k, j, i) = mg_vec(m, aa, k, j, i) - 0.25 * g;
      });
      mg_solve_1(mg_rhs, z_act, 2 + a, 1.0);
    }
  };

  // ---- Matrix-free Jacobian-vector product J(U) z_act -> w_act
  auto eval_jvp = [&](const DvceArray5D<Real> &U_cur, const DvceArray5D<Real> &F_cur,
                      const DvceArray5D<Real> &z_act, DvceArray5D<Real> &w_act) {
    const Real unorm = std::sqrt(std::max(dot_act5(U_cur, U_cur, 1, 1), 0.0));
    const Real znorm = std::sqrt(std::max(dot_act5(z_act, z_act, 0, 0), 0.0));
    if (!(znorm > 0.0)) {
      Kokkos::deep_copy(w_act, 0.0);
      return;
    }
    const Real eps = 1.0e-7 * std::max(1.0, unorm) / znorm;
    par_for("xcts_upert", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (k >= ks && k <= ke && j >= js && j <= je && i >= is && i <= ie &&
          cell_tag(m, k, j, i) == 0) {
        const int kk = k - ks, jj = j - js, ii = i - is;
        for (int c = 0; c < 5; ++c) {
          u_pert(m, c, k, j, i) = U_cur(m, c, k, j, i) + eps * z_act(m, c, kk, jj, ii);
        }
      } else {
        for (int c = 0; c < 5; ++c) {
          u_pert(m, c, k, j, i) = U_cur(m, c, k, j, i);
        }
      }
    });
    XctsNorms dum;
    // Use apply_far = true so far_u cancels cleanly in (F_pert - F_cur) / eps!
    eval_residual(u_pert, f_pert, true, false, false, dum);
    const Real ieps = 1.0 / eps;
    par_for("xcts_jvp_diff", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
    KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
      const int k = kk + ks, j = jj + js, i = ii + is;
      if (cell_tag(m, k, j, i) == 0) {
        for (int c = 0; c < 5; ++c) {
          w_act(m, c, kk, jj, ii) = (f_pert(m, c, k, j, i) - F_cur(m, c, k, j, i)) * ieps;
        }
      } else {
        for (int c = 0; c < 5; ++c) { w_act(m, c, kk, jj, ii) = 0.0; }
      }
    });
  };

  // ---- Allocate FGMRES(m) Krylov basis (active-cell-only to minimize GPU VRAM)
  const int m_kry = std::max(2, xcts.gmres_restart);
  std::vector<DvceArray5D<Real>> V_kry(m_kry + 1), Z_kry(m_kry);
  V_kry[0] = DvceArray5D<Real>("xcts_V", nmb, 5, nx3, nx2, nx1);
  DvceArray5D<Real> w_act("xcts_wact", nmb, 5, nx3, nx2, nx1);
  DvceArray5D<Real> r_act("xcts_ract", nmb, 5, nx3, nx2, nx1);

  // ---- Open diagnostic log file
  const std::string flog = nr_basename + ".xcts.txt";
  std::FILE *fl = std::fopen(flog.c_str(), "w");
  if (fl == nullptr) XctsFatal("cannot open " + flog);
  std::fprintf(fl, "# AthenaK GPU XCTS solver: bg=%s, residual=%s, fd_order=%d, "
                   "ah_bc=%s, nbh=%d, omega=(%.6e,%.6e,%.6e), adot=%.6e, keep_gauge=%d\n",
               (xcts.bg == 0) ? "sks" : "flat", use_code ? "code" : "stencil",
               xcts.fd_order, (xcts.ah_bc == 0) ? "cook_pfeiffer" : "ks_dirichlet",
               sks.n, om_frame[0], om_frame[1], om_frame[2], adot_frame,
               xcts.keep_gauge ? 1 : 0);
  if (use_sks) {
    std::fprintf(fl, "# single-BH Cook-Pfeiffer surface identity max|err| = %.3e "
                     "(n_exc_band = %d, n_bad_corners = %d)\n",
                 hor_cp_err_max, n_exc, n_bad_corners);
  }
  std::fprintf(fl, "# [1]=iter [2]=rel_L2 [3]=L2_tot [4]=max|F_psi| [5]=max|F_Phi| "
                   "[6]=max|F_beta| [7]=max|H| [8]=rms_H [9]=max|M| [10]=rms_M "
                   "[11]=psi_min [12]=psi_max [13]=fgmres_it [14]=mg_vcyc [15]=lin_rel "
                   "[16]=step\n");

  if (global_variable::my_rank == 0) {
    std::cout << "NRPIC XCTS: starting GPU XCTS solve (bg=" << ((xcts.bg==0)?"sks":"flat")
              << ", nbh=" << sks.n << ", order=" << xcts.fd_order
              << ", res=" << (use_code ? "code" : "stencil")
              << ", n_exc_band=" << n_exc
              << ", n_bad_corners=" << n_bad_corners
              << ", hor_id_err=" << hor_cp_err_max << ")" << std::endl;
  }

  // Assign particle MeshBlock ownership before first deposit
  NrpicAssignBlocks();
  NrpicRemoveFlagged();

  // ---- Outer Newton-Raphson loop
  XctsNorms nm, nm0;
  bool converged = false;
  Real l2_0 = 0.0;
  int iter = 0, lin_tot = 0, mg_tot = 0;

  for (iter = 0; ; ++iter) {
    eval_residual(u_sol, f_sol, true, true, true, nm);
    if (use_far) {
      update_far_fields(u_sol, f_sol);
      eval_residual(u_sol, f_sol, true, false, true, nm);
    }
    if (iter == 0) {
      nm0 = nm;
      l2_0 = std::max(nm.tot_l2, 1.0e-30);
    }
    const Real rel_tot = nm.tot_l2 / l2_0;
    const Real max_f = std::max(nm.fmax[0],
                       std::max(nm.fmax[1],
                       std::max(nm.fmax[2], std::max(nm.fmax[3], nm.fmax[4]))));
    const Real f_mom_max = std::max(nm.fmax[2], std::max(nm.fmax[3], nm.fmax[4]));

    int fgmres_steps = 0, mg_cyc_iter = 0;
    Real lin_rel = 0.0, alpha_step = 0.0;

    const bool done_tol = (rel_tot <= xcts.tol) || (max_f <= xcts.tol);
    if (done_tol || xcts.skip_solve) {
      converged = true;
      std::fprintf(fl, "%3d %.4e %.4e %.4e %.4e %.4e %.4e %.4e %.4e %.4e "
                       "%.10f %.10f %4d %5d %.3e %.3f\n",
                   iter, rel_tot, nm.tot_l2, nm.fmax[0], nm.fmax[1], f_mom_max,
                   nm.hmax, nm.hrms, nm.mmax, nm.mrms, nm.psimin, nm.psimax,
                   fgmres_steps, mg_cyc_iter, lin_rel, alpha_step);
      std::fflush(fl);
      break;
    }
    if (iter >= xcts.maxit) {
      std::fprintf(fl, "%3d %.4e %.4e %.4e %.4e %.4e %.4e %.4e %.4e %.4e "
                       "%.10f %.10f %4d %5d %.3e %.3f\n",
                   iter, rel_tot, nm.tot_l2, nm.fmax[0], nm.fmax[1], f_mom_max,
                   nm.hmax, nm.hrms, nm.mmax, nm.mrms, nm.psimin, nm.psimax,
                   fgmres_steps, mg_cyc_iter, lin_rel, alpha_step);
      std::fflush(fl);
      break;
    }

    // Solve J(U) dU = -F(U) via right-preconditioned FGMRES(m)
    par_for("xcts_neg_f", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
    KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
      const int k = kk + ks, j = jj + js, i = ii + is;
      if (cell_tag(m, k, j, i) == 0) {
        for (int c = 0; c < 5; ++c) { r_act(m, c, kk, jj, ii) = -f_sol(m, c, k, j, i); }
      } else {
        for (int c = 0; c < 5; ++c) { r_act(m, c, kk, jj, ii) = 0.0; }
      }
    });

    Kokkos::deep_copy(d_sol, 0.0);
    const Real bnorm = std::sqrt(std::max(dot_act5(r_act, r_act, 0, 0), 0.0));
    const Real ew_tol = std::min(xcts.lin_tol, std::max(1.0e-4, 0.3 * rel_tot));
    const int mg_before = cyc_mg_total;
    Real rnorm = bnorm;

    while (fgmres_steps < xcts.gmres_maxit && rnorm > ew_tol * bnorm && bnorm > 0.0) {
      // Restarted FGMRES(m)
      if (fgmres_steps > 0) {
        // Compute true residual r_act = -F - J * d_sol
        par_for("xcts_dact_tmp", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
        KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
          for (int c = 0; c < 5; ++c) {
            r_act(m, c, kk, jj, ii) = d_sol(m, c, kk + ks, jj + js, ii + is);
          }
        });
        eval_jvp(u_sol, f_sol, r_act, w_act);
        par_for("xcts_r_upd", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
        KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
          const int k = kk + ks, j = jj + js, i = ii + is;
          if (cell_tag(m, k, j, i) == 0) {
            for (int c = 0; c < 5; ++c) {
              r_act(m, c, kk, jj, ii) = -f_sol(m, c, k, j, i) - w_act(m, c, kk, jj, ii);
            }
          } else {
            for (int c = 0; c < 5; ++c) { r_act(m, c, kk, jj, ii) = 0.0; }
          }
        });
        rnorm = std::sqrt(std::max(dot_act5(r_act, r_act, 0, 0), 0.0));
      }

      const Real beta0 = rnorm;
      if (!(beta0 > 0.0)) break;
      const Real ib0 = 1.0 / beta0;
      auto V0 = V_kry[0];
      par_for("xcts_v0", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
      KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
        for (int c = 0; c < 5; ++c) { V0(m, c, kk, jj, ii) = ib0 * r_act(m, c, kk, jj, ii); }
      });

      std::vector<Real> H((m_kry + 1) * m_kry, 0.0);
      std::vector<Real> cs_g(m_kry, 0.0), sn_g(m_kry, 0.0), g_vec(m_kry + 1, 0.0);
      g_vec[0] = beta0;

      int k_done = 0;
      for (int k_gm = 0; k_gm < m_kry && fgmres_steps < xcts.gmres_maxit; ++k_gm) {
        if (Z_kry[k_gm].extent(0) == 0) {
          Z_kry[k_gm] = DvceArray5D<Real>("xcts_Z", nmb, 5, nx3, nx2, nx1);
        }
        precond(V_kry[k_gm], Z_kry[k_gm], u_sol);
        eval_jvp(u_sol, f_sol, Z_kry[k_gm], w_act);
        ++fgmres_steps;

        // Modified Gram-Schmidt
        for (int i_gm = 0; i_gm <= k_gm; ++i_gm) {
          const Real hij = dot_act5(w_act, V_kry[i_gm], 0, 0);
          H[i_gm * m_kry + k_gm] = hij;
          auto Vi = V_kry[i_gm];
          par_for("xcts_mgs", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
          KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
            for (int c = 0; c < 5; ++c) {
              w_act(m, c, kk, jj, ii) -= hij * Vi(m, c, kk, jj, ii);
            }
          });
        }
        const Real hnext = std::sqrt(std::max(dot_act5(w_act, w_act, 0, 0), 0.0));
        H[(k_gm + 1) * m_kry + k_gm] = hnext;
        if (hnext > 1.0e-30) {
          const Real ihn = 1.0 / hnext;
          if (V_kry[k_gm + 1].extent(0) == 0) {
            V_kry[k_gm + 1] = DvceArray5D<Real>("xcts_V", nmb, 5, nx3, nx2, nx1);
          }
          auto Vnext = V_kry[k_gm + 1];
          par_for("xcts_vnext", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
          KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
            for (int c = 0; c < 5; ++c) { Vnext(m, c, kk, jj, ii) = ihn * w_act(m, c, kk, jj, ii); }
          });
        }

        // Apply previous Givens rotations to column k_gm
        for (int i_gm = 0; i_gm < k_gm; ++i_gm) {
          const Real tmp = cs_g[i_gm] * H[i_gm * m_kry + k_gm]
                         + sn_g[i_gm] * H[(i_gm + 1) * m_kry + k_gm];
          H[(i_gm + 1) * m_kry + k_gm] = -sn_g[i_gm] * H[i_gm * m_kry + k_gm]
                                         + cs_g[i_gm] * H[(i_gm + 1) * m_kry + k_gm];
          H[i_gm * m_kry + k_gm] = tmp;
        }
        const Real hkk = H[k_gm * m_kry + k_gm];
        const Real hkp = H[(k_gm + 1) * m_kry + k_gm];
        const Real den = std::hypot(hkk, hkp);
        if (den > 1.0e-30) {
          cs_g[k_gm] = hkk / den;
          sn_g[k_gm] = hkp / den;
        } else {
          cs_g[k_gm] = 1.0; sn_g[k_gm] = 0.0;
        }
        H[k_gm * m_kry + k_gm] = cs_g[k_gm] * hkk + sn_g[k_gm] * hkp;
        H[(k_gm + 1) * m_kry + k_gm] = 0.0;
        g_vec[k_gm + 1] = -sn_g[k_gm] * g_vec[k_gm];
        g_vec[k_gm]     =  cs_g[k_gm] * g_vec[k_gm];
        rnorm = std::fabs(g_vec[k_gm + 1]);
        k_done = k_gm + 1;
        if (rnorm <= ew_tol * bnorm || hnext <= 1.0e-30) break;
      }

      // Back-substitute upper triangular H(0..k_done-1, 0..k_done-1) y = g
      std::vector<Real> y_gm(k_done, 0.0);
      for (int i_gm = k_done - 1; i_gm >= 0; --i_gm) {
        Real rhs_i = g_vec[i_gm];
        for (int j_gm = i_gm + 1; j_gm < k_done; ++j_gm) {
          rhs_i -= H[i_gm * m_kry + j_gm] * y_gm[j_gm];
        }
        const Real diag = H[i_gm * m_kry + i_gm];
        y_gm[i_gm] = (std::fabs(diag) > 1.0e-30) ? (rhs_i / diag) : 0.0;
      }
      for (int j_gm = 0; j_gm < k_done; ++j_gm) {
        const Real yj = y_gm[j_gm];
        auto Zj = Z_kry[j_gm];
        par_for("xcts_dsol_acc", DevExeSpace(), 0, nmb1, 0, nx3 - 1, 0, nx2 - 1, 0, nx1 - 1,
        KOKKOS_LAMBDA(const int m, const int kk, const int jj, const int ii) {
          for (int c = 0; c < 5; ++c) {
            d_sol(m, c, kk + ks, jj + js, ii + is) += yj * Zj(m, c, kk, jj, ii);
          }
        });
      }
    }

    mg_cyc_iter = cyc_mg_total - mg_before;
    lin_tot += fgmres_steps;
    mg_tot  += mg_cyc_iter;
    lin_rel = (bnorm > 0.0) ? (rnorm / bnorm) : 0.0;

    // Backtracking line search ensuring psi > 0.05, Phi > 0.02 and L2 decrease
    alpha_step = 1.0;
    for (int bt = 0; bt < 10; ++bt) {
      const Real st = alpha_step;
      Real pmin = 1e30, phmin = 1e30;
      Kokkos::parallel_reduce("xcts_pos_chk",
        Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
          {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &lp, Real &lf) {
        if (cell_tag(m, k, j, i) != 0) return;
        const Real p_new = 1.0 + u_sol(m, 0, k, j, i) + st * d_sol(m, 0, k, j, i);
        Real alp_bg = 1.0;
        if (use_sks) {
          const Real x = sz(m).x1min + (i - is + 0.5) * sz(m).dx1;
          const Real y = sz(m).x2min + (j - js + 0.5) * sz(m).dx2;
          const Real z = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3;
          nrpic_sks::SksBgPoint bg;
          nrpic_sks::SksEvalBackground(sks, x, y, z, bg);
          alp_bg = bg.alp;
        }
        const Real f_new = alp_bg + u_sol(m, 1, k, j, i) + st * d_sol(m, 1, k, j, i);
        lp = fmin(lp, p_new);
        lf = fmin(lf, f_new);
      }, Kokkos::Min<Real>(pmin), Kokkos::Min<Real>(phmin));

      if (pmin <= 0.05 || phmin <= 0.02) {
        alpha_step *= 0.5;
        continue;
      }

      par_for("xcts_utry_add", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        if (k >= ks && k <= ke && j >= js && j <= je && i >= is && i <= ie &&
            cell_tag(m, k, j, i) == 0) {
          for (int c = 0; c < 5; ++c) {
            u_try(m, c, k, j, i) = u_sol(m, c, k, j, i) + st * d_sol(m, c, k, j, i);
          }
        } else {
          for (int c = 0; c < 5; ++c) { u_try(m, c, k, j, i) = u_sol(m, c, k, j, i); }
        }
      });
      XctsNorms nm_try;
      eval_residual(u_try, f_pert, true, false, true, nm_try, use_code);
      if (nm_try.tot_l2 <= (1.0 - 1.0e-4 * st) * nm.tot_l2 || bt == 9) {
        break;
      }
      alpha_step *= 0.5;
    }

    std::fprintf(fl, "%3d %.4e %.4e %.4e %.4e %.4e %.4e %.4e %.4e %.4e "
                     "%.10f %.10f %4d %5d %.3e %.3f\n",
                 iter, rel_tot, nm.tot_l2, nm.fmax[0], nm.fmax[1], f_mom_max,
                 nm.hmax, nm.hrms, nm.mmax, nm.mrms, nm.psimin, nm.psimax,
                 fgmres_steps, mg_cyc_iter, lin_rel, alpha_step);
    std::fflush(fl);

    if (global_variable::my_rank == 0) {
      std::cout << "  [XCTS iter " << iter << "] rel=" << rel_tot
                << " max|F|=" << max_f << " max|H|=" << nm.hmax
                << " max|M|=" << nm.mmax << " fgmres=" << fgmres_steps
                << " mg=" << mg_cyc_iter << " step=" << alpha_step << std::endl;
    }

    // Commit u_sol <- u_try
    Kokkos::deep_copy(u_sol, u_try);
  }
  V_kry.clear();
  Z_kry.clear();

  // ---- Evaluate final clean exterior ADM state before core stuffing & surface integrals
  fill_all_U(u_sol, true);
  write_adm_from_U(u_sol, true);

  // ---- SpECTRE-style asymptotic surface-integral diagnostics (M_ADM, M_K, P_ADM, J_ADM)
  Real m_adm = 0.0, m_komar = 0.0, p_adm[3] = {0, 0, 0}, j_adm[3] = {0, 0, 0};
  const Real r_surf_dom = std::min(std::min(pm->mesh_size.x1max - xo, xo - pm->mesh_size.x1min),
                          std::min(std::min(pm->mesh_size.x2max - yo, yo - pm->mesh_size.x2min),
                                   std::min(pm->mesh_size.x3max - zo, zo - pm->mesh_size.x3min)));
  const Real R_surf = 0.75 * r_surf_dom;
  {
    const int n_th = 24, n_ph = 48;
    const Real dth = M_PI / static_cast<Real>(n_th);
    const Real dph = 2.0 * M_PI / static_cast<Real>(n_ph);
    // Compute 1st derivatives of adm.g_dd and adm.alpha on active exterior cells or sample
    // directly using centered finite difference of SampleViewGlobal on sphere R_surf!
    Real s_madm = 0, s_mk = 0, s_px = 0, s_py = 0, s_pz = 0, s_jx = 0, s_jy = 0, s_jz = 0;
    auto u_adm_v = pmy_pack->padm->u_adm;
    auto u_z4c_v = pz4c->u0;
    const Real eps_fd = 0.02 * R_surf;
    Kokkos::parallel_reduce("xcts_surf_int",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<2>>({0, 0}, {n_th, n_ph}),
    KOKKOS_LAMBDA(const int it, const int ip,
                  Real &lm, Real &lk, Real &lpx, Real &lpy, Real &lpz,
                  Real &ljx, Real &ljy, Real &ljz) {
      const Real th = (it + 0.5) * dth;
      const Real ph = (ip + 0.5) * dph;
      const Real sth = sin(th), cth = cos(th), sph = sin(ph), cph = cos(ph);
      const Real n[3] = {sth * cph, sth * sph, cth};
      const Real px = xo + R_surf * n[0], py = yo + R_surf * n[1], pz = zo + R_surf * n[2];
      const Real dS = R_surf * R_surf * sth * dth * dph;

      // Find block owning (px, py, pz)
      int mb_s = 0;
      for (int m = 0; m < nmb; ++m) {
        if (px >= sz(m).x1min && px <= sz(m).x1max &&
            py >= sz(m).x2min && py <= sz(m).x2max &&
            pz >= sz(m).x3min && pz <= sz(m).x3max) { mb_s = m; break; }
      }
      const Real dh = fmax(sz(mb_s).dx1, 0.005 * R_surf);
      auto sample_adm = [&](const int comp, const Real qx, const Real qy, const Real qz) {
        if (comp < 13) {
          return SampleViewGlobal(u_adm_v, comp, sz, nmb, mb_s,
                                  is, js, ks, nx1, nx2, nx3, ng, qx, qy, qz);
        } else {
          const int zc = (comp == 13) ? z4c::Z4c::I_Z4C_ALPHA
                                      : (z4c::Z4c::I_Z4C_BETAX + (comp - 14));
          return SampleViewGlobal(u_z4c_v, zc, sz, nmb, mb_s,
                                  is, js, ks, nx1, nx2, nx3, ng, qx, qy, qz);
        }
      };

      // d_j g_{ij} - d_i g_{jj} for ADM mass
      Real dg[3][6];
      Real dalp[3];
      for (int dir = 0; dir < 3; ++dir) {
        const Real ox = (dir == 0) ? dh : 0.0;
        const Real oy = (dir == 1) ? dh : 0.0;
        const Real oz = (dir == 2) ? dh : 0.0;
        for (int g = 0; g < 6; ++g) {
          dg[dir][g] = (sample_adm(adm::ADM::I_ADM_GXX + g, px + ox, py + oy, pz + oz) -
                        sample_adm(adm::ADM::I_ADM_GXX + g, px - ox, py - oy, pz - oz)) /
                       (2.0 * dh);
        }
        dalp[dir] = (sample_adm(13, px + ox, py + oy, pz + oz) -
                     sample_adm(13, px - ox, py - oy, pz - oz)) / (2.0 * dh);
      }

      const int ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
      Real flux_m = 0.0;
      for (int i = 0; i < 3; ++i) {
        Real s_i = 0.0;
        for (int j = 0; j < 3; ++j) {
          s_i += dg[j][ix[i][j]] - dg[i][ix[j][j]];
        }
        flux_m += s_i * n[i];
      }
      lm += flux_m * dS / (16.0 * M_PI);

      // Metric, extrinsic curvature, shift at surface point
      Real gdd[6], Kdd[6], bet[3], guu[6];
      for (int q = 0; q < 6; ++q) {
        gdd[q] = sample_adm(adm::ADM::I_ADM_GXX + q, px, py, pz);
        Kdd[q] = sample_adm(adm::ADM::I_ADM_KXX + q, px, py, pz);
      }
      for (int a = 0; a < 3; ++a) { bet[a] = sample_adm(14 + a, px, py, pz); }
      const Real det = adm::SpatialDet(gdd[0], gdd[1], gdd[2], gdd[3], gdd[4], gdd[5]);
      adm::SpatialInv(1.0 / fmax(det, 1.0e-30), gdd[0], gdd[1], gdd[2], gdd[3], gdd[4], gdd[5],
                      &guu[0], &guu[1], &guu[2], &guu[3], &guu[4], &guu[5]);
      Real trK_s = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) { trK_s += guu[ix[a][b]] * Kdd[ix[a][b]]; }
      }
      // Komar mass integrand: (d_i alpha - beta^j K_{ij}) n^i / (4 pi)
      Real flux_k = 0.0;
      for (int i = 0; i < 3; ++i) {
        Real bk = 0.0;
        for (int j = 0; j < 3; ++j) { bk += bet[j] * Kdd[ix[i][j]]; }
        flux_k += (dalp[i] - bk) * n[i];
      }
      lk += flux_k * dS / (4.0 * M_PI);

      // P_ADM and J_ADM from S^i_j = K^i_j - delta^i_j K
      Real P_f[3] = {0.0, 0.0, 0.0};
      for (int i = 0; i < 3; ++i) {
        Real v = 0.0;
        for (int j = 0; j < 3; ++j) {
          Real Kij_up = 0.0;
          for (int q = 0; q < 3; ++q) { Kij_up += guu[ix[i][q]] * Kdd[ix[q][j]]; }
          const Real Sij = Kij_up - ((i == j) ? trK_s : 0.0);
          v += Sij * n[j];
        }
        P_f[i] = v * dS / (8.0 * M_PI);
      }
      lpx += P_f[0]; lpy += P_f[1]; lpz += P_f[2];
      const Real rx = px - xo, ry = py - yo, rz = pz - zo;
      ljx += ry * P_f[2] - rz * P_f[1];
      ljy += rz * P_f[0] - rx * P_f[2];
      ljz += rx * P_f[1] - ry * P_f[0];
    }, Kokkos::Sum<Real>(s_madm), Kokkos::Sum<Real>(s_mk),
       Kokkos::Sum<Real>(s_px), Kokkos::Sum<Real>(s_py), Kokkos::Sum<Real>(s_pz),
       Kokkos::Sum<Real>(s_jx), Kokkos::Sum<Real>(s_jy), Kokkos::Sum<Real>(s_jz));
    (void)eps_fd;
    m_adm = s_madm; m_komar = s_mk;
    p_adm[0] = s_px; p_adm[1] = s_py; p_adm[2] = s_pz;
    j_adm[0] = s_jx; j_adm[1] = s_jy; j_adm[2] = s_jz;
  }

  const Real virial_err = std::fabs(m_adm - m_komar) / std::max(std::fabs(m_adm), 1.0e-12);

  // ---- Smooth inward perturbation continuation + C^4 SPD Turducken core stuffing
  // Only modifies cells with r_KS < r_exc (exterior tag == 0 is untouched!).
  if (use_sks) {
    // First continue perturbation U[0..4] smoothly from r_exc inward down to 0.35 * r_+
    // by damped radial extrapolation from x_surf along -s_hat:
    //   U_cont(x) = exp(-(d_in/r_exc)^2) * [U_surf + dU_ds * (-d_in) / (1 + 2*d_in/r_exc)]
    par_for("xcts_stuff_turducken", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      if (cell_tag(m, k, j, i) == 0) return;
      const int ow = cell_own(m, k, j, i);
      if (ow < 0 || ow >= sks.n) return;
      const nrpic_sks::SksBH &bh = sks.bh[ow];
      const Real xg = sz(m).x1min + (i - is + 0.5) * sz(m).dx1;
      const Real yg = sz(m).x2min + (j - js + 0.5) * sz(m).dx2;
      const Real zg = sz(m).x3min + (k - ks + 0.5) * sz(m).dx3;
      Real gr[3];
      const Real r_ks = nrpic_sks::SksRadiusAndGrad(bh, xg, yg, zg, gr);
      // Preserve exact Cook-Pfeiffer quadratic ghost values on tag == 1 outside r_stuff
      if (cell_tag(m, k, j, i) == 1 && r_ks >= bh.rstuff) return;
      const Real gnorm = sqrt(fmax(gr[0]*gr[0] + gr[1]*gr[1] + gr[2]*gr[2], 1.0e-30));
      const Real sdir[3] = {gr[0]/gnorm, gr[1]/gnorm, gr[2]/gnorm};

      // Project onto x_eval = max(r_ks, r_floor) along sdir for analytic background evaluation
      const Real r_floor = 0.35 * bh.rplus;
      Real xe = xg, ye = yg, ze = zg;
      if (r_ks < r_floor) {
        const Real dr_push = r_floor - r_ks;
        // Move along radial vector from BH center safely if near ring singularity
        const Real dx0 = xg - bh.x[0], dy0 = yg - bh.x[1], dz0 = zg - bh.x[2];
        const Real d0 = sqrt(dx0*dx0 + dy0*dy0 + dz0*dz0);
        if (d0 > 1.0e-8 * bh.rplus) {
          xe = bh.x[0] + (dx0 / d0) * fmax(d0, r_floor);
          ye = bh.x[1] + (dy0 / d0) * fmax(d0, r_floor);
          ze = bh.x[2] + (dz0 / d0) * fmax(d0, r_floor);
        } else {
          xe = bh.x[0] + r_floor; ye = bh.x[1]; ze = bh.x[2];
        }
        (void)dr_push;
      }

      // Compute continued values at x_eval using exterior U values at x_surf
      Real x_surf[3] = {xg, yg, zg};
      Real d_in = 0.0;
      for (int it = 0; it < 5; ++it) {
        Real gr_it[3];
        const Real rk = nrpic_sks::SksRadiusAndGrad(bh, x_surf[0], x_surf[1], x_surf[2], gr_it);
        const Real dr_dd = gr_it[0]*sdir[0] + gr_it[1]*sdir[1] + gr_it[2]*sdir[2];
        const Real step = (bh.rexc - rk) / fmax(dr_dd, 1.0e-12);
        d_in -= step;
        for (int a = 0; a < 3; ++a) { x_surf[a] += step * sdir[a]; }
        if (fabs(step) < 1.0e-11 * bh.rexc) break;
      }
      d_in = fmax(d_in, 0.0);
      const Real h = 1.85 * sz(m).dx1;
      const Real damp = exp(-(d_in * d_in) / (bh.rexc * bh.rexc));
      Real U_cont[5], dU_s[5];
      for (int c = 0; c < 5; ++c) {
        const Real v1 = SampleViewGlobal(u_sol, c, sz, nmb, m, is, js, ks, nx1, nx2, nx3, ng,
                                         x_surf[0] + h*sdir[0], x_surf[1] + h*sdir[1], x_surf[2] + h*sdir[2]);
        const Real v2 = SampleViewGlobal(u_sol, c, sz, nmb, m, is, js, ks, nx1, nx2, nx3, ng,
                                         x_surf[0] + 2*h*sdir[0], x_surf[1] + 2*h*sdir[1], x_surf[2] + 2*h*sdir[2]);
        const Real v0 = 2.0 * v1 - v2;
        const Real slp = (v2 - v1) / h;
        dU_s[c] = slp * damp;
        U_cont[c] = damp * (v0 - slp * d_in / (1.0 + 2.0 * d_in / bh.rexc));
      }

      nrpic_sks::SksBgPoint bg;
      nrpic_sks::SksEvalBackground(sks, xe, ye, ze, bg);
      const Real psi_c = fmax(1.0 + U_cont[0], 0.25);
      const Real p4_c  = psi_c * psi_c * psi_c * psi_c;
      const Real Phi_c = fmax(bg.alp + U_cont[1], 0.05);
      const Real alp_c = Phi_c / psi_c;

      const Real ix[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
      Real g_c[6], K_c[6], bet_c[3];
      for (int q = 0; q < 6; ++q) { g_c[q] = p4_c * bg.gdd[q]; }
      for (int a = 0; a < 3; ++a) { bet_c[a] = bg.bet[a] + U_cont[2 + a]; }

      // Background + continued shift extrinsic curvature at x_eval
      const Real px = xe - cm_frame[0], py = ye - cm_frame[1], pz = ze - cm_frame[2];
      const Real bcor[3] = {
        bet_c[0] + bg_vel_shift[0] + (om_frame[1]*pz - om_frame[2]*py) + adot_frame*px,
        bet_c[1] + bg_vel_shift[1] + (om_frame[2]*px - om_frame[0]*pz) + adot_frame*py,
        bet_c[2] + bg_vel_shift[2] + (om_frame[0]*py - om_frame[1]*px) + adot_frame*pz
      };
      const Real db[3][3] = {
        {bg.dbet[0][0] + adot_frame + dU_s[2]*sdir[0], bg.dbet[0][1] + om_frame[2] + dU_s[3]*sdir[0], bg.dbet[0][2] - om_frame[1] + dU_s[4]*sdir[0]},
        {bg.dbet[1][0] - om_frame[2] + dU_s[2]*sdir[1], bg.dbet[1][1] + adot_frame + dU_s[3]*sdir[1], bg.dbet[1][2] + om_frame[0] + dU_s[4]*sdir[1]},
        {bg.dbet[2][0] + om_frame[1] + dU_s[2]*sdir[2], bg.dbet[2][1] - om_frame[0] + dU_s[3]*sdir[2], bg.dbet[2][2] + adot_frame + dU_s[4]*sdir[2]}
      };
      Real Db[3][3];
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          Real s = db[a][b];
          for (int l = 0; l < 3; ++l) { s += bg.Gam[b][static_cast<int>(ix[a][l])] * bcor[l]; }
          Db[a][b] = s;
        }
      }
      const Real div_b = Db[0][0] + Db[1][1] + Db[2][2];
      Real Buu[6];
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          const int ab = static_cast<int>(ix[a][b]);
          Real v = -(2.0 / 3.0) * bg.guu[ab] * div_b;
          for (int q = 0; q < 3; ++q) {
            v += bg.guu[static_cast<int>(ix[a][q])] * Db[q][b] +
                 bg.guu[static_cast<int>(ix[b][q])] * Db[q][a];
          }
          Buu[ab] = v;
        }
      }
      const Real p2_c = psi_c * psi_c;
      const Real mu_c = (p4_c * p2_c * psi_c) / (2.0 * Phi_c);
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          Real Aij = 0.0;
          for (int p = 0; p < 3; ++p) {
            for (int q = 0; q < 3; ++q) {
              Aij += bg.gdd[static_cast<int>(ix[a][p])] *
                     bg.gdd[static_cast<int>(ix[b][q])] *
                     Buu[static_cast<int>(ix[p][q])];
            }
          }
          Aij *= mu_c;
          K_c[static_cast<int>(ix[a][b])] = Aij / p2_c +
              (1.0 / 3.0) * p4_c * bg.gdd[static_cast<int>(ix[a][b])] * bg.trK;
        }
      }

      // Blend with C^4 Turducken step for r_KS < r_stuff (guaranteed SPD metric!)
      const Real f_blend = (r_ks < bh.rstuff) ? nrpic_sks::PolyC4(r_ks / bh.rstuff) : 1.0;
      const Real alp_floor = 0.25;
      adm.alpha(m, k, j, i) = (1.0 - f_blend) * alp_floor + f_blend * alp_c;
      for (int a = 0; a < 3; ++a) {
        adm.beta_u(m, a, k, j, i) = -(1.0 - f_blend) * bh.vel[a] + f_blend * bet_c[a];
      }
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          const int ab = static_cast<int>(ix[a][b]);
          const Real delta_ab = (a == b) ? 1.0 : 0.0;
          adm.g_dd(m, a, b, k, j, i)  = (1.0 - f_blend) * delta_ab + f_blend * g_c[ab];
          adm.vK_dd(m, a, b, k, j, i) = f_blend * K_c[ab];
        }
      }
      const Real det_f = adm::SpatialDet(
          adm.g_dd(m,0,0,k,j,i), adm.g_dd(m,0,1,k,j,i), adm.g_dd(m,0,2,k,j,i),
          adm.g_dd(m,1,1,k,j,i), adm.g_dd(m,1,2,k,j,i), adm.g_dd(m,2,2,k,j,i));
      adm.psi4(m, k, j, i) = cbrt(fmax(det_f, 1.0e-12));
    });
    Kokkos::fence();
  }

  // Optional gauge ablation override (precollapsed lapse + zero shift)
  if (!xcts.keep_gauge) {
    par_for("xcts_precoll", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      adm.alpha(m, k, j, i) = 1.0 / sqrt(fmax(adm.psi4(m, k, j, i), 1.0e-12));
      for (int a = 0; a < 3; ++a) { adm.beta_u(m, a, k, j, i) = 0.0; }
    });
  }

  // ---- Final handoff to Z4c (matching nrpic_idsolve.cpp)
  switch (ng) {
    case 2: pz4c->ADMToZ4c<2>(pmy_pack, nullptr); break;
    case 3: pz4c->ADMToZ4c<3>(pmy_pack, nullptr); break;
    case 4: pz4c->ADMToZ4c<4>(pmy_pack, nullptr); break;
  }
  (void)pz4c->RestrictU(nw_driver, 0);
  (void)pz4c->InitRecv(nw_driver, -1);
  (void)pz4c->SendU(nw_driver, 0);
  (void)pz4c->ClearSend(nw_driver, -1);
  (void)pz4c->ClearRecv(nw_driver, -1);
  (void)pz4c->RecvU(nw_driver, 0);
  (void)pz4c->Z4cBoundaryRHS(nw_driver, 0);
  (void)pz4c->Prolongate(nw_driver, 0);
  (void)pz4c->ApplyPhysicalBCs(nw_driver, 0);
  pz4c->Z4cToADM(pmy_pack);
  switch (ng) {
    case 2: pz4c->ADMConstraints<2>(pmy_pack); break;
    case 3: pz4c->ADMConstraints<3>(pmy_pack); break;
    case 4: pz4c->ADMConstraints<4>(pmy_pack); break;
  }

  const double wall_s = total_timer.seconds();
  std::fprintf(fl, "# %s in %d Newton iters (%d FGMRES steps, %d MG V-cycles, %.2f s): "
                   "max|H| %.3e -> %.3e, rms_H %.3e -> %.3e, max|M| %.3e -> %.3e\n",
               converged ? "CONVERGED" : "NOT CONVERGED",
               iter, lin_tot, mg_tot, wall_s,
               nm0.hmax, nm.hmax, nm0.hrms, nm.hrms, nm0.mmax, nm.mmax);
  std::fprintf(fl, "# Surface (R=%.2f M): M_ADM=%.10f, M_Komar=%.10f, virial=%.3e, "
                   "P_ADM=(%.6e,%.6e,%.6e), J_ADM=(%.6e,%.6e,%.6e)\n",
               R_surf, m_adm, m_komar, virial_err,
               p_adm[0], p_adm[1], p_adm[2], j_adm[0], j_adm[1], j_adm[2]);
  std::fclose(fl);

  if (global_variable::my_rank == 0) {
    std::cout << "NRPIC XCTS: " << (converged ? "CONVERGED" : "NOT CONVERGED")
              << " in " << iter << " Newton iters (" << lin_tot << " FGMRES, "
              << mg_tot << " MG cycles, " << wall_s << " s) | max|H| "
              << nm0.hmax << " -> " << nm.hmax << " (rms " << nm.hrms
              << "), max|M| " << nm0.mmax << " -> " << nm.mmax << std::endl;
    std::cout << "NRPIC XCTS surface (R=" << R_surf << " M): M_ADM=" << m_adm
              << ", M_K=" << m_komar << ", virial=" << virial_err
              << ", P_ADM=(" << p_adm[0] << "," << p_adm[1] << "," << p_adm[2]
              << "), J_ADM=(" << j_adm[0] << "," << j_adm[1] << "," << j_adm[2]
              << ")" << std::endl;
  }

  if (!converged && !xcts.skip_solve) {
    XctsFatal("XCTS solver did not reach xcts_tol in xcts_maxit iterations (see " + flog + ")");
  }
}

}  // namespace particles
