//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_kick2.cpp
//! \brief Stochastic kicks that keep the constraints at second order (<scalar_field>
//! noise_kick_consistent = true; off when absent: then nothing here is called and no
//! parameter is added).  Uniform periodic mesh, one MPI rank, one field, noise levels 0
//! and 1.
//!
//! Derivation and tests: tracks/core/interfaces/kick_second_order.md (sections 3 and 8)
//! and tracks/core/JOURNAL-kick-order2.md; reference python/nrpic/sf_kick2.py
//! (consistent_kick_correction).
//!
//! The kicks of the Mukhanov-Sasaki model (scalar: sA_ij on At_ij, sK on Khat, sPi on
//! Pi; tensor: -(1/2) alpha_b T^h_ij on At_ij) satisfy the linearised constraints.  On a
//! state that holds first-order perturbations they change the constraints of
//! Z4c::ADMConstraints at second order, at the rates
//!   J_H = (4/3) K sK - 2 At^ab s_ab - 16 pi Pi sPi,
//!   J_a = g^cd D_d dK_ac - Gamma^e dK_ae - g^bc D_a dK_bc + (1/2) dK^bc D_a g_bc
//!         + 8 pi sPi D_a phi,       dK_ab = psi4 s_ab + (1/3) sK g_ab,
//! with s_ab the kick on At_ij made trace-free with gt_ij, g_ab = psi4 gt_ab the physical
//! metric and D_a the centred first difference of the mesh (the momentum operator of the
//! diagnostic applied to the increment).  This file adds, in every stage, the correction
//!   cK = -(3/4) J_H/K                                      to d_t Khat,
//!   cA_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W         to d_t At_ij,
//!   D_j cA_ij = -J_i[dK + (1/3) cK g]                      (flat operator, solved with
//!                                                           the first-difference symbol)
//! so that the increment of a stage changes the constraints at third order only.  The
//! choice is not unique (the Hamiltonian part could go into chi or Pi, a
//! transverse-traceless part of second order is free): interface text, section 8.1.
//!
//! The solve needs the fields of the whole mesh: they are copied into one array, the
//! differences are taken with periodic wrap-around, and each direction is transformed
//! line by line with the mixed-radix kernel of particles/nrpic_newton_fft.cpp (lengths
//! with the prime factors 2, 3, 5 and 7; complex data as two real components).

#include <algorithm>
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

void Kick2Fatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in scalar_field_kick2.cpp" << std::endl << msg
            << std::endl;
  std::exit(EXIT_FAILURE);
}

// components of the work array k2_w
enum {K2_G = 0, K2_DK = 6, K2_PHI = 12, K2_SPI = 13, K2_A = 14, K2_B = 16, K2_W = 18,
      K2_NCOMP = 24};

// order of the butterflies (as FftPermutation of nrpic_newton_fft.cpp)
void Kick2Permutation(const int n, const int *f, const int nf, const int offset,
                      const int stride, std::vector<int> &out) {
  if (nf == 0) {
    out.push_back(offset);
    return;
  }
  const int p = f[0];
  for (int r=0; r<p; ++r) {
    Kick2Permutation(n/p, f + 1, nf - 1, offset + r*stride, stride*p, out);
  }
}

struct Kick2Line {
  int n;
  int nfac;
  int fac[32];
};

// element e of the line (l1, l2) along direction dir
KOKKOS_INLINE_FUNCTION
Real &Kick2At(const DvceArray4D<Real> &a, const int c, const int dir, const int e,
              const int l1, const int l2) {
  return (dir == 0) ? a(c,l2,l1,e) : ((dir == 1) ? a(c,l2,e,l1) : a(c,e,l2,l1));
}

//! wave number times cell size of the centred first difference with ng ghost cells
Real Kick2Symbol(const Real kh, const int ng) {
  if (ng == 2) {
    return std::sin(kh);
  } else if (ng == 3) {
    return (4.0/3.0)*std::sin(kh) - (1.0/6.0)*std::sin(2.0*kh);
  }
  return 1.5*std::sin(kh) - 0.3*std::sin(2.0*kh) + (1.0/30.0)*std::sin(3.0*kh);
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::Kick2Init
//! \brief option noise_kick_consistent (read only if the input has it); called at the end
//! of NoiseInit

void ScalarField::Kick2Init(ParameterInput *pin) {
  kick2_on = false;
  kick2_ready = false;
  if (!pin->DoesParameterExist("scalar_field", "noise_kick_consistent")) return;
  if (!Kick2Member(pin)) return;   // true | k | pi | flow | time (.._kick2_family.cpp)
  Mesh *pm = pmy_pack->pmesh;
  if (nopt.model != kNoiseMS) {
    Kick2Fatal("<scalar_field> noise_kick_consistent = true needs noise = "
               "mukhanov_sasaki");
  }
  if (global_variable::nranks > 1) {
    Kick2Fatal("<scalar_field> noise_kick_consistent: one MPI rank only");
  }
  if (!(pm->strictly_periodic) || pm->multilevel) {
    Kick2Fatal("<scalar_field> noise_kick_consistent needs a uniform mesh that is "
               "periodic in all directions");
  }
  if (pmy_pack->nmb_thispack != pm->nmb_total) {
    Kick2Fatal("<scalar_field> noise_kick_consistent needs all MeshBlocks in one pack");
  }
  if (nfields > 1) {
    Kick2Fatal("<scalar_field> noise_kick_consistent is not implemented for several "
               "fields (nfields > 1)");
  }
  if (nopt.level == 2) {
    Kick2Fatal("<scalar_field> noise_kick_consistent is not implemented for noise_level "
               "= 2 (kicks with local coefficients)");
  }
  if (pmy_pack->pz4c == nullptr) {
    Kick2Fatal("<scalar_field> noise_kick_consistent needs the Z4c module");
  }
  k2_n[0] = pm->mesh_indcs.nx1;
  k2_n[1] = pm->mesh_indcs.nx2;
  k2_n[2] = pm->mesh_indcs.nx3;
  for (int d=0; d<3; ++d) {
    int rest = k2_n[d], nf = 0;
    const int primes[4] = {7, 5, 3, 2};
    for (int q=0; q<4; ++q) {
      while (rest % primes[q] == 0 && nf < 32) {
        k2_fac[d][nf++] = primes[q];
        rest /= primes[q];
      }
    }
    if (rest != 1 || k2_n[d] < 2) {
      Kick2Fatal("<scalar_field> noise_kick_consistent: the number of cells in each "
                 "direction must be a product of the factors 2, 3, 5 and 7 (found "
                 + std::to_string(k2_n[d]) + ")");
    }
    k2_nfac[d] = nf;
  }
  kick2_on = true;
  // noise_kick_consistent_report = N: one log line for each of the first N calls with
  // the rms of the sources and of the corrections (read only if present)
  k2_report = 0;
  if (pin->DoesParameterExist("scalar_field", "noise_kick_consistent_report")) {
    k2_report = pin->GetInteger("scalar_field", "noise_kick_consistent_report");
  }
  if (global_variable::my_rank == 0) {
    std::cout << "ScalarField: kicks consistent at second order (noise_kick_consistent):"
              << " Khat and longitudinal At_ij corrections in every stage, " << k2_n[0]
              << " x " << k2_n[1] << " x " << k2_n[2] << " cells" << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::Kick2Setup
//! \brief tables and work array, at the first use (the MeshBlocks exist then)

void ScalarField::Kick2Setup() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int ng = indcs.ng;
  const Real len[3] = {pm->mesh_size.x1max - pm->mesh_size.x1min,
                       pm->mesh_size.x2max - pm->mesh_size.x2min,
                       pm->mesh_size.x3max - pm->mesh_size.x3min};
  for (int d=0; d<3; ++d) {
    const int n = k2_n[d];
    std::vector<int> perm;
    perm.reserve(n);
    Kick2Permutation(n, k2_fac[d], k2_nfac[d], 0, 1, perm);
    Kokkos::realloc(k2_perm[d], n);
    Kokkos::realloc(k2_tw[d], 2, n);
    Kokkos::realloc(k2_kap[d], n);
    auto hp = Kokkos::create_mirror_view(k2_perm[d]);
    auto ht = Kokkos::create_mirror_view(k2_tw[d]);
    auto hk = Kokkos::create_mirror_view(k2_kap[d]);
    const Real h = len[d]/static_cast<Real>(n);
    for (int e=0; e<n; ++e) {
      hp(e) = perm[e];
      const Real arg = 2.0*M_PI*static_cast<Real>(e)/static_cast<Real>(n);
      ht(0,e) = std::cos(arg);
      ht(1,e) = std::sin(arg);
      // signed wave number; the first difference vanishes on the Nyquist plane
      const int ne = (2*e < n) ? e : ((2*e == n) ? 0 : e - n);
      hk(e) = Kick2Symbol(2.0*M_PI*static_cast<Real>(ne)/static_cast<Real>(n), ng)/h;
    }
    Kokkos::deep_copy(k2_perm[d], hp);
    Kokkos::deep_copy(k2_tw[d], ht);
    Kokkos::deep_copy(k2_kap[d], hk);
  }
  Kokkos::realloc(k2_w, K2_NCOMP, k2_n[2], k2_n[1], k2_n[0]);

  // first cell of each MeshBlock in the array of the mesh
  const int nmb = pmy_pack->nmb_thispack;
  Kokkos::realloc(k2_off, nmb, 3);
  auto ho = Kokkos::create_mirror_view(k2_off);
  auto szh = pmy_pack->pmb->mb_size.h_view;
  const int nb[3] = {indcs.nx1, indcs.nx2, indcs.nx3};
  for (int m=0; m<nmb; ++m) {
    const Real x0[3] = {szh(m).x1min, szh(m).x2min, szh(m).x3min};
    const Real dx[3] = {szh(m).dx1, szh(m).dx2, szh(m).dx3};
    const Real xm[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min, pm->mesh_size.x3min};
    for (int d=0; d<3; ++d) {
      const int off = static_cast<int>(std::lround((x0[d] - xm[d])/dx[d]));
      if (off < 0 || off + nb[d] > k2_n[d] || off % nb[d] != 0) {
        Kick2Fatal("noise_kick_consistent: a MeshBlock does not lie on the uniform mesh");
      }
      ho(m,d) = off;
    }
  }
  Kokkos::deep_copy(k2_off, ho);
  kick2_ready = true;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::Kick2Lines
//! \brief transform of all lines of k2_w along direction dir, from the components
//! (cs, cs+1) into (cd, cd+1) (real and imaginary part).  Forward: sum_j x_j exp(-2 pi i
//! j k/n); inverse: the conjugate, without the factor 1/n.

void ScalarField::Kick2Lines(const int dir, const bool inverse, const int cs,
                             const int cd) {
  Kick2Line ln;
  ln.n = k2_n[dir];
  ln.nfac = k2_nfac[dir];
  for (int q=0; q<32; ++q) { ln.fac[q] = (q < ln.nfac) ? k2_fac[dir][q] : 1; }
  const int n1 = (dir == 0) ? k2_n[1] : k2_n[0];
  const int n2 = (dir == 2) ? k2_n[1] : k2_n[2];
  const Real sgn = inverse ? 1.0 : -1.0;
  auto perm = k2_perm[dir];
  auto tw = k2_tw[dir];
  auto w = k2_w;
  par_for("sf_kick2_fft", DevExeSpace(), 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int l2, const int l1) {
    const int n = ln.n;
    for (int e=0; e<n; ++e) {
      const int s = perm(e);
      Kick2At(w, cd, dir, e, l1, l2) = Kick2At(w, cs, dir, s, l1, l2);
      Kick2At(w, cd + 1, dir, e, l1, l2) = Kick2At(w, cs + 1, dir, s, l1, l2);
    }
    int m = 1;                                  // length of the finished transforms
    for (int st=ln.nfac-1; st>=0; --st) {
      const int p = ln.fac[st];
      const int nb = m*p;                       // length after this stage
      const int tstep = n/nb;
      for (int b0=0; b0<n; b0+=nb) {
        for (int k=0; k<m; ++k) {
          if (p == 2) {
            const Real wr = tw(0,k*tstep), wi = sgn*tw(1,k*tstep);
            Real &xr0 = Kick2At(w, cd, dir, b0 + k, l1, l2);
            Real &xi0 = Kick2At(w, cd + 1, dir, b0 + k, l1, l2);
            Real &xr1 = Kick2At(w, cd, dir, b0 + k + m, l1, l2);
            Real &xi1 = Kick2At(w, cd + 1, dir, b0 + k + m, l1, l2);
            const Real tr = wr*xr1 - wi*xi1;
            const Real ti = wr*xi1 + wi*xr1;
            const Real yr = xr0, yi = xi0;
            xr0 = yr + tr; xi0 = yi + ti;
            xr1 = yr - tr; xi1 = yi - ti;
          } else {
            Real yr[7], yi[7];
            for (int r=0; r<p; ++r) {
              yr[r] = Kick2At(w, cd, dir, b0 + r*m + k, l1, l2);
              yi[r] = Kick2At(w, cd + 1, dir, b0 + r*m + k, l1, l2);
            }
            for (int q=0; q<p; ++q) {
              Real sr = yr[0], si = yi[0];
              for (int r=1; r<p; ++r) {
                const int it = ((r*(k + q*m)) % nb)*tstep;
                const Real wr = tw(0,it), wi = sgn*tw(1,it);
                sr += wr*yr[r] - wi*yi[r];
                si += wr*yi[r] + wi*yr[r];
              }
              Kick2At(w, cd, dir, b0 + q*m + k, l1, l2) = sr;
              Kick2At(w, cd + 1, dir, b0 + q*m + k, l1, l2) = si;
            }
          }
        }
      }
      m = nb;
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::Kick2Apply
//! \brief the corrections cK and cA_ij of this stage, added to the right-hand side of
//! the spacetime variables (called from ScalarField::Kick; the first-order kicks are
//! formed here again from the fields and factors of the stage, so the order of the two
//! additions does not matter)

void ScalarField::Kick2Apply() {
  if (!kick2_ready) { Kick2Setup(); }
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int ng = indcs.ng;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  const int n1 = k2_n[0], n2 = k2_n[1], n3 = k2_n[2];
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  auto z0 = pz4c->u0;
  auto zrhs = pz4c->u_rhs;
  auto sf0 = u0;
  auto noise = u_noise;
  auto tnoise = u_tnoise;
  auto off = k2_off;
  auto w = k2_w;
  const int ichi = z4c::Z4c::I_Z4C_CHI, igxx = z4c::Z4c::I_Z4C_GXX;
  const int ikh = z4c::Z4c::I_Z4C_KHAT, iaxx = z4c::Z4c::I_Z4C_AXX;
  const int ith = z4c::Z4c::I_Z4C_THETA;
  const bool do_k = nopt.kick_k, do_a = nopt.kick_a, do_pi = nopt.kick_pi;
  const bool do_t = tens_active && topt.kick;
  const Real fk = kick_k_fac, fa = kick_a_fac, fpi = kick_pi_fac, ft = kick_t_fac;
  const Real psipow = 4.0/pz4c->opt.chi_psi_power;

  // (1) physical metric and increment of K_ab of every cell; cK is local
  if (k2_member != 0) {
    Kick2FamilyLoad();   // members pi, flow, time (scalar_field_kick2_family.cpp)
  } else {
  par_for("sf_kick2_load", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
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
    Real au[3][3];
    for (int a=0; a<3; ++a)
    for (int b=0; b<3; ++b) {
      Real v = 0.0;
      for (int c=0; c<3; ++c)
      for (int d=0; d<3; ++d) {
        v += gu[sym[a][c]]*gu[sym[b][d]]*at[sym[c][d]];
      }
      au[a][b] = v;
    }
    Real as = 0.0;
    for (int a=0; a<3; ++a)
    for (int b=0; b<3; ++b) {
      as += au[a][b]*s[sym[a][b]];
    }
    const Real trk = z0(m,ikh,k,j,i) + 2.0*z0(m,ith,k,j,i);
    const Real pif = sf0(m,I_SF_PI,k,j,i);
    const Real jh = (4.0/3.0)*trk*sk - 2.0*as - 16.0*M_PI*pif*spi;
    const Real ck = -0.75*jh/trk;
    zrhs(m,ikh,k,j,i) += ck;
    w(K2_A,gk,gj,gi) = ck;        // for the report; the slot is overwritten below
    w(K2_A+1,gk,gj,gi) = jh;
    const Real psi4 = pow(z0(m,ichi,k,j,i), psipow);
    for (int n=0; n<6; ++n) {
      const Real g = psi4*gt[n];
      w(K2_G+n,gk,gj,gi) = g;
      w(K2_DK+n,gk,gj,gi) = psi4*s[n] + (1.0/3.0)*(sk + ck)*g;
    }
    w(K2_PHI,gk,gj,gi) = sf0(m,I_SF_PHI,k,j,i);
    w(K2_SPI,gk,gj,gi) = spi;
  });
  }

  // (2) minus the momentum operator of the diagnostic applied to the increment
  Real c1 = 0.5, c2 = 0.0, c3 = 0.0;
  if (ng == 3) {
    c1 = 2.0/3.0; c2 = -1.0/12.0;
  } else if (ng >= 4) {
    c1 = 0.75; c2 = -0.15; c3 = 1.0/60.0;
  }
  const int nst = (ng == 2) ? 1 : ((ng == 3) ? 2 : 3);
  const Real idx[3] = {static_cast<Real>(n1)/(pm->mesh_size.x1max - pm->mesh_size.x1min),
                       static_cast<Real>(n2)/(pm->mesh_size.x2max - pm->mesh_size.x2min),
                       static_cast<Real>(n3)/(pm->mesh_size.x3max - pm->mesh_size.x3min)};
  const Real ix0 = idx[0], ix1 = idx[1], ix2 = idx[2];
  par_for("sf_kick2_mom", DevExeSpace(), 0, n3-1, 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int k, const int j, const int i) {
    const int sym[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    const Real cf[3] = {c1, c2, c3};
    const Real ih[3] = {ix0, ix1, ix2};
    // first differences dg[d][n] = D_d g_n, dk[d][n] = D_d dK_n, dphi[d]
    Real dg[3][6], dk[3][6], dphi[3];
    for (int d=0; d<3; ++d) {
      for (int n=0; n<6; ++n) { dg[d][n] = 0.0; dk[d][n] = 0.0; }
      dphi[d] = 0.0;
      for (int s=1; s<=nst; ++s) {
        int ip = i, im = i, jp = j, jm = j, kp = k, km = k;
        if (d == 0) {
          ip = (i + s) % n1; im = (i - s + n1) % n1;
        } else if (d == 1) {
          jp = (j + s) % n2; jm = (j - s + n2) % n2;
        } else {
          kp = (k + s) % n3; km = (k - s + n3) % n3;
        }
        const Real c = cf[s-1]*ih[d];
        for (int n=0; n<6; ++n) {
          dg[d][n] += c*(w(K2_G+n,kp,jp,ip) - w(K2_G+n,km,jm,im));
          dk[d][n] += c*(w(K2_DK+n,kp,jp,ip) - w(K2_DK+n,km,jm,im));
        }
        dphi[d] += c*(w(K2_PHI,kp,jp,ip) - w(K2_PHI,km,jm,im));
      }
    }
    Real g[6], q[6];
    for (int n=0; n<6; ++n) { g[n] = w(K2_G+n,k,j,i); q[n] = w(K2_DK+n,k,j,i); }
    const Real det = adm::SpatialDet(g[0], g[1], g[2], g[3], g[4], g[5]);
    Real gu[6];
    adm::SpatialInv(1.0/det, g[0], g[1], g[2], g[3], g[4], g[5],
                    &gu[0], &gu[1], &gu[2], &gu[3], &gu[4], &gu[5]);
    // Gamma^e = g^cd g^ef Gamma_fdc, Gamma_fdc = (D_d g_cf + D_c g_df - D_f g_dc)/2
    Real gam[3] = {0.0, 0.0, 0.0};
    for (int f=0; f<3; ++f) {
      Real gf = 0.0;
      for (int c=0; c<3; ++c)
      for (int d=0; d<3; ++d) {
        gf += gu[sym[c][d]]*0.5*(dg[d][sym[c][f]] + dg[c][sym[d][f]] - dg[f][sym[d][c]]);
      }
      for (int e=0; e<3; ++e) { gam[e] += gu[sym[e][f]]*gf; }
    }
    // dK^bc
    Real qu[3][3];
    for (int b=0; b<3; ++b)
    for (int c=0; c<3; ++c) {
      Real v = 0.0;
      for (int d=0; d<3; ++d)
      for (int e=0; e<3; ++e) {
        v += gu[sym[b][d]]*gu[sym[c][e]]*q[sym[d][e]];
      }
      qu[b][c] = v;
    }
    const Real spi = w(K2_SPI,k,j,i);
    for (int a=0; a<3; ++a) {
      Real ma = 8.0*M_PI*spi*dphi[a];
      for (int c=0; c<3; ++c) {
        ma -= gam[c]*q[sym[a][c]];
        for (int d=0; d<3; ++d) {
          ma += gu[sym[c][d]]*dk[d][sym[a][c]];
          ma -= gu[sym[c][d]]*dk[a][sym[c][d]];
          ma += 0.5*qu[c][d]*dg[a][sym[c][d]];
        }
      }
      w(K2_W+2*a,k,j,i) = -ma;
      w(K2_W+2*a+1,k,j,i) = 0.0;
    }
  });

  const bool report = (k2_report > 0);
  Real rep[4] = {0.0, 0.0, 0.0, 0.0};   // sums of J_H^2, cK^2, J_a J_a, cA_ab cA_ab
  if (report) {
    Real s0 = 0.0, s1 = 0.0, s2 = 0.0;
    Kokkos::parallel_reduce("sf_kick2_rep", Kokkos::MDRangePolicy<Kokkos::Rank<3>>(
        DevExeSpace(), {0, 0, 0}, {n3, n2, n1}),
    KOKKOS_LAMBDA(const int k, const int j, const int i, Real &a0, Real &a1, Real &a2) {
      a0 += SQR(w(K2_A+1,k,j,i));
      a1 += SQR(w(K2_A,k,j,i));
      a2 += SQR(w(K2_W,k,j,i)) + SQR(w(K2_W+2,k,j,i)) + SQR(w(K2_W+4,k,j,i));
    }, s0, s1, s2);
    rep[0] = s0; rep[1] = s1; rep[2] = s2;
  }

  // (3) transforms of the three components (back into their own slots)
  for (int a=0; a<3; ++a) {
    Kick2Lines(0, false, K2_W + 2*a, K2_A);
    Kick2Lines(1, false, K2_A, K2_B);
    Kick2Lines(2, false, K2_B, K2_W + 2*a);
  }

  // (4) the vector W of the longitudinal correction: -kap^2 W_a - kap_a (kap.W)/3 = rhs_a
  auto kx = k2_kap[0];
  auto ky = k2_kap[1];
  auto kz = k2_kap[2];
  const Real norm = 1.0/(static_cast<Real>(n1)*static_cast<Real>(n2)*
                         static_cast<Real>(n3));
  par_for("sf_kick2_solve", DevExeSpace(), 0, n3-1, 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int k, const int j, const int i) {
    const Real kap[3] = {kx(i), ky(j), kz(k)};
    const Real kk = kap[0]*kap[0] + kap[1]*kap[1] + kap[2]*kap[2];
    if (kk > 0.0) {
      Real rr[3], ri[3];
      Real krr = 0.0, kri = 0.0;
      for (int a=0; a<3; ++a) {
        rr[a] = w(K2_W+2*a,k,j,i);
        ri[a] = w(K2_W+2*a+1,k,j,i);
        krr += kap[a]*rr[a];
        kri += kap[a]*ri[a];
      }
      const Real kwr = -0.75*krr/kk, kwi = -0.75*kri/kk;
      for (int a=0; a<3; ++a) {
        w(K2_W+2*a,k,j,i) = -norm*(rr[a] + kap[a]*kwr/3.0)/kk;
        w(K2_W+2*a+1,k,j,i) = -norm*(ri[a] + kap[a]*kwi/3.0)/kk;
      }
    } else {
      for (int a=0; a<6; ++a) { w(K2_W+a,k,j,i) = 0.0; }
    }
  });

  // (5) cA_ab = D_a W_b + D_b W_a - (2/3) delta_ab D.W, component by component
  for (int n=0; n<6; ++n) {
    const int ia[6] = {0, 0, 0, 1, 1, 2}, ib[6] = {0, 1, 2, 1, 2, 2};
    const int a = ia[n], b = ib[n];
    par_for("sf_kick2_ca", DevExeSpace(), 0, n3-1, 0, n2-1, 0, n1-1,
    KOKKOS_LAMBDA(const int k, const int j, const int i) {
      const Real kap[3] = {kx(i), ky(j), kz(k)};
      const Real war = w(K2_W+2*a,k,j,i), wai = w(K2_W+2*a+1,k,j,i);
      const Real wbr = w(K2_W+2*b,k,j,i), wbi = w(K2_W+2*b+1,k,j,i);
      // i kap times a complex number: (re, im) -> (-kap im, kap re)
      Real cr = -(kap[a]*wbi + kap[b]*wai);
      Real ci = kap[a]*wbr + kap[b]*war;
      if (a == b) {
        Real dr = 0.0, di = 0.0;
        for (int c=0; c<3; ++c) {
          dr += kap[c]*w(K2_W+2*c,k,j,i);
          di += kap[c]*w(K2_W+2*c+1,k,j,i);
        }
        cr += (2.0/3.0)*di;
        ci -= (2.0/3.0)*dr;
      }
      w(K2_A,k,j,i) = cr;
      w(K2_A+1,k,j,i) = ci;
    });
    Kick2Lines(0, true, K2_A, K2_B);
    Kick2Lines(1, true, K2_B, K2_A);
    Kick2Lines(2, true, K2_A, K2_B);
    par_for("sf_kick2_store", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const int gi = off(m,0) + i - is, gj = off(m,1) + j - js, gk = off(m,2) + k - ks;
      zrhs(m,iaxx+n,k,j,i) += w(K2_B,gk,gj,gi);
    });
    if (report) {
      Real s3 = 0.0;
      Kokkos::parallel_reduce("sf_kick2_rep2", Kokkos::MDRangePolicy<Kokkos::Rank<3>>(
          DevExeSpace(), {0, 0, 0}, {n3, n2, n1}),
      KOKKOS_LAMBDA(const int k, const int j, const int i, Real &a3) {
        a3 += SQR(w(K2_B,k,j,i));
      }, s3);
      rep[3] += ((a == b) ? 1.0 : 2.0)*s3;
    }
  }
  if (report) {
    --k2_report;
    const Real nc = static_cast<Real>(n1)*static_cast<Real>(n2)*static_cast<Real>(n3);
    if (global_variable::my_rank == 0) {
      std::printf("ScalarField: noise_kick_consistent  time %.12e  rms J_H %.9e  cK %.9e"
                  "  J_a - (2/3) D_a cK %.9e  cA %.9e\n", pm->time, std::sqrt(rep[0]/nc),
                  std::sqrt(rep[1]/nc), std::sqrt(rep[2]/nc), std::sqrt(rep[3]/nc));
    }
  }
}

} // namespace scalarfield
