#ifndef PARTICLES_PARTICLES_HPP_
#define PARTICLES_PARTICLES_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file particles.hpp
//  \brief definitions for Particles class

#include <cstdint>
#include <cstdio>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "athena.hpp"
#include "parameter_input.hpp"
#include "tasklist/task_list.hpp"
#include "bvals/bvals.hpp"
#include "particles/nrpic_external.hpp"
#include "particles/nrpic_threads.hpp"
#include "particles/nrpic_kernels.hpp"

// forward declarations

// constants that enumerate ParticlesPusher options
enum class ParticlesPusher {drift, leap_frog, lagrangian_tracer, lagrangian_mc,
                            nrpic_midpoint, nrpic_boris, nrpic_newton, nrpic_vlasov};

// constants that enumerate ParticleTypes
enum class ParticleType {cosmic_ray, nrpic};

// Additional array indices used by particles of type "nrpic".  Positions are stored in
// IPX,IPY,IPZ and the covariant spatial four-velocity components u_i (momentum per unit
// rest mass) in IPVX,IPVY,IPVZ.
// rest mass and proper time.  m > 0: particle with sources; m = 0: tracer, a test
// particle on a timelike geodesic without sources (a null particle only with
// <particles> zero_mass = null); m = -t_e < 0: null particle (light ray) emitted at the
// time t_e, whose proper-time slot holds the affine parameter
enum NrpicRealIndex {IPM=6, IPTAU=7, IPQ=8, NRPIC_NRDATA=9};
// species; state of the pericentre counter (2 x number of passages + 1 while the
// particle approaches the centre; nrpic_accretion.cpp)
enum NrpicIntIndex  {PSP=2, PPERI=3, NRPIC_NIDATA=4};
// Layout of the metric arrays seen by the pushers
enum NrpicMetricIndex {NRM_ALP=0, NRM_BX=1, NRM_BY=2, NRM_BZ=3, NRM_GXX=4, NRM_GXY=5,
                       NRM_GXZ=6, NRM_GYY=7, NRM_GYZ=8, NRM_GZZ=9, NRM_NVAR=10};

// source of the metric used by the nrpic pushers
enum class NrpicMetric {mesh, kerr_schild, kerr_schild_sph, boyer_lindquist, lattice};

//----------------------------------------------------------------------------------------
//! \struct NrpicOptions
//  rief run-time options of the numerical-relativity particle-in-cell module

struct NrpicOptions {
  NrpicMetric metric;   // where the pushers take the metric from
  int triad;            // triad gauge of the Boris pusher (nrpic::TriadKind)
  Real tol;             // convergence threshold of the implicit iterations
  int maxit;            // maximum number of implicit iterations
  Real mass, spin;      // parameters of the analytic Kerr metrics
  Real lattice_dx;      // spacing of the virtual lattice (metric = lattice)
  bool deposit;         // deposit particle stress-energy onto the mesh
  int nfilter;          // number of binomial filter passes applied to the sources
  bool filter_compensate;  // follow them by one pass (-c, 1+2c, -c)^3 that cancels
                           // the second moment of the binomial passes (c = nfilter/4)
  Real filter_comp_c;      // c of that pass if >= 0 (default -1: nfilter/4)
  bool filter_densitized = false;  // apply binomial/comp filters on densitized sqrt(gamma)*Tmunu
  bool filter_bianchi_flux = false; // filter coordinate-velocity flux moments (E, v^i E, v^i v^j E)
                                    // and reconstruct local S_i, S_ij via cell ADM metric so
                                    // d_t(sqrt(g) E) + d_i[sqrt(g)(alpha S^i - beta^i E)] = 0
  bool variational_pic = false;     // Exact variational spherical-Gaussian GR-PIC:
                                    // deposits W_sigma(r)*m*W_loc*(1, V_i, V_i V_j) directly and
                                    // gathers dP_j/dt via exact 6th-order FD over the same cloud
  Real variational_sigma = 0.0;     // Gaussian cloud width sigma (M); <= 0 auto from dx & nfilter
  int  variational_nrad  = 10;      // half-width of cubic cloud stencil in cells (max 16)
  bool variational_itd = false;     // GPU-parallel variational adjoint B-spline ITD (R = P^T)
                                    // unsharpened positive B-spline gather/scatter with analytic dW
  bool picard_glrk = false;         // 3-level quadratic time interpolation + Picard-GLRK coupling
  int  picard_sweeps = 3;           // number of stage-consistent Picard sweeps (1..8)
  bool emri_puncture = false;       // C^4 Detweiler-Whiting / split-metric puncture subtraction hook
  Real emri_r_in = 1.0;             // inner C^4 puncture window radius (proper distance)
  Real emri_r_out = 3.0;            // outer C^4 puncture window radius (proper distance)
  Real emri_r_soft = 0.05;          // regularization softening scale inside puncture core
  bool emri_effective_source = false; // deposit C^4 proper-metric Wendland effective source
  int  emri_punc_tag = 0;           // particle tag of EMRI secondary body (or -1 for all massive)
  bool filter_metric_conservative = false;  // self-adjoint metric-weighted flux-conservative filter
  bool filter_mcons_unsplit = false;       // 7-pt unsplit self-adjoint mcons + active-block skip
  Real filter_mcons_kappa = -1.0;          // unsplit mcons coeff (<0 -> 1/12 unconditional positive)
  bool field_constraints;  // field dumps also hold the constraints, Khat, Theta, lapse
  bool interp_bspline;     // metric at the particles by the cubic spline through the
                           // nodes instead of the Catmull-Rom reconstruction
  nrpic::InterpMode interp_mode = nrpic::InterpMode::hermite;
  Real dt_expansion;       // > 0: step limited to this fraction of the expansion time
                           // 3/|mean(alpha Khat)| (cosmological runs)
  Real deposit_comp_c;     // > 0: pass (-c, 1+2c, -c)^3 on the deposited densities, before
                           // the division by sqrt(gamma), compensating the cloud
  Real deposit_comp_limit; // > 0: that pass in flux form, each face flux at most this
                           // fraction of the smaller neighbouring energy density
  Real deposit_comp_c2;    // fourth-order term of the pass, (c2/16) x fourth difference
                           // (8/45, 37/120, 7/15 for the linear, quadratic, cubic cloud)
  int deposit_max_level;  // finest refinement level on which a cloud is represented
  bool deposit_adaptive;  // choose the level of each cloud from the local density
  int deposit_min_level;  // coarsest level of a cloud with the adaptive choice
  Real deposit_ppc;       // target number of particles per cloud cell
  int deposit_max_coarsen;  // a cloud is at most this many levels coarser than the
                            // particle's own MeshBlock (31: no limit)
  Real alpha_exc;       // particles with interpolated lapse below this are removed
  Real ah_exc_factor;   // particles inside this fraction of a horizon radius are removed
  int hist_dcycle;      // cycles between history records (0 = off)
  int traj_dcycle;      // cycles between trajectory records (0 = off)
  int cstat_dcycle;     // cycles between constraint-statistics records (0 = off)
  int cons_dcycle;      // cycles between records of the conservation of the deposited
                        // matter on the mesh (0 = off)
  int line_dcycle;      // cycles between records of the fields along an x1 line (0 = off)
  int traj_ntrack;      // particles with tag < traj_ntrack are recorded
  Real snap_dt;         // time between full particle snapshots (<= 0 = off)
  Real probe[3];        // position of the lapse/energy-density probe
  int nprobe;           // number of additional probes (at most 8)
  Real probes[8][3];    // their positions
  bool periodic[3];     // periodic mesh direction: particles and their clouds wrap
  Real dom_min[3];      // lower edge and length of the mesh in each direction
  Real dom_len[3];
  Real lambda;          // cosmological constant, added to the sources as vacuum energy
  bool source_density;  // hand the spacetime solver densities (sources x sqrt(gamma)),
                        // converted with the volume element of each of its stages
  bool source_extrap;   // ... extrapolated to the middle of the step from the last two
                        // deposits, D = 3/2 D^n - 1/2 D^(n-1)
  bool source_stage_extrap = false;  // Scheme A: stage-accurate positivity-limited
                                     // interior reconstruction D^{(s)} in Z4c::CalcRHS
  bool source_stage_lagrangian = false;  // Exact Lagrangian per-stage particle deposit
                                         // at t^n + c_s dt (eliminates Bugs 7 & 8)
  int matter_stride = 1;             // multi-rate matter cadence: push/deposit every K_m Z4c steps
  int deposit_shape;    // degree of the B-spline cloud of the deposit: 1 (cloud in
                        // cell), 2 (triangular shaped cloud), 3 (piecewise cubic)
  Real curv_dt;         // time between curvature diagnostics (<= 0 = off)
  bool curv_slice;      // also write the cut through the plane y = curv_plane_y
  Real curv_plane_y;
  // ---- Newtonian mode (<particles> pusher = newton; particles/nrpic_newton.cpp) ----
  bool newton = false;      // Newtonian gravity: Poisson equation and kick-drift-kick
  int newton_expansion = 0; // 0: no expansion (a = 1); 1: comoving coordinates and
                            // conformal time t with a = (1 + hubble t/n)^n
  Real newton_hubble = 0.0;    // Hubble rate at t = 0, where a = 1
  Real newton_exponent = 2.0;  // n (2: matter era, 1: radiation era)
  Real newton_cfl = 0.0;       // > 0: step at most this fraction of dx/max|dx/dt|
  Real newton_mg_tol = 0.0;    // > 0: the Poisson solve may end when the defect norm
                               // is this fraction of the norm of the source
  // ---- meaning of a particle without rest mass (<particles> zero_mass) ----
  bool zero_mass_null = false; // false (tracer): m = 0 is a test particle on a timelike
                               // geodesic that carries no sources; true (null): m = 0
                               // follows a null geodesic on the mesh metric, the rule of
                               // releases core-v0.2 and core-v0.3
  // ---- refined meshes in periodic runs (package cosmo-amr) ----
  bool deposit_fine = false;   // <particles> deposit_fine_shape: where the cells of a
                               // cloud are coarser than the leaf cells, the weight of
                               // each cloud cell is distributed over its leaf cells to
                               // first order (weight and slope of the assignment
                               // function), not as a constant
};

//----------------------------------------------------------------------------------------
//! \struct NrpicRegionOptions
//  \brief options of the constraint norms inside and outside spheres (nrpic_region.cpp)

struct NrpicRegionOptions {
  int dcycle = 0;                       // <particles> region_dcycle (0: off)
  Real center[3] = {0.0, 0.0, 0.0};     // region_x1, region_x2, region_x3
  int nsphere = 0;                      // number of radii region_radius1..4
  Real radius[4] = {0.0, 0.0, 0.0, 0.0};
  int horizon = -1;                     // region_horizon: index of a horizon finder
  Real horizon_factor = 1.0;            // region_horizon_factor
};

//----------------------------------------------------------------------------------------
//! \struct NrpicKickOptions
//  \brief options and state of the test kick with reproducible random numbers
//  (nrpic_kick.cpp)

struct NrpicKickOptions {
  bool on = false;           // <particles> test_kick
  int mode = 0;              // 0: three normal deviates, 1: random direction
  int key = 0;               // 0: tag, 1: tag and MeshBlock, 2: tag and call count
  Real sigma = 0.0;          // size of the kick
  Real prob = 1.0;           // probability of a kick per step (mode 1)
  std::uint64_t seed = 0;    // seed of the run (<job> rng_seed)
  std::int64_t ncalls = 0;   // kicks applied since the executable started
};

//----------------------------------------------------------------------------------------
//! \struct NrpicCollideOptions
//  \brief options of the Monte Carlo collision operator (nrpic_collide.cpp)

struct NrpicCollideOptions {
  bool on = false;           // <particles> collisions
  Real sigma = 0.0;          // cross-section per unit mass (code units)
  int model = 0;             // velocity dependence (nrpic::CollSigmaModel)
  Real sigma_w = 1.0;        // its velocity scale
  Real pmax = 0.1;           // largest pair probability per sub-step aimed at
  int subcycle = 0;          // 0: sub-steps from the speeds of the cell, 1: v_Mol < 2
  int nsub_max = 1000;       // largest number of sub-steps of a cell
  int cell_factor = 1;       // a collision cell is a block of cell_factor^3 mesh cells
  int weights = 0;           // 0: equal rest masses required, 1: Nanbu-Yonemura
  int hist_dcycle = 1;       // cycles between records of <basename>.coll.hst
  int dump_cycle = -1;       // cycle whose collision step is dumped
  bool budget = false;       // record the energy with the metric at the particles
  std::uint64_t seed = 0;    // seed of the run (<job> rng_seed)
  int face_maxlev = -1;      // finest level of the tabulated face positions
  bool face_warned = false;  // the warning about MeshBlock edges has been printed
  int energy = 0;            // <particles> coll_energy: 0 the pair conserves its energy
                             // with the metric of the cell centre, 1 with the metric at
                             // each particle (canonical energy alpha W - beta^i u_i)
  bool ext = false;          // coll_energy is present: history columns 32 to 35
  int coll_mode = 0;         // <particles> coll_mode: 0=binary MC, 1=ap_aw (GPU AP Max-Entropy
                             // Juttner Anderson-Witting/BGK), 2=hybrid_sidm (MC thin + AP thick)
  Real aw_c_factor = 2.0/3.0;// Chapman-Enskog transport calibration c_AW (default 2/3)
  int hybrid_nsub_thresh = 4;// nsub threshold to switch from binary MC to AP-AW in hybrid_sidm
  bool ap_conserve_number = true; // conserve particle number + 4-momentum in AP Max-Entropy AW
  bool ap_h_theorem_check = true; // evaluate exact discrete H-theorem & entropy production
};

//----------------------------------------------------------------------------------------
//! \struct NrpicPerturbOptions
//  \brief radial force on all particles during an interval (nrpic_perturb.cpp)

struct NrpicPerturbOptions {
  bool on = false;           // <particles> perturb_gamma is present and not zero
  Real gamma = 0.0;          // du_i/dt += gamma (x^i - c^i)/|x - c|
  Real tstart = 0.0;         // the force acts for tstart <= t < tstart + duration
  Real duration = 0.0;
  Real centre[3] = {0.0, 0.0, 0.0};
};

//----------------------------------------------------------------------------------------
//! \struct NrpicIdSolveOptions
//  \brief options of the initial-data solver (nrpic_idsolve.cpp)

struct NrpicIdSolveOptions {
  bool on = false;           // <particles> id_solve
  int residual = 0;          // 0: constraint monitor of the code, 1: seven-point stencil
  Real tol = 1.0e-10;        // largest residual over the largest term of the equation
  int maxit = 60;            // outer (Newton) iterations
  Real lin_tol = 1.0e-3;     // conjugate gradients: residual over right side
  int lin_maxit = 50;        // conjugate-gradient steps of one linear solve
  Real mg_tol = 1.0e-3;      // defect over source at which a preconditioner solve ends
  int psi_init = 0;          // start value: 0 trial conformal factor, 1 psi = 1
  bool dump = false;         // write <basename>.idsolve.bin
  bool vector = false;       // also solve the momentum constraint for W (id_vector)
  int vec_residual = 1;      // vector residual: 1 stencil form, 0 constraint monitor
  Real vec_tol = 1.0e-10;    // tolerance of the vector part (id_vector_tol)
  // second pass (tracks/core/interfaces/id_solver2.md)
  int far = 1;               // faces: 1 multipole far field under the 1/r fill, 0 plain
  int far_lmax = 4;          // highest multipole order of the far field (0 to 4)
  Real far_radius = 1.0;     // moments from the sphere of this fraction of the box
  int npunc = 0;             // punctures of the problem generator (singular part of psi)
  Real punc_radius = 0.0;    // stencil residual within this distance of a puncture
  int lin_solver = 0;        // linear solver: 0 conjugate gradients, 1 BiCGStab
};

//----------------------------------------------------------------------------------------
//! \struct NrpicXctsOptions
//! \brief options of the GPU-accelerated XCTS initial-data solver (nrpic_xcts.cpp)

struct NrpicXctsOptions {
  bool on = false;           // <particles> id_xcts
  int solver = 1;            // 0: legacy Cartesian FD/MG, 1: GPU multi-domain Spectral/DG (SpECTRE-grade)
  int bg = 0;                // 0: superposed Kerr-Schild (sks), 1: conformally flat (flat)
  int residual = 1;          // 0: code (Z4c ADMConstraints H,M), 1: compact FD stencil
  int fd_order = 6;          // spatial FD order (4 or 6, capped by 2*ng)
  int ah_bc = 0;             // 0: cook_pfeiffer, 1: ks_dirichlet
  Real rexc_fac = 1.0;       // default excision radius factor r_exc = rexc_fac * r_+
  Real rstuff_fac = 0.50;    // default Turducken stuffing radius factor r_stuff = fac * r_+
  bool keep_gauge = true;    // pass solved XCTS (alpha, beta_inert) to Z4c
  Real omega[3] = {0.0, 0.0, 0.0};  // helical co-rotation vector Omega_0
  Real adot = 0.0;           // radial expansion/inspiral rate a_dot_0
  Real cm[3] = {0.0, 0.0, 0.0};     // center of co-rotation / radial velocity
  Real tol = 1.0e-8;         // outer Newton relative tolerance
  int maxit = 25;            // max outer Newton iterations
  Real lin_tol = 1.0e-2;     // base inner FGMRES relative tolerance
  int gmres_restart = 15;    // FGMRES Krylov restart size m
  int gmres_maxit = 30;      // max inner FGMRES iterations per Newton step
  Real mg_tol = 1.0e-2;      // multigrid Poisson preconditioner tolerance
  int far = 1;               // outer faces: 1 multipole far field, 0 plain 1/r
  int far_lmax = 4;          // highest multipole order (0..4)
  Real far_radius = 0.90;    // sphere fraction for multipole moments
  bool dump = false;         // reserved binary diagnostic flag
  bool skip_solve = false;   // skip Newton solve (use background + stuffing only)
  // Spectral / SIP-DG options (xcts_solver = spectral)
  int spec_n = 10;           // LGL polynomial nodes per element dimension (4..16)
  int spec_nshells = 2;      // radial spectral shells around each excised BH / compact object
  int spec_href = 0;         // uniform h-refinement levels (0..1)
  Real spec_rout = 1.0e9;    // outer compactified boundary radius (Dirichlet = background)
  Real spec_pen = 4.0;       // SIP-DG penalty factor C_pen
  int spec_smoother_it = 3;  // overlapping Schwarz pre/post smoothing sweeps per MG level
  int spec_sub_gmres = 6;    // inner subdomain GMRES iterations for fine/mid Schwarz smoother
  bool check_jac = false;    // finite-difference verification of exact Dual1 Jacobian
  bool tune_params = false;  // SpECTRE-style outer Broyden mass/spin control loop
  int tune_maxit = 8;        // max outer parameter-control iterations
  Real tune_tol = 1.0e-7;    // target horizon mass/spin tolerance
  bool tune_virial = false;  // also tune xcts_omega for M_ADM == M_Komar virial balance
  int nbh = 0;               // number of Kerr-Schild BHs
  std::vector<Real> bh_data; // 13 Reals/BH: x(3), mass, a(3), v(3), w, rexc_f, rstuff_f
  std::vector<Real> bh_targets; // 4 Reals/BH: target_mass, target_chi1, target_chi2, target_chi3
};

//----------------------------------------------------------------------------------------
//! \struct NrpicAccOptions
//! \brief options of the accretion diagnostics (nrpic_accretion.cpp): record of removed
//! particles, particle flux through coordinate spheres, pericentre counter

struct NrpicAccOptions {
  bool on = false;           // spheres or pericentre counter: the push is bracketed
  bool record = false;       // <particles> removal_record: <basename>.removed.bin
  int nsphere = 0;           // acc_nsphere: number of flux spheres (at most 4)
  Real radius[4] = {0.0, 0.0, 0.0, 0.0};   // acc_radius1 .. acc_radius4 (coordinate)
  int tracker = -1;          // acc_tracker: puncture tracker that carries the centre
  Real center[3] = {0.0, 0.0, 0.0};        // acc_x1 .. acc_x3: fixed centre otherwise
  bool peri = false;         // peri_count: count pericentre passages of each particle
  Real peri_rmax = -1.0;     // > 0: only passages closer to the centre than this
  int dcycle = 0;            // acc_dcycle: cycles between records of <basename>.acc.hst
};

//----------------------------------------------------------------------------------------
//! \struct NrpicExternalOptions
//! \brief external gravity of the Newtonian mode (nrpic_external.hpp): a fixed point
//! mass and the linear acceleration of a homogeneous background

struct NrpicExternalOptions {
  Real pm_mass = 0.0;        // newton_pm_mass: mass of the point mass (0: none)
  Real pm_x[3] = {0.0, 0.0, 0.0};          // newton_pm_x1 .. x3: its position
  Real pm_soft = 0.0;        // newton_pm_soft: softening length s of -G M/(r^2 + s^2)^(1/2)
  bool pm_soft_physical = false;           // newton_pm_soft_frame = physical: s/a
  Real bg_t0 = 0.0;          // newton_bg_t0 > 0: acceleration -(2/9) x/(t0 + t)^2 of
                             // a matter-era background (no expansion of the coordinates)
};

//----------------------------------------------------------------------------------------
//! \brief EMV pusher, interpolation, deposition, and well-balanced mode enums

namespace nrpic {
enum class EmvPusher  : int { midpoint = 0, gl4 = 1 };
enum class EmvInterp  : int {
  linear = 0, hermite = 1, bspline = 2, quintic = 3,
  bspline_itd_tsc = 4, bspline_itd_pcs = 5
};
enum class EmvDeposit : int { esirkepov = 0, bspline = 1 };
enum class EmvMpMode  : int { equilibrium = 0, spherical = 1, tetrad_mp = 2, gpg_extremal = 3 };
} // namespace nrpic

//----------------------------------------------------------------------------------------
//! \struct NrpicEmvOptions
//! \brief Run-time options for relativistic charged kinetic particles & EMV coupling
//! (particles/nrpic_emv.{hpp,cpp}). Inactive (on == false) for neutral NRPIC runs.

struct NrpicEmvOptions {
  bool on = false;                   // master EMV switch (false for pure neutral NRPIC)
  bool deposit_current = false;      // deposit (rho_Q, calJ^i) into pmaxwell->u_j
  bool stage_deposit = false;        // deposit stage-accurate current in before_stagen
  bool stage_esirkepov = true;       // use exact telescoping stage-ray Esirkepov (never CIC overwrite)
  bool tetrad_momentum = false;      // evolve in comoving/Eulerian orthonormal tetrad momentum
  bool well_balanced_mp = false;     // Well-Balanced Majumdar-Papapetrou extremal split
  nrpic::EmvPusher  pusher  = nrpic::EmvPusher::gl4;
  nrpic::EmvInterp  interp  = nrpic::EmvInterp::quintic;
  nrpic::EmvDeposit deposit = nrpic::EmvDeposit::esirkepov;
  nrpic::EmvMpMode  mp_mode = nrpic::EmvMpMode::equilibrium;
  Real q_over_m = 0.0;               // default uniform charge-to-mass ratio q/m
  Real tol = 1.0e-12;                // implicit EMV pusher convergence tolerance
  int maxit = 60;                    // max implicit iterations per substep
  int max_subcycles = 64;            // symplectic subcycling cap for stiff omega_c * dt
  Real mp_center[3] = {0.0, 0.0, 0.0}; // center for spherical MP mode
  Real mp_sign = 0.0;                // equilibrium charge sign (+1, -1, or 0=auto)
  int nfilter_j = 0;                 // optional binomial smoothing passes on u_j (default 0)
  int hist_dcycle = 0;               // cycles between <basename>.emv.hst records (0=off)
  Real freeze_alpha = 0.0;           // freeze particle push when alpha < freeze_alpha (conserves Q)
  Real freeze_chi = 0.0;             // freeze particle push when chi < freeze_chi (conserves Q)
  bool requested_gl4 = false;        // set by Particles ctor if <particles> pusher = gl4
};

//----------------------------------------------------------------------------------------
//! \struct ParticlesTaskIDs
//  \brief container to hold TaskIDs of all particles tasks

struct ParticlesTaskIDs {
  TaskID savemet;
  TaskID excise;
  TaskID collide;
  TaskID deposit;
  TaskID diag;
  TaskID push;
  TaskID newgid;
  TaskID count;
  TaskID irecv;
  TaskID sendp;
  TaskID recvp;
  TaskID csend;
  TaskID crecv;
  TaskID vlv_prep;
  TaskID vlv_metric;
  TaskID vlv_step;
  TaskID vlv_excise;
  TaskID vlv_coll;
  TaskID stage_dep;
};

namespace particles {

//----------------------------------------------------------------------------------------
//! \class Particles

class Particles {
  friend class ParticlesBoundaryValues;
 public:
  Particles(MeshBlockPack *ppack, ParameterInput *pin);
  ~Particles();

  // data
  ParticleType particle_type;
  int nprtcl_thispack;             // number of particles this MeshBlockPack
  int nrdata, nidata;
//  DvceArray1D<int>  prtcl_gid;     // GID of MeshBlock containing each par
//  DvceArray2D<Real> prtcl_pos;     // positions
//  DvceArray2D<Real> prtcl_vel;     // velocities
  DvceArray2D<Real> prtcl_rdata;   // real number properties each particle (x,v,etc.)
  DvceArray2D<int>  prtcl_idata;   // integer properties each particle (gid, tag, etc.)
  Real dtnew;
  Real dt_user = 0.0;          // <particles> dt (upper limit of the step)
  DvceArray5D<Real> cons_new, cons_old, cons_d2;   // conservation diagnostic
  DvceArray5D<Real> met0s, met1s, met_work;        // sharpened metric (interp = bspline)
  int cons_valid = 0;
  Real cons_dt_prev = 0.0;
  Real dt_probe_old = -1.0;    // previous step (third-order proper time of the probes)

  ParticlesPusher pusher;

  // Boundary communication buffers and functions for particles
  ParticlesBoundaryValues *pbval_part;

  // container to hold names of TaskIDs
  ParticlesTaskIDs id;

  // functions...
  void CreateParticleTags(ParameterInput *pin);
  void AssembleTasks(std::map<std::string, std::shared_ptr<TaskList>> tl);
  TaskStatus Push(Driver *pdriver, int stage);
  TaskStatus NewGID(Driver *pdriver, int stage);
  TaskStatus SendCnt(Driver *pdriver, int stage);
  TaskStatus InitRecv(Driver *pdriver, int stage);
  TaskStatus SendP(Driver *pdriver, int stage);
  TaskStatus RecvP(Driver *pdriver, int stage);
  TaskStatus ClearSend(Driver *pdriver, int stage);
  TaskStatus ClearRecv(Driver *pdriver, int stage);

  // ---- numerical-relativity particle-in-cell (particle_type = nrpic) ----
  bool is_nrpic = false;
  NrpicOptions nropt;
  std::string nr_basename;         // basename of the output files
  std::string nr_particle_file;    // particle input file of a new run (may be empty)
  std::vector<Real> nr_inline;     // particles listed in the input file (7 per particle)
  std::vector<Real> nr_inline_q;   // optional inline per-particle electric charge pN_q
  std::vector<bool> nr_inline_has_q;
  DvceArray5D<Real> met0;          // alpha, beta^i, gamma_ij at t^n
  DvceArray5D<Real> met1;          // alpha, beta^i, gamma_ij at t^{n+1}
  DvceArray5D<Real> met_prev, met_prevs; // optional t^{n-1} metric for quadratic time interp
  bool met_prev_valid = false;     // true when met_prev holds valid t^{n-1} slice on current mesh
  Real met_dt_prev = 0.0;          // previous step size dt^{n-1} for quadratic time coupling
  DvceArray5D<Real> tm_work;       // work array for the source filter
  DvceArray4D<Real> sg_work;       // sqrt(det(gamma_ij)) cache for metric-conservative filter
  // block-boundary-only face fluxes for metric-conservative AMR refluxing (2 faces/dir)
  DvceArray5D<Real> bflx_x1, bflx_x2, bflx_x3;
  DvceArray1D<int> mb_filt_active, mb_sg_valid;  // per-block active/cached metric flags (unsplit mcons)
  int matter_substep = 0;            // Z4c subcycles elapsed in current matter macro-step
  Real matter_t_start = 0.0;         // start coordinate time of current matter macro-step
  Real matter_dt_accum = 0.0;        // accumulated Z4c dt across current matter macro-step
  Real matter_step_dt = 0.0;         // full dt_matter on the active push/deposit cycle
  bool matter_step_active = true;    // true when after_timeintegrator executes matter tasks
  bool tm_is_densitized = false;   // true while u_tmunu holds sqrt(gamma)*Tmunu before filter
  nrpic::ThreadDeposit thread_dep; // deposit target of a threaded build (nrpic_threads.hpp)
  DvceArray5D<Real> tm_prev;       // source densities of the previous deposit
  bool tm_prev_valid = false;      // tm_prev belongs to the current mesh
  DvceArray2D<Real> stage_rdata_save;  // saved particle state during NrpicStageDeposit
  DvceArray2D<int>  stage_idata_save;
  DvceArray4D<Real> e_prev;        // sqrt(gamma) E of the previous deposit
  bool e_prev_valid = false;       // e_prev belongs to the current mesh
  DvceArray5D<Real> coarse_tm;     // coarse sources (ghost exchange with SMR/AMR)
  MeshBoundaryValuesCC *pbval_tm = nullptr;
  bool metric_is_static = true;    // true unless Z4c evolves the spacetime
  // run statistics (persist across restarts)
  Real tau_probe = 0.0;            // proper time of the normal observer at the probe
  Real alpha_probe = 1.0;          // lapse at the probe
  Real e_probe = 0.0;              // deposited energy density at the probe
  Real tau_probes[8] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0};   // additional probes
  Real alpha_probes[8] = {1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0};
  Real e_probes[8] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
  // lapse at the probes one step earlier (index 0: the main probe) for the third-order
  // integration of their proper time; negative: not available
  Real alpha_probe_old[9] = {-1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0};
  long n_bad_det_total = 0;        // cells whose sources were zeroed (det <= 0), summed
  int n_bad_det_reports = 0;       // number of such events reported so far
  Real mass_excised = 0.0;         // rest mass removed by excision
  Real mass_escaped = 0.0;         // rest mass removed at the domain boundary
  int  n_excised = 0, n_escaped = 0;
  int  snap_number = 0;
  Real snap_next_time = 0.0;
  int  curv_number = 0;
  Real curv_next_time = 0.0;
  int nfield_times = 0;          // times at which the energy density is dumped
  Real field_times[16];
  int field_next = 0;
  std::vector<double> ts_restart;      // source densities read from a restart file
  std::int64_t ts_restart_dims[5] = {0, 0, 0, 0, 0};
  // statistics of the last step
  int  push_maxit = 0, push_unconverged = 0;
  Real sum_m = 0.0, sum_mw = 0.0, sum_mu[3] = {0.0, 0.0, 0.0};
  Real dep_sum[4] = {0.0, 0.0, 0.0, 0.0};   // mesh integrals of E, S_i sqrt(gamma) dV
  Real dep_sum_filt[4] = {0.0, 0.0, 0.0, 0.0};   // the same after the filter

  void NrpicInit(ParameterInput *pin);
  void SetNumberOfParticles(int n);
  void NrpicCreateParticles();
  void NrpicLoadParticleFile(const std::string &fname);
  void NrpicFillMetric(DvceArray5D<Real> &met);
  void NrpicSharpenMetric(DvceArray5D<Real> &met, DvceArray5D<Real> &mets);
  void NrpicAssignBlocks();
  void NrpicRemoveFlagged();
  void NrpicDepositSources();
  bool NrpicVariationalEval(const Real xp[3], const Real p_in[3],
                            const DvceArray5D<Real> &mA, const DvceArray5D<Real> &mB,
                            Real frac, Real v_out[3], Real f_out[3], bool need_force,
                            Real *w_out = nullptr);
  void NrpicVariationalDepositSources();
  void NrpicVariationalPush(Real dt, bool update_tau);
  void NrpicNormalizeDensitizedSources(bool update_filt_sum);
  void NrpicFilterPass(const Real w0, const Real w1);
  void NrpicFilterPassMetricConservative(const Real kappa, const bool reverse_dirs);
  void NrpicFilterPassMetricConservativeUnsplit(const Real kappa);
  Real MatterStepDt() const {
    return (nropt.matter_stride > 1 && !nropt.newton) ? matter_step_dt : pmy_pack->pmesh->dt;
  }
  Real MatterStepStartTime() const {
    return (nropt.matter_stride > 1 && !nropt.newton) ? matter_t_start : pmy_pack->pmesh->time;
  }
  bool NrpicBeginCycleMetricState();
  bool NrpicAdvanceMatterCycle(Driver *pdriver);
  void NrpicResetMatterCycleState();
  void NrpicWriteConservation(Real time, Real dt, bool header, bool write);
  void NrpicCompensateLimited(const Real c, const Real c2, const Real lim);
  void NrpicUpdateTimeStep();
  void NrpicFilterSources();
  void NrpicAddLambda();
  void NrpicStepSources();
  void NrpicProbe(Real dt);
  void NrpicInitializeSources();
  void NrpicStartup(bool res_flag);
  void NrpicReportMassless();
  void NrpicWriteHistory(Real time, int ncycle, bool header);
  void NrpicWriteConstraintStats(Real time, bool header);
  void NrpicWriteLine(Real time, bool header);
  void NrpicWriteEnergyField(Real time, int index);
  void NrpicWriteTrajectories(Real time, bool truncate);
  void NrpicWriteSnapshot(Real time);
  void NrpicWriteCurvature(Real time);
  void NrpicWriteRestart(const std::string &fname);
  void NrpicReadRestart(const std::string &fname);
  TaskStatus NrpicSaveMetric(Driver *pdriver, int stage);
  TaskStatus NrpicStageDeposit(Driver *pdriver, int stage);
  TaskStatus NrpicPush(Driver *pdriver, int stage);
  TaskStatus NrpicExcise(Driver *pdriver, int stage);
  TaskStatus NrpicDeposit(Driver *pdriver, int stage);
  TaskStatus NrpicDiagnostics(Driver *pdriver, int stage);

  // test kick with reproducible random numbers (nrpic_kick.cpp)
  NrpicKickOptions kick;
  void NrpicKickInit(ParameterInput *pin);
  void NrpicTestKick();

  // Monte Carlo & AP Max-Entropy Boltzmann/SIDM collisions (nrpic_collide.cpp)
  NrpicCollideOptions coll;
  DvceArray1D<int> coll_cell, coll_list, coll_count, coll_begin;   // cell lists
  DvceArray1D<std::uint64_t> coll_key;                             // pairing words
  DvceArray1D<Real> coll_face;                                     // face positions
  DvceArray2D<Real> coll_pmet;     // metric at the particles (coll_energy = particle)
  DvceArray2D<Real> coll_qbuf;     // per-particle tetrad momentum scratch for AP Max-Entropy AW
  Real coll_last_dS = 0.0;         // total collisional entropy production dS >= 0 (H-theorem)
  Real coll_min_cell_dS = 0.0;     // minimum per-cell entropy change dS_c
  Real coll_max_rel_dE = 0.0;      // max relative cell energy conservation residual (target <1e-15)
  Real coll_max_rel_dP = 0.0;      // max relative cell momentum conservation residual (target <1e-15)
  void NrpicCollideInit(ParameterInput *pin);
  TaskStatus NrpicCollide(Driver *pdriver, int stage);

  // ---- accretion diagnostics (particles/nrpic_accretion.cpp) ----
  NrpicAccOptions acc;
  Real acc_c0[3] = {0.0, 0.0, 0.0};   // centre at t^n
  Real acc_c1[3] = {0.0, 0.0, 0.0};   // centre at t^{n+1}
  DvceArray1D<Real> acc_dold;         // distance of each particle to the centre at t^n
  // per sphere, summed since the start: number, rest mass and energy m E of the
  // particles that crossed inwards (0-2) and outwards (3-5)
  Real acc_flux[4][6] = {{0.0, 0.0, 0.0, 0.0, 0.0, 0.0}, {0.0, 0.0, 0.0, 0.0, 0.0, 0.0},
                         {0.0, 0.0, 0.0, 0.0, 0.0, 0.0}, {0.0, 0.0, 0.0, 0.0, 0.0, 0.0}};
  Real acc_e_excised = 0.0;           // sum of m E of the excised particles
  bool acc_restart_read = false;      // the state above came from a restart file
  void NrpicAccInit(ParameterInput *pin);
  void NrpicAccCentre(Real c[3]);
  void NrpicAccSaveCentre();
  void NrpicAccBeforePush();
  void NrpicAccAfterPush();
  void NrpicAccRecordRemoved(const bool after_push);
  void NrpicAccStartRecord();
  bool acc_after_push = false;        // NrpicRemoveFlagged is called behind a push
  void NrpicAccWriteHistory(Real time, int ncycle, bool header);
  void NrpicAccWriteRestart(std::FILE *fp);
  void NrpicAccReadRestart(std::FILE *fp, const int np, HostArray2D<int> &ih);
  void NrpicAccWriteSnapshot(std::FILE *fp);

  // radial force during an interval: dynamically accessible perturbation of an
  // equilibrium (nrpic_perturb.cpp)
  NrpicPerturbOptions pert;
  void NrpicPerturbInit(ParameterInput *pin);
  void NrpicPerturbKick(const Real t0, const Real t1);
  // constraint norms inside and outside spheres on any mesh (nrpic_region.cpp)
  NrpicRegionOptions region;
  void NrpicRegionInit(ParameterInput *pin);
  void NrpicWriteRegion(Real time, int ncycle, bool header);

  // ---- Newtonian mode of the nrpic module (particles/nrpic_newton.cpp) ----
  NrpicExternalOptions next;        // fixed point mass, background acceleration
  // The potential of the Poisson equation is held in the lapse slot of met1 (the
  // other slots hold the flat metric), so that the deposit and the interpolation of
  // the relativistic mode serve unchanged.
  Driver *nw_driver = nullptr;      // the Poisson solver runs task lists of the driver
  MeshBoundaryValuesCC *pbval_phi = nullptr;   // ghost cells of the potential
  DvceArray5D<Real> nw_coarse_phi;  // coarse potential (ghost exchange, refined meshes)
  Real nw_sum[30];                  // particle sums of the last synchronised state
  Real nw_mesh[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};   // mesh sums of the last solve
  Real nw_time = 0.0, nw_a = 1.0;   // time and scale factor of that state
  Real nw_li = 0.0;                 // Layzer-Irvine integral of K da since the start
  Real nw_d3i[6] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};   // third derivative of the second
  Real nw_d3i_time = 0.0;           // moment, and the (mid-step) time it belongs to
  Real nw_pmax = 0.0;               // largest momentum per unit mass (step limit)
  Real nw_gmax = 0.0;               // largest acceleration (step limit)
  Real nw_defect = 0.0;             // defect norm of the last Poisson solve
  int nw_ncycle = 0;                // and its number of V cycles
  bool nw_valid = false;            // nw_sum holds a state of this run
  std::vector<double> nw_phi_restart;      // potential read from a restart file
  std::int64_t nw_phi_restart_dims[5] = {0, 0, 0, 0, 0};
  std::vector<double> nw_state_restart;    // diagnostic state read from a restart file

  void NrpicNewtonInit(ParameterInput *pin);
  nrpic::NewtonExternal NrpicNewtonExternal(const Real time);
  Real NrpicNewtonScale(const Real time);
  void NrpicNewtonInitialize();
  void NrpicNewtonPotential();
  void NrpicNewtonKick(const Real dt_kick, const Real time);
  void NrpicNewtonFinishStep(Driver *pdriver);
  void NrpicNewtonTimeStep(const Real time);
  TaskStatus NrpicNewtonPush(Driver *pdriver, int stage);
  void NrpicNewtonWriteHistory(Real time, int ncycle, bool header);
  void NrpicNewtonWriteRestart(const std::string &fname);
  void NrpicNewtonReadRestart(const std::string &fname);

  // ---- GR-LBV direct Vlasov solver (<particles> pusher = vlasov_mfm/vlasov_hybrid; particles/vlasov/) ----
  struct VlasovState *vlv = nullptr;
  bool vlv_pbgk_on = false;
  void NrpicVlasovInit(ParameterInput *pin);
  void NrpicVlasovFree();
  void NrpicVlasovLoadFile(const std::string &fname);
  void NrpicVlasovInitializeOnMesh();
  void NrpicVlasovPush();
  void NrpicVlasovExcise();
  void NrpicVlasovDepositLoop(const DvceArray5D<Real> &tm, Real &sum_mw_out);
  void NrpicVlasovWriteHistory(Real time, int ncycle, bool header);
  void NrpicVlasovWriteSnapshot(Real time);
  void NrpicVlasovWriteRestart(const std::string &fname);
  void NrpicVlasovReadRestart(const std::string &fname);
  TaskStatus NrpicVlasovPrepareStep(Driver *pdriver, int stage);
  TaskStatus NrpicVlasovSyncMetric(Driver *pdriver, int stage);
  TaskStatus NrpicVlasovAdvanceTask(Driver *pdriver, int stage);
  TaskStatus NrpicVlasovExciseTask(Driver *pdriver, int stage);
  TaskStatus NrpicVlasovCollideTask(Driver *pdriver, int stage);

  // ---- Fourier Poisson solver of the Newtonian mode (particles/nrpic_newton_fft.cpp):
  // <particles> newton_poisson = fft on a uniform mesh that is periodic in all directions
  bool nw_fft = false;              // the potential comes from the Fourier solver
  int nw_fft_symbol = 0;            // 0: -1/k^2; 1: symbol of the seven-point Laplacian
  int nw_fft_n[3] = {0, 0, 0};      // cells of the mesh
  int nw_fft_nfac[3] = {0, 0, 0};   // prime factors of each of them (2, 3, 5, 7)
  int nw_fft_fac[3][32];
  DvceArray4D<Real> nw_fft_a, nw_fft_b;   // work arrays (real and imaginary part; k, j, i)
  DvceArray1D<int> nw_fft_perm[3];  // source index of each element before the butterflies
  DvceArray2D<Real> nw_fft_tw[3];   // cos and sin of 2 pi j/n
  DvceArray1D<Real> nw_fft_k2[3];   // contribution of each direction to the symbol
  DvceArray2D<int> nw_fft_off;      // first cell of each MeshBlock in the mesh
  void NrpicNewtonFftInit(ParameterInput *pin);
  void NrpicNewtonFftSolve();
  void NrpicNewtonFftLines(const int dir, const bool inverse, DvceArray4D<Real> &src,
                           DvceArray4D<Real> &dst);

  // ---- second moments of particle groups in the Newtonian mode
  // (particles/nrpic_newton_groups.cpp): <particles> newton_ngroup and the selection
  // newton_group<g>_species, _tag_min, _tag_max, _x1.._x3; file <basename>.newton.g<g>.hst
  static constexpr int kNwGroupMax = 8;
  static constexpr int kNwGroupSum = 29;
  int nw_ngroup = 0;
  int nw_grp_species[kNwGroupMax];              // -1: every species
  int nw_grp_tag[kNwGroupMax][2];               // first and last tag (-1: no bound)
  Real nw_grp_ref[kNwGroupMax][3];              // reference point of the nearest image
  Real nw_grp_sum[kNwGroupMax][kNwGroupSum];    // sums of the last synchronised state
  Real nw_grp_ddi[kNwGroupMax][12];             // second derivatives one state earlier:
                                                // comoving (6) and physical (6)
  Real nw_grp_d3[kNwGroupMax][12];              // third derivatives (difference quotients)
  Real nw_grp_d3_time[2] = {0.0, 0.0};          // their conformal and cosmic time
  Real nw_grp_time = 0.0, nw_grp_tcos = 0.0;    // time of the sums: conformal, cosmic
  Real nw_grp_dt = 0.0;                         // step of the last difference quotient
  int nw_grp_cycle = -1;                        // cycle of the sums (-1: none)
  void NrpicNewtonGroupInit(ParameterInput *pin);
  void NrpicNewtonGroupSums(const Real time, const int ncycle);
  void NrpicNewtonGroupWrite(Real time, int ncycle, bool header);

  // ---- initial-data solver (particles/nrpic_idsolve.cpp) ----
  // Solves the Hamiltonian constraint for the conformal factor on the mesh, with the
  // sources deposited by this module, before the first deposit of a new run.
  NrpicIdSolveOptions ids;
  NrpicXctsOptions xcts;
  MeshBoundaryValuesCC *pbval_ids = nullptr;   // ghost cells of psi and of corrections
  DvceArray5D<Real> ids_coarse;                // coarse array of that exchange
  std::vector<Real> ids_punc;                  // punctures: x(3), m, p(3), s(3) each
  void NrpicIdSolveInit(ParameterInput *pin);
  void NrpicSolveInitialData();
  void NrpicXctsInit(ParameterInput *pin);
  void NrpicSolveXcts();
  void NrpicSolveXctsSpectral();
  // ---- relativistic charged particles & EMV coupling (particles/nrpic_emv.{hpp,cpp}) ----
  NrpicEmvOptions emv;
  bool emv_initialized = false;
  bool emv_mp_eq_valid = false;
  bool emv_esirkepov_ready = false;
  bool emv_stage_pushed = false;
  bool emv_em_prev_valid = false;
  bool emv_refresh_init_gauss = false;
  int  emv_stage_maxit = 0;
  int  emv_stage_unconv = 0;
  Real emv_sum_q = 0.0;
  Real emv_last_cont_err = 0.0;
  Real emv_max_cont_err = 0.0;
  Real emv_last_gauss_err = 0.0;
  Real emv_max_gauss_err = 0.0;
  long emv_nfrozen = 0;
  std::unique_ptr<DvceFaceFld4D<Real>> emv_jface;
  std::unique_ptr<DvceFaceFld4D<Real>> emv_jface_accum;
  std::unique_ptr<DvceFaceFld4D<Real>> emv_jface_stage;
  DvceArray4D<Real> emv_rho0, emv_rho1;
  DvceArray5D<Real> emv_jwork, emv_em0s, emv_em1s, emv_em_prev, emv_em_prevs;
  DvceArray5D<Real> emv_em_work, emv_met_eq, emv_em_eq;
  DvceArray2D<Real> emv_seg_x0, emv_seg_x1;
  DvceArray1D<Real> emv_seg_q;
  DvceArray1D<int>  emv_seg_gid;
  void NrpicEmvInit(ParameterInput *pin);
  void NrpicEmvEnsureBuffers();
  void NrpicEmvSharpenField(const DvceArray5D<Real> &src, const int var_idx[6],
                            DvceArray5D<Real> &dst);
  void NrpicEmvSaveFields();
  void NrpicEmvInitialize();
  void NrpicEmvMarkDecStartupRefresh();
  void NrpicEmvRefreshDecStartup();
  void NrpicEmvPush(Real dt, bool update_state_diag, bool stage_predict,
                    bool force_record_esirkepov = false);
  void NrpicEmvComputeEsirkepov(Real dt);
  void NrpicEmvComputeEsirkepovInto(Real dt, DvceFaceFld4D<Real> &jface_out,
                                    DvceArray4D<Real> &rho0_out,
                                    DvceArray4D<Real> &rho1_out,
                                    bool update_cont_diag);
  void NrpicEmvMpiExchangeEsirkepov(Real dt, DvceFaceFld4D<Real> &jface_out,
                                    DvceArray4D<Real> &rho0_out,
                                    DvceArray4D<Real> &rho1_out);
  void NrpicEmvDepositInstantaneous(DvceArray5D<Real> &uj, bool force_cic);
  void NrpicEmvFilterCurrent(DvceArray5D<Real> &uj);
  void NrpicEmvFinalizeCurrent();
  TaskStatus NrpicEmvStageDeposit(Driver *pdriver, int stage);
  void NrpicEmvUpdateDiagnostics();
  void NrpicEmvWriteHistory(Real time, int ncycle, bool header);
  void NrpicEmvWriteRestart(const std::string &fname);
  void NrpicEmvReadRestart(const std::string &fname);
  void NrpicEmriUpdatePunctureHook();

  // ---- more than one MPI rank (particles/nrpic_mpi.cpp, interfaces/mpi.md) ----
  bool nr_multirank = false;        // the run has more than one rank
  DvceArray2D<Real> gb_ext;         // extent of every MeshBlock of the mesh (g, 0..5)
  DvceArray2D<int> gb_lr;           // its logical level and its rank (g, 0..1)
  int gb_nmb = 0, gb_seq = -1;      // size of that table, mesh update it belongs to
  DvceArray2D<Real> dep_aux;        // deposit: Lorentz factor and level shift of a cloud
  DvceArray2D<Real> mpi_save_r;     // arrays of rank 0 while it holds all particles
  DvceArray2D<int> mpi_save_i;      // for a file write
  int mpi_save_np = -1;
  std::int64_t mpi_nmoved = 0;      // particles handed to other ranks and deposit
  std::int64_t mpi_npacket = 0;     // packets sent by this rank since the last record
  void NrpicMpiInit(ParameterInput *pin);
  void NrpicMpiBuildBlockTable();
  void NrpicMpiUpdateCounts();
  void NrpicMpiAssignBlocks();
  void NrpicMpiRemoveFlagged();
  void NrpicMpiDepositRemote();
  void NrpicMpiProbe(const Real px, const Real py, const Real pz, Real &sa, Real &se,
                     Real &sw);
  bool NrpicMpiGatherBegin();
  void NrpicMpiGatherEnd();
  void NrpicMpiGatherRecords(std::vector<double> &buf, const int nrec);
  void NrpicMpiTrajSources(DvceArray2D<Real> &pmet);
  void NrpicMpiWriteStepSources(std::FILE *fp);
  void NrpicMpiShareRestart();
  void NrpicMpiWriteHistory(Real time, int ncycle, bool header);

 private:
  MeshBlockPack* pmy_pack;  // ptr to MeshBlockPack containing this Particles
};

} // namespace particles
#endif // PARTICLES_PARTICLES_HPP_
