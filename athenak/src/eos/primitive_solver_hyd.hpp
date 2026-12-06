#ifndef EOS_PRIMITIVE_SOLVER_HYD_HPP_
#define EOS_PRIMITIVE_SOLVER_HYD_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file primitive_solver_hyd.hpp
//  \brief Contains the template class for PrimitiveSolverHydro, which is independent
//  of the EquationOfState class used elsewhere in AthenaK.

// C headers
#include <float.h>
#include <math.h>

// C++ headers
#include <string>
#include <type_traits>
#include <iostream>
#include <sstream>
#include <algorithm>

// PrimitiveSolver headers
#include "eos/primitive-solver/eos.hpp"
#include "eos/primitive-solver/primitive_solver.hpp"
#include "eos/primitive-solver/idealgas.hpp"
#include "eos/primitive-solver/piecewise_polytrope.hpp"
#include "eos/primitive-solver/eos_compose.hpp"
#include "eos/primitive-solver/eos_hybrid.hpp"
#include "eos/primitive-solver/reset_floor.hpp"
#include "eos/primitive-solver/logs.hpp"

// AthenaK headers
#include "athena.hpp"
#include "globals.hpp"
#include "dyn_grmhd/dyn_grmhd.hpp"
#include "dyn_grmhd/gr_visc_is.hpp"
#include "mesh/mesh.hpp"
#include "parameter_input.hpp"
#include "coordinates/adm.hpp"
#include "mhd/mhd.hpp"
#include "coordinates/coordinates.hpp"
#include "coordinates/cell_locations.hpp"

template<class EOSPolicy, class ErrorPolicy>
class PrimitiveSolverHydro {
 protected:
  void SetPolicyParams(std::string block, ParameterInput *pin) {
    // Parameters for an ideal gas
    if constexpr(std::is_same_v<Primitive::IdealGas, EOSPolicy>) {
      ps.GetEOSMutable().SetGamma(pin->GetOrAddReal(block, "gamma", 5.0/3.0));
      ps.GetEOSMutable().SetNSpecies(pin->GetOrAddInteger(block, "nscalars", 0));
    }
    // Parameters for a piecewise polytrope
    if constexpr(std::is_same_v<Primitive::PiecewisePolytrope, EOSPolicy>) {
      bool result = ps.GetEOSMutable().ReadParametersFromInput(block, pin);
      if (!result) {
        std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                  << std::endl << "There was an error while constructing the EOS."
                  << std::endl;
        std::exit(EXIT_FAILURE);
      }
    }
    // Parameters for CompOSE EoS
    if constexpr (
         std::is_same_v<Primitive::EOSCompOSE<Primitive::NormalLogs>, EOSPolicy> ||
         std::is_same_v<Primitive::EOSCompOSE<Primitive::NQTLogs>, EOSPolicy>) {
      // Get and set number of scalars in table. This will currently fail if not 1.
      ps.GetEOSMutable().SetNSpecies(pin->GetOrAddInteger(block, "nscalars", 1));
      std::string units = pin->GetOrAddString(block, "units", "geometric_solar");
      if (!units.compare("geometric_solar")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeGeometricSolar());
      } else if (!units.compare("geometric_kilometer")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeGeometricKilometer());
      } else if (!units.compare("nuclear")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeNuclear());
      } else if (!units.compare("cgs")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeCGS());
      } else {
        std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                  << std::endl << "Unknown unit system " << units << " requested."
                  << std::endl;
        std::exit(EXIT_FAILURE);
      }

      // Get table filename, then read the table,
      std::string fname = pin->GetString(block, "table");
      ps.GetEOSMutable().ReadTableFromFile(fname);

      // Ensure table was read properly
      assert(ps.GetEOSMutable().IsInitialized());
    }
        // Parameters for Hybrid EoS
    if constexpr (
         std::is_same_v<Primitive::EOSHybrid<Primitive::NormalLogs>, EOSPolicy> ||
         std::is_same_v<Primitive::EOSHybrid<Primitive::NQTLogs>, EOSPolicy>) {
      // Get and set number of scalars in table. This will currently fail if not 0.
      ps.GetEOSMutable().SetThermalGamma(pin->GetOrAddReal(block, "gamma_thermal",
                                         5.0/3.0));
      ps.GetEOSMutable().SetNSpecies(pin->GetOrAddInteger(block, "nscalars", 0));
      std::string units = pin->GetOrAddString(block, "units", "geometric_solar");
      if (!units.compare("geometric_solar")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeGeometricSolar());
      } else if (!units.compare("geometric_kilometer")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeGeometricKilometer());
      } else if (!units.compare("nuclear")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeNuclear());
      } else if (!units.compare("cgs")) {
        ps.GetEOSMutable().SetCodeUnitSystem(Primitive::MakeCGS());
      } else {
        std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                  << std::endl << "Unknown unit system " << units << " requested."
                  << std::endl;
        std::exit(EXIT_FAILURE);
      }

      // Get table filename, then read the table,
      std::string fname = pin->GetString(block, "table");
      ps.GetEOSMutable().ReadTableFromFile(fname);

      // Ensure table was read properly
      assert(ps.GetEOSMutable().IsInitialized());
    }
  }

 public:
  Primitive::PrimitiveSolver<EOSPolicy, ErrorPolicy> ps;
  MeshBlockPack* pmy_pack;
  unsigned int nerrs;
  unsigned int errcap;
  dyngr::GRViscISParams visc_is;

  PrimitiveSolverHydro(std::string block, MeshBlockPack *pp, ParameterInput *pin) :
//        pmy_pack(pp), ps{&eos} {
        pmy_pack(pp), nerrs(0) {
    SetPolicyParams(block, pin);
    Real mb = ps.GetEOS().GetBaryonMass();
    const Real dfloor_in = pin->GetOrAddReal(block, "dfloor", (FLT_MIN));
    ps.GetEOSMutable().SetDensityFloor(dfloor_in/mb);
    ps.GetEOSMutable().SetTemperatureFloor(pin->GetOrAddReal(block, "tfloor", (FLT_MIN)));
    ps.GetEOSMutable().SetThreshold(pin->GetOrAddReal(block, "dthreshold", 1.0));
    ps.tol = pin->GetOrAddReal(block, "c2p_tol", 1e-15);
    ps.GetRootSolverMutable().iterations = pin->GetOrAddInteger(block, "c2p_iter", 50);
    errcap = pin->GetOrAddInteger(block, "c2perrs", 1000);

    // Calculate maximum allowed velocity
    Real Wmax = pin->GetOrAddReal(block, "gamma_max", 50.0);
    Real vmax = sqrt(1.0 - 1.0/(Wmax*Wmax));
    ps.GetEOSMutable().SetMaxVelocity(vmax);

    // Set maximum B^2/D
    ps.GetEOSMutable().SetMaximumMagnetization(pin->GetOrAddReal(block, "max_bsq", 1e6));

    for (int n = 0; n < ps.GetEOS().GetNSpecies(); n++) {
      std::stringstream spec_name;
      spec_name << "s" << n << "_atmosphere";
      ps.GetEOSMutable().SetSpeciesAtmosphere(
          pin->GetOrAddReal(block, spec_name.str(), 0.0), n);
    }

    // Optional SKS-2017 trace-free simplified Israel-Stewart shear viscosity
    visc_is.enable = pin->GetOrAddBoolean(block, "gr_visc_is", false);
    if (visc_is.enable) {
      visc_is.is_2d = !pp->pmesh->three_d;
      visc_is.scal_offset = pin->GetOrAddInteger(block, "visc_scal_offset", 0);
      visc_is.visc_nu0 = pin->GetOrAddReal(block, "visc_nu0", 0.0);
      visc_is.visc_alpha = pin->GetOrAddReal(block, "visc_alpha", 0.0);
      visc_is.h_over_r = pin->GetOrAddReal(block, "visc_h_over_r", 0.07);
      visc_is.m_tot = pin->GetOrAddReal(block, "visc_m_tot", 1.0);
      visc_is.r_temp_soft = pin->GetOrAddReal(block, "visc_r_temp_soft", 1.0);
      visc_is.zeta_fac = pin->GetOrAddReal(block, "visc_zeta_fac", 5.0);
      visc_is.zeta_const = pin->GetOrAddReal(block, "visc_zeta_const", 0.0);
      visc_is.stress_cap = pin->GetOrAddReal(block, "visc_stress_cap", 0.1);
      visc_is.dfloor = dfloor_in;
      visc_is.r_hor_cut = pin->GetOrAddReal(block, "visc_r_hor_cut", 2.0);
      visc_is.w_hor_cut = pin->GetOrAddReal(block, "visc_w_hor_cut", 0.8);
      visc_is.bh1_x = 0.0;
      visc_is.bh1_y = 0.0;
      visc_is.bh1_m = visc_is.m_tot;

      const int nvisc_req = visc_is.is_2d ? 4 : 6;
      const int nscal_in = pin->GetOrAddInteger(block, "nscalars", 0);
      if (nscal_in < visc_is.scal_offset + nvisc_req) {
        std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                  << std::endl << "<mhd> gr_visc_is=true requires nscalars >= "
                  << (visc_is.scal_offset + nvisc_req) << " (got " << nscal_in << ")"
                  << std::endl;
        std::exit(EXIT_FAILURE);
      }
      if constexpr (std::is_same_v<Primitive::IdealGas, EOSPolicy>) {
        for (int s = 0; s < nvisc_req; ++s) {
          ps.GetEOSMutable().SetSpeciesLimits(visc_is.scal_offset + s, -1.0e20, 1.0e20);
        }
      }
      if (global_variable::my_rank == 0 && visc_is.visc_nu0 > 0.0 && visc_is.zeta_const > 0.0) {
        const Real c_visc_sq = (4.0 / 3.0) * visc_is.visc_nu0 * visc_is.zeta_const;
        if (c_visc_sq >= 0.99) {
          std::cout << "### WARNING in " << __FILE__ << " at line " << __LINE__
                    << ": SKS-2017 shear wave speed squared (4/3)*nu0*zeta_const = "
                    << c_visc_sq << " >= 0.99 (acausal; will be clamped in wave speeds)\n";
        }
      }
    }
  }

  // The prim to con function used on the reconstructed states inside the Riemann solver.
  // It also extracts the primitives into a form usable by PrimitiveSolver.
  KOKKOS_INLINE_FUNCTION
  void PrimToConsPt(const ScrArray2D<Real> &w, const ScrArray2D<Real> &brc,
                    const DvceArray4D<Real> &bx,
                    Real prim_pt[NPRIM], Real cons_pt[NCONS], Real b[NMAG],
                    Real g3d[NSPMETRIC], Real sdetg,
                    const int m, const int k, const int j, const int i,
                    const int &nhyd, const int &nscal,
                    const int ibx, const int iby, const int ibz) const {
    auto &eos = ps.GetEOS();
    Real mb = eos.GetBaryonMass();
    // The magnetic field is densitized, but the PrimToCon call
    // needs undensitized variables.
    Real isdetg = 1.0/sdetg;
    Real bin[NMAG];
    bin[ibx] = bx(m, k, j, i)*isdetg;
    bin[iby] = brc(iby, i)*isdetg;
    bin[ibz] = brc(ibz, i)*isdetg;
    Real prim_pt_old[NPRIM];
    prim_pt[PRH] = prim_pt_old[PRH] = w(IDN, i)/mb;
    prim_pt[PVX] = prim_pt_old[PVX] = w(IVX, i);
    prim_pt[PVY] = prim_pt_old[PVY] = w(IVY, i);
    prim_pt[PVZ] = prim_pt_old[PVZ] = w(IVZ, i);
    for (int n = 0; n < nscal; n++) {
      prim_pt[PYF + n] = prim_pt_old[PYF + n] = w(nhyd + n, i);
    }
    prim_pt[PPR] = prim_pt_old[PPR] = w(IPR, i);

    // Apply the floor to make sure these values are physical.
    // FIXME(JF): Is this needed if the first-order flux correction is enabled?
    prim_pt[PTM] = prim_pt_old[PTM] = eos.GetTemperatureFromP(prim_pt[PRH],
                                        prim_pt[PPR], &prim_pt[PYF]);
    ps.GetEOS().ApplyPrimitiveFloor(prim_pt[PRH], &prim_pt[PVX],
                                    prim_pt[PPR], prim_pt[PTM], &prim_pt[PYF]);

    ps.PrimToCon(prim_pt, cons_pt, bin, g3d);

    // Check for NaNs
    /*if (CheckForConservedNaNs(cons_pt)) {
      printf("Location: PrimToConsPt\n");
      DumpPrimitiveVars(prim_pt);
    }*/

    // Densitize the variables
    for (int n = 0; n < nhyd + nscal; n++) {
      cons_pt[n] *= sdetg;
    }
    b[ibx] = bx(m, k, j, i);
    b[iby] = brc(iby, i);
    b[ibz] = brc(ibz, i);

    // Previously we checked if the floor was applied and copied these variables back
    // into the original array. However, this is pointless because only the extracted
    // variables in the C-style array are used from this point forward.
  }

  void PrimToCons(DvceArray5D<Real> &prim, DvceArray5D<Real> &bcc,
                  DvceArray5D<Real> &cons,
                  const int il, const int iu, const int jl, const int ju,
                  const int kl, const int ku) {
    //int &is = indcs.is, &js = indcs.js, &ks = indcs.ks;
    //auto &size = pmy_pack->pmb->mb_size;
    //auto &flat = pmy_pack->pcoord->coord_data.is_minkowski;
    auto &eos_ = ps.GetEOS();
    auto &ps_  = ps;
    const auto visc_is_ = visc_is;

    auto &adm = pmy_pack->padm->adm;
    auto &indcs = pmy_pack->pmesh->mb_indcs;
    auto &size = pmy_pack->pmb->mb_size;
    const int is = indcs.is, js = indcs.js, ks = indcs.ks;
    const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;

    int &nhyd = pmy_pack->pmhd->nmhd;
    int &nscal = pmy_pack->pmhd->nscalars;
    int &nmb = pmy_pack->nmb_thispack;

    Real mb = eos_.GetBaryonMass();


    par_for("pshyd_prim2cons", DevExeSpace(), 0, (nmb-1), kl, ku, jl, ju, il, iu,
    KOKKOS_LAMBDA(int m, int k, int j, int i) {
      // Extract metric at a single point
      Real g3d[NSPMETRIC];
      g3d[S11] = adm.g_dd(m, 0, 0, k, j, i);
      g3d[S12] = adm.g_dd(m, 0, 1, k, j, i);
      g3d[S13] = adm.g_dd(m, 0, 2, k, j, i);
      g3d[S22] = adm.g_dd(m, 1, 1, k, j, i);
      g3d[S23] = adm.g_dd(m, 1, 2, k, j, i);
      g3d[S33] = adm.g_dd(m, 2, 2, k, j, i);
      Real detg = Primitive::GetDeterminant(g3d);
      Real sdetg = sqrt(detg);

      // The magnetic field is densitized, but the PrimToCon calculation is
      // done with undensitized variables.
      Real b[NMAG] = {bcc(m, IBX, k, j, i)/sdetg,
                      bcc(m, IBY, k, j, i)/sdetg,
                      bcc(m, IBZ, k, j, i)/sdetg};

      // Extract primitive variables at a single point
      Real prim_pt[NPRIM], cons_pt[NCONS];
      prim_pt[PRH] = prim(m, IDN, k, j, i)/mb;
      prim_pt[PVX] = prim(m, IVX, k, j, i);
      prim_pt[PVY] = prim(m, IVY, k, j, i);
      prim_pt[PVZ] = prim(m, IVZ, k, j, i);
      for (int n = 0; n < nscal; n++) {
        prim_pt[PYF + n] = prim(m, nhyd + n, k, j, i);
      }
      prim_pt[PPR] = prim(m, IPR, k, j, i);

      // Apply the floor to make sure these values are physical.
      prim_pt[PTM] = eos_.GetTemperatureFromP(prim_pt[PRH], prim_pt[PPR], &prim_pt[PYF]);
      bool floor = eos_.ApplyPrimitiveFloor(prim_pt[PRH], &prim_pt[PVX],
                                           prim_pt[PPR], prim_pt[PTM], &prim_pt[PYF]);

      ps_.PrimToCon(prim_pt, cons_pt, b, g3d);

      if (visc_is_.enable) {
        Real g3u[NSPMETRIC];
        adm::SpatialInv(1.0/detg,
                        g3d[S11], g3d[S12], g3d[S13], g3d[S22], g3d[S23], g3d[S33],
                        &g3u[S11], &g3u[S12], &g3u[S13], &g3u[S22], &g3u[S23], &g3u[S33]);
        const Real x1v = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
        const Real x2v = (nx2 > 1)
            ? CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max) : 0.0;
        const Real x3v = (nx3 > 1)
            ? CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max) : 0.0;
        const int nvisc = visc_is_.is_2d ? 4 : 6;
        Real T_scal[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
        for (int s = 0; s < nvisc; ++s) {
          T_scal[s] = prim_pt[PYF + visc_is_.scal_offset + s];
        }
        const Real rho_loc = prim_pt[PRH] * mb;
        const Real h_loc = eos_.GetEnthalpy(prim_pt[PRH], prim_pt[PTM], &prim_pt[PYF]);
        const Real uu_loc[3] = {prim_pt[PVX], prim_pt[PVY], prim_pt[PVZ]};
        Real eta_eff = 0.0, E_visc = 0.0, S_visc_d[3];
        Real tau_tf_dd[3][3], Pi_uu[3][3], Pi_ud[3][3];
        dyngr::ComputeViscStress3p1(visc_is_, rho_loc, h_loc, uu_loc, g3d, g3u, T_scal,
                                    x1v, x2v, x3v, eta_eff, tau_tf_dd, E_visc, S_visc_d,
                                    Pi_uu, Pi_ud);
        cons_pt[CSX] += S_visc_d[0];
        cons_pt[CSY] += S_visc_d[1];
        cons_pt[CSZ] += S_visc_d[2];
        cons_pt[CTA] += E_visc;
      }

      // Check for NaNs
      if (CheckForConservedNaNs(cons_pt)) {
        Kokkos::printf("Error occurred in PrimToCons at (%d, %d, %d, %d)\n", m, k, j, i);
        DumpPrimitiveVars(prim_pt);
      }

      // Save the densitized conserved variables.
      cons(m, IDN, k, j, i) = cons_pt[CDN]*sdetg;
      cons(m, IM1, k, j, i) = cons_pt[CSX]*sdetg;
      cons(m, IM2, k, j, i) = cons_pt[CSY]*sdetg;
      cons(m, IM3, k, j, i) = cons_pt[CSZ]*sdetg;
      cons(m, IEN, k, j, i) = cons_pt[CTA]*sdetg;
      for (int n = 0; n < nscal; n++) {
        cons(m, nhyd + n, k, j, i) = cons_pt[CYD + n]*sdetg;
      }

      // If we floored the primitive variables, we need to adjust those, too.
      if (floor) {
        prim(m, IDN, k, j, i) = prim_pt[PRH]*mb;
        prim(m, IVX, k, j, i) = prim_pt[PVX];
        prim(m, IVY, k, j, i) = prim_pt[PVY];
        prim(m, IVZ, k, j, i) = prim_pt[PVZ];
        prim(m, IPR, k, j, i) = prim_pt[PPR];
        for (int n = 0; n < nscal; n++) {
          prim(m, nhyd + n, k, j, i) = prim_pt[PYF + n];
        }
      }
    });

    return;
  }

  // Helper for ideal or SKS-2017 Picard-wrapped C2P without nested lambdas or prim_new stack array.
  KOKKOS_INLINE_FUNCTION
  static Primitive::SolverResult SolveViscPointC2P(
      const Primitive::PrimitiveSolver<EOSPolicy, ErrorPolicy> &ps_,
      const Primitive::EOS<EOSPolicy, ErrorPolicy> &eos_,
      const dyngr::GRViscISParams &visc_is_,
      const Real mb,
      const Real x1v, const Real x2v, const Real x3v,
      Real prim_pt[NPRIM], Real cons_pt[NCONS], const Real cons_pt_old[NCONS],
      Real b3u[NMAG], Real g3d[NSPMETRIC], Real g3u[NSPMETRIC],
      bool &picard_conv) {
    if (!visc_is_.enable) {
      picard_conv = true;
      return ps_.ConToPrim(prim_pt, cons_pt, b3u, g3d, g3u);
    }

    const int nvisc = visc_is_.is_2d ? 4 : 6;
    Real T_scal[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
    const Real D_safe = fmax(cons_pt_old[CDN], 1.0e-30);
    for (int s = 0; s < nvisc; ++s) {
      T_scal[s] = cons_pt_old[CYD + visc_is_.scal_offset + s] / D_safe;
    }

    // Initial iterate: solve ideal C2P on total conserved variables
    Real cons_work[NCONS] = {0.0};
    for (int n = 0; n < NCONS; ++n) cons_work[n] = cons_pt_old[n];
    Primitive::SolverResult res = ps_.ConToPrim(prim_pt, cons_work, b3u, g3d, g3u);
    if (res.error != Primitive::Error::SUCCESS) {
      for (int n = 0; n < NCONS; ++n) cons_pt[n] = cons_work[n];
      picard_conv = false;
      return res;
    }

    // Pre-Picard covariant sanitization of T_scal (guards against AMR prolongation / flux spikes)
    bool t_clipped = false;
    {
      Real nu_init = 0.0, zeta_init = 0.0, dz_init[3] = {0.0, 0.0, 0.0}, wh_init = 0.0;
      dyngr::EvalNuZetaAndGrad(visc_is_, x1v, x2v, x3v, nu_init, zeta_init, dz_init, wh_init);
      const Real uu_init[3] = {prim_pt[PVX], prim_pt[PVY], prim_pt[PVZ]};
      t_clipped = dyngr::LimitAuxTensorCovariant(visc_is_, uu_init, g3d, g3u,
                                                 nu_init, zeta_init, T_scal);
    }

    picard_conv = false;
    Real E_visc = 0.0, S_visc_d[3] = {0.0, 0.0, 0.0};
    Real Ev_use = 0.0, Sv0_use = 0.0, Sv1_use = 0.0, Sv2_use = 0.0;
    const Real cons_scale = 1.0 + fabs(cons_pt_old[CTA]) + fabs(cons_pt_old[CSX]) +
                            fabs(cons_pt_old[CSY]) + fabs(cons_pt_old[CSZ]);
    Real eta_eff = 0.0, tau_tf_dd[3][3], Pi_uu[3][3], Pi_ud[3][3];
    for (int it = 0; it < 32; ++it) {
      const Real rho_cur = prim_pt[PRH] * mb;
      const Real h_cur = eos_.GetEnthalpy(prim_pt[PRH], prim_pt[PTM], &prim_pt[PYF]);
      const Real uu_cur[3] = {prim_pt[PVX], prim_pt[PVY], prim_pt[PVZ]};
      dyngr::ComputeViscStress3p1(visc_is_, rho_cur, h_cur, uu_cur, g3d, g3u, T_scal,
                                  x1v, x2v, x3v, eta_eff, tau_tf_dd, E_visc, S_visc_d,
                                  Pi_uu, Pi_ud);
      if (eta_eff <= 0.0) {
        if (it > 0) {
          for (int n = 0; n < NCONS; ++n) cons_work[n] = cons_pt_old[n];
          res = ps_.ConToPrim(prim_pt, cons_work, b3u, g3d, g3u);
          picard_conv = (res.error == Primitive::Error::SUCCESS);
        } else {
          picard_conv = true;
        }
        break;
      }

      // Undamped Picard for fast contraction (it < 8); 0.5 under-relaxation fallback for
      // high-Lorentz-factor stress-capped shocks where undamped Picard can oscillate.
      if (it < 8) {
        Sv0_use = S_visc_d[0];
        Sv1_use = S_visc_d[1];
        Sv2_use = S_visc_d[2];
        Ev_use  = E_visc;
      } else {
        Sv0_use = 0.5 * (Sv0_use + S_visc_d[0]);
        Sv1_use = 0.5 * (Sv1_use + S_visc_d[1]);
        Sv2_use = 0.5 * (Sv2_use + S_visc_d[2]);
        Ev_use  = 0.5 * (Ev_use  + E_visc);
      }

      for (int n = 0; n < NCONS; ++n) cons_work[n] = cons_pt_old[n];
      cons_work[CSX] -= Sv0_use;
      cons_work[CSY] -= Sv1_use;
      cons_work[CSZ] -= Sv2_use;
      cons_work[CTA] -= Ev_use;

      const Real rho_prev = prim_pt[PRH];
      const Real p_prev   = prim_pt[PPR];
      const Real ux_prev  = prim_pt[PVX];
      const Real uy_prev  = prim_pt[PVY];
      const Real uz_prev  = prim_pt[PVZ];
      Primitive::SolverResult res_it = ps_.ConToPrim(prim_pt, cons_work, b3u, g3d, g3u);
      res = res_it;
      if (res_it.error != Primitive::Error::SUCCESS) {
        break;
      }
      const Real drho = fabs(prim_pt[PRH] - rho_prev) / fmax(rho_prev, 1.0e-30);
      const Real dP   = fabs(prim_pt[PPR] - p_prev) / fmax(p_prev, 1.0e-2 * rho_prev * mb);
      const Real du   = (fabs(prim_pt[PVX] - ux_prev) +
                         fabs(prim_pt[PVY] - uy_prev) +
                         fabs(prim_pt[PVZ] - uz_prev)) /
                        (1.0 + fabs(ux_prev) + fabs(uy_prev) + fabs(uz_prev));
      const Real ds_rel = (fabs(S_visc_d[0] - Sv0_use) + fabs(S_visc_d[1] - Sv1_use) +
                           fabs(S_visc_d[2] - Sv2_use) + fabs(E_visc - Ev_use)) / cons_scale;
      if (drho + dP + du < 1.0e-11 && ds_rel < 1.0e-11) {
        picard_conv = true;
        break;
      }
    }

    // If C2P failed, Picard failed to converge, or density floored, reset auxiliary tensor
    // to exact zero-stress state T_ab = -zeta * Delta_ab = -zeta * (g_ab + u_a u_b).
    if (res.error != Primitive::Error::SUCCESS || !picard_conv ||
        ((res.prim_floor || res.cons_floor) && (prim_pt[PRH] * mb <= 2.0 * visc_is_.dfloor))) {
      if (!picard_conv && res.error == Primitive::Error::SUCCESS) {
        for (int n = 0; n < NCONS; ++n) cons_work[n] = cons_pt_old[n];
        res = ps_.ConToPrim(prim_pt, cons_work, b3u, g3d, g3u);
      }
      Real nu_l = 0.0, zeta_l = 0.0, dz_l[3] = {0.0, 0.0, 0.0}, wh_l = 0.0;
      dyngr::EvalNuZetaAndGrad(visc_is_, x1v, x2v, x3v, nu_l, zeta_l, dz_l, wh_l);
      const Real u_d0 = g3d[S11] * prim_pt[PVX] + g3d[S12] * prim_pt[PVY] + g3d[S13] * prim_pt[PVZ];
      const Real u_d1 = g3d[S12] * prim_pt[PVX] + g3d[S22] * prim_pt[PVY] + g3d[S23] * prim_pt[PVZ];
      const Real u_d2 = g3d[S13] * prim_pt[PVX] + g3d[S23] * prim_pt[PVY] + g3d[S33] * prim_pt[PVZ];
      const Real g_mat[3][3] = {
        {-zeta_l * (g3d[S11] + u_d0 * u_d0), -zeta_l * (g3d[S12] + u_d0 * u_d1), -zeta_l * (g3d[S13] + u_d0 * u_d2)},
        {-zeta_l * (g3d[S12] + u_d1 * u_d0), -zeta_l * (g3d[S22] + u_d1 * u_d1), -zeta_l * (g3d[S23] + u_d1 * u_d2)},
        {-zeta_l * (g3d[S13] + u_d2 * u_d0), -zeta_l * (g3d[S23] + u_d2 * u_d1), -zeta_l * (g3d[S33] + u_d2 * u_d2)}
      };
      dyngr::PackAuxTensor(visc_is_.is_2d, g_mat, T_scal);
      for (int s = 0; s < nvisc; ++s) {
        prim_pt[PYF + visc_is_.scal_offset + s] = T_scal[s];
        cons_work[CYD + visc_is_.scal_offset + s] = cons_work[CDN] * T_scal[s];
      }
      res.cons_adjusted = true;
      E_visc = 0.0;
      S_visc_d[0] = S_visc_d[1] = S_visc_d[2] = 0.0;
    } else {
      if (t_clipped) {
        for (int s = 0; s < nvisc; ++s) {
          prim_pt[PYF + visc_is_.scal_offset + s] = T_scal[s];
          cons_work[CYD + visc_is_.scal_offset + s] = cons_work[CDN] * T_scal[s];
        }
        res.cons_adjusted = true;
      }
      if (res.cons_floor || res.cons_adjusted) {
        // Recompute final viscous stress on adjusted primitives to keep cons total & consistent
        const Real rho_cur = prim_pt[PRH] * mb;
        const Real h_cur = eos_.GetEnthalpy(prim_pt[PRH], prim_pt[PTM], &prim_pt[PYF]);
        const Real uu_cur[3] = {prim_pt[PVX], prim_pt[PVY], prim_pt[PVZ]};
        for (int s = 0; s < nvisc; ++s) {
          T_scal[s] = prim_pt[PYF + visc_is_.scal_offset + s];
        }
        dyngr::ComputeViscStress3p1(visc_is_, rho_cur, h_cur, uu_cur, g3d, g3u, T_scal,
                                    x1v, x2v, x3v, eta_eff, tau_tf_dd, E_visc, S_visc_d,
                                    Pi_uu, Pi_ud);
        cons_work[CSX] += S_visc_d[0];
        cons_work[CSY] += S_visc_d[1];
        cons_work[CSZ] += S_visc_d[2];
        cons_work[CTA] += E_visc;
      }
    }
    if (res.cons_floor || res.cons_adjusted) {
      for (int n = 0; n < NCONS; ++n) cons_pt[n] = cons_work[n];
    } else {
      for (int n = 0; n < NCONS; ++n) cons_pt[n] = cons_pt_old[n];
    }
    return res;
  }

  void ConsToPrim(DvceArray5D<Real> &cons, const DvceFaceFld4D<Real> &bfc,
                  DvceArray5D<Real> &bcc0, DvceArray5D<Real> &prim,
                  DvceArray5D<Real> &temperature,
                  const int il, const int iu, const int jl, const int ju,
                  const int kl, const int ku, bool floors_only=false) {
    int &nhyd = pmy_pack->pmhd->nmhd;
    int &nscal = pmy_pack->pmhd->nscalars;
    int &nmb = pmy_pack->nmb_thispack;
    auto &fofc_ = pmy_pack->pmhd->fofc;

    // Some problem-specific parameters
    auto &excise = pmy_pack->pcoord->coord_data.bh_excise;
    auto &smoothing = pmy_pack->pcoord->coord_data.smooth_excision;
    auto &excision_floor_ = pmy_pack->pcoord->excision_floor;
    auto &excision_flux_ = pmy_pack->pcoord->excision_flux;
    auto &dexcise_ = pmy_pack->pcoord->coord_data.dexcise;
    auto &texcise_ = pmy_pack->pcoord->coord_data.texcise;

    auto &adm  = pmy_pack->padm->adm;
    auto &eos_ = ps.GetEOS();
    auto &ps_  = ps;
    const auto visc_is_ = visc_is;

    auto &indcs = pmy_pack->pmesh->mb_indcs;
    int &is = indcs.is;
    int &js = indcs.js;
    int &ks = indcs.ks;
    const int nx1 = indcs.nx1;
    const int nx2 = indcs.nx2;
    const int nx3 = indcs.nx3;
    auto &size = pmy_pack->pmb->mb_size;

    const int ni = (iu - il + 1);
    const int nji = (ju - jl + 1)*ni;
    const int nkji = (ku - kl + 1)*nji;
    const int nmkji = nmb*nkji;

    const int rank = global_variable::my_rank;
    const int nerrs_ = nerrs;
    const int errcap_ = errcap;

    Real mb = eos_.GetBaryonMass();

    // FIXME: This only works for a flooring policy that has these functions!
    bool prim_failure=false, cons_failure=false;
    if (floors_only) {
      prim_failure = ps.GetEOSMutable().IsPrimitiveFlooringFailure();
      cons_failure = ps.GetEOSMutable().IsConservedFlooringFailure();
      ps.GetEOSMutable().SetPrimitiveFloorFailure(true);
      ps.GetEOSMutable().SetConservedFloorFailure(true);
    }

    // FIXME(JMF): We can short-circuit the primitive solve if FOFC is already enabled
    // due to a maximum principle violation.
    int count_errs=0;
    Kokkos::parallel_reduce("pshyd_c2p",Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int &idx, int &sumerrs) {
      int m = (idx)/nkji;
      int k = (idx - m*nkji)/nji;
      int j = (idx - m*nkji - k*nji)/ni;
      int i = (idx - m*nkji - k*nji - j*ni) + il;
      j += jl;
      k += kl;

      // Add in a short circuit where FOFC is guaranteed.
      if (floors_only && fofc_(m, k, j, i)) {
        return;
      }
      if (floors_only && excise) {
        if (excision_flux_(m,k,j,i)) {
          return;
        }
      }

      // Extract the metric
      Real g3d[NSPMETRIC], g3u[NSPMETRIC], detg, sdetg;
      g3d[S11] = adm.g_dd(m, 0, 0, k, j, i);
      g3d[S12] = adm.g_dd(m, 0, 1, k, j, i);
      g3d[S13] = adm.g_dd(m, 0, 2, k, j, i);
      g3d[S22] = adm.g_dd(m, 1, 1, k, j, i);
      g3d[S23] = adm.g_dd(m, 1, 2, k, j, i);
      g3d[S33] = adm.g_dd(m, 2, 2, k, j, i);
      detg = Primitive::GetDeterminant(g3d);
      sdetg = sqrt(detg);
      Real isdetg = 1.0/sdetg;
      adm::SpatialInv(1.0/detg,
                  g3d[S11], g3d[S12], g3d[S13], g3d[S22], g3d[S23], g3d[S33],
                 &g3u[S11], &g3u[S12], &g3u[S13], &g3u[S22], &g3u[S23], &g3u[S33]);

      // Extract the conserved variables
      Real cons_pt[NCONS] = {0.0}, cons_pt_old[NCONS] = {0.0}, prim_pt[NPRIM] = {0.0};
      cons_pt[CDN] = cons_pt_old[CDN] = cons(m, IDN, k, j, i)*isdetg;
      cons_pt[CSX] = cons_pt_old[CSX] = cons(m, IM1, k, j, i)*isdetg;
      cons_pt[CSY] = cons_pt_old[CSY] = cons(m, IM2, k, j, i)*isdetg;
      cons_pt[CSZ] = cons_pt_old[CSZ] = cons(m, IM3, k, j, i)*isdetg;
      cons_pt[CTA] = cons_pt_old[CTA] = cons(m, IEN, k, j, i)*isdetg;
      for (int n = 0; n < nscal; n++) {
        cons_pt[CYD + n] = cons_pt_old[CYD + n] = cons(m, nhyd + n, k, j, i)*isdetg;
      }
      // If we're only testing the floors, we can use the CC fields.
      Real b3u[NMAG];
      if (floors_only) {
        b3u[IBX] = bcc0(m, IBX, k, j, i)*isdetg;
        b3u[IBY] = bcc0(m, IBY, k, j, i)*isdetg;
        b3u[IBZ] = bcc0(m, IBZ, k, j, i)*isdetg;
      } else {
        // Otherwise we don't have the correct CC fields yet, so use
        // the FC fields.
        bcc0(m, IBX, k, j, i) = 0.5*(bfc.x1f(m,k,j,i) + bfc.x1f(m,k,j,i+1));
        bcc0(m, IBY, k, j, i) = 0.5*(bfc.x2f(m,k,j,i) + bfc.x2f(m,k,j+1,i));
        bcc0(m, IBZ, k, j, i) = 0.5*(bfc.x3f(m,k,j,i) + bfc.x3f(m,k+1,j,i));
        b3u[IBX] = bcc0(m, IBX, k, j, i)*isdetg;
        b3u[IBY] = bcc0(m, IBY, k, j, i)*isdetg;
        b3u[IBZ] = bcc0(m, IBZ, k, j, i)*isdetg;
      }

      bool picard_conv = true;
      Real x1v = 0.0, x2v = 0.0, x3v = 0.0;
      if (visc_is_.enable) {
        x1v = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
        x2v = (nx2 > 1)
            ? CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max) : 0.0;
        x3v = (nx3 > 1)
            ? CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max) : 0.0;
      }

      // If we're in an excised region (hard excision), set primitives to excised floor;
      // otherwise run ideal or SKS-2017 Picard-wrapped C2P via static helper.
      Primitive::SolverResult result;
      const bool do_c2p = !(excise && !smoothing && excision_floor_(m,k,j,i));
      if (!do_c2p) {
        prim_pt[PRH] = dexcise_/mb;
        prim_pt[PVX] = 0.0;
        prim_pt[PVY] = 0.0;
        prim_pt[PVZ] = 0.0;
        for (int n = 0; n < nscal; n++) {
          prim_pt[PYF + n] = cons_pt[CYD + n]/fmax(cons_pt[CDN], 1.0e-30);
        }
        if (visc_is_.enable) {
          Real nu_l = 0.0, zeta_l = 0.0, dz_l[3] = {0.0, 0.0, 0.0}, wh_l = 0.0;
          dyngr::EvalNuZetaAndGrad(visc_is_, x1v, x2v, x3v, nu_l, zeta_l, dz_l, wh_l);
          const Real g_mat[3][3] = {
            {-zeta_l * g3d[S11], -zeta_l * g3d[S12], -zeta_l * g3d[S13]},
            {-zeta_l * g3d[S12], -zeta_l * g3d[S22], -zeta_l * g3d[S23]},
            {-zeta_l * g3d[S13], -zeta_l * g3d[S23], -zeta_l * g3d[S33]}
          };
          Real T_ex[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
          dyngr::PackAuxTensor(visc_is_.is_2d, g_mat, T_ex);
          const int nvisc = visc_is_.is_2d ? 4 : 6;
          for (int s = 0; s < nvisc; ++s) {
            prim_pt[PYF + visc_is_.scal_offset + s] = T_ex[s];
          }
        }
        prim_pt[PPR] = eos_.GetPressure(prim_pt[PRH], texcise_, &prim_pt[PYF]);
        prim_pt[PTM] = texcise_;
        result.error = Primitive::Error::SUCCESS;
        result.iterations = 0;
        result.cons_floor = false;
        result.prim_floor = false;
        result.cons_adjusted = true;
        ps_.PrimToCon(prim_pt, cons_pt, b3u, g3d);
      } else {
        result = SolveViscPointC2P(ps_, eos_, visc_is_, mb, x1v, x2v, x3v,
                                   prim_pt, cons_pt, cons_pt_old, b3u, g3d, g3u,
                                   picard_conv);
      }

      if ((result.error != Primitive::Error::SUCCESS || (visc_is_.enable && !picard_conv)) && floors_only) {
        fofc_(m,k,j,i) = true;
      } else if (!floors_only) {
        if ((result.error != Primitive::Error::SUCCESS || (visc_is_.enable && !picard_conv)) &&
            (nerrs_ + sumerrs < errcap_)) {
          sumerrs++;
          const char *err_str = (result.error != Primitive::Error::SUCCESS)
              ? ErrorToString(result.error) : "PICARD_UNCONVERGED";
          // Find out where the point went bad and report a bunch of information about it.
          Real &x1min = size.d_view(m).x1min;
          Real &x1max = size.d_view(m).x1max;
          Real x1v = CellCenterX(i-is, indcs.nx1, x1min, x1max);

          Real &x2min = size.d_view(m).x2min;
          Real &x2max = size.d_view(m).x2max;
          Real x2v = CellCenterX(j-js, indcs.nx2, x2min, x2max);

          Real &x3min = size.d_view(m).x3min;
          Real &x3max = size.d_view(m).x3max;
          Real x3v = CellCenterX(k-ks, indcs.nx3, x3min, x3max);

          Kokkos::printf("An error occurred during the primitive solve: %s\n"
                 "  Location: (%d, %d, %d, %d)\n"
                 "            (%.17g, %.17g, %.17g)\n"
                 "  Conserved vars: \n"
                 "    D   = %.17g\n"
                 "    Sx  = %.17g\n"
                 "    Sy  = %.17g\n"
                 "    Sz  = %.17g\n"
                 "    tau = %.17g\n"
                 "    Dye = %.17g\n"
                 "    Bx  = %.17g\n"
                 "    By  = %.17g\n"
                 "    Bz  = %.17g\n"
                 "  Metric vars: \n"
                 "    detg = %.17g\n"
                 "    g_dd = {%.17g, %.17g, %.17g, %.17g, %.17g, %.17g}\n"
                 "    alp  = %.17g\n"
                 "    beta = {%.17g, %.17g, %.17g}\n"
                 "    psi4 = %.17g\n"
                 "    K_dd = {%.17g, %.17g, %.17g, %.17g, %.17g, %.17g}\n",
                 err_str,
                 m, k, j, i,
                 x1v, x2v, x3v,
                 cons_pt_old[CDN], cons_pt_old[CSX], cons_pt_old[CSY], cons_pt_old[CSZ],
                 cons_pt_old[CTA], cons_pt_old[CYD], b3u[IBX], b3u[IBY], b3u[IBZ], detg,
                 g3d[S11], g3d[S12], g3d[S13], g3d[S22], g3d[S23], g3d[S33],
                 adm.alpha(m, k, j, i),
                 adm.beta_u(m, 0, k, j, i),
                 adm.beta_u(m, 1, k, j, i), adm.beta_u(m, 2, k, j, i),
                 adm.psi4(m, k, j, i),
                 adm.vK_dd(m, 0, 0, k, j, i), adm.vK_dd(m, 0, 1, k, j, i),
                 adm.vK_dd(m, 0, 2, k, j, i),
                 adm.vK_dd(m, 1, 1, k, j, i), adm.vK_dd(m, 1, 2, k, j, i),
                 adm.vK_dd(m, 2, 2, k, j, i));
          if (nerrs_ + sumerrs == errcap_) {
            Kokkos::printf("%d C2P errors have been detected on rank %d."
                   "All future C2P errors\n"
                   "on this rank will be suppressed. Fix your code!\n",
                   nerrs_ + sumerrs,rank);
          }
        }
        // Regardless of failure, we need to copy the primitives.
        prim(m, IDN, k, j, i) = prim_pt[PRH]*mb;
        prim(m, IVX, k, j, i) = prim_pt[PVX];
        prim(m, IVY, k, j, i) = prim_pt[PVY];
        prim(m, IVZ, k, j, i) = prim_pt[PVZ];
        prim(m, IPR, k, j, i) = prim_pt[PPR];
        for (int n = 0; n < nscal; n++) {
          prim(m, nhyd + n, k, j, i) = prim_pt[PYF + n];
        }

        temperature(m,0,k,j,i) = prim_pt[PTM];

        // If the conservative variables were floored or adjusted for consistency,
        // we need to copy the conserved variables, too.
        if (result.cons_floor || result.cons_adjusted) {
          /*if (fabs((cons_pt[CDN] - cons_pt_old[CDN])/cons_pt_old[CDN]) > 1e-12) {
            Real &x1min = size.d_view(m).x1min;
            Real &x1max = size.d_view(m).x1max;
            Real x1v = CellCenterX(i-is, indcs.nx1, x1min, x1max);

            Real &x2min = size.d_view(m).x2min;
            Real &x2max = size.d_view(m).x2max;
            Real x2v = CellCenterX(j-js, indcs.nx2, x2min, x2max);

            Real &x3min = size.d_view(m).x3min;
            Real &x3max = size.d_view(m).x3max;
            Real x3v = CellCenterX(k-ks, indcs.nx3, x3min, x3max);
            bool is_ghost = (i < is) || (i > ie) ||
                            (j < js) || (j > je) ||
                            (k < ks) || (k > ke);

            printf("Density was nontrivially adjusted on MeshBlock %d!\n"
                   "  Grid index: (i=%d, j=%d, k=%d)\n"
                   "  Physical position: (%g, %g, %g)\n"
                   "  D (old): %.17g\n"
                   "  D (new): %.17g\n"
                   "  Ghost zone? %s\n",
                   m, i, j, k,
                   x1v, x2v, x3v, cons_pt_old[CDN], cons_pt[CDN],
                   is_ghost ? "true" : "false");
          }*/
          cons(m, IDN, k, j, i) = cons_pt[CDN]*sdetg;
          cons(m, IM1, k, j, i) = cons_pt[CSX]*sdetg;
          cons(m, IM2, k, j, i) = cons_pt[CSY]*sdetg;
          cons(m, IM3, k, j, i) = cons_pt[CSZ]*sdetg;
          cons(m, IEN, k, j, i) = cons_pt[CTA]*sdetg;
          for (int n = 0; n < nscal; n++) {
            cons(m, nhyd + n, k, j, i) = cons_pt[CYD + n]*sdetg;
          }
        }
      }
    }, Kokkos::Sum<int>(count_errs));

    if (floors_only) {
      ps.GetEOSMutable().SetPrimitiveFloorFailure(prim_failure);
      ps.GetEOSMutable().SetConservedFloorFailure(cons_failure);
    } else {
      nerrs += count_errs;
    }
  }

  // Get the transformed magnetosonic speeds at a point in a given direction.
  KOKKOS_INLINE_FUNCTION
  void GetGRFastMagnetosonicSpeeds(Real& lambda_p, Real& lambda_m,
                                   Real prim[NPRIM], Real bsq, Real g3d[NSPMETRIC],
                                   Real beta_u[3], Real alpha, Real gii,
                                   int pvx, Real c_visc_sq = 0.0) const {
    Real uu[3] = {prim[PVX], prim[PVY], prim[PVZ]};
    Real usq = Primitive::SquareVector(uu, g3d);
    int index = pvx - PVX;

    // Get spacetime quantities
    Real Wsq = 1.0 + usq;
    Real ialpha = 1.0/alpha;
    Real W = sqrt(Wsq);
    Real u0 = W*ialpha;
    Real u1 = uu[index] - u0*beta_u[index];
    Real g00 = -ialpha*ialpha;
    Real g01 = -g00*beta_u[index];
    Real g11 = gii - g01*beta_u[index];

    // Calculate the sound speed and the Alfven speed
    Real cs = ps.GetEOS().GetSoundSpeed(prim[PRH], prim[PTM], &prim[PYF]);
    Real csq = fmin(cs*cs + c_visc_sq, 0.99);
    Real H = ps.GetEOS().GetBaryonMass()*prim[PRH]*
             ps.GetEOS().GetEnthalpy(prim[PRH], prim[PTM], &prim[PYF]);
    Real vasq = bsq/(bsq + H);
    Real cmsq = csq + vasq - csq*vasq;

    // Set fast magnetosonic speed in appropriate coordinates
    Real a = u0*u0 - (g00 + u0*u0)*cmsq;
    Real b = -2.0 * (u0 * u1 - (g01 + u0 * u1) *cmsq);
    Real c = u1*u1 - (g11 + u1*u1)*cmsq;
    Real a1 = b / a;
    Real a0 = c / a;
    Real s = fmax(a1*a1 - 4.0 * a0, 0.0);
    s = sqrt(s);
    lambda_p = (a1 >= 0.0) ? -2.0 * a0 / (a1 + s) : (-a1 + s) / 2.0;
    lambda_m = (a1 >= 0.0) ? (-a1 - s) / 2.0 : -2.0 * a0 / (a1 - s);
  }

  // A function for converting PrimitiveSolver errors to strings
  KOKKOS_INLINE_FUNCTION
  static const char * ErrorToString(Primitive::Error e) {
    switch(e) {
      case Primitive::Error::SUCCESS:
        return "SUCCESS";
        break;
      case Primitive::Error::RHO_TOO_BIG:
        return "RHO_TOO_BIG";
        break;
      case Primitive::Error::RHO_TOO_SMALL:
        return "RHO_TOO_SMALL";
        break;
      case Primitive::Error::NANS_IN_CONS:
        return "NANS_IN_CONS";
        break;
      case Primitive::Error::MAG_TOO_BIG:
        return "MAG_TOO_BIG";
        break;
      case Primitive::Error::BRACKETING_FAILED:
        return "BRACKETING_FAILED";
        break;
      case Primitive::Error::NO_SOLUTION:
        return "NO_SOLUTION";
        break;
      default:
        return "OTHER";
        break;
    }
  }

  // A function for checking for NaNs in the conserved variables.
  KOKKOS_INLINE_FUNCTION
  static int CheckForConservedNaNs(const Real cons_pt[NCONS]) {
    int nans = 0;
    if (!isfinite(cons_pt[CDN])) {
      Kokkos::printf("D is NaN!\n"); // NOLINT
      nans = 1;
    }
    if (!isfinite(cons_pt[CSX])) {
      Kokkos::printf("Sx is NaN!\n"); // NOLINT
      nans = 1;
    }
    if (!isfinite(cons_pt[CSY])) {
      Kokkos::printf("Sy is NaN!\n"); // NOLINT
      nans = 1;
    }
    if (!isfinite(cons_pt[CSZ])) {
      Kokkos::printf("Sz is NaN!\n"); // NOLINT
      nans = 1;
    }
    if (!isfinite(cons_pt[CTA])) {
      Kokkos::printf("Tau is NaN!\n"); // NOLINT
      nans = 1;
    }

    return nans;
  }

  KOKKOS_INLINE_FUNCTION
  static void DumpPrimitiveVars(const Real prim_pt[NPRIM]) {
    Kokkos::printf("Primitive vars: \n" // NOLINT
           "  rho = %.17g\n"
           "  ux  = %.17g\n"
           "  uy  = %.17g\n"
           "  uz  = %.17g\n"
           "  P   = %.17g\n"
           "  T   = %.17g\n",
           prim_pt[PRH], prim_pt[PVX], prim_pt[PVY],
           prim_pt[PVZ], prim_pt[PPR], prim_pt[PTM]);
  }
};
#endif  // EOS_PRIMITIVE_SOLVER_HYD_HPP_
