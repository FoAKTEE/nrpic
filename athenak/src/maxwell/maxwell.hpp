#ifndef MAXWELL_MAXWELL_HPP_
#define MAXWELL_MAXWELL_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell.hpp
//! \brief Curved-spacetime 3+1 Maxwell module with covariant hyperbolic divergence
//! cleaning, high-order centered finite differences (2nd/4th/6th order) with
//! Kreiss-Oliger dissipation, additive electromagnetic stress-energy assembly into
//! Tmunu::u_tmunu_tot, and densitized 4-current source interface for charged kinetic
//! particles (Einstein-Maxwell-Vlasov / EMV).
//!
//! Conventions (G = c = 1, signature -+++, Gaussian/Heaviside-4pi units matching Z4c):
//!   n_mu = (-alpha, 0, 0, 0),  n^mu = (1/alpha, -beta^i/alpha)
//!   E_mu = F_{mu nu} n^nu,     B^mu = (1/2) n_rho eta^{rho mu nu sigma} F_{nu sigma}
//!   Densitized evolved fields (weight +1 spatial vector densities):
//!     calE^i = sqrt(gamma) E^i,   calB^i = sqrt(gamma) B^i
//!   Divergence-cleaning scalars (weight 0): Psi (Gauss's law), Phi (div B = 0)
//!   Densitized 4-current deposited in u_j:
//!     rho_Q = sqrt(gamma) rho_q = sqrt(-g) J^0
//!     calJ^i = sqrt(-g) J^i = sqrt(gamma) (alpha j^i - beta^i rho_q)
//!     exact continuity: d_t rho_Q + d_i calJ^i = 0
//!   Constitutive covector 1-forms:
//!     frakE_k = (alpha/sqrt(gamma)) gamma_{kl} calE^l + eps_{klm} beta^l calB^m
//!     H_k     = (alpha/sqrt(gamma)) gamma_{kl} calB^l - eps_{klm} beta^l calE^m
//!   Evolution equations (with exact vector-density Lie derivative L_beta calE^i =
//!   d_j(beta^j calE^i - beta^i calE^j) + beta^i d_j calE^j):
//!     d_t calE^i = eps^{ijk} d_j H_k + beta^i (d_j calE^j - 4 pi rho_Q)
//!                  - 4 pi calJ^i - alpha sqrt(gamma) gamma^{ij} d_j Psi
//!     d_t calB^i = -eps^{ijk} d_j frakE_k + beta^i d_j calB^j
//!                  - alpha sqrt(gamma) gamma^{ij} d_j Phi
//!     d_t Psi    = beta^i d_i Psi - c_h^2 (alpha/sqrt(gamma)) (d_i calE^i - 4 pi rho_Q)
//!                  - alpha kappa_E Psi
//!     d_t Phi    = beta^i d_i Phi - c_h^2 (alpha/sqrt(gamma)) d_i calB^i
//!                  - alpha kappa_B Phi
//!   Electromagnetic ADM stress-energy (undensitized, trace-free 4D tensor):
//!     E^{EM}    = (1/(8 pi gamma)) gamma_{ij} (calE^i calE^j + calB^i calB^j)
//!     S_i^{EM}  = (1/(4 pi sqrt(gamma))) eps_{ijk} calE^j calB^k
//!     S_{ij}^{EM} = (1/(4 pi)) [ (1/2) gamma_{ij} (E^2 + B^2) - E_i E_j - B_i B_j ]

#include <string>

#include "athena.hpp"
#include "athena_tensor.hpp"
#include "parameter_input.hpp"
#include "tasklist/task_list.hpp"
#include "bvals/bvals.hpp"

// forward declarations
class Driver;
class MeshBlockPack;

namespace maxwell {

//----------------------------------------------------------------------------------------
//! \struct MaxwellOptions
//! \brief run-time options of the curved-space Maxwell module (<maxwell> block)

struct MaxwellOptions {
  bool couple = true;              // add T^{EM}_{mu nu} into Tmunu::u_tmunu_tot
  bool evolve = true;              // false freezes u0 (static external EM background)
  int fd_order = 0;                // 0=auto from nghost, else 2, 4, or 6
  Real diss = 0.0;                 // Kreiss-Oliger coefficient (default: <z4c> diss or 0)
  bool clean_e = true;             // hyperbolic Gauss-law divergence cleaning (Psi)
  bool clean_b = true;             // hyperbolic div-B divergence cleaning (Phi)
  Real kappa_e = 1.0;              // damping rate kappa_E for Psi
  Real kappa_b = 1.0;              // damping rate kappa_B for Phi
  Real ch_speed = 1.0;             // divergence-cleaning wave speed c_h (default 1.0)
  bool use_lie_shift = true;       // include +beta^i(div E - 4pi rho_Q) & +beta^i div B
  bool sommerfeld = true;          // outgoing Sommerfeld RHS BC on outflow/diode/vacuum
  Real sommerfeld_power = 2.0;     // radial falloff power q for E, B (2 = Coulomb exact)
  Real sommerfeld_power_psi = 1.0; // radial falloff power q for Psi, Phi
  bool user_Sbc = false;           // also apply Sommerfeld RHS BC on user faces
  int extrap_order = 2;            // ghost polynomial extrapolation order (2, 3, or 4)
  bool ghost_falloff = false;      // 1/r^q weighted ghost extrapolation on outflow faces
  bool dt_lightspeed = false;      // limit dtnew by local coordinate light speed
  Real excise_chi = 0.0;           // chi mask threshold for excised diagnostics
  int hist_dcycle = 1;             // cycles between records of <basename>.maxwell.hst
  int dump_dcycle = 0;             // cycles between binary dumps (0 = off)
  Real dump_dt = -1.0;             // time between binary dumps (<= 0 = off)
  bool dec_staggered = false;      // true = staggered DEC/CT evolution (b_face, e_face)
  bool dec_project_init = true;    // project t=0 faces to div_h B=0 and div_h E=4pi rho_Q
  Real dec_upwind = 1.0;           // LLF Riemann jump stabilization weight in edge 1-forms
  int dec_proj_iters = 600;        // max BiCGSTAB iterations for t=0 Gauss/divB projection
  Real dec_proj_tol = 1.0e-13;     // residual tolerance for t=0 Gauss/divB projection
};

//----------------------------------------------------------------------------------------
//! \struct MaxwellDiagSummary
//! \brief global diagnostic norms computed on the active mesh

struct MaxwellDiagSummary {
  Real norm_E = 0.0;        // L2 norm sqrt(int |calE|^2 d^3x)
  Real norm_B = 0.0;        // L2 norm sqrt(int |calB|^2 d^3x)
  Real max_divE = 0.0;      // max |d_i calE^i - 4 pi rho_Q|
  Real rms_divE = 0.0;      // RMS |d_i calE^i - 4 pi rho_Q|
  Real max_divB = 0.0;      // max |d_i calB^i|
  Real rms_divB = 0.0;      // RMS |d_i calB^i|
  Real max_Psi = 0.0;       // max |Psi|
  Real max_Phi = 0.0;       // max |Phi|
  Real E_em = 0.0;          // total EM energy int sqrt(gamma) E^{EM} d^3x
  Real Q_tot = 0.0;         // total electric charge int rho_Q d^3x
  Real vol = 0.0;           // coordinate volume int d^3x
};

//----------------------------------------------------------------------------------------
//! \class Maxwell

class Maxwell {
 public:
  Maxwell(MeshBlockPack *ppack, ParameterInput *pin);
  ~Maxwell();

  // Indices of evolved variables in u0, u1, u_rhs, u_old, coarse_u0
  enum {
    I_EM_EX = 0,
    I_EM_EY = 1,
    I_EM_EZ = 2,
    I_EM_BX = 3,
    I_EM_BY = 4,
    I_EM_BZ = 5,
    I_EM_PSI = 6,
    I_EM_PHI = 7,
    nmaxwell = 8
  };
  static char const * const EM_names[nmaxwell];

  // Indices of densitized 4-current sources in u_j, coarse_u_j
  // rho_Q = sqrt(gamma) rho_q = sqrt(-g) J^0
  // calJ^i = sqrt(-g) J^i = sqrt(gamma) (alpha j^i - beta^i rho_q)
  enum {
    I_EMJ_RHOQ = 0,
    I_EMJ_JX = 1,
    I_EMJ_JY = 2,
    I_EMJ_JZ = 3,
    nemj = 4
  };
  static char const * const EMJ_names[nemj];

  // Indices of auxiliary constitutive covector fields in u_aux (frakE_k, H_k)
  enum {
    I_AUX_EX = 0,
    I_AUX_EY = 1,
    I_AUX_EZ = 2,
    I_AUX_HX = 3,
    I_AUX_HY = 4,
    I_AUX_HZ = 5,
    naux = 6
  };

  // Indices of diagnostic divergence constraints in u_div
  enum {
    I_EMDIV_E = 0,   // d_i calE^i - 4 pi rho_Q
    I_EMDIV_B = 1,   // d_i calB^i
    nemdiv = 2
  };
  static char const * const EMDIV_names[nemdiv];

  // Evolved field registers
  DvceArray5D<Real> u0;         // current state (nmb, nmaxwell, n3, n2, n1)
  DvceArray5D<Real> u1;         // low-storage RK register
  DvceArray5D<Real> u_rhs;      // right-hand side
  DvceArray5D<Real> u_old;      // state at start of step t^n (for particle pushers)
  DvceArray5D<Real> coarse_u0;  // coarse representation (multilevel meshes)

  // Charge & current source array deposited by particles or pgen
  DvceArray5D<Real> u_j;        // (nmb, nemj, n3, n2, n1)
  DvceArray5D<Real> coarse_u_j; // coarse representation (multilevel meshes)

  // Scratch constitutive fields (frakE_k, H_k) & diagnostic divergences
  DvceArray5D<Real> u_aux;      // (nmb, naux, n3, n2, n1)
  DvceArray5D<Real> u_div;      // (nmb, nemdiv, n3, n2, n1)

  // Staggered DEC / Constrained-Transport (CT) face-centered fields & edge 1-forms:
  // x1f(m,k,j,i) at i-1/2, x2f(m,k,j,i) at j-1/2, x3f(m,k,j,i) at k-1/2
  DvceFaceFld4D<Real> e_face;        // current stage densitized electric flux calE^d
  DvceFaceFld4D<Real> b_face;        // current stage densitized magnetic flux calB^d
  DvceFaceFld4D<Real> e_face_1;      // low-storage 2S-RK register for calE^d
  DvceFaceFld4D<Real> b_face_1;      // low-storage 2S-RK register for calB^d
  DvceFaceFld4D<Real> e_face_old;    // start-of-step t^n calE^d (for particle pushers)
  DvceFaceFld4D<Real> b_face_old;    // start-of-step t^n calB^d (for particle pushers)
  DvceFaceFld4D<Real> j_face;        // stage Esirkepov face current flux calJ^d = I/dA
  DvceFaceFld4D<Real> coarse_e_face; // coarse representation for multilevel prolongation
  DvceFaceFld4D<Real> coarse_b_face; // coarse representation for multilevel prolongation
  DvceEdgeFld4D<Real> efld_edge;     // edge-centered electric 1-form frakE_k
  DvceEdgeFld4D<Real> hfld_edge;     // edge-centered magnetizing 1-form H_k
  DvceArray5D<Real> dec_proj_work;   // BiCGSTAB workspace for Gauss/divB projection
  DvceArray5D<Real> coarse_dec_proj; // coarse workspace for multilevel projection

  // Shallow-slice tensor views
  struct EM_vars {
    AthenaTensor<Real, TensorSymm::NONE, 3, 1> E_u;  // densitized E^i
    AthenaTensor<Real, TensorSymm::NONE, 3, 1> B_u;  // densitized B^i
    AthenaTensor<Real, TensorSymm::NONE, 3, 0> Psi;  // Gauss-law cleaning scalar
    AthenaTensor<Real, TensorSymm::NONE, 3, 0> Phi;  // div-B cleaning scalar
  };
  struct EMJ_vars {
    AthenaTensor<Real, TensorSymm::NONE, 3, 0> rhoq; // densitized charge rho_Q
    AthenaTensor<Real, TensorSymm::NONE, 3, 1> J_u;  // densitized current calJ^i
  };

  EM_vars em;
  EM_vars rhs;
  EM_vars em_old;
  EMJ_vars jsrc;

  MaxwellOptions opt;
  MaxwellDiagSummary diag;
  Real diss = 0.0;              // scaled dissipation coeff used with Diss<DISS_NG>
  Real dtnew = 0.0;             // CFL timestep estimate
  int fd_ng = 2;                // stencil selector for Dx (2->2nd, 3->4th, 4->6th)
  int diss_ng = 2;              // stencil selector for Diss (2, 3, or 4)

  // Boundary communication buffers for fields (u0), sources (u_j), and DEC faces
  MeshBoundaryValuesCC *pbval_u = nullptr;
  MeshBoundaryValuesCC *pbval_j = nullptr;
  MeshBoundaryValuesFC *pbval_e = nullptr;
  MeshBoundaryValuesFC *pbval_b = nullptr;

  // ---- task registration & execution (maxwell.cpp / maxwell_dec.cpp)
  void QueueTasks();
  TaskStatus InitRecv(Driver *d, int stage);
  TaskStatus ClearRecv(Driver *d, int stage);
  TaskStatus ClearSend(Driver *d, int stage);
  TaskStatus CopyU(Driver *d, int stage);
  TaskStatus CalcRHS_(Driver *d, int stage);
  TaskStatus BoundaryRHS(Driver *d, int stage);
  TaskStatus SendEdge(Driver *d, int stage);
  TaskStatus RecvEdge(Driver *d, int stage);
  TaskStatus SetTmunu(Driver *d, int stage);
  TaskStatus ExpRKUpdate(Driver *d, int stage);
  TaskStatus RestrictU(Driver *d, int stage);
  TaskStatus SendU(Driver *d, int stage);
  TaskStatus RecvU(Driver *d, int stage);
  TaskStatus Prolongate(Driver *d, int stage);
  TaskStatus ApplyPhysicalBCs(Driver *d, int stage);
  TaskStatus NewTimeStep(Driver *d, int stage);
  TaskStatus Diagnostics(Driver *d, int stage);

  // ---- field RHS kernels (maxwell_rhs.cpp)
  void ComputeConstitutive();
  template <int FD_NG>
  void CalcRHST(Driver *d, int stage);
  template <int DISS_NG>
  void AddDissipationT();

  // ---- boundary conditions & Sommerfeld falloff (maxwell_bcs.cpp)
  void ApplyBCsToArray(DvceArray5D<Real> u, bool coarse);
  void GhostFalloff(DvceArray5D<Real> u, bool coarse);
  TaskStatus MaxwellBoundaryRHS(Driver *d, int stage);

  // ---- stress-energy assembly (maxwell_tmunu.cpp)
  void AssembleSources(const bool stage_sources, Driver *pdriver = nullptr,
                       int stage = 0);
  void AddTmunuEM(DvceArray5D<Real> &u_tm, const bool overwrite = false);

  // ---- particle / pgen coupling helpers (maxwell.cpp)
  void SaveOldState();
  void ZeroCurrent();
  void ZeroCurrentOnly();
  void ExchangeCurrentGhosts();
  void RefluxCurrentBoundary(DvceArray5D<Real> &bx1,
                             DvceArray5D<Real> &bx2,
                             DvceArray5D<Real> &bx3);
  void ExchangeFieldGhosts();
  int EffectiveFDOrder() const {
    return (fd_ng == 2) ? 2 : ((fd_ng == 3) ? 4 : 6);
  }

  // ---- staggered DEC / CT methods (maxwell_dec.cpp)
  bool IsDecStaggered() const { return opt.dec_staggered; }
  void MarkDecFacesInitialized() { dec_faces_initialized_ = true; }
  void EnsureDecBuffers();
  void InitDecFromCellCentered();
  void SyncCellFromFaces(bool active_only = false);
  void ZeroCurrentFaces();
  void SyncCurrentFaces();
  void ProjectGaussLaw();
  void ProjectDivB();
  void ComputeDecEdges();
  void ApplyDecSommerfeldEdges();
  void UpdateDecFaces(Driver *d, int stage);
  void ApplyDecFaceBCs(DvceFaceFld4D<Real> &ef, DvceFaceFld4D<Real> &bf, bool coarse);
  void ComputeDecDivergences();

  // ---- diagnostics (maxwell_diag.cpp)
  template <int FD_NG>
  void ComputeDivergencesT();
  void ComputeDivergences();
  void ComputeDiagnostics();
  void WriteHistory(Real time, int ncycle, bool header);

  // ---- startup, dumps, restart (maxwell_io.cpp)
  void Startup(bool res_flag);
  void WriteDump(Real time);
  void WriteRestart(const std::string &fname);
  void ReadRestart(const std::string &fname);
  std::string basename;
  int dump_number = 0;
  Real dump_next_time = 0.0;

 private:
  MeshBlockPack *pmy_pack;  // ptr to MeshBlockPack containing this Maxwell
  bool dec_faces_initialized_ = false;
  bool j_face_ready_ = false;
  int dec_mesh_seq_ = -1;
  bool edge_e_unpacked_ = false;
  bool edge_b_unpacked_ = false;
  bool fc_e_unpacked_ = false;
  bool fc_b_unpacked_ = false;
  bool cc_u_unpacked_ = false;
};

} // namespace maxwell
#endif // MAXWELL_MAXWELL_HPP_
