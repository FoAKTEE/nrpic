#ifndef DYN_GRMHD_GR_VISC_IS_HPP_
#define DYN_GRMHD_GR_VISC_IS_HPP_
//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file gr_visc_is.hpp
//! \brief Four-dimensionally covariant, trace-free simplified Israel-Stewart shear
//! viscosity (Shibata, Kiuchi & Sekiguchi 2017, PRD 95, 083005) for Dynamical GRMHD.
//!
//! Evolves the auxiliary symmetric spatial tensor T_{ij} = tau^0_{ij} - zeta * Delta_{ij}
//! (with Delta_{ij} = gamma_{ij} + u_i u_j) in conservative scalar slots of u0/w0:
//!   - 2D equatorial symmetry (4 slots): T_xx, T_xy, T_yy, T_zz
//!   - 3D general flow       (6 slots): T_xx, T_xy, T_xz, T_yy, T_yz, T_zz
//! Forms the exact 4D trace-free shear tensor
//!   tau^{0,TF}_{ij} = T_{ij} - (1/3) (Delta^{kl} T_{kl}) Delta_{ij},
//! where Delta^{kl} = gamma^{kl} - v_tilde^k v_tilde^l, eliminating isotropic pressure
//! shifts and bulk dissipation identically.

#include <math.h>
#include "athena.hpp"
#include "eos/primitive-solver/ps_types.hpp"

namespace dyngr {

struct GRViscISParams {
  bool enable = false;         // Enable trace-free simplified Israel-Stewart viscosity
  bool is_2d = true;           // True: 2D equatorial (4 scalars); False: 3D (6 scalars)
  int scal_offset = 0;         // Starting passive-scalar slot index
  Real visc_nu0 = 0.0;         // Constant kinematic shear viscosity nu_0 (if > 0)
  Real visc_alpha = 0.0;       // Alpha-disk viscosity nu = alpha*(h/r)^2*sqrt(M*r_eff)
  Real h_over_r = 0.07;        // Disk aspect ratio for alpha prescription
  Real m_tot = 1.0;            // Central gravitational mass for Omega_eff & alpha
  Real r_temp_soft = 1.0;      // Softening radius for r_eff = sqrt(r^2 + r_temp_soft^2)
  Real zeta_fac = 5.0;         // Local relaxation ratio zeta(r) = zeta_fac * Omega_eff(r)
  Real zeta_const = 0.0;       // Optional constant relaxation rate zeta (if > 0)
  Real stress_cap = 0.1;       // Smooth Lorentz-invariant stress cap |Pi|/(rho*h)
  Real dfloor = 1.0e-7;        // Density floor for viscosity suppression
  Real r_hor_cut = 2.0;        // Inner horizon taper start (units of bh1_m; <= 0 disables)
  Real w_hor_cut = 0.8;        // Horizon taper width (units of bh1_m)
  Real bh1_x = 0.0;            // Current primary BH x coordinate
  Real bh1_y = 0.0;            // Current primary BH y coordinate
  Real bh1_m = 1.0;            // Current primary BH mass
};

//! Smooth C^4 step polynomial on [0, 1].
KOKKOS_INLINE_FUNCTION
Real PolyC4Visc(const Real xi) {
  if (xi <= 0.0) return 0.0;
  if (xi >= 1.0) return 1.0;
  const Real x2 = xi * xi;
  const Real x4 = x2 * x2;
  const Real x5 = x4 * xi;
  return x5 * (126.0 - 420.0 * xi + 540.0 * x2 - 315.0 * x2 * xi + 70.0 * x4);
}

//! Monotonized-Central (MC) slope limiter for velocity gradients across shocks.
//! Equals exact 2nd-order centered difference 0.5*(df_r + df_l) on smooth shear.
KOKKOS_INLINE_FUNCTION
Real MCGrad(const Real df_r, const Real df_l) {
  if (df_r * df_l <= 0.0) return 0.0;
  const Real ar = fabs(df_r);
  const Real al = fabs(df_l);
  const Real ac = 0.5 * fabs(df_r + df_l);
  const Real lim = fmin(ac, 2.0 * fmin(ar, al));
  return (df_r >= 0.0) ? lim : (-lim);
}

//! Evaluate kinematic viscosity nu, relaxation rate zeta, its spatial gradient dzeta_d,
//! and primary-horizon taper w_hor at coordinate (x, y, z).
KOKKOS_INLINE_FUNCTION
void EvalNuZetaAndGrad(const GRViscISParams &vp,
                       const Real x, const Real y, const Real z,
                       Real &nu, Real &zeta, Real dzeta_d[3], Real &w_hor) {
  const Real r2 = x * x + y * y + z * z;
  const Real r_eff2 = r2 + vp.r_temp_soft * vp.r_temp_soft;
  const Real r_eff = sqrt(fmax(r_eff2, 1.0e-30));

  if (vp.r_hor_cut > 0.0 && vp.bh1_m > 0.0) {
    const Real dx1 = x - vp.bh1_x;
    const Real dy1 = y - vp.bh1_y;
    const Real r1 = sqrt(dx1 * dx1 + dy1 * dy1 + z * z);
    const Real width = fmax(vp.w_hor_cut * vp.bh1_m, 1.0e-6);
    w_hor = PolyC4Visc((r1 - vp.r_hor_cut * vp.bh1_m) / width);
  } else {
    w_hor = 1.0;
  }

  if (vp.visc_nu0 > 0.0) {
    nu = vp.visc_nu0;
  } else if (vp.visc_alpha > 0.0) {
    nu = vp.visc_alpha * vp.h_over_r * vp.h_over_r * sqrt(fmax(vp.m_tot * r_eff, 0.0));
  } else {
    nu = 0.0;
  }

  if (vp.zeta_const > 0.0) {
    zeta = vp.zeta_const;
    dzeta_d[0] = 0.0;
    dzeta_d[1] = 0.0;
    dzeta_d[2] = 0.0;
  } else {
    const Real omega_eff = sqrt(fmax(vp.m_tot, 1.0e-30)) / (r_eff * sqrt(r_eff));
    zeta = vp.zeta_fac * omega_eff;
    const Real fac = -1.5 * zeta / fmax(r_eff2, 1.0e-30);
    dzeta_d[0] = fac * x;
    dzeta_d[1] = fac * y;
    dzeta_d[2] = fac * z;
  }
}

//! Unpack 4 (2D equatorial) or 6 (3D) scalar slots into symmetric 3x3 T_dd.
KOKKOS_INLINE_FUNCTION
void UnpackAuxTensor(const bool is_2d, const Real T_scal[6], Real T_dd[3][3]) {
  if (is_2d) {
    T_dd[0][0] = T_scal[0];
    T_dd[0][1] = T_scal[1];
    T_dd[0][2] = 0.0;
    T_dd[1][0] = T_scal[1];
    T_dd[1][1] = T_scal[2];
    T_dd[1][2] = 0.0;
    T_dd[2][0] = 0.0;
    T_dd[2][1] = 0.0;
    T_dd[2][2] = T_scal[3];
  } else {
    T_dd[0][0] = T_scal[0];
    T_dd[0][1] = T_scal[1];
    T_dd[0][2] = T_scal[2];
    T_dd[1][0] = T_scal[1];
    T_dd[1][1] = T_scal[3];
    T_dd[1][2] = T_scal[4];
    T_dd[2][0] = T_scal[2];
    T_dd[2][1] = T_scal[4];
    T_dd[2][2] = T_scal[5];
  }
}

//! Pack symmetric 3x3 tensor into 4 (2D) or 6 (3D) scalar slots.
KOKKOS_INLINE_FUNCTION
void PackAuxTensor(const bool is_2d, const Real T_dd[3][3], Real T_scal[6]) {
  if (is_2d) {
    T_scal[0] = T_dd[0][0];
    T_scal[1] = T_dd[0][1];
    T_scal[2] = T_dd[1][1];
    T_scal[3] = T_dd[2][2];
    T_scal[4] = 0.0;
    T_scal[5] = 0.0;
  } else {
    T_scal[0] = T_dd[0][0];
    T_scal[1] = T_dd[0][1];
    T_scal[2] = T_dd[0][2];
    T_scal[3] = T_dd[1][1];
    T_scal[4] = T_dd[1][2];
    T_scal[5] = T_dd[2][2];
  }
}

//! Bound the 4D-covariant decomposition of the evolved auxiliary tensor
//!   T_{ij} = tau^{0,TF}_{ij} + (delta_tr - zeta) * Delta_{ij}
//! far outside the active f_cap stress saturation shell, leaving smooth and
//! moderate-shear flows bit-for-bit untouched while preventing unbounded
//! Lie-derivative or AMR-prolongation runaway in low-density shock/gap cells.
//! Returns true if T_scal was clipped or sanitized.
KOKKOS_INLINE_FUNCTION
bool LimitAuxTensorCovariant(const GRViscISParams &vp,
                             const Real uu[3], const Real g3d[6], const Real g3u[6],
                             const Real nu_l, const Real zeta_l,
                             Real T_scal[6]) {
  const Real g_dd[3][3] = {
    {g3d[S11], g3d[S12], g3d[S13]},
    {g3d[S12], g3d[S22], g3d[S23]},
    {g3d[S13], g3d[S23], g3d[S33]}
  };
  const Real g_uu[3][3] = {
    {g3u[S11], g3u[S12], g3u[S13]},
    {g3u[S12], g3u[S22], g3u[S23]},
    {g3u[S13], g3u[S23], g3u[S33]}
  };

  Real u_d[3];
  Real usq = 0.0;
  for (int a = 0; a < 3; ++a) {
    u_d[a] = g_dd[a][0] * uu[0] + g_dd[a][1] * uu[1] + g_dd[a][2] * uu[2];
    usq += uu[a] * u_d[a];
  }
  const Real W = sqrt(1.0 + fmax(usq, 0.0));
  const Real iW = 1.0 / W;
  const Real vt[3] = {uu[0] * iW, uu[1] * iW, uu[2] * iW};

  Real Delta_dd[3][3], Delta_uu[3][3];
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      Delta_dd[a][b] = g_dd[a][b] + u_d[a] * u_d[b];
      Delta_uu[a][b] = g_uu[a][b] - vt[a] * vt[b];
    }
  }

  const int nvisc = vp.is_2d ? 4 : 6;
  bool bad = false;
  for (int s = 0; s < nvisc; ++s) {
    if (!isfinite(T_scal[s])) bad = true;
  }
  if (bad) {
    Real T_rst[3][3];
    for (int a = 0; a < 3; ++a) {
      for (int b = 0; b < 3; ++b) {
        T_rst[a][b] = -zeta_l * Delta_dd[a][b];
      }
    }
    PackAuxTensor(vp.is_2d, T_rst, T_scal);
    return true;
  }

  Real T_dd[3][3];
  UnpackAuxTensor(vp.is_2d, T_scal, T_dd);

  Real tr4 = 0.0;
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      tr4 += Delta_uu[a][b] * T_dd[a][b];
    }
  }
  const Real third_tr4 = (1.0 / 3.0) * tr4;
  Real tau_tf_dd[3][3];
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      tau_tf_dd[a][b] = T_dd[a][b] - third_tr4 * Delta_dd[a][b];
    }
  }

  Real M_ud[3][3];
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      M_ud[a][b] = Delta_uu[a][0] * tau_tf_dd[0][b] +
                   Delta_uu[a][1] * tau_tf_dd[1][b] +
                   Delta_uu[a][2] * tau_tf_dd[2][b];
    }
  }
  Real norm2 = 0.0;
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      norm2 += M_ud[a][b] * M_ud[b][a];
    }
  }
  const Real norm_tau = sqrt(fmax(norm2, 0.0));

  const Real tau_cap = (vp.stress_cap > 0.0 && nu_l > 0.0) ? (vp.stress_cap / nu_l) : 1.0e4;
  const Real tau_max = fmin(fmax(5.0 * tau_cap, 20.0 * zeta_l), 5.0e3);
  const Real tr_max  = fmin(tau_max, fmax(5.0 * zeta_l, 10.0));

  const Real delta_tr = third_tr4 + zeta_l;
  const bool clip_tf = (!isfinite(norm_tau)) || (norm_tau > tau_max);
  const bool clip_tr = (!isfinite(delta_tr)) || (fabs(delta_tr) > tr_max);
  if (!clip_tf && !clip_tr) {
    return false;
  }

  const Real scale_tf = (!isfinite(norm_tau)) ? 0.0
                      : ((norm_tau > tau_max) ? (tau_max / norm_tau) : 1.0);
  const Real delta_tr_cl = (!isfinite(delta_tr)) ? 0.0
                         : ((delta_tr > tr_max) ? tr_max : ((delta_tr < -tr_max) ? -tr_max : delta_tr));
  const Real new_third_tr4 = delta_tr_cl - zeta_l;

  Real T_new[3][3];
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      T_new[a][b] = scale_tf * tau_tf_dd[a][b] + new_third_tr4 * Delta_dd[a][b];
    }
  }
  PackAuxTensor(vp.is_2d, T_new, T_scal);
  return true;
}

//! Compute exact 4D trace-free shear tensor tau^{0,TF}_{ij} and 3+1 ADM projections of
//! Pi_{mu nu} = -eta_eff * tau^{0,TF}_{mu nu}.
//! Inputs:
//!   uu[3]   = normal-observer spatial 4-velocity u_tilde^i = W * v_tilde^i
//!   g3d[6]  = spatial metric gamma_{ij} in (S11,S12,S13,S22,S23,S33) order
//!   g3u[6]  = inverse spatial metric gamma^{ij} in same order
//!   T_scal  = auxiliary tensor T_{ij} unpacked from conserved/primitive scalars
//! Outputs:
//!   eta_eff     = stress-capped effective dynamic shear viscosity
//!   tau_tf_dd   = exact 4D trace-free spatial shear tensor tau^{0,TF}_{ij}
//!   E_visc      = Pi_{mu nu} n^mu n^nu = -eta_eff * tau^{0,TF}_{ij} v_tilde^i v_tilde^j
//!   S_visc_d[3] = -gamma_{i mu} n_nu Pi^{mu nu} = -eta_eff * tau^{0,TF}_{ij} v_tilde^j
//!   Pi_uu[3][3] = Pi^{(3+1) ij} = -eta_eff * gamma^{ia} gamma^{jb} tau^{0,TF}_{ab}
//!   Pi_ud[3][3] = Pi^{(3+1) i}_j = -eta_eff * gamma^{ia} tau^{0,TF}_{aj}
KOKKOS_INLINE_FUNCTION
void ComputeViscStress3p1(const GRViscISParams &vp,
                          const Real rho, const Real h_ent,
                          const Real uu[3], const Real g3d[6], const Real g3u[6],
                          const Real T_scal[6],
                          const Real x, const Real y, const Real z,
                          Real &eta_eff, Real tau_tf_dd[3][3],
                          Real &E_visc, Real S_visc_d[3],
                          Real Pi_uu[3][3], Real Pi_ud[3][3]) {
  const Real g_dd[3][3] = {
    {g3d[S11], g3d[S12], g3d[S13]},
    {g3d[S12], g3d[S22], g3d[S23]},
    {g3d[S13], g3d[S23], g3d[S33]}
  };
  const Real g_uu[3][3] = {
    {g3u[S11], g3u[S12], g3u[S13]},
    {g3u[S12], g3u[S22], g3u[S23]},
    {g3u[S13], g3u[S23], g3u[S33]}
  };

  Real u_d[3];
  Real usq = 0.0;
  for (int a = 0; a < 3; ++a) {
    u_d[a] = g_dd[a][0] * uu[0] + g_dd[a][1] * uu[1] + g_dd[a][2] * uu[2];
    usq += uu[a] * u_d[a];
  }
  const Real W = sqrt(1.0 + fmax(usq, 0.0));
  const Real iW = 1.0 / W;
  const Real vt[3] = {uu[0] * iW, uu[1] * iW, uu[2] * iW};

  Real T_dd[3][3];
  UnpackAuxTensor(vp.is_2d, T_scal, T_dd);

  Real Delta_dd[3][3], Delta_uu[3][3];
  Real tr4 = 0.0;
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      Delta_dd[a][b] = g_dd[a][b] + u_d[a] * u_d[b];
      Delta_uu[a][b] = g_uu[a][b] - vt[a] * vt[b];
      tr4 += Delta_uu[a][b] * T_dd[a][b];
    }
  }

  const Real third_tr4 = (1.0 / 3.0) * tr4;
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      tau_tf_dd[a][b] = T_dd[a][b] - third_tr4 * Delta_dd[a][b];
    }
  }

  Real nu = 0.0, zeta = 0.0, dzeta_d[3] = {0.0, 0.0, 0.0}, w_hor = 0.0;
  EvalNuZetaAndGrad(vp, x, y, z, nu, zeta, dzeta_d, w_hor);

  if (!vp.enable || rho <= 2.0 * vp.dfloor || w_hor <= 0.0 || nu <= 0.0) {
    eta_eff = 0.0;
    E_visc = 0.0;
    for (int a = 0; a < 3; ++a) {
      S_visc_d[a] = 0.0;
      for (int b = 0; b < 3; ++b) {
        Pi_uu[a][b] = 0.0;
        Pi_ud[a][b] = 0.0;
      }
    }
    return;
  }

  // Lorentz-invariant scalar norm ||tau^0||^2 = M^a_b M^b_a with M^a_b = Delta^{ac} tau_{cb}
  Real M_ud[3][3];
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      M_ud[a][b] = Delta_uu[a][0] * tau_tf_dd[0][b] +
                   Delta_uu[a][1] * tau_tf_dd[1][b] +
                   Delta_uu[a][2] * tau_tf_dd[2][b];
    }
  }
  Real norm2 = 0.0;
  for (int a = 0; a < 3; ++a) {
    for (int b = 0; b < 3; ++b) {
      norm2 += M_ud[a][b] * M_ud[b][a];
    }
  }
  const Real norm_tau = sqrt(fmax(norm2, 0.0));

  const Real rhoh = fmax(rho * h_ent, 1.0e-30);
  const Real eta_dyn = rhoh * nu * w_hor;
  if (vp.stress_cap > 0.0) {
    const Real ratio = (eta_dyn * norm_tau) / fmax(vp.stress_cap * rhoh, 1.0e-30);
    eta_eff = eta_dyn / sqrt(1.0 + ratio * ratio);
  } else {
    eta_eff = eta_dyn;
  }

  E_visc = 0.0;
  for (int a = 0; a < 3; ++a) {
    S_visc_d[a] = -eta_eff * (tau_tf_dd[a][0] * vt[0] +
                              tau_tf_dd[a][1] * vt[1] +
                              tau_tf_dd[a][2] * vt[2]);
    E_visc += S_visc_d[a] * vt[a];
    for (int b = 0; b < 3; ++b) {
      Pi_ud[a][b] = -eta_eff * (g_uu[a][0] * tau_tf_dd[0][b] +
                                g_uu[a][1] * tau_tf_dd[1][b] +
                                g_uu[a][2] * tau_tf_dd[2][b]);
    }
  }
  for (int a = 0; a < 3; ++a) {
    for (int b = a; b < 3; ++b) {
      const Real val = Pi_ud[a][0] * g_uu[b][0] +
                       Pi_ud[a][1] * g_uu[b][1] +
                       Pi_ud[a][2] * g_uu[b][2];
      Pi_uu[a][b] = val;
      Pi_uu[b][a] = val;
    }
  }
}

//! Compute undensitized, alpha-divided viscous Valencia fluxes in direction dir (0,1,2):
//!   f^dir_{S_i, visc} = Pi^{(3+1) dir}_i - (beta^dir / alpha) * S_{visc, i}
//!   f^dir_{tau, visc} = f^dir_{S_l, visc} * v_tilde^l
KOKKOS_INLINE_FUNCTION
void ComputeViscFluxDir(const int dir, const Real alpha, const Real beta_u[3],
                        const Real vt[3], const Real S_visc_d[3],
                        const Real Pi_ud[3][3],
                        Real fS_visc[3], Real &fTau_visc) {
  const Real b_over_a = beta_u[dir] / fmax(alpha, 1.0e-12);
  fTau_visc = 0.0;
  for (int i = 0; i < 3; ++i) {
    fS_visc[i] = Pi_ud[dir][i] - b_over_a * S_visc_d[i];
    fTau_visc += fS_visc[i] * vt[i];
  }
}

//! Reconstruct full 4D contravariant viscous stress tensor Pi^{mu nu} from 3+1 ADM fields.
KOKKOS_INLINE_FUNCTION
void ComputeViscT4uu(const Real alpha, const Real beta_u[3],
                     const Real E_visc, const Real S_visc_d[3],
                     const Real g3u[6], const Real Pi_uu[3][3],
                     Real Pi4[4][4]) {
  const Real g_uu[3][3] = {
    {g3u[S11], g3u[S12], g3u[S13]},
    {g3u[S12], g3u[S22], g3u[S23]},
    {g3u[S13], g3u[S23], g3u[S33]}
  };
  Real S_u[3];
  for (int a = 0; a < 3; ++a) {
    S_u[a] = g_uu[a][0] * S_visc_d[0] + g_uu[a][1] * S_visc_d[1] + g_uu[a][2] * S_visc_d[2];
  }
  const Real ialp = 1.0 / fmax(alpha, 1.0e-12);
  const Real ialp2 = ialp * ialp;
  Pi4[0][0] = E_visc * ialp2;
  for (int a = 0; a < 3; ++a) {
    const Real v0a = (S_u[a] - E_visc * beta_u[a] * ialp) * ialp;
    Pi4[0][1 + a] = v0a;
    Pi4[1 + a][0] = v0a;
    for (int b = a; b < 3; ++b) {
      const Real vab = Pi_uu[a][b] -
                       (S_u[a] * beta_u[b] + S_u[b] * beta_u[a]) * ialp +
                       E_visc * beta_u[a] * beta_u[b] * ialp2;
      Pi4[1 + a][1 + b] = vab;
      Pi4[1 + b][1 + a] = vab;
    }
  }
}

}  // namespace dyngr

#endif  // DYN_GRMHD_GR_VISC_IS_HPP_
