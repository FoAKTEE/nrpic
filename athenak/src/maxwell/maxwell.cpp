//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell.cpp
//! \brief Constructor, task registration, RK integration, timestep, and coupling
//! helpers for the curved-spacetime 3+1 Maxwell module (namespace maxwell).

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <string>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "bvals/bvals.hpp"
#include "coordinates/adm.hpp"
#include "tasklist/numerical_relativity.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "maxwell/maxwell.hpp"

#if MPI_PARALLEL_ENABLED
#include <mpi.h>
#endif

namespace maxwell {

char const * const Maxwell::EM_names[Maxwell::nmaxwell] = {
  "maxwell_Ex", "maxwell_Ey", "maxwell_Ez",
  "maxwell_Bx", "maxwell_By", "maxwell_Bz",
  "maxwell_Psi", "maxwell_Phi"
};

char const * const Maxwell::EMJ_names[Maxwell::nemj] = {
  "maxwell_rhoQ", "maxwell_Jx", "maxwell_Jy", "maxwell_Jz"
};

char const * const Maxwell::EMDIV_names[Maxwell::nemdiv] = {
  "maxwell_divE", "maxwell_divB"
};

namespace {
void MaxFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in maxwell.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}
} // namespace

//----------------------------------------------------------------------------------------
// Constructor: parse options, validate stencils, allocate views & boundary buffers

Maxwell::Maxwell(MeshBlockPack *ppack, ParameterInput *pin) :
  u0("u0_maxwell", 1, 1, 1, 1, 1),
  u1("u1_maxwell", 1, 1, 1, 1, 1),
  u_rhs("u_rhs_maxwell", 1, 1, 1, 1, 1),
  u_old("u_old_maxwell", 1, 1, 1, 1, 1),
  coarse_u0("coarse_u0_maxwell", 1, 1, 1, 1, 1),
  u_j("u_j_maxwell", 1, 1, 1, 1, 1),
  coarse_u_j("coarse_u_j_maxwell", 1, 1, 1, 1, 1),
  u_aux("u_aux_maxwell", 1, 1, 1, 1, 1),
  u_div("u_div_maxwell", 1, 1, 1, 1, 1),
  e_face("e_fc_maxwell", 1, 1, 1, 1),
  b_face("b_fc_maxwell", 1, 1, 1, 1),
  e_face_1("e_fc1_maxwell", 1, 1, 1, 1),
  b_face_1("b_fc1_maxwell", 1, 1, 1, 1),
  e_face_old("e_fc_old_maxwell", 1, 1, 1, 1),
  b_face_old("b_fc_old_maxwell", 1, 1, 1, 1),
  j_face("j_fc_maxwell", 1, 1, 1, 1),
  coarse_e_face("ce_fc_maxwell", 1, 1, 1, 1),
  coarse_b_face("cb_fc_maxwell", 1, 1, 1, 1),
  efld_edge("efld_edge_maxwell", 1, 1, 1, 1),
  hfld_edge("hfld_edge_maxwell", 1, 1, 1, 1),
  dec_proj_work("dec_proj_work", 1, 1, 1, 1, 1),
  coarse_dec_proj("coarse_dec_proj", 1, 1, 1, 1, 1),
  pmy_pack(ppack) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int ng = indcs.ng;

  // ---- Parse <maxwell> run-time options
  bool mode_dec = false;
  if (pin->DoesParameterExist("maxwell", "mode")) {
    const std::string mstr = pin->GetString("maxwell", "mode");
    if (mstr == "dec" || mstr == "staggered" || mstr == "ct") {
      mode_dec = true;
    } else if (mstr != "collocated" && mstr != "cc") {
      MaxFatal("<maxwell> mode = '" + mstr + "' not recognized (collocated, dec)");
    }
  }
  if (mode_dec || pin->DoesParameterExist("maxwell", "dec_staggered")) {
    opt.dec_staggered = pin->GetOrAddBoolean("maxwell", "dec_staggered", mode_dec);
  }
  opt.couple = pin->GetOrAddBoolean("maxwell", "couple", pmy_pack->pz4c != nullptr);
  opt.evolve = pin->GetOrAddBoolean("maxwell", "evolve", true);
  opt.fd_order = pin->GetOrAddInteger("maxwell", "fd_order", 0);
  const Real default_diss = opt.dec_staggered
      ? static_cast<Real>(0.0)
      : ((pmy_pack->pz4c != nullptr) ? pmy_pack->pz4c->opt.diss : 0.0);
  opt.diss = pin->GetOrAddReal("maxwell", "diss", default_diss);
  opt.clean_e = pin->GetOrAddBoolean("maxwell", "clean_e", !opt.dec_staggered);
  opt.clean_b = pin->GetOrAddBoolean("maxwell", "clean_b", !opt.dec_staggered);
  opt.kappa_e = pin->GetOrAddReal("maxwell", "kappa_e", 1.0);
  opt.kappa_b = pin->GetOrAddReal("maxwell", "kappa_b", 1.0);
  opt.ch_speed = pin->GetOrAddReal("maxwell", "ch_speed", 1.0);
  opt.use_lie_shift = pin->GetOrAddBoolean("maxwell", "use_lie_shift", true);
  opt.sommerfeld = pin->GetOrAddBoolean("maxwell", "sommerfeld", true);
  opt.sommerfeld_power = pin->GetOrAddReal("maxwell", "sommerfeld_power", 2.0);
  opt.sommerfeld_power_psi = pin->GetOrAddReal("maxwell", "sommerfeld_power_psi", 1.0);
  opt.user_Sbc = pin->GetOrAddBoolean("maxwell", "user_Sbc", false);
  const int default_extrap =
      (pmy_pack->pz4c != nullptr) ? pmy_pack->pz4c->opt.extrap_order : 2;
  opt.extrap_order = pin->GetOrAddInteger("maxwell", "extrap_order", default_extrap);
  opt.ghost_falloff = pin->GetOrAddBoolean("maxwell", "ghost_falloff", false);
  opt.dt_lightspeed = pin->GetOrAddBoolean("maxwell", "dt_lightspeed", false);
  opt.excise_chi = pin->GetOrAddReal("maxwell", "excise_chi", 0.0);
  opt.hist_dcycle = pin->GetOrAddInteger("maxwell", "hist_dcycle", 1);
  opt.dump_dcycle = pin->GetOrAddInteger("maxwell", "dump_dcycle", 0);
  opt.dump_dt = pin->GetOrAddReal("maxwell", "dump_dt", -1.0);
  if (opt.dec_staggered) {
    opt.dec_project_init = pin->GetOrAddBoolean("maxwell", "dec_project_init", true);
    opt.dec_upwind = pin->GetOrAddReal("maxwell", "dec_upwind", 0.5);
    opt.dec_proj_iters = pin->GetOrAddInteger("maxwell", "dec_proj_iters", 600);
    opt.dec_proj_tol = pin->GetOrAddReal("maxwell", "dec_proj_tol", 1.0e-13);
  }
  basename = pin->GetString("job", "basename");

  // ---- Validate finite-difference and dissipation stencil orders
  if (ng < 1) {
    MaxFatal("<maxwell> requires at least nghost >= 1");
  }
  if (opt.fd_order == 0) {
    if (ng <= 2) {
      fd_ng = 2;
    } else if (ng == 3) {
      fd_ng = 3;
    } else {
      fd_ng = 4;
    }
  } else if (opt.fd_order == 2) {
    fd_ng = 2;
  } else if (opt.fd_order == 4) {
    if (ng < 2) {
      MaxFatal("<maxwell> fd_order = 4 requires nghost >= 2");
    }
    fd_ng = 3;
  } else if (opt.fd_order == 6) {
    if (ng < 3) {
      MaxFatal("<maxwell> fd_order = 6 requires nghost >= 3");
    }
    fd_ng = 4;
  } else {
    MaxFatal("<maxwell> fd_order must be 0 (auto), 2, 4, or 6");
  }

  if (opt.diss != 0.0) {
    if (ng < 2) {
      MaxFatal("<maxwell> Kreiss-Oliger dissipation (diss != 0) requires nghost >= 2");
    }
    diss_ng = std::min(ng, 4);
    diss = opt.diss * std::pow(2.0, -2.0 * diss_ng) * ((diss_ng % 2 == 0) ? -1.0 : 1.0);
  } else {
    diss_ng = std::max(2, std::min(ng, 4));
    diss = 0.0;
  }

  if (opt.extrap_order < 2 || opt.extrap_order > 4) {
    MaxFatal("<maxwell> extrap_order must be 2, 3, or 4");
  }

  // ---- Allocate device arrays
  const int nmb = std::max(ppack->nmb_thispack, pm->nmb_maxperrank);
  const int ncells1 = indcs.nx1 + 2 * ng;
  const int ncells2 = (indcs.nx2 > 1) ? (indcs.nx2 + 2 * ng) : 1;
  const int ncells3 = (indcs.nx3 > 1) ? (indcs.nx3 + 2 * ng) : 1;

  Kokkos::realloc(u0,    nmb, nmaxwell, ncells3, ncells2, ncells1);
  Kokkos::realloc(u1,    nmb, nmaxwell, ncells3, ncells2, ncells1);
  Kokkos::realloc(u_rhs, nmb, nmaxwell, ncells3, ncells2, ncells1);
  Kokkos::realloc(u_old, nmb, nmaxwell, ncells3, ncells2, ncells1);
  Kokkos::realloc(u_j,   nmb, nemj,     ncells3, ncells2, ncells1);
  Kokkos::realloc(u_aux, nmb, naux,     ncells3, ncells2, ncells1);
  Kokkos::realloc(u_div, nmb, nemdiv,   ncells3, ncells2, ncells1);

  Kokkos::deep_copy(DevExeSpace(), u0,    0.0);
  Kokkos::deep_copy(DevExeSpace(), u1,    0.0);
  Kokkos::deep_copy(DevExeSpace(), u_rhs, 0.0);
  Kokkos::deep_copy(DevExeSpace(), u_old, 0.0);
  Kokkos::deep_copy(DevExeSpace(), u_j,   0.0);
  Kokkos::deep_copy(DevExeSpace(), u_aux, 0.0);
  Kokkos::deep_copy(DevExeSpace(), u_div, 0.0);

  em.E_u.InitWithShallowSlice(u0, I_EM_EX, I_EM_EZ);
  em.B_u.InitWithShallowSlice(u0, I_EM_BX, I_EM_BZ);
  em.Psi.InitWithShallowSlice(u0, I_EM_PSI);
  em.Phi.InitWithShallowSlice(u0, I_EM_PHI);

  rhs.E_u.InitWithShallowSlice(u_rhs, I_EM_EX, I_EM_EZ);
  rhs.B_u.InitWithShallowSlice(u_rhs, I_EM_BX, I_EM_BZ);
  rhs.Psi.InitWithShallowSlice(u_rhs, I_EM_PSI);
  rhs.Phi.InitWithShallowSlice(u_rhs, I_EM_PHI);

  em_old.E_u.InitWithShallowSlice(u_old, I_EM_EX, I_EM_EZ);
  em_old.B_u.InitWithShallowSlice(u_old, I_EM_BX, I_EM_BZ);
  em_old.Psi.InitWithShallowSlice(u_old, I_EM_PSI);
  em_old.Phi.InitWithShallowSlice(u_old, I_EM_PHI);

  jsrc.rhoq.InitWithShallowSlice(u_j, I_EMJ_RHOQ);
  jsrc.J_u.InitWithShallowSlice(u_j, I_EMJ_JX, I_EMJ_JZ);

  if (pm->multilevel) {
    const int nccells1 = indcs.cnx1 + 2 * ng;
    const int nccells2 = (indcs.cnx2 > 1) ? (indcs.cnx2 + 2 * ng) : 1;
    const int nccells3 = (indcs.cnx3 > 1) ? (indcs.cnx3 + 2 * ng) : 1;
    Kokkos::realloc(coarse_u0,  nmb, nmaxwell, nccells3, nccells2, nccells1);
    Kokkos::realloc(coarse_u_j, nmb, nemj,     nccells3, nccells2, nccells1);
    Kokkos::deep_copy(DevExeSpace(), coarse_u0,  0.0);
    Kokkos::deep_copy(DevExeSpace(), coarse_u_j, 0.0);
  }

  // ---- Boundary communication buffers
  // Use Z4c high-order coarse/fine exchange in 3D when ng is 2 or 4; standard CC
  // buffers otherwise so 1D/2D and arbitrary ghost counts work cleanly.
  const bool use_z4c_bval = pm->three_d && (ng == 2 || ng == 4);
  pbval_u = new MeshBoundaryValuesCC(ppack, pin, use_z4c_bval);
  pbval_u->InitializeBuffers(nmaxwell);

  pbval_j = new MeshBoundaryValuesCC(ppack, pin, false);
  pbval_j->InitializeBuffers(nemj);

  if (opt.dec_staggered) {
    EnsureDecBuffers();
    pbval_e = new MeshBoundaryValuesFC(ppack, pin);
    pbval_e->InitializeBuffers(3);
    pbval_b = new MeshBoundaryValuesFC(ppack, pin);
    pbval_b->InitializeBuffers(3);
  }
}

//----------------------------------------------------------------------------------------
// Destructor

Maxwell::~Maxwell() {
  delete pbval_b;
  delete pbval_e;
  delete pbval_u;
  delete pbval_j;
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::QueueTasks
//! \brief Register Maxwell tasks into the NumericalRelativity TaskList.
//! Has zero hard dependencies on Z4c_* tasks so standalone Minkowski and static-ADM
//! (<adm> + <maxwell>, pz4c == nullptr) configurations run cleanly.

void Maxwell::QueueTasks() {
  using namespace numrel;  // NOLINT(build/namespaces)
  NumericalRelativity *pnr = pmy_pack->pnr;

  // Start task list (before_stagen)
  pnr->QueueTask(&Maxwell::InitRecv, this, Max_Recv, "Max_Recv", Task_Start);

  // Run task list (stagen)
  pnr->QueueTask(&Maxwell::CopyU, this, Max_CopyU, "Max_CopyU", Task_Run);
  pnr->QueueTask(&Maxwell::CalcRHS_, this, Max_CalcRHS, "Max_CalcRHS", Task_Run,
                 {Max_CopyU});
  pnr->QueueTask(&Maxwell::BoundaryRHS, this, Max_SomBC, "Max_SomBC", Task_Run,
                 {Max_CalcRHS});
  pnr->QueueTask(&Maxwell::SetTmunu, this, Max_SetTmunu, "Max_SetTmunu", Task_Run,
                 {Max_CopyU}, {MHD_SetTmunu, SF_SetTmunu});
  if (opt.dec_staggered) {
    pnr->QueueTask(&Maxwell::SendEdge, this, Max_SendEdge, "Max_SendEdge", Task_Run,
                   {Max_SomBC});
    pnr->QueueTask(&Maxwell::RecvEdge, this, Max_RecvEdge, "Max_RecvEdge", Task_Run,
                   {Max_SendEdge});
    pnr->QueueTask(&Maxwell::ExpRKUpdate, this, Max_ExplRK, "Max_ExplRK", Task_Run,
                   {Max_RecvEdge, Max_SetTmunu});
  } else {
    pnr->QueueTask(&Maxwell::ExpRKUpdate, this, Max_ExplRK, "Max_ExplRK", Task_Run,
                   {Max_SomBC, Max_SetTmunu});
  }
  pnr->QueueTask(&Maxwell::RestrictU, this, Max_RestU, "Max_RestU", Task_Run,
                 {Max_ExplRK});
  pnr->QueueTask(&Maxwell::SendU, this, Max_SendU, "Max_SendU", Task_Run, {Max_RestU});
  pnr->QueueTask(&Maxwell::RecvU, this, Max_RecvU, "Max_RecvU", Task_Run, {Max_SendU});
  pnr->QueueTask(&Maxwell::Prolongate, this, Max_Prolong, "Max_Prolong", Task_Run,
                 {Max_RecvU});
  pnr->QueueTask(&Maxwell::ApplyPhysicalBCs, this, Max_BCS, "Max_BCS", Task_Run,
                 {Max_Prolong});
  pnr->QueueTask(&Maxwell::NewTimeStep, this, Max_Newdt, "Max_Newdt", Task_Run,
                 {Max_BCS}, {Z4c_Z4c2ADM});

  // End task list (after_stagen)
  pnr->QueueTask(&Maxwell::ClearSend, this, Max_ClearS, "Max_ClearS", Task_End);
  pnr->QueueTask(&Maxwell::ClearRecv, this, Max_ClearR, "Max_ClearR", Task_End,
                 {Max_ClearS});
}

//----------------------------------------------------------------------------------------
// Communication and boundary tasks

TaskStatus Maxwell::InitRecv(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  fc_e_unpacked_ = false;
  fc_b_unpacked_ = false;
  cc_u_unpacked_ = false;
  edge_e_unpacked_ = false;
  edge_b_unpacked_ = false;
  TaskStatus ts = pbval_u->InitRecv(nmaxwell);
  if (ts != TaskStatus::complete || !opt.dec_staggered) return ts;
  ts = pbval_e->InitRecv(3);
  if (ts != TaskStatus::complete) return ts;
  ts = pbval_b->InitRecv(3);
  if (ts != TaskStatus::complete) return ts;
  if (stage >= 0) {
    ts = pbval_e->InitFluxRecv(3);
    if (ts != TaskStatus::complete) return ts;
    ts = pbval_b->InitFluxRecv(3);
    if (ts != TaskStatus::complete) return ts;
  }
  return TaskStatus::complete;
}

TaskStatus Maxwell::ClearRecv(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  TaskStatus ts = pbval_u->ClearRecv();
  if (ts != TaskStatus::complete || !opt.dec_staggered) return ts;
  ts = pbval_e->ClearRecv();
  if (ts != TaskStatus::complete) return ts;
  ts = pbval_b->ClearRecv();
  if (ts != TaskStatus::complete) return ts;
  if (stage >= 0) {
    ts = pbval_e->ClearFluxRecv();
    if (ts != TaskStatus::complete) return ts;
    ts = pbval_b->ClearFluxRecv();
    if (ts != TaskStatus::complete) return ts;
  }
  return TaskStatus::complete;
}

TaskStatus Maxwell::ClearSend(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  TaskStatus ts = pbval_u->ClearSend();
  if (ts != TaskStatus::complete || !opt.dec_staggered) return ts;
  ts = pbval_e->ClearSend();
  if (ts != TaskStatus::complete) return ts;
  ts = pbval_b->ClearSend();
  if (ts != TaskStatus::complete) return ts;
  if (stage >= 0) {
    ts = pbval_e->ClearFluxSend();
    if (ts != TaskStatus::complete) return ts;
    ts = pbval_b->ClearFluxSend();
    if (ts != TaskStatus::complete) return ts;
  }
  return TaskStatus::complete;
}

TaskStatus Maxwell::SendU(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  fc_e_unpacked_ = false;
  fc_b_unpacked_ = false;
  cc_u_unpacked_ = false;
  TaskStatus ts = pbval_u->PackAndSendCC(u0, coarse_u0);
  if (ts != TaskStatus::complete || !opt.dec_staggered) return ts;
  ts = pbval_e->PackAndSendFC(e_face, coarse_e_face);
  if (ts != TaskStatus::complete) return ts;
  return pbval_b->PackAndSendFC(b_face, coarse_b_face);
}

TaskStatus Maxwell::RecvU(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  if (!opt.dec_staggered) {
    return pbval_u->RecvAndUnpackCC(u0, coarse_u0);
  }
  if (!cc_u_unpacked_) {
    TaskStatus ts = pbval_u->RecvAndUnpackCC(u0, coarse_u0);
    if (ts != TaskStatus::complete) return ts;
    cc_u_unpacked_ = true;
  }
  if (!fc_e_unpacked_) {
    TaskStatus ts = pbval_e->RecvAndUnpackFC(e_face, coarse_e_face);
    if (ts != TaskStatus::complete) return ts;
    fc_e_unpacked_ = true;
  }
  if (!fc_b_unpacked_) {
    TaskStatus ts = pbval_b->RecvAndUnpackFC(b_face, coarse_b_face);
    if (ts != TaskStatus::complete) return ts;
    fc_b_unpacked_ = true;
  }
  return TaskStatus::complete;
}

TaskStatus Maxwell::RestrictU(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  Mesh *pm = pmy_pack->pmesh;
  if (pm->multilevel) {
    if (opt.dec_staggered) {
      pm->pmr->RestrictFC(e_face, coarse_e_face);
      pm->pmr->RestrictFC(b_face, coarse_b_face);
    }
    const bool use_z4c_bval = pm->three_d && (pm->mb_indcs.ng == 2 || pm->mb_indcs.ng == 4);
    pm->pmr->RestrictCC(u0, coarse_u0, use_z4c_bval);
  }
  return TaskStatus::complete;
}

TaskStatus Maxwell::Prolongate(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  Mesh *pm = pmy_pack->pmesh;
  if (pm->multilevel) {
    if (opt.dec_staggered) {
      pbval_e->FillCoarseInBndryFC(e_face, coarse_e_face);
      pbval_b->FillCoarseInBndryFC(b_face, coarse_b_face);
      if (!(pm->strictly_periodic)) {
        ApplyDecFaceBCs(coarse_e_face, coarse_b_face, true);
      }
      pbval_e->ProlongateFC(e_face, coarse_e_face);
      pbval_b->ProlongateFC(b_face, coarse_b_face);
    }
    const bool use_z4c_bval = pm->three_d && (pm->mb_indcs.ng == 2 || pm->mb_indcs.ng == 4);
    if (!use_z4c_bval) {
      pbval_u->FillCoarseInBndryCC(u0, coarse_u0, false);
    }
    if (!(pm->strictly_periodic)) {
      ApplyBCsToArray(coarse_u0, true);
    }
    pbval_u->ProlongateCC(u0, coarse_u0, use_z4c_bval);
  }
  return TaskStatus::complete;
}

TaskStatus Maxwell::ApplyPhysicalBCs(Driver *pdrive, int stage) {
  if (!opt.evolve && stage > 0) return TaskStatus::complete;
  Mesh *pm = pmy_pack->pmesh;
  if (opt.dec_staggered && dec_faces_initialized_) {
    if (!(pm->strictly_periodic)) {
      ApplyDecFaceBCs(e_face, b_face, false);
    }
    SyncCellFromFaces(false);
    if (!(pm->strictly_periodic) && pm->pgen != nullptr && pm->pgen->user_bcs) {
      (pm->pgen->user_bcs_func)(pm);
    }
    return TaskStatus::complete;
  }
  if (!(pm->strictly_periodic)) {
    ApplyBCsToArray(u0, false);
    if (pm->pgen != nullptr && pm->pgen->user_bcs) {
      (pm->pgen->user_bcs_func)(pm);
    }
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::CopyU
//! \brief Save u_old at stage == 1 (for particle pushers at t^n) and update RK register u1

TaskStatus Maxwell::CopyU(Driver *pdrive, int stage) {
  if (stage == 1) {
    SaveOldState();
  }
  if (!opt.evolve) return TaskStatus::complete;

  auto integrator = pdrive->integrator;
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  auto &u0_ = u0;
  auto &u1_ = u1;

  if (integrator == "rk4") {
    const Real delta = pdrive->delta[stage - 1];
    if (stage == 1) {
      Kokkos::deep_copy(DevExeSpace(), u1_, u0_);
      if (opt.dec_staggered) {
        Kokkos::deep_copy(DevExeSpace(), e_face_1.x1f, e_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), e_face_1.x2f, e_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), e_face_1.x3f, e_face.x3f);
        Kokkos::deep_copy(DevExeSpace(), b_face_1.x1f, b_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), b_face_1.x2f, b_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), b_face_1.x3f, b_face.x3f);
      }
    } else {
      par_for("maxwell_CopyU", DevExeSpace(), 0, nmb1, 0, nmaxwell - 1, ks, ke, js, je, is, ie,
      KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
        u1_(m, n, k, j, i) += delta * u0_(m, n, k, j, i);
      });
      if (opt.dec_staggered) {
        auto ef0 = e_face, ef1 = e_face_1;
        auto bf0 = b_face, bf1 = b_face_1;
        par_for("maxwell_dec_CopyU1", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          ef1.x1f(m, k, j, i) += delta * ef0.x1f(m, k, j, i);
          bf1.x1f(m, k, j, i) += delta * bf0.x1f(m, k, j, i);
        });
        par_for("maxwell_dec_CopyU2", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          ef1.x2f(m, k, j, i) += delta * ef0.x2f(m, k, j, i);
          bf1.x2f(m, k, j, i) += delta * bf0.x2f(m, k, j, i);
        });
        par_for("maxwell_dec_CopyU3", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
        KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
          ef1.x3f(m, k, j, i) += delta * ef0.x3f(m, k, j, i);
          bf1.x3f(m, k, j, i) += delta * bf0.x3f(m, k, j, i);
        });
      }
    }
  } else {
    if (stage == 1) {
      Kokkos::deep_copy(DevExeSpace(), u1_, u0_);
      if (opt.dec_staggered) {
        Kokkos::deep_copy(DevExeSpace(), e_face_1.x1f, e_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), e_face_1.x2f, e_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), e_face_1.x3f, e_face.x3f);
        Kokkos::deep_copy(DevExeSpace(), b_face_1.x1f, b_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), b_face_1.x2f, b_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), b_face_1.x3f, b_face.x3f);
      }
    }
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::CalcRHS_
//! \brief Dispatch constitutive pass, high-order FD RHS, and Kreiss-Oliger dissipation

TaskStatus Maxwell::CalcRHS_(Driver *pdrive, int stage) {
  if (!opt.evolve) return TaskStatus::complete;
  if (opt.dec_staggered) {
    ComputeDecEdges();
    return TaskStatus::complete;
  }

  ComputeConstitutive();
  switch (fd_ng) {
    case 2: CalcRHST<2>(pdrive, stage); break;
    case 3: CalcRHST<3>(pdrive, stage); break;
    case 4: CalcRHST<4>(pdrive, stage); break;
    default: MaxFatal("Invalid fd_ng in Maxwell::CalcRHS_"); break;
  }
  if (diss != 0.0) {
    switch (diss_ng) {
      case 2: AddDissipationT<2>(); break;
      case 3: AddDissipationT<3>(); break;
      case 4: AddDissipationT<4>(); break;
      default: MaxFatal("Invalid diss_ng in Maxwell::CalcRHS_"); break;
    }
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::BoundaryRHS
//! \brief Apply outgoing Sommerfeld RHS boundary condition on physical outflow faces

TaskStatus Maxwell::BoundaryRHS(Driver *pdrive, int stage) {
  if (!opt.evolve || !opt.sommerfeld) return TaskStatus::complete;
  if (opt.dec_staggered) {
    ApplyDecSommerfeldEdges();
    return TaskStatus::complete;
  }
  return MaxwellBoundaryRHS(pdrive, stage);
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::SetTmunu
//! \brief Assemble total stress-energy tensor (other matter + EM) into Tmunu::u_tmunu_tot

TaskStatus Maxwell::SetTmunu(Driver *pdrive, int stage) {
  if (opt.couple && pmy_pack->ptmunu != nullptr) {
    AssembleSources(true, pdrive, stage);
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::ExpRKUpdate
//! \brief Low-storage explicit Runge-Kutta update (matches Z4c::ExpRKUpdate)

TaskStatus Maxwell::ExpRKUpdate(Driver *pdriver, int stage) {
  if (!opt.evolve) return TaskStatus::complete;
  if (opt.dec_staggered) {
    UpdateDecFaces(pdriver, stage);
    SyncCellFromFaces(true);
    return TaskStatus::complete;
  }

  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;

  const Real gam0 = pdriver->gam0[stage - 1];
  const Real gam1 = pdriver->gam1[stage - 1];
  const Real beta_dt = (pdriver->beta[stage - 1]) * (pmy_pack->pmesh->dt);
  auto &u0_ = u0;
  auto &u1_ = u1;
  auto &u_rhs_ = u_rhs;
  const int nmb1 = pmy_pack->nmb_thispack - 1;

  par_for("maxwell_RK_update", DevExeSpace(),
          0, nmb1, 0, nmaxwell - 1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    u0_(m, n, k, j, i) = gam0 * u0_(m, n, k, j, i)
                       + gam1 * u1_(m, n, k, j, i)
                       + beta_dt * u_rhs_(m, n, k, j, i);
  });
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::NewTimeStep
//! \brief Compute CFL timestep limit for Maxwell evolution (optionally using local
//! curved-spacetime coordinate light speed and ch_speed).

TaskStatus Maxwell::NewTimeStep(Driver *pdriver, int stage) {
  if (pdriver != nullptr && stage != pdriver->nexp_stages) {
    return TaskStatus::complete;
  }

  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &mbsize = pmy_pack->pmb->mb_size;
  const int nmb = pmy_pack->nmb_thispack;
  const bool multi_d = pm->multi_d;
  const bool three_d = pm->three_d;
  const Real speed_scale = std::max(static_cast<Real>(1.0), std::fabs(opt.ch_speed));

  Real dt_geom = std::numeric_limits<float>::max();
  Kokkos::parallel_reduce("maxwell_dt_geom", Kokkos::RangePolicy<>(DevExeSpace(), 0, nmb),
  KOKKOS_LAMBDA(const int m, Real &min_dt) {
    Real d = mbsize.d_view(m).dx1;
    if (multi_d) d = fmin(d, mbsize.d_view(m).dx2);
    if (three_d) d = fmin(d, mbsize.d_view(m).dx3);
    min_dt = fmin(min_dt, d);
  }, Kokkos::Min<Real>(dt_geom));

  dtnew = dt_geom / speed_scale;

  if (opt.dt_lightspeed && (pmy_pack->pz4c != nullptr || pmy_pack->padm != nullptr)) {
    const int is = indcs.is, js = indcs.js, ks = indcs.ks;
    const int n1 = indcs.nx1, n2 = indcs.nx2, n3 = indcs.nx3;
    const int ncell = nmb * n3 * n2 * n1;
    const int nkji = n3 * n2 * n1;
    const int nji = n2 * n1;
    Real dtl = std::numeric_limits<float>::max();

    if (pmy_pack->pz4c != nullptr) {
      auto z4c = pmy_pack->pz4c->z4c;
      const Real expo = -4.0 / pmy_pack->pz4c->opt.chi_psi_power;
      Kokkos::parallel_reduce("maxwell_dt_light_z4c",
                              Kokkos::RangePolicy<>(DevExeSpace(), 0, ncell),
      KOKKOS_LAMBDA(const int idx, Real &min_dt) {
        const int m = idx / nkji;
        int rem = idx - m * nkji;
        const int k = rem / nji + ks;
        rem -= (k - ks) * nji;
        const int j = rem / n1 + js;
        const int i = rem - (j - js) * n1 + is;

        const Real gxx = z4c.g_dd(m, 0, 0, k, j, i);
        const Real gxy = z4c.g_dd(m, 0, 1, k, j, i);
        const Real gxz = z4c.g_dd(m, 0, 2, k, j, i);
        const Real gyy = z4c.g_dd(m, 1, 1, k, j, i);
        const Real gyz = z4c.g_dd(m, 1, 2, k, j, i);
        const Real gzz = z4c.g_dd(m, 2, 2, k, j, i);
        const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
        const Real chi = z4c.chi(m, k, j, i);
        const Real alp = z4c.alpha(m, k, j, i);
        if (!(det > 0.0) || !(chi > 0.0) || !Kokkos::isfinite(alp + chi + det)) return;

        const Real gi[3] = {
          (gyy * gzz - gyz * gyz) / det,
          (gxx * gzz - gxz * gxz) / det,
          (gxx * gyy - gxy * gxy) / det
        };
        const Real fac = speed_scale * fabs(alp) * sqrt(pow(chi, expo));
        const Real dx[3] = {
          mbsize.d_view(m).dx1, mbsize.d_view(m).dx2, mbsize.d_view(m).dx3
        };
        const int ndim = three_d ? 3 : (multi_d ? 2 : 1);
        for (int d = 0; d < ndim; ++d) {
          const Real c = fac * sqrt(fmax(gi[d], 0.0)) + fabs(z4c.beta_u(m, d, k, j, i));
          if (c > 0.0 && Kokkos::isfinite(c)) {
            min_dt = fmin(min_dt, dx[d] / c);
          }
        }
      }, Kokkos::Min<Real>(dtl));
    } else {
      auto adm_v = pmy_pack->padm->adm;
      Kokkos::parallel_reduce("maxwell_dt_light_adm",
                              Kokkos::RangePolicy<>(DevExeSpace(), 0, ncell),
      KOKKOS_LAMBDA(const int idx, Real &min_dt) {
        const int m = idx / nkji;
        int rem = idx - m * nkji;
        const int k = rem / nji + ks;
        rem -= (k - ks) * nji;
        const int j = rem / n1 + js;
        const int i = rem - (j - js) * n1 + is;

        const Real gxx = adm_v.g_dd(m, 0, 0, k, j, i);
        const Real gxy = adm_v.g_dd(m, 0, 1, k, j, i);
        const Real gxz = adm_v.g_dd(m, 0, 2, k, j, i);
        const Real gyy = adm_v.g_dd(m, 1, 1, k, j, i);
        const Real gyz = adm_v.g_dd(m, 1, 2, k, j, i);
        const Real gzz = adm_v.g_dd(m, 2, 2, k, j, i);
        const Real det = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
        const Real alp = adm_v.alpha(m, k, j, i);
        if (!(det > 0.0) || !Kokkos::isfinite(alp + det)) return;

        const Real gi[3] = {
          (gyy * gzz - gyz * gyz) / det,
          (gxx * gzz - gxz * gxz) / det,
          (gxx * gyy - gxy * gxy) / det
        };
        const Real fac = speed_scale * fabs(alp);
        const Real dx[3] = {
          mbsize.d_view(m).dx1, mbsize.d_view(m).dx2, mbsize.d_view(m).dx3
        };
        const int ndim = three_d ? 3 : (multi_d ? 2 : 1);
        for (int d = 0; d < ndim; ++d) {
          const Real c = fac * sqrt(fmax(gi[d], 0.0)) + fabs(adm_v.beta_u(m, d, k, j, i));
          if (c > 0.0 && Kokkos::isfinite(c)) {
            min_dt = fmin(min_dt, dx[d] / c);
          }
        }
      }, Kokkos::Min<Real>(dtl));
    }
    dtnew = std::min(dtnew, dtl);
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
//! \fn TaskStatus Maxwell::Diagnostics
//! \brief Post-step diagnostics (queued in after_timeintegrator after particle tasks)

TaskStatus Maxwell::Diagnostics(Driver *pdriver, int stage) {
  Mesh *pm = pmy_pack->pmesh;
  const Real time = pm->time + pm->dt;
  const int ncycle = pm->ncycle + 1;

  if (opt.hist_dcycle > 0 && ncycle % opt.hist_dcycle == 0) {
    WriteHistory(time, ncycle, false);
  } else {
    ComputeDiagnostics();
  }

  bool dump = (opt.dump_dcycle > 0 && ncycle % opt.dump_dcycle == 0);
  if (opt.dump_dt > 0.0 && time >= dump_next_time - 1.0e-12 * std::fabs(dump_next_time)) {
    dump = true;
    while (dump_next_time <= time * (1.0 + 1.0e-12)) {
      dump_next_time += opt.dump_dt;
    }
  }
  if (dump) {
    WriteDump(time);
  }
  return TaskStatus::complete;
}

//----------------------------------------------------------------------------------------
// Particle / pgen coupling helpers

void Maxwell::SaveOldState() {
  Kokkos::deep_copy(DevExeSpace(), u_old, u0);
  if (opt.dec_staggered) {
    EnsureDecBuffers();
    Kokkos::deep_copy(DevExeSpace(), e_face_old.x1f, e_face.x1f);
    Kokkos::deep_copy(DevExeSpace(), e_face_old.x2f, e_face.x2f);
    Kokkos::deep_copy(DevExeSpace(), e_face_old.x3f, e_face.x3f);
    Kokkos::deep_copy(DevExeSpace(), b_face_old.x1f, b_face.x1f);
    Kokkos::deep_copy(DevExeSpace(), b_face_old.x2f, b_face.x2f);
    Kokkos::deep_copy(DevExeSpace(), b_face_old.x3f, b_face.x3f);
  }
}

void Maxwell::ZeroCurrent() {
  Kokkos::deep_copy(DevExeSpace(), u_j, 0.0);
}

void Maxwell::ZeroCurrentOnly() {
  auto &u_j_ = u_j;
  const int nmb = pmy_pack->nmb_thispack;
  const int n3 = u_j.extent_int(2);
  const int n2 = u_j.extent_int(3);
  const int n1 = u_j.extent_int(4);
  par_for("maxwell_zero_J", DevExeSpace(),
          0, nmb - 1, I_EMJ_JX, I_EMJ_JZ, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
  KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
    u_j_(m, n, k, j, i) = 0.0;
  });
}

void Maxwell::ExchangeCurrentGhosts() {
  Mesh *pm = pmy_pack->pmesh;
  if (pm->multilevel) {
    pm->pmr->RestrictCC(u_j, coarse_u_j, false);
  }
  (void) pbval_j->InitRecv(nemj);
  (void) pbval_j->PackAndSendCC(u_j, coarse_u_j);
  (void) pbval_j->ClearSend();
  (void) pbval_j->ClearRecv();
  (void) pbval_j->RecvAndUnpackCC(u_j, coarse_u_j);
  if (pm->multilevel) {
    pbval_j->FillCoarseInBndryCC(u_j, coarse_u_j, false);
    pbval_j->ProlongateCC(u_j, coarse_u_j, false);
  }
}

void Maxwell::RefluxCurrentBoundary(DvceArray5D<Real> &bx1,
                                    DvceArray5D<Real> &bx2,
                                    DvceArray5D<Real> &bx3) {
  if (!pmy_pack->pmesh->multilevel) return;
  const int nvar = bx1.extent_int(1);
  (void) pbval_j->InitFluxRecv(nvar);
  (void) pbval_j->PackAndSendBndryFluxCC(bx1, bx2, bx3);
  (void) pbval_j->ClearFluxSend();
  (void) pbval_j->ClearFluxRecv();
  (void) pbval_j->RecvAndUnpackBndryFluxCC(bx1, bx2, bx3);
}

void Maxwell::ExchangeFieldGhosts() {
  Mesh *pm = pmy_pack->pmesh;
  if (opt.dec_staggered) {
    EnsureDecBuffers();
    const int cur_seq = pm->GetAMRLoadBalanceUpdateSeq();
    bool need_from_cc = false;
    if (!dec_faces_initialized_) {
      Real max_fb = 0.0;
      auto check_arr = [&](const DvceArray4D<Real> &a) {
        if (max_fb > 0.0) return;
        Real lmax = 0.0;
        const int sz = static_cast<int>(a.size());
        Kokkos::parallel_reduce("maxwell_dec_init_chk",
                                Kokkos::RangePolicy<>(DevExeSpace(), 0, sz),
        KOKKOS_LAMBDA(const int idx, Real &mval) {
          mval = fmax(mval, fabs(a.data()[idx]));
        }, Kokkos::Max<Real>(lmax));
        max_fb = std::max(max_fb, lmax);
      };
      check_arr(e_face.x1f); check_arr(e_face.x2f); check_arr(e_face.x3f);
      check_arr(b_face.x1f); check_arr(b_face.x2f); check_arr(b_face.x3f);
#if MPI_PARALLEL_ENABLED
      MPI_Allreduce(MPI_IN_PLACE, &max_fb, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif
      if (max_fb > 0.0) {
        dec_faces_initialized_ = true;
        // Ensure shared active faces populated directly by a pgen agree across ranks/AMR
        const bool saved_j = j_face_ready_;
        Kokkos::deep_copy(DevExeSpace(), j_face.x1f, e_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), j_face.x2f, e_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), j_face.x3f, e_face.x3f);
        SyncCurrentFaces();
        Kokkos::deep_copy(DevExeSpace(), e_face.x1f, j_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), e_face.x2f, j_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), e_face.x3f, j_face.x3f);

        Kokkos::deep_copy(DevExeSpace(), j_face.x1f, b_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), j_face.x2f, b_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), j_face.x3f, b_face.x3f);
        SyncCurrentFaces();
        Kokkos::deep_copy(DevExeSpace(), b_face.x1f, j_face.x1f);
        Kokkos::deep_copy(DevExeSpace(), b_face.x2f, j_face.x2f);
        Kokkos::deep_copy(DevExeSpace(), b_face.x3f, j_face.x3f);

        Kokkos::deep_copy(DevExeSpace(), j_face.x1f, 0.0);
        Kokkos::deep_copy(DevExeSpace(), j_face.x2f, 0.0);
        Kokkos::deep_copy(DevExeSpace(), j_face.x3f, 0.0);
        j_face_ready_ = saved_j;
      }
    } else if (pm->adaptive && cur_seq != dec_mesh_seq_) {
      need_from_cc = true;
    }

    if (need_from_cc) {
      const bool use_z4c_bval = pm->three_d && (pm->mb_indcs.ng == 2 || pm->mb_indcs.ng == 4);
      if (pm->multilevel) {
        pm->pmr->RestrictCC(u0, coarse_u0, use_z4c_bval);
      }
      (void) pbval_u->InitRecv(nmaxwell);
      (void) pbval_u->PackAndSendCC(u0, coarse_u0);
      (void) pbval_u->ClearSend();
      (void) pbval_u->ClearRecv();
      (void) pbval_u->RecvAndUnpackCC(u0, coarse_u0);
      if (pm->multilevel) {
        if (!use_z4c_bval) pbval_u->FillCoarseInBndryCC(u0, coarse_u0, false);
        if (!pm->strictly_periodic) ApplyBCsToArray(coarse_u0, true);
        pbval_u->ProlongateCC(u0, coarse_u0, use_z4c_bval);
      }
      if (!pm->strictly_periodic) ApplyBCsToArray(u0, false);
      InitDecFromCellCentered();
    }
    dec_mesh_seq_ = cur_seq;
  }

  (void) RestrictU(nullptr, 0);
  (void) InitRecv(nullptr, -1);
  (void) SendU(nullptr, 0);
  (void) ClearSend(nullptr, -1);
  (void) ClearRecv(nullptr, -1);
  (void) RecvU(nullptr, 0);
  (void) Prolongate(nullptr, 0);
  (void) ApplyPhysicalBCs(nullptr, 0);
}

} // namespace maxwell
