//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file var_benchmarks.cpp
//! \brief Production problem generator suite for Variational NRPIC 8-GPU benchmarks:
//!   - wu_most_kerr    : WM-1 Kerr geodesics (a=0.9M, 3 Wu & Most orbits + ensemble)
//!   - wu_most_os      : WM-2 Oppenheimer-Snyder spherical dust collapse (lattice & MC)
//!   - wu_most_prolate : WM-3 Cold prolate spheroid collapse (e=0.9, symmetric draws)
//!   - wu_most_st      : WM-4 Shapiro-Teukolsky monoenergetic clusters (exact ODE + 5D
//!                       stratified/MC sampler for arbitrary y_c)
//!   - wu_most_jeans   : WM-5 Jeans binary collapse inside stable cluster envelope
//!                       (with smeared Bowen-York K_ij via nrpic_clump_curvature.hpp)
//!   - sidm_3d         : 3D randomized-IC relativistic SIDM gravothermal collapse
//!                       (SIDM-3D-A y_c=0.780 & SIDM-3D-B y_c=0.819; time_sym_triaxial
//!                       and rotating_clumps modes; triaxial + quantile + H-theorem diag)
//!   - emri_variational: EMRI back-reaction (Brill-Lindquist BH + compact secondary with
//!                       variational_itd, picard_glrk, C^4 puncture hook)
//!   - boltzmann_ap_test: Direct GPU verification of MaxEntropyAwStepT across stiffness
//!                       dt/tau_R in [1e-4, 1e6] for massive (eps=1) & null (eps=0)

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <string>
#include <unistd.h>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "outputs/outputs.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "z4c/z4c.hpp"
#include "z4c/z4c_amr.hpp"
#include "z4c/tmunu.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_metrics.hpp"
#include "particles/nrpic_mpi.hpp"
#include "particles/nrpic_boltzmann_ap.hpp"
#include "pgen/pgen.hpp"
#include "pgen/nrpic/nrpic_clump_curvature.hpp"
// last: fastflow.hpp defines NDIM which collides with Tmunu::NDIM
#include "z4c/fastflow.hpp"

namespace {

[[noreturn]] void BenchFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in var_benchmarks.cpp" << std::endl << msg << std::endl;
#if MPI_PARALLEL_ENABLED
  MPI_Abort(MPI_COMM_WORLD, 1);
#endif
  std::exit(EXIT_FAILURE);
}

struct BenchParticle {
  Real x[3];
  Real u[3];
  Real m;
  int sp;
};

struct BenchDiagState {
  bool configured = false;
  std::string bench;
  std::string fname;
  Real rho0_ref = 1.0;
  Real r0_iso = 1.0;
  Real bh_mass = 1.0;
  Real bh_spin = 0.0;
  int punc_tag = 0;
  Real tau_c = 0.0;
  Real last_time = 0.0;
  Real last_alpha_c = 1.0;
};

BenchDiagState g_bench;

//----------------------------------------------------------------------------------------
//! \struct StClusterTable
//! \brief Exact radial equilibrium solution of the Shapiro-Teukolsky monoenergetic
//! cluster f(E) = K delta(E - E0) parameterized by central potential ratio y_c in (0, 1).

struct StClusterTable {
  Real yc = 0.819;
  Real M_adm = 1.0;
  Real M_rest = 1.0;
  Real R_areal = 10.0;
  Real rbar_surf = 9.0;
  Real E0 = 0.9;
  Real z_c = 0.2;
  Real alpha_c = 0.8;
  Real psi_c = 1.1;
  Real rho_c = 1.0e-3;
  std::vector<Real> rbar;      // isotropic radius [0 .. rbar_surf]
  std::vector<Real> r_areal;   // areal radius
  std::vector<Real> y;         // potential ratio y in [yc, 1]
  std::vector<Real> psi;       // conformal factor sqrt(r_areal / rbar)
  std::vector<Real> alpha;     // lapse sqrt((1 - 2M/R) y)
  std::vector<Real> cdf_m0;    // normalized rest-mass CDF in [0, 1]
};

inline void StRhs(const Real x, const Real y, const Real v, const Real yc,
                  const Real zeta, Real &dy, Real &dv, Real &dv0) {
  if (y >= 1.0 || y <= 0.0) {
    dy = 0.0; dv = 0.0; dv0 = 0.0;
    return;
  }
  const Real num = 1.0 / y - 1.0;
  const Real den = 1.0 / yc - 1.0;
  const Real ratio = (num > 0.0) ? (num / den) : 0.0;
  const Real srat = std::sqrt(ratio);
  const Real yrat = y / yc;
  const Real rbar_rho = std::pow(yrat, -1.5) * srat;
  const Real rbar_rho0 = std::sqrt(yc) * (1.0 / yrat) * srat;
  const Real rbar_P = std::pow(yrat, -0.5) * ratio * srat;
  const Real f_m = (x > 1.0e-12) ? (1.0 - 2.0 * zeta * v / x) : 1.0;
  const Real f_safe = std::max(f_m, 1.0e-12);
  if (x > 1.0e-12) {
    dy = 2.0 * zeta * (y / (x * x)) * (v + zeta * x * x * x * rbar_P) / f_safe;
  } else {
    dy = 2.0 * zeta * y * (1.0 / 3.0 + zeta * rbar_P) * x;
  }
  dv = x * x * rbar_rho;
  dv0 = x * x * rbar_rho0 / std::sqrt(f_safe);
}

StClusterTable SolveShapiroTeukolsky(const Real yc, const Real M_target) {
  if (!(yc > 0.05 && yc < 0.999)) {
    BenchFatal("Shapiro-Teukolsky y_c must lie in (0.05, 0.999)");
  }
  const Real zeta = (1.0 - yc) / 3.0;
  const Real dx = 1.0e-3;
  std::vector<Real> xv, yv, vv, v0v;
  xv.reserve(20000); yv.reserve(20000); vv.reserve(20000); v0v.reserve(20000);

  Real x = 0.0, y = yc, v = 0.0, v0 = 0.0;
  xv.push_back(x); yv.push_back(y); vv.push_back(v); v0v.push_back(v0);

  // Small-x analytic Taylor step
  const Real x1 = dx;
  y = yc + zeta * yc * (1.0 / 3.0 + zeta) * x1 * x1;
  v = x1 * x1 * x1 / 3.0;
  v0 = std::sqrt(yc) * x1 * x1 * x1 / 3.0;
  x = x1;
  xv.push_back(x); yv.push_back(y); vv.push_back(v); v0v.push_back(v0);

  // RK4 outward to surface y(x_s) = 1
  for (int step = 0; step < 200000; ++step) {
    Real k1y, k1v, k1v0, k2y, k2v, k2v0, k3y, k3v, k3v0, k4y, k4v, k4v0;
    StRhs(x, y, v, yc, zeta, k1y, k1v, k1v0);
    if (y + dx * k1y >= 1.0) {
      // Exact bisection to hit y = 1.0 cleanly
      Real h_lo = 0.0, h_hi = dx;
      for (int b = 0; b < 50; ++b) {
        const Real hm = 0.5 * (h_lo + h_hi);
        Real t1y, t1v, t1v0, t2y, t2v, t2v0, t3y, t3v, t3v0, t4y, t4v, t4v0;
        StRhs(x, y, v, yc, zeta, t1y, t1v, t1v0);
        StRhs(x + 0.5*hm, std::min(1.0, y + 0.5*hm*t1y), v + 0.5*hm*t1v, yc, zeta, t2y, t2v, t2v0);
        StRhs(x + 0.5*hm, std::min(1.0, y + 0.5*hm*t2y), v + 0.5*hm*t2v, yc, zeta, t3y, t3v, t3v0);
        StRhs(x + hm, std::min(1.0, y + hm*t3y), v + hm*t3v, yc, zeta, t4y, t4v, t4v0);
        const Real yn = y + (hm / 6.0) * (t1y + 2.0*t2y + 2.0*t3y + t4y);
        if (yn < 1.0) h_lo = hm; else h_hi = hm;
      }
      const Real h = h_lo;
      StRhs(x, y, v, yc, zeta, k1y, k1v, k1v0);
      StRhs(x + 0.5*h, std::min(1.0, y + 0.5*h*k1y), v + 0.5*h*k1v, yc, zeta, k2y, k2v, k2v0);
      StRhs(x + 0.5*h, std::min(1.0, y + 0.5*h*k2y), v + 0.5*h*k2v, yc, zeta, k3y, k3v, k3v0);
      StRhs(x + h, std::min(1.0, y + h*k3y), v + h*k3v, yc, zeta, k4y, k4v, k4v0);
      x += h;
      y = 1.0;
      v += (h / 6.0) * (k1v + 2.0*k2v + 2.0*k3v + k4v);
      v0 += (h / 6.0) * (k1v0 + 2.0*k2v0 + 2.0*k3v0 + k4v0);
      xv.push_back(x); yv.push_back(y); vv.push_back(v); v0v.push_back(v0);
      break;
    }
    StRhs(x + 0.5*dx, y + 0.5*dx*k1y, v + 0.5*dx*k1v, yc, zeta, k2y, k2v, k2v0);
    StRhs(x + 0.5*dx, y + 0.5*dx*k2y, v + 0.5*dx*k2v, yc, zeta, k3y, k3v, k3v0);
    StRhs(x + dx, y + dx*k3y, v + dx*k3v, yc, zeta, k4y, k4v, k4v0);
    x += dx;
    y += (dx / 6.0) * (k1y + 2.0*k2y + 2.0*k3y + k4y);
    v += (dx / 6.0) * (k1v + 2.0*k2v + 2.0*k3v + k4v);
    v0 += (dx / 6.0) * (k1v0 + 2.0*k2v0 + 2.0*k3v0 + k4v0);
    if (y >= 1.0) { y = 1.0; }
    xv.push_back(x); yv.push_back(y); vv.push_back(v); v0v.push_back(v0);
    if (y >= 1.0) break;
  }

  const int n = static_cast<int>(xv.size());
  const Real xs = xv.back();
  const Real vs = vv.back();
  const Real v0s = v0v.back();
  const Real scale_r = M_target / (zeta * vs);  // r_areal = scale_r * x
  const Real R = scale_r * xs;
  const Real comp = M_target / R;
  const Real sqrt_fext = std::sqrt(std::max(1.0 - 2.0 * comp, 1.0e-12));
  const Real rbar_s = 0.5 * R * (1.0 - comp + sqrt_fext);

  // Nonsingular backward integral for isotropic coordinate map:
  //   rbar(x) / r_areal(x) = (rbar_s / R) * exp(int_x^{xs} (1 - (1 - 2*zeta*v/x')^{-1/2})/x' dx')
  std::vector<Real> g_int(n, 0.0);
  auto integ_fn = [&](const int k) -> Real {
    const Real xk = xv[k];
    if (xk < 1.0e-12) return 0.0;
    const Real fm = std::max(1.0 - 2.0 * zeta * vv[k] / xk, 1.0e-12);
    return (1.0 - 1.0 / std::sqrt(fm)) / xk;
  };
  for (int k = n - 2; k >= 0; --k) {
    const Real d = xv[k + 1] - xv[k];
    g_int[k] = g_int[k + 1] + 0.5 * (integ_fn(k) + integ_fn(k + 1)) * d;
  }

  StClusterTable tab;
  tab.yc = yc;
  tab.M_adm = M_target;
  tab.M_rest = M_target * (v0s / vs);
  tab.R_areal = R;
  tab.rbar_surf = rbar_s;
  tab.E0 = sqrt_fext;
  tab.alpha_c = std::sqrt(yc) * sqrt_fext;
  tab.z_c = 1.0 / tab.alpha_c - 1.0;
  tab.rho_c = zeta / (4.0 * M_PI * scale_r * scale_r);

  tab.rbar.resize(n);
  tab.r_areal.resize(n);
  tab.y.resize(n);
  tab.psi.resize(n);
  tab.alpha.resize(n);
  tab.cdf_m0.resize(n);
  for (int k = 0; k < n; ++k) {
    const Real ra = scale_r * xv[k];
    const Real ratio_iso = (rbar_s / R) * std::exp(g_int[k]);
    tab.r_areal[k] = ra;
    tab.rbar[k] = ra * ratio_iso;
    tab.y[k] = yv[k];
    tab.psi[k] = 1.0 / std::sqrt(ratio_iso);
    tab.alpha[k] = std::sqrt(yv[k]) * sqrt_fext;
    tab.cdf_m0[k] = (v0s > 0.0) ? (v0v[k] / v0s) : 0.0;
  }
  tab.psi_c = tab.psi[0];
  tab.cdf_m0[0] = 0.0;
  tab.cdf_m0.back() = 1.0;

  if (global_variable::my_rank == 0) {
    std::cout << "VAR_BENCH ST cluster y_c=" << yc
              << " M=" << tab.M_adm << " M0=" << tab.M_rest
              << " R/M=" << (tab.R_areal / tab.M_adm)
              << " rbar_s=" << tab.rbar_surf
              << " z_c=" << tab.z_c << " alpha_c=" << tab.alpha_c
              << " psi_c=" << tab.psi_c << std::endl;
  }
  return tab;
}

inline Real InterpSorted(const std::vector<Real> &xs, const std::vector<Real> &ys,
                         const Real x) {
  if (x <= xs.front()) return ys.front();
  if (x >= xs.back()) return ys.back();
  auto it = std::lower_bound(xs.begin(), xs.end(), x);
  const std::size_t hi = static_cast<std::size_t>(it - xs.begin());
  const std::size_t lo = (hi > 0) ? (hi - 1) : 0;
  const Real dx = xs[hi] - xs[lo];
  const Real t = (dx > 0.0) ? ((x - xs[lo]) / dx) : 0.0;
  return (1.0 - t) * ys[lo] + t * ys[hi];
}

//----------------------------------------------------------------------------------------
//! \fn SpheroidPotentialU
//! \brief Exact Newtonian potential u = -Phi_N of uniform prolate spheroid (a < b along z)
//! with conformal ADM mass M (matches nrpic_cf.cpp comp_type = spheroid).

KOKKOS_INLINE_FUNCTION
Real SpheroidPotentialU(const Real x, const Real y, const Real z,
                        const Real a, const Real b, const Real M) {
  const Real a2 = a * a, b2 = b * b;
  const Real f = Kokkos::sqrt(b2 - a2);
  const Real R2 = x * x + y * y, z2 = z * z;
  Real lam = 0.0;
  if (R2 / a2 + z2 / b2 > 1.0) {
    const Real B = a2 + b2 - R2 - z2;
    const Real C = a2 * b2 - R2 * b2 - z2 * a2;
    lam = 0.5 * (-B + Kokkos::sqrt(B * B - 4.0 * C));
  }
  const Real s = Kokkos::sqrt(b2 + lam);
  const Real lg = Kokkos::log((s + f) / (s - f));
  const Real i0 = lg / f;
  const Real i1 = s / (f * f * (a2 + lam)) - 0.5 * lg / (f * f * f);
  const Real i3 = lg / (f * f * f) - 2.0 / (f * f * s);
  return 0.375 * M * (i0 - R2 * i1 - z2 * i3);
}

//----------------------------------------------------------------------------------------
//! \fn UploadBenchParticlesRank0
//! \brief Uploads generated particles on rank 0; NrpicInitializeSources migrates across MPI.

void UploadBenchParticlesRank0(MeshBlockPack *pmbp, const std::vector<BenchParticle> &recs) {
  particles::Particles *pp = pmbp->ppart;
  if (pp == nullptr) return;
  if (pp->nr_multirank && global_variable::my_rank != 0) {
    pp->SetNumberOfParticles(0);
    return;
  }
  const int np = static_cast<int>(recs.size());
  pp->SetNumberOfParticles(np);
  if (np == 0) return;
  HostArray2D<Real> rh("rh_vbench", pp->nrdata, np);
  HostArray2D<int>  ih("ih_vbench", pp->nidata, np);
  const int gids = pmbp->gids;
  for (int p = 0; p < np; ++p) {
    rh(IPX, p) = recs[p].x[0];
    rh(IPY, p) = recs[p].x[1];
    rh(IPZ, p) = recs[p].x[2];
    rh(IPVX, p) = recs[p].u[0];
    rh(IPVY, p) = recs[p].u[1];
    rh(IPVZ, p) = recs[p].u[2];
    rh(IPM, p) = recs[p].m;
    rh(IPTAU, p) = 0.0;
    if (pp->nrdata > IPQ) { rh(IPQ, p) = 0.0; }
    ih(PGID, p) = gids;
    ih(PTAG, p) = p;
    ih(PSP, p) = recs[p].sp;
    ih(PPERI, p) = 0;
  }
  Kokkos::deep_copy(pp->prtcl_rdata, rh);
  Kokkos::deep_copy(pp->prtcl_idata, ih);
}

//----------------------------------------------------------------------------------------
//! \fn SampleStParticles
//! \brief Samples N_p particles from an ST cluster via 5D stratified sampling (Wu & Most
//! Eqs. 1121-1128) or equal-mass Monte Carlo, with optional radial velocity kick / triaxial
//! or quadrupole-shear / rotation perturbations.

void SampleStParticles(const StClusterTable &st, const int np, const bool stratified,
                       const std::uint64_t seed, const Real mass_scale,
                       const Real radial_kick_frac, const Real eps_rot,
                       const Real eps_quad, const Real triax_d1, const Real triax_d2,
                       const std::function<Real(Real, Real, Real)> &psi_eval,
                       const int sp_id, std::vector<BenchParticle> &out) {
  if (np <= 0) return;
  std::mt19937_64 rng(seed);
  std::uniform_real_distribution<Real> u01(0.0, 1.0);
  std::normal_distribution<Real> g01(0.0, 1.0);

  // Quadrupole random coefficients c_{2m} for rotating_clumps mode
  Real c2m[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
  if (eps_quad != 0.0) {
    for (int m = 0; m < 5; ++m) { c2m[m] = g01(rng); }
  }
  const Real nrot[3] = {0.0, 0.0, 1.0};
  const Real Rs = 4.0;

  std::vector<int> perm[5];
  if (stratified) {
    for (int d = 0; d < 5; ++d) {
      perm[d].resize(static_cast<std::size_t>(np));
      std::iota(perm[d].begin(), perm[d].end(), 0);
      std::shuffle(perm[d].begin(), perm[d].end(), rng);
    }
  }

  const Real mp = mass_scale * st.M_rest / static_cast<Real>(np);
  const Real inv_np = 1.0 / static_cast<Real>(np);
  const Real sx = 1.0 + triax_d1;
  const Real sy = 1.0 + triax_d2;
  const Real sz = 1.0 - triax_d1 - triax_d2;

  for (int a = 0; a < np; ++a) {
    Real U[5];
    for (int d = 0; d < 5; ++d) {
      if (stratified) {
        U[d] = (static_cast<Real>(perm[d][a]) + u01(rng)) * inv_np;
      } else {
        U[d] = u01(rng);
      }
      U[d] = std::max(static_cast<Real>(1.0e-12), std::min(static_cast<Real>(1.0 - 1.0e-12), U[d]));
    }
    const Real rbar = InterpSorted(st.cdf_m0, st.rbar, U[0]);
    const Real cth = 2.0 * U[1] - 1.0;
    const Real sth = std::sqrt(std::max(0.0, 1.0 - cth * cth));
    const Real phi = 2.0 * M_PI * U[2];
    const Real x = rbar * sth * std::cos(phi);
    const Real y = rbar * sth * std::sin(phi);
    const Real z = rbar * cth;

    const Real y_loc = InterpSorted(st.rbar, st.y, rbar);
    const Real qmag = std::sqrt(std::max(0.0, 1.0 / y_loc - 1.0));
    const Real cp = 2.0 * U[3] - 1.0;
    const Real sp = std::sqrt(std::max(0.0, 1.0 - cp * cp));
    const Real vp = 2.0 * M_PI * U[4];
    Real qh[3] = {
      qmag * sp * std::cos(vp),
      qmag * sp * std::sin(vp),
      qmag * cp
    };

    // Optional triaxial velocity anisotropy preserving exact |qh| (keeps W & H exact!)
    if (triax_d1 != 0.0 || triax_d2 != 0.0) {
      qh[0] *= sx; qh[1] *= sy; qh[2] *= sz;
      const Real qn = std::sqrt(qh[0]*qh[0] + qh[1]*qh[1] + qh[2]*qh[2]);
      if (qn > 1.0e-15) {
        const Real fac = qmag / qn;
        qh[0] *= fac; qh[1] *= fac; qh[2] *= fac;
      }
    }

    // Optional coherent inward radial velocity kick (WM-4a stability scan)
    if (radial_kick_frac != 0.0 && rbar > 1.0e-12) {
      const Real kick = radial_kick_frac * qmag;
      qh[0] -= kick * (x / rbar);
      qh[1] -= kick * (y / rbar);
      qh[2] -= kick * (z / rbar);
    }

    // Optional divergence-free weak rotation + 3D quadrupole toroidal shear (SIDM-3D)
    if (eps_rot != 0.0 || eps_quad != 0.0) {
      const Real r2 = x*x + y*y + z*z;
      const Real env = std::exp(-0.5 * r2 / (Rs * Rs));
      if (eps_rot != 0.0) {
        qh[0] += eps_rot * (nrot[1]*z - nrot[2]*y) * (env / Rs);
        qh[1] += eps_rot * (nrot[2]*x - nrot[0]*z) * (env / Rs);
        qh[2] += eps_rot * (nrot[0]*y - nrot[1]*x) * (env / Rs);
      }
      if (eps_quad != 0.0 && rbar > 1.0e-10) {
        // Real toroidal vector spherical harmonics r x grad Y_{2m} (divergence-free!)
        const Real inv_r2 = 1.0 / (rbar * rbar);
        // grad(xy) = (y,x,0), grad(yz)=(0,z,y), grad(zx)=(z,0,x), grad(x^2-y^2)=(2x,-2y,0), grad(3z^2-r^2)=(-2x,-2y,4z)
        const Real g[5][3] = {
          {y, x, 0.0},
          {0.0, z, y},
          {z, 0.0, x},
          {2.0*x, -2.0*y, 0.0},
          {-2.0*x, -2.0*y, 4.0*z}
        };
        const Real amp = eps_quad * env * inv_r2 / Rs;
        for (int m = 0; m < 5; ++m) {
          const Real rx_g[3] = {
            y * g[m][2] - z * g[m][1],
            z * g[m][0] - x * g[m][2],
            x * g[m][1] - y * g[m][0]
          };
          qh[0] += amp * c2m[m] * rx_g[0];
          qh[1] += amp * c2m[m] * rx_g[1];
          qh[2] += amp * c2m[m] * rx_g[2];
        }
      }
    }

    const Real psi_loc = psi_eval(x, y, z);
    const Real psi2 = psi_loc * psi_loc;
    BenchParticle bp;
    bp.x[0] = x; bp.x[1] = y; bp.x[2] = z;
    bp.u[0] = psi2 * qh[0];
    bp.u[1] = psi2 * qh[1];
    bp.u[2] = psi2 * qh[2];
    bp.m = mp;
    bp.sp = sp_id;
    out.push_back(bp);
  }
}

//----------------------------------------------------------------------------------------
//! \fn VarBenchHistory
//! \brief Comprehensive MPI-safe history diagnostics (<basename>.bench.hst) tailored to
//! Wu & Most, SIDM-3D, and EMRI benchmarks.

void VarBenchHistory(HistoryData *pdata, Mesh *pm) {
  if (pdata != nullptr) {
    pdata->nhist = 1;
    pdata->label[0] = "var_bench";
    pdata->hdata[0] = 0.0;
  }
  if (!g_bench.configured || pm == nullptr || pm->pmb_pack == nullptr) return;
  MeshBlockPack *pmbp = pm->pmb_pack;
  particles::Particles *pp = pmbp->ppart;
  z4c::Z4c *pz4c = pmbp->pz4c;
  auto &indcs = pm->mb_indcs;
  auto sz = pmbp->pmb->mb_size.d_view;
  const int nmb = pmbp->nmb_thispack;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int ncell = nmb * nx3 * nx2 * nx1;

  // Central lapse, central energy density, and Z4c constraint L2 norms
  Real alpha_c = 1.0, rho_c = 0.0, min_r2 = 1.0e300;
  Real sum_h2 = 0.0, sum_m2 = 0.0, sum_vol = 0.0;
  if (pz4c != nullptr && ncell > 0) {
    auto ucon = pz4c->u_con;
    const int ih = z4c::Z4c::I_CON_H;
    const int im = z4c::Z4c::I_CON_M;
    const Real r_cut2 = 144.0;  // r < 12 M constraint region

    // Pass 1: find local minimum r^2 and integrate Z4c constraint L2 norms
    Kokkos::parallel_reduce("vbench_con_rmin", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
    KOKKOS_LAMBDA(const int idx, Real &lmin_r2, Real &lh, Real &lm, Real &lv) {
      const int m = idx / (nx3 * nx2 * nx1);
      int rem = idx - m * (nx3 * nx2 * nx1);
      const int k = ks + rem / (nx2 * nx1);
      rem -= (k - ks) * (nx2 * nx1);
      const int j = js + rem / nx1;
      const int i = is + rem - (j - js) * nx1;
      const Real x = CellCenterX(i - is, nx1, sz(m).x1min, sz(m).x1max);
      const Real y = CellCenterX(j - js, nx2, sz(m).x2min, sz(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, sz(m).x3min, sz(m).x3max);
      const Real r2 = x*x + y*y + z*z;
      if (r2 < lmin_r2) { lmin_r2 = r2; }
      if (r2 < r_cut2) {
        const Real vol = sz(m).dx1 * sz(m).dx2 * sz(m).dx3;
        const Real hv = ucon(m, ih, k, j, i);
        const Real mv = ucon(m, im, k, j, i);
        if (Kokkos::isfinite(hv) && Kokkos::isfinite(mv)) {
          lh += hv * hv * vol;
          lm += fabs(mv) * vol;
          lv += vol;
        }
      }
    }, Kokkos::Min<Real>(min_r2), Kokkos::Sum<Real>(sum_h2),
       Kokkos::Sum<Real>(sum_m2), Kokkos::Sum<Real>(sum_vol));
  }

  // Pass 2: global minimum r^2 across MPI ranks, then sum/average over EVERY cell
  // satisfying |r^2 - r_min^2| <= 1e-12 * max(1, r_min^2) so even-N 3D octant ties
  // are exactly MPI-rank-count invariant.
  Real gmin_r2 = min_r2;
  nrpic::MpiMin({&gmin_r2});
  Real cbuf[3] = {0.0, 0.0, 0.0};
  const Real tol_r2 = 1.0e-12 * std::max(Real(1.0), gmin_r2);
  if (pz4c != nullptr && ncell > 0 && gmin_r2 < 1.0e299 &&
      min_r2 <= gmin_r2 + tol_r2) {
    auto u0 = pz4c->u0;
    const bool has_tm = (pmbp->ptmunu != nullptr);
    DvceArray5D<Real> utm;
    if (has_tm) { utm = pmbp->ptmunu->u_tmunu; }
    const int ialp = z4c::Z4c::I_Z4C_ALPHA;
    const int ie_tm = Tmunu::I_Tmunu_E;
    Real lcnt = 0.0, lalp = 0.0, lrho = 0.0;
    Kokkos::parallel_reduce("vbench_center_avg", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
    KOKKOS_LAMBDA(const int idx, Real &sc, Real &sa, Real &sr) {
      const int m = idx / (nx3 * nx2 * nx1);
      int rem = idx - m * (nx3 * nx2 * nx1);
      const int k = ks + rem / (nx2 * nx1);
      rem -= (k - ks) * (nx2 * nx1);
      const int j = js + rem / nx1;
      const int i = is + rem - (j - js) * nx1;
      const Real x = CellCenterX(i - is, nx1, sz(m).x1min, sz(m).x1max);
      const Real y = CellCenterX(j - js, nx2, sz(m).x2min, sz(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, sz(m).x3min, sz(m).x3max);
      const Real r2 = x*x + y*y + z*z;
      if (fabs(r2 - gmin_r2) <= tol_r2) {
        sc += 1.0;
        sa += u0(m, ialp, k, j, i);
        sr += has_tm ? utm(m, ie_tm, k, j, i) : 0.0;
      }
    }, Kokkos::Sum<Real>(lcnt), Kokkos::Sum<Real>(lalp), Kokkos::Sum<Real>(lrho));
    cbuf[0] = lcnt;
    cbuf[1] = lalp;
    cbuf[2] = lrho;
  }
  nrpic::MpiSumArray(cbuf, 3);
  if (cbuf[0] > 0.5) {
    alpha_c = cbuf[1] / cbuf[0];
    rho_c   = cbuf[2] / cbuf[0];
  }
  nrpic::MpiSum({&sum_h2, &sum_m2, &sum_vol});
  const Real rms_H = (sum_vol > 0.0) ? std::sqrt(sum_h2 / sum_vol) : 0.0;
  const Real rms_M = (sum_vol > 0.0) ? std::sqrt(sum_m2 / sum_vol) : 0.0;

  if (pm->time > g_bench.last_time) {
    g_bench.tau_c += 0.5 * (alpha_c + g_bench.last_alpha_c) * (pm->time - g_bench.last_time);
  }
  g_bench.last_time = pm->time;
  g_bench.last_alpha_c = alpha_c;

  // Apparent horizon summary (first found horizon)
  int ah_found = 0;
  Real ah_m_irr = 0.0;
  if (pz4c != nullptr) {
    for (auto &pah : pz4c->pfastflow) {
      if (pah->ah_found) {
        ah_found = 1;
        if (std::isfinite(pah->ah_M_irr) && pah->ah_M_irr > 0.0) {
          ah_m_irr = pah->ah_M_irr;
        } else {
          const Real rmean = pah->MeanRadius();
          if (std::isfinite(rmean) && rmean > 0.0) {
            ah_m_irr = 0.5 * rmean;
          }
        }
        break;
      }
    }
  }

  // Particle-level diagnostics: active count, rest mass, quantiles r10..r90, quadrupole b/a, c/a, beta_anis
  long np_active = 0;
  Real m_active = 0.0;
  Real r_q[5] = {0.0, 0.0, 0.0, 0.0, 0.0};
  Real ba_ratio = 1.0, ca_ratio = 1.0, beta_anis = 0.0;
  Real sec_x[3] = {0.0, 0.0, 0.0}, sec_Lz = 0.0;

  if (pp != nullptr) {
    const int np = pp->nprtcl_thispack;
    Real lnp = 0.0, lm = 0.0;
    if (np > 0) {
      auto pr = pp->prtcl_rdata;
      auto pi = pp->prtcl_idata;
      Kokkos::parallel_reduce("vbench_pmass", Kokkos::RangePolicy<DevExeSpace>(0, np),
      KOKKOS_LAMBDA(const int p, Real &ln, Real &lmm) {
        if (pi(PGID, p) >= 0) { ln += 1.0; lmm += fmax(pr(IPM, p), 0.0); }
      }, Kokkos::Sum<Real>(lnp), Kokkos::Sum<Real>(lm));
    }
    nrpic::MpiSum({&lnp, &lm});
    np_active = static_cast<long>(lnp + 0.5);
    m_active = lm;

    // Mass-quantile radial bins (log-spaced in [0.05, 64]M) + quadrupole + velocity anisotropy
    constexpr int kNBin = 128;
    Real rbin[kNBin];
    for (int b = 0; b < kNBin; ++b) { rbin[b] = 0.0; }
    Real qmat[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
    Real vsig[3] = {0.0, 0.0, 0.0};  // vr2, vt2, weight
    if (np > 0 && (g_bench.bench == "sidm_3d" || g_bench.bench == "wu_most_st" ||
                   g_bench.bench == "wu_most_prolate" || g_bench.bench == "wu_most_jeans")) {
      DvceArray1D<Real> d_rbin("vb_rbin", kNBin);
      DvceArray1D<Real> d_q("vb_q", 9);
      Kokkos::deep_copy(DevExeSpace(), d_rbin, 0.0);
      Kokkos::deep_copy(DevExeSpace(), d_q, 0.0);
      auto pr = pp->prtcl_rdata;
      auto pi = pp->prtcl_idata;
      const Real log_rmin = std::log(0.05);
      const Real inv_dlog = static_cast<Real>(kNBin) / (std::log(64.0) - log_rmin);
      par_for("vbench_pstats", DevExeSpace(), 0, np - 1, KOKKOS_LAMBDA(const int p) {
        if (pi(PGID, p) < 0) return;
        const Real mp = pr(IPM, p);
        if (!(mp > 0.0)) return;
        const Real x = pr(IPX, p), y = pr(IPY, p), z = pr(IPZ, p);
        const Real r = Kokkos::sqrt(x*x + y*y + z*z);
        int b = (r > 0.05) ? static_cast<int>((Kokkos::log(r) - log_rmin) * inv_dlog) : 0;
        if (b < 0) b = 0;
        if (b >= kNBin) b = kNBin - 1;
        Kokkos::atomic_add(&d_rbin(b), mp);
        if (r < 12.0 && r > 1.0e-12) {
          Kokkos::atomic_add(&d_q(0), mp * x * x);
          Kokkos::atomic_add(&d_q(1), mp * x * y);
          Kokkos::atomic_add(&d_q(2), mp * x * z);
          Kokkos::atomic_add(&d_q(3), mp * y * y);
          Kokkos::atomic_add(&d_q(4), mp * y * z);
          Kokkos::atomic_add(&d_q(5), mp * z * z);
          const Real ux = pr(IPVX, p), uy = pr(IPVY, p), uz = pr(IPVZ, p);
          const Real ur = (x*ux + y*uy + z*uz) / r;
          const Real u2 = ux*ux + uy*uy + uz*uz;
          const Real ut2 = fmax(0.0, u2 - ur*ur);
          Kokkos::atomic_add(&d_q(6), mp * ur * ur);
          Kokkos::atomic_add(&d_q(7), mp * ut2);
          Kokkos::atomic_add(&d_q(8), mp);
        }
      });
      auto h_rbin = Kokkos::create_mirror_view_and_copy(HostMemSpace(), d_rbin);
      auto h_q    = Kokkos::create_mirror_view_and_copy(HostMemSpace(), d_q);
      for (int b = 0; b < kNBin; ++b) { rbin[b] = h_rbin(b); }
      for (int q = 0; q < 6; ++q) { qmat[q] = h_q(q); }
      vsig[0] = h_q(6); vsig[1] = h_q(7); vsig[2] = h_q(8);
    }
    nrpic::MpiSumArray(rbin, kNBin);
    nrpic::MpiSumArray(qmat, 6);
    nrpic::MpiSumArray(vsig, 3);
    Real msum = 0.0;
    for (int b = 0; b < kNBin; ++b) { msum += rbin[b]; }
    if (msum > 0.0) {
      const Real qs[5] = {0.10, 0.25, 0.50, 0.75, 0.90};
      const Real log_rmin = std::log(0.05);
      const Real dlog = (std::log(64.0) - log_rmin) / static_cast<Real>(kNBin);
      Real acc = 0.0;
      int qi = 0;
      for (int b = 0; b < kNBin && qi < 5; ++b) {
        const Real prev = acc;
        acc += rbin[b] / msum;
        while (qi < 5 && acc >= qs[qi]) {
          const Real frac = (acc > prev) ? ((qs[qi] - prev) / (acc - prev)) : 0.5;
          r_q[qi] = std::exp(log_rmin + (static_cast<Real>(b) + frac) * dlog);
          ++qi;
        }
      }
    }
    if (vsig[2] > 0.0 && vsig[0] > 1.0e-30) {
      beta_anis = 1.0 - 0.5 * (vsig[1] / vsig[0]);
    }
    const Real tr_q = qmat[0] + qmat[3] + qmat[5];
    if (tr_q > 1.0e-30) {
      Real Im[3][3] = {
        {qmat[0], qmat[1], qmat[2]},
        {qmat[1], qmat[3], qmat[4]},
        {qmat[2], qmat[4], qmat[5]}
      };
      Real eval[3], evec[3][3];
      nrpic::SymEig3(Im, evec, eval);
      // SymEig3 leaves eigenvalues unsorted; sort ascending: eval[0] <= eval[1] <= eval[2]
      if (eval[0] > eval[1]) { std::swap(eval[0], eval[1]); }
      if (eval[1] > eval[2]) { std::swap(eval[1], eval[2]); }
      if (eval[0] > eval[1]) { std::swap(eval[0], eval[1]); }
      if (eval[2] > 1.0e-30) {
        ba_ratio = std::sqrt(std::max(Real(0.0), eval[1] / eval[2]));
        ca_ratio = std::sqrt(std::max(Real(0.0), eval[0] / eval[2]));
      }
    }

    // EMRI / Kerr single-particle orbit tracker (tag == punc_tag)
    if (g_bench.bench == "emri_variational" || g_bench.bench == "wu_most_kerr") {
      Real sbuf[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
      if (np > 0) {
        auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), pp->prtcl_rdata);
        auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), pp->prtcl_idata);
        for (int p = 0; p < np; ++p) {
          if (ih(PGID, p) >= 0 && ih(PTAG, p) == g_bench.punc_tag) {
            sbuf[0] = 1.0;
            sbuf[1] = rh(IPX, p);
            sbuf[2] = rh(IPY, p);
            sbuf[3] = rh(IPZ, p);
            sbuf[4] = rh(IPX, p) * rh(IPVY, p) - rh(IPY, p) * rh(IPVX, p);
            sbuf[5] = std::sqrt(rh(IPVX, p)*rh(IPVX, p) + rh(IPVY, p)*rh(IPVY, p)
                                + rh(IPVZ, p)*rh(IPVZ, p));
            break;
          }
        }
      }
      nrpic::MpiSumArray(sbuf, 6);
      if (sbuf[0] > 0.5) {
        sec_x[0] = sbuf[1]; sec_x[1] = sbuf[2]; sec_x[2] = sbuf[3];
        sec_Lz = sbuf[4];
      }
    }
  }

  if (global_variable::my_rank == 0) {
    const bool new_file = (access(g_bench.fname.c_str(), F_OK) != 0);
    std::FILE *fp = std::fopen(g_bench.fname.c_str(), "a");
    if (fp != nullptr) {
      if (new_file) {
        std::fprintf(fp,
            "# 1:cycle 2:time 3:dt 4:alpha_c 5:tau_c 6:rho_c 7:rms_H 8:rms_M "
            "9:np_act 10:M_rest 11:r10 12:r25 13:r50 14:r75 15:r90 "
            "16:ba 17:ca 18:beta_anis 19:dS_coll 20:min_cell_dS "
            "21:max_rel_dE 22:max_rel_dP 23:ah_found 24:ah_M_irr "
            "25:sec_x 26:sec_y 27:sec_z 28:sec_Lz\n");
      }
      const Real dS  = (pp != nullptr) ? pp->coll_last_dS : 0.0;
      const Real mdS = (pp != nullptr) ? pp->coll_min_cell_dS : 0.0;
      const Real mdE = (pp != nullptr) ? pp->coll_max_rel_dE : 0.0;
      const Real mdP = (pp != nullptr) ? pp->coll_max_rel_dP : 0.0;
      std::fprintf(fp,
          "%d %.15e %.15e %.15e %.15e %.15e %.15e %.15e %ld %.15e "
          "%.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e "
          "%.15e %.15e %d %.15e %.15e %.15e %.15e %.15e\n",
          pm->ncycle, pm->time, pm->dt, alpha_c, g_bench.tau_c, rho_c, rms_H, rms_M,
          np_active, m_active, r_q[0], r_q[1], r_q[2], r_q[3], r_q[4],
          ba_ratio, ca_ratio, beta_anis, dS, mdS, mdE, mdP,
          ah_found, ah_m_irr, sec_x[0], sec_x[1], sec_x[2], sec_Lz);
      std::fclose(fp);
    }
  }
}

void VarBenchRefinement(MeshBlockPack *pmbp) {
  if (pmbp->pz4c != nullptr && pmbp->pz4c->pamr != nullptr) {
    pmbp->pz4c->pamr->Refine(pmbp);
  }
}

//----------------------------------------------------------------------------------------
//! \fn RunBoltzmannApVerification
//! \brief Direct GPU verification of MaxEntropyAwStepT across stiffness dt/tau_R in
//! [1e-4, 1e6] for both massive (eps=1) and null (eps=0) relativistic momentum grids.

struct ApVerifyGetMom {
  const Real *qx, *qy, *qz, *wt;
  Real eps;
  KOKKOS_INLINE_FUNCTION
  void operator()(const int k, Real pk[3], Real &Ek, Real &d3p) const {
    pk[0] = qx[k]; pk[1] = qy[k]; pk[2] = qz[k];
    Ek = Kokkos::sqrt(eps + pk[0]*pk[0] + pk[1]*pk[1] + pk[2]*pk[2]);
    d3p = wt[k];
  }
};
struct ApVerifyGet {
  const Real *a;
  KOKKOS_INLINE_FUNCTION Real operator()(const int k) const { return a[k]; }
};
struct ApVerifySet {
  Real *a;
  KOKKOS_INLINE_FUNCTION void operator()(const int k, const Real v) const { a[k] = v; }
};

void RunBoltzmannApVerification() {
  constexpr int kN = 16;
  const Real ratios[6] = {1.0e-4, 1.0e-2, 1.0, 1.0e2, 1.0e4, 1.0e6};
  DvceArray2D<Real> d_out("ap_verify_out", 12, 7);
  DvceArray1D<Real> d_rat("ap_verify_rat", 6);
  auto h_rat = Kokkos::create_mirror_view(d_rat);
  for (int r = 0; r < 6; ++r) { h_rat(r) = ratios[r]; }
  Kokkos::deep_copy(d_rat, h_rat);

  par_for("boltzmann_ap_verify", DevExeSpace(), 0, 11, KOKKOS_LAMBDA(const int idx) {
    const int sec = idx / 6;        // 0 = massive (eps=1), 1 = null (eps=0)
    const int r = idx % 6;
    const Real eps = (sec == 0) ? 1.0 : 0.0;
    const Real dt_over_tau = d_rat(r);

    // Non-equilibrium bimodal 16-node momentum quadrature
    Real qx[kN], qy[kN], qz[kN], wt[kN], f_in[kN], f_out[kN], f_cur[kN];
    const Real dirs[8][3] = {
      { 1.0,  0.0,  0.0}, {-1.0,  0.0,  0.0},
      { 0.0,  1.0,  0.0}, { 0.0, -1.0,  0.0},
      { 0.0,  0.0,  1.0}, { 0.0,  0.0, -1.0},
      { 0.5773502691896258,  0.5773502691896258,  0.5773502691896258},
      {-0.5773502691896258, -0.5773502691896258, -0.5773502691896258}
    };
    const Real shells[2] = {0.7, 2.2};
    for (int s = 0; s < 2; ++s) {
      for (int d = 0; d < 8; ++d) {
        const int m = s * 8 + d;
        qx[m] = shells[s] * dirs[d][0];
        qy[m] = shells[s] * dirs[d][1];
        qz[m] = shells[s] * dirs[d][2];
        wt[m] = 1.0;
        // Strongly anisotropic bimodal initial state
        f_in[m] = (s == 0) ? (0.4 + 0.35 * dirs[d][0] + 0.15 * dirs[d][1])
                           : (0.15 + 0.10 * dirs[d][2] + 0.08 * dirs[d][0] * dirs[d][0]);
        f_out[m] = f_in[m];
        f_cur[m] = f_in[m];
      }
    }
    const auto res = nrpic::boltzmann::MaxEntropyAwStepT(
        kN, dt_over_tau, static_cast<Real>(1.0), static_cast<Real>(1.0),
        (sec == 0), 8, static_cast<Real>(1.0e-14),
        ApVerifyGetMom{qx, qy, qz, wt, eps}, ApVerifyGet{f_in}, ApVerifySet{f_out},
        ApVerifyGet{f_cur}, ApVerifySet{f_cur});
    const bool h_ok = res.converged && (res.min_f_out > 0.0) &&
                      (res.dS_entropy >= res.d_kl - 1.0e-12);
    d_out(idx, 0) = res.rel_dE;
    d_out(idx, 1) = res.rel_dP;
    d_out(idx, 2) = res.rel_dN;
    d_out(idx, 3) = res.min_f_out;
    d_out(idx, 4) = res.dS_entropy;
    d_out(idx, 5) = res.d_kl;
    d_out(idx, 6) = h_ok ? 1.0 : 0.0;
  });

  auto h_out = Kokkos::create_mirror_view_and_copy(HostMemSpace(), d_out);
  if (global_variable::my_rank == 0) {
    std::cout << "=== GPU AP Max-Entropy Juttner Anderson-Witting Verification ===" << std::endl;
    for (int idx = 0; idx < 12; ++idx) {
      const char *sec = (idx < 6) ? "massive(eps=1)" : "null(eps=0)   ";
      std::cout << sec << " dt/tau=" << std::scientific << std::setprecision(1)
                << ratios[idx % 6]
                << " rel_dE=" << std::setprecision(3) << h_out(idx, 0)
                << " rel_dP=" << h_out(idx, 1)
                << " rel_dN=" << h_out(idx, 2)
                << " min_f="  << h_out(idx, 3)
                << " dS="     << h_out(idx, 4)
                << " D_KL="   << h_out(idx, 5)
                << " H_ok="   << (h_out(idx, 6) > 0.5 ? "PASS" : "FAIL")
                << std::endl;
    }
    std::cout << std::fixed;
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void ProblemGenerator::VarBenchmarks(ParameterInput *pin, const bool restart)

void ProblemGenerator::VarBenchmarks(ParameterInput *pin, const bool restart) {
  MeshBlockPack *pmbp = pmy_mesh_->pmb_pack;
  const std::string pgen_name = pin->GetString("problem", "pgen_name");
  std::string default_bench = "wu_most_st";
  if (pgen_name == "sidm_3d") default_bench = "sidm_3d";
  else if (pgen_name == "emri_variational") default_bench = "emri_variational";
  const std::string bench = pin->GetOrAddString("problem", "benchmark", default_bench);

  const std::string basename = pin->GetString("job", "basename");
  g_bench = BenchDiagState{};
  g_bench.configured = true;
  g_bench.bench = bench;
  g_bench.fname = basename + ".bench.hst";
  g_bench.punc_tag = pin->DoesParameterExist("particles", "emri_punc_tag")
                         ? pin->GetInteger("particles", "emri_punc_tag") : 0;

  user_hist = true;
  user_hist_func = &VarBenchHistory;
  user_ref_func = &VarBenchRefinement;

  if (bench == "boltzmann_ap_test") {
    RunBoltzmannApVerification();
  }

  if (restart) return;

  auto &indcs = pmy_mesh_->mb_indcs;
  auto size = pmbp->pmb->mb_size;
  const int ng = indcs.ng;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
  const int nmb = pmbp->nmb_thispack;
  const std::uint64_t ic_seed = static_cast<std::uint64_t>(
      pin->GetOrAddInteger("problem", "ic_seed", 20261202));

  std::vector<BenchParticle> p_recs;

  // =====================================================================================
  // 1. WM-1: Kerr Geodesics (a = 0.9 M, static Cartesian KS mesh or analytic metric)
  // =====================================================================================
  if (bench == "wu_most_kerr") {
    const Real M = pin->GetOrAddReal("problem", "bh_mass", 1.0);
    const Real a = pin->GetOrAddReal("problem", "bh_spin", 0.9);
    const int orbit_id = pin->GetOrAddInteger("problem", "kerr_orbit", 3);
    const int np_ens = pin->GetOrAddInteger("problem", "nparticles", 1);
    g_bench.bh_mass = M;
    g_bench.bh_spin = a;

    // Populate static ADM metric on mesh if <adm> is active
    if (pmbp->padm != nullptr) {
      auto adm = pmbp->padm->adm;
      nrpic::KerrSchildCart ks_met{M, a};
      par_for("vbench_kerr_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        const Real x[3] = {
          CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max),
          CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max),
          CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max)
        };
        nrpic::AdmPoint ap;
        ks_met(0, x, ap);
        adm.alpha(m, k, j, i) = ap.alp;
        adm.beta_u(m, 0, k, j, i) = ap.beta[0];
        adm.beta_u(m, 1, k, j, i) = ap.beta[1];
        adm.beta_u(m, 2, k, j, i) = ap.beta[2];
        for (int p = 0; p < 3; ++p) {
          for (int q = p; q < 3; ++q) {
            adm.g_dd(m, p, q, k, j, i) = ap.g[p][q];
            adm.vK_dd(m, p, q, k, j, i) = 0.0;
          }
        }
        const Real det = adm::SpatialDet(ap.g[0][0], ap.g[0][1], ap.g[0][2],
                                         ap.g[1][1], ap.g[1][2], ap.g[2][2]);
        adm.psi4(m, k, j, i) = (det > 0.0) ? Kokkos::pow(det, 1.0 / 3.0) : 1.0;
      });
    }

    if (pmbp->ppart != nullptr && pmbp->ppart->nr_inline.empty() &&
        pmbp->ppart->nr_particle_file.empty()) {
      // Exact Wu & Most (2611.12831) Sec. III.A Orbit 3 (KS e=0.99 off-equatorial)
      // transformed from spherical KS (r0=20M, th=pi/2, ph=0) to Cartesian KS:
      //   x = r0, y = a, z = 0? Note Kerr-Schild oblate spheroidal:
      //   x + i y = (r + i a) sin(th) e^{i phi}, z = r cos(th) -> at th=pi/2, ph=0: (r0, a, 0)
      const Real r0 = (orbit_id == 1) ? (6.0 * M) : ((orbit_id == 2) ? (8.0 * M) : (20.0 * M));
      const Real ur0 = (orbit_id == 3) ? -0.20131797516752664 : 0.0;
      const Real uth0 = (orbit_id == 3) ? (1.4049911031746785 * M)
                                        : ((orbit_id == 2) ? (0.9 * M) : 0.0);
      const Real uph0 = (orbit_id == 3) ? (2.4328 * M)
                                        : ((orbit_id == 2) ? (2.9 * M) : (3.144275 * M));
      // Jacobian at (r0, th=pi/2, phi=0): dx/dr=1, dy/dr=0, dx/dphi=-a, dy/dphi=r0, dz/dth=-r0
      // => u_r = u_x, u_phi = -a u_x + r0 u_y => u_y = (u_phi + a u_r)/r0, u_z = -u_th / r0
      BenchParticle p0;
      p0.x[0] = r0; p0.x[1] = a; p0.x[2] = 0.0;
      p0.u[0] = ur0;
      p0.u[1] = (uph0 + a * ur0) / r0;
      p0.u[2] = -uth0 / r0;
      p0.m = 0.0;  // test geodesic tracer
      p0.sp = 0;
      p_recs.push_back(p0);

      // Optional ensemble for GPU scaling / phase-space test
      std::mt19937_64 rng(ic_seed);
      std::uniform_real_distribution<Real> jit(-0.02, 0.02);
      for (int p = 1; p < np_ens; ++p) {
        BenchParticle bp = p0;
        bp.x[0] += jit(rng) * r0;
        bp.x[2] += jit(rng) * r0;
        bp.u[1] *= (1.0 + 0.5 * jit(rng));
        p_recs.push_back(bp);
      }
      UploadBenchParticlesRank0(pmbp, p_recs);
    }
    return;
  }

  // Remaining coupled benchmarks require Z4c + ADM + Particles
  if (pmbp->pz4c == nullptr || pmbp->padm == nullptr) {
    if (bench == "boltzmann_ap_test") return;
    BenchFatal("benchmark '" + bench + "' requires <z4c> and <adm>");
  }

  // =====================================================================================
  // 2. WM-2: Oppenheimer-Snyder Spherical Dust Collapse
  // =====================================================================================
  if (bench == "wu_most_os") {
    const Real M = pin->GetOrAddReal("problem", "M_adm", 1.0);
    const Real R0 = pin->GetOrAddReal("problem", "R0", 5.0 * M);
    const Real rbar0 = 0.5 * R0 * (1.0 - M / R0 + std::sqrt(1.0 - 2.0 * M / R0));
    const Real rho0 = 3.0 * M / (4.0 * M_PI * R0 * R0 * R0);
    const Real num_os = (1.0 + std::sqrt(1.0 - 2.0 * M / R0)) * rbar0 * R0 * R0;
    const Real den0_os = 2.0 * rbar0 * rbar0 * rbar0;
    g_bench.rho0_ref = rho0;
    g_bench.r0_iso = rbar0;

    auto adm = pmbp->padm->adm;
    par_for("vbench_os_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r = Kokkos::sqrt(x*x + y*y + z*z);
      Real psi2;
      if (r <= rbar0) {
        psi2 = num_os / (den0_os + M * r * r);
      } else {
        const Real p = 1.0 + 0.5 * M / r;
        psi2 = p * p;
      }
      const Real psi4 = psi2 * psi2;
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = 1.0;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          adm.vK_dd(m, a, b, k, j, i) = 0.0;
        }
      }
    });

    const std::string sampler = pin->GetOrAddString("problem", "sampler", "lattice");
    if (global_variable::my_rank == 0 || !pmbp->ppart->nr_multirank) {
      // Exact total rest mass M_rest = int_0^{rbar0} 4 pi rho0 psi^6(r) r^2 dr
      const int nq = 16384;
      const Real dr = rbar0 / static_cast<Real>(nq);
      Real M_rest = 0.0;
      for (int q = 0; q <= nq; ++q) {
        const Real r = static_cast<Real>(q) * dr;
        const Real psi2 = num_os / (den0_os + M * r * r);
        const Real f = 4.0 * M_PI * rho0 * psi2 * psi2 * psi2 * r * r;
        const Real w = (q == 0 || q == nq) ? 1.0 : ((q % 2 == 1) ? 4.0 : 2.0);
        M_rest += w * f;
      }
      M_rest *= dr / 3.0;

      if (sampler == "lattice") {
        const int nlat = std::max(8, pin->GetOrAddInteger("problem", "nlat", 124));
        const Real h = 2.0 * rbar0 / static_cast<Real>(nlat);
        const Real h3 = h * h * h;
        p_recs.reserve(static_cast<std::size_t>(0.55 * nlat * nlat * nlat));
        Real sum_m = 0.0;
        for (int kz = 0; kz < nlat; ++kz) {
          const Real z = -rbar0 + (static_cast<Real>(kz) + 0.5) * h;
          for (int ky = 0; ky < nlat; ++ky) {
            const Real y = -rbar0 + (static_cast<Real>(ky) + 0.5) * h;
            for (int kx = 0; kx < nlat; ++kx) {
              const Real x = -rbar0 + (static_cast<Real>(kx) + 0.5) * h;
              const Real r2 = x*x + y*y + z*z;
              if (r2 <= rbar0 * rbar0) {
                const Real psi2 = num_os / (den0_os + M * r2);
                const Real mp = rho0 * psi2 * psi2 * psi2 * h3;
                BenchParticle bp{{x, y, z}, {0.0, 0.0, 0.0}, mp, 0};
                p_recs.push_back(bp);
                sum_m += mp;
              }
            }
          }
        }
        const Real norm = (sum_m > 0.0) ? (M_rest / sum_m) : 1.0;
        for (auto &bp : p_recs) { bp.m *= norm; }
      } else {
        const int np = std::max(1000, pin->GetOrAddInteger("problem", "nparticles", 125000));
        const Real psi2_0 = num_os / den0_os;
        const Real psi6_0 = psi2_0 * psi2_0 * psi2_0;
        const Real mp = M_rest / static_cast<Real>(np);
        p_recs.reserve(static_cast<std::size_t>(np));
        std::mt19937_64 rng(ic_seed);
        std::uniform_real_distribution<Real> u01(0.0, 1.0);
        while (static_cast<int>(p_recs.size()) < np) {
          const Real x = (2.0 * u01(rng) - 1.0) * rbar0;
          const Real y = (2.0 * u01(rng) - 1.0) * rbar0;
          const Real z = (2.0 * u01(rng) - 1.0) * rbar0;
          const Real r2 = x*x + y*y + z*z;
          if (r2 > rbar0 * rbar0) continue;
          const Real psi2 = num_os / (den0_os + M * r2);
          const Real psi6 = psi2 * psi2 * psi2;
          if (u01(rng) * psi6_0 <= psi6) {
            p_recs.push_back(BenchParticle{{x, y, z}, {0.0, 0.0, 0.0}, mp, 0});
          }
        }
      }
      if (global_variable::my_rank == 0) {
        std::cout << "VAR_BENCH WM-2 OS collapse: M=" << M << " R0=" << R0
                  << " rbar0=" << rbar0 << " M_rest=" << M_rest
                  << " sampler=" << sampler << " np=" << p_recs.size() << std::endl;
      }
    }

  // =====================================================================================
  // 3. WM-3: Cold Prolate Spheroid Collapse (e = 0.9, equatorial + pi-rotation symmetry)
  // =====================================================================================
  } else if (bench == "wu_most_prolate") {
    const Real M = pin->GetOrAddReal("problem", "M_adm", 1.0);
    const Real b = pin->GetOrAddReal("problem", "b_semi", 10.0 * M);
    const Real ecc = pin->GetOrAddReal("problem", "ecc", 0.9);
    const Real a = b * std::sqrt(1.0 - ecc * ecc);
    const Real rho_N = 3.0 * M / (8.0 * M_PI * a * a * b);
    g_bench.rho0_ref = 2.0 * rho_N;

    auto adm = pmbp->padm->adm;
    par_for("vbench_prolate_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real psi = 1.0 + SpheroidPotentialU(x, y, z, a, b, M);
      const Real psi4 = psi * psi * psi * psi;
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = 1.0;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;
      for (int p = 0; p < 3; ++p) {
        for (int q = p; q < 3; ++q) {
          adm.g_dd(m, p, q, k, j, i) = (p == q) ? psi4 : 0.0;
          adm.vK_dd(m, p, q, k, j, i) = 0.0;
        }
      }
    });

    if (global_variable::my_rank == 0 || !pmbp->ppart->nr_multirank) {
      const int np_req = std::max(4000, pin->GetOrAddInteger("problem", "nparticles", 500000));
      const int nquad = np_req / 4;
      const Real psi_max = 1.0 + SpheroidPotentialU(0.0, 0.0, 0.0, a, b, M);

      // Compute exact proper rest mass M_rest = int_{spheroid} 2 rho_N psi(R, z) d^3x
      // via 2D Gauss-Legendre / midpoint quadrature in (s_R, s_z) with s_R^2 + s_z^2 <= 1
      const int nr_q = 256, nz_q = 256;
      Real mrest_int = 0.0;
      for (int iz = 0; iz < nz_q; ++iz) {
        const Real sz_q = (static_cast<Real>(iz) + 0.5) / static_cast<Real>(nz_q);
        const Real z = b * sz_q;
        const Real rmax_s = std::sqrt(std::max(0.0, 1.0 - sz_q * sz_q));
        const Real dr_s = rmax_s / static_cast<Real>(nr_q);
        for (int ir = 0; ir < nr_q; ++ir) {
          const Real sr_q = (static_cast<Real>(ir) + 0.5) * dr_s;
          const Real R = a * sr_q;
          const Real psi = 1.0 + SpheroidPotentialU(R, 0.0, z, a, b, M);
          // Volume element: 2 (z>=0 & z<0) * 2*pi * R dR dz
          mrest_int += 4.0 * M_PI * R * (a * dr_s) * (b / static_cast<Real>(nz_q))
                       * (2.0 * rho_N * psi);
        }
      }
      const Real mp = mrest_int / static_cast<Real>(4 * nquad);
      p_recs.reserve(static_cast<std::size_t>(4 * nquad));
      std::mt19937_64 rng(ic_seed);
      std::uniform_real_distribution<Real> u01(0.0, 1.0);
      int drawn = 0;
      while (drawn < nquad) {
        const Real x = (2.0 * u01(rng) - 1.0) * a;
        const Real y = (2.0 * u01(rng) - 1.0) * a;
        const Real z = u01(rng) * b;
        if ((x*x + y*y) / (a*a) + (z*z) / (b*b) > 1.0) continue;
        const Real psi = 1.0 + SpheroidPotentialU(x, y, z, a, b, M);
        if (u01(rng) * psi_max <= psi) {
          // Exact equatorial reflection (z -> -z) + pi-rotation ((x,y) -> (-x,-y))
          p_recs.push_back(BenchParticle{{ x,  y,  z}, {0.0, 0.0, 0.0}, mp, 0});
          p_recs.push_back(BenchParticle{{-x, -y,  z}, {0.0, 0.0, 0.0}, mp, 0});
          p_recs.push_back(BenchParticle{{ x,  y, -z}, {0.0, 0.0, 0.0}, mp, 0});
          p_recs.push_back(BenchParticle{{-x, -y, -z}, {0.0, 0.0, 0.0}, mp, 0});
          ++drawn;
        }
      }
      if (global_variable::my_rank == 0) {
        std::cout << "VAR_BENCH WM-3 Prolate: a=" << a << " b=" << b
                  << " M_rest=" << mrest_int << " np=" << p_recs.size() << std::endl;
      }
    }

  // =====================================================================================
  // 4. WM-4: Shapiro-Teukolsky Monoenergetic Cluster (WM-4a/b/c/d)
  // =====================================================================================
  } else if (bench == "wu_most_st") {
    const Real yc = pin->GetOrAddReal("problem", "yc", 0.819);
    const Real M = pin->GetOrAddReal("problem", "M_adm", 1.0);
    const int np = std::max(1000, pin->GetOrAddInteger("problem", "nparticles", 250000));
    const std::string sampler = pin->GetOrAddString("problem", "sampler", "stratified");
    const Real kick_frac = pin->GetOrAddReal("problem", "radial_kick_frac", 0.0);
    const Real dens_pert = pin->GetOrAddReal("problem", "density_pert_frac", 0.0);
    const StClusterTable st = SolveShapiroTeukolsky(yc, M);
    g_bench.rho0_ref = st.rho_c;
    g_bench.r0_iso = st.rbar_surf;

    // Upload uniform table in rbar to device
    constexpr int kNT = 8192;
    DualArray1D<Real> d_psi("st_psi", kNT), d_alp("st_alp", kNT);
    const Real drb = st.rbar_surf / static_cast<Real>(kNT - 1);
    for (int q = 0; q < kNT; ++q) {
      const Real rb = static_cast<Real>(q) * drb;
      d_psi.h_view(q) = InterpSorted(st.rbar, st.psi, rb);
      d_alp.h_view(q) = InterpSorted(st.rbar, st.alpha, rb);
    }
    d_psi.modify<HostMemSpace>(); d_psi.sync<DevExeSpace>();
    d_alp.modify<HostMemSpace>(); d_alp.sync<DevExeSpace>();

    const Real rbs = st.rbar_surf;
    const Real inv_drb = 1.0 / drb;
    auto adm = pmbp->padm->adm;
    par_for("vbench_st_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r = Kokkos::sqrt(x*x + y*y + z*z);
      Real psi, alp;
      if (r >= rbs) {
        psi = 1.0 + 0.5 * M / r;
        alp = (1.0 - 0.5 * M / r) / psi;
      } else {
        const Real s = r * inv_drb;
        int q = static_cast<int>(floor(s));
        if (q < 0) q = 0;
        if (q > kNT - 2) q = kNT - 2;
        const Real t = s - static_cast<Real>(q);
        psi = (1.0 - t) * d_psi.d_view(q) + t * d_psi.d_view(q + 1);
        alp = (1.0 - t) * d_alp.d_view(q) + t * d_alp.d_view(q + 1);
      }
      const Real psi4 = psi * psi * psi * psi;
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = alp;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          adm.vK_dd(m, a, b, k, j, i) = 0.0;
        }
      }
    });

    if (global_variable::my_rank == 0 || !pmbp->ppart->nr_multirank) {
      auto psi_eval = [&](Real x, Real y, Real z) -> Real {
        const Real r = std::sqrt(x*x + y*y + z*z);
        return (r >= rbs) ? (1.0 + 0.5 * M / r) : InterpSorted(st.rbar, st.psi, r);
      };
      SampleStParticles(st, np, (sampler == "stratified"), ic_seed,
                        1.0 + dens_pert, kick_frac, 0.0, 0.0, 0.0, 0.0,
                        psi_eval, 0, p_recs);
    }

  // =====================================================================================
  // 5. WM-5: Jeans Binary Collapse Inside Cluster Envelope
  // =====================================================================================
  } else if (bench == "wu_most_jeans") {
    const Real Mc = pin->GetOrAddReal("problem", "M_cluster", 0.76);
    const Real yc = pin->GetOrAddReal("problem", "yc", 0.907);
    const Real Mcl = pin->GetOrAddReal("problem", "M_clump", 0.12);
    const Real sig_c = pin->GetOrAddReal("problem", "sigma_clump", 0.70);
    const Real sep = pin->GetOrAddReal("problem", "clump_sep", 6.0);
    const Real vy_c = pin->GetOrAddReal("problem", "clump_vy", 0.133215);
    const int np_env = std::max(1000, pin->GetOrAddInteger("problem", "np_env", 300000));
    const int np_cl  = std::max(500,  pin->GetOrAddInteger("problem", "np_clump", 100000));
    const StClusterTable st = SolveShapiroTeukolsky(yc, Mc);

    // Build smeared Bowen-York ClumpSet for clumps A=(-sep/2,0,0) and B=(+sep/2,0,0)
    auto psi_at = [&](Real x, Real y, Real z) -> Real {
      const Real r = std::sqrt(x*x + y*y + z*z);
      Real u = (r >= st.rbar_surf) ? (0.5 * Mc / r) : (InterpSorted(st.rbar, st.psi, r) - 1.0);
      const Real sx[2] = {-0.5 * sep, 0.5 * sep};
      for (int c = 0; c < 2; ++c) {
        const Real dx = x - sx[c];
        const Real rc = std::sqrt(dx*dx + y*y + z*z);
        const Real q = rc / (std::sqrt(2.0) * sig_c);
        u += (q < 1.0e-6) ? (Mcl / (std::sqrt(2.0 * M_PI) * sig_c))
                          : (0.5 * Mcl * std::erf(q) / rc);
      }
      return 1.0 + u;
    };

    const Real psi_c0 = psi_at(0.5 * sep, 0.0, 0.0);
    const Real W_c = 1.0 / std::sqrt(std::max(1.0 - vy_c * vy_c, 1.0e-6));
    const Real u_y_mag = psi_c0 * psi_c0 * W_c * vy_c;

    // Integrate exact clump proper rest mass int rho_conf * psi / W_c d^3x
    // where rho_conf = Mcl / (2 pi sig^2)^(3/2) exp(-r^2/(2 sig^2)) (using Monte Carlo high-N)
    Real m_clump_rest = Mcl * psi_c0 / W_c;
    nrpic_clump::ClumpSet cset;
    cset.n = 2;
    for (int c = 0; c < 2; ++c) {
      cset.c[c].x[0] = (c == 0) ? (-0.5 * sep) : (0.5 * sep);
      cset.c[c].x[1] = 0.0; cset.c[c].x[2] = 0.0;
      cset.c[c].sigma = sig_c;
      cset.c[c].p[0] = 0.0;
      cset.c[c].p[1] = ((c == 0) ? -1.0 : 1.0) * m_clump_rest * u_y_mag;
      cset.c[c].p[2] = 0.0;
      cset.c[c].s[0] = cset.c[c].s[1] = cset.c[c].s[2] = 0.0;
    }

    constexpr int kNT = 8192;
    DualArray1D<Real> d_u("jb_u", kNT);
    const Real drb = st.rbar_surf / static_cast<Real>(kNT - 1);
    for (int q = 0; q < kNT; ++q) {
      d_u.h_view(q) = InterpSorted(st.rbar, st.psi, static_cast<Real>(q) * drb) - 1.0;
    }
    d_u.modify<HostMemSpace>(); d_u.sync<DevExeSpace>();
    const Real rbs = st.rbar_surf, inv_drb = 1.0 / drb;

    auto adm = pmbp->padm->adm;
    par_for("vbench_jeans_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r = Kokkos::sqrt(x*x + y*y + z*z);
      Real u = 0.0;
      if (r >= rbs) {
        u = 0.5 * Mc / r;
      } else {
        const Real s = r * inv_drb;
        int q = static_cast<int>(floor(s));
        if (q < 0) q = 0;
        if (q > kNT - 2) q = kNT - 2;
        const Real t = s - static_cast<Real>(q);
        u = (1.0 - t) * d_u.d_view(q) + t * d_u.d_view(q + 1);
      }
      for (int c = 0; c < cset.n; ++c) {
        const Real dx = x - cset.c[c].x[0];
        const Real dy = y - cset.c[c].x[1];
        const Real dz = z - cset.c[c].x[2];
        const Real rc = Kokkos::sqrt(dx*dx + dy*dy + dz*dz);
        const Real q = rc / (1.4142135623730951 * cset.c[c].sigma);
        u += (q < 1.0e-6) ? (Mcl / (2.5066282746310002 * cset.c[c].sigma))
                          : (0.5 * Mcl * Kokkos::erf(q) / rc);
      }
      const Real psi = 1.0 + u;
      const Real psi2 = psi * psi;
      const Real psi4 = psi2 * psi2;
      Real ab[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
      for (int c = 0; c < cset.n; ++c) {
        nrpic_clump::ClumpAddCurvature(cset.c[c], x, y, z, ab);
      }
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = 1.0 / psi2;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;
      const int idx6[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          adm.vK_dd(m, a, b, k, j, i) = ab[idx6[a][b]] / psi2;
        }
      }
    });

    if (global_variable::my_rank == 0 || !pmbp->ppart->nr_multirank) {
      p_recs.reserve(static_cast<std::size_t>(np_env + 2 * np_cl));
      SampleStParticles(st, np_env, true, ic_seed, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, psi_at, 0, p_recs);
      std::mt19937_64 rng(ic_seed + 101);
      std::normal_distribution<Real> g01(0.0, 1.0);
      for (int c = 0; c < 2; ++c) {
        const Real cx = cset.c[c].x[0];
        const Real sgn = (c == 0) ? -1.0 : 1.0;
        const Real mp_c = m_clump_rest / static_cast<Real>(np_cl);
        for (int p = 0; p < np_cl; ++p) {
          const Real x = cx + sig_c * g01(rng);
          const Real y = sig_c * g01(rng);
          const Real z = sig_c * g01(rng);
          p_recs.push_back(BenchParticle{{x, y, z}, {0.0, sgn * u_y_mag, 0.0}, mp_c, c + 1});
        }
      }
      if (global_variable::my_rank == 0) {
        std::cout << "VAR_BENCH WM-5 Jeans binary: np_total=" << p_recs.size()
                  << " sep=" << sep << " vy=" << vy_c << std::endl;
      }
    }

  // =====================================================================================
  // 6. SIDM-3D: 3D Randomized-IC Relativistic SIDM Gravothermal Collapse (SIDM-3D-A/B)
  // =====================================================================================
  } else if (bench == "sidm_3d") {
    const Real yc = pin->GetOrAddReal("problem", "yc", 0.780);
    const Real M_base = pin->GetOrAddReal("problem", "M_base", 0.92);
    const int nclumps = std::max(0, std::min(8, pin->GetOrAddInteger("problem", "nclumps", 4)));
    const Real dm_clump = pin->GetOrAddReal("problem", "clump_mass", 0.02);
    const Real r_cmin = pin->GetOrAddReal("problem", "clump_rmin", 1.8);
    const Real r_cmax = pin->GetOrAddReal("problem", "clump_rmax", 4.2);
    const Real minsep = pin->GetOrAddReal("problem", "clump_minsep", 2.2);
    const Real s_min = pin->GetOrAddReal("problem", "clump_smin", 0.85);
    const Real s_max = pin->GetOrAddReal("problem", "clump_smax", 1.35);
    const int np_tot = std::max(2000, pin->GetOrAddInteger("problem", "nparticles", 200000));
    const std::string ic_mode = pin->GetOrAddString("problem", "sidm_ic_mode", "time_sym_triaxial");
    const bool rotating = (ic_mode == "rotating_clumps");
    const Real eps_rot = rotating ? pin->GetOrAddReal("problem", "eps_rot", 0.06) : 0.0;
    const Real eps_quad = rotating ? pin->GetOrAddReal("problem", "eps_quad", 0.05) : 0.0;
    const Real triax_amp = pin->GetOrAddReal("problem", "triaxial_amp", 0.12);

    const StClusterTable st = SolveShapiroTeukolsky(yc, M_base);
    g_bench.rho0_ref = st.rho_c;
    g_bench.r0_iso = st.rbar_surf;

    // Deterministically draw K=4 3D clump positions, widths, and triaxial parameters on ALL ranks
    std::mt19937_64 crng(ic_seed);
    std::uniform_real_distribution<Real> u01(0.0, 1.0);
    const Real triax_d1 = rotating ? 0.0 : ((2.0 * u01(crng) - 1.0) * triax_amp);
    const Real triax_d2 = rotating ? 0.0 : ((2.0 * u01(crng) - 1.0) * triax_amp);

    nrpic_clump::ClumpSet cset;
    cset.n = nclumps;
    Real com[3] = {0.0, 0.0, 0.0};
    for (int c = 0; c < nclumps; ++c) {
      Real cx[3] = {0.0, 0.0, 0.0};
      for (int attempt = 0; attempt < 10000; ++attempt) {
        const Real r3 = std::pow(r_cmin*r_cmin*r_cmin +
                                 u01(crng)*(r_cmax*r_cmax*r_cmax - r_cmin*r_cmin*r_cmin),
                                 1.0 / 3.0);
        const Real cth = 2.0 * u01(crng) - 1.0;
        const Real sth = std::sqrt(std::max(0.0, 1.0 - cth * cth));
        const Real phi = 2.0 * M_PI * u01(crng);
        cx[0] = r3 * sth * std::cos(phi);
        cx[1] = r3 * sth * std::sin(phi);
        cx[2] = r3 * cth;
        bool ok = true;
        for (int prev = 0; prev < c; ++prev) {
          const Real dx = cx[0] - cset.c[prev].x[0];
          const Real dy = cx[1] - cset.c[prev].x[1];
          const Real dz = cx[2] - cset.c[prev].x[2];
          if (dx*dx + dy*dy + dz*dz < minsep * minsep) { ok = false; break; }
        }
        if (ok) break;
      }
      cset.c[c].x[0] = cx[0]; cset.c[c].x[1] = cx[1]; cset.c[c].x[2] = cx[2];
      cset.c[c].sigma = s_min + u01(crng) * (s_max - s_min);
      cset.c[c].p[0] = cset.c[c].p[1] = cset.c[c].p[2] = 0.0;
      cset.c[c].s[0] = cset.c[c].s[1] = cset.c[c].s[2] = 0.0;
      for (int d = 0; d < 3; ++d) { com[d] += cx[d]; }
    }
    if (nclumps > 0) {
      for (int c = 0; c < nclumps; ++c) {
        for (int d = 0; d < 3; ++d) { cset.c[c].x[d] -= com[d] / static_cast<Real>(nclumps); }
      }
    }

    auto psi_at = [&](Real x, Real y, Real z) -> Real {
      const Real r = std::sqrt(x*x + y*y + z*z);
      Real u = (r >= st.rbar_surf) ? (0.5 * M_base / r)
                                   : (InterpSorted(st.rbar, st.psi, r) - 1.0);
      for (int c = 0; c < nclumps; ++c) {
        const Real dx = x - cset.c[c].x[0];
        const Real dy = y - cset.c[c].x[1];
        const Real dz = z - cset.c[c].x[2];
        const Real rc = std::sqrt(dx*dx + dy*dy + dz*dz);
        const Real q = rc / (std::sqrt(2.0) * cset.c[c].sigma);
        u += (q < 1.0e-6) ? (dm_clump / (std::sqrt(2.0 * M_PI) * cset.c[c].sigma))
                          : (0.5 * dm_clump * std::erf(q) / rc);
      }
      return 1.0 + u;
    };

    // Coherent zero-net-momentum clump velocities in rotating_clumps mode
    Real v_clump[8][3];
    for (int c = 0; c < 8; ++c) { v_clump[c][0] = v_clump[c][1] = v_clump[c][2] = 0.0; }
    if (rotating && nclumps > 0) {
      Real psum[3] = {0.0, 0.0, 0.0};
      for (int c = 0; c < nclumps; ++c) {
        const Real rx = cset.c[c].x[0], ry = cset.c[c].x[1];
        const Real vc = 0.05;
        v_clump[c][0] = -vc * ry / 3.0;
        v_clump[c][1] =  vc * rx / 3.0;
        v_clump[c][2] = 0.015 * (2.0 * u01(crng) - 1.0);
        for (int d = 0; d < 3; ++d) { psum[d] += v_clump[c][d]; }
      }
      for (int c = 0; c < nclumps; ++c) {
        const Real psi_c = psi_at(cset.c[c].x[0], cset.c[c].x[1], cset.c[c].x[2]);
        for (int d = 0; d < 3; ++d) {
          v_clump[c][d] -= psum[d] / static_cast<Real>(nclumps);
          cset.c[c].p[d] = dm_clump * psi_c * psi_c * psi_c * v_clump[c][d];
        }
      }
    }

    constexpr int kNT = 8192;
    DualArray1D<Real> d_u("sidm_u", kNT), d_alp("sidm_alp", kNT);
    const Real drb = st.rbar_surf / static_cast<Real>(kNT - 1);
    for (int q = 0; q < kNT; ++q) {
      const Real rb = static_cast<Real>(q) * drb;
      d_u.h_view(q) = InterpSorted(st.rbar, st.psi, rb) - 1.0;
      d_alp.h_view(q) = InterpSorted(st.rbar, st.alpha, rb);
    }
    d_u.modify<HostMemSpace>();   d_u.sync<DevExeSpace>();
    d_alp.modify<HostMemSpace>(); d_alp.sync<DevExeSpace>();
    const Real rbs = st.rbar_surf, inv_drb = 1.0 / drb;

    auto adm = pmbp->padm->adm;
    par_for("vbench_sidm_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r = Kokkos::sqrt(x*x + y*y + z*z);
      Real u = 0.0, alp = 1.0;
      if (r >= rbs) {
        u = 0.5 * M_base / r;
        const Real p0 = 1.0 + u;
        alp = (1.0 - u) / p0;
      } else {
        const Real s = r * inv_drb;
        int q = static_cast<int>(floor(s));
        if (q < 0) q = 0;
        if (q > kNT - 2) q = kNT - 2;
        const Real t = s - static_cast<Real>(q);
        u   = (1.0 - t) * d_u.d_view(q)   + t * d_u.d_view(q + 1);
        alp = (1.0 - t) * d_alp.d_view(q) + t * d_alp.d_view(q + 1);
      }
      for (int c = 0; c < cset.n; ++c) {
        const Real dx = x - cset.c[c].x[0];
        const Real dy = y - cset.c[c].x[1];
        const Real dz = z - cset.c[c].x[2];
        const Real rc = Kokkos::sqrt(dx*dx + dy*dy + dz*dz);
        const Real q = rc / (1.4142135623730951 * cset.c[c].sigma);
        u += (q < 1.0e-6) ? (dm_clump / (2.5066282746310002 * cset.c[c].sigma))
                          : (0.5 * dm_clump * Kokkos::erf(q) / rc);
      }
      const Real psi = 1.0 + u;
      const Real psi2 = psi * psi;
      const Real psi4 = psi2 * psi2;
      Real ab[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
      if (rotating) {
        for (int c = 0; c < cset.n; ++c) {
          nrpic_clump::ClumpAddCurvature(cset.c[c], x, y, z, ab);
        }
      }
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = alp;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;
      const int idx6[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          adm.vK_dd(m, a, b, k, j, i) = ab[idx6[a][b]] / psi2;
        }
      }
    });

    if (global_variable::my_rank == 0 || !pmbp->ppart->nr_multirank) {
      const Real f_cl = static_cast<Real>(nclumps) * dm_clump / (M_base + nclumps * dm_clump);
      const int np_base = static_cast<int>(std::round((1.0 - f_cl) * np_tot));
      const int np_per_c = (nclumps > 0) ? (2 * std::max(1, (np_tot - np_base) / (2 * nclumps))) : 0;
      p_recs.reserve(static_cast<std::size_t>(np_base + nclumps * np_per_c));

      SampleStParticles(st, np_base, true, ic_seed + 17, 1.0, 0.0,
                        eps_rot, eps_quad, triax_d1, triax_d2, psi_at, 0, p_recs);

      // Sample K=4 3D clumps with exact proper-volume PDF ~ psi(x)*exp(-r^2/(2 sig^2))
      // and pairwise antithetic momenta (+u, -u) in time_sym_triaxial mode!
      std::mt19937_64 prng(ic_seed + 999);
      std::normal_distribution<Real> g01(0.0, 1.0);
      std::uniform_real_distribution<Real> pu01(0.0, 1.0);
      const Real v_c = std::sqrt(std::max(0.0, 1.0 - yc));
      const Real sig_v = 0.70 * v_c;
      const Real psi_max_est = psi_at(0.0, 0.0, 0.0) + 0.5;

      for (int c = 0; c < nclumps; ++c) {
        const Real sig = cset.c[c].sigma;
        const Real psi_c = psi_at(cset.c[c].x[0], cset.c[c].x[1], cset.c[c].x[2]);
        const Real W_th = std::sqrt(1.0 + 3.0 * sig_v * sig_v);
        // Proper rest mass matching conformal source rho_conf = dm_clump * g(x) = psi^5 E
        const Real m_c_rest = dm_clump * psi_c / W_th;
        const Real mp_c = m_c_rest / static_cast<Real>(np_per_c);
        const int npairs = np_per_c / 2;
        int acc_p = 0;
        while (acc_p < npairs) {
          const Real rx = sig * g01(prng);
          const Real ry = sig * g01(prng);
          const Real rz = sig * g01(prng);
          const Real x = cset.c[c].x[0] + rx;
          const Real y = cset.c[c].x[1] + ry;
          const Real z = cset.c[c].x[2] + rz;
          const Real psi_loc = psi_at(x, y, z);
          if (pu01(prng) * psi_max_est > psi_loc) continue;
          const Real psi2 = psi_loc * psi_loc;
          const Real qx = sig_v * g01(prng);
          const Real qy = sig_v * g01(prng);
          const Real qz = sig_v * g01(prng);
          const Real bx = rotating ? (psi2 * v_clump[c][0]) : 0.0;
          const Real by = rotating ? (psi2 * v_clump[c][1]) : 0.0;
          const Real bz = rotating ? (psi2 * v_clump[c][2]) : 0.0;
          // Pairwise antithetic momentum guarantees exact local momentum cancellation
          p_recs.push_back(BenchParticle{{x, y, z}, {bx + psi2*qx, by + psi2*qy, bz + psi2*qz}, mp_c, 1});
          p_recs.push_back(BenchParticle{{x, y, z}, {bx - psi2*qx, by - psi2*qy, bz - psi2*qz}, mp_c, 1});
          ++acc_p;
        }
      }
      if (global_variable::my_rank == 0) {
        std::cout << "VAR_BENCH SIDM-3D (" << ic_mode << "): yc=" << yc
                  << " seed=" << ic_seed << " nclumps=" << nclumps
                  << " triax=(" << triax_d1 << "," << triax_d2 << ")"
                  << " np_total=" << p_recs.size() << std::endl;
      }
    }

  // =====================================================================================
  // 7. EMRI Back-Reaction (Brill-Lindquist BH + Compact Secondary with C^4 Puncture Hook)
  // =====================================================================================
  } else if (bench == "emri_variational") {
    const Real M_bh = pin->GetOrAddReal("problem", "M_bh", 1.0);
    const Real q_mass = pin->GetOrAddReal("problem", "q_mass", 1.0e-2);
    const Real r_orb = pin->GetOrAddReal("problem", "r_orbit", 8.0);
    const Real ecc = pin->GetOrAddReal("problem", "ecc", 0.0);
    const Real r_soft = pin->GetOrAddReal("problem", "punc_soft", 0.25);
    const int n_tracers = pin->GetOrAddInteger("problem", "n_tracers", 0);
    g_bench.bh_mass = M_bh;

    // Exact circular Schwarzschild isotropic angular momentum at r = r_orb:
    //   R_areal = r_orb * (1 + M/(2 r_orb))^2,  L_z = sqrt(M R^2 / (R - 3 M))
    const Real psi_orb = 1.0 + 0.5 * M_bh / r_orb;
    const Real R_areal = r_orb * psi_orb * psi_orb;
    const Real Lz_circ = std::sqrt(M_bh * R_areal * R_areal / std::max(R_areal - 3.0 * M_bh, 0.1));
    const Real uy0 = (1.0 - 0.5 * ecc) * Lz_circ / r_orb;

    auto adm = pmbp->padm->adm;
    par_for("vbench_emri_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r_bh = Kokkos::sqrt(x*x + y*y + z*z + 1.0e-12);
      const Real dx2 = (x - r_orb)*(x - r_orb) + y*y + z*z;
      const Real r_sec = Kokkos::sqrt(dx2 + r_soft * r_soft);
      const Real psi = 1.0 + 0.5 * M_bh / r_bh + 0.5 * q_mass / r_sec;
      const Real psi2 = psi * psi;
      const Real psi4 = psi2 * psi2;
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = 1.0 / psi2;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          adm.vK_dd(m, a, b, k, j, i) = 0.0;
        }
      }
    });

    if (global_variable::my_rank == 0 || !pmbp->ppart->nr_multirank) {
      // Tag 0 = compact EMRI secondary body
      p_recs.push_back(BenchParticle{{r_orb, 0.0, 0.0}, {0.0, uy0, 0.0}, q_mass, 0});
      std::mt19937_64 rng(ic_seed);
      std::uniform_real_distribution<Real> u01(0.0, 1.0);
      for (int t = 0; t < n_tracers; ++t) {
        const Real rt = r_orb * (0.75 + 0.5 * u01(rng));
        const Real ph = 2.0 * M_PI * u01(rng);
        const Real p_t = 1.0 + 0.5 * M_bh / rt;
        const Real R_t = rt * p_t * p_t;
        const Real L_t = std::sqrt(M_bh * R_t * R_t / std::max(R_t - 3.0 * M_bh, 0.1));
        const Real ut = L_t / rt;
        p_recs.push_back(BenchParticle{
            {rt * std::cos(ph), rt * std::sin(ph), 0.0},
            {-ut * std::sin(ph), ut * std::cos(ph), 0.0}, 0.0, 1});
      }
      if (global_variable::my_rank == 0) {
        std::cout << "VAR_BENCH EMRI: M_bh=" << M_bh << " q=" << q_mass
                  << " r_orb=" << r_orb << " R_areal=" << R_areal
                  << " uy0=" << uy0 << " n_tracers=" << n_tracers << std::endl;
      }
    }

  } else if (bench == "boltzmann_ap_test") {
    // Flat Minkowski vacuum for standalone AP verification run
    auto adm = pmbp->padm->adm;
    par_for("vbench_flat_adm", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      adm.psi4(m, k, j, i) = 1.0;
      adm.alpha(m, k, j, i) = 1.0;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? 1.0 : 0.0;
          adm.vK_dd(m, a, b, k, j, i) = 0.0;
        }
      }
    });
  } else {
    BenchFatal("<problem> benchmark = '" + bench + "' not recognized");
  }

  // Preserve exact initial lapse across ADMToZ4c / Z4cToADM
  DvceArray4D<Real> init_alp("vbench_init_alp", nmb, n3, n2, n1);
  {
    auto adm = pmbp->padm->adm;
    par_for("vbench_save_alp", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      init_alp(m, k, j, i) = adm.alpha(m, k, j, i);
    });
  }

  // Convert ADM initial data to Z4c
  switch (ng) {
    case 2: pmbp->pz4c->ADMToZ4c<2>(pmbp, pin); break;
    case 3: pmbp->pz4c->ADMToZ4c<3>(pmbp, pin); break;
    case 4: pmbp->pz4c->ADMToZ4c<4>(pmbp, pin); break;
    default: BenchFatal("Unsupported nghost in var_benchmarks");
  }
  pmbp->pz4c->Z4cToADM(pmbp);

  // Restore exact initial lapse set by the benchmark (unless keep_init_lapse = false)
  {
    auto adm = pmbp->padm->adm;
    auto z4c_v = pmbp->pz4c->z4c;
    const bool keep_adm_lapse = pin->GetOrAddBoolean("problem", "keep_init_lapse", true);
    if (keep_adm_lapse) {
      par_for("vbench_sync_alp", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        const Real alp = init_alp(m, k, j, i);
        adm.alpha(m, k, j, i) = alp;
        z4c_v.alpha(m, k, j, i) = alp;
      });
    }
  }

  if (pmbp->ppart != nullptr && bench != "boltzmann_ap_test") {
    UploadBenchParticlesRank0(pmbp, p_recs);
  }
}
