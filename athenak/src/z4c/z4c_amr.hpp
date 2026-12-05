//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================

#ifndef Z4C_Z4C_AMR_HPP_
#define Z4C_Z4C_AMR_HPP_

#include <string>
#include <vector>

#include "athena.hpp"

class ParameterInput;
class MeshBlockPack;

namespace z4c {
class Z4c;

//! \class Z4c_AMR
//  \brief managing AMR for Z4c simulations
class Z4c_AMR {
  enum RefinementMethod { Trivial, Tracker, Chi, dChi, Lohner, LapseRatio };

 public:
  explicit Z4c_AMR(ParameterInput *pin);
  ~Z4c_AMR() noexcept = default;

  void Refine(MeshBlockPack *pmbp);             // call the AMR method
  void RefineTracker(MeshBlockPack *pmbp);      // Refine based on trackers
  void RefineChiMin(MeshBlockPack *pmbp);       // Refine based on min{chi}
  void RefineDchiMax(MeshBlockPack *pmbp);      // Refine based on max{dchi}
  void RefineLohner(MeshBlockPack *pmbp);       // Refine based on the Lohner indicator
  void RefineLapseRatio(MeshBlockPack *pmbp);   // Refine based on min{alpha}/<alpha>
  void RefineRadii(MeshBlockPack *pmbp);        // Refine based on the radii

  RefinementMethod method;

  // Optinally set the minimum refinement level inside different radial shells
  std::vector<Real> radius;
  std::vector<int> reflevel;

  Real chi_thresh;     // chi threshold for chi refinement method
  Real dchi_thresh;    // dchi threshold for dchi refinement method
  // Lohner indicator of q = alpha psi^7: refine above lohner_refine, derefine below
  // lohner_derefine; lohner_eps weights the amplitude term of the denominator
  Real lohner_refine, lohner_derefine, lohner_eps;
  // method = lapse_ratio: a MeshBlock of level l-1 (0: root) is refined where min(alpha)
  // falls below lapse_ratio[l-1] times the coordinate-volume mean of alpha over the mesh,
  // and a MeshBlock of level l may be derefined where min(alpha) exceeds
  // (1 + lapse_hyst) lapse_ratio[l-1] times that mean.  The ladder is cut at max_level.
  std::vector<Real> lapse_ratio;
  Real lapse_hyst;
  int lapse_verbose;
};

} // namespace z4c
#endif // Z4C_Z4C_AMR_HPP_
