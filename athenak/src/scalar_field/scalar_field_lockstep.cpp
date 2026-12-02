//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_lockstep.cpp
//! \brief Test of the lockstep data of the stochastic sources (the vector y0 on the
//! host: time, background, mode functions, tensor block, mode matrices of several
//! fields).
//!
//! The lockstep data are integrated on the host inside the stages.  The guard of the
//! NRPIC module (particles/nrpic_guard.cpp) tests the fields of the mesh after a cycle
//! and does not see them: a background that had become not a number was read by the
//! next stage (and, with potential = table, indexed the table: a fault in every release
//! up to core-v0.12).  NoiseLockstepCheck is called by NoiseStage before the model is
//! evaluated at y0 and by NoiseUpdate when a new y0 has been formed.  When an entry is
//! not finite it prints one message and tells the guard, which stops the run at the end
//! of the cycle in its usual way (report, <basename>.guard.txt, the outputs once more,
//! exit status 3); for the rest of that cycle NoiseStage forms nothing new.
//!
//! The test belongs to <z4c_guard> stop_nonfinite (on by default): with it switched off
//! nothing is tested and nothing is told.  Entries that are a record only are not
//! tested: with noise_level 1 or 2 the Friedmann background of the lockstep data
//! (phi_b, Pi_b, ln a of every field; chi_b, K_b of noise_background_eq = evolved) is
//! integrated beside the box means and read by nothing.

#include <cmath>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "mesh/mesh.hpp"
#include "particles/nrpic_cosmo_ext.hpp"   // nrpic::GuardTell
#include "scalar_field/scalar_field.hpp"

namespace scalarfield {

//----------------------------------------------------------------------------------------
//! \fn bool ScalarField::NoiseLockstepCheck
//! \brief false when the lockstep data are not finite and the guard stops such runs

bool ScalarField::NoiseLockstepCheck(int stage) {
  if (lockstep_bad) return false;
  if (!nrpic::GuardStopsNonfinite()) return true;
  const int ny = static_cast<int>(y0.size());
  // records only (not tested): the Friedmann background beside the box means
  int rec0 = 0, rec1 = -1, rec2 = -1;
  if (nopt.model == kNoiseMS && nopt.bg_level != 0) {
    rec0 = 1;
    rec1 = (nfields > 1) ? 1 + 2*nfields : 3;
    if (nfields == 1 && nopt.bg_evolved) { rec2 = 4 + 4*nshell; }
  }
  int bad = -1;
  for (int n=0; n<ny; ++n) {
    if (n >= rec0 && n <= rec1) continue;
    if (rec2 >= 0 && (n == rec2 || n == rec2 + 1)) continue;
    if (!std::isfinite(y0[n])) { bad = n; break; }
  }
  if (bad < 0) return true;

  lockstep_bad = true;
  Mesh *pm = pmy_pack->pmesh;
  const char *what = (bad == 0) ? "time" : (bad == 1) ? "phi_b" : (bad == 2) ? "Pi_b"
                   : (bad == 3) ? "ln a" : "mode data";
  char buf[640];
  std::snprintf(buf, sizeof(buf),
                "entry %d of %d (%s) is %g at stage %d of the cycle that started at time "
                "%.15e, cycle %d; phi_b %.9e, Pi_b %.9e, ln a %.9e; last stage evaluated: "
                "H %.9e, a %.9e, eps1 %.9e, eps2 %.9e", bad, ny, what, y0[bad], stage,
                pm->time, pm->ncycle, (ny > 1) ? y0[1] : 0.0, (ny > 2) ? y0[2] : 0.0,
                (ny > 3) ? y0[3] : 0.0, stage_hub, stage_a, stage_eps1, stage_eps2);
  if (global_variable::my_rank == 0) {
    std::cout << std::endl << "### scalar field: the lockstep data of the stochastic "
              << "sources are not finite: " << buf << std::endl
              << "The guard stops the run at the end of this cycle; no further stage "
              << "evaluates the sources." << std::endl;
  }
  nrpic::GuardTell("the lockstep data of the stochastic sources of the scalar field "
                   "(host) are not finite", buf);
  return false;
}

} // namespace scalarfield
