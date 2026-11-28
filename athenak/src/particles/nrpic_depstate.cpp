//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_depstate.cpp
//! \brief State of the deposit that a continued run cannot rebuild, particles at which
//! the reconstructed metric gives no finite Lorentz factor, and the test of the
//! deposited sources by the guard (package deposit-restart, release core-v0.10).
//!
//! (1) Adaptive level cap across a restart.  With <particles> deposit_adaptive the level
//! on which a cloud is represented follows the density sqrt(gamma) E of the previous
//! deposit (e_prev), which itself was deposited with caps taken from the deposit before:
//! a recursion over the whole run.  A continued run used to start it again from a
//! deposit at the lowest allowed level, so the first deposits after a restart were not
//! those of the uninterrupted run.  The density that set the caps of the last deposit
//! before the dump is now written into the particle restart file, in a block of its own
//! behind the conservation block:
//!   8 bytes "NRPDEP01", int64 n_badmetric, double mass_badmetric, int64 has_eprev,
//!   and if has_eprev = 1: 4 int64 (MeshBlocks, nx3, nx2, nx1), MeshBlocks x nx3 x nx2 x
//!   nx1 doubles (e_prev on the active cells, MeshBlock by MeshBlock).
//! The block is written only by runs with deposit_adaptive (after a deposit that used
//! e_prev) or with n_badmetric > 0, on one rank; every other restart file keeps its
//! bytes.  A continued run that finds the block rebuilds the sources of the dump with
//! one deposit whose caps come from the stored density (NrpicDepStateApply); a file
//! without it (older releases, several ranks) is continued as before.
//!
//! (2) Particles without a finite Lorentz factor.  The deposit computes W = sqrt(1 +
//! gamma^ij u_i u_j) from the metric reconstructed at the particle.  Inside a collapse
//! that the mesh does not resolve the reconstruction can return a metric that is not
//! positive definite or not finite; W is then not a number, and E = m W and S_ij = m u_i
//! u_j / W used to be added to the mesh as they were.  Such a particle now deposits
//! nothing (NrpicDepositSources flags it with the grid ID -5) and is removed behind the
//! deposit by NrpicBadMetricRemove: it is counted with the excised particles in the
//! history, gets reason 5 in the removal record, and one line in
//! <basename>.badmetric.txt and in the log per deposit that found any.  When more than
//! <particles> badmetric_max particles (100 when absent; negative: no bound) have been
//! removed for this reason the guard stops the run with status 3: a handful of them is
//! the unresolved centre of a collapse, many are a metric that failed over a region.
//!
//! (3) The guard (nrpic_guard.cpp) also tests the deposited sources, so that a
//! non-finite source stops the run in the cycle in which it appears and names the cell.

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
#include "coordinates/adm.hpp"
#include "z4c/tmunu.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_mesh.hpp"
#include "particles/nrpic_mpi.hpp"
#include "particles/nrpic_cosmo_ext.hpp"

namespace particles {

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicDepStateInit
//! \brief options of this file, each read only if present (a parameter dump without
//! them keeps its bytes)

void Particles::NrpicDepStateInit(ParameterInput *pin) {
  if (pin->DoesParameterExist("particles", "badmetric_max")) {
    nropt.badmetric_max = pin->GetInteger("particles", "badmetric_max");
  }
  if (pin->DoesParameterExist("particles", "interp_lapse_bound")) {
    nropt.interp_lapse_bound = pin->GetBoolean("particles", "interp_lapse_bound");
  }
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicBadMetricRemove
//! \brief removes the particles that NrpicDepositSources flagged with the grid ID -5
//! (no finite Lorentz factor from the metric reconstructed at the particle).  Called
//! behind every deposit; one sum over the grid IDs when there is none.

void Particles::NrpicBadMetricRemove() {
  const int np = nprtcl_thispack;
  Mesh *pm = pmy_pack->pmesh;
  auto pr = prtcl_rdata;
  auto pi = prtcl_idata;
  int nb = 0, first = np;
  Real mb = 0.0;
  if (np > 0) {
    Kokkos::parallel_reduce("nrpic_badmetric", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, int &ln, int &lf, Real &lm) {
      if (pi(PGID,p) == -5) {
        ln += 1;
        lm += pr(IPM,p);
        lf = (p < lf) ? p : lf;
      }
    }, Kokkos::Sum<int>(nb), Kokkos::Min<int>(first), Kokkos::Sum<Real>(mb));
  }
  int nb_all = nb;
  Real mb_all = mb;
  nrpic::MpiSum({&nb_all});
  nrpic::MpiSum({&mb_all});
  if (nb_all == 0) return;

  // the first of them on this rank: where it is and what the metric gave
  Real info[12];
  for (int n=0; n<12; ++n) { info[n] = 0.0; }
  int tag = -1, level = 0;
  if (nb > 0) {
    auto &indcs = pm->mb_indcs;
    auto sz = pmy_pack->pmb->mb_size.d_view;
    auto lev = pmy_pack->pmb->mb_lev.d_view;
    const int nmb = pmy_pack->nmb_thispack;
    const int root_lev = pm->root_level;
    nrpic::MeshMetric proto;
    proto.bspline = nropt.interp_bspline;
    proto.m1 = nropt.interp_bspline ? met1s : met1;
    proto.m0 = proto.m1;
    proto.is_static = true;
    proto.ist[0] = indcs.is; proto.ist[1] = indcs.js; proto.ist[2] = indcs.ks;
    proto.ncell[0] = indcs.nx1 + 2*indcs.ng;
    proto.ncell[1] = indcs.nx2 + 2*indcs.ng;
    proto.ncell[2] = indcs.nx3 + 2*indcs.ng;
    DvceArray1D<Real> out("nrpic_badmetric_first", 12);
    const int pf = first;
    par_for("nrpic_badmetric_first", DevExeSpace(), 0, 0, KOKKOS_LAMBDA(const int) {
      const Real xp[3] = {pr(IPX,pf), pr(IPY,pf), pr(IPZ,pf)};
      const Real up[3] = {pr(IPVX,pf), pr(IPVY,pf), pr(IPVZ,pf)};
      out(0) = xp[0]; out(1) = xp[1]; out(2) = xp[2];
      out(3) = up[0]; out(4) = up[1]; out(5) = up[2];
      out(6) = pr(IPM,pf);
      out(7) = static_cast<Real>(pi(PTAG,pf));
      const int mo = nrpic::FindBlock(sz, nmb, 0, xp[0], xp[1], xp[2]);
      if (mo >= 0) {
        nrpic::MeshMetric met = proto;
        met.m = mo;
        met.xmin[0] = sz(mo).x1min; met.xmin[1] = sz(mo).x2min;
        met.xmin[2] = sz(mo).x3min;
        met.idx[0] = 1.0/sz(mo).dx1; met.idx[1] = 1.0/sz(mo).dx2;
        met.idx[2] = 1.0/sz(mo).dx3;
        nrpic::AdmPoint ap;
        met(1, xp, ap);
        Real gi[3][3];
        nrpic::Inv3Sym(ap.g, gi);
        Real usq = 0.0;
        for (int a=0; a<3; ++a) {
          for (int b=0; b<3; ++b) { usq += gi[a][b]*up[a]*up[b]; }
        }
        out(8) = 1.0 + usq;                        // what stands under the root of W
        out(9) = adm::SpatialDet(ap.g[0][0], ap.g[0][1], ap.g[0][2], ap.g[1][1],
                                 ap.g[1][2], ap.g[2][2]);
        out(10) = ap.alp;
        out(11) = static_cast<Real>(lev(mo) - root_lev);
      } else {
        out(11) = -1.0;
      }
    });
    auto oh = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), out);
    for (int n=0; n<12; ++n) { info[n] = oh(n); }
    tag = static_cast<int>(info[7]);
    level = static_cast<int>(info[11]);
  }

  n_badmetric += nb_all;
  mass_badmetric += mb_all;
  if (nropt.badmetric_max >= 0 && n_badmetric > nropt.badmetric_max) {
    badmetric_stop = true;
  }
  if (nb > 0) {
    std::printf("NRPIC: %d particle(s) without a finite Lorentz factor from the metric "
                "reconstructed at their position at time %.15e, cycle %d: not deposited, "
                "removed (reason 5); %lld so far, rest mass %.6e. First: tag %d at "
                "(%.6e, %.6e, %.6e), level %d, 1 + gamma^ij u_i u_j = %.6e, det gamma = "
                "%.6e, lapse = %.6e\n", nb, pm->time, pm->ncycle,
                static_cast<long long>(n_badmetric), mass_badmetric, tag, info[0],
                info[1], info[2], level, info[8], info[9], info[10]);
    std::fflush(stdout);
  }
  if (global_variable::my_rank == 0) {
    // one record per deposit that found any; the file exists only in runs with one
    const std::string fname = nr_basename + ".badmetric.txt";
    bool exists = false;
    if (std::FILE *ft = std::fopen(fname.c_str(), "rb")) {
      exists = true;
      std::fclose(ft);
    }
    if (std::FILE *fp = std::fopen(fname.c_str(), "a")) {
      if (!exists) {
        std::fprintf(fp, "# NRPIC particles without a finite Lorentz factor (not "
                     "deposited, removed with reason 5)\n# [1]=time [2]=ncycle "
                     "[3]=n_this_deposit [4]=n_total [5]=m_total [6]=tag_first "
                     "[7]=x [8]=y [9]=z [10]=u_x [11]=u_y [12]=u_z [13]=level "
                     "[14]=1+gamma^ij.u_i.u_j [15]=det_gamma [16]=lapse (6 to 16: the "
                     "first one on rank 0; time and cycle as the mesh holds them when "
                     "the deposit runs)\n");
      }
      std::fprintf(fp, "%.15e %d %d %lld %.15e %d %.15e %.15e %.15e %.15e %.15e %.15e %d "
                   "%.15e %.15e %.15e\n", pm->time, pm->ncycle, nb_all,
                   static_cast<long long>(n_badmetric), mass_badmetric, tag, info[0],
                   info[1], info[2], info[3], info[4], info[5], level, info[8], info[9],
                   info[10]);
      std::fclose(fp);
    }
  }
  // out of the arrays before anything indexes a MeshBlock with the grid ID
  NrpicRemoveFlagged();
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicDepStateWriteRestart
//! \brief appends the block "NRPDEP01" (head of this file) to the particle restart file

void Particles::NrpicDepStateWriteRestart(std::FILE *fp) {
  if (nr_multirank) return;
  const bool has_e = nropt.deposit && nropt.deposit_adaptive && e_prev_used &&
                     e_prev.extent(0) > 0;
  if (!has_e && n_badmetric == 0) return;
  const char magic[9] = "NRPDEP01";
  const std::int64_t nbm = n_badmetric;
  const double mbm = mass_badmetric;
  const std::int64_t he = has_e ? 1 : 0;
  std::fwrite(magic, 1, 8, fp);
  std::fwrite(&nbm, sizeof(std::int64_t), 1, fp);
  std::fwrite(&mbm, sizeof(double), 1, fp);
  std::fwrite(&he, sizeof(std::int64_t), 1, fp);
  if (!has_e) return;
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  auto eh = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), e_prev);
  std::vector<double> buf(static_cast<size_t>(nmb)*n3*n2*n1);
  size_t q = 0;
  for (int m=0; m<nmb; ++m) {
    for (int k=0; k<n3; ++k) {
      for (int j=0; j<n2; ++j) {
        for (int i=0; i<n1; ++i) { buf[q++] = eh(m,ks+k,js+j,is+i); }
      }
    }
  }
  const std::int64_t dims[4] = {nmb, n3, n2, n1};
  std::fwrite(dims, sizeof(std::int64_t), 4, fp);
  std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
}

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicDepStateReadRestart
//! \brief reads the block written by NrpicDepStateWriteRestart if the file has one (fp
//! stands behind the conservation block); the density is applied by NrpicDepStateApply

void Particles::NrpicDepStateReadRestart(std::FILE *fp) {
  eprev_restart.clear();
  char magic[9] = {0};
  if (std::fread(magic, 1, 8, fp) != 8 || std::strncmp(magic, "NRPDEP01", 8) != 0) {
    return;      // a dump without the block: the deposit starts as in older releases
  }
  std::int64_t nbm = 0, he = 0;
  double mbm = 0.0;
  if (std::fread(&nbm, sizeof(std::int64_t), 1, fp) != 1 ||
      std::fread(&mbm, sizeof(double), 1, fp) != 1 ||
      std::fread(&he, sizeof(std::int64_t), 1, fp) != 1) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "the deposit block of the particle restart file is truncated"
              << std::endl;
    std::exit(EXIT_FAILURE);
  }
  n_badmetric = nbm;
  mass_badmetric = mbm;
  if (he != 1) return;
  if (std::fread(eprev_restart_dims, sizeof(std::int64_t), 4, fp) != 4) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "the deposit block of the particle restart file is truncated"
              << std::endl;
    std::exit(EXIT_FAILURE);
  }
  size_t nt = 1;
  for (int d=0; d<4; ++d) { nt *= static_cast<size_t>(eprev_restart_dims[d]); }
  eprev_restart.resize(nt);
  if (std::fread(eprev_restart.data(), sizeof(double), nt, fp) != nt) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "the deposit block of the particle restart file is truncated"
              << std::endl;
    std::exit(EXIT_FAILURE);
  }
}

//----------------------------------------------------------------------------------------
//! \fn  bool Particles::NrpicDepStateApply
//! \brief puts the density read from a restart file into e_prev and tells the next
//! deposit to take its level caps from it.  True if it did: the caller then deposits
//! once (the sources of the dump) instead of twice.  Called by the initialization of
//! the sources; the data are used once.

bool Particles::NrpicDepStateApply() {
  if (eprev_restart.empty()) return false;
  bool ok = nropt.deposit && nropt.deposit_adaptive && !nr_multirank;
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  if (ok && (eprev_restart_dims[0] != nmb || eprev_restart_dims[1] != n3 ||
             eprev_restart_dims[2] != n2 || eprev_restart_dims[3] != n1 ||
             static_cast<int>(e_prev.extent(0)) < nmb)) {
    if (global_variable::my_rank == 0) {
      std::cout << "NRPIC: the deposit block of the restart file does not fit this "
                << "mesh; the level caps start from a deposit at the lowest level"
                << std::endl;
    }
    ok = false;
  }
  if (ok) {
    auto eh = Kokkos::create_mirror_view(Kokkos::HostSpace(), e_prev);
    Kokkos::deep_copy(eh, e_prev);
    size_t q = 0;
    for (int m=0; m<nmb; ++m) {
      for (int k=0; k<n3; ++k) {
        for (int j=0; j<n2; ++j) {
          for (int i=0; i<n1; ++i) { eh(m,ks+k,js+j,is+i) = eprev_restart[q++]; }
        }
      }
    }
    Kokkos::deep_copy(e_prev, eh);
    e_prev_loaded = true;
    if (global_variable::my_rank == 0) {
      std::cout << "NRPIC: level caps of the first deposit from the density of the "
                << "restart file (deposit_adaptive)" << std::endl;
    }
  }
  eprev_restart.clear();
  eprev_restart.shrink_to_fit();
  return ok;
}

} // namespace particles

namespace nrpic {

//----------------------------------------------------------------------------------------
//! \fn std::int64_t GuardSourcesCount
//! \brief number of non-finite values in the deposited matter sources (and in the
//! densities of the coming step when the spacetime solver reads those) on the active
//! cells of this rank; first: the first cell with one, in the order of the guard's loop

std::int64_t GuardSourcesCount(Mesh *pm, int &first) {
  MeshBlockPack *pmbp = pm->pmb_pack;
  particles::Particles *ppart = pmbp->ppart;
  if (ppart == nullptr || !ppart->is_nrpic || !ppart->nropt.deposit ||
      ppart->nropt.newton || pmbp->ptmunu == nullptr) {
    return 0;
  }
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmbp->nmb_thispack;
  const int ncell = nmb*n3*n2*n1;
  const int nv = Tmunu::N_Tmunu;
  auto tm = pmbp->ptmunu->u_tmunu;
  auto ts = pmbp->ptmunu->u_tmunu_step;
  const bool step = pmbp->ptmunu->step_density;
  std::int64_t nbad = 0;
  int f = ncell;
  Kokkos::parallel_reduce("nrpic_guard_src", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
  KOKKOS_LAMBDA(const int idx, std::int64_t &lbad, int &lfirst) {
    const int m = idx/(n3*n2*n1);
    int rem = idx - m*(n3*n2*n1);
    const int k = rem/(n2*n1);
    rem -= k*(n2*n1);
    const int j = rem/n1;
    const int i = rem - j*n1;
    int nb = 0;
    for (int n=0; n<nv; ++n) {
      if (!(Kokkos::isfinite(tm(m,n,k+ks,j+js,i+is)))) { ++nb; }
      if (step && !(Kokkos::isfinite(ts(m,n,k+ks,j+js,i+is)))) { ++nb; }
    }
    if (nb > 0) {
      lbad += nb;
      lfirst = (idx < lfirst) ? idx : lfirst;
    }
  }, Kokkos::Sum<std::int64_t>(nbad), Kokkos::Min<int>(f));
  first = f;
  return nbad;
}

//----------------------------------------------------------------------------------------
//! \fn void GuardSourcesReport
//! \brief per source the number of non-finite values, and the sources of the cell
//! `first`; written to out by the guard

void GuardSourcesReport(std::FILE *out, Mesh *pm, const int first) {
  MeshBlockPack *pmbp = pm->pmb_pack;
  if (out == nullptr || pmbp->ptmunu == nullptr) return;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
  const int nmb = pmbp->nmb_thispack;
  const int ncell = nmb*n3*n2*n1;
  const int nv = Tmunu::N_Tmunu;
  auto tm = pmbp->ptmunu->u_tmunu;
  auto ts = pmbp->ptmunu->u_tmunu_step;
  const bool step = pmbp->ptmunu->step_density;
  for (int n=0; n<nv; ++n) {
    std::int64_t cnt = 0, cnts = 0;
    Kokkos::parallel_reduce("nrpic_guard_srcvar",
                            Kokkos::RangePolicy<DevExeSpace>(0, ncell),
    KOKKOS_LAMBDA(const int idx, std::int64_t &lc, std::int64_t &ls) {
      const int m = idx/(n3*n2*n1);
      int rem = idx - m*(n3*n2*n1);
      const int k = rem/(n2*n1);
      rem -= k*(n2*n1);
      const int j = rem/n1;
      const int i = rem - j*n1;
      if (!(Kokkos::isfinite(tm(m,n,k+ks,j+js,i+is)))) { lc += 1; }
      if (step && !(Kokkos::isfinite(ts(m,n,k+ks,j+js,i+is)))) { ls += 1; }
    }, Kokkos::Sum<std::int64_t>(cnt), Kokkos::Sum<std::int64_t>(cnts));
    if (cnt + cnts > 0) {
      std::fprintf(out, "  tmunu_%-6s %lld non-finite (deposited), %lld (densities of "
                   "the coming step)\n", Tmunu::Tmunu_names[n],
                   static_cast<long long>(cnt), static_cast<long long>(cnts));
    }
  }
  if (first < 0 || first >= ncell) return;
  const int m = first/(n3*n2*n1);
  int rem = first - m*(n3*n2*n1);
  const int k = rem/(n2*n1);
  rem -= k*(n2*n1);
  const int j = rem/n1;
  const int i = rem - j*n1;
  DvceArray1D<Real> cellv("nrpic_guard_srccell", nv);
  const int kk = k + ks, jj = j + js, ii = i + is;
  par_for("nrpic_guard_srccell", DevExeSpace(), 0, nv-1, KOKKOS_LAMBDA(const int n) {
    cellv(n) = tm(m,n,kk,jj,ii);
  });
  auto uh = Kokkos::create_mirror_view_and_copy(Kokkos::HostSpace(), cellv);
  std::fprintf(out, "sources there:");
  for (int n=0; n<nv; ++n) {
    std::fprintf(out, " %s=%.6e", Tmunu::Tmunu_names[n], uh(n));
  }
  std::fprintf(out, "\n");
}

//----------------------------------------------------------------------------------------
//! \fn bool GuardBadMetric
//! \brief true when more particles than <particles> badmetric_max were removed because
//! the metric at their position gave no finite Lorentz factor; count: how many

bool GuardBadMetric(Mesh *pm, std::int64_t &count) {
  particles::Particles *ppart = pm->pmb_pack->ppart;
  count = 0;
  if (ppart == nullptr || !ppart->is_nrpic) return false;
  count = ppart->n_badmetric;
  return ppart->badmetric_stop;
}

} // namespace nrpic
