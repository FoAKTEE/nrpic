//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_mpi.cpp
//! \brief The scalar field and its stochastic sources on several MPI ranks, and the
//! option <scalar_field> box_sums (design and tests: tracks/core/JOURNAL-sf-mpi.md;
//! interface text: tracks/core/interfaces/sf_mpi.md).
//!
//! A run on N ranks is the computation of one rank: the same MeshBlocks, the same keys of
//! the random numbers, the same arithmetic in every cell.  The synthesis of the stochastic
//! fields is local to a MeshBlock (sums over the global set of wave vectors with tables
//! built from the global cell index), and the mode tables, the amplitudes and the lockstep
//! data are formed by every rank for itself from the same inputs (MpiLockstepSame checks
//! that they are the same).  What needs the other ranks:
//!  - sums over the cells of the whole mesh (box means of the background, history
//!    columns): formed in a fixed nested order, cells of a row, rows of a plane, planes of
//!    a MeshBlock, MeshBlocks in their global order (scalar_field_sums.hpp), so that a sum
//!    does not depend on the number of ranks.  <scalar_field> box_sums = ordered selects
//!    this order on one rank too (the reference of a byte comparison between rank counts);
//!    legacy, the default of one rank, is the reduction of the releases up to core-v0.13
//!    and keeps their bytes.  Several ranks always use ordered.
//!  - files: one file per kind as on one rank.  Text records are written by rank 0.  In a
//!    dump the ranks other than 0 write their MeshBlocks through the unchanged writer into
//!    memory and hand the bytes to rank 0, which appends them in the order of the ranks
//!    (MpiFileOpen, MpiFileMark, MpiFileClose); the restart file <rst>.sf keeps the layout
//!    NRSFRST1 with the MeshBlocks of all ranks (MpiWriteRestart), and every rank reads its
//!    own MeshBlocks from it (MpiReadRestart), whatever number of ranks wrote it.
//! Not ported, stopped with a message in MpiInit or where the option is read: kicks
//! consistent at second order (noise_kick_consistent), the mode equation on the mesh
//! (noise_mode_eq = mesh, noise_level = 2), refined meshes.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "scalar_field/scalar_field.hpp"
#include "scalar_field/scalar_field_sums.hpp"

namespace scalarfield {

namespace {
void MpiFatal(const std::string &msg) {
  if (global_variable::my_rank == 0) {
    std::cout << "### FATAL ERROR in scalar_field_mpi.cpp" << std::endl << msg
              << std::endl;
  }
#if MPI_PARALLEL_ENABLED
  if (global_variable::nranks > 1) { MPI_Abort(MPI_COMM_WORLD, EXIT_FAILURE); }
#endif
  std::exit(EXIT_FAILURE);
}

#if MPI_PARALLEL_ENABLED
constexpr int kTagBytes = 7301;
constexpr std::size_t kChunk = static_cast<std::size_t>(1) << 28;
#endif

//! n bytes of this rank to rank 0 (the length first, then pieces of at most 2^28 bytes)
void SendBytes(const char *p, const std::size_t n) {
#if MPI_PARALLEL_ENABLED
  long long len = static_cast<long long>(n);
  MPI_Send(&len, 1, MPI_LONG_LONG, 0, kTagBytes, MPI_COMM_WORLD);
  for (std::size_t o=0; o<n; o+=kChunk) {
    const int c = static_cast<int>(std::min(kChunk, n - o));
    MPI_Send(p + o, c, MPI_BYTE, 0, kTagBytes, MPI_COMM_WORLD);
  }
#else
  (void) p; (void) n;
#endif
}

//! rank 0: the bytes of every other rank, in the order of the ranks, appended to fp
void ReceiveBytes(std::FILE *fp) {
#if MPI_PARALLEL_ENABLED
  std::vector<char> buf;
  for (int r=1; r<global_variable::nranks; ++r) {
    long long len = 0;
    MPI_Recv(&len, 1, MPI_LONG_LONG, r, kTagBytes, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    const std::size_t n = static_cast<std::size_t>(len);
    if (buf.size() < std::min(kChunk, n)) { buf.resize(std::min(kChunk, n)); }
    for (std::size_t o=0; o<n; o+=kChunk) {
      const int c = static_cast<int>(std::min(kChunk, n - o));
      MPI_Recv(buf.data(), c, MPI_BYTE, r, kTagBytes, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
      if (std::fwrite(buf.data(), 1, static_cast<std::size_t>(c), fp)
          != static_cast<std::size_t>(c)) {
        MpiFatal("a file of the scalar field could not be written (rank 0, bytes of rank "
                 + std::to_string(r) + ")");
      }
    }
  }
#else
  (void) fp;
#endif
}
} // namespace

//----------------------------------------------------------------------------------------
//! \fn SfSumBlocks, SfMaxRanks (scalar_field_sums.hpp)

void SfSumBlocks(MeshBlockPack *pmbp, const int nv, const DvceArray2D<Real> &blk,
                 Real total[]) {
  const int nmb = pmbp->nmb_thispack;
  auto hb = Kokkos::create_mirror_view(blk);
  Kokkos::deep_copy(hb, blk);
  for (int n=0; n<nv; ++n) { total[n] = 0.0; }
#if MPI_PARALLEL_ENABLED
  if (global_variable::nranks > 1) {
    Mesh *pm = pmbp->pmesh;
    const int nt = pm->nmb_total;
    const int nr = global_variable::nranks;
    std::vector<Real> all(static_cast<std::size_t>(nt)*nv);
    std::vector<int> cnt(nr), dsp(nr);
    for (int r=0; r<nr; ++r) {
      cnt[r] = pm->nmb_eachrank[r]*nv;
      dsp[r] = pm->gids_eachrank[r]*nv;
    }
    MPI_Allgatherv(hb.data(), nmb*nv, MPI_ATHENA_REAL, all.data(), cnt.data(), dsp.data(),
                   MPI_ATHENA_REAL, MPI_COMM_WORLD);
    for (int g=0; g<nt; ++g) {
      for (int n=0; n<nv; ++n) { total[n] += all[static_cast<std::size_t>(g)*nv + n]; }
    }
    return;
  }
#endif
  for (int m=0; m<nmb; ++m) {
    for (int n=0; n<nv; ++n) { total[n] += hb(m,n); }
  }
}

void SfMaxRanks(Real *a, Real *b) {
#if MPI_PARALLEL_ENABLED
  if (global_variable::nranks > 1) {
    Real v[2] = {*a, *b};
    MPI_Allreduce(MPI_IN_PLACE, v, 2, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
    *a = v[0];
    *b = v[1];
  }
#else
  (void) a; (void) b;
#endif
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MpiInit
//! \brief the option box_sums (read only if the input has it) and the options that are
//! not ported to several ranks (end of the constructor)

void ScalarField::MpiInit(ParameterInput *pin) {
  Mesh *pm = pmy_pack->pmesh;
  const bool several = (global_variable::nranks > 1);
  sums_ordered = several;
  if (pin->DoesParameterExist("scalar_field", "box_sums")) {
    const std::string b = pin->GetString("scalar_field", "box_sums");
    if (b.compare("ordered") == 0) {
      sums_ordered = true;
    } else if (b.compare("legacy") == 0) {
      if (several) {
        MpiFatal("<scalar_field> box_sums = legacy is the reduction of one rank; several "
                 "MPI ranks form the sums over the mesh in the fixed order (leave the "
                 "option out, or box_sums = ordered)");
      }
    } else {
      MpiFatal("<scalar_field> box_sums = '" + b + "' not recognized (legacy, ordered)");
    }
  }
  if (!sums_ordered) return;
  const std::string who = several ? " on several MPI ranks"
                                  : " with <scalar_field> box_sums = ordered";
  if (kick2_on) {
    MpiFatal("<scalar_field> noise_kick_consistent is not built" + who + " (its transform "
             "holds the whole mesh in one array and its sums are those of one rank)");
  }
  if (nopt.on && nopt.mesh_r) {
    MpiFatal("<scalar_field> noise_mode_eq = mesh and noise_level = 2 are not built" + who
             + " (the projections of the mesh fields on the modes are sums of one rank)");
  }
  if (several && pm->multilevel) {
    MpiFatal("<scalar_field>: several MPI ranks need a uniform mesh (refined meshes have "
             "not been run on several ranks)");
  }
  if (global_variable::my_rank == 0) {
    std::cout << "ScalarField: box sums in the fixed order (rows, planes, MeshBlocks in "
              << "global order)" << (several ? ", " + std::to_string(global_variable::nranks)
                 + " MPI ranks, files written by rank 0" : std::string(", one rank"))
              << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::OrderedMeshMeans
//! \brief MeshMeans (scalar_field_io.cpp) with the sums in the fixed order

void ScalarField::OrderedMeshMeans(Real mean[8]) {
  auto &size = pmy_pack->pmb->mb_size;
  auto u0_ = u0;
  auto z0 = pmy_pack->pz4c->u0;
  const int ichi = z4c::Z4c::I_Z4C_CHI, ikh = z4c::Z4c::I_Z4C_KHAT;
  const int ith = z4c::Z4c::I_Z4C_THETA, ial = z4c::Z4c::I_Z4C_ALPHA;
  const int iphi = I_SF_PHI, ipi = I_SF_PI;
  Real tot[8];
  SfOrderedSums(pmy_pack, 8,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real v[]) {
    const Real vol = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3;
    const Real phi = u0_(m,iphi,k,j,i), pi = u0_(m,ipi,k,j,i);
    v[0] = vol*phi;
    v[1] = vol*pi;
    v[2] = vol*(z0(m,ikh,k,j,i) + 2.0*z0(m,ith,k,j,i));
    v[3] = vol*z0(m,ichi,k,j,i);
    v[4] = vol*z0(m,ial,k,j,i);
    v[5] = vol*phi*phi;
    v[6] = vol*pi*pi;
    v[7] = vol;
  }, tot);
  const Real vol = tot[7];
  for (int n=0; n<7; ++n) { mean[n] = tot[n]/vol; }
  mean[7] = vol;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::OrderedMultiMeans
//! \brief MultiMeans (scalar_field_multi.cpp) with the sums in the fixed order

void ScalarField::OrderedMultiMeans(Real mphi[], Real mpi[], Real rphi[], Real rpi[]) {
  auto &size = pmy_pack->pmb->mb_size;
  const int n = nfields;
  auto u0_ = u0;
  Real mean[2*kSfMaxFields + 1];
  for (int pass=0; pass<2; ++pass) {
    Real mp[kSfMaxFields], mq[kSfMaxFields];
    for (int f=0; f<kSfMaxFields; ++f) {
      mp[f] = (pass == 1 && f < n) ? mean[2*f] : 0.0;
      mq[f] = (pass == 1 && f < n) ? mean[2*f+1] : 0.0;
    }
    const Real p0 = mp[0], p1 = mp[1], p2 = mp[2], p3 = mp[3];
    const Real q0 = mq[0], q1 = mq[1], q2 = mq[2], q3 = mq[3];
    const bool second = (pass == 1);
    Real tot[2*kSfMaxFields + 1];
    SfOrderedSums(pmy_pack, 2*kSfMaxFields + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real v[]) {
      const Real vol = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3;
      const Real pm[kSfMaxFields] = {p0, p1, p2, p3};
      const Real qm[kSfMaxFields] = {q0, q1, q2, q3};
      for (int c=0; c<2*kSfMaxFields; ++c) { v[c] = 0.0; }
      for (int f=0; f<n; ++f) {
        const Real a = u0_(m,2*f,k,j,i) - pm[f], b = u0_(m,2*f+1,k,j,i) - qm[f];
        v[2*f] = second ? vol*a*a : vol*a;
        v[2*f+1] = second ? vol*b*b : vol*b;
      }
      v[2*kSfMaxFields] = vol;
    }, tot);
    const Real vol = tot[2*kSfMaxFields];
    for (int f=0; f<n; ++f) {
      if (pass == 0) {
        mean[2*f] = tot[2*f]/vol;
        mean[2*f+1] = tot[2*f+1]/vol;
        mphi[f] = mean[2*f];
        mpi[f] = mean[2*f+1];
      } else {
        rphi[f] = std::sqrt(tot[2*f]/vol);
        rpi[f] = std::sqrt(tot[2*f+1]/vol);
      }
    }
    if (rphi == nullptr) break;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::OrderedHistorySums
//! \brief the eight sums and the two maxima of WriteHistory (scalar_field_io.cpp: the
//! same expressions per cell) in the fixed order

void ScalarField::OrderedHistorySums(const Real mphi, const Real mpi, Real s[],
                                     Real &hmax, Real &mmax) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  auto u0_ = u0;
  auto z0 = pmy_pack->pz4c->u0;
  auto ucon = pmy_pack->pz4c->u_con;
  const int ikh = z4c::Z4c::I_Z4C_KHAT, ith = z4c::Z4c::I_Z4C_THETA;
  const int igxx = z4c::Z4c::I_Z4C_GXX, iaxx = z4c::Z4c::I_Z4C_AXX;
  const int icH = z4c::Z4c::I_CON_H, icM = z4c::Z4c::I_CON_M;
  const int iphi = I_SF_PHI, ipi = I_SF_PI;
  Tmunu *ptm = pmy_pack->ptmunu;
  const bool has_e = (ptm != nullptr);
  DvceArray5D<Real> utm;
  if (has_e) { utm = ptm->use_total ? ptm->u_tmunu_tot : ptm->u_tmunu; }
  const int ite = Tmunu::I_Tmunu_E;
  SfOrderedSums(pmy_pack, 8,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real v[]) {
    const Real vol = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3;
    const Real dphi = u0_(m,iphi,k,j,i) - mphi, dpi = u0_(m,ipi,k,j,i) - mpi;
    const Real ham = ucon(m,icH,k,j,i);
    const Real mom2 = ucon(m,icM,k,j,i);
    const Real theta = z0(m,ith,k,j,i);
    const Real trk = z0(m,ikh,k,j,i) + 2.0*theta;
    const Real en = has_e ? utm(m,ite,k,j,i) : 0.0;
    Real guu[6];
    const Real det = adm::SpatialDet(z0(m,igxx,k,j,i), z0(m,igxx+1,k,j,i),
                                     z0(m,igxx+2,k,j,i), z0(m,igxx+3,k,j,i),
                                     z0(m,igxx+4,k,j,i), z0(m,igxx+5,k,j,i));
    adm::SpatialInv(1.0/det, z0(m,igxx,k,j,i), z0(m,igxx+1,k,j,i), z0(m,igxx+2,k,j,i),
                    z0(m,igxx+3,k,j,i), z0(m,igxx+4,k,j,i), z0(m,igxx+5,k,j,i),
                    &guu[0], &guu[1], &guu[2], &guu[3], &guu[4], &guu[5]);
    const int sym[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    Real aa = 0.0;
    for (int a=0; a<3; ++a)
    for (int b=0; b<3; ++b)
    for (int c=0; c<3; ++c)
    for (int d=0; d<3; ++d) {
      aa += guu[sym[a][c]]*guu[sym[b][d]]*z0(m,iaxx+sym[a][b],k,j,i)
            *z0(m,iaxx+sym[c][d],k,j,i);
    }
    const Real k23 = (2.0/3.0)*trk*trk;
    const Real ricci = ham - k23 + aa + 16.0*M_PI*en;
    v[0] = vol*dphi*dphi;
    v[1] = vol*dpi*dpi;
    v[2] = vol*en;
    v[3] = vol*fabs(ham);
    v[4] = vol*ham*ham;
    v[5] = vol*mom2;
    v[6] = vol*theta*theta;
    v[7] = vol*(fabs(ricci) + k23 + fabs(aa) + 16.0*M_PI*fabs(en));
  }, s);
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmb = pmy_pack->nmb_thispack;
  Real lh = 0.0, lm = 0.0;
  Kokkos::parallel_reduce("sf_hist_max", Kokkos::MDRangePolicy<Kokkos::Rank<4>>(
      DevExeSpace(), {0, ks, js, is},
      {nmb, ks + indcs.nx3, js + indcs.nx2, is + indcs.nx1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &ah, Real &am) {
    ah = fmax(ah, fabs(ucon(m,icH,k,j,i)));
    am = fmax(am, ucon(m,icM,k,j,i));
  }, Kokkos::Max<Real>(lh), Kokkos::Max<Real>(lm));
  SfMaxRanks(&lh, &lm);
  hmax = lh;
  mmax = lm;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::OrderedConstraintSums
//! \brief the nine sums and the two maxima of WriteConstraintHistory
//! (scalar_field_diag.cpp: the same expressions per cell) in the fixed order

void ScalarField::OrderedConstraintSums(Real s[], Real &rhmax, Real &rmmax) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  auto ucon = pmy_pack->pz4c->u_con;
  auto mag = u_mag;
  const int icH = z4c::Z4c::I_CON_H, icMx = z4c::Z4c::I_CON_MX;
  SfOrderedSums(pmy_pack, 9,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real v[]) {
    const Real vol = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3;
    const Real ham = fabs(ucon(m,icH,k,j,i));
    Real mom2 = 0.0, dif2 = 0.0;
    for (int a=0; a<3; ++a) {
      const Real ma = ucon(m,icMx+a,k,j,i);
      const Real d = mag(m,2+a,k,j,i) - ma;
      mom2 += ma*ma;
      dif2 += d*d;
    }
    const Real mom = sqrt(mom2);
    const Real hmag = mag(m,0,k,j,i), mmag = mag(m,1,k,j,i);
    const Real rh = (hmag > 0.0) ? ham/hmag : 0.0;
    const Real rm = (mmag > 0.0) ? mom/mmag : 0.0;
    v[0] = vol*rh;
    v[1] = vol*rm;
    v[2] = vol*hmag;
    v[3] = vol*mmag;
    v[4] = vol*ham;
    v[5] = vol*mom;
    v[6] = vol*ham*ham;
    v[7] = vol*mom2;
    v[8] = vol*dif2;
  }, s);
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmb = pmy_pack->nmb_thispack;
  Real lh = 0.0, lm = 0.0;
  Kokkos::parallel_reduce("sf_con_max", Kokkos::MDRangePolicy<Kokkos::Rank<4>>(
      DevExeSpace(), {0, ks, js, is},
      {nmb, ks + indcs.nx3, js + indcs.nx2, is + indcs.nx1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &ah, Real &am) {
    const Real ham = fabs(ucon(m,icH,k,j,i));
    Real mom2 = 0.0;
    for (int a=0; a<3; ++a) {
      const Real ma = ucon(m,icMx+a,k,j,i);
      mom2 += ma*ma;
    }
    const Real mom = sqrt(mom2);
    const Real hmag = mag(m,0,k,j,i), mmag = mag(m,1,k,j,i);
    ah = fmax(ah, (hmag > 0.0) ? ham/hmag : 0.0);
    am = fmax(am, (mmag > 0.0) ? mom/mmag : 0.0);
  }, Kokkos::Max<Real>(lh), Kokkos::Max<Real>(lm));
  SfMaxRanks(&lh, &lm);
  rhmax = lh;
  rmmax = lm;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::OrderedSignedMeans
//! \brief ConstraintSignedMeans (scalar_field_diag.cpp) with the sums in the fixed order

void ScalarField::OrderedSignedMeans(Real out[7]) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  auto ucon = pmy_pack->pz4c->u_con;
  auto mag = u_mag;
  const int icH = z4c::Z4c::I_CON_H, icMx = z4c::Z4c::I_CON_MX;
  Real s1[5];
  SfOrderedSums(pmy_pack, 5,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real v[]) {
    const Real vol = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3;
    v[0] = vol;
    v[1] = vol*ucon(m,icH,k,j,i);
    for (int a=0; a<3; ++a) { v[2+a] = vol*ucon(m,icMx+a,k,j,i); }
  }, s1);
  const Real vtot = s1[0];
  const Real hbar = s1[1]/vtot;
  Real s2[2];
  SfOrderedSums(pmy_pack, 2,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real v[]) {
    const Real vol = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3;
    const Real hp = ucon(m,icH,k,j,i) - hbar;
    const Real hmag = mag(m,0,k,j,i);
    const Real r = (hmag > 0.0) ? fabs(hp)/hmag : 0.0;
    v[0] = vol*r;
    v[1] = vol*hp*hp;
  }, s2);
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmb = pmy_pack->nmb_thispack;
  Real rmax = 0.0, dummy = 0.0;
  Kokkos::parallel_reduce("sf_con_spread_max", Kokkos::MDRangePolicy<Kokkos::Rank<4>>(
      DevExeSpace(), {0, ks, js, is},
      {nmb, ks + indcs.nx3, js + indcs.nx2, is + indcs.nx1}),
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &lmax) {
    const Real hp = ucon(m,icH,k,j,i) - hbar;
    const Real hmag = mag(m,0,k,j,i);
    lmax = fmax(lmax, (hmag > 0.0) ? fabs(hp)/hmag : 0.0);
  }, Kokkos::Max<Real>(rmax));
  SfMaxRanks(&rmax, &dummy);
  out[0] = hbar;
  for (int a=0; a<3; ++a) { out[1+a] = s1[2+a]/vtot; }
  out[4] = s2[0]/vtot;
  out[5] = rmax;
  out[6] = std::sqrt(s2[1]/vtot);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::OrderedTensorSums
//! \brief the two sums of NoiseTensorHistory (scalar_field_noise_tensor.cpp: the same
//! expressions per cell) in the fixed order, and the number of cells of the whole mesh

void ScalarField::OrderedTensorSums(Real &sg, Real &sa, Real &ncell) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto z0 = pmy_pack->pz4c->u0;
  const int igxx = z4c::Z4c::I_Z4C_GXX, iaxx = z4c::Z4c::I_Z4C_AXX;
  Real s[2];
  SfOrderedSums(pmy_pack, 2,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real v[]) {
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
    v[0] = g2;
    v[1] = a2;
  }, s);
  sg = s[0];
  sa = s[1];
  ncell = static_cast<Real>(pm->nmb_total)*static_cast<Real>(indcs.nx1)
          *static_cast<Real>(indcs.nx2)*static_cast<Real>(indcs.nx3);
}

//----------------------------------------------------------------------------------------
//! \fn std::FILE *ScalarField::MpiFileOpen, MpiFileMark, MpiFileClose
//! \brief a binary file that holds the MeshBlocks of all ranks in their global order,
//! written by code that loops over the MeshBlocks of its own rank.  Open: rank 0 opens
//! the file, every other rank a stream into memory.  Mark: called behind the header, which
//! is the header of rank 0 (the other ranks drop what they have written up to the mark).
//! Close: rank 0 appends the bytes of the other ranks in the order of the ranks, which is
//! the global order of the MeshBlocks, and closes the file.  On one rank: fopen and fclose.

std::FILE *ScalarField::MpiFileOpen(const char *fname) {
  std::FILE *fp = nullptr;
  if (global_variable::my_rank == 0) {
    fp = std::fopen(fname, "wb");
  } else {
    mpi_mem = nullptr;
    mpi_mem_len = 0;
    mpi_mem_mark = 0;
    fp = open_memstream(&mpi_mem, &mpi_mem_len);
  }
  if (fp == nullptr) {
    std::cout << "### FATAL ERROR in scalar_field_mpi.cpp" << std::endl << "cannot open "
              << fname << " (rank " << global_variable::my_rank << ")" << std::endl;
#if MPI_PARALLEL_ENABLED
    if (global_variable::nranks > 1) { MPI_Abort(MPI_COMM_WORLD, EXIT_FAILURE); }
#endif
    std::exit(EXIT_FAILURE);
  }
  return fp;
}

void ScalarField::MpiFileMark(std::FILE *fp) {
  if (global_variable::my_rank == 0) return;
  std::fflush(fp);
  mpi_mem_mark = std::ftell(fp);
}

void ScalarField::MpiFileClose(std::FILE *fp) {
  if (global_variable::my_rank == 0) {
    if (global_variable::nranks > 1) { ReceiveBytes(fp); }
    std::fclose(fp);
    return;
  }
  std::fclose(fp);   // the memory holds everything written once the stream is closed
  const std::size_t mark = static_cast<std::size_t>(mpi_mem_mark);
  SendBytes(mpi_mem + mark, mpi_mem_len - mark);
  std::free(mpi_mem);
  mpi_mem = nullptr;
  mpi_mem_len = 0;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MpiWriteRestart
//! \brief several ranks: the file of WriteRestart (layout NRSFRST1, scalar_field_io.cpp)
//! with the MeshBlocks of all ranks in their global order; the first extent in the file
//! is the number of MeshBlocks of the whole mesh, as on one rank

void ScalarField::MpiWriteRestart(const std::string &fname) {
  Mesh *pm = pmy_pack->pmesh;
  auto hu = Kokkos::create_mirror_view(Kokkos::HostSpace(), u0);
  Kokkos::deep_copy(hu, u0);
  const std::size_t nblk = u0.extent(1)*u0.extent(2)*u0.extent(3)*u0.extent(4);
  const std::size_t nown = nblk*static_cast<std::size_t>(pmy_pack->nmb_thispack)
                           *sizeof(Real);
  if (global_variable::my_rank != 0) {
    SendBytes(reinterpret_cast<const char*>(hu.data()), nown);
    return;
  }
  std::FILE *fp = std::fopen(fname.c_str(), "wb");
  if (fp == nullptr) { MpiFatal("cannot open " + fname); }
  const char magic[8] = {'N', 'R', 'S', 'F', 'R', 'S', 'T', '1'};
  std::fwrite(magic, 1, 8, fp);
  std::int64_t dims[5];
  dims[0] = static_cast<std::int64_t>(pm->nmb_total);
  for (int d=1; d<5; ++d) { dims[d] = static_cast<std::int64_t>(u0.extent(d)); }
  std::fwrite(dims, sizeof(std::int64_t), 5, fp);
  std::fwrite(hu.data(), 1, nown, fp);
  ReceiveBytes(fp);
  const std::int64_t dn = dump_number;
  std::fwrite(&dn, sizeof(std::int64_t), 1, fp);
  const double dnext = dump_next_time;
  std::fwrite(&dnext, sizeof(double), 1, fp);
  const std::int64_t ny = static_cast<std::int64_t>(y0.size());
  std::fwrite(&ny, sizeof(std::int64_t), 1, fp);
  if (ny > 0) { std::fwrite(y0.data(), sizeof(Real), y0.size(), fp); }
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MpiReadRestart
//! \brief several ranks: every rank reads its own MeshBlocks and the lockstep data from
//! the file of WriteRestart or MpiWriteRestart, written on any number of ranks

void ScalarField::MpiReadRestart(const std::string &fname) {
  Mesh *pm = pmy_pack->pmesh;
  std::FILE *fp = std::fopen(fname.c_str(), "rb");
  if (fp == nullptr) { MpiFatal("cannot open " + fname); }
  char magic[9] = {0};
  if (std::fread(magic, 1, 8, fp) != 8 || std::strncmp(magic, "NRSFRST1", 8) != 0) {
    MpiFatal("bad magic in " + fname);
  }
  std::int64_t dims[5];
  if (std::fread(dims, sizeof(std::int64_t), 5, fp) != 5) {
    MpiFatal(fname + " truncated");
  }
  bool same = (dims[0] == static_cast<std::int64_t>(pm->nmb_total));
  for (int d=1; d<5; ++d) {
    if (dims[d] != static_cast<std::int64_t>(u0.extent(d))) { same = false; }
  }
  if (!same) {
    MpiFatal("the scalar field in " + fname + " does not have the extents of the mesh");
  }
  const std::size_t nblk = u0.extent(1)*u0.extent(2)*u0.extent(3)*u0.extent(4);
  const std::size_t nown = nblk*static_cast<std::size_t>(pmy_pack->nmb_thispack);
  const long head = 8 + 5*static_cast<long>(sizeof(std::int64_t));
  const long first = head + static_cast<long>(nblk*sizeof(Real))
                            *static_cast<long>(pmy_pack->gids);
  const long tail = head + static_cast<long>(nblk*sizeof(Real))
                           *static_cast<long>(pm->nmb_total);
  auto hu = Kokkos::create_mirror_view(Kokkos::HostSpace(), u0);
  Kokkos::deep_copy(hu, u0);
  if (std::fseek(fp, first, SEEK_SET) != 0 ||
      std::fread(hu.data(), sizeof(Real), nown, fp) != nown) {
    MpiFatal(fname + " truncated");
  }
  Kokkos::deep_copy(u0, hu);
  std::int64_t dn = 0, ny = 0;
  double dnext = 0.0;
  if (std::fseek(fp, tail, SEEK_SET) != 0 ||
      std::fread(&dn, sizeof(std::int64_t), 1, fp) != 1 ||
      std::fread(&dnext, sizeof(double), 1, fp) != 1 ||
      std::fread(&ny, sizeof(std::int64_t), 1, fp) != 1) {
    MpiFatal(fname + " truncated");
  }
  dump_number = static_cast<int>(dn);
  dump_next_time = dnext;
  if (ny != static_cast<std::int64_t>(y0.size())) {
    MpiFatal("the stochastic sources of " + fname + " do not match those of the input");
  }
  if (ny > 0 && std::fread(y0.data(), sizeof(Real), y0.size(), fp) != y0.size()) {
    MpiFatal(fname + " truncated");
  }
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MpiLockstepSame
//! \brief several ranks: stops the run when the lockstep data (host) are not the same
//! bits on every rank.  Every rank integrates them for itself from the same inputs; they
//! could differ only if the ranks ran different arithmetic (different processors or
//! libraries), and the stochastic fields of the ranks would then not be one realisation.

void ScalarField::MpiLockstepSame() {
#if MPI_PARALLEL_ENABLED
  if (global_variable::nranks == 1 || !noise_ready || lockstep_bad) return;
  const int ny = static_cast<int>(y0.size());
  if (ny == 0) return;
  std::vector<Real> lo(y0), hi(y0);
  MPI_Allreduce(MPI_IN_PLACE, lo.data(), ny, MPI_ATHENA_REAL, MPI_MIN, MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE, hi.data(), ny, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
  for (int n=0; n<ny; ++n) {
    if (lo[n] == hi[n]) continue;
    if (!std::isfinite(lo[n]) && !std::isfinite(hi[n])) continue;
    char buf[256];
    std::snprintf(buf, sizeof(buf), "entry %d of %d: %.17e to %.17e over the ranks", n, ny,
                  lo[n], hi[n]);
    MpiFatal(std::string("the lockstep data of the stochastic sources differ between the "
             "MPI ranks (") + buf + "): the ranks do not run the same arithmetic");
  }
#endif
}

} // namespace scalarfield
