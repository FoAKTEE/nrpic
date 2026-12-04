#ifndef SCALAR_FIELD_SCALAR_FIELD_SUMS_HPP_
#define SCALAR_FIELD_SCALAR_FIELD_SUMS_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_sums.hpp
//! \brief Sums over the active cells of the whole mesh in a fixed nested order, for the
//! scalar field on several MPI ranks and for <scalar_field> box_sums = ordered
//! (scalar_field_mpi.cpp; tracks/core/interfaces/sf_mpi.md).
//!
//! Order of the additions: the cells of a row (x1), the rows of a plane (x2), the planes
//! of a MeshBlock (x3), then the MeshBlocks in their global order.  The first three are
//! sequential loops inside kernels over the rows, the planes and the MeshBlocks: no
//! reduction of the execution space takes part, so the order is the same on the serial
//! backend, with threads and on a card.  The sums of the MeshBlocks of every rank are
//! gathered and added by every rank in the same order (SfSumBlocks).  A sum therefore
//! does not depend on the number of ranks; it depends on the division of the mesh into
//! MeshBlocks, and it differs at rounding from the reduction over all cells that one rank
//! forms without the option.

#include "athena.hpp"
#include "mesh/mesh.hpp"

namespace scalarfield {

//! most sums one call can form
constexpr int kSfSumMax = 20;

//! total[n] = sum over the MeshBlocks of the whole mesh, in their global order, of
//! blk(m,n), the sums of the MeshBlocks of this rank (scalar_field_mpi.cpp)
void SfSumBlocks(MeshBlockPack *pmbp, const int nv, const DvceArray2D<Real> &blk,
                 Real total[]);

//! maxima over the ranks, in place (exact; nothing on one rank)
void SfMaxRanks(Real *a, Real *b);

//----------------------------------------------------------------------------------------
//! \fn SfOrderedSums
//! \brief total[0..nv-1] = sums over all active cells of the mesh of the nv values that
//! cell(m, k, j, i, v) writes into v[] for the cell (k, j, i with ghost offsets) of
//! MeshBlock m of this pack, in the order described at the top of this file.  cell is a
//! KOKKOS_LAMBDA; nv <= kSfSumMax.

template <typename CellFunc>
void SfOrderedSums(MeshBlockPack *pmbp, const int nv, const CellFunc &cell,
                   Real total[]) {
  auto &indcs = pmbp->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmbp->nmb_thispack;
  DvceArray4D<Real> rows("sf_sum_rows", nmb, nx3, nx2, nv);
  par_for("sf_sum_x1", DevExeSpace(), 0, nmb-1, 0, nx3-1, 0, nx2-1,
  KOKKOS_LAMBDA(const int m, const int k, const int j) {
    Real acc[kSfSumMax], v[kSfSumMax];
    for (int n=0; n<nv; ++n) { acc[n] = 0.0; }
    for (int i=0; i<nx1; ++i) {
      cell(m, k+ks, j+js, i+is, v);
      for (int n=0; n<nv; ++n) { acc[n] += v[n]; }
    }
    for (int n=0; n<nv; ++n) { rows(m,k,j,n) = acc[n]; }
  });
  DvceArray3D<Real> planes("sf_sum_planes", nmb, nx3, nv);
  par_for("sf_sum_x2", DevExeSpace(), 0, nmb-1, 0, nx3-1, 0, nv-1,
  KOKKOS_LAMBDA(const int m, const int k, const int n) {
    Real a = 0.0;
    for (int j=0; j<nx2; ++j) { a += rows(m,k,j,n); }
    planes(m,k,n) = a;
  });
  DvceArray2D<Real> blk("sf_sum_blocks", nmb, nv);
  par_for("sf_sum_x3", DevExeSpace(), 0, nmb-1, 0, nv-1,
  KOKKOS_LAMBDA(const int m, const int n) {
    Real a = 0.0;
    for (int k=0; k<nx3; ++k) { a += planes(m,k,n); }
    blk(m,n) = a;
  });
  SfSumBlocks(pmbp, nv, blk, total);
}

} // namespace scalarfield
#endif // SCALAR_FIELD_SCALAR_FIELD_SUMS_HPP_
