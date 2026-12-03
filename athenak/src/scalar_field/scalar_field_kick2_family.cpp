//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_kick2_family.cpp
//! \brief Further members of the family of stochastic kicks that keep the constraints at
//! second order (<scalar_field> noise_kick_consistent = k | pi | flow | time; true is k,
//! the member of scalar_field_kick2.cpp, whose arithmetic this file does not touch).
//!
//! Derivation: tracks/core/JOURNAL-kick-family.md, entry 1, and section 8.8 of
//! tracks/core/interfaces/kick_second_order.md.  With the first-order kicks (sPi, sK,
//! sA_ij) and the rate J_H at which they change the Hamiltonian constraint (file
//! scalar_field_kick2.cpp), every member adds
//!   f                                   to d_t Pi   (the free scalar function),
//!   cK = -(3/(4 K)) (J_H - 16 pi Pi f)  to d_t Khat,
//!   cA_ij, longitudinal, from the momentum operator applied to the whole increment
//!                                       (the solve of scalar_field_kick2.cpp),
//! and the members differ in f alone:
//!   k     f = 0                              all of J_H into the expansion rate
//!   pi    f = J_H/(16 pi Pi)                 all of J_H into the field momentum (cK = 0)
//!   flow  f = (K Pi - V') dtau, cK = 12 pi Pi^2 dtau, dtau = -J_H/(16 pi Pi V')
//!                                            the momenta moved along the cell's own
//!                                            Friedmann flow
//!   time  f = d/dt [sPi dt_N],  dt_N = dN/(alpha_b H_b),  dN = N_loc - <N_loc>
//!                                            the kick of Pi applied at the cell's own
//!                                            number of e-folds (the slicing of the
//!                                            long-wavelength system of the two papers)
//! pi needs Pi != 0 and flow also V' != 0 in every cell (the run stops otherwise); time
//! needs noise_level = 0 (the background of the kicks is then part of the lockstep data,
//! whose time derivative gives d(sPi)/dt).

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "scalar_field/scalar_field.hpp"

namespace scalarfield {

namespace {

void Kick2FamilyFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in scalar_field_kick2_family.cpp" << std::endl << msg
            << std::endl;
  std::exit(EXIT_FAILURE);
}

// components of the work array k2_w (as in scalar_field_kick2.cpp)
enum {K2_G = 0, K2_DK = 6, K2_PHI = 12, K2_SPI = 13, K2_A = 14};

// members
enum {K2M_K = 0, K2M_PI = 1, K2M_FLOW = 2, K2M_TIME = 3};

} // namespace

//----------------------------------------------------------------------------------------
//! \fn bool ScalarField::Kick2Member
//! \brief value of noise_kick_consistent: false (off), true or k (the first member), pi,
//! flow, time; called from Kick2Init when the input has the option

bool ScalarField::Kick2Member(ParameterInput *pin) {
  const std::string val = pin->GetString("scalar_field", "noise_kick_consistent");
  k2_member = K2M_K;
  if (val == "k") {
    return true;
  } else if (val == "pi") {
    k2_member = K2M_PI;
  } else if (val == "flow") {
    k2_member = K2M_FLOW;
  } else if (val == "time") {
    k2_member = K2M_TIME;
  } else {
    // true, false and what ParameterInput reads as one of them, as before
    return pin->GetBoolean("scalar_field", "noise_kick_consistent");
  }
  if (k2_member == K2M_TIME && nopt.level != 0) {
    Kick2FamilyFatal("<scalar_field> noise_kick_consistent = time needs noise_level = 0 "
                     "(the background of the kicks as lockstep data)");
  }
  if (global_variable::my_rank == 0) {
    std::cout << "ScalarField: noise_kick_consistent = " << val << ": the Hamiltonian"
              << " part"
              << " of the second-order correction goes "
              << ((k2_member == K2M_PI) ? "into Pi" :
                  ((k2_member == K2M_FLOW) ? "into Pi and Khat along the cell's flow" :
                   "into the kick of Pi at the cell's own number of e-folds and Khat"))
              << std::endl;
  }
  return true;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::Kick2TimeDerivative
//! \brief member time: the field d/dt (kick_pi_fac I_R) of this stage into k2_dnoise.
//! The shell factors and the kick factor are functions of the lockstep data y; their
//! time derivative is the directional derivative along yrhs, taken as a central
//! difference.  One synthesis with the differenced factors; then the factors of the
//! stage are formed again from y0 (the same arithmetic, the same values).

void ScalarField::Kick2TimeDerivative() {
  if (k2_dnoise.extent(0) != u_noise.extent(0) || k2_dnoise.extent(1) != u_noise.extent(1)
      || k2_dnoise.extent(2) != u_noise.extent(2)) {
    Kokkos::realloc(k2_dnoise, u_noise.extent(0), u_noise.extent(1), u_noise.extent(2),
                    u_noise.extent(3), u_noise.extent(4));
  }
  const int ns = nshell;
  const Real h = 1.0e-4/stage_hub;
  const std::size_t ny = y0.size();
  std::vector<Real> yp(ny), fd(yrhs.size());
  std::vector<Real> dr(ns, 0.0), di(ns, 0.0);
  auto hr = Kokkos::create_mirror_view(shell_re);
  auto hi = Kokkos::create_mirror_view(shell_im);
  for (int side=0; side<2; ++side) {
    const Real sgn = (side == 0) ? 1.0 : -1.0;
    for (std::size_t n=0; n<ny; ++n) { yp[n] = y0[n] + sgn*h*yrhs[n]; }
    NoiseModeRHS(yp, fd);
    Kokkos::deep_copy(hr, shell_re);
    Kokkos::deep_copy(hi, shell_im);
    const Real c = sgn*kick_pi_fac/(2.0*h);
    for (int n=0; n<ns; ++n) {
      dr[n] += c*hr(n);
      di[n] += c*hi(n);
    }
  }
  for (int n=0; n<ns; ++n) {
    hr(n) = dr[n];
    hi(n) = di[n];
  }
  Kokkos::deep_copy(shell_re, hr);
  Kokkos::deep_copy(shell_im, hi);
  auto keep = u_noise;
  u_noise = k2_dnoise;
  NoiseSynthesize();
  u_noise = keep;
  NoiseModeRHS(y0, yrhs);   // the factors of the stage again
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::Kick2FamilyLoad
//! \brief step (1) of Kick2Apply for the members pi, flow and time: the kick increments
//! of the stage, J_H, the corrections f (added to the right-hand side of Pi) and cK
//! (added to that of Khat), and the physical metric, the increment of K_ab, phi and
//! sPi + f into the array of the mesh for the momentum operator

void ScalarField::Kick2FamilyLoad() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  const int member = k2_member;
  const bool do_k = nopt.kick_k, do_a = nopt.kick_a, do_pi = nopt.kick_pi;
  const bool do_t = tens_active && topt.kick;
  // member time: d(sPi)/dt, and the box means of this stage.  The e-fold lead dN of a
  // cell and its expansion rate are taken against the box means of the SAME stage, not
  // against the lockstep background: at an intermediate stage of the low-storage
  // integrator ln a of the lockstep and of the mesh differ by O((H dt)^2), 1e-3 here,
  // far above a first-order dN (journal entry 2); the means differ from the background
  // at second order, which changes f at third.
  Real alp = 1.0, hmean = stage_hub, lnchi_mean = 0.0;
  if (member == K2M_TIME) {
    if (do_pi) { Kick2TimeDerivative(); }
    Real mean[8];
    MeshMeans(mean);
    alp = mean[4];
    hmean = -mean[2]/3.0;
    lnchi_mean = std::log(mean[3]);
  }
  auto z0 = pz4c->u0;
  auto zrhs = pz4c->u_rhs;
  auto sf0 = u0;
  auto sfrhs = u_rhs;
  auto noise = u_noise;
  auto dnoise = k2_dnoise;
  auto tnoise = u_tnoise;
  auto off = k2_off;
  auto w = k2_w;
  const int ichi = z4c::Z4c::I_Z4C_CHI, igxx = z4c::Z4c::I_Z4C_GXX;
  const int ikh = z4c::Z4c::I_Z4C_KHAT, iaxx = z4c::Z4c::I_Z4C_AXX;
  const int ith = z4c::Z4c::I_Z4C_THETA;
  const Real fk = kick_k_fac, fa = kick_a_fac, fpi = kick_pi_fac, ft = kick_t_fac;
  const Real chipow = pz4c->opt.chi_psi_power;
  const Real psipow = 4.0/chipow;
  const Real hub = hmean, e1 = stage_eps1;
  const Real ialh = 1.0/(alp*hub);
  const SfPotential pot_ = pot;
  auto tab = pot_tab.d_view;

  // sums over the cells: corrections that are not finite, f^2, (d sPi/dt)^2
  Real nbad = 0.0, sumf = 0.0, sumd = 0.0;
  Kokkos::parallel_reduce("sf_kick2_family", Kokkos::MDRangePolicy<Kokkos::Rank<4>>(
      DevExeSpace(), {0, ks, js, is}, {nmb, ke + 1, je + 1, ie + 1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &bad, Real &af,
                Real &ad) {
    const int gi = off(m,0) + i - is, gj = off(m,1) + j - js, gk = off(m,2) + k - ks;
    Real gt[6], at[6], s[6];
    for (int n=0; n<6; ++n) {
      gt[n] = z0(m,igxx+n,k,j,i);
      at[n] = z0(m,iaxx+n,k,j,i);
      s[n] = 0.0;
    }
    Real sk = 0.0, spi = 0.0;
    if (do_k || do_a || do_pi) {
      const Real ir = noise(m,0,k,j,i);
      if (do_k) { sk = fk*ir; }
      if (do_pi) { spi = fpi*ir; }
      if (do_a) {
        const Real txx = noise(m,1,k,j,i), txy = noise(m,2,k,j,i), txz = noise(m,3,k,j,i);
        const Real tyy = noise(m,4,k,j,i), tyz = noise(m,5,k,j,i);
        const Real tzz = ir - txx - tyy;
        const Real third = ir/3.0;
        s[0] += fa*(third - txx);
        s[1] += fa*(-txy);
        s[2] += fa*(-txz);
        s[3] += fa*(third - tyy);
        s[4] += fa*(-tyz);
        s[5] += fa*(third - tzz);
      }
    }
    if (do_t) {
      const Real txx = tnoise(m,0,k,j,i), txy = tnoise(m,1,k,j,i);
      const Real txz = tnoise(m,2,k,j,i), tyy = tnoise(m,3,k,j,i);
      const Real tyz = tnoise(m,4,k,j,i);
      s[0] += ft*txx;
      s[1] += ft*txy;
      s[2] += ft*txz;
      s[3] += ft*tyy;
      s[4] += ft*tyz;
      s[5] += ft*(-(txx + tyy));
    }
    const Real det = adm::SpatialDet(gt[0], gt[1], gt[2], gt[3], gt[4], gt[5]);
    Real gu[6];
    adm::SpatialInv(1.0/det, gt[0], gt[1], gt[2], gt[3], gt[4], gt[5],
                    &gu[0], &gu[1], &gu[2], &gu[3], &gu[4], &gu[5]);
    // the kick on At_ij made trace-free with gt_ij (what Z4c keeps of it)
    const Real tr = gu[0]*s[0] + gu[3]*s[3] + gu[5]*s[5]
                    + 2.0*(gu[1]*s[1] + gu[2]*s[2] + gu[4]*s[4]);
    for (int n=0; n<6; ++n) { s[n] -= (1.0/3.0)*tr*gt[n]; }
    // At^ab s_ab
    const int sym[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    Real as = 0.0;
    for (int a=0; a<3; ++a)
    for (int b=0; b<3; ++b) {
      Real v = 0.0;
      for (int c=0; c<3; ++c)
      for (int d=0; d<3; ++d) {
        v += gu[sym[a][c]]*gu[sym[b][d]]*at[sym[c][d]];
      }
      as += v*s[sym[a][b]];
    }
    const Real chi = z0(m,ichi,k,j,i);
    const Real trk = z0(m,ikh,k,j,i) + 2.0*z0(m,ith,k,j,i);
    const Real phi = sf0(m,I_SF_PHI,k,j,i);
    const Real pif = sf0(m,I_SF_PI,k,j,i);
    const Real jh = (4.0/3.0)*trk*sk - 2.0*as - 16.0*M_PI*pif*spi;
    // the member: f on Pi, cK on Khat, (4/3) K cK - 16 pi Pi f = -J_H
    Real f = 0.0, ck = 0.0;
    if (member == K2M_PI) {
      f = jh/(16.0*M_PI*pif);
    } else if (member == K2M_FLOW) {
      Real v, dv;
      SfPotentialEval(pot_, tab, phi, v, dv);
      const Real dtau = -jh/(16.0*M_PI*pif*dv);
      ck = 12.0*M_PI*pif*pif*dtau;
      f = (trk*pif - dv)*dtau;
    } else {
      // time: f = d/dt [sPi dt_N], dt_N = dN/(alpha_b H_b), d(dt_N)/dt = (H - H_b)/H_b
      // + eps1 dN with N = (2/p) ln chi of the cell and H = -K/3, both against the box
      const Real dn = (2.0/chipow)*(log(chi) - lnchi_mean);
      const Real dspi = do_pi ? dnoise(m,0,k,j,i) : 0.0;
      f = dspi*dn*ialh + spi*((-trk/3.0 - hub)/hub + e1*dn);
      ad += dspi*dspi;
      ck = -0.75*(jh - 16.0*M_PI*pif*f)/trk;
    }
    if (!(f - f == 0.0) || !(ck - ck == 0.0)) { bad += 1.0; }
    af += f*f;
    zrhs(m,ikh,k,j,i) += ck;
    sfrhs(m,I_SF_PI,k,j,i) += f;
    w(K2_A,gk,gj,gi) = ck;        // for the report; the slot is overwritten later
    w(K2_A+1,gk,gj,gi) = jh;
    const Real psi4 = pow(chi, psipow);
    for (int n=0; n<6; ++n) {
      const Real g = psi4*gt[n];
      w(K2_G+n,gk,gj,gi) = g;
      w(K2_DK+n,gk,gj,gi) = psi4*s[n] + (1.0/3.0)*(sk + ck)*g;
    }
    w(K2_PHI,gk,gj,gi) = phi;
    w(K2_SPI,gk,gj,gi) = spi + f;
  }, nbad, sumf, sumd);
  if (k2_report > 0 && global_variable::my_rank == 0) {
    // one more line before that of Kick2Apply: the member's kick of Pi (and, for the
    // member time, the time derivative of the first-order kick of Pi)
    const Real nc = static_cast<Real>(k2_n[0])*static_cast<Real>(k2_n[1])*
                    static_cast<Real>(k2_n[2]);
    std::printf("ScalarField: noise_kick_consistent  time %.12e  member %d  rms f %.9e"
                "  d(sPi)/dt %.9e\n", pm->time, member, std::sqrt(sumf/nc),
                std::sqrt(sumd/nc));
  }
  if (nbad > 0.0) {
    Kick2FamilyFatal("<scalar_field> noise_kick_consistent: the correction of the member "
                     "is not finite in " + std::to_string(static_cast<int>(nbad))
                     + " cells at time "
                     + std::to_string(pm->time) + " (pi needs Pi != 0, flow also V' != "
                     "0, in every cell)");
  }
}

} // namespace scalarfield
