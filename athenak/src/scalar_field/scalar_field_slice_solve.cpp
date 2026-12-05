//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_slice_solve.cpp
//! \brief Initial slice of the stochastic-inflation runs with both constraints solved
//! (<problem> slice_constraints = solved; off when absent: then nothing here is called
//! and no parameter is added).  Uniform periodic mesh, one MPI rank, one field.
//!
//! Derivation and tests: tracks/core/interfaces/vacuum_slice.md and
//! tracks/core/JOURNAL-vacuum-slice.md; reference python/nrpic/sf_vacuum.py (solve).
//!
//! The slice of scalar_field_slice.cpp (the hypersurface of the longitudinal gauge at t*,
//! delta K = 12 pi Pi_b delta phi for every mode, At_ij = 0, and the tensor part when it
//! is on) satisfies the linearised constraints.  What it leaves in the constraints of
//! Z4c::ADMConstraints is second order: the energy of the perturbations in H and their
//! momentum density -Pi D_i phi in M_i.  This file keeps the field content (phi, Pi),
//! gt_ij, and the inhomogeneous part of K, and changes
//!   chi     by the part of H at non-zero wave vectors:  delta chi_k = H_k/(2 q^2),
//!   K_0     (the homogeneous part of Khat) by the box mean of H:
//!           delta K_0 = -(3/4) <H>/<K>     (the mean expansion carries the energy of the
//!                                           perturbations; <chi> is not changed),
//!   At_ij   by a longitudinal part, <chi> D_j dAt_ij = -M_i,
//!           dAt_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W, made trace-free with gt_ij,
//! with q^2 the symbol of the second difference (the Ricci scalar of the diagnostic for
//! a conformal factor) and D the centred first difference, and repeats this with the
//! residuals of the new state until they stop falling: a defect correction whose
//! residual is the diagnostic itself (the operations of Z4c::ADMConstraints with the
//! sources of ScalarField::AssembleSources, on one array of the whole mesh with periodic
//! wrap-around), so the converged slice satisfies the constraints of the code to
//! rounding, with or without the tensor part.  It contracts by about the amplitude of
//! the perturbations per iteration.
//!
//! Not removed: the part of M_i on the wave vectors where the first difference vanishes,
//! i.e. its box mean (8 pi times the net momentum of the realisation, a condition on the
//! first-order data that no metric of the torus can absorb: interface text, section 5)
//! and the seven Nyquist corners.  Its rms is printed.
//!
//! The transforms, the wave-number tables and the work array are those of the kicks
//! consistent at second order (scalar_field_kick2.cpp); the work array is released at
//! the end.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "scalar_field/scalar_field.hpp"

namespace scalarfield {

namespace {

void SolveFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in scalar_field_slice_solve.cpp" << std::endl << msg
            << std::endl;
  std::exit(EXIT_FAILURE);
}

// components of the work array k2_w during the solve
enum {VS_G = 0, VS_K = 6, VS_PHI = 12, VS_PI = 13, VS_EL = 14, VS_H = 15, VS_M = 17,
      VS_A = 23, VS_B = 25, VS_TRK = 27, VS_CHI = 28, VS_NCOMP = 29};

//! minus the symbol of the centred second difference times h^2 (as in
//! scalar_field_slice.cpp)
Real SolveSecondSymbol(const Real kh, const int ng) {
  if (ng == 2) {
    return 2.0 - 2.0*std::cos(kh);
  } else if (ng == 3) {
    return 5.0/2.0 - (8.0/3.0)*std::cos(kh) + (1.0/6.0)*std::cos(2.0*kh);
  }
  return 49.0/18.0 - 3.0*std::cos(kh) + 0.3*std::cos(2.0*kh)
         - (1.0/45.0)*std::cos(3.0*kh);
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn bool ScalarField::SliceSolveRequested
//! \brief <problem> slice_constraints = none | solved (read only if the input has it)

bool ScalarField::SliceSolveRequested(ParameterInput *pin) {
  if (!pin->DoesParameterExist("problem", "slice_constraints")) return false;
  const std::string v = pin->GetString("problem", "slice_constraints");
  if (v.compare("none") == 0) return false;
  if (v.compare("solved") != 0) {
    SolveFatal("<problem> slice_constraints must be none or solved (the slice without "
               "the option satisfies the linearised constraints already: there is no "
               "value linear)");
  }
  return true;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::SliceSolve
//! \brief solves both constraints on the slice that InitialSlice has written (active
//! cells of all MeshBlocks; called at its end)

void ScalarField::SliceSolve(ParameterInput *pin) {
  Mesh *pm = pmy_pack->pmesh;
  if (global_variable::nranks > 1) {
    SolveFatal("<problem> slice_constraints = solved: one MPI rank only");
  }
  if (!(pm->strictly_periodic) || pm->multilevel) {
    SolveFatal("<problem> slice_constraints = solved needs a uniform mesh that is "
               "periodic in all directions");
  }
  if (pmy_pack->nmb_thispack != pm->nmb_total) {
    SolveFatal("<problem> slice_constraints = solved needs all MeshBlocks in one pack");
  }
  if (nfields > 1) {
    SolveFatal("<problem> slice_constraints = solved is not implemented for several "
               "fields (nfields > 1)");
  }
  if (!opt.couple) {
    SolveFatal("<problem> slice_constraints = solved needs <scalar_field> couple = true "
               "(the constraints hold the sources of the field)");
  }
  Real tol = 1.0e-13;
  int maxit = 60;
  bool do_mom = true;
  if (pin->DoesParameterExist("problem", "slice_solve_tol")) {
    tol = pin->GetReal("problem", "slice_solve_tol");
  }
  if (pin->DoesParameterExist("problem", "slice_solve_maxit")) {
    maxit = pin->GetInteger("problem", "slice_solve_maxit");
  }
  if (pin->DoesParameterExist("problem", "slice_solve_momentum")) {
    do_mom = pin->GetBoolean("problem", "slice_solve_momentum");
  }

  // ---- transforms and tables of scalar_field_kick2.cpp
  if (!kick2_on) {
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
        SolveFatal("<problem> slice_constraints = solved: the number of cells in each "
                   "direction must be a product of the factors 2, 3, 5 and 7 (found "
                   + std::to_string(k2_n[d]) + ")");
      }
      k2_nfac[d] = nf;
    }
  }
  if (!kick2_ready) { Kick2Setup(); }
  const int n1 = k2_n[0], n2 = k2_n[1], n3 = k2_n[2];
  Kokkos::realloc(k2_w, VS_NCOMP, n3, n2, n1);

  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int ng = indcs.ng;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  auto z0 = pz4c->u0;
  auto sf0 = u0;
  auto off = k2_off;
  auto w = k2_w;
  const int ichi = z4c::Z4c::I_Z4C_CHI, igxx = z4c::Z4c::I_Z4C_GXX;
  const int ikh = z4c::Z4c::I_Z4C_KHAT, iaxx = z4c::Z4c::I_Z4C_AXX;
  const int ith = z4c::Z4c::I_Z4C_THETA;
  const Real psipow = 4.0/pz4c->opt.chi_psi_power;
  const SfPotential pot_ = pot;
  auto tab = pot_tab.d_view;

  const Real len[3] = {pm->mesh_size.x1max - pm->mesh_size.x1min,
                       pm->mesh_size.x2max - pm->mesh_size.x2min,
                       pm->mesh_size.x3max - pm->mesh_size.x3min};
  const Real ix0 = static_cast<Real>(n1)/len[0];
  const Real ix1 = static_cast<Real>(n2)/len[1];
  const Real ix2 = static_cast<Real>(n3)/len[2];

  // q^2 of each direction (minus the symbol of the second difference)
  DvceArray1D<Real> vq[3];
  for (int d=0; d<3; ++d) {
    const int n = k2_n[d];
    Kokkos::realloc(vq[d], n);
    auto hq = Kokkos::create_mirror_view(vq[d]);
    const Real h = len[d]/static_cast<Real>(n);
    hq(0) = 0.0;   // exactly: the rounding of the symbol at k = 0 has either sign
    for (int e=1; e<n; ++e) {
      hq(e) = SolveSecondSymbol(2.0*M_PI*static_cast<Real>(e)/static_cast<Real>(n), ng)
              /(h*h);
    }
    Kokkos::deep_copy(vq[d], hq);
  }
  auto qx = vq[0];
  auto qy = vq[1];
  auto qz = vq[2];
  auto kx = k2_kap[0];
  auto ky = k2_kap[1];
  auto kz = k2_kap[2];

  // coefficients of the centred differences (utils/finite_diff.hpp)
  Real c1 = 0.5, c2 = 0.0, c3 = 0.0;
  Real s0 = -2.0, s1 = 1.0, s2 = 0.0, s3 = 0.0;
  if (ng == 3) {
    c1 = 2.0/3.0; c2 = -1.0/12.0;
    s0 = -5.0/2.0; s1 = 4.0/3.0; s2 = -1.0/12.0;
  } else if (ng >= 4) {
    c1 = 0.75; c2 = -0.15; c3 = 1.0/60.0;
    s0 = -49.0/18.0; s1 = 1.5; s2 = -0.15; s3 = 1.0/90.0;
  }
  const int nst = (ng == 2) ? 1 : ((ng == 3) ? 2 : 3);
  const Real ncell = static_cast<Real>(n1)*static_cast<Real>(n2)*static_cast<Real>(n3);
  const Real norm = 1.0/ncell;
  const Real hmin = std::min(len[0]/n1, std::min(len[1]/n2, len[2]/n3));

  Real err = 0.0, err_last = 0.0, err0 = 0.0;
  Real rms_h = 0.0, rms_m = 0.0, rms_null = 0.0, kbar = 0.0, cbar = 1.0, kbar0 = 0.0;
  Real mean_m[3] = {0.0, 0.0, 0.0};
  int it = 0;
  while (true) {
    // (1) physical metric, extrinsic curvature and field of every cell
    par_for("sf_solve_load", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const int gi = off(m,0) + i - is, gj = off(m,1) + j - js, gk = off(m,2) + k - ks;
      const Real chi = z0(m,ichi,k,j,i);
      const Real psi4 = pow(chi, psipow);
      const Real trk = z0(m,ikh,k,j,i) + 2.0*z0(m,ith,k,j,i);
      for (int n=0; n<6; ++n) {
        const Real g = psi4*z0(m,igxx+n,k,j,i);
        w(VS_G+n,gk,gj,gi) = g;
        w(VS_K+n,gk,gj,gi) = psi4*z0(m,iaxx+n,k,j,i) + (1.0/3.0)*trk*g;
      }
      const Real phi = sf0(m,I_SF_PHI,k,j,i);
      const Real pif = sf0(m,I_SF_PI,k,j,i);
      Real v, dv;
      SfPotentialEval(pot_, tab, phi, v, dv);
      w(VS_PHI,gk,gj,gi) = phi;
      w(VS_PI,gk,gj,gi) = pif;
      w(VS_EL,gk,gj,gi) = 0.5*pif*pif + v;
      w(VS_TRK,gk,gj,gi) = trk;
      w(VS_CHI,gk,gj,gi) = chi;
    });
    // box means of K and chi, summed over the array of the mesh (the same order for any
    // division into MeshBlocks)
    Real sum_k = 0.0, sum_c = 0.0;
    Kokkos::parallel_reduce("sf_solve_means", Kokkos::MDRangePolicy<Kokkos::Rank<3>>(
        DevExeSpace(), {0, 0, 0}, {n3, n2, n1}),
    KOKKOS_LAMBDA(const int k, const int j, const int i, Real &a0, Real &a1) {
      a0 += w(VS_TRK,k,j,i);
      a1 += w(VS_CHI,k,j,i);
    }, sum_k, sum_c);
    kbar = sum_k/ncell;
    cbar = sum_c/ncell;
    if (it == 0) { kbar0 = kbar; }

    // (2) H and M_a as Z4c::ADMConstraints forms them, with the sources of
    //     ScalarField::AssembleSources
    Real sum_h = 0.0, sum_h2 = 0.0, sum_m0 = 0.0, sum_m1 = 0.0, sum_m2 = 0.0;
    Kokkos::parallel_reduce("sf_solve_res", Kokkos::MDRangePolicy<Kokkos::Rank<3>>(
        DevExeSpace(), {0, 0, 0}, {n3, n2, n1}),
    KOKKOS_LAMBDA(const int k, const int j, const int i, Real &a0, Real &a1, Real &a2,
                  Real &a3, Real &a4) {
      const int sym[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
      const Real cf[3] = {c1, c2, c3};
      const Real cs[4] = {s0, s1, s2, s3};
      const Real ih[3] = {ix0, ix1, ix2};
      const int nn[3] = {n1, n2, n3};
      const int p0[3] = {i, j, k};
      // first differences dg[d][n] = D_d g_n, dk[d][n] = D_d K_n, dphi[d];
      // second differences of the diagonal ddg[d][d][n]
      Real dg[3][6], dk[3][6], dphi[3], ddg[3][3][6];
      for (int d=0; d<3; ++d) {
        for (int n=0; n<6; ++n) {
          dg[d][n] = 0.0;
          dk[d][n] = 0.0;
          ddg[d][d][n] = cs[0]*w(VS_G+n,k,j,i);
        }
        dphi[d] = 0.0;
        for (int s=1; s<=nst; ++s) {
          int pp[3] = {p0[0], p0[1], p0[2]};
          int pq[3] = {p0[0], p0[1], p0[2]};
          pp[d] = (p0[d] + s) % nn[d];
          pq[d] = (p0[d] - s + nn[d]) % nn[d];
          const Real c = cf[s-1]*ih[d];
          for (int n=0; n<6; ++n) {
            const Real gp = w(VS_G+n,pp[2],pp[1],pp[0]);
            const Real gm = w(VS_G+n,pq[2],pq[1],pq[0]);
            dg[d][n] += c*(gp - gm);
            ddg[d][d][n] += cs[s]*(gp + gm);
            dk[d][n] += c*(w(VS_K+n,pp[2],pp[1],pp[0]) - w(VS_K+n,pq[2],pq[1],pq[0]));
          }
          dphi[d] += c*(w(VS_PHI,pp[2],pp[1],pp[0]) - w(VS_PHI,pq[2],pq[1],pq[0]));
        }
        for (int n=0; n<6; ++n) { ddg[d][d][n] *= ih[d]*ih[d]; }
      }
      // mixed second differences: the product of two first differences
      for (int a=0; a<3; ++a)
      for (int b=a+1; b<3; ++b) {
        Real acc[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
        for (int s=1; s<=nst; ++s)
        for (int t=1; t<=nst; ++t) {
          int ppp[3] = {p0[0], p0[1], p0[2]};
          int ppm[3] = {p0[0], p0[1], p0[2]};
          int pmp[3] = {p0[0], p0[1], p0[2]};
          int pmm[3] = {p0[0], p0[1], p0[2]};
          const int ap = (p0[a] + s) % nn[a], am = (p0[a] - s + nn[a]) % nn[a];
          const int bp = (p0[b] + t) % nn[b], bm = (p0[b] - t + nn[b]) % nn[b];
          ppp[a] = ap; ppp[b] = bp;
          ppm[a] = ap; ppm[b] = bm;
          pmp[a] = am; pmp[b] = bp;
          pmm[a] = am; pmm[b] = bm;
          const Real c = cf[s-1]*cf[t-1]*ih[a]*ih[b];
          for (int n=0; n<6; ++n) {
            acc[n] += c*(w(VS_G+n,ppp[2],ppp[1],ppp[0]) - w(VS_G+n,ppm[2],ppm[1],ppm[0])
                         - w(VS_G+n,pmp[2],pmp[1],pmp[0]) + w(VS_G+n,pmm[2],pmm[1],pmm[0]));
          }
        }
        for (int n=0; n<6; ++n) {
          ddg[a][b][n] = acc[n];
          ddg[b][a][n] = acc[n];
        }
      }
      Real g[6], q[6];
      for (int n=0; n<6; ++n) { g[n] = w(VS_G+n,k,j,i); q[n] = w(VS_K+n,k,j,i); }
      const Real det = adm::SpatialDet(g[0], g[1], g[2], g[3], g[4], g[5]);
      Real gu[6];
      adm::SpatialInv(1.0/det, g[0], g[1], g[2], g[3], g[4], g[5],
                      &gu[0], &gu[1], &gu[2], &gu[3], &gu[4], &gu[5]);
      // Christoffel symbols: gd[c][a][b] = Gamma_cab, gam[c][a][b] = Gamma^c_ab
      Real gd[3][3][3], gam[3][3][3];
      for (int c=0; c<3; ++c)
      for (int a=0; a<3; ++a)
      for (int b=0; b<3; ++b) {
        gd[c][a][b] = 0.5*(dg[a][sym[b][c]] + dg[b][sym[a][c]] - dg[c][sym[a][b]]);
      }
      for (int c=0; c<3; ++c)
      for (int a=0; a<3; ++a)
      for (int b=0; b<3; ++b) {
        Real v = 0.0;
        for (int d=0; d<3; ++d) { v += gu[sym[c][d]]*gd[d][a][b]; }
        gam[c][a][b] = v;
      }
      // Ricci scalar
      Real ric = 0.0;
      for (int a=0; a<3; ++a)
      for (int b=0; b<3; ++b) {
        Real rab = 0.0;
        for (int c=0; c<3; ++c)
        for (int d=0; d<3; ++d) {
          Real v = 0.0;
          for (int e=0; e<3; ++e) {
            v += gam[e][a][c]*gd[e][b][d] - gam[e][a][b]*gd[e][c][d];
          }
          v += 0.5*(-ddg[c][d][sym[a][b]] - ddg[a][b][sym[c][d]]
                    + ddg[a][c][sym[b][d]] + ddg[b][c][sym[a][d]]);
          rab += gu[sym[c][d]]*v;
        }
        ric += gu[sym[a][b]]*rab;
      }
      // extrinsic curvature: traces and covariant derivative
      Real kud[3][3];
      Real trk = 0.0;
      for (int a=0; a<3; ++a) {
        for (int b=0; b<3; ++b) {
          Real v = 0.0;
          for (int c=0; c<3; ++c) { v += gu[sym[a][c]]*q[sym[c][b]]; }
          kud[a][b] = v;
        }
        trk += kud[a][a];
      }
      Real kk = 0.0;
      for (int a=0; a<3; ++a)
      for (int b=0; b<3; ++b) {
        kk += kud[a][b]*kud[b][a];
      }
      Real dkd[3][3][3], dku[3][3][3];
      for (int a=0; a<3; ++a)
      for (int b=0; b<3; ++b)
      for (int c=0; c<3; ++c) {
        Real v = dk[a][sym[b][c]];
        for (int d=0; d<3; ++d) {
          v -= gam[d][a][b]*q[sym[d][c]] + gam[d][a][c]*q[sym[b][d]];
        }
        dkd[a][b][c] = v;
      }
      for (int a=0; a<3; ++a)
      for (int b=0; b<3; ++b)
      for (int c=0; c<3; ++c) {
        Real v = 0.0;
        for (int d=0; d<3; ++d) { v += gu[sym[a][d]]*dkd[d][b][c]; }
        dku[a][b][c] = v;
      }
      // sources of the field: E = Pi^2/2 + g^ab D_a phi D_b phi/2 + V, S_a = -Pi D_a phi
      Real grad2 = 0.0;
      for (int a=0; a<3; ++a)
      for (int b=0; b<3; ++b) {
        grad2 += gu[sym[a][b]]*dphi[a]*dphi[b];
      }
      const Real pif = w(VS_PI,k,j,i);
      const Real ham = ric + trk*trk - kk - 16.0*M_PI*(w(VS_EL,k,j,i) + 0.5*grad2);
      Real mu[3];
      for (int a=0; a<3; ++a) {
        Real v = 0.0;
        for (int b=0; b<3; ++b) {
          v += 8.0*M_PI*gu[sym[a][b]]*pif*dphi[b];
          for (int c=0; c<3; ++c) {
            v += gu[sym[a][b]]*dku[c][b][c] - gu[sym[b][c]]*dku[a][b][c];
          }
        }
        mu[a] = v;
      }
      Real md[3];
      for (int a=0; a<3; ++a) {
        md[a] = g[sym[a][0]]*mu[0] + g[sym[a][1]]*mu[1] + g[sym[a][2]]*mu[2];
        w(VS_M+2*a,k,j,i) = md[a];
        w(VS_M+2*a+1,k,j,i) = 0.0;
      }
      w(VS_H,k,j,i) = ham;
      w(VS_H+1,k,j,i) = 0.0;
      a0 += ham;
      a1 += ham*ham;
      a2 += md[0];
      a3 += md[1];
      a4 += md[2];
    }, sum_h, sum_h2, sum_m0, sum_m1, sum_m2);
    const Real mean_h = sum_h/ncell;
    rms_h = std::sqrt(sum_h2/ncell);
    mean_m[0] = sum_m0/ncell;
    mean_m[1] = sum_m1/ncell;
    mean_m[2] = sum_m2/ncell;

    // (3) transforms of H and of the three components of M (back into their slots)
    Kick2Lines(0, false, VS_H, VS_A);
    Kick2Lines(1, false, VS_A, VS_B);
    Kick2Lines(2, false, VS_B, VS_H);
    for (int a=0; a<3; ++a) {
      Kick2Lines(0, false, VS_M + 2*a, VS_A);
      Kick2Lines(1, false, VS_A, VS_B);
      Kick2Lines(2, false, VS_B, VS_M + 2*a);
    }

    // (4) the part of M a longitudinal At_ij can remove, and the rest
    Real p_solv = 0.0, p_null = 0.0;
    Kokkos::parallel_reduce("sf_solve_parts", Kokkos::MDRangePolicy<Kokkos::Rank<3>>(
        DevExeSpace(), {0, 0, 0}, {n3, n2, n1}),
    KOKKOS_LAMBDA(const int k, const int j, const int i, Real &a0, Real &a1) {
      const Real kap2 = kx(i)*kx(i) + ky(j)*ky(j) + kz(k)*kz(k);
      Real p = 0.0;
      for (int a=0; a<6; ++a) { p += SQR(w(VS_M+a,k,j,i)); }
      if (kap2 > 0.0) {
        a0 += p;
      } else {
        a1 += p;
      }
    }, p_solv, p_null);
    rms_m = std::sqrt(p_solv)/ncell;
    rms_null = std::sqrt(p_null)/ncell;
    const Real e_h = rms_h/((2.0/3.0)*kbar*kbar);
    const Real e_m = do_mom ? rms_m/((2.0/3.0)*std::fabs(kbar)/hmin) : 0.0;
    err = std::max(e_h, e_m);
    if (it == 0) { err0 = err; }
    if (global_variable::my_rank == 0) {
      std::printf("ScalarField: slice_constraints iteration %d: rms H %.6e  rms M "
                  "(solvable part) %.6e  rest %.6e  K_0 %.15e  err %.3e\n", it, rms_h,
                  rms_m, rms_null, kbar, err);
    }
    if (err < tol || it >= maxit || (it >= 2 && err >= 0.98*err_last)) { break; }
    err_last = err;

    // (5) corrections of chi and of the homogeneous part of Khat
    const Real dk0 = -0.75*mean_h/kbar;
    par_for("sf_solve_chi", DevExeSpace(), 0, n3-1, 0, n2-1, 0, n1-1,
    KOKKOS_LAMBDA(const int k, const int j, const int i) {
      const Real q2 = qx(i) + qy(j) + qz(k);
      const Real f = (q2 > 0.0) ? 0.5*norm/q2 : 0.0;
      w(VS_H,k,j,i) *= f;
      w(VS_H+1,k,j,i) *= f;
    });
    Kick2Lines(0, true, VS_H, VS_A);
    Kick2Lines(1, true, VS_A, VS_B);
    Kick2Lines(2, true, VS_B, VS_A);
    par_for("sf_solve_chi_store", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const int gi = off(m,0) + i - is, gj = off(m,1) + j - js, gk = off(m,2) + k - ks;
      z0(m,ichi,k,j,i) += w(VS_A,gk,gj,gi);
      z0(m,ikh,k,j,i) += dk0;
    });

    // (6) longitudinal At_ij: <chi> (-kap^2 W_a - kap_a (kap.W)/3) = -M_a
    if (do_mom) {
      const Real icb = 1.0/cbar;
      par_for("sf_solve_w", DevExeSpace(), 0, n3-1, 0, n2-1, 0, n1-1,
      KOKKOS_LAMBDA(const int k, const int j, const int i) {
        const Real kap[3] = {kx(i), ky(j), kz(k)};
        const Real kap2 = kap[0]*kap[0] + kap[1]*kap[1] + kap[2]*kap[2];
        if (kap2 > 0.0) {
          Real rr[3], ri[3];
          Real krr = 0.0, kri = 0.0;
          for (int a=0; a<3; ++a) {
            rr[a] = -icb*w(VS_M+2*a,k,j,i);
            ri[a] = -icb*w(VS_M+2*a+1,k,j,i);
            krr += kap[a]*rr[a];
            kri += kap[a]*ri[a];
          }
          const Real kwr = -0.75*krr/kap2, kwi = -0.75*kri/kap2;
          for (int a=0; a<3; ++a) {
            w(VS_M+2*a,k,j,i) = -norm*(rr[a] + kap[a]*kwr/3.0)/kap2;
            w(VS_M+2*a+1,k,j,i) = -norm*(ri[a] + kap[a]*kwi/3.0)/kap2;
          }
        } else {
          for (int a=0; a<6; ++a) { w(VS_M+a,k,j,i) = 0.0; }
        }
      });
      for (int n=0; n<6; ++n) {
        const int ia[6] = {0, 0, 0, 1, 1, 2}, ib[6] = {0, 1, 2, 1, 2, 2};
        const int a = ia[n], b = ib[n];
        par_for("sf_solve_da", DevExeSpace(), 0, n3-1, 0, n2-1, 0, n1-1,
        KOKKOS_LAMBDA(const int k, const int j, const int i) {
          const Real kap[3] = {kx(i), ky(j), kz(k)};
          const Real war = w(VS_M+2*a,k,j,i), wai = w(VS_M+2*a+1,k,j,i);
          const Real wbr = w(VS_M+2*b,k,j,i), wbi = w(VS_M+2*b+1,k,j,i);
          // i kap times a complex number: (re, im) -> (-kap im, kap re)
          Real cr = -(kap[a]*wbi + kap[b]*wai);
          Real ci = kap[a]*wbr + kap[b]*war;
          if (a == b) {
            Real dr = 0.0, di = 0.0;
            for (int c=0; c<3; ++c) {
              dr += kap[c]*w(VS_M+2*c,k,j,i);
              di += kap[c]*w(VS_M+2*c+1,k,j,i);
            }
            cr += (2.0/3.0)*di;
            ci -= (2.0/3.0)*dr;
          }
          w(VS_A,k,j,i) = cr;
          w(VS_A+1,k,j,i) = ci;
        });
        Kick2Lines(0, true, VS_A, VS_B);
        Kick2Lines(1, true, VS_B, VS_A);
        Kick2Lines(2, true, VS_A, VS_B);
        par_for("sf_solve_da_store", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          const int gi = off(m,0) + i - is, gj = off(m,1) + j - js;
          const int gk = off(m,2) + k - ks;
          z0(m,iaxx+n,k,j,i) += w(VS_B,gk,gj,gi);
        });
      }
      // trace-free with gt_ij (what Z4c keeps of At_ij)
      par_for("sf_solve_trace", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
        Real gt[6], gu[6];
        for (int n=0; n<6; ++n) { gt[n] = z0(m,igxx+n,k,j,i); }
        const Real det = adm::SpatialDet(gt[0], gt[1], gt[2], gt[3], gt[4], gt[5]);
        adm::SpatialInv(1.0/det, gt[0], gt[1], gt[2], gt[3], gt[4], gt[5],
                        &gu[0], &gu[1], &gu[2], &gu[3], &gu[4], &gu[5]);
        const Real tr = gu[0]*z0(m,iaxx,k,j,i) + gu[3]*z0(m,iaxx+3,k,j,i)
                        + gu[5]*z0(m,iaxx+5,k,j,i)
                        + 2.0*(gu[1]*z0(m,iaxx+1,k,j,i) + gu[2]*z0(m,iaxx+2,k,j,i)
                               + gu[4]*z0(m,iaxx+4,k,j,i));
        for (int n=0; n<6; ++n) { z0(m,iaxx+n,k,j,i) -= (1.0/3.0)*tr*gt[n]; }
      });
    }
    ++it;
  }

  if (!(err < 1.0e3*tol || err < 1.0e-8*err0)) {
    SolveFatal("<problem> slice_constraints = solved: the iteration did not converge "
               "(err " + std::to_string(err) + " after " + std::to_string(it)
               + " corrections; the log has every iteration)");
  }
  if (global_variable::my_rank == 0) {
    std::printf("ScalarField: initial slice with both constraints solved "
                "(slice_constraints = solved%s): %d corrections, rms H %.6e, rms M "
                "(solvable part) %.6e; not removed (box mean and Nyquist corners of M) "
                "%.6e, box mean of M = (%.6e, %.6e, %.6e); K_0 %.15e, changed by %.9e\n",
                do_mom ? "" : ", Hamiltonian constraint only", it, rms_h, rms_m, rms_null,
                mean_m[0], mean_m[1], mean_m[2], kbar, kbar - kbar0);
  }

  // the work array goes back; the kicks consistent at second order set theirs up at
  // their first use
  Kokkos::realloc(k2_w, 0, 0, 0, 0);
  kick2_ready = false;
}

} // namespace scalarfield
