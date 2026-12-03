#ifndef Z4C_Z4C_GAUGE_EXT_HPP_
#define Z4C_Z4C_GAUGE_EXT_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file z4c_gauge_ext.hpp
//! \brief Gauge terms for expanding matter and for black holes of unequal mass.
//!
//! Two additions to the moving-puncture gauge of Z4c::CalcRHS, both off unless their
//! parameters are present in <z4c> (nothing is added to the parameter list otherwise,
//! so that existing inputs run and write exactly as before).  They are added to the
//! right-hand sides in a loop of their own after the main loop (AddGaugeExt), so that the
//! main loop is compiled exactly as without them: a term inside it changed the last
//! digits of unrelated runs (tracks/core/JOURNAL-gauge.md, entry 3).
//!
//! 1. Lapse: relaxation of the excess of the lapse over a reference value,
//!      d_t alpha += - (alpha/T) max(ln(alpha/alpha_0), 0),   1/T = lapse_leak.
//!    Where the normal observers diverge (expanding matter, Khat < 0) the 1+log
//!    condition d_t alpha = -2 alpha Khat lets the lapse grow as the logarithm of the
//!    volume element; with the term the lapse follows exp(-2 T Khat) instead, bounded
//!    and tending to alpha_0 as the expansion slows, and the difference of lapse across
//!    a surface where Khat jumps stays of order 2 T (jump of Khat) instead of growing.
//!    The principal part of the system is that of 1+log (the term has no derivative),
//!    and nothing changes where the lapse is below alpha_0: a collapsing region and a
//!    black hole are sliced by the plain 1+log condition.
//!
//! 2. Shift: damping coefficient that depends on the tracked black holes,
//!      eta(x) = eta_0 [1 + sum_A (M_ref/m_A - 1)/(1 + |x - x_A|^2/w_A^2)],
//!    with eta_0 = shift_eta, x_A and m_A the position and mass of compact-object
//!    tracker A (<z4c> co_<A>_mass), w_A = shift_eta_width times the smallest mass (or
//!    times m_A with shift_eta_width_local = true).  With M_ref = shift_eta_mref the
//!    coefficient tends to eta_0 M_ref/m_A at black hole A and to eta_0 far away; this
//!    is the profile of arXiv:2611.12831 (text below its shift equation), there with
//!    width 2.
//!
//! Derivation, tests and run ids: tracks/core/interfaces/cosmo_gauge.md and
//! tracks/core/JOURNAL-gauge.md.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <string>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "coordinates/cell_locations.hpp"

namespace z4c {

//! largest number of tracked black holes that shape the damping coefficient
constexpr int kGaugeExtMaxPunc = 8;

//----------------------------------------------------------------------------------------
//! \struct GaugeExtOptions
//! \brief parameters of the two terms, read once in the Z4c constructor

struct GaugeExtOptions {
  Real lapse_leak = 0.0;         // rate 1/T of the relaxation of the excess lapse
  Real lapse_leak_alpha = 1.0;   // reference lapse alpha_0
  bool eta_profile = false;      // damping coefficient that follows the trackers
  Real eta_mref = 1.0;           // reference mass M_ref
  Real eta_width = 2.0;          // width of the profile in units of the mass
  bool eta_width_local = false;  // width from m_A instead of the smallest mass

  // Generalized Painleve-Gullstrand (GPG) extremal-safe horizon-penetrating gauge:
  // eliminates Bona-Masso 1+log trumpet freeze-out (alpha_c = (1 - Q^2/M^2)/2 -> 0)
  // as |Q|/M -> 1 while preserving Z4c strong hyperbolicity and singularity avoidance.
  bool gpg_enable = false;       // enabled by <z4c> gauge = gpg or gpg_enable = true
  Real gpg_alpha_inf = 1.0;      // asymptotic lapse alpha_inf as chi -> 1
  Real gpg_alpha_floor = 0.35;   // horizon-penetrating target floor alpha_floor > 0
  Real gpg_chi_crit = 0.04;      // conformal transition scale in alpha_GPG(chi)
  Real gpg_eta_alpha = 1.5;      // relaxation rate eta_alpha toward alpha_GPG(chi)
  Real gpg_eta_beta = 1.5;       // relaxation rate eta_beta toward beta^i_GPG
  Real gpg_c_beta = 1.0;         // compactness scale c_beta in mu = c_beta*(1 - chi^p)
  Real gpg_chi_pow = 0.5;        // exponent p in mu = c_beta*(1 - chi^p) (0.5 -> 1 - psi^-2)
  Real gpg_delta_v = 0.02;       // smooth C^1 regularization width delta_v > 0
  Real gpg_r_soft = 0.25;        // origin regularity softening r_soft > 0
  Real gpg_vmax = 0.98;          // cap on dimensionless GPG shift speed v_GPG
  bool gpg_replace_eta = true;   // cancel -shift_eta*beta^i so shift damps to beta^i_GPG
  bool gpg_use_tracker = true;   // center GPG radial field on tracker 0 when available
  bool gpg_init_slice = false;   // opt-in: overwrite t=0 (alpha, beta^i) in ADMToZ4c
  Real gpg_cx = 0.0;             // fallback GPG center coordinates (when no tracker)
  Real gpg_cy = 0.0;
  Real gpg_cz = 0.0;

  //! read the parameters that are present; absent ones keep their defaults and are
  //! not added to the parameter list
  void Read(ParameterInput *pin) {
    if (pin->DoesParameterExist("z4c", "lapse_leak")) {
      lapse_leak = pin->GetReal("z4c", "lapse_leak");
    }
    if (pin->DoesParameterExist("z4c", "lapse_leak_alpha")) {
      lapse_leak_alpha = pin->GetReal("z4c", "lapse_leak_alpha");
    }
    if (pin->DoesParameterExist("z4c", "shift_eta_profile")) {
      eta_profile = pin->GetBoolean("z4c", "shift_eta_profile");
    }
    if (pin->DoesParameterExist("z4c", "shift_eta_mref")) {
      eta_mref = pin->GetReal("z4c", "shift_eta_mref");
    }
    if (pin->DoesParameterExist("z4c", "shift_eta_width")) {
      eta_width = pin->GetReal("z4c", "shift_eta_width");
    }
    if (pin->DoesParameterExist("z4c", "shift_eta_width_local")) {
      eta_width_local = pin->GetBoolean("z4c", "shift_eta_width_local");
    }
    if (pin->DoesParameterExist("z4c", "gauge")) {
      const std::string gstr = pin->GetString("z4c", "gauge");
      if (gstr == "gpg" || gstr == "painleve_gullstrand" || gstr == "pg") {
        gpg_enable = true;
      } else if (gstr == "moving_puncture" || gstr == "1+log" || gstr == "oplog") {
        gpg_enable = false;
      } else {
        std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                  << std::endl << "<z4c> gauge = '" << gstr
                  << "' not recognized (gpg, moving_puncture)" << std::endl;
        std::exit(EXIT_FAILURE);
      }
    }
    if (pin->DoesParameterExist("z4c", "gpg_enable")) {
      gpg_enable = pin->GetBoolean("z4c", "gpg_enable");
    }
    if (pin->DoesParameterExist("z4c", "gpg_alpha_inf")) {
      gpg_alpha_inf = pin->GetReal("z4c", "gpg_alpha_inf");
    }
    if (pin->DoesParameterExist("z4c", "gpg_alpha_floor")) {
      gpg_alpha_floor = pin->GetReal("z4c", "gpg_alpha_floor");
    }
    if (pin->DoesParameterExist("z4c", "gpg_chi_crit")) {
      gpg_chi_crit = pin->GetReal("z4c", "gpg_chi_crit");
    }
    if (pin->DoesParameterExist("z4c", "gpg_eta_alpha")) {
      gpg_eta_alpha = pin->GetReal("z4c", "gpg_eta_alpha");
    }
    if (pin->DoesParameterExist("z4c", "gpg_eta_beta")) {
      gpg_eta_beta = pin->GetReal("z4c", "gpg_eta_beta");
    }
    if (pin->DoesParameterExist("z4c", "gpg_c_beta")) {
      gpg_c_beta = pin->GetReal("z4c", "gpg_c_beta");
    }
    if (pin->DoesParameterExist("z4c", "gpg_chi_pow")) {
      gpg_chi_pow = pin->GetReal("z4c", "gpg_chi_pow");
    }
    if (pin->DoesParameterExist("z4c", "gpg_delta_v")) {
      gpg_delta_v = pin->GetReal("z4c", "gpg_delta_v");
    }
    if (pin->DoesParameterExist("z4c", "gpg_r_soft")) {
      gpg_r_soft = pin->GetReal("z4c", "gpg_r_soft");
    }
    if (pin->DoesParameterExist("z4c", "gpg_vmax")) {
      gpg_vmax = pin->GetReal("z4c", "gpg_vmax");
    }
    if (pin->DoesParameterExist("z4c", "gpg_replace_eta")) {
      gpg_replace_eta = pin->GetBoolean("z4c", "gpg_replace_eta");
    }
    if (pin->DoesParameterExist("z4c", "gpg_use_tracker")) {
      gpg_use_tracker = pin->GetBoolean("z4c", "gpg_use_tracker");
    }
    if (pin->DoesParameterExist("z4c", "gpg_init_slice")) {
      gpg_init_slice = pin->GetBoolean("z4c", "gpg_init_slice");
    }
    if (pin->DoesParameterExist("z4c", "gpg_center_x1")) {
      gpg_cx = pin->GetReal("z4c", "gpg_center_x1");
    }
    if (pin->DoesParameterExist("z4c", "gpg_center_x2")) {
      gpg_cy = pin->GetReal("z4c", "gpg_center_x2");
    }
    if (pin->DoesParameterExist("z4c", "gpg_center_x3")) {
      gpg_cz = pin->GetReal("z4c", "gpg_center_x3");
    }
    if (lapse_leak < 0.0 || lapse_leak_alpha <= 0.0 || eta_mref <= 0.0
        || eta_width <= 0.0) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                << std::endl
                << "<z4c> lapse_leak must not be negative; lapse_leak_alpha, "
                << "shift_eta_mref and shift_eta_width must be positive" << std::endl;
      std::exit(EXIT_FAILURE);
    }
    if (gpg_enable && (gpg_alpha_inf <= 0.0 || gpg_alpha_floor <= 0.0 ||
                       gpg_chi_crit <= 0.0 || gpg_delta_v <= 0.0 || gpg_r_soft <= 0.0)) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                << std::endl
                << "<z4c> GPG parameters (gpg_alpha_inf, gpg_alpha_floor, "
                << "gpg_chi_crit, gpg_delta_v, gpg_r_soft) must be positive" << std::endl;
      std::exit(EXIT_FAILURE);
    }
    if (global_variable::my_rank == 0 && (lapse_leak > 0.0 || eta_profile || gpg_enable)) {
      std::cout << "Z4c gauge:";
      if (lapse_leak > 0.0) {
        std::cout << " lapse excess over " << lapse_leak_alpha
                  << " relaxes at the rate " << lapse_leak << ";";
      }
      if (eta_profile) {
        std::cout << " shift damping follows the trackers (M_ref = " << eta_mref
                  << ", width " << eta_width << " times "
                  << (eta_width_local ? "each mass" : "the smallest mass") << ");";
      }
      if (gpg_enable) {
        std::cout << " extremal-safe GPG horizon-penetrating gauge (alpha_floor = "
                  << gpg_alpha_floor << ", eta_alpha = " << gpg_eta_alpha
                  << ", eta_beta = " << gpg_eta_beta << ")";
      }
      std::cout << std::endl;
    }
  }
};

//----------------------------------------------------------------------------------------
//! \struct GaugeExt
//! \brief the two terms as they are evaluated in the kernel of Z4c::CalcRHS; a plain
//! aggregate that the kernel captures by value

struct GaugeExt {
  Real leak_rate;                 // 1/T; zero switches the term off
  Real leak_log0;                 // ln(alpha_0)
  int npunc;                      // number of black holes in the profile; zero: constant
  Real px[kGaugeExtMaxPunc];      // tracker positions
  Real py[kGaugeExtMaxPunc];
  Real pz[kGaugeExtMaxPunc];
  Real amp[kGaugeExtMaxPunc];     // M_ref/m_A - 1
  Real iw2[kGaugeExtMaxPunc];     // 1/w_A^2

  // GPG device parameters
  bool gpg_on;
  bool gpg_replace_eta;
  Real gpg_alpha_inf;
  Real gpg_alpha_floor;
  Real gpg_chi_crit;
  Real gpg_eta_alpha;
  Real gpg_eta_beta;
  Real gpg_c_beta;
  Real gpg_chi_pow;
  Real gpg_delta_v3;
  Real gpg_r_soft2;
  Real gpg_vmax;
  Real gpg_center[3];

  //! contribution to d_t alpha
  KOKKOS_INLINE_FUNCTION
  Real LapseLeak(const Real alpha) const {
    const Real ex = log(fmax(alpha, 1.0e-30)) - leak_log0;
    return (ex > 0.0) ? -leak_rate*alpha*ex : 0.0;
  }

  //! eta(x)/eta_0
  KOKKOS_INLINE_FUNCTION
  Real EtaFactor(const Real x1, const Real x2, const Real x3) const {
    Real f = 1.0;
    for (int n = 0; n < npunc; ++n) {
      const Real r2 = SQR(x1 - px[n]) + SQR(x2 - py[n]) + SQR(x3 - pz[n]);
      f += amp[n]/(1.0 + r2*iw2[n]);
    }
    return fmax(f, 0.0);
  }

  //! Target GPG lapse alpha_GPG(chi) in [gpg_alpha_floor, gpg_alpha_inf]
  KOKKOS_INLINE_FUNCTION
  Real GPGAlphaTarget(const Real chi) const {
    const Real chi_p = fmax(chi, 0.0);
    return gpg_alpha_floor
         + (gpg_alpha_inf - gpg_alpha_floor) * (chi_p / (chi_p + gpg_chi_crit));
  }

  //! Smooth extremal-safe GPG outward shift vector beta^a_GPG
  KOKKOS_INLINE_FUNCTION
  void GPGBetaTarget(const Real alpha, const Real chi, const Real exp_oopsi2,
                     const Real gxx, const Real gxy, const Real gxz,
                     const Real gyy, const Real gyz, const Real gzz,
                     const Real x1, const Real x2, const Real x3,
                     Real beta_gpg[3]) const {
    const Real chi_p = fmax(chi, 1.0e-12);
    const Real mu = gpg_c_beta * (1.0 - pow(chi_p, gpg_chi_pow));
    if (mu <= 0.0) {
      beta_gpg[0] = 0.0; beta_gpg[1] = 0.0; beta_gpg[2] = 0.0;
      return;
    }
    const Real mu2 = mu * mu;
    const Real v_raw = mu2 / sqrt(mu2 * mu + gpg_delta_v3);
    const Real v_gpg = fmin(gpg_vmax, v_raw);

    const Real dx[3] = {x1 - gpg_center[0], x2 - gpg_center[1], x3 - gpg_center[2]};
    const Real ds2 = gxx*dx[0]*dx[0] + gyy*dx[1]*dx[1] + gzz*dx[2]*dx[2]
                   + 2.0*(gxy*dx[0]*dx[1] + gxz*dx[0]*dx[2] + gyz*dx[1]*dx[2]);
    const Real inv_norm = 1.0 / sqrt(fmax(ds2, 0.0) + gpg_r_soft2);
    const Real oopsi2 = pow(chi_p, exp_oopsi2);
    const Real scale = fmax(alpha, gpg_alpha_floor) * v_gpg * oopsi2 * inv_norm;
    beta_gpg[0] = scale * dx[0];
    beta_gpg[1] = scale * dx[1];
    beta_gpg[2] = scale * dx[2];
  }
};

//----------------------------------------------------------------------------------------
//! \fn GaugeExt MakeGaugeExt
//! \brief the terms for the current positions of the trackers (called once per stage).
//! TrackerList is the vector of pointers to CompactObjectTracker of the Z4c class; the
//! caller includes z4c/compact_object_tracker.hpp.

template <class TrackerList>
GaugeExt MakeGaugeExt(const GaugeExtOptions &go, const TrackerList &trackers) {
  GaugeExt gx;
  gx.leak_rate = go.lapse_leak;
  gx.leak_log0 = std::log(go.lapse_leak_alpha);
  gx.npunc = 0;
  for (int n = 0; n < kGaugeExtMaxPunc; ++n) {
    gx.px[n] = 0.0; gx.py[n] = 0.0; gx.pz[n] = 0.0;
    gx.amp[n] = 0.0; gx.iw2[n] = 0.0;
  }
  gx.gpg_on = go.gpg_enable;
  gx.gpg_replace_eta = go.gpg_replace_eta;
  gx.gpg_alpha_inf = go.gpg_alpha_inf;
  gx.gpg_alpha_floor = go.gpg_alpha_floor;
  gx.gpg_chi_crit = go.gpg_chi_crit;
  gx.gpg_eta_alpha = go.gpg_eta_alpha;
  gx.gpg_eta_beta = go.gpg_eta_beta;
  gx.gpg_c_beta = go.gpg_c_beta;
  gx.gpg_chi_pow = go.gpg_chi_pow;
  gx.gpg_delta_v3 = go.gpg_delta_v * go.gpg_delta_v * go.gpg_delta_v;
  gx.gpg_r_soft2 = go.gpg_r_soft * go.gpg_r_soft;
  gx.gpg_vmax = go.gpg_vmax;
  gx.gpg_center[0] = go.gpg_cx;
  gx.gpg_center[1] = go.gpg_cy;
  gx.gpg_center[2] = go.gpg_cz;
  if (go.gpg_enable && go.gpg_use_tracker && !trackers.empty()) {
    gx.gpg_center[0] = trackers[0]->GetPos(0);
    gx.gpg_center[1] = trackers[0]->GetPos(1);
    gx.gpg_center[2] = trackers[0]->GetPos(2);
  }
  if (!go.eta_profile) { return gx; }

  // black holes with a stated mass, in the order of the trackers
  Real mmin = -1.0;
  for (auto &pt : trackers) {
    const Real m = pt->GetMass();
    if (m > 0.0 && (mmin < 0.0 || m < mmin)) { mmin = m; }
  }
  for (auto &pt : trackers) {
    const Real m = pt->GetMass();
    if (m <= 0.0) { continue; }
    if (gx.npunc == kGaugeExtMaxPunc) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                << std::endl << "shift_eta_profile takes at most "
                << kGaugeExtMaxPunc << " trackers with a mass" << std::endl;
      std::exit(EXIT_FAILURE);
    }
    const int n = gx.npunc++;
    gx.px[n] = pt->GetPos(0);
    gx.py[n] = pt->GetPos(1);
    gx.pz[n] = pt->GetPos(2);
    gx.amp[n] = go.eta_mref/m - 1.0;
    const Real w = go.eta_width*(go.eta_width_local ? m : mmin);
    gx.iw2[n] = 1.0/(w*w);
  }
  return gx;
}

//----------------------------------------------------------------------------------------
//! \fn void AddGaugeExt
//! \brief adds the two terms to the right-hand sides of the lapse and of the shift:
//!   d_t alpha    += LapseLeak(alpha)
//!   d_t beta^i   -= (eta(x) - eta_0) beta^i      (the main loop has subtracted eta_0 beta^i)
//! PackT is MeshBlockPack and Z4cT is Z4c (template parameters so that this header needs
//! neither definition).

template <class PackT, class Z4cT>
void AddGaugeExt(PackT *pmbp, Z4cT *pz4c, const GaugeExt gx) {
  const bool leak = (gx.leak_rate > 0.0);
  const bool eta = (gx.npunc > 0);
  const bool gpg = gx.gpg_on;
  if (!leak && !eta && !gpg) { return; }

  auto &indcs = pmbp->pmesh->mb_indcs;
  auto &size = pmbp->pmb->mb_size;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmbp->nmb_thispack;
  const Real eta0 = pz4c->opt.shift_eta;
  const Real exp_oopsi2 = -2.0 / pz4c->opt.chi_psi_power;
  auto &z4c = pz4c->z4c;
  auto &rhs = pz4c->rhs;

  par_for("z4c gauge ext", DevExeSpace(), 0, nmb-1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    if (leak) {
      rhs.alpha(m,k,j,i) += gx.LapseLeak(z4c.alpha(m,k,j,i));
    }
    const Real x1 = (eta || gpg)
        ? CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max) : 0.0;
    const Real x2 = (eta || gpg)
        ? CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max) : 0.0;
    const Real x3 = (eta || gpg)
        ? CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max) : 0.0;
    if (eta) {
      const Real deta = eta0*(gx.EtaFactor(x1, x2, x3) - 1.0);
      for (int a = 0; a < 3; ++a) {
        rhs.beta_u(m,a,k,j,i) -= deta*z4c.beta_u(m,a,k,j,i);
      }
    }
    if (gpg) {
      const Real alp = z4c.alpha(m,k,j,i);
      const Real chi = z4c.chi(m,k,j,i);
      const Real alp_t = gx.GPGAlphaTarget(chi);
      rhs.alpha(m,k,j,i) += gx.gpg_eta_alpha * (alp_t - alp);

      Real beta_t[3];
      gx.GPGBetaTarget(alp_t, chi, exp_oopsi2,
                       z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i), z4c.g_dd(m,0,2,k,j,i),
                       z4c.g_dd(m,1,1,k,j,i), z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i),
                       x1, x2, x3, beta_t);
      for (int a = 0; a < 3; ++a) {
        if (gx.gpg_replace_eta) {
          rhs.beta_u(m,a,k,j,i) += eta0 * z4c.beta_u(m,a,k,j,i);
        }
        rhs.beta_u(m,a,k,j,i) += gx.gpg_eta_beta * (beta_t[a] - z4c.beta_u(m,a,k,j,i));
      }
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn void ApplyGPGInitialSlice
//! \brief Initialize Z4c & ADM (alpha, beta^i) across full MeshBlocks (including ghosts)
//! to the smooth horizon-penetrating GPG profile without altering (gamma_ij, K_ij, T_munu),
//! so initial constraints remain identically satisfied while avoiding t=0 pre-collapsed
//! throat freeze-out at |Q|/M -> 1.

template <class PackT, class Z4cT>
void ApplyGPGInitialSlice(PackT *pmbp, Z4cT *pz4c, const GaugeExt gx) {
  if (!gx.gpg_on) return;
  auto &indcs = pmbp->pmesh->mb_indcs;
  auto &size = pmbp->pmb->mb_size;
  const int is = indcs.is;
  const int js = indcs.js;
  const int ks = indcs.ks;
  const int ng = indcs.ng;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng;
  const int n2 = (nx2 > 1) ? (nx2 + 2 * ng) : 1;
  const int n3 = (nx3 > 1) ? (nx3 + 2 * ng) : 1;
  const int nmb = pmbp->nmb_thispack;
  const bool multi_d = pmbp->pmesh->multi_d;
  const bool three_d = pmbp->pmesh->three_d;
  const Real exp_oopsi2 = -2.0 / pz4c->opt.chi_psi_power;
  const bool has_adm = (pmbp->padm != nullptr);

  auto &z4c = pz4c->z4c;
  auto adm_v = has_adm ? pmbp->padm->adm : decltype(pmbp->padm->adm)();

  par_for("z4c_gpg_init_slice", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const RegionSize &sz = size.d_view(m);
    const Real x1 = CellCenterX(i - is, nx1, sz.x1min, sz.x1max);
    const Real x2 = multi_d ? CellCenterX(j - js, nx2, sz.x2min, sz.x2max) : 0.0;
    const Real x3 = three_d ? CellCenterX(k - ks, nx3, sz.x3min, sz.x3max) : 0.0;

    const Real chi = z4c.chi(m, k, j, i);
    const Real alp_t = gx.GPGAlphaTarget(chi);
    Real beta_t[3];
    gx.GPGBetaTarget(alp_t, chi, exp_oopsi2,
                     z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i), z4c.g_dd(m,0,2,k,j,i),
                     z4c.g_dd(m,1,1,k,j,i), z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i),
                     x1, x2, x3, beta_t);

    z4c.alpha(m, k, j, i) = alp_t;
    for (int a = 0; a < 3; ++a) {
      z4c.beta_u(m, a, k, j, i) = beta_t[a];
    }
    if (has_adm) {
      adm_v.alpha(m, k, j, i) = alp_t;
      for (int a = 0; a < 3; ++a) {
        adm_v.beta_u(m, a, k, j, i) = beta_t[a];
      }
    }
  });
}

} // namespace z4c
#endif // Z4C_Z4C_GAUGE_EXT_HPP_
