//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file gr_visc_bench.cpp
//! \brief Verification, convergence, and weak-scaling benchmark suite for the
//! four-dimensionally covariant trace-free SKS-2017 simplified Israel-Stewart
//! shear-viscosity solver in DynGRMHD (completely independent of particle modules).
//!
//! Supported <problem> test_id values (all on flat Minkowski ADM metric):
//!   - "shear_wave"   : 1D periodic transverse telegraph shear-diffusion eigenmode
//!   - "shear_gauss"  : 1D SKS-2017 spreading Gaussian shear layer
//!   - "sound_wave"   : 1D periodic longitudinal sound-wave pure-shear attenuation
//!   - "shock_tube"   : 1D relativistic viscous shock tube (strong or moderate)
//!   - "taylor_green" : 2D periodic Taylor-Green vortex decay
//!   - "kh_turb"      : 2D periodic double-shear-layer Kelvin-Helmholtz / decaying
//!                      turbulence at fixed physical Reynolds number (also used for
//!                      1..8 GPU weak scaling)

#include <cmath>
#include <cstdlib>
#include <iostream>
#include <string>

#include "athena.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "dyn_grmhd/dyn_grmhd.hpp"
#include "dyn_grmhd/gr_visc_is.hpp"
#include "eos/eos.hpp"
#include "mesh/mesh.hpp"
#include "mhd/mhd.hpp"
#include "parameter_input.hpp"
#include "pgen/pgen.hpp"

namespace {

void SetADMVariablesMinkowski(MeshBlockPack *pmbp) {
  auto &adm = pmbp->padm->adm;
  auto &indcs = pmbp->pmesh->mb_indcs;
  const int ng = indcs.ng;
  const int n1 = indcs.nx1 + 2 * ng;
  const int n2 = (indcs.nx2 > 1) ? (indcs.nx2 + 2 * ng) : 1;
  const int n3 = (indcs.nx3 > 1) ? (indcs.nx3 + 2 * ng) : 1;
  const int nmb1 = pmbp->nmb_thispack - 1;

  par_for("gr_visc_bench_mink", DevExeSpace(), 0, nmb1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    adm.alpha(m, k, j, i) = 1.0;
    adm.beta_u(m, 0, k, j, i) = 0.0;
    adm.beta_u(m, 1, k, j, i) = 0.0;
    adm.beta_u(m, 2, k, j, i) = 0.0;
    adm.psi4(m, k, j, i) = 1.0;
    for (int a = 0; a < 3; ++a) {
      for (int b = a; b < 3; ++b) {
        adm.g_dd(m, a, b, k, j, i) = (a == b) ? 1.0 : 0.0;
        adm.vK_dd(m, a, b, k, j, i) = 0.0;
      }
    }
  });
}

enum BenchTestID {
  kShearWave = 0,
  kShearGauss = 1,
  kSoundWave = 2,
  kShockTube = 3,
  kTaylorGreen = 4,
  kKHTurb = 5
};

}  // namespace

void ProblemGenerator::GRViscBench(ParameterInput *pin, const bool restart) {
  MeshBlockPack *pmbp = pmy_mesh_->pmb_pack;
  if (pmbp->pmhd == nullptr || pmbp->padm == nullptr || pmbp->pdyngr == nullptr) {
    std::cout << "### FATAL ERROR in gr_visc_bench.cpp: requires <mhd> and <adm> (DynGRMHD)\n";
    std::exit(EXIT_FAILURE);
  }

  pmbp->padm->SetADMVariables = &SetADMVariablesMinkowski;
  pmbp->padm->SetADMVariables(pmbp);
  if (restart) return;

  const std::string test_str = pin->GetOrAddString("problem", "test_id", "shear_wave");
  BenchTestID tid = kShearWave;
  if (test_str == "shear_wave") {
    tid = kShearWave;
  } else if (test_str == "shear_gauss") {
    tid = kShearGauss;
  } else if (test_str == "sound_wave") {
    tid = kSoundWave;
  } else if (test_str == "shock_tube") {
    tid = kShockTube;
  } else if (test_str == "taylor_green") {
    tid = kTaylorGreen;
  } else if (test_str == "kh_turb") {
    tid = kKHTurb;
  } else {
    std::cout << "### FATAL ERROR in gr_visc_bench.cpp: unknown test_id=" << test_str << "\n";
    std::exit(EXIT_FAILURE);
  }

  const Real rho0 = pin->GetOrAddReal("problem", "rho0", 1.0);
  const Real p0 = pin->GetOrAddReal("problem", "p0", 1.0);
  const Real amp = pin->GetOrAddReal("problem", "amp", 1.0e-4);
  const Real v0 = pin->GetOrAddReal("problem", "v0", 0.1);
  const Real t0_g = pin->GetOrAddReal("problem", "t0", 1.0);
  const Real xshock = pin->GetOrAddReal("problem", "xshock", 0.0);
  const Real dl = pin->GetOrAddReal("problem", "dl", 4.0);
  const Real pl = pin->GetOrAddReal("problem", "pl", 1.0);
  const Real vl = pin->GetOrAddReal("problem", "vl", 0.0);
  const Real dr = pin->GetOrAddReal("problem", "dr", 1.0);
  const Real pr = pin->GetOrAddReal("problem", "pr", 0.1);
  const Real vr = pin->GetOrAddReal("problem", "vr", 0.0);
  const Real drho_kh = pin->GetOrAddReal("problem", "drho_kh", 0.25);
  const Real a_sh = pin->GetOrAddReal("problem", "a_sh", 0.025);
  const Real sig_y = pin->GetOrAddReal("problem", "sig_y", 0.05);
  const Real gamma_adi = pin->GetReal("mhd", "gamma");
  const Real Lx = pmy_mesh_->mesh_size.x1max - pmy_mesh_->mesh_size.x1min;
  const Real Ly = pmy_mesh_->mesh_size.x2max - pmy_mesh_->mesh_size.x2min;
  const Real kx = 2.0 * M_PI / fmax(Lx, 1.0e-12);
  const Real ky = 2.0 * M_PI / fmax(Ly, 1.0e-12);

  const bool has_visc = pmbp->pdyngr->HasViscIS();
  const dyngr::GRViscISParams visc_is = pmbp->pdyngr->GetViscISParams();
  const int nmhd = pmbp->pmhd->nmhd;
  const int nscal = pmbp->pmhd->nscalars;

  // Exact linear parameters for shear_wave / sound_wave / taylor_green
  const Real h0 = 1.0 + (gamma_adi / (gamma_adi - 1.0)) * (p0 / fmax(rho0, 1.0e-30));
  const Real cs0 = sqrt(gamma_adi * p0 / fmax(rho0 * h0, 1.0e-30));
  const Real nu_val = visc_is.visc_nu0;
  if (has_visc && visc_is.zeta_const <= 0.0) {
    std::cout << "### FATAL ERROR in gr_visc_bench.cpp: gr_visc_is=true requires visc_zeta_const > 0\n";
    std::exit(EXIT_FAILURE);
  }
  const Real zeta_val = visc_is.zeta_const;
  Real gamma_d = nu_val * kx * kx;
  if (has_visc && zeta_val > 4.0 * nu_val * kx * kx) {
    gamma_d = 0.5 * zeta_val * (1.0 - sqrt(1.0 - 4.0 * nu_val * kx * kx / zeta_val));
  }
  const Real k2_tg = kx * kx + ky * ky;
  Real gamma_tg = nu_val * k2_tg;
  if (has_visc && zeta_val > 4.0 * nu_val * k2_tg) {
    gamma_tg = 0.5 * zeta_val * (1.0 - sqrt(1.0 - 4.0 * nu_val * k2_tg / zeta_val));
  }

  auto &indcs = pmy_mesh_->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmbp->nmb_thispack - 1;
  auto &size = pmbp->pmb->mb_size;
  auto &w0 = pmbp->pmhd->w0;
  auto &b0 = pmbp->pmhd->b0;
  auto &bcc0 = pmbp->pmhd->bcc0;

  // Zero magnetic fields everywhere (pure relativistic viscous hydrodynamics)
  Kokkos::deep_copy(b0.x1f, 0.0);
  Kokkos::deep_copy(b0.x2f, 0.0);
  Kokkos::deep_copy(b0.x3f, 0.0);
  Kokkos::deep_copy(bcc0, 0.0);

  par_for("gr_visc_bench_init", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real x = CellCenterX(i - is, indcs.nx1, size.d_view(m).x1min, size.d_view(m).x1max);
    const Real y = (indcs.nx2 > 1)
        ? CellCenterX(j - js, indcs.nx2, size.d_view(m).x2min, size.d_view(m).x2max) : 0.0;

    Real rho = rho0;
    Real press = p0;
    Real vx = 0.0, vy = 0.0, vz = 0.0;
    Real tau_xy_init = 0.0;
    Real tau_diag_init = 0.0;

    if (tid == kShearWave) {
      vy = amp * sin(kx * x);
      if (has_visc && zeta_val > gamma_d) {
        tau_xy_init = (zeta_val / (zeta_val - gamma_d)) * amp * kx * cos(kx * x);
      }
    } else if (tid == kShearGauss) {
      const Real denom = fmax(4.0 * nu_val * t0_g, 1.0e-12);
      vy = v0 * exp(-(x * x) / denom);
      // Initial Navier-Stokes shear tau_xy = d_x u_y so spreading starts cleanly
      if (has_visc) {
        const Real W_g = 1.0 / sqrt(fmax(1.0 - vy * vy, 1.0e-12));
        const Real dvydx = vy * (-2.0 * x / denom);
        tau_xy_init = W_g * W_g * W_g * dvydx;
      }
    } else if (tid == kSoundWave) {
      const Real c = cos(kx * x);
      rho = rho0 * (1.0 + amp * c);
      press = p0 * (1.0 + gamma_adi * amp * c);
      vx = cs0 * amp * c;
    } else if (tid == kShockTube) {
      if (x < xshock) {
        rho = dl;
        press = pl;
        vx = vl;
      } else {
        rho = dr;
        press = pr;
        vx = vr;
      }
    } else if (tid == kTaylorGreen) {
      vx = v0 * sin(kx * x) * cos(ky * y);
      vy = -v0 * cos(kx * x) * sin(ky * y);
      press = p0 + 0.25 * rho0 * h0 * v0 * v0 * (cos(2.0 * kx * x) + cos(2.0 * ky * y));
      if (has_visc && zeta_val > gamma_tg) {
        tau_diag_init = (zeta_val / (zeta_val - gamma_tg)) *
                        2.0 * kx * v0 * cos(kx * x) * cos(ky * y);
      }
    } else if (tid == kKHTurb) {
      // Smooth periodic double shear layer on y in [0, 1] (tiled periodically if Ly > 1)
      const Real y_mod = y - floor(y);
      const Real x_mod = x - floor(x);
      const Real s1 = tanh((y_mod - 0.25) / a_sh);
      const Real s2 = tanh((y_mod - 0.75) / a_sh);
      const Real prof = s1 - s2 - 1.0;  // +1 for y in (0.25, 0.75), -1 outside
      vx = v0 * prof;
      rho = rho0 + drho_kh * prof;
      press = p0;
      const Real dy1 = y_mod - 0.25;
      const Real dy2 = y_mod - 0.75;
      const Real env = exp(-0.5 * (dy1 * dy1) / (sig_y * sig_y)) +
                       exp(-0.5 * (dy2 * dy2) / (sig_y * sig_y));
      Real pert = 0.0;
      for (int mode = 1; mode <= 4; ++mode) {
        const Real fm = static_cast<Real>(mode);
        pert += (1.0 / fm) * sin(2.0 * M_PI * fm * x_mod + 0.7 * fm * fm);
      }
      vy = amp * pert * env;
    }

    const Real vsq = vx * vx + vy * vy + vz * vz;
    const Real W = 1.0 / sqrt(fmax(1.0 - vsq, 1.0e-12));
    const Real ux = W * vx;
    const Real uy = W * vy;
    const Real uz = W * vz;

    w0(m, IDN, k, j, i) = rho;
    w0(m, IVX, k, j, i) = ux;
    w0(m, IVY, k, j, i) = uy;
    w0(m, IVZ, k, j, i) = uz;
    w0(m, IPR, k, j, i) = press;

    for (int s = 0; s < nscal; ++s) {
      w0(m, nmhd + s, k, j, i) = 0.0;
    }
    if (has_visc) {
      Real nu_l = 0.0, zeta_l = 0.0, dz_l[3] = {0.0, 0.0, 0.0}, wh_l = 0.0;
      dyngr::EvalNuZetaAndGrad(visc_is, x, y, 0.0, nu_l, zeta_l, dz_l, wh_l);
      const Real u_d[3] = {ux, uy, uz};
      Real T_dd[3][3];
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          T_dd[a][b] = -zeta_l * (((a == b) ? 1.0 : 0.0) + u_d[a] * u_d[b]);
        }
      }
      T_dd[0][0] += tau_diag_init;
      T_dd[1][1] -= tau_diag_init;
      T_dd[0][1] += tau_xy_init;
      T_dd[1][0] += tau_xy_init;
      Real T_sc[6];
      dyngr::PackAuxTensor(visc_is.is_2d, T_dd, T_sc);
      const int nvisc = visc_is.is_2d ? 4 : 6;
      for (int s = 0; s < nvisc; ++s) {
        w0(m, nmhd + visc_is.scal_offset + s, k, j, i) = T_sc[s];
      }
    }
  });

  pmbp->pdyngr->PrimToConInit(is, ie, js, je, ks, ke);
}
