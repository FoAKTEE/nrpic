//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_draws.cpp
//! \brief Two independent draws per pair of opposite wave vectors for the stochastic
//! sources of <scalar_field> noise = mukhanov_sasaki (<scalar_field> noise_draws = pair |
//! independent; pair when absent, and then nothing of this file changes a number).
//!
//! pair         the coefficient of exp(i k.x) of a first-order quantity X is X_k A_k with
//!              one complex unit Gaussian A_k per pair (k, -k) and the complex shell
//!              factor X_k of the mode function: the prescription printed in
//!              arXiv:2512.14649 and arXiv:2502.06783 (one draw, complex mode function).
//! independent  the operator form with a -> alpha of arXiv:2401.08530 read as written,
//!                (X_k a_k + conj(X_k) conj(a_{-k}))/sqrt(2),
//!              a_k and a_{-k} independent.  With A = (a_k + conj(a_{-k}))/sqrt(2) and
//!              B = (a_k - conj(a_{-k}))/sqrt(2), again independent unit Gaussians, it is
//!                Re(X_k) A_k + i Im(X_k) B_k:
//!              the real part of the mode function with one draw, its imaginary part with
//!              the other.  A is the draw of pair (same key), B is new:
//!                stream = StochasticModeStream(StochasticSecondDraw(dof)), dof + 2^8,
//!                entity = ModeEntity(n), step 0, draw 0   (utils/rng_mesh.hpp).
//!              Same power per mode, same one-point moments; the cross-spectrum of two
//!              quantities is Re[X conj(Y)] instead of X conj(Y), so the box mean of the
//!              momentum density Pi d_a phi is sum 2 k_a Im[T^P conj(T^f)] Re(A conj(B))
//!              (mean zero) instead of the same sum with |A|^2 (a net momentum in every
//!              run).  Every shell factor (slice, kicks, tensor sources, mode matrices of
//!              several fields) is real-linear in the lockstep mode function, so the same
//!              map acts on each part and no second set of lockstep data is needed; the
//!              mode files are unchanged (their Re and Im columns are the two sets).
//! equal        control: the code path of independent with B := A.  The fields are those
//!              of pair to rounding (not a production value).
//! The three syntheses (NoiseSynthesize, MultiSynthesize, NoiseTensorSynthesize) have
//! their two-draw forms here, entered by one line at the top of each; their own bodies
//! are untouched, because a second branch inside their kernels changed the rounding of
//! the default (the compiler contracts the products differently; journal entry 5).
//! Derivation: tracks/core/JOURNAL-noise-draws.md, entry 2; interface text:
//! tracks/core/interfaces/noise_draws.md.  Uniform periodic mesh, one MPI rank.

#include <cmath>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "utils/rng.hpp"
#include "utils/rng_mesh.hpp"
#include "scalar_field/scalar_field.hpp"

namespace scalarfield {

namespace {
void DrawsFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in scalar_field_draws.cpp" << std::endl << msg
            << std::endl;
  std::exit(EXIT_FAILURE);
}

//! wave number times cell size of the centred first difference with ng ghost cells (the
//! StencilWaveNumber of scalar_field_noise.cpp)
Real DrawsFirstSymbol(const Real kh, const int ng) {
  if (ng == 2) {
    return std::sin(kh);
  } else if (ng == 3) {
    return (4.0/3.0)*std::sin(kh) - (1.0/6.0)*std::sin(2.0*kh);
  }
  return 1.5*std::sin(kh) - 0.3*std::sin(2.0*kh) + (1.0/30.0)*std::sin(3.0*kh);
}

//! the sums over n_y and then n_x of NoiseSynthesize (same tables, same order) for the nf
//! fields whose sums over n_z are in g1r, g1i; the result on the active cells of
//! MeshBlock m of noise
void DrawsSumYX(const int m, const int nf, const int nxv, const int nmx, const int nx1,
                const int nx2, const int nx3, const int is, const int js, const int ks,
                const DvceArray1D<int> &xstart_, const DvceArray1D<int> &pny_,
                const DvceArray1D<int> &xnx_, const DvceArray4D<Real> &tc_,
                const DvceArray4D<Real> &ts_, const DvceArray3D<Real> &g1r_,
                const DvceArray3D<Real> &g1i_, const DvceArray4D<Real> &g2r_,
                const DvceArray4D<Real> &g2i_, const DvceArray5D<Real> &noise_) {
  auto xstart = xstart_, pny = pny_, xnx = xnx_;
  auto tc = tc_, ts = ts_;
  auto g1r = g1r_, g1i = g1i_;
  auto g2r = g2r_, g2i = g2i_;
  auto noise = noise_;
  par_for("sf_dsyn_y", DevExeSpace(), 0, nf-1, 0, nxv-1, 0, nx3-1, 0, nx2-1,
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
  // the partner modes -n double the real part
  par_for("sf_dsyn_x", DevExeSpace(), 0, nf-1, 0, nx3-1, 0, nx2-1, 0, nx1-1,
  KOKKOS_LAMBDA(const int f, const int k, const int j, const int i) {
    Real re = 0.0;
    for (int x=0; x<nxv; ++x) {
      re += g2r(f,x,k,j)*tc(m,0,xnx(x)+nmx,i) - g2i(f,x,k,j)*ts(m,0,xnx(x)+nmx,i);
    }
    noise(m,f,k+ks,j+js,i+is) = 2.0*re;
  });
}
} // namespace

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::DrawsInit
//! \brief the option (end of the mode tables of NoiseInit: alpha_re exists).  The
//! parameter is read only if the input has it.

void ScalarField::DrawsInit(ParameterInput *pin) {
  draws_kind = kDrawsPair;
  alpha2_re = alpha_re;   // pair: the second draw is the first (the same view)
  alpha2_im = alpha_im;
  if (!pin->DoesParameterExist("scalar_field", "noise_draws")) return;
  const std::string d = pin->GetString("scalar_field", "noise_draws");
  if (d.compare("pair") == 0) return;
  if (d.compare("independent") == 0) {
    draws_kind = kDrawsIndependent;
  } else if (d.compare("equal") == 0) {
    draws_kind = kDrawsEqual;
  } else {
    DrawsFatal("<scalar_field> noise_draws = '" + d + "' not recognized (pair, "
               "independent; equal is a control)");
  }
  if (nopt.model != kNoiseMS) {
    DrawsFatal("<scalar_field> noise_draws = " + d + " needs noise = mukhanov_sasaki "
               "(noise = power has no mode function whose parts could carry two draws)");
  }
  if (global_variable::nranks > 1) {
    DrawsFatal("<scalar_field> noise_draws = " + d + " runs on a single MPI rank");
  }
  if (pmy_pack->pmesh->multilevel) {
    DrawsFatal("<scalar_field> noise_draws = " + d + " needs a uniform mesh");
  }
  if (nopt.mesh_r) {
    DrawsFatal("<scalar_field> noise_draws = " + d + " is not built for noise_mode_eq = "
               "mesh and noise_level = 2 (the record of the projections divides by one "
               "draw; the mesh fields themselves would carry two draws: not tested)");
  }
  if (draws_kind == kDrawsIndependent) {
    // new arrays (Kokkos::realloc of a view of unchanged extents keeps its allocation,
    // which here is that of the first draw)
    alpha2_re = DvceArray2D<Real>("sf_alpha2_re", alpha_re.extent(0), nmode);
    alpha2_im = DvceArray2D<Real>("sf_alpha2_im", alpha_re.extent(0), nmode);
  }
  if (global_variable::my_rank == 0) {
    std::cout << "ScalarField: noise_draws = " << d << ((draws_kind == kDrawsIndependent)
              ? ": two independent draws per pair of opposite wave vectors (second draw on "
                "degree of freedom + 256 of stream 3)"
              : ": control, the second draw is the first") << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::DrawsSecond
//! \brief the second draws B_n of every degree of freedom (end of NoiseDrawAlpha): the
//! keys of the first draws with the degree of freedom StochasticSecondDraw(dof)

void ScalarField::DrawsSecond(const std::uint64_t epoch) {
  if (draws_kind != kDrawsIndependent) return;
  auto hr = Kokkos::create_mirror_view(alpha2_re);
  auto hi = Kokkos::create_mirror_view(alpha2_im);
  const int ndof = static_cast<int>(alpha2_re.extent(0));
  const double rt = std::sqrt(0.5);
  for (int dof=0; dof<ndof; ++dof) {
    const std::uint32_t first = (nfields > 1) ? rng::StochasticFieldDof(dof)
                                              : static_cast<std::uint32_t>(dof);
    const std::uint64_t stream = rng::StochasticModeStream(rng::StochasticSecondDraw(first));
    for (int q=0; q<nmode; ++q) {
      const std::uint64_t ent = rng::ModeEntity(mode_n[3*q], mode_n[3*q+1],
                                                mode_n[3*q+2]);
      const rng::Key key{nopt.seed, stream, ent, epoch};
      double z[2];
      rng::Normal2(key, 0, z);
      hr(dof,q) = z[0]*rt;
      hi(dof,q) = z[1]*rt;
    }
  }
  Kokkos::deep_copy(alpha2_re, hr);
  Kokkos::deep_copy(alpha2_im, hi);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::DrawsSynthesize, DrawsMultiSynthesize, DrawsTensorSynthesize
//! \brief the syntheses with two draws per mode: the coefficient of a mode is
//! Re(X) A + i Im(X) B instead of X A, X the complex factor of its shell (one field), of
//! its shell and quantum mode (several fields: summed over the quantum modes), or of its
//! tensor mode function (A, B then stand for sum_s eps^s_ij A^s, sum_s eps^s_ij B^s)

void ScalarField::DrawsSynthesize() {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int nf = nfld, np = npair, nmx = nmax;
  auto pstart = pair_start;
  auto mnz = mode_nz, mshell = mode_shell, fdof = fld_dof;
  auto are = alpha_re, aim = alpha_im, bre = alpha2_re, bim = alpha2_im, prj = proj;
  auto shr = shell_re, shi = shell_im;
  auto tc = trig_c, ts = trig_s;
  auto g1r = g1_re, g1i = g1_im;
  for (int mb=0; mb<nmb; ++mb) {
    const int m = mb;
    par_for("sf_dsyn_z", DevExeSpace(), 0, nf-1, 0, np-1, 0, nx3-1,
    KOKKOS_LAMBDA(const int f, const int p, const int k) {
      Real re = 0.0, im = 0.0;
      const int dof = fdof(f);
      for (int q=pstart(p); q<pstart(p+1); ++q) {
        const int s = mshell(q);
        const Real cr = (shr(s)*are(dof,q) - shi(s)*bim(dof,q))*prj(f,q);
        const Real ci = (shr(s)*aim(dof,q) + shi(s)*bre(dof,q))*prj(f,q);
        const Real c = tc(m,2,mnz(q)+nmx,k), sn = ts(m,2,mnz(q)+nmx,k);
        re += cr*c - ci*sn;
        im += cr*sn + ci*c;
      }
      g1r(f,p,k) = re;
      g1i(f,p,k) = im;
    });
    DrawsSumYX(m, nf, nxval, nmx, nx1, nx2, nx3, is, js, ks, xval_start, pair_ny, xval_nx,
               trig_c, trig_s, g1_re, g1_im, g2_re, g2_im, u_noise);
  }
}

void ScalarField::DrawsMultiSynthesize() {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int nf = msyn_nf, np = npair, nmx = nmax, na = nfields;
  auto pstart = pair_start;
  auto mnz = mode_nz, mshell = mode_shell;
  auto are = alpha_re, aim = alpha_im, bre = alpha2_re, bim = alpha2_im, prj = proj;
  auto shr = msh_re, shi = msh_im;
  auto tc = trig_c, ts = trig_s;
  auto g1r = g1_re, g1i = g1_im;
  for (int mb=0; mb<nmb; ++mb) {
    const int m = mb;
    par_for("sf_dmsyn_z", DevExeSpace(), 0, nf-1, 0, np-1, 0, nx3-1,
    KOKKOS_LAMBDA(const int f, const int p, const int k) {
      Real re = 0.0, im = 0.0;
      for (int q=pstart(p); q<pstart(p+1); ++q) {
        const int s = mshell(q);
        Real cr = 0.0, ci = 0.0;
        for (int al=0; al<na; ++al) {
          cr += shr(f,al,s)*are(al,q) - shi(f,al,s)*bim(al,q);
          ci += shr(f,al,s)*aim(al,q) + shi(f,al,s)*bre(al,q);
        }
        cr *= prj(f,q);
        ci *= prj(f,q);
        const Real c = tc(m,2,mnz(q)+nmx,k), sn = ts(m,2,mnz(q)+nmx,k);
        re += cr*c - ci*sn;
        im += cr*sn + ci*c;
      }
      g1r(f,p,k) = re;
      g1i(f,p,k) = im;
    });
    DrawsSumYX(m, nf, nxval, nmx, nx1, nx2, nx3, is, js, ks, xval_start, pair_ny, xval_nx,
               trig_c, trig_s, g1_re, g1_im, g2_re, g2_im, u_noise);
  }
}

void ScalarField::DrawsTensorSynthesize() {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int np = npair, nmx = nmax;
  auto pstart = pair_start;
  auto mnz = mode_nz, ment = mode_tent;
  auto pr = tpol_re, pi = tpol_im, p2r = tpol2_re, p2i = tpol2_im;
  auto sr = tens_re, si = tens_im;
  auto tc = trig_c, ts = trig_s;
  auto g1r = t1_re, g1i = t1_im;
  for (int mb=0; mb<nmb; ++mb) {
    const int m = mb;
    par_for("sf_dtsyn_z", DevExeSpace(), 0, 4, 0, np-1, 0, nx3-1,
    KOKKOS_LAMBDA(const int f, const int p, const int k) {
      Real re = 0.0, im = 0.0;
      for (int q=pstart(p); q<pstart(p+1); ++q) {
        const int e = ment(q);
        const Real cr = sr(e)*pr(f,q) - si(e)*p2i(f,q);
        const Real ci = sr(e)*pi(f,q) + si(e)*p2r(f,q);
        const Real c = tc(m,2,mnz(q)+nmx,k), sn = ts(m,2,mnz(q)+nmx,k);
        re += cr*c - ci*sn;
        im += cr*sn + ci*c;
      }
      g1r(f,p,k) = re;
      g1i(f,p,k) = im;
    });
    DrawsSumYX(m, 5, nxval, nmx, nx1, nx2, nx3, is, js, ks, xval_start, pair_ny, xval_nx,
               trig_c, trig_s, t1_re, t1_im, t2_re, t2_im, u_tnoise);
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::DrawsTensorSecond
//! \brief tensor sources (end of the polarisation table of NoiseTensorSetup): the factor
//! sum_s eps^s_ij(n) B^s_n of the second draws, with the polarisation tensors of
//! NoiseTensorSetup (formed here again, same formulae), and the sums of the two draws
//! that the history record needs.  Pair: nothing.

void ScalarField::DrawsTensorSecond() {
  if (draws_kind == kDrawsPair) return;
  tpol2_re = tpol_re;   // equal: the same views
  tpol2_im = tpol_im;
  t_beta2b = t_beta2;
  t_betax.assign(nmode, 0.0);
  if (draws_kind != kDrawsIndependent) return;
  Mesh *pm = pmy_pack->pmesh;
  const int nroot = pm->mesh_indcs.nx1;
  const int ng = pm->mb_indcs.ng;
  DvceArray2D<Real> p2r("sf_tpol2_re", 5, nmode), p2i("sf_tpol2_im", 5, nmode);
  auto hr = Kokkos::create_mirror_view(p2r);
  auto hi = Kokkos::create_mirror_view(p2i);
  const std::uint64_t st_p = rng::StochasticModeStream(rng::kDofTensorPlus);
  const std::uint64_t st_c = rng::StochasticModeStream(rng::kDofTensorCross);
  const std::uint64_t s2_p = rng::StochasticModeStream(
      rng::StochasticSecondDraw(rng::kDofTensorPlus));
  const std::uint64_t s2_c = rng::StochasticModeStream(
      rng::StochasticSecondDraw(rng::kDofTensorCross));
  const double rt = std::sqrt(0.5);
  for (int q=0; q<nmode; ++q) {
    const int n[3] = {mode_n[3*q], mode_n[3*q+1], mode_n[3*q+2]};
    Real kap[3];
    for (int d=0; d<3; ++d) {
      const Real kh = 2.0*M_PI*static_cast<Real>(n[d])/static_cast<Real>(nroot);
      kap[d] = (nopt.projector == 0) ? DrawsFirstSymbol(kh, ng) : kh;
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
    double ap[2], ac[2], zp[2], zc[2];
    rng::Normal2(rng::Key{nopt.seed, st_p, ent, 0}, 0, ap);
    rng::Normal2(rng::Key{nopt.seed, st_c, ent, 0}, 0, ac);
    rng::Normal2(rng::Key{nopt.seed, s2_p, ent, 0}, 0, zp);
    rng::Normal2(rng::Key{nopt.seed, s2_c, ent, 0}, 0, zc);
    const Real bpr = zp[0]*rt, bpi = zp[1]*rt, bcr = zc[0]*rt, bci = zc[1]*rt;
    const Real apr = ap[0]*rt, api = ap[1]*rt, acr = ac[0]*rt, aci = ac[1]*rt;
    t_beta2b[q] = bpr*bpr + bpi*bpi + bcr*bcr + bci*bci;
    // sum_s Im(A^s conj(B^s))
    t_betax[q] = (api*bpr - apr*bpi) + (aci*bcr - acr*bci);
    const int ia[5] = {0, 0, 0, 1, 1}, ib[5] = {0, 1, 2, 1, 2};
    for (int f=0; f<5; ++f) {
      const int a = ia[f], b = ib[f];
      const Real ep = e1[a]*e1[b] - e2[a]*e2[b];
      const Real ec = e1[a]*e2[b] + e2[a]*e1[b];
      hr(f,q) = ep*bpr + ec*bcr;
      hi(f,q) = ep*bpi + ec*bci;
    }
  }
  Kokkos::deep_copy(p2r, hr);
  Kokkos::deep_copy(p2i, hi);
  tpol2_re = p2r;
  tpol2_im = p2i;
}

//----------------------------------------------------------------------------------------
//! \fn Real ScalarField::DrawsTensorWeight
//! \brief sum_s |re A^s + i im B^s|^2 of mode q: the weight of a tensor mode whose
//! complex factor is re + i im (pair: (re^2 + im^2) sum_s |A^s|^2)

Real ScalarField::DrawsTensorWeight(const int q, const Real re, const Real im) const {
  if (draws_kind != kDrawsIndependent) { return (re*re + im*im)*t_beta2[q]; }
  return re*re*t_beta2[q] + im*im*t_beta2b[q] + 2.0*re*im*t_betax[q];
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::DrawsTensorRealised
//! \brief columns 5 and 6 of <basename>.sf.tens.hst with two draws: the linear sums of
//! this realisation, 4 sum_n w(W h) and sum_n w(W' h + W h') with the weight above (the
//! window as in NoiseTensorHistory)

void ScalarField::DrawsTensorRealised(const Real bg[8], Real &rh, Real &ra) {
  const Real hub = bg[3], a = bg[4], eps1 = bg[5];
  auto hte = Kokkos::create_mirror_view(mode_tent);
  Kokkos::deep_copy(hte, mode_tent);
  rh = 0.0;
  ra = 0.0;
  for (int q=0; q<nmode; ++q) {
    const int e = hte(q);
    const int n = it0 + 4*e;
    const Real x = nopt.sharpness*std::log(nopt.sigma*a*hub/t_kw[e]);
    const Real ch = std::cosh(x);
    const Real w = 0.5*(1.0 + std::tanh(x));
    const Real w1 = 0.5*nopt.sharpness*hub*(1.0 - eps1)/(ch*ch);
    rh += 4.0*DrawsTensorWeight(q, w*y0[n], w*y0[n+1]);
    ra += DrawsTensorWeight(q, w1*y0[n] + w*y0[n+2], w1*y0[n+1] + w*y0[n+3]);
  }
}

} // namespace scalarfield
