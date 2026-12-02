//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_noise_tensor.cpp
//! \brief Tensor (graviton) stochastic sources of inflation beside the scalar sources of
//! scalar_field_noise.cpp (<scalar_field> noise = mukhanov_sasaki, noise_tensor = true;
//! off when absent).  Uniform periodic cubic mesh, one MPI rank.
//!
//! Source: Launay, Rigopoulos & Shellard, arXiv:2401.08530, section "Stochastic
//! gravitons"; arXiv:2512.14649 names the source and does not implement it.  Derivation
//! in the variables of the code: tracks/core/JOURNAL-noise-tensor.md, entry 1; interface:
//! tracks/core/interfaces/noise_tensor.md; specification of Track E: tracks/E-stoch-inf/
//! tensor/spec/SPEC.md (branch track/E-stoch-inf).
//!
//! The linear tensor field is
//!   h_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_{s=+,x} eps^s_ij(n) h_n(t) beta^s_n
//!                                         exp(i k_n.(x - x0)) ]
//! over the mode set of the scalar sources (hemisphere H, 0 < |n|^2 <= noise_nmax2), with
//! one complex unit Gaussian beta^s_n = (z1 + i z2)/sqrt(2) per mode and polarisation,
//!   stream = StochasticModeStream(kDofTensorPlus = 1) and (kDofTensorCross = 2),
//!   entity = ModeEntity(n_x, n_y, n_z), step 0, draw 0
//! (utils/rng_mesh.hpp; the scalar amplitudes are those of degree of freedom 0 and do not
//! change), and a complex mode function h_n with, in the proper time tau of the
//! background (a prime),
//!   h'' + 3 H h' + (k^2/a^2) h = 0,
//! integrated in lockstep with the background and the scalar mode functions (same
//! low-storage Runge-Kutta stages; coordinate time, rate alpha_b).  noise_tensor_mode_eq:
//!   shells   one mode function per shell |n|^2, k = 2 pi |n|/L (default);
//!   lattice  one per wave vector, k^2 = sum_a (symbol of the centred second difference
//!            of the mesh in direction a): the operator Z4c applies to a transverse
//!            trace-free conformal metric at first order.  Mesh field and source then
//!            obey the same discrete equation.
//! Start values: text file noise_tensor_mode_file with the rows
//!   |n|^2  Re h  Im h  Re dh/dtau  Im dh/dtau
//! for every shell (python/nrpic/sf_tensor.py), multiplied by noise_tensor_scale.
//!
//! Polarisation tensors: kappa the wave vector of <scalar_field> noise_projector (stencil:
//! that of the centred first difference; continuum: 2 pi n/N), khat = kappa/|kappa|,
//!   e1 = (-kappa_y, kappa_x, 0)/sqrt(kappa_x^2 + kappa_y^2)   ((1,0,0) if n_x = n_y = 0),
//!   e2 = khat x e1,   eps^+ = e1 e1 - e2 e2,   eps^x = e1 e2 + e2 e1,
//! so that eps^s is symmetric, trace-free, transverse to kappa and eps^s:eps^s' = 2
//! delta^ss'.  The coefficient of -n is the conjugate of that of n (the field is real).
//!
//! Source (window W of the scalar sources, same sigma and sharpness):
//!   S_h = h W'' + (2 h' + 3 H h) W',
//!   T^h_ij(x) = L^(-3/2) sum 2 Re[ sum_s eps^s_ij S_h beta^s_n e^(ik.x) ],
//!   d_t At_ij += -(1/2) alpha_b T^h_ij          (no other variable has a source)
//! with alpha_b the box mean of the lapse and (H, a, eps1, eps2) the background of the
//! scalar kicks: the Friedmann lockstep (noise_level = 0), the box means (1); at
//! noise_level = 2 the background of noise_level2_background (uniform coefficients: a
//! mode equation of the tensor field with local coefficients is not implemented).
//! Initial slice (pgen scalar_field, id = stochastic): gt_ij = (delta_ij + H_ij)
//! det^(-1/3) with H_ij the field of W h, At_ij += -(1/2) (field of W' h + W h') made
//! trace-free with gt, Gam^i = -D_j gt^ij (Startup).

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <map>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "utils/rng.hpp"
#include "utils/rng_mesh.hpp"
#include "scalar_field/scalar_field.hpp"

namespace scalarfield {

namespace {
void TensorFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in scalar_field_noise_tensor.cpp" << std::endl << msg
            << std::endl;
  std::exit(EXIT_FAILURE);
}

//! wave number times cell size of the centred first difference with ng ghost cells (the
//! StencilWaveNumber of scalar_field_noise.cpp)
Real FirstSymbol(const Real kh, const int ng) {
  if (ng == 2) {
    return std::sin(kh);
  } else if (ng == 3) {
    return (4.0/3.0)*std::sin(kh) - (1.0/6.0)*std::sin(2.0*kh);
  }
  return 1.5*std::sin(kh) - 0.3*std::sin(2.0*kh) + (1.0/30.0)*std::sin(3.0*kh);
}

//! minus the symbol of the centred second difference times h^2 (the StencilSecondSymbol
//! of scalar_field_slice.cpp)
Real SecondSymbol(const Real kh, const int ng) {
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
//! \fn void ScalarField::NoiseTensorInit
//! \brief options of the tensor sources and their lockstep data (end of NoiseInit: the
//! mode set exists).  Every parameter is read only if the input has it.

void ScalarField::NoiseTensorInit(ParameterInput *pin) {
  topt.on = false;
  tens_active = false;
  if (!pin->DoesParameterExist("scalar_field", "noise_tensor")) return;
  if (!pin->GetBoolean("scalar_field", "noise_tensor")) return;
  Mesh *pm = pmy_pack->pmesh;
  if (nopt.model != kNoiseMS) {
    TensorFatal("<scalar_field> noise_tensor = true needs noise = mukhanov_sasaki");
  }
  if (global_variable::nranks > 1) {
    TensorFatal("<scalar_field> noise_tensor: the tensor stochastic sources run on a "
                "single MPI rank");
  }
  if (pm->multilevel) {
    TensorFatal("<scalar_field> noise_tensor: the tensor stochastic sources need a "
                "uniform mesh (the polarisation tensors are transverse to the wave "
                "vector of the stencil of one level)");
  }
  topt.on = true;
  topt.mode_file = pin->GetString("scalar_field", "noise_tensor_mode_file");
  if (pin->DoesParameterExist("scalar_field", "noise_tensor_scale")) {
    topt.scale = pin->GetReal("scalar_field", "noise_tensor_scale");
  }
  if (pin->DoesParameterExist("scalar_field", "noise_kick_tensor")) {
    topt.kick = pin->GetBoolean("scalar_field", "noise_kick_tensor");
  }
  if (pin->DoesParameterExist("scalar_field", "noise_tensor_mode_eq")) {
    const std::string m = pin->GetString("scalar_field", "noise_tensor_mode_eq");
    if (m.compare("lattice") == 0) {
      topt.lattice = true;
    } else if (m.compare("shells") != 0) {
      TensorFatal("<scalar_field> noise_tensor_mode_eq must be shells or lattice");
    }
  }
  if (pin->DoesParameterExist("scalar_field", "dump_tensor")) {
    topt.dump = pin->GetBoolean("scalar_field", "dump_tensor");
  }
  topt.modes_dump = !topt.lattice;
  if (pin->DoesParameterExist("scalar_field", "noise_tensor_modes_dump")) {
    topt.modes_dump = pin->GetBoolean("scalar_field", "noise_tensor_modes_dump");
  }
  tens_active = (topt.scale != 0.0);

  // ---- mode functions: one per shell, or one per wave vector
  const Real len = pm->mesh_size.x1max - pm->mesh_size.x1min;
  const Real kf = 2.0*M_PI/len;
  const int nroot = pm->mesh_indcs.nx1;
  const Real hroot = len/static_cast<Real>(nroot);
  const int ng = pm->mb_indcs.ng;
  std::map<int,int> shell_of;
  for (int s=0; s<nshell; ++s) { shell_of[shell_n2[s]] = s; }
  nt_ent = topt.lattice ? nmode : nshell;
  t_k2.assign(nt_ent, 0.0);
  t_kw.assign(nt_ent, 0.0);
  t_shell.assign(nt_ent, 0);
  t_win.assign(nt_ent, 0.0);
  t_win1.assign(nt_ent, 0.0);
  Kokkos::realloc(mode_tent, nmode);
  auto hte = Kokkos::create_mirror_view(mode_tent);
  for (int q=0; q<nmode; ++q) {
    const int nx = mode_n[3*q], ny = mode_n[3*q+1], nz = mode_n[3*q+2];
    const int s = shell_of[nx*nx + ny*ny + nz*nz];
    hte(q) = topt.lattice ? q : s;
    if (topt.lattice) {
      Real k2 = 0.0;
      for (int d=0; d<3; ++d) {
        const Real kh = 2.0*M_PI*static_cast<Real>(mode_n[3*q+d])
                        /static_cast<Real>(nroot);
        k2 += SecondSymbol(kh, ng)/(hroot*hroot);
      }
      t_k2[q] = k2;
      t_kw[q] = kf*std::sqrt(static_cast<Real>(shell_n2[s]));
      t_shell[q] = s;
    }
  }
  if (!topt.lattice) {
    for (int s=0; s<nshell; ++s) {
      const Real k = kf*std::sqrt(static_cast<Real>(shell_n2[s]));
      t_k2[s] = k*k;
      t_kw[s] = k;
      t_shell[s] = s;
    }
  }
  Kokkos::deep_copy(mode_tent, hte);

  // ---- lockstep data behind those of the scalar sources: Re h, Im h, Re h', Im h'
  it0 = static_cast<int>(y0.size());
  const std::size_t ny = y0.size() + 4*static_cast<std::size_t>(nt_ent);
  y0.assign(ny, 0.0);
  y1.assign(ny, 0.0);
  yrhs.assign(ny, 0.0);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorSetup
//! \brief amplitudes beta^s_n, polarisation factors, work arrays and the start values of
//! the mode functions (NoiseSetup; on a restart the lockstep data have been read)

void ScalarField::NoiseTensorSetup(bool res_flag) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int nmb = pmy_pack->nmb_thispack;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nroot = pm->mesh_indcs.nx1;
  const int ng = indcs.ng;

  // sum_s eps^s_ij(n) beta^s_n for ij = xx, xy, xz, yy, yz (zz = -xx - yy)
  Kokkos::realloc(tpol_re, 5, nmode);
  Kokkos::realloc(tpol_im, 5, nmode);
  t_beta2.assign(nmode, 0.0);
  t_eps.assign(10*nmode, 0.0);   // kept for the second draws (scalar_field_draws.cpp)
  {
    auto hr = Kokkos::create_mirror_view(tpol_re);
    auto hi = Kokkos::create_mirror_view(tpol_im);
    const std::uint64_t st_p = rng::StochasticModeStream(rng::kDofTensorPlus);
    const std::uint64_t st_c = rng::StochasticModeStream(rng::kDofTensorCross);
    const double rt = std::sqrt(0.5);
    for (int q=0; q<nmode; ++q) {
      const int n[3] = {mode_n[3*q], mode_n[3*q+1], mode_n[3*q+2]};
      Real kap[3];
      for (int d=0; d<3; ++d) {
        const Real kh = 2.0*M_PI*static_cast<Real>(n[d])/static_cast<Real>(nroot);
        kap[d] = (nopt.projector == 0) ? FirstSymbol(kh, ng) : kh;
      }
      const Real kn = std::sqrt(kap[0]*kap[0] + kap[1]*kap[1] + kap[2]*kap[2]);
      const Real kh3[3] = {kap[0]/kn, kap[1]/kn, kap[2]/kn};
      Real e1[3], e2[3];
      if (n[0] == 0 && n[1] == 0) {
        e1[0] = 1.0; e1[1] = 0.0; e1[2] = 0.0;
      } else {
        const Real kp = std::sqrt(kap[0]*kap[0] + kap[1]*kap[1]);
        e1[0] = -kap[1]/kp; e1[1] = kap[0]/kp; e1[2] = 0.0;
      }
      e2[0] = kh3[1]*e1[2] - kh3[2]*e1[1];
      e2[1] = kh3[2]*e1[0] - kh3[0]*e1[2];
      e2[2] = kh3[0]*e1[1] - kh3[1]*e1[0];
      const std::uint64_t ent = rng::ModeEntity(n[0], n[1], n[2]);
      double zp[2], zc[2];
      rng::Normal2(rng::Key{nopt.seed, st_p, ent, 0}, 0, zp);
      rng::Normal2(rng::Key{nopt.seed, st_c, ent, 0}, 0, zc);
      const Real bpr = zp[0]*rt, bpi = zp[1]*rt, bcr = zc[0]*rt, bci = zc[1]*rt;
      t_beta2[q] = bpr*bpr + bpi*bpi + bcr*bcr + bci*bci;
      const int ia[5] = {0, 0, 0, 1, 1}, ib[5] = {0, 1, 2, 1, 2};
      for (int f=0; f<5; ++f) {
        const int a = ia[f], b = ib[f];
        const Real ep = e1[a]*e1[b] - e2[a]*e2[b];
        const Real ec = e1[a]*e2[b] + e2[a]*e1[b];
        hr(f,q) = ep*bpr + ec*bcr;
        hi(f,q) = ep*bpi + ec*bci;
        t_eps[10*q+2*f] = ep;
        t_eps[10*q+2*f+1] = ec;
      }
    }
    Kokkos::deep_copy(tpol_re, hr);
    Kokkos::deep_copy(tpol_im, hi);
  }
  DrawsTensorSecond();   // noise_draws = independent: sum_s eps^s B^s (else views)
  Kokkos::realloc(tens_re, nt_ent);
  Kokkos::realloc(tens_im, nt_ent);
  Kokkos::realloc(t1_re, 5, npair, nx3);
  Kokkos::realloc(t1_im, 5, npair, nx3);
  Kokkos::realloc(t2_re, 5, nxval, nx3, nx2);
  Kokkos::realloc(t2_im, 5, nxval, nx3, nx2);
  Kokkos::realloc(u_tnoise, nmb, 5, nx3 + 2*ng, nx2 + 2*ng, nx1 + 2*ng);

  if (!res_flag) {
    // start values per shell from the mode file (format of the scalar mode file)
    std::FILE *fp = std::fopen(topt.mode_file.c_str(), "r");
    if (fp == nullptr) {
      TensorFatal("cannot open the tensor mode file " + topt.mode_file);
    }
    std::map<int,int> shell_of;
    for (int s=0; s<nshell; ++s) { shell_of[shell_n2[s]] = s; }
    std::vector<int> found(nshell, 0);
    std::vector<Real> val(4*static_cast<std::size_t>(nshell), 0.0);
    char line[1024];
    while (std::fgets(line, sizeof(line), fp) != nullptr) {
      if (line[0] == '#') continue;
      long n2;
      double a, b, c, d;
      if (std::sscanf(line, "%ld %lf %lf %lf %lf", &n2, &a, &b, &c, &d) != 5) continue;
      auto it = shell_of.find(static_cast<int>(n2));
      if (it == shell_of.end()) continue;
      const int s = it->second;
      val[4*s] = a; val[4*s+1] = b; val[4*s+2] = c; val[4*s+3] = d;
      found[s] = 1;
    }
    std::fclose(fp);
    for (int s=0; s<nshell; ++s) {
      if (!found[s]) {
        TensorFatal("the tensor mode file " + topt.mode_file + " has no row for |n|^2 = "
                    + std::to_string(shell_n2[s]));
      }
    }
    for (int e=0; e<nt_ent; ++e) {
      const int s = t_shell[e];
      for (int c=0; c<4; ++c) { y0[it0+4*e+c] = topt.scale*val[4*s+c]; }
    }
  }
  if (global_variable::my_rank == 0) {
    std::cout << "ScalarField: tensor stochastic sources, " << nt_ent
              << " mode functions (" << (topt.lattice ? "lattice" : "shells")
              << "), scale " << topt.scale << ", kick "
              << ((tens_active && topt.kick) ? "on" : "off") << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorModeRHS
//! \brief time derivative of the tensor lockstep data at the state y, the factors S_h of
//! the source and the coefficient of the kick, with the background bg of NoiseBackground
//! (end of NoiseModeRHS)

void ScalarField::NoiseTensorModeRHS(const std::vector<Real> &y, std::vector<Real> &f,
                                     const Real bg[8]) {
  const Real alp = bg[0], hub = bg[3], a = bg[4], eps1 = bg[5], eps2 = bg[6];
  Mesh *pm = pmy_pack->pmesh;
  const Real len = pm->mesh_size.x1max - pm->mesh_size.x1min;
  const Real norm = 1.0/(len*std::sqrt(len));
  const Real s = nopt.sharpness;
  const Real dlnks = hub*(1.0 - eps1);
  const Real d2lnks = hub*hub*eps1*(eps2 - 1.0 + eps1);
  const Real fric = 3.0*hub;
  const Real ia2 = 1.0/(a*a);
  auto hr = Kokkos::create_mirror_view(tens_re);
  auto hi = Kokkos::create_mirror_view(tens_im);
  for (int e=0; e<nt_ent; ++e) {
    const int n = it0 + 4*e;
    const Real rr = y[n], ri = y[n+1], dr = y[n+2], di = y[n+3];
    const Real k2a2 = t_k2[e]*ia2;
    f[n] = alp*dr;
    f[n+1] = alp*di;
    f[n+2] = alp*(-fric*dr - k2a2*rr);
    f[n+3] = alp*(-fric*di - k2a2*ri);
    // window and its first two proper-time derivatives (as NoiseModeRHS)
    const Real x = s*std::log(nopt.sigma*a*hub/t_kw[e]);
    const Real ch = std::cosh(x);
    const Real sech2 = 1.0/(ch*ch);
    const Real w1 = 0.5*s*sech2*dlnks;
    const Real w2 = 0.5*sech2*(s*d2lnks - 2.0*s*s*std::tanh(x)*dlnks*dlnks);
    hr(e) = norm*(rr*w2 + (2.0*dr + fric*rr)*w1);
    hi(e) = norm*(ri*w2 + (2.0*di + fric*ri)*w1);
    t_win[e] = 0.5*(1.0 + std::tanh(x));
    t_win1[e] = w1;
  }
  Kokkos::deep_copy(tens_re, hr);
  Kokkos::deep_copy(tens_im, hi);
  kick_t_fac = -0.5*alp;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorSynthesize
//! \brief the five fields of u_tnoise on the active cells from the factors tens_re,
//! tens_im of the mode functions and the polarisation factors, by the three
//! one-dimensional sums of NoiseSynthesize (same tables, same order)

void ScalarField::NoiseTensorSynthesize() {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int np = npair, nxv = nxval, nmx = nmax;
  auto pstart = pair_start, pny = pair_ny, xstart = xval_start, xnx = xval_nx;
  auto mnz = mode_nz, ment = mode_tent;
  auto pr = tpol_re, pi = tpol_im;
  auto sr = tens_re, si = tens_im;
  // noise_draws = independent: Re of the mode function with sum_s eps^s A^s, Im with
  // sum_s eps^s B^s (scalar_field_draws.cpp)
  const bool two = (draws_kind != kDrawsPair);
  auto p2r = tpol2_re, p2i = tpol2_im;
  auto tc = trig_c, ts = trig_s;
  auto g1r = t1_re, g1i = t1_im;
  auto g2r = t2_re, g2i = t2_im;
  auto noise = u_tnoise;

  for (int mb=0; mb<nmb; ++mb) {
    const int m = mb;
    // sum over n_z for every pair (n_x, n_y)
    par_for("sf_tsyn_z", DevExeSpace(), 0, 4, 0, np-1, 0, nx3-1,
    KOKKOS_LAMBDA(const int f, const int p, const int k) {
      Real re = 0.0, im = 0.0;
      for (int q=pstart(p); q<pstart(p+1); ++q) {
        const int e = ment(q);
        Real cr, ci;
        if (two) {
          cr = sr(e)*pr(f,q) - si(e)*p2i(f,q);
          ci = sr(e)*pi(f,q) + si(e)*p2r(f,q);
        } else {
          cr = sr(e)*pr(f,q) - si(e)*pi(f,q);
          ci = sr(e)*pi(f,q) + si(e)*pr(f,q);
        }
        const Real c = tc(m,2,mnz(q)+nmx,k), sn = ts(m,2,mnz(q)+nmx,k);
        re += cr*c - ci*sn;
        im += cr*sn + ci*c;
      }
      g1r(f,p,k) = re;
      g1i(f,p,k) = im;
    });
    // sum over n_y for every n_x
    par_for("sf_tsyn_y", DevExeSpace(), 0, 4, 0, nxv-1, 0, nx3-1, 0, nx2-1,
    KOKKOS_LAMBDA(const int f, const int x, const int k, const int j) {
      Real re = 0.0, im = 0.0;
      for (int p=xstart(x); p<xstart(x+1); ++p) {
        const Real c = tc(m,1,pny(p)+nmx,j), sn = ts(m,1,pny(p)+nmx,j);
        re += g1r(f,p,k)*c - g1i(f,p,k)*sn;
        im += g1r(f,p,k)*sn + g1i(f,p,k)*c;
      }
      g2r(f,x,k,j) = re;
      g2i(f,x,k,j) = im;
    });
    // sum over n_x; the partner modes -n double the real part
    par_for("sf_tsyn_x", DevExeSpace(), 0, 4, 0, nx3-1, 0, nx2-1, 0, nx1-1,
    KOKKOS_LAMBDA(const int f, const int k, const int j, const int i) {
      Real re = 0.0;
      for (int x=0; x<nxv; ++x) {
        re += g2r(f,x,k,j)*tc(m,0,xnx(x)+nmx,i) - g2i(f,x,k,j)*ts(m,0,xnx(x)+nmx,i);
      }
      noise(m,f,k+ks,j+js,i+is) = 2.0*re;
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorKick
//! \brief d_t At_ij += -(1/2) alpha_b T^h_ij, added to the right-hand side of the
//! spacetime variables after Z4c::CalcRHS (called from ScalarField::Kick)

void ScalarField::NoiseTensorKick() {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  auto zrhs = pmy_pack->pz4c->u_rhs;
  auto noise = u_tnoise;
  const int iaxx = z4c::Z4c::I_Z4C_AXX;
  const Real ft = kick_t_fac;
  par_for("sf_tkick", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real txx = noise(m,0,k,j,i), txy = noise(m,1,k,j,i), txz = noise(m,2,k,j,i);
    const Real tyy = noise(m,3,k,j,i), tyz = noise(m,4,k,j,i);
    zrhs(m,iaxx  ,k,j,i) += ft*txx;
    zrhs(m,iaxx+1,k,j,i) += ft*txy;
    zrhs(m,iaxx+2,k,j,i) += ft*txz;
    zrhs(m,iaxx+3,k,j,i) += ft*tyy;
    zrhs(m,iaxx+4,k,j,i) += ft*tyz;
    zrhs(m,iaxx+5,k,j,i) += ft*(-(txx + tyy));
  });
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorSlice
//! \brief tensor part of the initial slice (end of InitialSlice; active cells):
//! gt_ij = (delta_ij + H_ij) det^(-1/3), At_ij += -(1/2) B_ij made trace-free with gt,
//! H and B the fields of W h and (W h)' (windowed) or of h and h'

void ScalarField::NoiseTensorSlice(const bool windowed) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  Real bg[8];
  NoiseBackground(y0, bg);
  const Real hub = bg[3], a = bg[4], eps1 = bg[5];
  const Real len = pm->mesh_size.x1max - pm->mesh_size.x1min;
  const Real norm = 1.0/(len*std::sqrt(len));

  DvceArray5D<Real> wh("sf_tslice_h", nmb, 5, nx3, nx2, nx1);
  auto hr = Kokkos::create_mirror_view(tens_re);
  auto hi = Kokkos::create_mirror_view(tens_im);
  Real var = 0.0;
  for (int pass=0; pass<2; ++pass) {
    for (int e=0; e<nt_ent; ++e) {
      const int n = it0 + 4*e;
      const Real rr = y0[n], ri = y0[n+1], dr = y0[n+2], di = y0[n+3];
      Real w = 1.0, w1 = 0.0;
      if (windowed) {
        const Real x = nopt.sharpness*std::log(nopt.sigma*a*hub/t_kw[e]);
        const Real ch = std::cosh(x);
        w = 0.5*(1.0 + std::tanh(x));
        w1 = 0.5*nopt.sharpness*hub*(1.0 - eps1)/(ch*ch);
      }
      if (pass == 0) {
        hr(e) = norm*w*rr;
        hi(e) = norm*w*ri;
      } else {
        hr(e) = norm*(w1*rr + w*dr);
        hi(e) = norm*(w1*ri + w*di);
      }
    }
    if (pass == 0) {
      // variance of the tensor field of this realisation, for the message
      auto hte = Kokkos::create_mirror_view(mode_tent);
      Kokkos::deep_copy(hte, mode_tent);
      for (int q=0; q<nmode; ++q) {
        const int e = hte(q);
        if (draws_kind != kDrawsPair) {
          var += 4.0*DrawsTensorWeight(q, hr(e), hi(e));
          continue;
        }
        var += 4.0*(hr(e)*hr(e) + hi(e)*hi(e))*t_beta2[q];
      }
    }
    Kokkos::deep_copy(tens_re, hr);
    Kokkos::deep_copy(tens_im, hi);
    NoiseTensorSynthesize();
    auto noise = u_tnoise;
    if (pass == 0) {
      par_for("sf_tslice_copy", DevExeSpace(), 0, nmb-1, 0, 4, 0, nx3-1, 0, nx2-1,
              0, nx1-1,
      KOKKOS_LAMBDA(const int m, const int f, const int k, const int j, const int i) {
        wh(m,f,k,j,i) = noise(m,f,k+ks,j+js,i+is);
      });
    }
  }

  auto z0 = pmy_pack->pz4c->u0;
  auto wb = u_tnoise;
  const int igxx = z4c::Z4c::I_Z4C_GXX, iaxx = z4c::Z4c::I_Z4C_AXX;
  par_for("sf_tslice", DevExeSpace(), 0, nmb-1, 0, nx3-1, 0, nx2-1, 0, nx1-1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const int kk = k + ks, jj = j + js, ii = i + is;
    Real g[6], aa[6];
    g[0] = 1.0 + wh(m,0,k,j,i);
    g[1] = wh(m,1,k,j,i);
    g[2] = wh(m,2,k,j,i);
    g[3] = 1.0 + wh(m,3,k,j,i);
    g[4] = wh(m,4,k,j,i);
    g[5] = 1.0 - (wh(m,0,k,j,i) + wh(m,3,k,j,i));
    const Real det = adm::SpatialDet(g[0], g[1], g[2], g[3], g[4], g[5]);
    const Real sc = 1.0/std::cbrt(det);
    for (int n=0; n<6; ++n) { g[n] *= sc; }
    const Real bxx = wb(m,0,kk,jj,ii), byy = wb(m,3,kk,jj,ii);
    aa[0] = z0(m,iaxx  ,kk,jj,ii) - 0.5*bxx;
    aa[1] = z0(m,iaxx+1,kk,jj,ii) - 0.5*wb(m,1,kk,jj,ii);
    aa[2] = z0(m,iaxx+2,kk,jj,ii) - 0.5*wb(m,2,kk,jj,ii);
    aa[3] = z0(m,iaxx+3,kk,jj,ii) - 0.5*byy;
    aa[4] = z0(m,iaxx+4,kk,jj,ii) - 0.5*wb(m,4,kk,jj,ii);
    aa[5] = z0(m,iaxx+5,kk,jj,ii) + 0.5*(bxx + byy);
    // trace with the conformal metric (unit determinant)
    const Real tr = adm::Trace(1.0, g[0], g[1], g[2], g[3], g[4], g[5],
                               aa[0], aa[1], aa[2], aa[3], aa[4], aa[5]);
    for (int n=0; n<6; ++n) {
      z0(m,igxx+n,kk,jj,ii) = g[n];
      z0(m,iaxx+n,kk,jj,ii) = aa[n] - (1.0/3.0)*tr*g[n];
    }
  });
  tslice_done = true;
  if (global_variable::my_rank == 0) {
    std::printf("ScalarField: tensor part of the initial slice (window %s): rms of "
                "h_ij h_ij = %.3e\n", windowed ? "on" : "off", std::sqrt(var));
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorGamma
//! \brief Gam^i = -D_j gt^ij of a slice with a tensor part, with the centred first
//! difference of the mesh, then the ghost cells of the spacetime variables (the sequence
//! of Driver::InitBoundaryValuesAndPrimitives).  Called from Startup, where the ghost
//! cells of gt_ij exist.  The value is of second order in the tensor amplitude.

void ScalarField::NoiseTensorGamma() {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int ng = indcs.ng;
  const int nmb = pmy_pack->nmb_thispack;
  const int n1 = indcs.nx1 + 2*ng, n2 = indcs.nx2 + 2*ng, n3 = indcs.nx3 + 2*ng;
  auto z0 = pmy_pack->pz4c->u0;
  const int igxx = z4c::Z4c::I_Z4C_GXX, igam = z4c::Z4c::I_Z4C_GAMX;
  DvceArray5D<Real> gu("sf_tslice_guu", nmb, 6, n3, n2, n1);
  par_for("sf_tgam_inv", DevExeSpace(), 0, nmb-1, 0, n3-1, 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real det = adm::SpatialDet(z0(m,igxx,k,j,i), z0(m,igxx+1,k,j,i),
                                     z0(m,igxx+2,k,j,i), z0(m,igxx+3,k,j,i),
                                     z0(m,igxx+4,k,j,i), z0(m,igxx+5,k,j,i));
    Real u[6];
    adm::SpatialInv(1.0/det, z0(m,igxx,k,j,i), z0(m,igxx+1,k,j,i), z0(m,igxx+2,k,j,i),
                    z0(m,igxx+3,k,j,i), z0(m,igxx+4,k,j,i), z0(m,igxx+5,k,j,i),
                    &u[0], &u[1], &u[2], &u[3], &u[4], &u[5]);
    for (int n=0; n<6; ++n) { gu(m,n,k,j,i) = u[n]; }
  });
  // coefficients of the centred first difference (orders 2, 4, 6)
  Real c1 = 0.5, c2 = 0.0, c3 = 0.0;
  if (ng == 3) {
    c1 = 2.0/3.0; c2 = -1.0/12.0;
  } else if (ng >= 4) {
    c1 = 0.75; c2 = -0.15; c3 = 1.0/60.0;
  }
  const int nst = (ng == 2) ? 1 : ((ng == 3) ? 2 : 3);
  par_for("sf_tgam", DevExeSpace(), 0, nmb-1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const int sym[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    const Real cf[3] = {c1, c2, c3};
    const Real idx[3] = {1.0/size.d_view(m).dx1, 1.0/size.d_view(m).dx2,
                         1.0/size.d_view(m).dx3};
    for (int a=0; a<3; ++a) {
      Real gam = 0.0;
      for (int b=0; b<3; ++b) {
        const int n = sym[a][b];
        const int di = (b == 0) ? 1 : 0, dj = (b == 1) ? 1 : 0, dk = (b == 2) ? 1 : 0;
        Real d = 0.0;
        for (int s=1; s<=nst; ++s) {
          d += cf[s-1]*(gu(m,n,k+s*dk,j+s*dj,i+s*di) - gu(m,n,k-s*dk,j-s*dj,i-s*di));
        }
        gam -= d*idx[b];
      }
      z0(m,igam+a,k,j,i) = gam;
    }
  });
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  (void) pz4c->RestrictU(nullptr, 0);
  (void) pz4c->InitRecv(nullptr, -1);
  (void) pz4c->SendU(nullptr, 0);
  (void) pz4c->ClearSend(nullptr, -1);
  (void) pz4c->ClearRecv(nullptr, -1);
  (void) pz4c->RecvU(nullptr, 0);
  (void) pz4c->Prolongate(nullptr, 0);
  (void) pz4c->ApplyPhysicalBCs(nullptr, 0);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorWriteState
//! \brief text record of the tensor lockstep data next to a dump:
//! <basename>.sf.<number>.tmodes with one row per mode function: |n|^2 (shells) or
//! n_x n_y n_z (lattice), h, dh/dtau, the factor S_h L^(-3/2) of the source, W, dW/dtau
//! and the k^2 of the mode equation

void ScalarField::NoiseTensorWriteState(Real time, int number) {
  char fname[512];
  std::snprintf(fname, sizeof(fname), "%s.sf.%05d.tmodes", basename.c_str(), number);
  std::FILE *fp = std::fopen(fname, "w");
  if (fp == nullptr) { TensorFatal(std::string("cannot open ") + fname); }
  std::fprintf(fp, "# time %.17e  lockstep time %.17e  mode equation %s  scale %.17e\n",
               time, y0[0], topt.lattice ? "lattice" : "shells", topt.scale);
  std::fprintf(fp, "# H %.17e  a %.17e  eps1 %.17e  eps2 %.17e  kick factor At %.17e\n",
               stage_hub, stage_a, stage_eps1, stage_eps2, kick_t_fac);
  if (topt.lattice) {
    std::fprintf(fp, "# nx ny nz  Re_h  Im_h  Re_dh  Im_dh  Re_src  Im_src  W  dW/dtau  "
                 "k2\n");
  } else {
    std::fprintf(fp, "# n2  Re_h  Im_h  Re_dh  Im_dh  Re_src  Im_src  W  dW/dtau  k2\n");
  }
  auto hr = Kokkos::create_mirror_view(tens_re);
  auto hi = Kokkos::create_mirror_view(tens_im);
  Kokkos::deep_copy(hr, tens_re);
  Kokkos::deep_copy(hi, tens_im);
  for (int e=0; e<nt_ent; ++e) {
    const int n = it0 + 4*e;
    if (topt.lattice) {
      std::fprintf(fp, "%d %d %d", mode_n[3*e], mode_n[3*e+1], mode_n[3*e+2]);
    } else {
      std::fprintf(fp, "%d", shell_n2[e]);
    }
    std::fprintf(fp, " %.17e %.17e %.17e %.17e %.17e %.17e %.17e %.17e %.17e\n", y0[n],
                 y0[n+1], y0[n+2], y0[n+3], hr(e), hi(e), t_win[e], t_win1[e], t_k2[e]);
  }
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::NoiseTensorHistory
//! \brief one record of <basename>.sf.tens.hst (with the records of <basename>.sf.hst):
//! box means of the trace-free part of the conformal metric and of At_ij on the mesh,
//! the sums of this realisation's linear tensor field (lockstep mode functions, window
//! and amplitudes) that they equal in a tensor-only run at first order, their
//! expectations, and the linear tensor power P_t = (2 k^3/pi^2) |W h|^2 of four shells

void ScalarField::NoiseTensorHistory(Real time, int ncycle, bool header) {
  if (!noise_ready) return;
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmkji = (pmy_pack->nmb_thispack)*nx3*nx2*nx1;
  const int nkji = nx3*nx2*nx1;
  const int nji = nx2*nx1;
  auto z0 = pmy_pack->pz4c->u0;
  const int igxx = z4c::Z4c::I_Z4C_GXX, iaxx = z4c::Z4c::I_Z4C_AXX;
  Real sg = 0.0, sa = 0.0;
  Kokkos::parallel_reduce("sf_thist", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int &idx, Real &lg, Real &la) {
    int m = (idx)/nkji;
    int k = (idx - m*nkji)/nji;
    int j = (idx - m*nkji - k*nji)/nx1;
    int i = (idx - m*nkji - k*nji - j*nx1) + is;
    k += ks;
    j += js;
    const Real w[6] = {1.0, 2.0, 2.0, 1.0, 2.0, 1.0};
    const Real tr = (z0(m,igxx,k,j,i) + z0(m,igxx+3,k,j,i) + z0(m,igxx+5,k,j,i))/3.0;
    const Real ta = (z0(m,iaxx,k,j,i) + z0(m,iaxx+3,k,j,i) + z0(m,iaxx+5,k,j,i))/3.0;
    Real g2 = 0.0, a2 = 0.0;
    for (int n=0; n<6; ++n) {
      const bool diag = (n == 0 || n == 3 || n == 5);
      const Real g = z0(m,igxx+n,k,j,i) - (diag ? tr : 0.0);
      const Real aa = z0(m,iaxx+n,k,j,i) - (diag ? ta : 0.0);
      g2 += w[n]*g*g;
      a2 += w[n]*aa*aa;
    }
    lg += g2;
    la += a2;
  }, Kokkos::Sum<Real>(sg), Kokkos::Sum<Real>(sa));
  const Real ncell = static_cast<Real>(nmkji);

  // linear sums of the realisation and their expectations (state y0 of the lockstep)
  Real bg[8];
  NoiseBackground(y0, bg);
  const Real hub = bg[3], a = bg[4], eps1 = bg[5];
  Mesh *pm = pmy_pack->pmesh;
  const Real len = pm->mesh_size.x1max - pm->mesh_size.x1min;
  const Real il3 = 1.0/(len*len*len);
  std::vector<Real> wh2(nt_ent), wd2(nt_ent);
  for (int e=0; e<nt_ent; ++e) {
    const int n = it0 + 4*e;
    const Real x = nopt.sharpness*std::log(nopt.sigma*a*hub/t_kw[e]);
    const Real ch = std::cosh(x);
    const Real w = 0.5*(1.0 + std::tanh(x));
    const Real w1 = 0.5*nopt.sharpness*hub*(1.0 - eps1)/(ch*ch);
    const Real ar = w*y0[n], ai = w*y0[n+1];
    const Real br = w1*y0[n] + w*y0[n+2], bi = w1*y0[n+1] + w*y0[n+3];
    wh2[e] = ar*ar + ai*ai;
    wd2[e] = br*br + bi*bi;
  }
  auto hte = Kokkos::create_mirror_view(mode_tent);
  Kokkos::deep_copy(hte, mode_tent);
  Real rh = 0.0, ra = 0.0, eh = 0.0, ea = 0.0;
  const bool have_beta = (static_cast<int>(t_beta2.size()) == nmode);
  // four shells: the first, those next to nmax2/16 and nmax2/4, the last
  int sh[4] = {0, 0, 0, nshell - 1};
  for (int s=0; s<nshell; ++s) {
    if (16*shell_n2[s] <= nopt.nmax2) { sh[1] = s; }
    if (4*shell_n2[s] <= nopt.nmax2) { sh[2] = s; }
  }
  Real psum[4] = {0.0, 0.0, 0.0, 0.0};
  int pcnt[4] = {0, 0, 0, 0};
  auto hsh = Kokkos::create_mirror_view(mode_shell);
  Kokkos::deep_copy(hsh, mode_shell);
  for (int q=0; q<nmode; ++q) {
    const int e = hte(q);
    const Real b2 = have_beta ? t_beta2[q] : 2.0;
    rh += 4.0*wh2[e]*b2;
    ra += wd2[e]*b2;
    eh += 8.0*wh2[e];
    ea += 2.0*wd2[e];
    for (int c=0; c<4; ++c) {
      if (hsh(q) == sh[c]) { psum[c] += wh2[e]; ++pcnt[c]; }
    }
  }
  // noise_draws = independent: the sums of this realisation with its two draws
  if (draws_kind != kDrawsPair && have_beta) { DrawsTensorRealised(bg, rh, ra); }
  const std::string fname = basename + ".sf.tens.hst";
  std::FILE *fp = std::fopen(fname.c_str(), header ? "w" : "a");
  if (fp == nullptr) { TensorFatal("cannot open " + fname); }
  if (header) {
    std::fprintf(fp, "# tensor stochastic sources: mesh and lockstep (linear) records; "
                 "shells of columns 9-12: |n|^2 = %d %d %d %d\n", shell_n2[sh[0]],
                 shell_n2[sh[1]], shell_n2[sh[2]], shell_n2[sh[3]]);
    std::fprintf(fp, "# [1]=time [2]=cycle [3]=<gtTF_ij gtTF_ij> [4]=<At_ij At_ij> "
                 "[5]=realisation:<h_ij h_ij> [6]=realisation:<At_ij At_ij> "
                 "[7]=expectation:<h_ij h_ij> [8]=expectation:<At_ij At_ij> "
                 "[9..12]=P_t(shell) [13]=lockstep_time\n");
  }
  Real pt[4];
  for (int c=0; c<4; ++c) {
    const Real k = (2.0*M_PI/len)*std::sqrt(static_cast<Real>(shell_n2[sh[c]]));
    pt[c] = (pcnt[c] > 0) ? (2.0*k*k*k/(M_PI*M_PI))*psum[c]/pcnt[c] : 0.0;
  }
  std::fprintf(fp, "%.17e %d %.17e %.17e %.17e %.17e %.17e %.17e %.17e %.17e %.17e %.17e"
               " %.17e\n", time, ncycle, sg/ncell, sa/ncell, il3*rh, il3*ra, il3*eh,
               il3*ea, pt[0], pt[1], pt[2], pt[3], y0[0]);
  std::fclose(fp);
}

} // namespace scalarfield
