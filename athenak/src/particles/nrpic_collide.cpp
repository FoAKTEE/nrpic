//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_collide.cpp
//! \brief Monte Carlo collisions between the massive particles of the NRPIC module:
//! elastic, isotropic two-body scattering in the centre-of-momentum frame, evaluated in
//! the orthonormal frame of the normal observer of each collision cell (an
//! Einstein-Boltzmann solver for a self-interacting species).  Design, options, outputs
//! and tests: tracks/core/interfaces/collisions.md.
//!
//! One collision step (task NrpicCollide, after the particles have been pushed and
//! assigned to their MeshBlocks, before the deposit):
//!   1. every massive particle inside the mesh gets its collision cell: the mesh cell
//!      (or a block of f^3 mesh cells) of the leaf MeshBlock that contains it, found
//!      from global face positions so that it does not depend on the MeshBlock division;
//!   2. the particles are bucketed by cell (count, prefix sum, fill);
//!   3. one kernel per cell: metric and triad of the cell, then for each sub-step the
//!      particles are ordered by a random word keyed by their tag, neighbours in that
//!      order form pairs, and a pair collides with the probability
//!        P = (N - 1) sigma_m M_max v_Mol alpha dt / (n_sub sqrt(gamma) dV).
//! All draws come from utils/rng.hpp with keys made of the seed, the particle tags, the
//! cycle and the sub-step; a cell is processed sequentially by one thread.  The result
//! therefore does not depend on the MeshBlock division, on the storage order of the
//! particles, on the order in which the cells are visited or on a restart.
//!
//! Options in <particles> (absent: no effect at all):
//!   collisions       = true       switches the operator on
//!   coll_sigma       = s          cross-section per unit mass (code units, a length)
//!   coll_sigma_model = constant   | cutoff: s/(1 + (v_rel/w)^2)^2, w = coll_sigma_w
//!   coll_pmax        = 0.1        largest pair probability per sub-step aimed at
//!   coll_subcycle    = measured   sub-steps from the two largest speeds of the cell
//!                                 | conservative (bound v_Mol < 2)
//!   coll_nsub_max    = 1000       largest number of sub-steps of a cell
//!   coll_cell_factor = 1          | 2 | 4: collision cell = f^3 mesh cells
//!   coll_weights     = equal      | nanbu (unequal rest masses of macroparticles)
//!   coll_hist_dcycle = 1          cycles between records of <basename>.coll.hst
//!   coll_budget      = false      also record the sum of M W with the metric at each
//!                                 particle before and after the collision step
//!   coll_dump_cycle  = -1         cycle whose collision step is dumped (replay test)
//!   coll_energy      = cell       the pair conserves its four-momentum with the metric
//!                                 of the cell centre (exact only where the metric does
//!                                 not vary across a cell)
//!                                 | particle: it conserves the sum of the covariant
//!                                 momenta u_i and the sum of the canonical energies
//!                                 alpha W - beta^i u_i, each with the metric at the
//!                                 particle (nrpic_collide.hpp).  Read only if present;
//!                                 its presence adds history columns 32 to 35.
//! The seed is <job> rng_seed.

#include <cinttypes>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_metrics.hpp"
#include "particles/nrpic_mesh.hpp"
#include "particles/nrpic_collide.hpp"
#include "particles/nrpic_boltzmann_ap.hpp"
#include "particles/nrpic_mpi.hpp"
#include "utils/rng.hpp"
#include "utils/rng_mesh.hpp"

namespace particles {

namespace {

// refinement levels (relative to the root mesh) for which face positions are tabulated
constexpr int kCollMaxLevel = 23;

struct CollFaceOffsets {
  int b[3][kCollMaxLevel + 1];     // first entry of (direction, level) in the face table
};

//----------------------------------------------------------------------------------------
//! \struct CollStats
//! \brief sums over the collision cells of one step (reduction type: sums are added,
//! extrema combined).  They go to the history file only and never into the particles.

struct CollStats {
  std::int64_t n_part = 0;     // particles in usable collision cells
  std::int64_t n_occ = 0;      // collision cells with at least one particle
  std::int64_t n_cells = 0;    // collision cells with at least two particles
  std::int64_t n_tested = 0;   // pairs tested, all sub-steps
  std::int64_t n_coll = 0;     // collisions
  std::int64_t n_upd = 0;      // momentum updates
  std::int64_t n_trunc = 0;    // tested pairs with probability above one
  std::int64_t n_bad = 0;      // occupied cells skipped (unusable metric)
  std::int64_t sum_nsub = 0;   // sub-steps summed over cells with at least two particles
  int max_nsub = 0;
  int min_n = std::numeric_limits<int>::max();
  Real sum_p = 0.0;            // sum of the probabilities of the tested pairs
  Real sum_w = 0.0;            // the same without the Moller speed and with sigma_m of
                               // the input: sum_p/sum_w is the mean of
                               // (sigma/sigma_m) v_Mol over the tested pairs
  Real max_p = 0.0;
  Real max_dxmfp = 0.0;        // largest cell size over mean free path
  Real sum_mw = 0.0;           // sum of M W after the step (cell frames)
  Real sum_mu[3] = {0.0, 0.0, 0.0};   // sum of M u_i after the step
  Real sum_mw0 = 0.0;          // sum of M W after the step, particles of species 0
  Real sum_m0 = 0.0;           // their rest mass
  Real de = 0.0;               // change of the pair energies, summed
  Real dp[3] = {0.0, 0.0, 0.0};       // change of the pair momenta (triad), summed
  Real abs_de = 0.0;           // sum of |change of a pair energy|
  Real abs_dp = 0.0;           // sum of the largest |change of a pair momentum component|
  Real e_part = 0.0;           // sum of M W with the metric at each particle, after
  Real de_part = 0.0;          // its change over the collision step (coll_budget)
  Real h_part = 0.0;           // sum of M (alpha W - beta^i u_i), metric at each particle
  Real dh_part = 0.0;          // its change over the collision step
  std::int64_t n_noroot = 0;   // accepted pairs left unscattered (coll_energy = particle)
  std::int64_t n_balance = 0;  // collisions rejected by the detailed-balance test
  Real max_dlam = 0.0;         // largest |lam - 1| of the energy correction
  std::int64_t n_ap_cells = 0; // cells processed by AP Max-Entropy AW/BGK operator
  Real sum_dS = 0.0;           // total collisional entropy production (H-theorem)
  Real min_dS = std::numeric_limits<Real>::max();
  Real max_rel_dE = 0.0;       // max relative cell energy conservation residual
  Real max_rel_dP = 0.0;       // max relative cell momentum conservation residual

  KOKKOS_INLINE_FUNCTION
  void operator+=(const CollStats &o) {
    n_part += o.n_part; n_occ += o.n_occ; n_cells += o.n_cells; n_tested += o.n_tested;
    n_coll += o.n_coll; n_upd += o.n_upd; n_trunc += o.n_trunc; n_bad += o.n_bad;
    sum_nsub += o.sum_nsub;
    max_nsub = (o.max_nsub > max_nsub) ? o.max_nsub : max_nsub;
    min_n = (o.min_n < min_n) ? o.min_n : min_n;
    sum_p += o.sum_p;
    sum_w += o.sum_w;
    max_p = (o.max_p > max_p) ? o.max_p : max_p;
    max_dxmfp = (o.max_dxmfp > max_dxmfp) ? o.max_dxmfp : max_dxmfp;
    sum_mw += o.sum_mw;
    sum_mw0 += o.sum_mw0;
    sum_m0 += o.sum_m0;
    de += o.de;
    abs_de += o.abs_de;
    abs_dp += o.abs_dp;
    for (int i=0; i<3; ++i) {
      sum_mu[i] += o.sum_mu[i];
      dp[i] += o.dp[i];
    }
    e_part += o.e_part;
    de_part += o.de_part;
    h_part += o.h_part;
    dh_part += o.dh_part;
    n_noroot += o.n_noroot;
    n_balance += o.n_balance;
    max_dlam = (o.max_dlam > max_dlam) ? o.max_dlam : max_dlam;
    n_ap_cells += o.n_ap_cells;
    sum_dS += o.sum_dS;
    min_dS = (o.min_dS < min_dS) ? o.min_dS : min_dS;
    max_rel_dE = (o.max_rel_dE > max_rel_dE) ? o.max_rel_dE : max_rel_dE;
    max_rel_dP = (o.max_rel_dP > max_rel_dP) ? o.max_rel_dP : max_rel_dP;
  }
};

void CollMpiReduceStats(CollStats &st) {
#if MPI_PARALLEL_ENABLED
  if (global_variable::nranks <= 1) return;
  std::int64_t isum[12] = {
    st.n_part, st.n_occ, st.n_cells, st.n_tested, st.n_coll, st.n_upd,
    st.n_trunc, st.n_bad, st.sum_nsub, st.n_noroot, st.n_balance, st.n_ap_cells
  };
  MPI_Allreduce(MPI_IN_PLACE, isum, 12, MPI_INT64_T, MPI_SUM, MPI_COMM_WORLD);
  st.n_part = isum[0]; st.n_occ = isum[1]; st.n_cells = isum[2]; st.n_tested = isum[3];
  st.n_coll = isum[4]; st.n_upd = isum[5]; st.n_trunc = isum[6]; st.n_bad = isum[7];
  st.sum_nsub = isum[8]; st.n_noroot = isum[9]; st.n_balance = isum[10];
  st.n_ap_cells = isum[11];

  int imax = st.max_nsub, imin = st.min_n;
  MPI_Allreduce(MPI_IN_PLACE, &imax, 1, MPI_INT, MPI_MAX, MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE, &imin, 1, MPI_INT, MPI_MIN, MPI_COMM_WORLD);
  st.max_nsub = imax;
  st.min_n = imin;

  Real rsum[19] = {
    st.sum_p, st.sum_w, st.sum_mw, st.sum_mu[0], st.sum_mu[1], st.sum_mu[2],
    st.sum_mw0, st.sum_m0, st.de, st.dp[0], st.dp[1], st.dp[2], st.abs_de, st.abs_dp,
    st.e_part, st.de_part, st.h_part, st.dh_part, st.sum_dS
  };
  MPI_Allreduce(MPI_IN_PLACE, rsum, 19, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
  st.sum_p = rsum[0]; st.sum_w = rsum[1]; st.sum_mw = rsum[2];
  st.sum_mu[0] = rsum[3]; st.sum_mu[1] = rsum[4]; st.sum_mu[2] = rsum[5];
  st.sum_mw0 = rsum[6]; st.sum_m0 = rsum[7]; st.de = rsum[8];
  st.dp[0] = rsum[9]; st.dp[1] = rsum[10]; st.dp[2] = rsum[11];
  st.abs_de = rsum[12]; st.abs_dp = rsum[13];
  st.e_part = rsum[14]; st.de_part = rsum[15];
  st.h_part = rsum[16]; st.dh_part = rsum[17];
  st.sum_dS = rsum[18];

  Real rmax[5] = {st.max_p, st.max_dxmfp, st.max_dlam, st.max_rel_dE, st.max_rel_dP};
  MPI_Allreduce(MPI_IN_PLACE, rmax, 5, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
  st.max_p = rmax[0]; st.max_dxmfp = rmax[1]; st.max_dlam = rmax[2];
  st.max_rel_dE = rmax[3]; st.max_rel_dP = rmax[4];

  Real rmin = st.min_dS;
  MPI_Allreduce(MPI_IN_PLACE, &rmin, 1, MPI_ATHENA_REAL, MPI_MIN, MPI_COMM_WORLD);
  st.min_dS = rmin;
#else
  (void)st;
#endif
}

//----------------------------------------------------------------------------------------
//! \fn CollAnalyticMetric
//! \brief 3+1 fields of an analytic metric source of the module at the point x

KOKKOS_INLINE_FUNCTION
void CollAnalyticMetric(const NrpicMetric msrc, const Real mass, const Real spin,
                        const Real lat_dx, const Real x[3], nrpic::AdmPoint &ap) {
  if (msrc == NrpicMetric::kerr_schild) {
    nrpic::KerrSchildCart met{mass, spin};
    met(1, x, ap);
  } else if (msrc == NrpicMetric::kerr_schild_sph) {
    nrpic::KerrSchildSph met{mass, spin};
    met(1, x, ap);
  } else if (msrc == NrpicMetric::boyer_lindquist) {
    nrpic::BoyerLindquist met{mass, spin};
    met(1, x, ap);
  } else {
    nrpic::LatticeMetric<nrpic::KerrSchildCart> met{{mass, spin}, {0.0, 0.0, 0.0},
                                                    {lat_dx, lat_dx, lat_dx}};
    met(1, x, ap);
  }
}

//----------------------------------------------------------------------------------------
//! \fn CollEnergyAtParticles
//! \brief sum of M W over the colliding particles (pcell >= 0) with W from the metric at
//! the position of each particle: the reconstruction of the pusher for the mesh metric
//! (as in the deposit and in the history column sum_mW), the functor for an analytic one

Real CollEnergyAtParticles(const int np, const DvceArray2D<Real> &pr,
                           const DvceArray2D<int> &pi, const DvceArray1D<int> &pcell,
                           const nrpic::MeshMetric &proto, const bool mesh_metric,
                           const DualArray1D<RegionSize> &mbsize, const int gids,
                           const NrpicMetric msrc, const Real mass, const Real spin,
                           const Real lat_dx) {
  auto sz = mbsize.d_view;
  Real sum = 0.0;
  Kokkos::parallel_reduce("nrpic_coll_energy", Kokkos::RangePolicy<DevExeSpace>(0, np),
  KOKKOS_LAMBDA(const int p, Real &ls) {
    if (pcell(p) < 0) return;
    const Real xp[3] = {pr(IPX,p), pr(IPY,p), pr(IPZ,p)};
    const Real up[3] = {pr(IPVX,p), pr(IPVY,p), pr(IPVZ,p)};
    nrpic::AdmPoint ap;
    if (mesh_metric) {
      const int m = pi(PGID,p) - gids;
      nrpic::MeshMetric met = proto;
      met.m = m;
      met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
      met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;
      met(1, xp, ap);
    } else {
      CollAnalyticMetric(msrc, mass, spin, lat_dx, xp, ap);
    }
    Real gi[3][3], uup[3];
    nrpic::Inv3Sym(ap.g, gi);
    ls += pr(IPM,p)*nrpic::LorentzFactor(gi, up, uup);
  }, Kokkos::Sum<Real>(sum));
  return sum;
}

//----------------------------------------------------------------------------------------
//! \fn CollMetricAtParticles
//! \brief lapse, shift and inverse spatial metric at the position of every colliding
//! particle (pcell >= 0), from the same source as in CollEnergyAtParticles:
//! pmet(0..9,p) = alpha, beta^x, beta^y, beta^z, gamma^xx, ^xy, ^xz, ^yy, ^yz, ^zz

void CollMetricAtParticles(const int np, const DvceArray2D<Real> &pr,
                           const DvceArray2D<int> &pi, const DvceArray1D<int> &pcell,
                           const DvceArray2D<Real> &pmet, const nrpic::MeshMetric &proto,
                           const bool mesh_metric,
                           const DualArray1D<RegionSize> &mbsize, const int gids,
                           const NrpicMetric msrc, const Real mass, const Real spin,
                           const Real lat_dx) {
  auto sz = mbsize.d_view;
  par_for("nrpic_coll_pmet", DevExeSpace(), 0, np-1, KOKKOS_LAMBDA(const int p) {
    if (pcell(p) < 0) return;
    const Real xp[3] = {pr(IPX,p), pr(IPY,p), pr(IPZ,p)};
    nrpic::AdmPoint ap;
    if (mesh_metric) {
      const int m = pi(PGID,p) - gids;
      nrpic::MeshMetric met = proto;
      met.m = m;
      met.xmin[0] = sz(m).x1min; met.xmin[1] = sz(m).x2min; met.xmin[2] = sz(m).x3min;
      met.idx[0] = 1.0/sz(m).dx1; met.idx[1] = 1.0/sz(m).dx2; met.idx[2] = 1.0/sz(m).dx3;
      met(1, xp, ap);
    } else {
      CollAnalyticMetric(msrc, mass, spin, lat_dx, xp, ap);
    }
    Real gi[3][3];
    nrpic::Inv3Sym(ap.g, gi);
    pmet(0,p) = ap.alp;
    pmet(1,p) = ap.beta[0]; pmet(2,p) = ap.beta[1]; pmet(3,p) = ap.beta[2];
    pmet(4,p) = gi[0][0]; pmet(5,p) = gi[0][1]; pmet(6,p) = gi[0][2];
    pmet(7,p) = gi[1][1]; pmet(8,p) = gi[1][2]; pmet(9,p) = gi[2][2];
  });
}

void CollFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in nrpic collisions" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

//----------------------------------------------------------------------------------------
//! \fn CollWriteHistory
//! \brief starts <basename>.coll.hst (header) and/or appends the record of one
//! collision step to it

void CollWriteHistory(const std::string &fname, const bool header, const bool record,
                      const Real time, const int ncycle, const CollStats &st,
                      const bool ext, const bool ap_cols) {
  std::FILE *fp = std::fopen(fname.c_str(), header ? "w" : "a");
  if (fp == nullptr) CollFatal("cannot open " + fname);
  if (header) {
    std::fprintf(fp, "# NRPIC collision history (one record: the collision step of that "
                 "cycle)\n");
    std::fprintf(fp, "# [1]=time [2]=ncycle [3]=n_part [4]=n_cells [5]=n_tested "
                 "[6]=sum_P [7]=n_coll [8]=n_updated [9]=n_trunc [10]=max_P "
                 "[11]=max_nsub [12]=mean_nsub [13]=min_N [14]=mean_N [15]=max_dx_mfp "
                 "[16]=sum_MW [17]=sum_Mu1 [18]=sum_Mu2 [19]=sum_Mu3 [20]=dE [21]=dP1 "
                 "[22]=dP2 [23]=dP3 [24]=abs_dE [25]=abs_dP [26]=n_bad_cells "
                 "[27]=sum_W [28]=sum_MW_species0 [29]=sum_M_species0 "
                 "[30]=sum_MW_particles [31]=dE_particles%s%s\n",
                 ext ? " [32]=sum_MH_particles [33]=dH_particles [34]=n_noroot "
                       "[35]=max_dlam [36]=n_balance" : "",
                 ap_cols ? " [ap1]=n_ap_cells [ap2]=sum_dS [ap3]=min_dS "
                           "[ap4]=max_rel_dE [ap5]=max_rel_dP" : "");
  }
  if (record) {
    const double mean_nsub = (st.n_cells > 0) ?
        static_cast<double>(st.sum_nsub)/static_cast<double>(st.n_cells) : 0.0;
    const double mean_n = (st.n_occ > 0) ?
        static_cast<double>(st.n_part)/static_cast<double>(st.n_occ) : 0.0;
    const int min_n = (st.n_occ > 0) ? st.min_n : 0;
    std::fprintf(fp, "%.15e %d %" PRId64 " %" PRId64 " %" PRId64 " %.15e %" PRId64
                 " %" PRId64 " %" PRId64 " %.15e %d %.15e %d %.15e %.15e %.17e %.17e"
                 " %.17e %.17e %.15e %.15e %.15e %.15e %.15e %.15e %" PRId64 " %.15e"
                 " %.17e %.17e %.17e %.15e",
                 time, ncycle, st.n_part, st.n_cells, st.n_tested, st.sum_p, st.n_coll,
                 st.n_upd, st.n_trunc, st.max_p, st.max_nsub, mean_nsub, min_n, mean_n,
                 st.max_dxmfp, st.sum_mw, st.sum_mu[0], st.sum_mu[1], st.sum_mu[2],
                 st.de, st.dp[0], st.dp[1], st.dp[2], st.abs_de, st.abs_dp, st.n_bad,
                 st.sum_w, st.sum_mw0, st.sum_m0, st.e_part, st.de_part);
    if (ext) {
      std::fprintf(fp, " %.17e %.15e %" PRId64 " %.15e %" PRId64, st.h_part,
                   st.dh_part, st.n_noroot, st.max_dlam, st.n_balance);
    }
    if (ap_cols) {
      const double min_ds = (st.n_ap_cells > 0) ? st.min_dS : 0.0;
      std::fprintf(fp, " %" PRId64 " %.15e %.15e %.15e %.15e",
                   st.n_ap_cells, st.sum_dS, min_ds, st.max_rel_dE, st.max_rel_dP);
    }
    std::fprintf(fp, "\n");
  }
  std::fclose(fp);
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn  void Particles::NrpicCollideInit
//! \brief reads the options of the collision operator; nothing is added to the input
//! parameters unless <particles> collisions is present

void Particles::NrpicCollideInit(ParameterInput *pin) {
  coll.on = false;
  if (!pin->DoesParameterExist("particles", "collisions")) return;
  coll.on = pin->GetBoolean("particles", "collisions");
  if (!coll.on) return;
  // the Newtonian mode keeps the potential in the lapse slot of the metric arrays,
  // which the pair probability alpha dt/sqrt(gamma) would read as a lapse
  if (nropt.newton) {
    CollFatal("<particles> collisions is not available with pusher = newton");
  }
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;

  coll.sigma = pin->GetOrAddReal("particles", "coll_sigma", 0.0);
  coll.sigma_w = pin->GetOrAddReal("particles", "coll_sigma_w", 1.0);
  coll.pmax = pin->GetOrAddReal("particles", "coll_pmax", 0.1);
  coll.nsub_max = pin->GetOrAddInteger("particles", "coll_nsub_max", 1000);
  coll.cell_factor = pin->GetOrAddInteger("particles", "coll_cell_factor", 1);
  coll.hist_dcycle = pin->GetOrAddInteger("particles", "coll_hist_dcycle", 1);
  coll.dump_cycle = pin->GetOrAddInteger("particles", "coll_dump_cycle", -1);
  coll.budget = pin->GetOrAddBoolean("particles", "coll_budget", false);
  const std::string model = pin->GetOrAddString("particles", "coll_sigma_model",
                                                "constant");
  const std::string sub = pin->GetOrAddString("particles", "coll_subcycle", "measured");
  const std::string wts = pin->GetOrAddString("particles", "coll_weights", "equal");
  if (model.compare("constant") == 0) {
    coll.model = nrpic::kCollSigmaConstant;
  } else if (model.compare("cutoff") == 0) {
    coll.model = nrpic::kCollSigmaCutoff;
  } else {
    CollFatal("<particles> coll_sigma_model = '" + model + "' not recognized "
              "(constant or cutoff)");
  }
  if (sub.compare("measured") == 0) {
    coll.subcycle = 0;
  } else if (sub.compare("conservative") == 0) {
    coll.subcycle = 1;
  } else {
    CollFatal("<particles> coll_subcycle = '" + sub + "' not recognized "
              "(measured or conservative)");
  }
  if (wts.compare("equal") == 0) {
    coll.weights = 0;
  } else if (wts.compare("nanbu") == 0) {
    coll.weights = 1;
  } else {
    CollFatal("<particles> coll_weights = '" + wts + "' not recognized "
              "(equal or nanbu)");
  }
  if (!(coll.sigma >= 0.0)) CollFatal("<particles> coll_sigma must not be negative");
  if (!(coll.sigma_w > 0.0)) CollFatal("<particles> coll_sigma_w must be positive");
  if (!(coll.pmax > 0.0)) CollFatal("<particles> coll_pmax must be positive");
  if (coll.nsub_max < 1) CollFatal("<particles> coll_nsub_max must be at least 1");
  const int f = coll.cell_factor;
  if (f != 1 && f != 2 && f != 4) {
    CollFatal("<particles> coll_cell_factor must be 1, 2 or 4");
  }
  if (indcs.nx1 % f != 0 || indcs.nx2 % f != 0 || indcs.nx3 % f != 0) {
    CollFatal("<particles> coll_cell_factor must divide the cells of a MeshBlock in "
              "every direction");
  }
  coll.seed = rng::RunSeed(pin);
  // metric with which a pair conserves its energy (read only if present, so that
  // existing inputs and their restart files are unchanged)
  coll.energy = 0;
  coll.ext = false;
  if (pin->DoesParameterExist("particles", "coll_energy")) {
    const std::string en = pin->GetString("particles", "coll_energy");
    if (en.compare("cell") == 0) {
      coll.energy = 0;
    } else if (en.compare("particle") == 0) {
      coll.energy = 1;
    } else {
      CollFatal("<particles> coll_energy = '" + en + "' not recognized "
                "(cell or particle)");
    }
    coll.ext = true;
  }
  // Optional AP Max-Entropy Juttner Anderson-Witting / hybrid SIDM operator
  coll.coll_mode = 0;
  coll.aw_c_factor = 2.0 / 3.0;
  coll.hybrid_nsub_thresh = 4;
  coll.ap_conserve_number = true;
  coll.ap_h_theorem_check = true;
  if (pin->DoesParameterExist("particles", "coll_mode")) {
    const std::string cm = pin->GetString("particles", "coll_mode");
    if (cm == "binary" || cm == "mc") {
      coll.coll_mode = 0;
    } else if (cm == "ap_aw" || cm == "maxent_aw" || cm == "ap_bgk" || cm == "bgk") {
      coll.coll_mode = 1;
    } else if (cm == "hybrid_sidm" || cm == "hybrid") {
      coll.coll_mode = 2;
    } else {
      CollFatal("<particles> coll_mode = '" + cm
                + "' not recognized (binary, ap_aw, hybrid_sidm)");
    }
  }
  if (pin->DoesParameterExist("particles", "coll_aw_c_factor")) {
    coll.aw_c_factor = pin->GetReal("particles", "coll_aw_c_factor");
    if (!(coll.aw_c_factor > 0.0)) {
      CollFatal("<particles> coll_aw_c_factor must be positive");
    }
  }
  if (pin->DoesParameterExist("particles", "coll_hybrid_nsub")) {
    coll.hybrid_nsub_thresh = std::max(1, pin->GetInteger("particles", "coll_hybrid_nsub"));
  }
  if (pin->DoesParameterExist("particles", "coll_ap_conserve_number")) {
    coll.ap_conserve_number = pin->GetBoolean("particles", "coll_ap_conserve_number");
  }
  if (pin->DoesParameterExist("particles", "coll_ap_h_theorem")) {
    coll.ap_h_theorem_check = pin->GetBoolean("particles", "coll_ap_h_theorem");
  }
}

//----------------------------------------------------------------------------------------
//! \fn  TaskStatus Particles::NrpicCollide
//! \brief one collision step at t^{n+1}: positions, momenta and metric are those after
//! the push; the cycle counter still holds the number of the step that is being taken

TaskStatus Particles::NrpicCollide(Driver *pdriver, int stage) {
  if (nropt.matter_stride > 1 && !nropt.newton && !matter_step_active) {
    return TaskStatus::complete;
  }
  if (!coll.on) return TaskStatus::complete;
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int np = nprtcl_thispack;
  const int nmb = pmy_pack->nmb_thispack;
  const int gids = pmy_pack->gids;
  const int f = coll.cell_factor;
  const int nx[3] = {indcs.nx1, indcs.nx2, indcs.nx3};
  const int nc1 = nx[0]/f, nc2 = nx[1]/f, nc3 = nx[2]/f;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const std::int64_t ncell64 = static_cast<std::int64_t>(nmb)*nc3*nc2*nc1;
  if (ncell64 >= std::numeric_limits<int>::max()) {
    CollFatal("too many collision cells for a 32-bit index");
  }
  const int ncell = static_cast<int>(ncell64);
  const int ncyc = pm->ncycle + 1;
  const bool write_hist = (coll.hist_dcycle > 0);
  const bool dump = (pm->ncycle == coll.dump_cycle);

  // ---- (0) work arrays and face positions of the mesh on every level in use
  if (static_cast<int>(coll_cell.extent(0)) != np) {
    Kokkos::realloc(coll_cell, np);
    Kokkos::realloc(coll_list, np);
    Kokkos::realloc(coll_key, np);
  }
  if (coll.coll_mode != 0 && static_cast<int>(coll_qbuf.extent(0)) < np) {
    Kokkos::realloc(coll_qbuf, np, 3);
  }
  if (static_cast<int>(coll_count.extent(0)) != ncell + 1) {
    Kokkos::realloc(coll_count, ncell + 1);
    Kokkos::realloc(coll_begin, ncell + 1);
  }
  int maxlev = 0;
  for (int m=0; m<nmb; ++m) {
    const int lev = pm->lloc_eachmb[gids + m].level - pm->root_level;
    maxlev = (lev > maxlev) ? lev : maxlev;
  }
  nrpic::MpiMax({&maxlev});
  if (maxlev > kCollMaxLevel) CollFatal("too many refinement levels");
  const int mnx[3] = {pm->mesh_indcs.nx1, pm->mesh_indcs.nx2, pm->mesh_indcs.nx3};
  const Real mxmin[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min, pm->mesh_size.x3min};
  const Real mxmax[3] = {pm->mesh_size.x1max, pm->mesh_size.x2max, pm->mesh_size.x3max};
  CollFaceOffsets fb;
  std::int64_t nface = 0;
  for (int d=0; d<3; ++d) {
    for (int l=0; l<=kCollMaxLevel; ++l) {
      fb.b[d][l] = static_cast<int>(nface);
      if (l <= maxlev) { nface += (static_cast<std::int64_t>(mnx[d]) << l) + 1; }
    }
  }
  if (nface >= std::numeric_limits<int>::max()) {
    CollFatal("face table too large");
  }
  if (coll.face_maxlev != maxlev) {
    // faces of the mesh on level l: the formula of the MeshBlock edges (meshblock.cpp)
    Kokkos::realloc(coll_face, nface);
    auto fh = Kokkos::create_mirror_view(coll_face);
    for (int d=0; d<3; ++d) {
      for (int l=0; l<=maxlev; ++l) {
        const int n = mnx[d] << l;
        for (int i=0; i<=n; ++i) {
          fh(fb.b[d][l] + i) = (i == 0) ? mxmin[d] :
              ((i == n) ? mxmax[d] : LeftEdgeX(i, n, mxmin[d], mxmax[d]));
        }
      }
    }
    Kokkos::deep_copy(coll_face, fh);
    coll.face_maxlev = maxlev;
    // the edges of the MeshBlocks must be among these faces, bit for bit: then the cell
    // of a particle does not depend on the division of the mesh into MeshBlocks
    auto &mbs = pmy_pack->pmb->mb_size;
    int nbad = 0;
    for (int m=0; m<nmb; ++m) {
      const LogicalLocation &ll = pm->lloc_eachmb[gids + m];
      const int l = ll.level - pm->root_level;
      const std::int64_t i0[3] = {static_cast<std::int64_t>(ll.lx1)*nx[0],
                                  static_cast<std::int64_t>(ll.lx2)*nx[1],
                                  static_cast<std::int64_t>(ll.lx3)*nx[2]};
      const Real lo[3] = {mbs.h_view(m).x1min, mbs.h_view(m).x2min, mbs.h_view(m).x3min};
      const Real hi[3] = {mbs.h_view(m).x1max, mbs.h_view(m).x2max, mbs.h_view(m).x3max};
      for (int d=0; d<3; ++d) {
        if (fh(fb.b[d][l] + i0[d]) != lo[d]) { ++nbad; }
        if (fh(fb.b[d][l] + i0[d] + nx[d]) != hi[d]) { ++nbad; }
      }
    }
    if (nbad > 0 && !coll.face_warned) {
      coll.face_warned = true;
      std::cout << "NRPIC collisions: " << nbad << " MeshBlock edge(s) differ from the "
                << "tabulated face positions; a particle within rounding of such an edge "
                << "may be put into a different collision cell for a different "
                << "MeshBlock division" << std::endl;
    }
  }
  auto off = rng::CellOffsets(pmy_pack);

  CollStats stats;
  if (np > 0) {
    auto pr = prtcl_rdata;
    auto pi = prtcl_idata;
    auto sz = pmy_pack->pmb->mb_size.d_view;
    auto pcell = coll_cell;
    auto lst = coll_list;
    auto skey = coll_key;
    auto cnt = coll_count;
    auto cbeg = coll_begin;
    auto face = coll_face;
    const Real dmin[3] = {nropt.dom_min[0], nropt.dom_min[1], nropt.dom_min[2]};
    const Real dlen[3] = {nropt.dom_len[0], nropt.dom_len[1], nropt.dom_len[2]};
    const bool per[3] = {nropt.periodic[0], nropt.periodic[1], nropt.periodic[2]};

    // ---- (1) collision cell of every particle (-1: takes no part), cell populations
    Kokkos::deep_copy(DevExeSpace(), cnt, 0);
    Real mmin = std::numeric_limits<Real>::max(), mmax = 0.0;
    Kokkos::parallel_reduce("nrpic_coll_cell", Kokkos::RangePolicy<DevExeSpace>(0, np),
    KOKKOS_LAMBDA(const int p, Real &lmin, Real &lmax) {
      pcell(p) = -1;
      if (pi(PGID,p) < 0) return;                 // flagged for removal
      const Real mp = pr(IPM,p);
      if (!(mp > 0.0)) return;                    // null particles and light rays
      Real x[3] = {pr(IPX,p), pr(IPY,p), pr(IPZ,p)};
      if (!(Kokkos::isfinite(x[0] + x[1] + x[2]))) return;
      for (int d=0; d<3; ++d) { x[d] = nrpic::WrapCoord(x[d], dmin[d], dlen[d], per[d]); }
      const int m = nrpic::FindBlock(sz, nmb, pi(PGID,p) - gids, x[0], x[1], x[2]);
      if (m < 0) return;                          // outside the mesh
      const int lev = static_cast<int>(off(m,3));
      int ic[3];
      for (int d=0; d<3; ++d) {
        const std::int64_t ig = nrpic::CollCellIndex(face, fb.b[d][lev], off(m,4+d),
                                                     x[d]);
        int il = static_cast<int>(ig - off(m,d));
        il = (il < 0) ? 0 : ((il > nx[d]-1) ? nx[d]-1 : il);
        ic[d] = il/f;
      }
      const int c = ((m*nc3 + ic[2])*nc2 + ic[1])*nc1 + ic[0];
      pcell(p) = c;
      Kokkos::atomic_add(&cnt(c), 1);
      lmin = fmin(lmin, mp);
      lmax = fmax(lmax, mp);
    }, Kokkos::Min<Real>(mmin), Kokkos::Max<Real>(mmax));
    if (coll.coll_mode == 0 && coll.weights == 0 && mmax > 0.0 && (mmax - mmin) > 1.0e-12*mmax) {
      char buf[160];
      std::snprintf(buf, sizeof(buf), "%.17g and %.17g", mmin, mmax);
      CollFatal(std::string("<particles> coll_weights = equal, but the colliding ")
                + "particles have unequal rest masses (smallest and largest: " + buf
                + "); use equal masses or coll_weights = nanbu");
    }

    // ---- (2) particle lists of the cells: prefix sum of the populations, then fill
    int ntot = 0;
    Kokkos::parallel_scan("nrpic_coll_scan", Kokkos::RangePolicy<DevExeSpace>(0, ncell+1),
    KOKKOS_LAMBDA(const int c, int &upd, const bool final) {
      if (final) { cbeg(c) = upd; }
      upd += cnt(c);
    }, ntot);
    Kokkos::deep_copy(DevExeSpace(), cnt, cbeg);          // cursor of every cell
    par_for("nrpic_coll_fill", DevExeSpace(), 0, np-1, KOKKOS_LAMBDA(const int p) {
      const int c = pcell(p);
      if (c >= 0) {
        const int slot = Kokkos::atomic_fetch_add(&cnt(c), 1);
        lst(slot) = p;
      }
    });

    // energy budget with the metric at the particles (coll_budget): before the step
    const bool budget = coll.budget;
    // coll_energy present: the metric at every colliding particle, for the pair
    // kinematics (coll_energy = particle) and for the budget, which is then taken
    // particle by particle inside the cells
    const bool pmode = (coll.energy == 1);
    const bool own = (pmode || (coll.ext && budget));
    const bool budget_cells = (coll.ext && budget);
    nrpic::MeshMetric eproto;
    Real e_before = 0.0;
    if (budget || own) {
      if (nropt.metric == NrpicMetric::mesh) {
        eproto.interp = nropt.interp_mode;
        eproto.m1 = nropt.interp_bspline ? met1s : met1;
        eproto.m0 = eproto.m1;
        eproto.is_static = true;
        eproto.ist[0] = is; eproto.ist[1] = js; eproto.ist[2] = ks;
        eproto.ncell[0] = indcs.nx1 + 2*indcs.ng;
        eproto.ncell[1] = indcs.nx2 + 2*indcs.ng;
        eproto.ncell[2] = indcs.nx3 + 2*indcs.ng;
      }
    }
    if (budget && !budget_cells) {
      e_before = CollEnergyAtParticles(np, prtcl_rdata, prtcl_idata, coll_cell, eproto,
                                       (nropt.metric == NrpicMetric::mesh),
                                       pmy_pack->pmb->mb_size, gids, nropt.metric,
                                       nropt.mass, nropt.spin, nropt.lattice_dx);
    }
    // rows 0-9: metric at the particle (the cell kernel replaces rows 1-9 by the
    // components in the triad of the cell); rows 10, 11: energies before the step
    if (own) {
      if (static_cast<int>(coll_pmet.extent(1)) != np) {
        Kokkos::realloc(coll_pmet, 12, np);
      }
      CollMetricAtParticles(np, prtcl_rdata, prtcl_idata, coll_cell, coll_pmet, eproto,
                            (nropt.metric == NrpicMetric::mesh), pmy_pack->pmb->mb_size,
                            gids, nropt.metric, nropt.mass, nropt.spin, nropt.lattice_dx);
    }
    auto pmt = coll_pmet;

    // state before the collisions and per-particle records of the replay dump
    HostArray2D<Real> rbefore;
    DvceArray2D<Real> dmet;
    DvceArray2D<int> dint;
    HostArray2D<Real> pmet_raw;
    if (dump) {
      rbefore = HostArray2D<Real>("coll_rbefore", nrdata, np);
      Kokkos::deep_copy(rbefore, prtcl_rdata);
      Kokkos::realloc(dmet, 8, np);
      Kokkos::realloc(dint, 2, np);
      if (own) {
        pmet_raw = HostArray2D<Real>("coll_pmet_raw", 12, np);
        Kokkos::deep_copy(pmet_raw, coll_pmet);
      }
    }

    // ---- (3) the cells
    const bool mesh_metric = (nropt.metric == NrpicMetric::mesh);
    const NrpicMetric msrc = nropt.metric;
    const Real bh_mass = nropt.mass, bh_spin = nropt.spin, lat_dx = nropt.lattice_dx;
    const int triad = nropt.triad;
    auto m1 = met1;
    const Real dt = pm->dt;
    const Real sigma0 = coll.sigma, sigw = coll.sigma_w, pmax = coll.pmax;
    const int model = coll.model, nsub_max = coll.nsub_max;
    const bool conservative = (coll.subcycle == 1);
    const bool nanbu = (coll.weights == 1);
    const std::uint64_t seed = coll.seed;
    const std::uint64_t step = static_cast<std::uint64_t>(pm->ncycle);
    const std::uint64_t st_pair = rng::Stream(rng::kStreamCollisions, 0);
    const std::uint64_t st_acc = rng::Stream(rng::kStreamCollisions, 1);
    const std::uint64_t st_dir = rng::Stream(rng::kStreamCollisions, 2);
    const std::uint64_t st_aw  = rng::Stream(rng::kStreamCollisions, 7);
    const Real f3 = static_cast<Real>(f*f*f);
    const int coll_mode = coll.coll_mode;
    const Real aw_c_factor = coll.aw_c_factor;
    const int hybrid_nsub_thresh = coll.hybrid_nsub_thresh;
    auto qbuf = coll_qbuf;

    Kokkos::parallel_reduce("nrpic_collide", Kokkos::RangePolicy<DevExeSpace>(0, ncell),
    KOKKOS_LAMBDA(const int c, CollStats &ls) {
      const int b = cbeg(c);
      const int n = cbeg(c+1) - b;
      if (n < 1) return;
      const int m = c/(nc3*nc2*nc1);
      int rem = c - m*(nc3*nc2*nc1);
      const int kc = rem/(nc2*nc1);
      rem -= kc*(nc2*nc1);
      const int jc = rem/nc1;
      const int icx = rem - jc*nc1;

      // metric of the collision cell at its centre: lapse and spatial metric
      Real alp = 0.0;
      Real g[3][3];
      if (mesh_metric) {
        Real v[7] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
        for (int kk=0; kk<f; ++kk) {
          for (int jj=0; jj<f; ++jj) {
            for (int ii=0; ii<f; ++ii) {
              const int k = ks + kc*f + kk, j = js + jc*f + jj, i = is + icx*f + ii;
              v[0] += m1(m,NRM_ALP,k,j,i);
              v[1] += m1(m,NRM_GXX,k,j,i);
              v[2] += m1(m,NRM_GXY,k,j,i);
              v[3] += m1(m,NRM_GXZ,k,j,i);
              v[4] += m1(m,NRM_GYY,k,j,i);
              v[5] += m1(m,NRM_GYZ,k,j,i);
              v[6] += m1(m,NRM_GZZ,k,j,i);
            }
          }
        }
        alp = v[0]/f3;
        g[0][0] = v[1]/f3; g[0][1] = v[2]/f3; g[0][2] = v[3]/f3;
        g[1][1] = v[4]/f3; g[1][2] = v[5]/f3; g[2][2] = v[6]/f3;
        g[1][0] = g[0][1]; g[2][0] = g[0][2]; g[2][1] = g[1][2];
      } else {
        const int lev = static_cast<int>(off(m,3));
        const int cc[3] = {icx, jc, kc};
        Real xc[3];
        for (int d=0; d<3; ++d) {
          const std::int64_t i0 = fb.b[d][lev] + off(m,d) + cc[d]*f;
          xc[d] = 0.5*(face(i0) + face(i0 + f));
        }
        nrpic::AdmPoint ap;
        CollAnalyticMetric(msrc, bh_mass, bh_spin, lat_dx, xc, ap);
        alp = ap.alp;
        for (int a=0; a<3; ++a) {
          for (int bb=0; bb<3; ++bb) { g[a][bb] = ap.g[a][bb]; }
        }
      }
      const Real det = adm::SpatialDet(g[0][0], g[0][1], g[0][2], g[1][1], g[1][2],
                                       g[2][2]);
      nrpic::Triad tr;
      nrpic::BuildTriad(triad, g, tr);
      Real chk = alp + det;
      for (int a=0; a<3; ++a) {
        for (int bb=0; bb<3; ++bb) { chk += tr.S[a][bb] + tr.Si[a][bb]; }
      }
      if (!(alp > 0.0) || !(det > 0.0) || !(Kokkos::isfinite(chk))) {
        ls.n_bad += 1;
        if (dump) {
          for (int q=0; q<n; ++q) {
            for (int v=0; v<8; ++v) { dmet(v,lst(b+q)) = 0.0; }
            dint(0,lst(b+q)) = 0;
            dint(1,lst(b+q)) = 0;
          }
        }
        return;
      }
      const Real vol = sqrt(det)*sz(m).dx1*sz(m).dx2*sz(m).dx3*f3;   // proper volume
      const Real dtau = alp*dt;                                      // proper time

      ls.n_occ += 1;
      ls.n_part += n;
      ls.min_n = (n < ls.min_n) ? n : ls.min_n;
      Real mcell = 0.0, msum = 0.0;
      for (int q=0; q<n; ++q) {
        const Real mp = pr(IPM,lst(b+q));
        mcell = fmax(mcell, mp);
        msum += mp;
      }
      ls.max_dxmfp = fmax(ls.max_dxmfp, cbrt(vol)*msum*sigma0/vol);
      if (dump) {
        for (int q=0; q<n; ++q) {
          const int p = lst(b+q);
          dmet(0,p) = alp;
          dmet(1,p) = g[0][0]; dmet(2,p) = g[0][1]; dmet(3,p) = g[0][2];
          dmet(4,p) = g[1][1]; dmet(5,p) = g[1][2]; dmet(6,p) = g[2][2];
          dmet(7,p) = vol;
          dint(0,p) = 0;
          dint(1,p) = 0;
        }
      }

      // triad components u_(m) = e^j_(m) u_j of the momentum of a particle
      auto to_triad = [&](const int p, Real uh[3]) {
        const Real u0 = pr(IPVX,p), u1 = pr(IPVY,p), u2 = pr(IPVZ,p);
        for (int a=0; a<3; ++a) {
          uh[a] = tr.Si[a][0]*u0 + tr.Si[a][1]*u1 + tr.Si[a][2]*u2;
        }
      };
      // metric at a particle in the triad of the cell (nrpic::CollOwnMetric)
      auto own_metric = [&](const int p, nrpic::CollOwnMetric &om) {
        om.alp = pmt(0,p);
        om.b[0] = pmt(1,p); om.b[1] = pmt(2,p); om.b[2] = pmt(3,p);
        om.g[0][0] = pmt(4,p); om.g[0][1] = pmt(5,p); om.g[0][2] = pmt(6,p);
        om.g[1][1] = pmt(7,p); om.g[1][2] = pmt(8,p); om.g[2][2] = pmt(9,p);
        om.g[1][0] = om.g[0][1]; om.g[2][0] = om.g[0][2]; om.g[2][1] = om.g[1][2];
      };
      if (own) {
        for (int q=0; q<n; ++q) {
          const int p = lst(b+q);
          // b_(m) = e^(m)_i beta^i,  g_(mn) = e^(m)_i e^(n)_j gamma^ij,  e^(m)_i = S[i][m]
          const Real bt[3] = {pmt(1,p), pmt(2,p), pmt(3,p)};
          const Real gi[3][3] = {{pmt(4,p), pmt(5,p), pmt(6,p)},
                                 {pmt(5,p), pmt(7,p), pmt(8,p)},
                                 {pmt(6,p), pmt(8,p), pmt(9,p)}};
          Real t[3][3];
          for (int i=0; i<3; ++i) {
            for (int a=0; a<3; ++a) {
              t[i][a] = gi[i][0]*tr.S[0][a] + gi[i][1]*tr.S[1][a] + gi[i][2]*tr.S[2][a];
            }
          }
          for (int a=0; a<3; ++a) {
            pmt(1+a,p) = tr.S[0][a]*bt[0] + tr.S[1][a]*bt[1] + tr.S[2][a]*bt[2];
          }
          int row = 4;
          for (int a=0; a<3; ++a) {
            for (int bb=a; bb<3; ++bb) {
              pmt(row,p) = tr.S[0][a]*t[0][bb] + tr.S[1][a]*t[1][bb] + tr.S[2][a]*t[2][bb];
              ++row;
            }
          }
          if (budget_cells) {
            nrpic::CollOwnMetric om;
            own_metric(p, om);
            Real uh[3], vv[3];
            to_triad(p, uh);
            const Real hk = nrpic::CollEnergy(om, uh, vv);
            Real bu = 0.0;
            for (int a=0; a<3; ++a) { bu += om.b[a]*uh[a]; }
            pmt(10,p) = (hk + bu)/om.alp;      // W - 1
            pmt(11,p) = hk;                    // alpha (W - 1) - beta^i u_i
          }
        }
      }
      // order of the cell: by (pairing word, tag)
      auto less = [&](const int i, const int j) {
        const std::uint64_t ki = skey(b+i), kj = skey(b+j);
        if (ki != kj) return (ki < kj);
        return (pi(PTAG,lst(b+i)) < pi(PTAG,lst(b+j)));
      };
      auto swap = [&](const int i, const int j) {
        const std::uint64_t kt = skey(b+i);
        skey(b+i) = skey(b+j);
        skey(b+j) = kt;
        const int lt = lst(b+i);
        lst(b+i) = lst(b+j);
        lst(b+j) = lt;
      };

      int nsub = 0;
      if (n >= 2 && sigma0 > 0.0) {
        ls.n_cells += 1;
        // P = fac sigma_m M_max v_Mol for a full step
        const Real fac = static_cast<Real>(n - 1)*dtau/vol;
        bool use_ap_aw = (coll_mode == 1);
        if (!use_ap_aw) {
          Real vbound = 2.0;
          if (!conservative) {
            Real v1 = 0.0, v2 = 0.0;
            for (int q=0; q<n; ++q) {
              Real uh[3];
              to_triad(lst(b+q), uh);
              const Real u2 = uh[0]*uh[0] + uh[1]*uh[1] + uh[2]*uh[2];
              const Real v = sqrt(u2/(1.0 + u2));
              if (v > v1) {
                v2 = v1;
                v1 = v;
              } else if (v > v2) {
                v2 = v;
              }
            }
            vbound = fmin(v1 + v2, 2.0);
          }
          const Real rn = ceil(fac*nrpic::CollSigmaMax(model, sigma0, sigw)*mcell*vbound
                               /pmax);
          nsub = 1;
          if (!(rn < static_cast<Real>(nsub_max))) {
            nsub = nsub_max;
          } else if (rn > 1.0) {
            nsub = static_cast<int>(rn);
          }
          if (coll_mode == 2 && nsub > hybrid_nsub_thresh) {
            use_ap_aw = true;
          }
        }

        if (use_ap_aw) {
          // GPU-native Asymptotic-Preserving Max-Entropy Juttner Anderson-Witting / BGK
          // O(1) cost across arbitrary sigma/m -> inf, exact 1e-15 4-momentum conservation!
          nsub = 1;
          for (int q=0; q<n; ++q) {
            Real uh[3];
            to_triad(lst(b+q), uh);
            qbuf(b+q, 0) = uh[0];
            qbuf(b+q, 1) = uh[1];
            qbuf(b+q, 2) = uh[2];
          }
          const nrpic::boltzmann::CellApAwStats apst =
              nrpic::boltzmann::ParticleCellApAwStepT(
                  n, alp, dt, vol, sigma0, model, sigw, aw_c_factor,
                  seed, st_aw, step,
                  [&](int q) { return pr(IPM, lst(b+q)); },
                  [&](int q) { return static_cast<std::uint64_t>(pi(PTAG, lst(b+q))); },
                  [&](int q, Real v[3]) {
                    v[0] = qbuf(b+q, 0); v[1] = qbuf(b+q, 1); v[2] = qbuf(b+q, 2);
                  },
                  [&](int q, const Real v[3]) {
                    qbuf(b+q, 0) = v[0]; qbuf(b+q, 1) = v[1]; qbuf(b+q, 2) = v[2];
                  },
                  [&](int q, Real v[3]) {
                    to_triad(lst(b+q), v);
                  });
          ls.n_ap_cells += 1;
          ls.n_tested += n;
          ls.sum_p += apst.mean_pcoll * static_cast<Real>(n);
          ls.max_p = fmax(ls.max_p, apst.max_pcoll);
          if (apst.projected && apst.n_coll > 0) {
            for (int q=0; q<n; ++q) {
              const int p = lst(b+q);
              const Real q0 = qbuf(b+q, 0), q1 = qbuf(b+q, 1), q2 = qbuf(b+q, 2);
              pr(IPVX, p) = tr.S[0][0]*q0 + tr.S[0][1]*q1 + tr.S[0][2]*q2;
              pr(IPVY, p) = tr.S[1][0]*q0 + tr.S[1][1]*q1 + tr.S[1][2]*q2;
              pr(IPVZ, p) = tr.S[2][0]*q0 + tr.S[2][1]*q1 + tr.S[2][2]*q2;
              if (dump) { dint(1, p) += 1; }
            }
            ls.n_coll += apst.n_coll;
            ls.n_upd  += n;
            ls.de     += apst.de;
            ls.abs_de += fabs(apst.de);
            Real dpm = 0.0;
            for (int a=0; a<3; ++a) {
              ls.dp[a] += apst.dp[a];
              dpm = fmax(dpm, fabs(apst.dp[a]));
            }
            ls.abs_dp += dpm;
            ls.sum_dS += apst.dS_cell;
            ls.min_dS = (apst.dS_cell < ls.min_dS) ? apst.dS_cell : ls.min_dS;
            ls.max_rel_dE = fmax(ls.max_rel_dE, apst.rel_dE);
            ls.max_rel_dP = fmax(ls.max_rel_dP, apst.rel_dP);
          }
          ls.sum_nsub += 1;
          ls.max_nsub = (1 > ls.max_nsub) ? 1 : ls.max_nsub;
        } else {
        const Real wsub = 1.0/static_cast<Real>(nsub);
        for (int s=0; s<nsub; ++s) {
          const std::uint64_t draw = static_cast<std::uint64_t>(s);
          for (int q=0; q<n; ++q) {
            const rng::Key key{seed, st_pair,
                               static_cast<std::uint64_t>(pi(PTAG,lst(b+q))), step};
            skey(b+q) = rng::Bits(key, draw);
          }
          nrpic::CollHeapSort(n, less, swap);
          const int q0 = (n % 2 == 1) ? 3 : 0;      // odd: the first three form a triple

          // test of one pair and, if it collides, its scattering
          auto collide = [&](const int qa, const int qb, const Real wgt) {
            int pa = lst(b+qa), pb = lst(b+qb);
            if (pi(PTAG,pa) > pi(PTAG,pb)) {       // "a" is the particle with the
              const int pt = pa;                   // smaller tag
              pa = pb;
              pb = pt;
            }
            const std::uint64_t ta = static_cast<std::uint64_t>(pi(PTAG,pa));
            const std::uint64_t tb = static_cast<std::uint64_t>(pi(PTAG,pb));
            Real ua[3], ub[3], wa, wb;
            to_triad(pa, ua);
            to_triad(pb, ub);
            // coll_energy = particle: the pair is taken to the cell frame by the
            // transfer dl of momentum that makes equal coordinate velocities equal
            // momenta (nrpic::CollCentre); uat, ubt are its momenta there
            nrpic::CollOwnMetric oma, omb;
            Real dl[3] = {0.0, 0.0, 0.0};
            Real uat[3], ubt[3];
            Real g1;
            if (pmode) {
              own_metric(pa, oma);
              own_metric(pb, omb);
              nrpic::CollCentre(alp, oma, omb, ua, ub, dl);
              for (int a=0; a<3; ++a) {
                uat[a] = ua[a] - dl[a];
                ubt[a] = ub[a] + dl[a];
              }
              g1 = nrpic::CollGammaRelM1(uat, ubt, wa, wb);
            } else {
              g1 = nrpic::CollGammaRelM1(ua, ub, wa, wb);
            }
            const Real ma = pr(IPM,pa), mb = pr(IPM,pb);
            const Real mmx = fmax(ma, mb);
            const Real prob = wgt*fac*nrpic::CollSigma(model, sigma0, sigw, g1)*mmx
                              *nrpic::CollMoller(g1, wa, wb);
            ls.n_tested += 1;
            ls.sum_p += fmin(prob, 1.0);
            ls.sum_w += wgt*fac*sigma0*mmx;
            ls.max_p = fmax(ls.max_p, prob);
            if (prob > 1.0) { ls.n_trunc += 1; }
            double uu[4];
            rng::Uniform4(rng::Key{seed, st_acc, ta, step, tb}, draw, uu);
            if (!(uu[0] < prob)) return;
            double nh[3];
            rng::Direction(rng::Key{seed, st_dir, ta, step, tb}, draw, nh);
            Real uan[3], ubn[3];
            Real ha0 = 0.0, hb0 = 0.0;      // canonical energies before (per unit mass)
            if (pmode) {
              // relative momentum of the collision in the cell frame, then the new
              // momenta on the surface of constant canonical energy of the pair
              Real wv[3], ca[3], pt[3], va0[3], vb0[3], lam, res, df;
              nrpic::CollScatterRel(uat, ubt, wa, wb, g1, nh, wv);
              for (int a=0; a<3; ++a) {
                pt[a] = ua[a] + ub[a];
                ca[a] = 0.5*pt[a] + dl[a];
              }
              ha0 = nrpic::CollEnergy(oma, ua, va0);
              hb0 = nrpic::CollEnergy(omb, ub, vb0);
              if (!nrpic::CollEnergyRoot(oma, omb, pt, ca, wv, ha0 + hb0, uan, ubn, lam,
                                         res, df)) {
                ls.n_noroot += 1;
                return;
              }
              // detailed balance: the collision takes place with the probability
              // min(1, R), R the ratio of the reverse to the forward rate (third
              // uniform deviate of the acceptance key)
              Real uatn[3], ubtn[3], wan, wbn;
              for (int a=0; a<3; ++a) {
                uatn[a] = uan[a] - dl[a];
                ubtn[a] = ubn[a] + dl[a];
              }
              const Real g1n = nrpic::CollGammaRelM1(uatn, ubtn, wan, wbn);
              const Real qa[3] = {ua[0] - ca[0], ua[1] - ca[1], ua[2] - ca[2]};
              const Real dv[3] = {va0[0] - vb0[0], va0[1] - vb0[1], va0[2] - vb0[2]};
              const Real rbal = nrpic::CollBalance(
                  nrpic::CollSigma(model, sigma0, sigw, g1)*nrpic::CollMoller(g1, wa, wb),
                  g1, wa + wb, lam, df, qa, dv,
                  nrpic::CollSigma(model, sigma0, sigw, g1n)
                  *nrpic::CollMoller(g1n, wan, wbn), g1n, wan + wbn, pt);
              if (!(rbal >= 1.0) && !(uu[2] < rbal)) {
                ls.n_balance += 1;
                return;
              }
              ls.max_dlam = fmax(ls.max_dlam, fabs(lam - 1.0));
            } else {
              nrpic::CollScatter(ua, ub, wa, wb, g1, nh, uan, ubn);
            }
            // unequal rest masses of the macroparticles: the lighter one always takes
            // its new momentum, the heavier one with probability M_min/M_max
            bool upa = true, upb = true;
            if (nanbu && ma != mb) {
              const bool heavy_updates = (uu[1] < fmin(ma, mb)/mmx);
              if (ma > mb) { upa = heavy_updates; } else { upb = heavy_updates; }
            }
            // change of the energy and momentum of the pair (rounding for equal masses)
            Real e0, e1;
            if (pmode) {
              // canonical energies with the metric at each particle (kinetic part)
              Real vv[3];
              const Real ha1 = nrpic::CollEnergy(oma, uan, vv);
              const Real hb1 = nrpic::CollEnergy(omb, ubn, vv);
              e0 = ma*ha0 + mb*hb0;
              e1 = ma*(upa ? ha1 : ha0) + mb*(upb ? hb1 : hb0);
            } else {
              const Real wan = sqrt(1.0 + uan[0]*uan[0] + uan[1]*uan[1] + uan[2]*uan[2]);
              const Real wbn = sqrt(1.0 + ubn[0]*ubn[0] + ubn[1]*ubn[1] + ubn[2]*ubn[2]);
              e0 = ma*wa + mb*wb;
              e1 = ma*(upa ? wan : wa) + mb*(upb ? wbn : wb);
            }
            ls.de += (e1 - e0);
            ls.abs_de += fabs(e1 - e0);
            Real dpm = 0.0;
            for (int a=0; a<3; ++a) {
              const Real p0 = ma*ua[a] + mb*ub[a];
              const Real p1 = ma*(upa ? uan[a] : ua[a]) + mb*(upb ? ubn[a] : ub[a]);
              ls.dp[a] += (p1 - p0);
              dpm = fmax(dpm, fabs(p1 - p0));
            }
            ls.abs_dp += dpm;
            // back to the coordinate components u_j = e^(m)_j u_(m)
            if (upa) {
              pr(IPVX,pa) = tr.S[0][0]*uan[0] + tr.S[0][1]*uan[1] + tr.S[0][2]*uan[2];
              pr(IPVY,pa) = tr.S[1][0]*uan[0] + tr.S[1][1]*uan[1] + tr.S[1][2]*uan[2];
              pr(IPVZ,pa) = tr.S[2][0]*uan[0] + tr.S[2][1]*uan[1] + tr.S[2][2]*uan[2];
              ls.n_upd += 1;
              if (dump) { dint(1,pa) += 1; }
            }
            if (upb) {
              pr(IPVX,pb) = tr.S[0][0]*ubn[0] + tr.S[0][1]*ubn[1] + tr.S[0][2]*ubn[2];
              pr(IPVY,pb) = tr.S[1][0]*ubn[0] + tr.S[1][1]*ubn[1] + tr.S[1][2]*ubn[2];
              pr(IPVZ,pb) = tr.S[2][0]*ubn[0] + tr.S[2][1]*ubn[1] + tr.S[2][2]*ubn[2];
              ls.n_upd += 1;
              if (dump) { dint(1,pb) += 1; }
            }
            ls.n_coll += 1;
          };

          if (q0 == 3) {
            collide(0, 1, 0.5*wsub);
            collide(1, 2, 0.5*wsub);
            collide(2, 0, 0.5*wsub);
          }
          for (int q=q0; q+1<n; q+=2) { collide(q, q+1, wsub); }
        }
        ls.sum_nsub += nsub;
        ls.max_nsub = (nsub > ls.max_nsub) ? nsub : ls.max_nsub;
        }
      }
      if (dump) {
        for (int q=0; q<n; ++q) { dint(0,lst(b+q)) = nsub; }
      }

      // energy and momentum of the cell after the step, in its frame
      for (int q=0; q<n; ++q) {
        const int p = lst(b+q);
        Real uh[3];
        to_triad(p, uh);
        const Real mp = pr(IPM,p);
        const Real mw = mp*sqrt(1.0 + uh[0]*uh[0] + uh[1]*uh[1] + uh[2]*uh[2]);
        ls.sum_mw += mw;
        if (pi(PSP,p) == 0) {
          ls.sum_mw0 += mw;
          ls.sum_m0 += mp;
        }
        ls.sum_mu[0] += mp*pr(IPVX,p);
        ls.sum_mu[1] += mp*pr(IPVY,p);
        ls.sum_mu[2] += mp*pr(IPVZ,p);
        if (budget_cells) {
          // energies with the metric at the particle and their change over the step
          nrpic::CollOwnMetric om;
          own_metric(p, om);
          Real vv[3];
          const Real hk = nrpic::CollEnergy(om, uh, vv);
          Real bu = 0.0;
          for (int a=0; a<3; ++a) { bu += om.b[a]*uh[a]; }
          const Real wm1 = (hk + bu)/om.alp;
          ls.e_part += mp*(1.0 + wm1);
          ls.de_part += mp*(wm1 - pmt(10,p));
          ls.h_part += mp*(om.alp + hk);
          ls.dh_part += mp*(hk - pmt(11,p));
        }
      }
    }, stats);

    if (budget && !budget_cells) {
      stats.e_part = CollEnergyAtParticles(np, prtcl_rdata, prtcl_idata, coll_cell,
                                           eproto, (nropt.metric == NrpicMetric::mesh),
                                           pmy_pack->pmb->mb_size, gids, nropt.metric,
                                           nropt.mass, nropt.spin, nropt.lattice_dx);
      stats.de_part = stats.e_part - e_before;
    }

    // ---- replay dump: the state before and after this collision step
    if (dump) {
      char number[32];
      std::snprintf(number, sizeof(number), ".coll_dump.%d.bin", pm->ncycle);
      const std::string fname = nr_basename + number;
      std::FILE *fp = std::fopen(fname.c_str(), "wb");
      if (fp == nullptr) CollFatal("cannot open " + fname);
      auto rh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_rdata);
      auto ih = Kokkos::create_mirror_view_and_copy(HostMemSpace(), prtcl_idata);
      auto ch = Kokkos::create_mirror_view_and_copy(HostMemSpace(), coll_cell);
      auto mh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), dmet);
      auto dh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), dint);
      auto oh = Kokkos::create_mirror_view_and_copy(HostMemSpace(), off);
      // version 2 (coll_energy present) adds the mode to the header and the metric at
      // every particle to its record
      const char *magic = coll.ext ? "NRPCOLD2" : "NRPCOLD1";
      const int nrec = coll.ext ? 28 : 18;
      const std::int64_t head_i[3] = {np, pm->ncycle, f};
      const double head_d[4] = {pm->dt, coll.sigma, coll.sigma_w, coll.pmax};
      const std::int64_t head_j[4] = {coll.model, coll.weights, coll.subcycle,
                                      coll.nsub_max};
      const std::uint64_t seed64 = coll.seed;
      const std::int64_t triad64 = nropt.triad;
      std::fwrite(magic, 1, 8, fp);
      std::fwrite(head_i, sizeof(std::int64_t), 3, fp);
      std::fwrite(head_d, sizeof(double), 4, fp);
      std::fwrite(head_j, sizeof(std::int64_t), 4, fp);
      std::fwrite(&seed64, sizeof(std::uint64_t), 1, fp);
      std::fwrite(&triad64, sizeof(std::int64_t), 1, fp);
      if (coll.ext) {
        const std::int64_t head_e[2] = {coll.energy, own ? 1 : 0};
        std::fwrite(head_e, sizeof(std::int64_t), 2, fp);
      }
      std::vector<double> buf(static_cast<size_t>(nrec)*static_cast<size_t>(np));
      std::vector<std::int32_t> ibuf(7*static_cast<size_t>(np));
      for (int p=0; p<np; ++p) {
        double *r = &buf[static_cast<size_t>(nrec)*static_cast<size_t>(p)];
        if (coll.ext) {
          for (int v=0; v<10; ++v) {
            r[18+v] = (own && ch(p) >= 0) ? pmet_raw(v,p) : 0.0;
          }
        }
        std::int32_t *q = &ibuf[7*static_cast<size_t>(p)];
        r[0] = rbefore(IPX,p);  r[1] = rbefore(IPY,p);  r[2] = rbefore(IPZ,p);
        r[3] = rbefore(IPVX,p); r[4] = rbefore(IPVY,p); r[5] = rbefore(IPVZ,p);
        r[6] = rh(IPVX,p);      r[7] = rh(IPVY,p);      r[8] = rh(IPVZ,p);
        r[9] = rh(IPM,p);
        q[0] = ih(PTAG,p);
        const int c = ch(p);
        if (c < 0) {
          for (int v=0; v<8; ++v) { r[10+v] = 0.0; }
          q[1] = -1; q[2] = 0; q[3] = 0; q[4] = 0; q[5] = 0; q[6] = 0;
        } else {
          for (int v=0; v<8; ++v) { r[10+v] = mh(v,p); }
          const int m = c/(nc3*nc2*nc1);
          int rem = c - m*(nc3*nc2*nc1);
          const int kc = rem/(nc2*nc1);
          rem -= kc*(nc2*nc1);
          const int jc = rem/nc1;
          const int icx = rem - jc*nc1;
          q[1] = static_cast<std::int32_t>(oh(m,3));
          q[2] = static_cast<std::int32_t>(oh(m,0)/f + icx);
          q[3] = static_cast<std::int32_t>(oh(m,1)/f + jc);
          q[4] = static_cast<std::int32_t>(oh(m,2)/f + kc);
          q[5] = dh(0,p);
          q[6] = dh(1,p);
        }
      }
      std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
      std::fwrite(ibuf.data(), sizeof(std::int32_t), ibuf.size(), fp);
      std::fclose(fp);
    }
  }

  // MPI global reduction across all ranks (enables exact 8-GPU MPI SIDM/AP-AW parity)
  CollMpiReduceStats(stats);
  coll_last_dS = stats.sum_dS;
  coll_min_cell_dS = (stats.n_ap_cells > 0) ? stats.min_dS : 0.0;
  coll_max_rel_dE = stats.max_rel_dE;
  coll_max_rel_dP = stats.max_rel_dP;

  // record of the step; a new run starts a new file, a restarted run appends
  if (write_hist && (!nr_multirank || global_variable::my_rank == 0)) {
    const bool fresh = (pm->ncycle == 0);
    const bool record = (ncyc % coll.hist_dcycle == 0);
    if (fresh || record) {
      CollWriteHistory(nr_basename + ".coll.hst", fresh, record, pm->time + pm->dt, ncyc,
                       stats, coll.ext, coll.coll_mode != 0);
    }
  }
  return TaskStatus::complete;
}

} // namespace particles
