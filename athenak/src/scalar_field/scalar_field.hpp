#ifndef SCALAR_FIELD_SCALAR_FIELD_HPP_
#define SCALAR_FIELD_SCALAR_FIELD_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field.hpp
//! \brief A minimally coupled real scalar field phi with potential V(phi), evolved with
//! the Z4c spacetime (same time integrator, same finite-difference order, same
//! dissipation, same boundary and refinement machinery) and sourcing it through Tmunu.
//!
//! Conventions (G = c = 1, signature -+++, n^mu = (1, -beta^i)/alpha the unit normal of
//! the slices, K = -nabla_mu n^mu as in Z4c, so K = -3H in an expanding universe):
//!   T_munu = d_mu phi d_nu phi - g_munu [ (1/2) g^rs d_r phi d_s phi + V(phi) ]
//!   Pi     = n^mu d_mu phi = (d_t phi - beta^i d_i phi)/alpha      (evolved with phi)
//!   d_t phi = beta^i d_i phi + alpha Pi
//!   d_t Pi  = beta^i d_i Pi + alpha (D^i D_i phi + K Pi - dV/dphi)
//!             + gamma^ij d_i alpha d_j phi
//!   E    = Pi^2/2 + (1/2) gamma^ij d_i phi d_j phi + V        (energy density)
//!   S_i  = -Pi d_i phi                                         (momentum density)
//!   S_ij = d_i phi d_j phi + gamma_ij (Pi^2/2 - (1/2) gamma^kl d_k phi d_l phi - V)
//! The momentum conjugate to phi in the ADM sense is sqrt(gamma) Pi.
//!
//! Stochastic sources (scalar_field_noise.cpp): fields built from the Fourier modes of a
//! ball of wave vectors of a periodic cubic box, with amplitudes keyed by the wave
//! vector (utils/rng.hpp), added to the right-hand sides of phi and Pi (generic model)
//! or of Pi, Khat and At_ij (the sources of arXiv:2512.14649 as specified by Track E).
//! Off by default.

#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "athena.hpp"
#include "athena_tensor.hpp"
#include "parameter_input.hpp"
#include "tasklist/task_list.hpp"
#include "bvals/bvals.hpp"

// forward declarations
class Driver;
class MeshBlockPack;

namespace scalarfield {

//----------------------------------------------------------------------------------------
// Potential.  The parameters are plain data so that they can be captured by a kernel;
// the table (kind = kPotTable) is passed next to them as a view of the calling space.

enum SfPotentialKind {kPotQuadratic = 0, kPotQuartic = 1, kPotPlateau = 2,
                      kPotInflection = 3, kPotTable = 4};

struct SfPotential {
  int kind = kPotQuadratic;
  Real m2 = 0.0;        // quadratic, quartic: V = m2 phi^2/2 + lambda phi^4/4
  Real lambda = 0.0;    // inflection: V = lambda v^4 phi^2 P/(3 Q^2),
  Real v0 = 0.0;        //   P = 3 phi^2 + 2 sqrt(2) phi v + 6 v^2, Q = 3 phi^2 + 2 v^2
  Real mu = 1.0;        // plateau: V = v0 (1 - exp(-phi/mu))^2
  Real vev = 1.0;       // v of the inflection form
  Real offset = 0.0;    // constant added to V (all kinds): a cosmological constant
  int ntab = 0;         // table: points, first abscissa, spacing
  Real tab_min = 0.0, tab_dphi = 1.0;
};

//! V and dV/dphi.  tab(0,n) = V, tab(1,n) = dV/dphi at phi = tab_min + n tab_dphi;
//! between the points the cubic Hermite polynomial, beyond them the tangent at the end
//! point.
template <typename TableType>
KOKKOS_INLINE_FUNCTION
void SfPotentialEval(const SfPotential &p, const TableType &tab, const Real phi,
                     Real &v, Real &dv) {
  if (p.kind == kPotQuadratic) {
    v = 0.5*p.m2*phi*phi;
    dv = p.m2*phi;
  } else if (p.kind == kPotQuartic) {
    const Real phi2 = phi*phi;
    v = 0.5*p.m2*phi2 + 0.25*p.lambda*phi2*phi2;
    dv = p.m2*phi + p.lambda*phi2*phi;
  } else if (p.kind == kPotPlateau) {
    const Real e = exp(-phi/p.mu);
    v = p.v0*(1.0 - e)*(1.0 - e);
    dv = 2.0*p.v0*(1.0 - e)*e/p.mu;
  } else if (p.kind == kPotInflection) {
    const Real s2 = 1.4142135623730951;
    const Real vv = p.vev, phi2 = phi*phi;
    const Real pp = 3.0*phi2 + 2.0*s2*phi*vv + 6.0*vv*vv;
    const Real qq = 3.0*phi2 + 2.0*vv*vv;
    const Real dpp = 6.0*phi + 2.0*s2*vv;
    const Real dqq = 6.0*phi;
    const Real c = p.lambda*vv*vv*vv*vv/3.0;
    v = c*phi2*pp/(qq*qq);
    dv = c*((2.0*phi*pp + phi2*dpp)/(qq*qq) - 2.0*phi2*pp*dqq/(qq*qq*qq));
  } else {
    const Real s = (phi - p.tab_min)/p.tab_dphi;
    const Real smax = static_cast<Real>(p.ntab - 1);
    if (s <= 0.0) {
      dv = tab(1,0);
      v = tab(0,0) + dv*(phi - p.tab_min);
    } else if (s >= smax) {
      dv = tab(1,p.ntab-1);
      v = tab(0,p.ntab-1) + dv*(phi - (p.tab_min + smax*p.tab_dphi));
    } else if (s > 0.0) {
      int n = static_cast<int>(s);
      if (n < 0) { n = 0; }
      if (n > p.ntab - 2) { n = p.ntab - 2; }
      const Real t = s - static_cast<Real>(n);
      const Real h = p.tab_dphi;
      // cubic Hermite polynomial and its derivative in differences of the node values:
      // df is one subtraction of two table entries (exact for neighbouring nodes of one
      // sign), m the secant slope, e0 and e1 the node slopes relative to it.  No
      // product of a node value is formed, so a compiler that contracts products and
      // sums into multiply-adds cannot spoil the cancellation: a flat table gives
      // v = f0 and dv = 0 exactly, a sloped one dv with an error of order eps |dv|
      // (the form (6t^2-6t) f0 + (6t-6t^2) f1 + ... has eps |V|/h; core-v0.12)
      const Real f0 = tab(0,n);
      const Real df = tab(0,n+1) - f0;
      const Real m = df/h;
      const Real e0 = tab(1,n) - m, e1 = tab(1,n+1) - m;
      const Real u = 1.0 - t;
      v = f0 + t*df + h*t*u*(u*e0 - t*e1);
      dv = m + u*(1.0 - 3.0*t)*e0 + t*(3.0*t - 2.0)*e1;
    } else {
      // phi is not a number: no entry of the table is read
      v = s;
      dv = s;
    }
  }
  v += p.offset;
}

//! second derivative of the table potential (the derivative of dv of SfPotentialEval,
//! kind = kPotTable, in the same differences): zero beyond the end points, where the
//! potential is its tangent, and exactly zero for a flat table
template <typename TableType>
KOKKOS_INLINE_FUNCTION
Real SfTableD2(const SfPotential &p, const TableType &tab, const Real phi) {
  const Real s = (phi - p.tab_min)/p.tab_dphi;
  const Real smax = static_cast<Real>(p.ntab - 1);
  if (s <= 0.0 || s >= smax) { return 0.0; }
  if (!(s > 0.0)) { return s; }      // not a number
  int n = static_cast<int>(s);
  if (n < 0) { n = 0; }
  if (n > p.ntab - 2) { n = p.ntab - 2; }
  const Real t = s - static_cast<Real>(n);
  const Real h = p.tab_dphi;
  const Real m = (tab(0,n+1) - tab(0,n))/h;
  const Real e0 = tab(1,n) - m, e1 = tab(1,n+1) - m;
  return ((6.0*t - 4.0)*e0 + (6.0*t - 2.0)*e1)/h;
}

//----------------------------------------------------------------------------------------
// Several fields (<scalar_field> nfields > 1; scalar_field_multi.cpp):
//   V(phi_1..phi_n) = sum_I V_I(phi_I) + V_int,
// every V_I one of the kinds above with its own parameters (keys with the suffix _<I>
// for I >= 2), and V_int chosen by <scalar_field> v_int.  A further interaction is one
// more value of SfVintKind and one more case in SfMultiPotentialEval and
// SfMultiPotentialD2.

constexpr int kSfMaxFields = 4;

enum SfVintKind {kVintNone = 0,
                 kVintBilinear = 1,      // sum_{I<J} g_IJ phi_I phi_J
                 kVintBiquadratic = 2};  // sum_{I<J} (g_IJ/2) phi_I^2 phi_J^2

struct SfMultiPotential {
  int n = 1;
  SfPotential p[kSfMaxFields];
  int vint = kVintNone;
  Real g[kSfMaxFields][kSfMaxFields] = {};   // symmetric, zero diagonal
};

//! rows 2f and 2f+1 of the common table as the table of field f
template <typename TableType>
struct SfTableRows {
  const TableType &tab;
  int row;
  KOKKOS_INLINE_FUNCTION
  Real operator()(const int c, const int n) const { return tab(row + c, n); }
};

//! V and its gradient dv[I] = dV/dphi_I at the point phi[0..n-1]
template <typename TableType>
KOKKOS_INLINE_FUNCTION
void SfMultiPotentialEval(const SfMultiPotential &mp, const TableType &tab,
                          const Real phi[], Real &v, Real dv[]) {
  v = 0.0;
  for (int f=0; f<mp.n; ++f) {
    const SfTableRows<TableType> rows{tab, 2*f};
    Real vf, dvf;
    SfPotentialEval(mp.p[f], rows, phi[f], vf, dvf);
    v += vf;
    dv[f] = dvf;
  }
  if (mp.vint == kVintBilinear) {
    for (int f=0; f<mp.n; ++f) {
      for (int g=f+1; g<mp.n; ++g) {
        v += mp.g[f][g]*phi[f]*phi[g];
        dv[f] += mp.g[f][g]*phi[g];
        dv[g] += mp.g[f][g]*phi[f];
      }
    }
  } else if (mp.vint == kVintBiquadratic) {
    for (int f=0; f<mp.n; ++f) {
      for (int g=f+1; g<mp.n; ++g) {
        v += 0.5*mp.g[f][g]*phi[f]*phi[f]*phi[g]*phi[g];
        dv[f] += mp.g[f][g]*phi[f]*phi[g]*phi[g];
        dv[g] += mp.g[f][g]*phi[f]*phi[f]*phi[g];
      }
    }
  }
}

//----------------------------------------------------------------------------------------
//! \struct SfOptions
//! \brief run-time options of the scalar field (<scalar_field> block)

struct SfOptions {
  bool couple;          // the sources enter the spacetime solver and the constraints
  Real diss;            // Kreiss-Oliger coefficient (default: <z4c> diss)
  int hist_dcycle;      // cycles between records of <basename>.sf.hst (0 = off)
  int dump_dcycle;      // cycles between double-precision dumps (0 = off)
  Real dump_dt;         // time between dumps (<= 0 = off)
};

//----------------------------------------------------------------------------------------
//! \struct SfNoiseOptions
//! \brief options of the stochastic sources (<scalar_field> noise_*)

enum SfNoiseModel {kNoisePower = 0, kNoiseMS = 1};
enum SfNoiseScheme {kNoiseFrozen = 0, kNoiseMarkov = 1};
enum SfNoiseWindow {kWindowTanh = 0, kWindowHeaviside = 1};

struct SfNoiseOptions {
  bool on = false;
  int model = kNoisePower;     // power: prescribed amplitude and window;
                               // mukhanov_sasaki: sources of arXiv:2512.14649
  int scheme = kNoiseFrozen;   // power model: frozen amplitudes, or new ones every step
  int window = kWindowTanh;
  Real sharpness = 5.0;        // s of W = (1 + tanh[s ln(k_sigma/k)])/2
  int nmax2 = 0;               // modes with 0 < |n|^2 <= nmax2
  std::uint64_t seed = 0;      // <job> rng_seed
  // power model: <|xi_n|^2> = amp^2 q^(tilt-3) L^-3 x (dW)^2 (frozen) or dW (markov),
  // q = |n|, dW the change of the window over the step, k_sigma/k_f = ksigma0
  // exp(hubble (t - t0)); sources c_phi xi/dt of phi and c_pi xi'/dt of Pi
  Real amp = 0.0, tilt = 0.0;
  Real ksigma0 = 1.0, hubble = 1.0, t0 = 0.0;
  Real c_phi = 0.0, c_pi = 0.0;
  int pi_dof = 1;              // degree of freedom of the noise of Pi (0: that of phi)
  // Mukhanov-Sasaki model
  Real sigma = 1.0;            // k_sigma = sigma a H
  int level = 0;               // background: 0 Friedmann equations integrated with the
                               // mode functions, 1 box means of the mesh, 2 local
                               // coefficients of the mode equation (mesh field R)
  int bg_level = 0;            // background of the window and the kicks: = level for 0
                               // and 1; level 2: 1 (box means) or 0 (Friedmann)
  bool mesh_r = false;         // R and Pi_R as mesh fields (scalar_field_noise_mesh.cpp)
                               // instead of one mode function per shell
  bool rmodes_dump = false;    // mesh_r: per-mode record of the projections at dumps
  bool bg_evolved = false;     // lockstep background: false phi_b, Pi_b, ln a with H from
                               // the Friedmann constraint; true also chi_b and K_b by the
                               // equations of the mesh (two more lockstep data, at the end)
  int lap_kind = 0;            // level 2, reading of d_i d^i R: 0 psi^-4 gt^ij d_i d_j R
                               // (default), 1 D^i D_i R, 2 psi^-4 delta^ij d_i d_j R
  int projector = 0;           // wave number of the trace-free projector: 0 that of the
                               // centred first difference, 1 the continuum one
  bool kick_pi = true, kick_k = true, kick_a = true;
  Real pi_sign = 1.0;          // -1: negative control (first-order constraint violation)
  std::string mode_file;       // mode functions at the start (see scalar_field_noise.cpp)
};

//----------------------------------------------------------------------------------------
//! \struct SfTensorOptions
//! \brief options of the tensor (graviton) stochastic sources (<scalar_field>
//! noise_tensor*; scalar_field_noise_tensor.cpp).  Read only when present in the input.

struct SfTensorOptions {
  bool on = false;             // noise_tensor
  bool kick = true;            // noise_kick_tensor: false keeps the slice, drops the kick
  bool lattice = false;        // noise_tensor_mode_eq: shells (one mode function per
                               // shell, continuum k) or lattice (one per wave vector,
                               // k^2 the symbol of the second difference of the mesh)
  Real scale = 1.0;            // noise_tensor_scale: factor on the tensor mode functions
  bool dump = false;           // dump_tensor: T^h_ij in the dumps (layout NRSFDMP2)
  bool modes_dump = true;      // noise_tensor_modes_dump: record <dump>.tmodes
  std::string mode_file;       // noise_tensor_mode_file
};

//----------------------------------------------------------------------------------------
//! \struct SfDiagOptions
//! \brief options of the constraint record <basename>.sf.con.hst and of the extended
//! dumps (scalar_field_diag.cpp).  Read only when present in the input, so that the
//! parameter list of existing inputs is unchanged.

struct SfDiagOptions {
  int con_dcycle = 0;            // cycles between records of <basename>.sf.con.hst
  bool dump_metric = false;      // dumps: add gt_ij and At_ij
  bool dump_magnitudes = false;  // dumps: add [H], [M] and M_i in BSSN form
  bool dump_constraints = true;  // dumps: H, M_i, E
  bool dump_noise = true;        // dumps: the stochastic fields
  bool con_signed = false;       // record: signed means of H, M_i and the spread of H
                                 // about its mean (scalar_field_diag.cpp)
  std::vector<std::string> dump_vars;   // dump_vars: the variables of a dump, by name and
                                 // in this order (empty: those of the options above)
};

//----------------------------------------------------------------------------------------
//! \class ScalarField

class ScalarField {
 public:
  ScalarField(MeshBlockPack *ppack, ParameterInput *pin);
  ~ScalarField();

  // Indices of evolved variables
  enum {I_SF_PHI, I_SF_PI, nsf};
  // Names of the variables
  static char const * const SF_names[nsf];
  // with <scalar_field> noise_mode_eq = mesh (or noise_level = 2) the arrays u0, u1,
  // u_rhs carry two more components: the curvature perturbation R and its momentum Pi_R
  // (scalar_field_noise_mesh.cpp); nvar_sf = nsf otherwise
  enum {I_SF_R = nsf, I_SF_PIR = nsf + 1};
  int nvar_sf = nsf;

  // data
  DvceArray5D<Real> u0;         // solution
  DvceArray5D<Real> u1;         // solution at the intermediate step
  DvceArray5D<Real> u_rhs;      // right-hand side
  DvceArray5D<Real> coarse_u0;  // coarse representation (refined meshes)

  struct SF_vars {
    AthenaTensor<Real, TensorSymm::NONE, 3, 0> phi;
    AthenaTensor<Real, TensorSymm::NONE, 3, 0> vPi;
  };
  SF_vars sf;
  SF_vars rhs;

  SfOptions opt;
  SfPotential pot;
  DualArray2D<Real> pot_tab;    // table of the potential (kind = table)
  Real diss;                    // dissipation parameter in the form used by Diss<NGHOST>

  // Boundary communication buffers and functions for u
  MeshBoundaryValuesCC *pbval_u;

  // ---- tasks
  void QueueTasks();
  TaskStatus InitRecv(Driver *d, int stage);
  TaskStatus ClearRecv(Driver *d, int stage);
  TaskStatus ClearSend(Driver *d, int stage);
  TaskStatus CopyU(Driver *d, int stage);
  TaskStatus SetTmunu(Driver *d, int stage);
  TaskStatus CalcRHS_(Driver *d, int stage);
  TaskStatus Kick(Driver *d, int stage);
  TaskStatus ExpRKUpdate(Driver *d, int stage);
  TaskStatus RestrictU(Driver *d, int stage);
  TaskStatus SendU(Driver *d, int stage);
  TaskStatus RecvU(Driver *d, int stage);
  TaskStatus Prolongate(Driver *d, int stage);
  TaskStatus ApplyPhysicalBCs(Driver *d, int stage);
  TaskStatus Diagnostics(Driver *d, int stage);

  // ---- field equations and sources (scalar_field_rhs.cpp)
  template <int NGHOST>
  void CalcRHS(Driver *d, int stage);
  template <int NGHOST>
  void AssembleSourcesT(const bool stage_sources);
  void AssembleSources(const bool stage_sources);

  // ---- start, diagnostics, restart (scalar_field_io.cpp)
  void Startup(bool res_flag);
  void MeshMeans(Real mean[8]);
  void WriteHistory(Real time, int ncycle, bool header);
  void WriteDump(Real time);
  void WriteRestart(const std::string &fname);
  void ReadRestart(const std::string &fname);
  std::string basename;
  int dump_number = 0;
  Real dump_next_time = 0.0;

  // ---- stochastic sources (scalar_field_noise.cpp)
  SfNoiseOptions nopt;
  int nfld = 0;                      // number of synthesized fields
  DvceArray5D<Real> u_noise;         // the fields on the mesh (active cells)
  // modes of the hemisphere, ordered for the three one-dimensional sums:
  // by n_x, then n_y, then n_z
  int nmode = 0, npair = 0, nxval = 0, nshell = 0, nmax = 0;
  std::vector<int> mode_n;           // (n_x, n_y, n_z) of every mode
  std::vector<int> shell_n2;         // distinct |n|^2
  DvceArray1D<int> mode_nz, mode_shell, pair_start, pair_ny, xval_start, xval_nx;
  DvceArray2D<Real> alpha_re, alpha_im;   // (dof, mode) amplitudes
  DvceArray2D<Real> proj;                 // (field, mode) real factor of the coefficient
  DvceArray1D<int> fld_dof;               // degree of freedom of each field
  DvceArray1D<Real> shell_re, shell_im;   // complex factor of each shell at this stage
  DvceArray4D<Real> trig_c, trig_s;       // (MeshBlock, direction, n + nmax, cell)
  DvceArray3D<Real> g1_re, g1_im;         // work arrays of the synthesis
  DvceArray4D<Real> g2_re, g2_im;
  std::uint64_t alpha_epoch = 0;          // step word of the amplitudes held
  bool alpha_valid = false;
  int fields_cycle = -1;                  // cycle whose increments u_noise holds
  // mode data integrated in lockstep with the fields (host):
  // y = (t, phi_b, Pi_b, ln a, then Re R, Im R, Re dR, Im dR of every shell)
  std::vector<Real> y0, y1, yrhs;
  // quantities of the current stage used by the kicks
  Real kick_pi_fac = 0.0, kick_k_fac = 0.0, kick_a_fac = 0.0;
  Real stage_eps1 = 0.0, stage_eps2 = 0.0, stage_hub = 0.0, stage_a = 1.0;
  bool noise_ready = false;
  // the lockstep data were found not finite and the guard was told
  // (scalar_field_lockstep.cpp)
  bool lockstep_bad = false;
  bool NoiseLockstepCheck(int stage);

  void NoiseInit(ParameterInput *pin);
  void NoiseSetup(bool res_flag);
  void NoiseDrawAlpha(const std::uint64_t epoch);
  void NoiseBackground(const std::vector<Real> &y, Real bg[8]);
  void NoiseModeRHS(const std::vector<Real> &y, std::vector<Real> &f);
  void NoiseShellFactors(const std::vector<Real> &y);
  void NoiseSynthesize();
  void NoiseStage(Driver *d, int stage);
  void NoiseCopy(Driver *d, int stage);
  void NoiseUpdate(Driver *d, int stage);
  void NoiseFieldsOfState();
  void NoiseWriteState(Real time, int ncycle, bool header);

  // ---- R and Pi_R on the mesh (scalar_field_noise_mesh.cpp; nopt.mesh_r only)
  bool syn_per_mode = false;              // NoiseSynthesize: coefficients per mode
  DvceArray1D<Real> mode_cre, mode_cim;   // (mode) complex coefficient of the noise
  DvceArray1D<int> mode_pair, pair_xv;    // pair of a mode, row (n_x) of a pair
  DvceArray1D<Real> shell_w1, shell_w2;   // W', W'' of every shell at this stage
  std::vector<Real> h_w1, h_w2;           // their host copies (NoiseModeRHS)
  Real stage_fric = 0.0;                  // (3 - eps2) H of this stage
  DvceArray2D<Real> prj_re, prj_im;       // (2, mode) projections of R and n.d R
  DvceArray4D<Real> pr2_re, pr2_im;       // (2, row, k, j) work arrays of the projection
  DvceArray3D<Real> pr1_re, pr1_im;       // (2, pair, k)
  DvceArray4D<Real> prj_v;                // (m, k, j, i) level 2: V = Pi_R/Z of the stage
  bool mesh_warned = false;
  static bool MeshModeRequested(ParameterInput *pin);
  void NoiseMeshAlloc();
  void NoiseMeshInit();
  void NoiseMeshExchange();
  void NoiseMeshUniform(Real c[4]);
  void NoiseMeshCoefficients();
  void NoiseMeshRHS();
  template <int NGHOST>
  void NoiseMeshRHST();
  void NoiseMeshWriteModes(Real time, int number);

  // ---- tensor (graviton) stochastic sources (scalar_field_noise_tensor.cpp)
  SfTensorOptions topt;
  bool tens_active = false;               // on and noise_tensor_scale != 0
  int nt_ent = 0;                         // mode functions: shells or wave vectors
  int it0 = 0;                            // their first index in the lockstep data
  std::vector<Real> t_k2, t_kw;           // k^2 of the mode equation and the k of the
                                          // window, per mode function
  std::vector<int> t_shell;               // shell of every mode function
  std::vector<Real> t_beta2;              // |beta^+|^2 + |beta^x|^2 of every mode
  std::vector<Real> t_win, t_win1;        // W, W' per mode function (last evaluation)
  DvceArray1D<int> mode_tent;             // mode function of every mode
  DvceArray2D<Real> tpol_re, tpol_im;     // (5, mode) sum_s eps^s_ij beta^s_n for
                                          // ij = xx, xy, xz, yy, yz
  DvceArray1D<Real> tens_re, tens_im;     // complex factor per mode function (stage)
  DvceArray5D<Real> u_tnoise;             // T^h_xx, xy, xz, yy, yz (active cells)
  DvceArray3D<Real> t1_re, t1_im;         // work arrays of the synthesis
  DvceArray4D<Real> t2_re, t2_im;
  Real kick_t_fac = 0.0;                  // -alpha_b/2 of the stage
  bool tslice_done = false;               // the slice holds a tensor part
  void NoiseTensorInit(ParameterInput *pin);
  void NoiseTensorSetup(bool res_flag);
  void NoiseTensorModeRHS(const std::vector<Real> &y, std::vector<Real> &f,
                          const Real bg[8]);
  void NoiseTensorSynthesize();
  void NoiseTensorKick();
  void NoiseTensorSlice(const bool windowed);
  void NoiseTensorGamma();
  void NoiseTensorWriteState(Real time, int number);
  void NoiseTensorHistory(Real time, int ncycle, bool header);

  // ---- kicks consistent at second order (scalar_field_kick2.cpp; <scalar_field>
  // noise_kick_consistent, off when absent: nothing of this is then used)
  bool kick2_on = false;
  bool kick2_ready = false;               // tables and work array exist
  int k2_report = 0;                      // calls still to be reported in the log
  int k2_n[3] = {0, 0, 0};                // cells of the mesh
  int k2_nfac[3] = {0, 0, 0};             // prime factors of each of them (2, 3, 5, 7)
  int k2_fac[3][32];
  DvceArray4D<Real> k2_w;                 // work fields of the whole mesh (component; k, j, i)
  DvceArray1D<int> k2_perm[3];            // source index of each element of a line
  DvceArray2D<Real> k2_tw[3];             // cos and sin of 2 pi j/n
  DvceArray1D<Real> k2_kap[3];            // wave number of the first difference
  DvceArray2D<int> k2_off;                // first cell of each MeshBlock in the mesh
  void Kick2Init(ParameterInput *pin);
  void Kick2Setup();
  void Kick2Lines(const int dir, const bool inverse, const int cs, const int cd);
  void Kick2Apply();
  // further members of the family (scalar_field_kick2_family.cpp; values k | pi | flow |
  // time of noise_kick_consistent; true is k, whose arithmetic is untouched)
  int k2_member = 0;                      // 0 k, 1 pi, 2 flow, 3 time
  DvceArray5D<Real> k2_dnoise;            // member time: d/dt of the kick fields (as u_noise)
  bool Kick2Member(ParameterInput *pin);
  void Kick2FamilyLoad();
  void Kick2TimeDerivative();

  // ---- two independent draws per pair of opposite wave vectors (scalar_field_draws.cpp;
  // <scalar_field> noise_draws = pair | independent, read only when present; pair: the
  // second-draw arrays are views of the first and no line of arithmetic changes)
  enum {kDrawsPair = 0, kDrawsIndependent = 1, kDrawsEqual = 2};
  int draws_kind = kDrawsPair;
  DvceArray2D<Real> alpha2_re, alpha2_im;   // (dof, mode) second draw B_n
  DvceArray2D<Real> tpol2_re, tpol2_im;     // (5, mode) sum_s eps^s_ij B^s_n
  std::vector<Real> t_beta2b, t_betax;      // sum_s |B^s|^2 and sum_s Im(A^s conj B^s)
  void DrawsInit(ParameterInput *pin);
  void DrawsSecond(const std::uint64_t epoch);
  void DrawsSynthesize();
  void DrawsMultiSynthesize();
  void DrawsTensorSecond();
  void DrawsTensorSynthesize();
  Real DrawsTensorWeight(const int q, const Real re, const Real im) const;
  void DrawsTensorRealised(const Real bg[8], Real &rh, Real &ra);

  // ---- several fields (scalar_field_multi.cpp); nothing of this is used, and no
  // parameter of it is read, unless <scalar_field> nfields > 1.  Layout of u0: (phi_1,
  // Pi_1, phi_2, Pi_2, ...).  Lockstep data: (t, phi_b1, Pi_b1, ln a, phi_b2, Pi_b2, ...),
  // then from iq0 on per shell the mode matrix, 4 n^2 numbers, (Re u, Im u, Re u', Im u')
  // of u_I^alpha at 4 (I n + alpha), then the tensor data.  Fields of u_noise: I_1..I_n,
  // J = sum_I Pi_b,I I_I, and (kick_a) T^J_xx, xy, xz, yy, yz.
  int nfields = 1;
  SfMultiPotential mpot;
  DualArray2D<Real> mpot_tab;             // rows 2f, 2f+1: V, dV/dphi of the table of f
  int iq0 = 4;                            // first lockstep index of the mode matrices
  Real mscale[kSfMaxFields] = {1.0, 1.0, 1.0, 1.0};   // factor per quantum mode
  DvceArray3D<Real> msh_re, msh_im;       // (field of u_noise, alpha, shell) at this stage
  int msyn_nf = 0;                        // fields the next synthesis forms
  void MultiInit(ParameterInput *pin);
  void MultiNoiseOptions(ParameterInput *pin);
  void MultiNoiseTables();
  void MultiNoiseStart();
  void MultiMeans(Real mphi[], Real mpi[], Real rphi[], Real rpi[]);
  void MultiBackground(const std::vector<Real> &y, Real bg[8], Real phib[], Real pib[],
                       Real dvb[]);
  void MultiModeRHS(const std::vector<Real> &y, std::vector<Real> &f);
  void MultiSynthesize();
  void MultiKick();
  void MultiWriteState(Real time, int number);
  void MultiHistoryColumns(std::FILE *fp, bool header);
  void MultiCalcRHS(Driver *d, int stage);
  template <int NGHOST>
  void MultiCalcRHST(Driver *d, int stage);
  void MultiAssembleSources(const bool stage_sources);
  template <int NGHOST>
  void MultiAssembleSourcesT(const bool stage_sources);
  void MultiHomogeneous(ParameterInput *pin, const int kind);
  void MultiInitialSlice(ParameterInput *pin, const bool windowed, const bool stencil);

  // ---- initial slice of the stochastic-inflation runs (scalar_field_slice.cpp)
  void InitialSlice(ParameterInput *pin, const Real phib0, const Real pib0);
  bool slice_done = false;           // the stochastic sources were set up by InitialSlice
  // both constraints solved on that slice (<problem> slice_constraints = solved;
  // scalar_field_slice_solve.cpp)
  bool SliceSolveRequested(ParameterInput *pin);
  void SliceSolve(ParameterInput *pin);
  Real mode_scale = 1.0;             // factor on the mode functions of the mode file

  // ---- constraint magnitudes and extended dumps (scalar_field_diag.cpp)
  SfDiagOptions dopt;
  DvceArray5D<Real> u_mag;           // [H], [M], M_i in BSSN form (active cells)
  bool mag_alloc = false;
  void DiagInit(ParameterInput *pin);
  template <int NGHOST>
  void ConstraintMagnitudesT();
  void ConstraintMagnitudes();
  void WriteConstraintHistory(Real time, int ncycle, bool header);
  void ConstraintSignedMeans(Real out[7]);
  bool DumpIsExtended() const;
  void WriteDumpExtended(Real time);

  // ---- several MPI ranks, and sums over the mesh in a fixed order (scalar_field_mpi.cpp,
  // scalar_field_sums.hpp; <scalar_field> box_sums = legacy | ordered, read only when
  // present; one rank without it: nothing of this is used)
  bool sums_ordered = false;         // always on several ranks
  char *mpi_mem = nullptr;           // bytes of a shared file on a rank other than 0
  std::size_t mpi_mem_len = 0;
  long mpi_mem_mark = 0;
  void MpiInit(ParameterInput *pin);
  void OrderedMeshMeans(Real mean[8]);
  void OrderedMultiMeans(Real mphi[], Real mpi[], Real rphi[], Real rpi[]);
  void OrderedHistorySums(const Real mphi, const Real mpi, Real s[], Real &hmax,
                          Real &mmax);
  void OrderedConstraintSums(Real s[], Real &rhmax, Real &rmmax);
  void OrderedSignedMeans(Real out[7]);
  void OrderedTensorSums(Real &sg, Real &sa, Real &ncell);
  std::FILE *MpiFileOpen(const char *fname);
  void MpiFileMark(std::FILE *fp);
  void MpiFileClose(std::FILE *fp);
  void MpiWriteRestart(const std::string &fname);
  void MpiReadRestart(const std::string &fname);
  void MpiLockstepSame();

 private:
  MeshBlockPack* pmy_pack;  // ptr to MeshBlockPack containing this ScalarField
};

} // namespace scalarfield
#endif // SCALAR_FIELD_SCALAR_FIELD_HPP_
