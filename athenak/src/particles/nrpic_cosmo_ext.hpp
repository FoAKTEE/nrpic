#ifndef PARTICLES_NRPIC_COSMO_EXT_HPP_
#define PARTICLES_NRPIC_COSMO_EXT_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file nrpic_cosmo_ext.hpp
//! \brief Refined meshes in periodic cosmological runs of the NRPIC module:
//!   - the refinement function of the problem generator nrpic_cosmo and its criteria
//!     (particles/nrpic_refine.cpp, input block <particles_amr>),
//!   - the guard that stops a run whose fields are no longer finite
//!     (particles/nrpic_guard.cpp, input block <z4c_guard>),
//!   - helpers for periodic meshes shared by the horizon finder, the compact-object
//!     tracker and the diagnostics (mapping into the box, minimum image).
//! Everything here is read from the input only if the option is present, so that the
//! parameter dump of an existing input does not change.

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>

#include "athena.hpp"

class Mesh;
class MeshBlockPack;
class ParameterInput;

namespace nrpic {

//----------------------------------------------------------------------------------------
//! \fn PeriodicMap
//! \brief the coordinate x mapped into [xmin, xmin + len); the same arithmetic as
//! nrpic::WrapCoord, repeated here so that the spacetime solver does not include the
//! headers of the particle module.  A coordinate inside the interval is returned
//! unchanged, bit for bit.

KOKKOS_INLINE_FUNCTION
Real PeriodicMap(const Real x, const Real xmin, const Real len) {
  Real y = x;
  if (y < xmin) {
    y += len*ceil((xmin - y)/len);
  } else if (y >= xmin + len) {
    y -= len*floor((y - xmin)/len);
  }
  if (y >= xmin + len) { y = xmin; }      // rounding at the upper edge
  return y;
}

//----------------------------------------------------------------------------------------
//! \fn MinImage
//! \brief the separation d reduced to the nearest periodic image, in [-len/2, len/2]

KOKKOS_INLINE_FUNCTION
Real MinImage(const Real d, const Real len) {
  return d - len*floor(d/len + 0.5);
}

// ---- refinement of periodic cosmological runs (nrpic_refine.cpp) ----
//! reads <particles_amr>; called by the problem generator, also on restart (then it
//! reads the refinement counters written by CosmoRefineWriteRestart)
void CosmoRefineInit(ParameterInput *pin, Mesh *pm, bool restart);
//! the refinement function enrolled by nrpic_cosmo: the criteria of <z4c_amr>, then
//! those of <particles_amr>
void CosmoRefine(MeshBlockPack *pmbp);
//! writes the counters of the adaptive driver next to a mesh restart file (nrpic_cosmo
//! on an adaptive mesh only; otherwise nothing)
void CosmoRefineWriteRestart(Mesh *pm, const std::string &fname);
//! the driver notes each call of the adaptive driver (cycle), for the restart file
void CosmoRefineNoteCall(Mesh *pm);
//! true once after a restart whose file was written before the regrid of its cycle
bool CosmoRefineTakePending();

// ---- guard against non-finite fields (nrpic_guard.cpp) ----
//! reads <z4c_guard>; called once by the driver
void GuardInit(ParameterInput *pin, Mesh *pm);
//! true if the run must stop: the diagnostic has then been printed and written
bool GuardCheck(Mesh *pm);
//! exit status of the executable: 0, or kGuardStatus after a stop by the guard
int GuardExitStatus();
constexpr int kGuardStatus = 3;
//! true when the guard stops a run that is not finite (<z4c_guard> stop_nonfinite)
bool GuardStopsNonfinite();
//! a module whose state the guard does not see (the lockstep data of the stochastic
//! sources, scalar_field_lockstep.cpp) tells it that this state is not finite: the next
//! GuardCheck stops the run with this reason and prints the detail
void GuardTell(const std::string &reason, const std::string &detail);
// ---- its tests of the particle module (nrpic_depstate.cpp) ----
//! number of non-finite values in the deposited matter sources on this rank; first: the
//! first cell with one
std::int64_t GuardSourcesCount(Mesh *pm, int &first);
//! per source the number of non-finite values, and the sources of the cell `first`
void GuardSourcesReport(std::FILE *out, Mesh *pm, const int first);
//! true when more particles than <particles> badmetric_max were removed for want of a
//! finite Lorentz factor; count: how many were
bool GuardBadMetric(Mesh *pm, std::int64_t &count);

} // namespace nrpic
#endif // PARTICLES_NRPIC_COSMO_EXT_HPP_
