//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_io.cpp
//! \brief Diagnostics and file I/O of the NRPIC module: probe of the lapse and energy
//! density, history file, trajectories of tracked particles, full particle snapshots,
//! particle input files and particle restart files.  All files are written by a single
//! rank in native byte order.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_mesh.hpp"
#include "particles/nrpic_mpi.hpp"

namespace particles {

namespace {
void NrpicFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in nrpic_io.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

// On several ranks the files of the module are written by rank 0 (nrpic_mpi.cpp).
bool NrpicFileWriter(const bool multirank) {
  return (!multirank || global_variable::my_rank == 0);
}

// index of the stress component S_ab in the source container (Sxx Sxy Sxz Syy Syz Szz)
KOKKOS_INLINE_FUNCTION
int NrpicSymIdx(const int a, const int b) {
  const int lo = (a < b) ? a : b, hi = (a < b) ? b : a;
  return (lo == 0) ? hi : ((lo == 1) ? 2 + hi : 5);
}

// fluxes of the densitized energy and momentum equations through the direction c at one
// cell: f[0] = alpha sqrt(gamma) gamma^{cb} S_b, f[1+a] = alpha sqrt(gamma) gamma^{cb} S_ba
KOKKOS_INLINE_FUNCTION
void NrpicConsFlux(const DvceArray5D<Real> &m1, const DvceArray5D<Real> &tm, const int m,
                   const int k, const int j, const int i, const int c, Real f[4]) {
  Real g[3][3], gi[3][3];
  g[0][0] = m1(m,NRM_GXX,k,j,i); g[0][1] = m1(m,NRM_GXY,k,j,i);
  g[0][2] = m1(m,NRM_GXZ,k,j,i); g[1][1] = m1(m,NRM_GYY,k,j,i);
  g[1][2] = m1(m,NRM_GYZ,k,j,i); g[2][2] = m1(m,NRM_GZZ,k,j,i);
  g[1][0] = g[0][1]; g[2][0] = g[0][2]; g[2][1] = g[1][2];
  const Real det = nrpic::Inv3Sym(g, gi);
  const Real w = m1(m,NRM_ALP,k,j,i)*sqrt(fmax(det, 0.0));
  f[0] = 0.0;
  for (int b=0; b<3; ++b) {
    f[0] += w*gi[c][b]*tm(m,Tmunu::I_Tmunu_Sx+b,k,j,i);
  }
  for (int a=0; a<3; ++a) {
    f[1+a] = 0.0;
    for (int b=0; b<3; ++b) {
      f[1+a] += w*gi[c][b]*tm(m,Tmunu::I_Tmunu_Sxx+NrpicSymIdx(b,a),k,j,i);
    }
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicProbe
//! \brief trilinear (cloud-in-cell) interpolation of the lapse and of the deposited
//! energy density to the probe position, and proper time of the normal observer there,
//! tau = int alpha dt (third order in the step).  At a MeshBlock corner the interpolation is
//! the average of the eight surrounding cells.

void Particles::NrpicProbe(Real dt) {
  if (nropt.metric != NrpicMetric::mesh) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  const int nmb = pmy_pack->nmb_thispack;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const Real gmin[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min, pm->mesh_size.x3min};
  const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
  const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
  const bool per[3] = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};
  auto m1 = met1;
  const bool has_tm = nropt.deposit;
  DvceArray5D<Real> tm;
  if (has_tm) { tm = pmy_pack->ptmunu->u_tmunu; }

  // probe 0 is <particles> probe_x1..3; probes 1..nprobe are probeN_x1..3
  for (int ip=0; ip<=nropt.nprobe; ++ip) {
    const Real px = (ip == 0) ? nropt.probe[0] : nropt.probes[ip-1][0];
    const Real py = (ip == 0) ? nropt.probe[1] : nropt.probes[ip-1][1];
    const Real pz = (ip == 0) ? nropt.probe[2] : nropt.probes[ip-1][2];
    Real sa = 0.0, se = 0.0, sw = 0.0;
    Kokkos::parallel_reduce("nrpic_probe", Kokkos::RangePolicy<DevExeSpace>(0, 8),
    KOKKOS_LAMBDA(const int c, Real &la, Real &le, Real &lw) {
      const int mp = nrpic::FindBlock(sz, nmb, 0, px, py, pz);
      if (mp < 0) return;
      const Real h[3] = {sz(mp).dx1, sz(mp).dx2, sz(mp).dx3};
      const Real xp[3] = {px, py, pz};
      Real xb[3], s[3];
      for (int d=0; d<3; ++d) {
        Real xi = (xp[d] - gmin[d])/h[d] - 0.5;
        Real fl = floor(xi);
        s[d] = xi - fl;
        xb[d] = gmin[d] + (fl + 0.5)*h[d];
      }
      const Real xf = nrpic::WrapCoord(xb[0] + ((c & 1) ? h[0] : 0.0),
                                       dmin[0], dlen[0], per[0]);
      const Real yf = nrpic::WrapCoord(xb[1] + ((c & 2) ? h[1] : 0.0),
                                       dmin[1], dlen[1], per[1]);
      const Real zf = nrpic::WrapCoord(xb[2] + ((c & 4) ? h[2] : 0.0),
                                       dmin[2], dlen[2], per[2]);
      const Real w = ((c & 1) ? s[0] : 1.0 - s[0])*((c & 2) ? s[1] : 1.0 - s[1])
                    *((c & 4) ? s[2] : 1.0 - s[2]);
      const int mb = nrpic::FindBlock(sz, nmb, mp, xf, yf, zf);
      if (mb < 0) return;
      int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
      int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
      int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
      i = (i < is) ? is : ((i > ie) ? ie : i);
      j = (j < js) ? js : ((j > je) ? je : j);
      k = (k < ks) ? ks : ((k > ke) ? ke : k);
      la += w*m1(mb,NRM_ALP,k,j,i);
      if (has_tm) { le += w*tm(mb,Tmunu::I_Tmunu_E,k,j,i); }
      lw += w;
    }, Kokkos::Sum<Real>(sa), Kokkos::Sum<Real>(se), Kokkos::Sum<Real>(sw));
    if (nr_multirank) { NrpicMpiProbe(px, py, pz, sa, se, sw); }     // several ranks

    if (sw > 0.0) {
      const Real anew = sa/sw;
      Real &tau = (ip == 0) ? tau_probe : tau_probes[ip-1];
      Real &alp = (ip == 0) ? alpha_probe : alpha_probes[ip-1];
      Real &eng = (ip == 0) ? e_probe : e_probes[ip-1];
      if (dt > 0.0) {
        // proper time of the normal observer over the step: third-order formula with
        // the lapse of the two previous times (trapezoidal rule on the first step).
        // The parabola through the lapse at -h0, 0 and dt is integrated over the step;
        // for equal steps this is dt (5 anew + 8 alp - aold)/12.
        const Real aold = alpha_probe_old[ip];
        if (aold > 0.0) {
          const Real h0 = (dt_probe_old > 0.0) ? dt_probe_old : dt;
          const Real s1 = (anew - alp)/dt, s0 = (alp - aold)/h0;
          const Real d1 = (s1*h0 + s0*dt)/(h0 + dt);
          const Real d2 = 2.0*(s1 - s0)/(h0 + dt);
          tau += dt*(alp + 0.5*dt*d1 + dt*dt*d2/6.0);
        } else {
          tau += 0.5*(alp + anew)*dt;
        }
        alpha_probe_old[ip] = alp;
      }
      alp = anew;
      eng = se/sw;
    }
  }
  if (dt > 0.0) { dt_probe_old = dt; }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteHistory
//! \brief appends one record to <basename>.nrpic.hst

void Particles::NrpicWriteHistory(Real time, int ncycle, bool header) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int np = nprtcl_thispack;

  // particle sums of rest mass and momentum
  Real sm = 0.0, sux = 0.0, suy = 0.0, suz = 0.0;
  if (np > 0) {
    auto pr = prtcl_rdata;
    Kokkos::parallel_reduce("nrpic_sums", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, Real &lm, Real &lx, Real &ly, Real &lz) {
      const Real mm = (pr(IPM,p) > 0.0) ? pr(IPM,p) : 0.0;   // null particles: none
      lm += mm;
      lx += mm*pr(IPVX,p);
      ly += mm*pr(IPVY,p);
      lz += mm*pr(IPVZ,p);
    }, Kokkos::Sum<Real>(sm), Kokkos::Sum<Real>(sux), Kokkos::Sum<Real>(suy),
       Kokkos::Sum<Real>(suz));
  }
  nrpic::MpiSum({&sm, &sux, &suy, &suz});                            // several ranks
  sum_m = sm; sum_mu[0] = sux; sum_mu[1] = suy; sum_mu[2] = suz;

  // minimum of the lapse over the mesh
  Real amin = 1.0;
  if (nropt.metric == NrpicMetric::mesh) {
    auto m1 = met1;
    const int nmb = pmy_pack->nmb_thispack;
    Kokkos::parallel_reduce("nrpic_amin",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
        {0, indcs.ks, indcs.js, indcs.is},
        {nmb, indcs.ke+1, indcs.je+1, indcs.ie+1}),
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &lmin) {
      lmin = fmin(lmin, m1(m,NRM_ALP,k,j,i));
    }, Kokkos::Min<Real>(amin));
    nrpic::MpiMin({&amin});                                          // several ranks
  }

  // mesh statistics: proper volume, volume-weighted mean of K, extrema of the lapse
  // and of the energy density
  Real vol = 0.0, kvol = 0.0, amax = 0.0, emax = 0.0, emin = 0.0;
  if (nropt.metric == NrpicMetric::mesh) {
    auto m1 = met1;
    auto sz = pmy_pack->pmb->mb_size.d_view;
    const int nmb = pmy_pack->nmb_thispack;
    const bool has_tm = nropt.deposit;
    const bool has_z4c = (pmy_pack->pz4c != nullptr);
    DvceArray5D<Real> tm;
    if (has_tm) { tm = pmy_pack->ptmunu->u_tmunu; }
    DvceArray5D<Real> u0;
    if (has_z4c) { u0 = pmy_pack->pz4c->u0; }
    const int ikhat = z4c::Z4c::I_Z4C_KHAT, itheta = z4c::Z4c::I_Z4C_THETA;
    Real lemin = 1.0e300;
    Kokkos::parallel_reduce("nrpic_meshstat",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
        {0, indcs.ks, indcs.js, indcs.is},
        {nmb, indcs.ke+1, indcs.je+1, indcs.ie+1}),
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &lv,
                  Real &lk, Real &lamax, Real &lemax, Real &llemin) {
      const Real det = adm::SpatialDet(m1(m,NRM_GXX,k,j,i), m1(m,NRM_GXY,k,j,i),
                                       m1(m,NRM_GXZ,k,j,i), m1(m,NRM_GYY,k,j,i),
                                       m1(m,NRM_GYZ,k,j,i), m1(m,NRM_GZZ,k,j,i));
      const Real w = sqrt(fabs(det))*sz(m).dx1*sz(m).dx2*sz(m).dx3;
      lv += w;
      if (has_z4c) { lk += w*(u0(m,ikhat,k,j,i) + 2.0*u0(m,itheta,k,j,i)); }
      lamax = fmax(lamax, m1(m,NRM_ALP,k,j,i));
      if (has_tm) {
        lemax = fmax(lemax, tm(m,Tmunu::I_Tmunu_E,k,j,i));
        llemin = fmin(llemin, tm(m,Tmunu::I_Tmunu_E,k,j,i));
      }
    }, Kokkos::Sum<Real>(vol), Kokkos::Sum<Real>(kvol), Kokkos::Max<Real>(amax),
       Kokkos::Max<Real>(emax), Kokkos::Min<Real>(lemin));
    nrpic::MpiSum({&vol, &kvol});                                    // several ranks
    nrpic::MpiMax({&amax, &emax});
    nrpic::MpiMin({&lemin});
    emin = (lemin < 1.0e299) ? lemin : 0.0;
  }
  // several ranks: numbers of the whole run, written by rank 0
  int np_all = np, nmb_all = pmy_pack->nmb_thispack;
  int pmaxit = push_maxit, punconv = push_unconverged;
  if (nr_multirank) {
    np_all = pm->nprtcl_total;
    nmb_all = pm->nmb_total;
    nrpic::MpiMax({&pmaxit});
    nrpic::MpiSum({&punconv});
    NrpicMpiWriteHistory(time, ncycle, header);
  }
  if (!NrpicFileWriter(nr_multirank)) return;

  std::string fname = nr_basename + ".nrpic.hst";
  std::FILE *fp = std::fopen(fname.c_str(), header ? "w" : "a");
  if (fp == nullptr) NrpicFatal("cannot open " + fname);
  if (header) {
    std::fprintf(fp, "# NRPIC history\n");
    std::fprintf(fp, "# [1]=time [2]=ncycle [3]=np [4]=sum_m [5]=sum_mW [6]=sum_mux "
                 "[7]=sum_muy [8]=sum_muz [9]=int_E [10]=int_Sx [11]=int_Sy [12]=int_Sz "
                 "[13]=alpha_probe [14]=E_probe [15]=tau_probe [16]=alpha_min "
                 "[17]=n_excised [18]=m_excised [19]=n_escaped [20]=m_escaped "
                 "[21]=push_maxit [22]=push_unconverged [23]=nmb "
                 "[24]=int_E_filtered [25]=int_Sx_filtered [26]=int_Sy_filtered "
                 "[27]=int_Sz_filtered [28]=proper_volume [29]=mean_K [30]=alpha_max "
                 "[31]=E_max [32]=E_min");
    for (int n=0; n<nropt.nprobe; ++n) {
      std::fprintf(fp, " [%d]=alpha_probe%d [%d]=E_probe%d [%d]=tau_probe%d",
                   33+3*n, n+1, 34+3*n, n+1, 35+3*n, n+1);
    }
    std::fprintf(fp, "\n");
  }
  std::fprintf(fp, "%.15e %d %d %.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e "
               "%.15e %.15e %.15e %.15e %d %.15e %d %.15e %d %d %d "
               "%.15e %.15e %.15e %.15e",
               time, ncycle, np_all, sum_m, sum_mw, sum_mu[0], sum_mu[1], sum_mu[2],
               dep_sum[0], dep_sum[1], dep_sum[2], dep_sum[3], alpha_probe, e_probe,
               tau_probe, amin, n_excised, mass_excised, n_escaped, mass_escaped,
               pmaxit, punconv, nmb_all,
               dep_sum_filt[0], dep_sum_filt[1], dep_sum_filt[2], dep_sum_filt[3]);
  std::fprintf(fp, " %.15e %.15e %.15e %.15e %.15e", vol, (vol > 0.0) ? kvol/vol : 0.0,
               amax, emax, emin);
  for (int n=0; n<nropt.nprobe; ++n) {
    std::fprintf(fp, " %.15e %.15e %.15e", alpha_probes[n], e_probes[n], tau_probes[n]);
  }
  std::fprintf(fp, "\n");
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteConstraintStats
//! \brief appends one record to <basename>.cstat.hst: extrema over the mesh of the
//! conformal factor chi, of the trace K and of the energy density, and the largest value
//! and the cell average of the constraints, absolute and relative,
//!   H   = R + (2/3) K^2 - A_ij A^ij - 16 pi E,
//!   M_i = D_j A^j_i - (2/3) d_i K - 8 pi S_i,      |M| = sqrt(gamma^ij M_i M_j),
//!   H_r = |H| / sqrt(sum of the squares of the four terms of H),
//!   M_r = |M| / sqrt(sum over the three terms T of gamma^ij T_i T_j)
//! (Mertens, Giblin & Starkman 2016; Daverio, Dirian & Mitsou 2019).  The averages give
//! every cell the same weight (uniform mesh).

void Particles::NrpicWriteConstraintStats(Real time, bool header) {
  if (pmy_pack->pz4c == nullptr || !nropt.deposit) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto con = pmy_pack->pz4c->con;
  auto adm = pmy_pack->padm->adm;
  auto u0 = pmy_pack->pz4c->u0;
  auto tm = pmy_pack->ptmunu->u_tmunu;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  const int nmb = pmy_pack->nmb_thispack;
  const int ikhat = z4c::Z4c::I_Z4C_KHAT, itheta = z4c::Z4c::I_Z4C_THETA;
  const int ichi = z4c::Z4c::I_Z4C_CHI;
  // (several ranks: the cells of the whole mesh)
  const Real ncell = static_cast<Real>(nr_multirank ? pm->nmb_total : nmb)
                     *indcs.nx1*indcs.nx2*indcs.nx3;

  Real chimin = 1.0e300, chimax = -1.0e300, kmin = 1.0e300, kmax = -1.0e300;
  Real emin = 1.0e300, emax = -1.0e300, thmax = 0.0;
  Kokkos::parallel_reduce("nrpic_cstat1",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
      {0, indcs.ks, indcs.js, indcs.is},
      {nmb, indcs.ke+1, indcs.je+1, indcs.ie+1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &lcmin,
                Real &lcmax, Real &lkmin, Real &lkmax, Real &lemin, Real &lemax,
                Real &lth) {
    const Real chi = u0(m,ichi,k,j,i);
    const Real trk = u0(m,ikhat,k,j,i) + 2.0*u0(m,itheta,k,j,i);
    const Real e = tm(m,Tmunu::I_Tmunu_E,k,j,i);
    lcmin = fmin(lcmin, chi);
    lcmax = fmax(lcmax, chi);
    lkmin = fmin(lkmin, trk);
    lkmax = fmax(lkmax, trk);
    lemin = fmin(lemin, e);
    lemax = fmax(lemax, e);
    lth = fmax(lth, fabs(u0(m,itheta,k,j,i)));
  }, Kokkos::Min<Real>(chimin), Kokkos::Max<Real>(chimax), Kokkos::Min<Real>(kmin),
     Kokkos::Max<Real>(kmax), Kokkos::Min<Real>(emin), Kokkos::Max<Real>(emax),
     Kokkos::Max<Real>(thmax));

  Real hmax = 0.0, hsum = 0.0, hrmax = 0.0, hrsum = 0.0;
  Real mmax = 0.0, msum = 0.0, mrmax = 0.0, mrsum = 0.0;
  Kokkos::parallel_reduce("nrpic_cstat2",
    Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
      {0, indcs.ks, indcs.js, indcs.is},
      {nmb, indcs.ke+1, indcs.je+1, indcs.ie+1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &lhmax,
                Real &lhsum, Real &lhrmax, Real &lhrsum, Real &lmmax, Real &lmsum,
                Real &lmrmax, Real &lmrsum) {
    Real g[3][3], kd[3][3], gi[3][3];
    for (int a=0; a<3; ++a) {
      for (int b=0; b<3; ++b) {
        g[a][b] = adm.g_dd(m,a,b,k,j,i);
        kd[a][b] = adm.vK_dd(m,a,b,k,j,i);
      }
    }
    nrpic::Inv3Sym(g, gi);
    Real trk = 0.0, kk = 0.0;
    for (int a=0; a<3; ++a) {
      for (int b=0; b<3; ++b) {
        trk += gi[a][b]*kd[a][b];
        for (int c=0; c<3; ++c) {
          for (int d=0; d<3; ++d) {
            kk += gi[a][c]*gi[b][d]*kd[a][b]*kd[c][d];
          }
        }
      }
    }
    const Real a2 = kk - trk*trk/3.0;
    const Real e16 = 16.0*M_PI*tm(m,Tmunu::I_Tmunu_E,k,j,i);
    const Real h = con.H(m,k,j,i);
    const Real k23 = 2.0*trk*trk/3.0;
    const Real ricci = h - k23 + a2 + e16;
    const Real hden = sqrt(ricci*ricci + k23*k23 + a2*a2 + e16*e16);
    const Real habs = fabs(h);
    const Real hr = (hden > 0.0) ? habs/hden : 0.0;
    lhmax = fmax(lhmax, habs);
    lhsum += habs;
    lhrmax = fmax(lhrmax, hr);
    lhrsum += hr;

    // gradient of K with fourth-order centred differences
    const Real idx[3] = {1.0/sz(m).dx1, 1.0/sz(m).dx2, 1.0/sz(m).dx3};
    Real dk[3];
    dk[0] = idx[0]*(8.0*((u0(m,ikhat,k,j,i+1) + 2.0*u0(m,itheta,k,j,i+1))
                         - (u0(m,ikhat,k,j,i-1) + 2.0*u0(m,itheta,k,j,i-1)))
                    - ((u0(m,ikhat,k,j,i+2) + 2.0*u0(m,itheta,k,j,i+2))
                       - (u0(m,ikhat,k,j,i-2) + 2.0*u0(m,itheta,k,j,i-2))))/12.0;
    dk[1] = idx[1]*(8.0*((u0(m,ikhat,k,j+1,i) + 2.0*u0(m,itheta,k,j+1,i))
                         - (u0(m,ikhat,k,j-1,i) + 2.0*u0(m,itheta,k,j-1,i)))
                    - ((u0(m,ikhat,k,j+2,i) + 2.0*u0(m,itheta,k,j+2,i))
                       - (u0(m,ikhat,k,j-2,i) + 2.0*u0(m,itheta,k,j-2,i))))/12.0;
    dk[2] = idx[2]*(8.0*((u0(m,ikhat,k+1,j,i) + 2.0*u0(m,itheta,k+1,j,i))
                         - (u0(m,ikhat,k-1,j,i) + 2.0*u0(m,itheta,k-1,j,i)))
                    - ((u0(m,ikhat,k+2,j,i) + 2.0*u0(m,itheta,k+2,j,i))
                       - (u0(m,ikhat,k-2,j,i) + 2.0*u0(m,itheta,k-2,j,i))))/12.0;
    Real md[3], t1[3], t2[3], t3[3];
    for (int a=0; a<3; ++a) {
      md[a] = con.M_d(m,a,k,j,i);
      t2[a] = -2.0*dk[a]/3.0;
      t3[a] = -8.0*M_PI*tm(m,Tmunu::I_Tmunu_Sx+a,k,j,i);
      t1[a] = md[a] - t2[a] - t3[a];
    }
    Real m2 = 0.0, d2 = 0.0;
    for (int a=0; a<3; ++a) {
      for (int b=0; b<3; ++b) {
        m2 += gi[a][b]*md[a]*md[b];
        d2 += gi[a][b]*(t1[a]*t1[b] + t2[a]*t2[b] + t3[a]*t3[b]);
      }
    }
    const Real mabs = sqrt(fmax(m2, 0.0));
    const Real mr = (d2 > 0.0) ? mabs/sqrt(d2) : 0.0;
    lmmax = fmax(lmmax, mabs);
    lmsum += mabs;
    lmrmax = fmax(lmrmax, mr);
    lmrsum += mr;
  }, Kokkos::Max<Real>(hmax), Kokkos::Sum<Real>(hsum), Kokkos::Max<Real>(hrmax),
     Kokkos::Sum<Real>(hrsum), Kokkos::Max<Real>(mmax), Kokkos::Sum<Real>(msum),
     Kokkos::Max<Real>(mrmax), Kokkos::Sum<Real>(mrsum));

  // the constraint on the conformal connection, |Gamma - Gamma(metric)|/2 in the
  // conformal metric, and the mean of |Theta|
  Real zmax = 0.0, zsum = 0.0, thsum = 0.0;
  {
    auto &ix = pm->mb_indcs;
    const int is_ = ix.is, js_ = ix.js, ks_ = ix.ks;
    const int m1_ = ix.nx1, m2_ = ix.nx2, m3_ = ix.nx3;
    Kokkos::parallel_reduce("nrpic_zstat",
                            Kokkos::RangePolicy<DevExeSpace>(0, nmb*m3_*m2_*m1_),
    KOKKOS_LAMBDA(const int idx, Real &lzmax, Real &lzsum, Real &lthsum) {
      int m = idx/(m3_*m2_*m1_);
      int rem = idx - m*(m3_*m2_*m1_);
      int k = rem/(m2_*m1_);
      rem -= k*(m2_*m1_);
      int j = rem/m1_;
      int i = rem - j*m1_;
      const Real zz = sqrt(fmax(con.Z(m,k+ks_,j+js_,i+is_), 0.0));
      lzmax = fmax(lzmax, zz);
      lzsum += zz;
      lthsum += fabs(u0(m,itheta,k+ks_,j+js_,i+is_));
    }, Kokkos::Max<Real>(zmax), Kokkos::Sum<Real>(zsum), Kokkos::Sum<Real>(thsum));
  }
  // several ranks: extrema and sums of the whole mesh, written by rank 0
  nrpic::MpiMin({&chimin, &kmin, &emin});
  nrpic::MpiMax({&chimax, &kmax, &emax, &thmax, &hmax, &hrmax, &mmax, &mrmax, &zmax});
  nrpic::MpiSum({&hsum, &hrsum, &msum, &mrsum, &zsum, &thsum});
  if (!NrpicFileWriter(nr_multirank)) return;

  std::string fname = nr_basename + ".cstat.hst";
  std::FILE *fp = std::fopen(fname.c_str(), header ? "w" : "a");
  if (fp == nullptr) NrpicFatal("cannot open " + fname);
  if (header) {
    std::fprintf(fp, "# NRPIC constraint statistics\n");
    std::fprintf(fp, "# [1]=time [2]=chi_min [3]=chi_max [4]=K_min [5]=K_max [6]=E_min "
                 "[7]=E_max [8]=Theta_max [9]=H_max [10]=H_mean [11]=Hr_max [12]=Hr_mean "
                 "[13]=M_max [14]=M_mean [15]=Mr_max [16]=Mr_mean [17]=Z_max [18]=Z_mean "
                 "[19]=Theta_mean\n");
  }
  std::fprintf(fp, "%.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e "
               "%.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e\n", time, chimin, chimax,
               kmin, kmax, emin, emax, thmax, hmax, hsum/ncell, hrmax, hrsum/ncell, mmax,
               msum/ncell, mrmax, mrsum/ncell, zmax, zsum/ncell, thsum/ncell);
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteLine
//! \brief appends the fields along the mesh line through the first cells in x2 and x3
//! to <basename>.line.bin, as records of 1 + 5 n doubles: time, then chi, alpha, K, E and
//! S_x at the n cells of the line in order of increasing x1.  The header call writes
//! <basename>.line.txt with n and the cell centres.  Uniform mesh, one rank.

void Particles::NrpicWriteLine(Real time, bool header) {
  if (pmy_pack->pz4c == nullptr || !nropt.deposit) return;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int nx1 = indcs.nx1, is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmb = pmy_pack->nmb_thispack;
  const int ng1 = pm->mesh_indcs.nx1;
  const Real x1min = pm->mesh_size.x1min;
  const Real dx1 = (pm->mesh_size.x1max - x1min)/static_cast<Real>(ng1);
  const Real tol = 1.0e-10*(pm->mesh_size.x2max - pm->mesh_size.x2min);

  // the MeshBlocks on the line, and the five fields along it
  auto sz = pmy_pack->pmb->mb_size.h_view;
  DvceArray3D<Real> line("nrpic_line", nmb, 5, nx1);
  auto u0 = pmy_pack->pz4c->u0;
  auto tm = pmy_pack->ptmunu->u_tmunu;
  const int ikhat = z4c::Z4c::I_Z4C_KHAT, itheta = z4c::Z4c::I_Z4C_THETA;
  const int ichi = z4c::Z4c::I_Z4C_CHI, ialp = z4c::Z4c::I_Z4C_ALPHA;
  par_for("nrpic_line", DevExeSpace(), 0, nmb-1, 0, nx1-1,
  KOKKOS_LAMBDA(const int m, const int i) {
    line(m,0,i) = u0(m,ichi,ks,js,is+i);
    line(m,1,i) = u0(m,ialp,ks,js,is+i);
    line(m,2,i) = u0(m,ikhat,ks,js,is+i) + 2.0*u0(m,itheta,ks,js,is+i);
    line(m,3,i) = tm(m,Tmunu::I_Tmunu_E,ks,js,is+i);
    line(m,4,i) = tm(m,Tmunu::I_Tmunu_Sx,ks,js,is+i);
  });
  auto lh = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), line);
  std::vector<double> buf(1 + 5*static_cast<size_t>(ng1), 0.0);
  buf[0] = time;
  for (int m=0; m<nmb; ++m) {
    if (std::abs(sz(m).x2min - pm->mesh_size.x2min) > tol ||
        std::abs(sz(m).x3min - pm->mesh_size.x3min) > tol) continue;
    const int i0 = static_cast<int>(std::floor((sz(m).x1min - x1min)/dx1 + 0.5));
    for (int v=0; v<5; ++v) {
      for (int i=0; i<nx1; ++i) {
        if (i0 + i >= 0 && i0 + i < ng1) {
          buf[1 + static_cast<size_t>(v)*ng1 + i0 + i] = lh(m,v,i);
        }
      }
    }
  }
  // several ranks: each cell of the line is set by one rank; rank 0 writes
  nrpic::MpiSumArray(buf.data() + 1, buf.size() - 1);
  if (!NrpicFileWriter(nr_multirank)) return;
  if (header) {
    std::string ftxt = nr_basename + ".line.txt";
    std::FILE *ft = std::fopen(ftxt.c_str(), "w");
    if (ft == nullptr) NrpicFatal("cannot open " + ftxt);
    std::fprintf(ft, "# records of 1 + 5 n doubles in the .line.bin file: time, chi, alpha, "
                 "K, E, S_x at the n cell centres below\n%d\n", ng1);
    for (int i=0; i<ng1; ++i) { std::fprintf(ft, "%.15e\n", x1min + (i + 0.5)*dx1); }
    std::fclose(ft);
  }
  std::string fname = nr_basename + ".line.bin";
  std::FILE *fp = std::fopen(fname.c_str(), header ? "wb" : "ab");
  if (fp == nullptr) NrpicFatal("cannot open " + fname);
  std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteEnergyField
//! \brief writes the energy density E and the conformal factor chi of the whole uniform
//! mesh to <basename>.field.NNNNN.bin: 8 bytes "NRFIELD1", the time (double), 3 int64
//! (n1, n2, n3), then two arrays of n3*n2*n1 floats (E, chi), first index fastest.
//! With <particles> field_constraints = true the magic is "NRFIELD2" and seven more
//! arrays follow: the Hamiltonian constraint, the three components of the momentum
//! constraint, Khat, Theta and the lapse, all as doubles.

void Particles::NrpicWriteEnergyField(Real time, int index) {
  if (pmy_pack->pz4c == nullptr || !nropt.deposit) return;
  Mesh *pm = pmy_pack->pmesh;
  if (pm->multilevel) return;
  auto &indcs = pm->mb_indcs;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmb = pmy_pack->nmb_thispack;
  const std::int64_t g1 = pm->mesh_indcs.nx1, g2 = pm->mesh_indcs.nx2;
  const std::int64_t g3 = pm->mesh_indcs.nx3;
  const Real d1 = (pm->mesh_size.x1max - pm->mesh_size.x1min)/static_cast<Real>(g1);
  const Real d2 = (pm->mesh_size.x2max - pm->mesh_size.x2min)/static_cast<Real>(g2);
  const Real d3 = (pm->mesh_size.x3max - pm->mesh_size.x3min)/static_cast<Real>(g3);
  auto tmh = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(),
                                                 pmy_pack->ptmunu->u_tmunu);
  auto u0h = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), pmy_pack->pz4c->u0);
  auto sz = pmy_pack->pmb->mb_size.h_view;
  const size_t ncell = static_cast<size_t>(g1)*g2*g3;
  std::vector<float> e(ncell), c(ncell);
  const int ichi = z4c::Z4c::I_Z4C_CHI;
  for (int m=0; m<nmb; ++m) {
    const std::int64_t i0 = static_cast<std::int64_t>(
        std::floor((sz(m).x1min - pm->mesh_size.x1min)/d1 + 0.5));
    const std::int64_t j0 = static_cast<std::int64_t>(
        std::floor((sz(m).x2min - pm->mesh_size.x2min)/d2 + 0.5));
    const std::int64_t k0 = static_cast<std::int64_t>(
        std::floor((sz(m).x3min - pm->mesh_size.x3min)/d3 + 0.5));
    for (int k=0; k<nx3; ++k) {
      for (int j=0; j<nx2; ++j) {
        for (int i=0; i<nx1; ++i) {
          const size_t idx = (static_cast<size_t>(k0 + k)*g2 + (j0 + j))*g1 + (i0 + i);
          e[idx] = static_cast<float>(tmh(m,Tmunu::I_Tmunu_E,ks+k,js+j,is+i));
          c[idx] = static_cast<float>(u0h(m,ichi,ks+k,js+j,is+i));
        }
      }
    }
  }
  // several ranks: each cell is set by one rank, so the sums are exact.  Rank 0 writes
  // the file; the others go through the same statements into the null device, because
  // the sums of the constraint arrays below sit between the writes.
  nrpic::MpiSumArray(e.data(), ncell);
  nrpic::MpiSumArray(c.data(), ncell);
  char num[16];
  std::snprintf(num, sizeof(num), "%05d", index);
  std::string fname = nr_basename + ".field." + num + ".bin";
  if (!NrpicFileWriter(nr_multirank)) { fname = "/dev/null"; }
  std::FILE *fp = std::fopen(fname.c_str(), "wb");
  if (fp == nullptr) NrpicFatal("cannot open " + fname);
  const std::int64_t dims[3] = {g1, g2, g3};
  const double tt = time;
  std::fwrite(nropt.field_constraints ? "NRFIELD2" : "NRFIELD1", 1, 8, fp);
  std::fwrite(&tt, sizeof(double), 1, fp);
  std::fwrite(dims, sizeof(std::int64_t), 3, fp);
  std::fwrite(e.data(), sizeof(float), ncell, fp);
  std::fwrite(c.data(), sizeof(float), ncell, fp);
  if (nropt.field_constraints) {
    auto conh = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(),
                                                    pmy_pack->pz4c->u_con);
    const int src[7] = {z4c::Z4c::I_CON_H, z4c::Z4c::I_CON_MX, z4c::Z4c::I_CON_MY,
                        z4c::Z4c::I_CON_MZ, z4c::Z4c::I_Z4C_KHAT, z4c::Z4c::I_Z4C_THETA,
                        z4c::Z4c::I_Z4C_ALPHA};
    std::vector<double> buf(ncell);
    for (int n=0; n<7; ++n) {
      // several ranks: the cells of the other ranks still hold the sum of the last array
      if (nr_multirank) { std::fill(buf.begin(), buf.end(), 0.0); }
      for (int m=0; m<nmb; ++m) {
        const std::int64_t i0 = static_cast<std::int64_t>(
            std::floor((sz(m).x1min - pm->mesh_size.x1min)/d1 + 0.5));
        const std::int64_t j0 = static_cast<std::int64_t>(
            std::floor((sz(m).x2min - pm->mesh_size.x2min)/d2 + 0.5));
        const std::int64_t k0 = static_cast<std::int64_t>(
            std::floor((sz(m).x3min - pm->mesh_size.x3min)/d3 + 0.5));
        for (int k=0; k<nx3; ++k) {
          for (int j=0; j<nx2; ++j) {
            for (int i=0; i<nx1; ++i) {
              const size_t idx = (static_cast<size_t>(k0 + k)*g2 + (j0 + j))*g1 + (i0 + i);
              buf[idx] = (n < 4) ? conh(m,src[n],ks+k,js+j,is+i)
                                 : u0h(m,src[n],ks+k,js+j,is+i);
            }
          }
        }
      }
      nrpic::MpiSumArray(buf.data(), ncell);                         // several ranks
      std::fwrite(buf.data(), sizeof(double), ncell, fp);
    }
  }
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteConservation
//! \brief conservation of energy and momentum of the deposited matter on the mesh
//! (the test of Daverio, Dirian & Mitsou 2019, Sec. 4.4, in the variables of this code).
//! With zero shift and the densities D = sqrt(gamma) E, D_i = sqrt(gamma) S_i, the
//! equations nabla_b T^{ab} = 0 read
//!   d_t D   + d_c (alpha sqrt(gamma) S^c)   = alpha K_ab sqrt(gamma) S^ab
//!                                             - sqrt(gamma) S^c d_c alpha,
//!   d_t D_a + d_c (alpha sqrt(gamma) S^c_a) = - D d_a alpha
//!                                             + (alpha/2) sqrt(gamma) S^bc d_a gamma_bc.
//! The right-hand sides and the divergences are evaluated at every step with
//! fourth-order differences, the time derivative from three successive steps, and the
//! residuals C^E, C^P_a are those of the middle step.  Each is divided by the root of
//! the sum of squares of the terms of its equation (C_r), as for the constraints.
//! Record of <basename>.cons.hst: time of the middle step; mean and maximum of C^E_r;
//! mean and maximum of C^P_r; mean of |C^E|/D and of |C^P|/D.
//! The fields of the two previous steps are kept in memory.  A continued run evaluates
//! those of the state it starts from (NrpicConsStartRestart) and reads the densities of
//! the step before from the particle restart file when the record is due at its first
//! cycle (NrpicConsWriteRestart), so that no record is lost.  Uniform meshes only.

void Particles::NrpicWriteConservation(Real time, Real dt, bool header, bool write) {
  if (pmy_pack->pz4c == nullptr || !nropt.deposit) return;
  Mesh *pm = pmy_pack->pmesh;
  if (pm->multilevel) return;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
  const int nmb = pmy_pack->nmb_thispack;
  const int nmb1 = nmb - 1;
  if (cons_new.extent(0) == 0 || header) {
    const int n1 = indcs.nx1 + 2*indcs.ng, n2 = indcs.nx2 + 2*indcs.ng;
    const int n3 = indcs.nx3 + 2*indcs.ng;
    int nmbm = std::max((pmy_pack->nmb_thispack), (pm->nmb_maxperrank));
    Kokkos::realloc(cons_new, nmbm, 10, n3, n2, n1);
    Kokkos::realloc(cons_old, nmbm, 10, n3, n2, n1);
    Kokkos::realloc(cons_d2, nmbm, 4, n3, n2, n1);
    cons_valid = 0;
  }

  // ghost cells of the sources (the divergences need two layers)
  auto &tmu = pmy_pack->ptmunu->u_tmunu;
  (void) pbval_tm->InitRecv(Tmunu::N_Tmunu);
  (void) pbval_tm->PackAndSendCC(tmu, coarse_tm);
  (void) pbval_tm->ClearSend();
  (void) pbval_tm->ClearRecv();
  (void) pbval_tm->RecvAndUnpackCC(tmu, coarse_tm);

  auto tm = tmu;
  auto m1 = met1;
  auto adm = pmy_pack->padm->adm;
  auto sz = pmy_pack->pmb->mb_size.d_view;
  auto cn = cons_new;
  par_for("nrpic_cons", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    Real g[3][3], gi[3][3];
    g[0][0] = m1(m,NRM_GXX,k,j,i); g[0][1] = m1(m,NRM_GXY,k,j,i);
    g[0][2] = m1(m,NRM_GXZ,k,j,i); g[1][1] = m1(m,NRM_GYY,k,j,i);
    g[1][2] = m1(m,NRM_GYZ,k,j,i); g[2][2] = m1(m,NRM_GZZ,k,j,i);
    g[1][0] = g[0][1]; g[2][0] = g[0][2]; g[2][1] = g[1][2];
    const Real det = nrpic::Inv3Sym(g, gi);
    const Real sg = sqrt(fmax(det, 0.0));
    const Real alp = m1(m,NRM_ALP,k,j,i);
    const Real idx[3] = {1.0/sz(m).dx1, 1.0/sz(m).dx2, 1.0/sz(m).dx3};
    const int gidx[3][3] = {{NRM_GXX, NRM_GXY, NRM_GXZ}, {NRM_GXY, NRM_GYY, NRM_GYZ},
                            {NRM_GXZ, NRM_GYZ, NRM_GZZ}};
    // derivatives of the lapse and of the metric, divergences of the fluxes
    Real dalp[3], dg[3][3][3], div[4] = {0.0, 0.0, 0.0, 0.0};
    for (int c=0; c<3; ++c) {
      const int di = (c == 0) ? 1 : 0, dj = (c == 1) ? 1 : 0, dk = (c == 2) ? 1 : 0;
      dalp[c] = idx[c]*(8.0*(m1(m,NRM_ALP,k+dk,j+dj,i+di) - m1(m,NRM_ALP,k-dk,j-dj,i-di))
                        - (m1(m,NRM_ALP,k+2*dk,j+2*dj,i+2*di)
                           - m1(m,NRM_ALP,k-2*dk,j-2*dj,i-2*di)))/12.0;
      for (int a=0; a<3; ++a) {
        for (int b=a; b<3; ++b) {
          const int n = gidx[a][b];
          dg[c][a][b] = idx[c]*(8.0*(m1(m,n,k+dk,j+dj,i+di) - m1(m,n,k-dk,j-dj,i-di))
                                - (m1(m,n,k+2*dk,j+2*dj,i+2*di)
                                   - m1(m,n,k-2*dk,j-2*dj,i-2*di)))/12.0;
          dg[c][b][a] = dg[c][a][b];
        }
      }
      Real fp1[4], fm1[4], fp2[4], fm2[4];
      NrpicConsFlux(m1, tm, m, k+dk, j+dj, i+di, c, fp1);
      NrpicConsFlux(m1, tm, m, k-dk, j-dj, i-di, c, fm1);
      NrpicConsFlux(m1, tm, m, k+2*dk, j+2*dj, i+2*di, c, fp2);
      NrpicConsFlux(m1, tm, m, k-2*dk, j-2*dj, i-2*di, c, fm2);
      for (int n=0; n<4; ++n) {
        div[n] += idx[c]*(8.0*(fp1[n] - fm1[n]) - (fp2[n] - fm2[n]))/12.0;
      }
    }
    // densities and raised components at this cell
    const Real dE = sg*tm(m,Tmunu::I_Tmunu_E,k,j,i);
    Real su[3], suu[3][3];
    for (int a=0; a<3; ++a) {
      su[a] = 0.0;
      for (int b=0; b<3; ++b) {
        su[a] += sg*gi[a][b]*tm(m,Tmunu::I_Tmunu_Sx+b,k,j,i);
        suu[a][b] = 0.0;
        for (int c=0; c<3; ++c) {
          for (int d=0; d<3; ++d) {
            suu[a][b] += sg*gi[a][c]*gi[b][d]
                         *tm(m,Tmunu::I_Tmunu_Sxx+NrpicSymIdx(c,d),k,j,i);
          }
        }
      }
    }
    Real ks_ = 0.0, sda = 0.0;
    for (int a=0; a<3; ++a) {
      sda += su[a]*dalp[a];
      for (int b=0; b<3; ++b) {
        ks_ += adm.vK_dd(m,a,b,k,j,i)*suu[a][b];
      }
    }
    cn(m,0,k,j,i) = dE;
    cn(m,4,k,j,i) = -div[0] + alp*ks_ - sda;
    cn(m,8,k,j,i) = SQR(div[0]) + SQR(alp*ks_) + SQR(sda);
    Real den = 0.0;
    for (int a=0; a<3; ++a) {
      Real t3 = 0.0;
      for (int b=0; b<3; ++b) {
        for (int c=0; c<3; ++c) {
          t3 += 0.5*alp*suu[b][c]*dg[a][b][c];
        }
      }
      const Real t2 = dE*dalp[a];
      cn(m,1+a,k,j,i) = sg*tm(m,Tmunu::I_Tmunu_Sx+a,k,j,i);
      cn(m,5+a,k,j,i) = -div[1+a] - t2 + t3;
      den += SQR(div[1+a]) + SQR(t2) + SQR(t3);
    }
    cn(m,9,k,j,i) = den;
  });

  if (cons_valid >= 2 && write && dt > 0.0 && cons_dt_prev > 0.0) {
    auto co = cons_old;
    auto c2 = cons_d2;
    const Real h0 = cons_dt_prev, h1 = dt;
    const Real w1 = h0/(h1*(h0 + h1)), w0 = h1/(h0*(h0 + h1));
    const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
    const int ncell = nmb*n3*n2*n1;
    Real ser = 0.0, mer = 0.0, spr = 0.0, mpr = 0.0, sea = 0.0, spa = 0.0;
    Kokkos::parallel_reduce("nrpic_consred", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
    KOKKOS_LAMBDA(const int idx, Real &lser, Real &lmer, Real &lspr, Real &lmpr,
                  Real &lsea, Real &lspa) {
      int m = idx/(n3*n2*n1);
      int rem = idx - m*(n3*n2*n1);
      int k = rem/(n2*n1);
      rem -= k*(n2*n1);
      int j = rem/n1;
      int i = rem - j*n1;
      k += ks; j += js; i += is;
      // time derivative at the middle step from three steps of unequal length
      const Real de = w1*(cn(m,0,k,j,i) - co(m,0,k,j,i)) + w0*(co(m,0,k,j,i) - c2(m,0,k,j,i));
      const Real ce = de - co(m,4,k,j,i);
      const Real er = fabs(ce)/sqrt(fmax(SQR(de) + co(m,8,k,j,i), 1.0e-300));
      Real cp2 = 0.0, dp2 = 0.0;
      for (int a=0; a<3; ++a) {
        const Real dp = w1*(cn(m,1+a,k,j,i) - co(m,1+a,k,j,i))
                        + w0*(co(m,1+a,k,j,i) - c2(m,1+a,k,j,i));
        cp2 += SQR(dp - co(m,5+a,k,j,i));
        dp2 += SQR(dp);
      }
      const Real pr = sqrt(cp2)/sqrt(fmax(dp2 + co(m,9,k,j,i), 1.0e-300));
      const Real dd = fmax(fabs(co(m,0,k,j,i)), 1.0e-300);
      lser += er; lmer = fmax(lmer, er);
      lspr += pr; lmpr = fmax(lmpr, pr);
      lsea += fabs(ce)/dd; lspa += sqrt(cp2)/dd;
    }, Kokkos::Sum<Real>(ser), Kokkos::Max<Real>(mer), Kokkos::Sum<Real>(spr),
       Kokkos::Max<Real>(mpr), Kokkos::Sum<Real>(sea), Kokkos::Sum<Real>(spa));
    Real nc = static_cast<Real>(ncell);
    nrpic::MpiSum({&ser, &spr, &sea, &spa, &nc});                    // several ranks
    nrpic::MpiMax({&mer, &mpr});
    if (NrpicFileWriter(nr_multirank)) {
    std::string fname = nr_basename + ".cons.hst";
    std::FILE *fp = std::fopen(fname.c_str(), "a");
    if (fp == nullptr) NrpicFatal("cannot open " + fname);
    std::fprintf(fp, "%.15e %.6e %.6e %.6e %.6e %.6e %.6e\n", time - dt, ser/nc, mer,
                 spr/nc, mpr, sea/nc, spa/nc);
    std::fclose(fp);
    }
  }
  if (header && NrpicFileWriter(nr_multirank)) {
    std::string fname = nr_basename + ".cons.hst";
    std::FILE *fp = std::fopen(fname.c_str(), "w");
    if (fp == nullptr) NrpicFatal("cannot open " + fname);
    std::fprintf(fp, "# NRPIC conservation of the deposited matter\n");
    std::fprintf(fp, "# [1]=time [2]=CEr_mean [3]=CEr_max [4]=CPr_mean [5]=CPr_max "
                 "[6]=|CE|/D_mean [7]=|CP|/D_mean\n");
    std::fclose(fp);
  }

  // keep this step and the one before it
  {
    auto co = cons_old;
    auto c2 = cons_d2;
    par_for("nrpic_cons_shift", DevExeSpace(), 0, nmb1, 0, 3, ks, ke, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      c2(m,n,k,j,i) = co(m,n,k,j,i);
    });
  }
  std::swap(cons_old, cons_new);
  cons_dt_prev = dt;
  if (cons_valid < 2) { ++cons_valid; }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicConsWriteRestart
//! \brief the part of the conservation diagnostic that a continued run cannot rebuild,
//! appended to the particle restart file only when the record is due at the next cycle
//! (files of other runs and of other cycles keep their format; one rank):
//!   8 bytes "NRPCNS01", 4 int64 (MeshBlocks, nx3, nx2, nx1), 1 double (the step before
//!   the dump), 4 x MeshBlocks x nx3 x nx2 x nx1 doubles (the densities D, D_a of the
//!   cycle before the dump on the active cells, MeshBlock by MeshBlock)

void Particles::NrpicConsWriteRestart(std::FILE *fp) {
  Mesh *pm = pmy_pack->pmesh;
  if (nropt.cons_dcycle <= 0 || nr_multirank || cons_valid < 2) return;
  if ((pm->ncycle + 1) % nropt.cons_dcycle != 0) return;
  if (cons_d2.extent(0) == 0) return;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  auto c2 = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), cons_d2);
  std::vector<double> buf(4*static_cast<size_t>(nmb)*n3*n2*n1);
  size_t q = 0;
  for (int m=0; m<nmb; ++m) {
    for (int n=0; n<4; ++n) {
      for (int k=0; k<n3; ++k) {
        for (int j=0; j<n2; ++j) {
          for (int i=0; i<n1; ++i) { buf[q++] = c2(m,n,ks+k,js+j,is+i); }
        }
      }
    }
  }
  const char magic[9] = "NRPCNS01";
  const std::int64_t dims[4] = {nmb, n3, n2, n1};
  const double dtp = cons_dt_prev;
  std::fwrite(magic, 1, 8, fp);
  std::fwrite(dims, sizeof(std::int64_t), 4, fp);
  std::fwrite(&dtp, sizeof(double), 1, fp);
  std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicConsReadRestart
//! \brief reads the block written by NrpicConsWriteRestart if the file has one (fp
//! stands behind the accretion block); the data are applied by NrpicConsStartRestart

void Particles::NrpicConsReadRestart(std::FILE *fp) {
  cons_restart.clear();
  char magic[9] = {0};
  if (std::fread(magic, 1, 8, fp) != 8 || std::strncmp(magic, "NRPCNS01", 8) != 0) {
    return;      // a dump without the block: the record resumes as the state allows
  }
  double dtp = 0.0;
  if (std::fread(cons_restart_dims, sizeof(std::int64_t), 4, fp) != 4 ||
      std::fread(&dtp, sizeof(double), 1, fp) != 1) {
    NrpicFatal("the conservation block of the particle restart file is truncated");
  }
  size_t nt = 4;
  for (int d=0; d<4; ++d) { nt *= static_cast<size_t>(cons_restart_dims[d]); }
  cons_restart.resize(nt);
  if (std::fread(cons_restart.data(), sizeof(double), nt, fp) != nt) {
    NrpicFatal("the conservation block of the particle restart file is truncated");
  }
  cons_restart_dt = dtp;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicConsStartRestart
//! \brief conservation diagnostic at the start of a continued run.  The ten fields of
//! the state of the restart are evaluated as a new run evaluates those of its first
//! time (this serves the record due two cycles later); the densities of the cycle
//! before, which the record of the next cycle needs, come from the restart file.

void Particles::NrpicConsStartRestart() {
  if (nropt.cons_dcycle <= 0) return;
  Mesh *pm = pmy_pack->pmesh;
  NrpicWriteConservation(pm->time, 0.0, false, false);
  if (cons_restart.empty() || cons_d2.extent(0) == 0 || cons_valid < 1) return;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  if (nr_multirank || cons_restart_dims[0] != nmb || cons_restart_dims[1] != n3 ||
      cons_restart_dims[2] != n2 || cons_restart_dims[3] != n1) {
    if (global_variable::my_rank == 0) {
      std::cout << "NRPIC: the conservation block of the restart file does not fit this "
                << "mesh; the record resumes two cycles after the restart" << std::endl;
    }
    cons_restart.clear();
    return;
  }
  auto c2 = Kokkos::create_mirror_view(Kokkos::HostSpace(), cons_d2);
  Kokkos::deep_copy(c2, cons_d2);
  size_t q = 0;
  for (int m=0; m<nmb; ++m) {
    for (int n=0; n<4; ++n) {
      for (int k=0; k<n3; ++k) {
        for (int j=0; j<n2; ++j) {
          for (int i=0; i<n1; ++i) { c2(m,n,ks+k,js+j,is+i) = cons_restart[q++]; }
        }
      }
    }
  }
  Kokkos::deep_copy(cons_d2, c2);
  cons_dt_prev = cons_restart_dt;
  cons_valid = 2;
  cons_restart.clear();
  cons_restart.shrink_to_fit();
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteTrajectories
//! \brief appends the state of the tracked particles (tag < traj_ntrack) to
//! <basename>.traj.bin as records of 8 doubles: time, tag, x^i, u_i

void Particles::NrpicWriteTrajectories(Real time, bool truncate) {
  std::string fname = nr_basename + ".traj.bin";
  const bool writer = NrpicFileWriter(nr_multirank);     // several ranks: rank 0
  std::FILE *fp = writer ? std::fopen(fname.c_str(), truncate ? "wb" : "ab") : nullptr;
  if (writer && fp == nullptr) NrpicFatal("cannot open " + fname);
  const int np = nprtcl_thispack;
  const bool mesh_metric = (nropt.metric == NrpicMetric::mesh);
  // With a mesh metric the fields reconstructed at each tracked particle are written to
  // <basename>.trajmet.bin as records of 17 doubles: time, tag, alpha, beta^i, gamma_ij
  // (xx, xy, xz, yy, yz, zz), the proper time of the particle (affine parameter of a
  // null particle), and the deposited E and S_i interpolated to it with the
  // cloud-in-cell weights, in the same order as the records of the trajectory file.
  std::FILE *fpm = nullptr;
  if (mesh_metric && writer) {
    std::string fmet = nr_basename + ".trajmet.bin";
    fpm = std::fopen(fmet.c_str(), truncate ? "wb" : "ab");
    if (fpm == nullptr) NrpicFatal("cannot open " + fmet);
  }
  std::vector<double> buf, mbuf;
  if (np > 0) {
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
    auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_idata);
    HostArray2D<Real> mh;
    if (mesh_metric) {
      auto &indcs = pmy_pack->pmesh->mb_indcs;
      auto pr = prtcl_rdata;
      auto pi = prtcl_idata;
      auto sz = pmy_pack->pmb->mb_size.d_view;
      const int gids = pmy_pack->gids;
      const int ntrack = nropt.traj_ntrack;
      nrpic::MeshMetric proto;
      proto.bspline = nropt.interp_bspline;
      proto.m1 = nropt.interp_bspline ? met1s : met1;
      proto.m0 = proto.m1;
      proto.is_static = true;
      proto.ist[0] = indcs.is; proto.ist[1] = indcs.js; proto.ist[2] = indcs.ks;
      proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
      proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
      proto.ncell[2] = indcs.nx3 + 2*indcs.ng;
      // (one more row than is written: the sum of the weights, for several ranks)
      DvceArray2D<Real> pmet("pmet", NRM_NVAR + 6, np);
      const bool mrank = nr_multirank;
      const int nmb = pmy_pack->nmb_thispack;
      const int is = indcs.is, js = indcs.js, ks = indcs.ks;
      const int ie = indcs.ie, je = indcs.je, ke = indcs.ke;
      Mesh *pm = pmy_pack->pmesh;
      const Real gmin[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min,
                            pm->mesh_size.x3min};
      const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
      const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
      const bool per[3] = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};
      const bool has_tm = nropt.deposit;
      DvceArray5D<Real> tm;
      if (has_tm) { tm = pmy_pack->ptmunu->u_tmunu; }
      par_for("nrpic_trajmet", DevExeSpace(), 0, np-1, KOKKOS_LAMBDA(const int p) {
        if (pi(PTAG,p) >= ntrack) return;
        const int m = pi(PGID,p) - gids;
        nrpic::MeshMetric met = proto;
        met.m = m;
        met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
        met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2;
        met.idx[2] = 1.0/sz(m).dx3;
        const Real x[3] = {pr(IPX,p), pr(IPY,p), pr(IPZ,p)};
        nrpic::AdmPoint ap;
        met(1, x, ap);
        pmet(NRM_ALP,p) = ap.alp;
        pmet(NRM_BX,p) = ap.beta[0]; pmet(NRM_BY,p) = ap.beta[1];
        pmet(NRM_BZ,p) = ap.beta[2];
        pmet(NRM_GXX,p) = ap.g[0][0]; pmet(NRM_GXY,p) = ap.g[0][1];
        pmet(NRM_GXZ,p) = ap.g[0][2]; pmet(NRM_GYY,p) = ap.g[1][1];
        pmet(NRM_GYZ,p) = ap.g[1][2]; pmet(NRM_GZZ,p) = ap.g[2][2];
        pmet(NRM_NVAR,p) = pr(IPTAU,p);
        // deposited E and S_i at the particle (cloud-in-cell gather on its level)
        Real se = 0.0, sx = 0.0, sy = 0.0, sz3 = 0.0, sw = 0.0;
        if (has_tm) {
          const Real h[3] = {sz(m).dx1, sz(m).dx2, sz(m).dx3};
          Real xb[3], s[3];
          for (int d=0; d<3; ++d) {
            Real xi = (x[d] - gmin[d])/h[d] - 0.5;
            Real fl = floor(xi);
            s[d] = xi - fl;
            xb[d] = gmin[d] + (fl + 0.5)*h[d];
          }
          for (int c=0; c<8; ++c) {
            const Real xf = nrpic::WrapCoord(xb[0] + ((c & 1) ? h[0] : 0.0),
                                             dmin[0], dlen[0], per[0]);
            const Real yf = nrpic::WrapCoord(xb[1] + ((c & 2) ? h[1] : 0.0),
                                             dmin[1], dlen[1], per[1]);
            const Real zf = nrpic::WrapCoord(xb[2] + ((c & 4) ? h[2] : 0.0),
                                             dmin[2], dlen[2], per[2]);
            const Real w = ((c & 1) ? s[0] : 1.0 - s[0])*((c & 2) ? s[1] : 1.0 - s[1])
                          *((c & 4) ? s[2] : 1.0 - s[2]);
            const int mb = nrpic::FindBlock(sz, nmb, m, xf, yf, zf);
            if (mb < 0) continue;
            int i = is + static_cast<int>(floor((xf - sz(mb).x1min)/sz(mb).dx1));
            int j = js + static_cast<int>(floor((yf - sz(mb).x2min)/sz(mb).dx2));
            int k = ks + static_cast<int>(floor((zf - sz(mb).x3min)/sz(mb).dx3));
            i = (i < is) ? is : ((i > ie) ? ie : i);
            j = (j < js) ? js : ((j > je) ? je : j);
            k = (k < ks) ? ks : ((k > ke) ? ke : k);
            se += w*tm(mb,Tmunu::I_Tmunu_E,k,j,i);
            sx += w*tm(mb,Tmunu::I_Tmunu_Sx,k,j,i);
            sy += w*tm(mb,Tmunu::I_Tmunu_Sy,k,j,i);
            sz3 += w*tm(mb,Tmunu::I_Tmunu_Sz,k,j,i);
            sw += w;
          }
        }
        // several ranks: the sums stay as they are until the cells that other ranks
        // hold have been added (NrpicMpiTrajSources)
        const Real isw = mrank ? 1.0 : ((sw > 0.0) ? 1.0/sw : 0.0);
        pmet(NRM_NVAR+1,p) = se*isw;
        pmet(NRM_NVAR+2,p) = sx*isw;
        pmet(NRM_NVAR+3,p) = sy*isw;
        pmet(NRM_NVAR+4,p) = sz3*isw;
        pmet(NRM_NVAR+5,p) = sw;
      });
      if (mrank && has_tm) { NrpicMpiTrajSources(pmet); }
      mh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), pmet);
    }
    buf.reserve(8*static_cast<size_t>(std::min(np, nropt.traj_ntrack)));
    for (int p=0; p<np; ++p) {
      if (ih(PTAG,p) < nropt.traj_ntrack) {
        buf.push_back(time);
        buf.push_back(static_cast<double>(ih(PTAG,p)));
        buf.push_back(rh(IPX,p)); buf.push_back(rh(IPY,p)); buf.push_back(rh(IPZ,p));
        buf.push_back(rh(IPVX,p)); buf.push_back(rh(IPVY,p)); buf.push_back(rh(IPVZ,p));
        if (mesh_metric) {
          mbuf.push_back(time);
          mbuf.push_back(static_cast<double>(ih(PTAG,p)));
          for (int n=0; n<NRM_NVAR+5; ++n) { mbuf.push_back(mh(n,p)); }
        }
      }
    }
  }
  if (np == 0 && nr_multirank && mesh_metric && nropt.deposit) {
    DvceArray2D<Real> none;       // this rank only answers the requests of the others
    NrpicMpiTrajSources(none);
  }
  // several ranks: the records of all ranks on rank 0, in the order of the tags
  NrpicMpiGatherRecords(buf, 8);
  NrpicMpiGatherRecords(mbuf, NRM_NVAR + 7);
  if (fp != nullptr && !buf.empty()) {
    std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
  }
  if (fpm != nullptr && !mbuf.empty()) {
    std::fwrite(mbuf.data(), sizeof(double), mbuf.size(), fpm);
  }
  if (fp != nullptr) std::fclose(fp);
  if (fpm != nullptr) std::fclose(fpm);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteSnapshot
//! \brief writes all particles to <basename>.part.NNNNN.bin:
//!   8 bytes "NRPSNAP1", double time, int64 N, int64 ncycle,
//!   N records of 7 doubles (x^i, u_i, m), N int32 tags, N int32 species, N doubles
//!   (proper time of each particle; affine parameter of a null particle)

void Particles::NrpicWriteSnapshot(Real time) {
  // several ranks: rank 0 writes, holding all particles in tag order meanwhile
  if (!NrpicMpiGatherBegin()) { snap_number++; return; }
  char number[16];
  std::snprintf(number, sizeof(number), ".part.%05d.bin", snap_number);
  std::string fname = nr_basename + number;
  std::FILE *fp = std::fopen(fname.c_str(), "wb");
  if (fp == nullptr) NrpicFatal("cannot open " + fname);
  const int np = nprtcl_thispack;
  const char magic[9] = "NRPSNAP1";
  double t = time;
  std::int64_t n64 = np, nc64 = pmy_pack->pmesh->ncycle;
  std::fwrite(magic, 1, 8, fp);
  std::fwrite(&t, sizeof(double), 1, fp);
  std::fwrite(&n64, sizeof(std::int64_t), 1, fp);
  std::fwrite(&nc64, sizeof(std::int64_t), 1, fp);
  if (np > 0) {
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
    auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_idata);
    std::vector<double> buf(7*static_cast<size_t>(np));
    std::vector<std::int32_t> tag(np), sp(np);
    for (int p=0; p<np; ++p) {
      buf[7*p+0] = rh(IPX,p);  buf[7*p+1] = rh(IPY,p);  buf[7*p+2] = rh(IPZ,p);
      buf[7*p+3] = rh(IPVX,p); buf[7*p+4] = rh(IPVY,p); buf[7*p+5] = rh(IPVZ,p);
      buf[7*p+6] = rh(IPM,p);
      tag[p] = ih(PTAG,p);
      sp[p] = ih(PSP,p);
    }
    std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
    std::fwrite(tag.data(), sizeof(std::int32_t), tag.size(), fp);
    std::fwrite(sp.data(), sizeof(std::int32_t), sp.size(), fp);
    std::vector<double> tau(np);
    for (int p=0; p<np; ++p) { tau[p] = rh(IPTAU,p); }
    std::fwrite(tau.data(), sizeof(double), tau.size(), fp);
  }
  // with <particles> peri_count: N int32, the pericentre passages of each particle
  NrpicAccWriteSnapshot(fp);
  std::fclose(fp);
  NrpicMpiGatherEnd();
  snap_number++;
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicLoadParticleFile
//! \brief reads a particle file (docs/FORMATS.md):
//!   8 bytes "NRPIC001", int64 N, N records of 7 doubles (x^i, u_i, m), N int32 species
//! Tags are the positions of the particles in the file.

void Particles::NrpicLoadParticleFile(const std::string &fname) {
  std::FILE *fp = std::fopen(fname.c_str(), "rb");
  if (fp == nullptr) NrpicFatal("cannot open particle file " + fname);
  char magic[9] = {0};
  std::int64_t n64 = 0;
  if (std::fread(magic, 1, 8, fp) != 8 || std::strncmp(magic, "NRPIC001", 8) != 0) {
    NrpicFatal("bad magic in particle file " + fname);
  }
  if (std::fread(&n64, sizeof(std::int64_t), 1, fp) != 1 || n64 < 0) {
    NrpicFatal("bad particle count in " + fname);
  }
  const int np = static_cast<int>(n64);
  std::vector<double> buf(7*static_cast<size_t>(np));
  std::vector<std::int32_t> sp(np);
  if (std::fread(buf.data(), sizeof(double), buf.size(), fp) != buf.size() ||
      std::fread(sp.data(), sizeof(std::int32_t), sp.size(), fp) != sp.size()) {
    NrpicFatal("particle file " + fname + " is truncated");
  }
  std::fclose(fp);

  SetNumberOfParticles(np);
  HostArray2D<Real> rh("rh", nrdata, np);
  HostArray2D<int>  ih("ih", nidata, np);
  const int gids = pmy_pack->gids;
  for (int p=0; p<np; ++p) {
    rh(IPX,p) = buf[7*p+0];  rh(IPY,p) = buf[7*p+1];  rh(IPZ,p) = buf[7*p+2];
    rh(IPVX,p) = buf[7*p+3]; rh(IPVY,p) = buf[7*p+4]; rh(IPVZ,p) = buf[7*p+5];
    rh(IPM,p) = buf[7*p+6];
    ih(PGID,p) = gids;
    ih(PTAG,p) = p;
    ih(PSP,p) = sp[p];
    ih(PPERI,p) = 0;
  }
  Kokkos::deep_copy(prtcl_rdata, rh);
  Kokkos::deep_copy(prtcl_idata, ih);
  if (global_variable::my_rank == 0) {
    std::cout << "NRPIC: read " << np << " particles from " << fname << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicCreateParticles
//! \brief creates the particles of a new run, either from <particles> particle_file or
//! from the inline list <particles> nparticles, pN_x1, pN_x2, pN_x3, pN_u1, pN_u2,
//! pN_u3, pN_m (N = 0 ... nparticles-1), given in the coordinates of the run

void Particles::NrpicCreateParticles() {
  // several ranks: rank 0 reads; the first ownership pass distributes the particles
  if (nr_multirank && global_variable::my_rank != 0) return;
  if (!nr_particle_file.empty()) {
    NrpicLoadParticleFile(nr_particle_file);
    return;
  }
  const int np = static_cast<int>(nr_inline.size()/7);
  if (np == 0) return;
  SetNumberOfParticles(np);
  HostArray2D<Real> rh("rh", nrdata, np);
  HostArray2D<int>  ih("ih", nidata, np);
  const int gids = pmy_pack->gids;
  for (int p=0; p<np; ++p) {
    rh(IPX,p) = nr_inline[7*p+0];  rh(IPY,p) = nr_inline[7*p+1];
    rh(IPZ,p) = nr_inline[7*p+2];
    rh(IPVX,p) = nr_inline[7*p+3]; rh(IPVY,p) = nr_inline[7*p+4];
    rh(IPVZ,p) = nr_inline[7*p+5];
    rh(IPM,p) = nr_inline[7*p+6];
    ih(PGID,p) = gids;
    ih(PTAG,p) = p;
    ih(PSP,p) = 0;
    ih(PPERI,p) = 0;
  }
  Kokkos::deep_copy(prtcl_rdata, rh);
  Kokkos::deep_copy(prtcl_idata, ih);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicWriteRestart
//! \brief writes the particle restart file that accompanies a mesh restart file:
//!   8 bytes "NRPRST05" (02 to 04 are still read), int64 N, 7 doubles (tau_probe, alpha_probe, e_probe,
//!   mass_excised, mass_escaped, snap_next_time, curv_next_time), 4 int64 (n_excised,
//!   n_escaped, snap_number, curv_number), N records of 7 doubles, N records of 3 int32
//!   (gid, tag, species)

void Particles::NrpicWriteRestart(const std::string &fname) {
  // several ranks: rank 0 writes, holding all particles in tag order meanwhile; the
  // others send it their part of the source densities of the coming step
  if (!NrpicMpiGatherBegin()) { NrpicMpiWriteStepSources(nullptr); return; }
  std::FILE *fp = std::fopen(fname.c_str(), "wb");
  if (fp == nullptr) NrpicFatal("cannot open " + fname);
  const int np = nprtcl_thispack;
  const char magic[9] = "NRPRST05";
  std::int64_t n64 = np;
  double dstate[7] = {tau_probe, alpha_probe, e_probe, mass_excised, mass_escaped,
                      snap_next_time, curv_next_time};
  std::int64_t istate[4] = {n_excised, n_escaped, snap_number, curv_number};
  std::fwrite(magic, 1, 8, fp);
  std::fwrite(&n64, sizeof(std::int64_t), 1, fp);
  std::fwrite(dstate, sizeof(double), 7, fp);
  std::fwrite(istate, sizeof(std::int64_t), 4, fp);
  if (np > 0) {
    auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
    auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_idata);
    std::vector<double> buf(7*static_cast<size_t>(np));
    std::vector<std::int32_t> ibuf(3*static_cast<size_t>(np));
    for (int p=0; p<np; ++p) {
      buf[7*p+0] = rh(IPX,p);  buf[7*p+1] = rh(IPY,p);  buf[7*p+2] = rh(IPZ,p);
      buf[7*p+3] = rh(IPVX,p); buf[7*p+4] = rh(IPVY,p); buf[7*p+5] = rh(IPVZ,p);
      buf[7*p+6] = rh(IPM,p);
      ibuf[3*p+0] = ih(PGID,p);
      ibuf[3*p+1] = ih(PTAG,p);
      ibuf[3*p+2] = ih(PSP,p);
    }
    std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
    std::fwrite(ibuf.data(), sizeof(std::int32_t), ibuf.size(), fp);
    // version 03: proper time of each particle
    std::vector<double> tau(np);
    for (int p=0; p<np; ++p) { tau[p] = rh(IPTAU,p); }
    std::fwrite(tau.data(), sizeof(double), tau.size(), fp);
  }
  // version 03: state of the additional probes
  double pstate[24];
  for (int n=0; n<8; ++n) {
    pstate[3*n] = tau_probes[n]; pstate[3*n+1] = alpha_probes[n];
    pstate[3*n+2] = e_probes[n];
  }
  std::fwrite(pstate, sizeof(double), 24, fp);
  // version 04: lapse history of the probes (third-order proper time), and the source
  // densities handed to the spacetime solver for the coming step (extrapolated from the
  // last two deposits; they cannot be rebuilt from the particles at one time)
  std::fwrite(alpha_probe_old, sizeof(double), 9, fp);
  // version 05: the previous step (the step may vary, see dt_expansion)
  const double dtold = dt_probe_old;
  std::fwrite(&dtold, sizeof(double), 1, fp);
  std::int64_t has_ts = 0;
  if (nropt.deposit && nropt.source_density && nropt.source_extrap &&
      pmy_pack->ptmunu != nullptr && pmy_pack->ptmunu->step_density && tm_prev_valid) {
    has_ts = 1;
  }
  std::fwrite(&has_ts, sizeof(std::int64_t), 1, fp);
  if (has_ts == 1 && nr_multirank) {
    NrpicMpiWriteStepSources(fp);         // several ranks: all MeshBlocks of the mesh
  } else if (has_ts == 1) {
    auto tsh = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(),
                                                   pmy_pack->ptmunu->u_tmunu_step);
    std::int64_t dims[5];
    for (int d=0; d<5; ++d) { dims[d] = static_cast<std::int64_t>(tsh.extent(d)); }
    std::fwrite(dims, sizeof(std::int64_t), 5, fp);
    std::fwrite(tsh.data(), sizeof(double), tsh.size(), fp);
  }
  // accretion diagnostics: a block of their own, only when one of them is on
  NrpicAccWriteRestart(fp);
  // conservation diagnostic: a block of its own, only when a record is due next cycle
  NrpicConsWriteRestart(fp);
  // deposit state: a block of its own, only with deposit_adaptive or removed particles
  // without a finite Lorentz factor (nrpic_depstate.cpp)
  NrpicDepStateWriteRestart(fp);
  std::fclose(fp);
  NrpicMpiGatherEnd();
  if (nropt.newton) { NrpicNewtonWriteRestart(fname + ".nwt"); }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicReadRestart
//! \brief reads the particle restart file written by NrpicWriteRestart

void Particles::NrpicReadRestart(const std::string &fname) {
  // several ranks: rank 0 reads and shares the state (end of this function)
  if (nr_multirank && global_variable::my_rank != 0) { NrpicMpiShareRestart(); return; }
  std::FILE *fp = std::fopen(fname.c_str(), "rb");
  if (fp == nullptr) NrpicFatal("cannot open particle restart file " + fname);
  char magic[9] = {0};
  std::int64_t n64 = 0;
  double dstate[7];
  std::int64_t istate[4];
  if (std::fread(magic, 1, 8, fp) != 8 || (std::strncmp(magic, "NRPRST02", 8) != 0 &&
                                           std::strncmp(magic, "NRPRST03", 8) != 0 &&
                                           std::strncmp(magic, "NRPRST04", 8) != 0 &&
                                           std::strncmp(magic, "NRPRST05", 8) != 0)) {
    NrpicFatal("bad magic in particle restart file " + fname);
  }
  const bool v5 = (std::strncmp(magic, "NRPRST05", 8) == 0);
  const bool v4 = v5 || (std::strncmp(magic, "NRPRST04", 8) == 0);
  const bool v3 = v4 || (std::strncmp(magic, "NRPRST03", 8) == 0);
  if (std::fread(&n64, sizeof(std::int64_t), 1, fp) != 1 ||
      std::fread(dstate, sizeof(double), 7, fp) != 7 ||
      std::fread(istate, sizeof(std::int64_t), 4, fp) != 4) {
    NrpicFatal("bad header in particle restart file " + fname);
  }
  const int np = static_cast<int>(n64);
  std::vector<double> buf(7*static_cast<size_t>(np));
  std::vector<std::int32_t> ibuf(3*static_cast<size_t>(np));
  if (std::fread(buf.data(), sizeof(double), buf.size(), fp) != buf.size() ||
      std::fread(ibuf.data(), sizeof(std::int32_t), ibuf.size(), fp) != ibuf.size()) {
    NrpicFatal("particle restart file " + fname + " is truncated");
  }
  std::vector<double> tau(np, 0.0);
  if (v3) {
    double pstate[24];
    if (std::fread(tau.data(), sizeof(double), tau.size(), fp) != tau.size() ||
        std::fread(pstate, sizeof(double), 24, fp) != 24) {
      NrpicFatal("particle restart file " + fname + " is truncated");
    }
    for (int n=0; n<8; ++n) {
      tau_probes[n] = pstate[3*n]; alpha_probes[n] = pstate[3*n+1];
      e_probes[n] = pstate[3*n+2];
    }
  }
  ts_restart.clear();
  if (v4) {
    std::int64_t has_ts = 0;
    double dtold = -1.0;
    if (std::fread(alpha_probe_old, sizeof(double), 9, fp) != 9 ||
        (v5 && std::fread(&dtold, sizeof(double), 1, fp) != 1) ||
        std::fread(&has_ts, sizeof(std::int64_t), 1, fp) != 1) {
      NrpicFatal("particle restart file " + fname + " is truncated");
    }
    dt_probe_old = dtold;
    if (has_ts == 1) {
      if (std::fread(ts_restart_dims, sizeof(std::int64_t), 5, fp) != 5) {
        NrpicFatal("particle restart file " + fname + " is truncated");
      }
      size_t nt = 1;
      for (int d=0; d<5; ++d) { nt *= static_cast<size_t>(ts_restart_dims[d]); }
      ts_restart.resize(nt);
      if (std::fread(ts_restart.data(), sizeof(double), nt, fp) != nt) {
        NrpicFatal("particle restart file " + fname + " is truncated");
      }
    }
  }

  tau_probe = dstate[0]; alpha_probe = dstate[1]; e_probe = dstate[2];
  mass_excised = dstate[3]; mass_escaped = dstate[4]; snap_next_time = dstate[5];
  curv_next_time = dstate[6];
  n_excised = static_cast<int>(istate[0]);
  n_escaped = static_cast<int>(istate[1]);
  snap_number = static_cast<int>(istate[2]);
  curv_number = static_cast<int>(istate[3]);

  SetNumberOfParticles(np);
  HostArray2D<Real> rh("rh", nrdata, np);
  HostArray2D<int>  ih("ih", nidata, np);
  for (int p=0; p<np; ++p) {
    rh(IPX,p) = buf[7*p+0];  rh(IPY,p) = buf[7*p+1];  rh(IPZ,p) = buf[7*p+2];
    rh(IPVX,p) = buf[7*p+3]; rh(IPVY,p) = buf[7*p+4]; rh(IPVZ,p) = buf[7*p+5];
    rh(IPM,p) = buf[7*p+6];
    rh(IPTAU,p) = tau[p];
    ih(PGID,p) = ibuf[3*p+0];
    ih(PTAG,p) = ibuf[3*p+1];
    ih(PSP,p) = ibuf[3*p+2];
    ih(PPERI,p) = 0;
  }
  // accretion diagnostics: their block follows if the dump was written with them
  const long pos_acc = std::ftell(fp);
  NrpicAccReadRestart(fp, np, ih);
  // conservation diagnostic: its block follows (the reader above has taken eight bytes
  // of it if the dump has no accretion block)
  if (!acc_restart_read) { std::fseek(fp, pos_acc, SEEK_SET); }
  const long pos_cons = std::ftell(fp);
  NrpicConsReadRestart(fp);
  // deposit state: its block follows (the reader above has taken eight bytes of it if
  // the dump has no conservation block)
  if (cons_restart.empty()) { std::fseek(fp, pos_cons, SEEK_SET); }
  NrpicDepStateReadRestart(fp);
  std::fclose(fp);
  Kokkos::deep_copy(prtcl_rdata, rh);
  Kokkos::deep_copy(prtcl_idata, ih);
  if (global_variable::my_rank == 0) {
    std::cout << "NRPIC: restarted " << np << " particles from " << fname << std::endl;
  }
  if (nr_multirank) { NrpicMpiShareRestart(); }      // several ranks
  if (nropt.newton) { NrpicNewtonReadRestart(fname + ".nwt"); }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicReportMassless
//! \brief prints how many particles carry no rest mass and how they are pushed, so that
//! a tracer is never silently moved as a photon (or the reverse)

void Particles::NrpicReportMassless() {
  const int np = nprtcl_thispack;
  if (np == 0 || global_variable::my_rank != 0) return;
  auto pr = prtcl_rdata;
  int nzero = 0, nneg = 0;
  Kokkos::parallel_reduce("nrpic_massless", Kokkos::RangePolicy<DevExeSpace>(0, np),
  KOKKOS_LAMBDA(const int p, int &lz, int &ln) {
    if (pr(IPM,p) == 0.0) { lz += 1; }
    if (pr(IPM,p) < 0.0) { ln += 1; }
  }, Kokkos::Sum<int>(nzero), Kokkos::Sum<int>(nneg));
  if (nzero > 0) {
    const bool null_mesh = nropt.zero_mass_null && nropt.metric == NrpicMetric::mesh &&
                           pusher == ParticlesPusher::nrpic_midpoint;
    std::cout << "NRPIC: " << nzero << " particle(s) with m = 0 are pushed as "
              << (null_mesh ? "null particles" : "tracers on timelike geodesics")
              << " (<particles> zero_mass = " << (nropt.zero_mass_null ? "null" : "tracer")
              << ")" << std::endl;
  }
  if (nneg > 0) {
    std::cout << "NRPIC: " << nneg << " particle(s) with m < 0 are light rays, emitted "
              << "at t = -m" << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicStartup
//! \brief called once from Driver::Initialize: builds the mesh state of the module and,
//! for a new run, writes the initial diagnostics

void Particles::NrpicStartup(bool res_flag) {
  Mesh *pm = pmy_pack->pmesh;
  if (!res_flag) {
    NrpicCreateParticles();
    NrpicSolveInitialData();    // <particles> id_solve (nrpic_idsolve.cpp)
    NrpicAccStartRecord();
  }
  NrpicInitializeSources();
  NrpicReportMassless();
  if (res_flag) {
    // field dumps of earlier times were written before the restart
    while (field_next < nfield_times && field_times[field_next] < pm->time + 0.5*pm->dt) {
      ++field_next;
    }
    NrpicConsStartRestart();   // conservation record: no record lost at a restart
    return;
  }
  NrpicProbe(0.0);
  if (nropt.hist_dcycle > 0) {
    NrpicWriteHistory(pm->time, pm->ncycle, true);
    if (nropt.newton) { NrpicNewtonWriteHistory(pm->time, pm->ncycle, true); }
  }
  NrpicAccWriteHistory(pm->time, pm->ncycle, true);
  if (nropt.traj_dcycle > 0 && nropt.traj_ntrack > 0) {
    NrpicWriteTrajectories(pm->time, true);
  }
  if (nropt.cstat_dcycle > 0) {
    NrpicWriteConstraintStats(pm->time, true);
  }
  if (region.dcycle > 0) {
    NrpicWriteRegion(pm->time, pm->ncycle, true);
  }
  if (nropt.line_dcycle > 0) {
    NrpicWriteLine(pm->time, true);
  }
  if (nropt.cons_dcycle > 0) {
    NrpicWriteConservation(pm->time, 0.0, true, false);
  }
  if (nfield_times > 0) {
    NrpicWriteEnergyField(pm->time, 0);
  }
  if (nropt.snap_dt > 0.0) {
    NrpicWriteSnapshot(pm->time);
    snap_next_time = pm->time + nropt.snap_dt;
  }
  if (nropt.curv_dt > 0.0) {
    NrpicWriteCurvature(pm->time);
    curv_next_time = pm->time + nropt.curv_dt;
  }
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicDiagnostics
//! \brief end-of-cycle diagnostics; the state now belongs to t^{n+1} = time + dt

TaskStatus Particles::NrpicDiagnostics(Driver *pdriver, int stage) {
  Mesh *pm = pmy_pack->pmesh;
  const Real tnew = pm->time + pm->dt;
  const int ncyc = pm->ncycle + 1;
  NrpicProbe(pm->dt);
  if (nropt.hist_dcycle > 0 && (ncyc % nropt.hist_dcycle == 0)) {
    NrpicWriteHistory(tnew, ncyc, false);
    if (nropt.newton) { NrpicNewtonWriteHistory(tnew, ncyc, false); }
  }
  {
    const int dc = (acc.dcycle > 0) ? acc.dcycle : nropt.hist_dcycle;
    if (dc > 0 && (ncyc % dc == 0)) { NrpicAccWriteHistory(tnew, ncyc, false); }
  }
  if (nropt.traj_dcycle > 0 && nropt.traj_ntrack > 0 &&
      (ncyc % nropt.traj_dcycle == 0)) {
    NrpicWriteTrajectories(tnew, false);
  }
  if (nropt.cstat_dcycle > 0 && (ncyc % nropt.cstat_dcycle == 0)) {
    NrpicWriteConstraintStats(tnew, false);
  }
  if (region.dcycle > 0 && (ncyc % region.dcycle == 0)) {
    NrpicWriteRegion(tnew, ncyc, false);
  }
  if (nropt.line_dcycle > 0 && (ncyc % nropt.line_dcycle == 0)) {
    NrpicWriteLine(tnew, false);
  }
  if (nropt.cons_dcycle > 0) {
    NrpicWriteConservation(tnew, pm->dt, false, (ncyc % nropt.cons_dcycle == 0));
  }
  while (field_next < nfield_times && tnew >= field_times[field_next] - 0.5*pm->dt) {
    NrpicWriteEnergyField(tnew, field_next + 1);
    ++field_next;
  }
  if (nropt.snap_dt > 0.0 && tnew >= snap_next_time - 1.0e-10*nropt.snap_dt) {
    NrpicWriteSnapshot(tnew);
    snap_next_time += nropt.snap_dt;
  }
  if (nropt.curv_dt > 0.0 && tnew >= curv_next_time - 1.0e-10*nropt.curv_dt) {
    NrpicWriteCurvature(tnew);
    curv_next_time += nropt.curv_dt;
  }
  return TaskStatus::complete;
}

} // namespace particles
