//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \fn TaskStatus Z4c::CalcRHS
//! \brief Computes the wave equation RHS

#include <math.h>

#include <cmath>

//#include <algorithm>
//#include <cinttypes>
#include <iostream>
//#include <limits>

#include "athena.hpp"
#include "driver/driver.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "z4c/z4c.hpp"
#include "z4c/driftcontrol/driftcontrol.hpp"
#include "z4c/tmunu.hpp"
#include "coordinates/cell_locations.hpp"
// after tmunu.hpp: the tracker header defines the macro NDIM
#include "z4c/compact_object_tracker.hpp"

namespace z4c {
namespace {
KOKKOS_INLINE_FUNCTION
Real StageSourceLimiter(const Real e0, const Real de, const Real s0[3], const Real ds[3],
                        const Real g_uu[3][3], const Real oopsi4, const Real cs) {
  if (cs <= 0.0 || e0 <= 0.0) return 0.0;
  Real theta = 1.0;
  if (e0 + cs*de < 0.0) {
    theta = (de < 0.0) ? fmax(0.0, e0/(-cs*de)) : 0.0;
  }
  for (int it=0; it<5; ++it) {
    const Real e_s = e0 + theta*cs*de;
    const Real s_s[3] = {s0[0] + theta*cs*ds[0],
                         s0[1] + theta*cs*ds[1],
                         s0[2] + theta*cs*ds[2]};
    Real s2 = 0.0;
    for (int a=0; a<3; ++a) {
      for (int b=0; b<3; ++b) {
        s2 += oopsi4*g_uu[a][b]*s_s[a]*s_s[b];
      }
    }
    if (e_s >= 0.0 && s2 <= (1.0 + 1.0e-12)*e_s*e_s) return theta;
    theta *= 0.5;
  }
  const Real e_s = e0 + theta*cs*de;
  const Real s_s[3] = {s0[0] + theta*cs*ds[0],
                       s0[1] + theta*cs*ds[1],
                       s0[2] + theta*cs*ds[2]};
  Real s2 = 0.0;
  for (int a=0; a<3; ++a) {
    for (int b=0; b<3; ++b) {
      s2 += oopsi4*g_uu[a][b]*s_s[a]*s_s[b];
    }
  }
  return (e_s >= 0.0 && s2 <= (1.0 + 1.0e-12)*e_s*e_s) ? theta : 0.0;
}
}  // namespace

template <int NGHOST>
//! \fn void Z4c::CalcRHS(Driver *pdriver, int stage)
//! \brief compute rhs of the z4c equations
TaskStatus Z4c::CalcRHS(Driver *pdriver, int stage) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  int &is = indcs.is; int &ie = indcs.ie;
  int &js = indcs.js; int &je = indcs.je;
  int &ks = indcs.ks; int &ke = indcs.ke;

  int nmb = pmy_pack->nmb_thispack;

  auto &z4c = pmy_pack->pz4c->z4c;
  auto &rhs = pmy_pack->pz4c->rhs;
  auto &opt = pmy_pack->pz4c->opt;

  Real time = pmy_pack->pmesh->time;

  // Reference values of the driver towards constant mean curvature (lapse_kdriver):
  // the largest lapse and the proper-volume mean of Khat, taken from the state of this
  // stage, so that the driver vanishes identically in a homogeneous universe.
  if (opt.lapse_kdriver != 0.0) {
    auto &u0_ = pmy_pack->pz4c->u0;
    const int ichi = I_Z4C_CHI, ikh = I_Z4C_KHAT, ial = I_Z4C_ALPHA;
    Real vol = 0.0, kvol = 0.0, amax = 0.0;
    Kokkos::parallel_reduce("z4c_lapseref",
      Kokkos::MDRangePolicy<DevExeSpace, Kokkos::Rank<4>>(
        {0, ks, js, is}, {nmb, ke+1, je+1, ie+1}),
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i, Real &lv,
                  Real &lk, Real &lamax) {
      // sqrt(gamma) = chi^(-3/2)
      const Real chi = fmax(u0_(m,ichi,k,j,i), 1.0e-30);
      const Real w = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3
                     / (chi*sqrt(chi));
      lv += w;
      lk += w*u0_(m,ikh,k,j,i);
      lamax = fmax(lamax, u0_(m,ial,k,j,i));
    }, Kokkos::Sum<Real>(vol), Kokkos::Sum<Real>(kvol), Kokkos::Max<Real>(amax));
    if (vol > 0.0 && Kokkos::isfinite(kvol) && Kokkos::isfinite(amax) && amax > 0.0) {
      opt.lapse_ref_alpha = amax;
      opt.lapse_ref_khat = kvol/vol;
    }
  }

  // Drift control (optional)
  int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  bool dc_on        = opt.enable_driftcontrol;
  int  dc_variety   = opt.dc_variety;
  Real dc_inv_s2    = 0.0;             // 1/damping_scale^2
  Real dc_inv_tau[3] = {0.0, 0.0, 0.0}; // relaxation rate, per axis
  Real dc_c[3]      = {0.0, 0.0, 0.0};  // centre of the Gaussian weight
  Real dc_corr[3]   = {0.0, 0.0, 0.0};  // oscillator/PID shift RHS increment
  Real dc_target[3] = {0.0, 0.0, 0.0};  // relaxation target shift
  Real dc_gsupp[3]  = {0.0, 0.0, 0.0};  // relaxation Gamma-driver suppression

  if (dc_on) {
    DriftControl *pdc = pmy_pack->pz4c->pdrift_control.get();
    Real const fixed[3] = {opt.dc_fixed_x, opt.dc_fixed_y, opt.dc_fixed_z};
    dc_inv_s2 = 1.0 / SQR(opt.dc_damping_scale);

    for (int a = 0; a < 3; ++a) {
      dc_c[a] = (opt.dc_gaussian_center == DriftControl::CenterTracker)
              ? pdc->GetPos(a) : fixed[a];
    }

    if (dc_variety == DriftControl::Relaxation) {
      for (int a = 0; a < 3; ++a) {
        dc_inv_tau[a] = 1.0 / opt.dc_relaxation_time;
        Real const e = pdc->GetPos(a) - fixed[a];
        dc_target[a] = opt.dc_kappa * e;
        if (opt.dc_gamma_suppress > 0.0) {
          Real const sc = 1.0 / (1.0 + opt.dc_gamma_suppress
                                    * Kokkos::fabs(e) / opt.dc_damping_scale);
          dc_gsupp[a] = opt.shift_ggamma * (1.0 - sc);
        }
      }
    } else if (dc_variety == DriftControl::PID) {
      for (int a = 0; a < 3; ++a) {
        Real const e = pdc->GetPos(a) - fixed[a];
        dc_corr[a] = -(opt.dc_Kp * e + opt.dc_Ki * pdc->GetIntegral(a)
                     + opt.dc_Kd * pdc->GetVel(a));
      }
    } else if (dc_variety == DriftControl::BDOB) {
      for (int a = 0; a < 3; ++a) {
        dc_corr[a] = -pdc->GetU(a);
      }
    } else if (dc_variety == DriftControl::DOB) {
      Real const wc2  = SQR(opt.dc_omega_c);
      Real const twzc = 2.0 * opt.dc_zeta * opt.dc_omega_c;
      for (int a = 0; a < 3; ++a) {
        Real const e    = pdc->GetPos(a) - fixed[a];
        Real const v    = pdc->GetVel(a);
        Real const fhat = pdc->GetP(a) + opt.dc_omega_o * v;
        dc_corr[a] = -(wc2 * e + twzc * v + fhat);
      }
    } else {
      Real const tau      = opt.dc_damping_time;
      Real const zeta     = opt.dc_damping_coeff;
      Real const inv_tau2 = 1.0 / SQR(tau);
      for (int a = 0; a < 3; ++a) {
        dc_corr[a] = -(2.0 * tau * zeta * pdc->GetVel(a)
                     + (pdc->GetPos(a) - fixed[a])) * inv_tau2;
      }
    }

    if (dc_variety != DriftControl::BDOB) {
      // Per-axis gain on the applied correction.
      Real const dc_gain[3] = {opt.dc_gain_x, opt.dc_gain_y, opt.dc_gain_z};
      for (int a = 0; a < 3; ++a) {
        dc_corr[a]    *= dc_gain[a];
        dc_gsupp[a]   *= dc_gain[a];
        dc_inv_tau[a] *= dc_gain[a];
      }

      // Optional ramp-down, applied to everything the controller injects. The factor is
      // 1 unless dc_ramp_start >= 0, so this is a no-op for every existing parfile.
      Real const dc_ramp = pdc->RampFactor(time);
      if (dc_ramp < 1.0) {
        for (int a = 0; a < 3; ++a) {
          dc_corr[a]    *= dc_ramp;
          dc_gsupp[a]   *= dc_ramp;
          dc_inv_tau[a] *= dc_ramp;
        }
      }
    }
  }

  bool is_vacuum = (pmy_pack->ptmunu == nullptr) ? true : false;
  Tmunu::Tmunu_vars tmunu;
  // Matter sources: either the sources themselves, (stage_extrap) Scheme A stage-accurate
  // positivity-limited reconstruction, or (step_density) midpoint densities.
  bool mdens = false;
  bool mstage = false;
  Real lam8 = 0.0;
  Real cs = 0.0;
  Real dt_stage = 0.0;
  DvceArray5D<Real> u_d0, u_d1;
  if (!is_vacuum) {
    if (pmy_pack->ptmunu->use_total) {
      // sources of all matter modules of this stage, assembled by the scalar field
      // (ScalarField::SetTmunu): already converted, vacuum energy included
      mdens = false;
      lam8 = 0.0;
      tmunu = pmy_pack->ptmunu->tmunu_tot;
    } else if (pmy_pack->ptmunu->stage_extrap) {
      mstage = true;
      mdens = true;
      lam8 = pmy_pack->ptmunu->lambda8pi;
      u_d0 = pmy_pack->ptmunu->u_tmunu_d0;
      u_d1 = pmy_pack->ptmunu->u_tmunu_d1;
      cs = (pdriver != nullptr && stage >= 1 && stage <= 4)
             ? pdriver->c_stage[stage - 1] : 0.0;
      dt_stage = pmy_pack->ptmunu->stage_rate_mode
                   ? (pmy_pack->ptmunu->stage_tau + cs * pmy_pack->pmesh->dt)
                   : cs;
      tmunu = pmy_pack->ptmunu->tmunu;
    } else {
      mdens = pmy_pack->ptmunu->step_density;
      tmunu = mdens ? pmy_pack->ptmunu->tmunu_step : pmy_pack->ptmunu->tmunu;
      lam8 = mdens ? pmy_pack->ptmunu->lambda8pi : 0.0;
    }
  }

  // ===================================================================================
  // Main RHS calculation
  //
  par_for("z4c rhs loop",DevExeSpace(),0,nmb-1,ks,ke,js,je,is,ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    // Define scratch arrays to be used in the following calculations

    // Gamma computed from the metric
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> Gamma_u;
    // Covariant derivative of A
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> DA_u;

    // inverse of conf. metric
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> g_uu;
    // inverse of A
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> A_uu;
    // g^cd A_ac A_db
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> AA_dd;
    // Ricci tensor
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> R_dd;
    // Ricci tensor, conformal contribution
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> Rphi_dd;
    // 2nd differential of the lapse
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> Ddalpha_dd;
    // 2nd differential of phi
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> Ddphi_dd;

    // Christoffel symbols of 1st kind
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 3> Gamma_ddd;
    // Christoffel symbols of 2nd kind
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 3> Gamma_udd;

    // auxiliary derivatives

    // lapse 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dalpha_d;
    // 2nd "divergence" of beta
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> ddbeta_d;
    // chi 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dchi_d;
    // phi 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dphi_d;
    // Khat 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dKhat_d;
    // Theta 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dTheta_d;

    // lapse 2nd drvts
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> ddalpha_dd;
    // shift 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 2> dbeta_du;
    // chi 2nd drvts
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> ddchi_dd;
    // Gamma 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 2> dGam_du;

    // metric 1st drvts
    AthenaPointTensor<Real, TensorSymm::SYM2,  3, 3> dg_ddd;
    // shift 2nd drvts
    AthenaPointTensor<Real, TensorSymm::ISYM2, 3, 3> ddbeta_ddu;

    // metric 2nd drvts
    AthenaPointTensor<Real, TensorSymm::SYM22, 3, 4> ddg_dddd;

    // Lie derivative of Gamma
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> LGam_u;
    // Lie derivative of the shift
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> Lbeta_u;

    // Lie derivative of conf. 3-metric
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> Lg_dd;
    // Lie derivative of A
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> LA_dd;

    Real idx[] = {1/size.d_view(m).dx1, 1/size.d_view(m).dx2, 1/size.d_view(m).dx3};

    // -----------------------------------------------------------------------------------
    // Initialize everything to zero
    //
    // Scalars

    // auxiliary Lie derivatives along the shift vector
    // Lie derivative of the lapse
    Real Lalpha = 0.0;
    // Lie derivative of chi
    Real Lchi = 0.0;
    // Lie derivative of Khat
    Real LKhat = 0.0;
    // Lie derivative of Theta
    Real LTheta = 0.0;

    // determinant of three metric
    Real detg = 0.0;
    // bounded version of chi
    Real chi_guarded = 0.0;
    // 1/psi4
    Real oopsi4 = 0.0;
    // trace of A
    Real AA = 0.0;
    // Ricci scalar
    Real R = 0.0;
    // tilde H
    Real Ht = 0.0;
    // trace of extrinsic curvature
    Real K = 0.0;
    // Trace of S_ik
    Real S = 0.0;
    // Trace of Ddalpha_dd
    Real Ddalpha = 0.0;

    // d_a beta^a
    Real dbeta = 0.0;

    //
    // Vectors
    Lbeta_u.ZeroClear();
    LGam_u.ZeroClear();
    Gamma_u.ZeroClear();
    DA_u.ZeroClear();
    ddbeta_d.ZeroClear();

    //
    // Symmetric tensors
    Lg_dd.ZeroClear();
    LA_dd.ZeroClear();
    AA_dd.ZeroClear();
    R_dd.ZeroClear();
    A_uu.ZeroClear();
    Gamma_udd.ZeroClear();

    // -----------------------------------------------------------------------------------
    // 1st derivatives
    //
    // Scalars
    for(int a = 0; a < 3; ++a) {
      dalpha_d(a) = Dx<NGHOST>(a, idx, z4c.alpha, m,k,j,i);
      dchi_d  (a) = Dx<NGHOST>(a, idx, z4c.chi,   m,k,j,i);
      dKhat_d (a) = Dx<NGHOST>(a, idx, z4c.vKhat,  m,k,j,i);
      dTheta_d(a) = Dx<NGHOST>(a, idx, z4c.vTheta, m,k,j,i);
    }

    // Vectors
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b) {
      dbeta_du(b,a) = Dx<NGHOST>(b, idx, z4c.beta_u, m,a,k,j,i);
      dGam_du(b,a) = Dx<NGHOST>(b, idx, z4c.vGam_u,  m,a,k,j,i);
    }

    // Tensors
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b)
    for(int c = 0; c < 3; ++c) {
      dg_ddd(c,a,b) = Dx<NGHOST>(c, idx, z4c.g_dd, m,a,b,k,j,i);
    }

    // -----------------------------------------------------------------------------------
    // 2nd derivatives
    //
    // Scalars
    for(int a = 0; a < 3; ++a) {
      ddalpha_dd(a,a) = Dxx<NGHOST>(a, idx, z4c.alpha, m,k,j,i);
      ddchi_dd(a,a) = Dxx<NGHOST>(a, idx, z4c.chi,   m,k,j,i);

      for(int b = a + 1; b < 3; ++b) {
        ddalpha_dd(a,b) = Dxy<NGHOST>(a, b, idx, z4c.alpha, m,k,j,i);
        ddchi_dd(a,b) = Dxy<NGHOST>(a, b, idx, z4c.chi,   m,k,j,i);
      }
    }

    // Vectors
    for(int c = 0; c < 3; ++c)
    for(int a = 0; a < 3; ++a) {
      ddbeta_ddu(a,a,c) = Dxx<NGHOST>(a, idx, z4c.beta_u, m,c,k,j,i);
      for(int b = a + 1; b < 3; ++b) {
        ddbeta_ddu(a,b,c) = Dxy<NGHOST>(a, b, idx, z4c.beta_u, m,c,k,j,i);
      }
    }

    // Tensors
    for(int c = 0; c < 3; ++c)
    for(int d = c; d < 3; ++d)
    for(int a = 0; a < 3; ++a) {
      ddg_dddd(a,a,c,d) = Dxx<NGHOST>(a, idx, z4c.g_dd, m,c,d,k,j,i);
      for(int b = a + 1; b < 3; ++b) {
        ddg_dddd(a,b,c,d) = Dxy<NGHOST>(a, b, idx, z4c.g_dd, m,c,d,k,j,i);
      }
    }

    // -----------------------------------------------------------------------------------
    // Advective derivatives
    //

    //
    // Scalars
    for(int a = 0; a < 3; ++a) {
      Lalpha += Lx<NGHOST>(a, idx, z4c.beta_u, z4c.alpha, m,a,k,j,i);
      Lchi   += Lx<NGHOST>(a, idx, z4c.beta_u, z4c.chi,   m,a,k,j,i);
      LKhat  += Lx<NGHOST>(a, idx, z4c.beta_u, z4c.vKhat,  m,a,k,j,i);
      LTheta += Lx<NGHOST>(a, idx, z4c.beta_u, z4c.vTheta, m,a,k,j,i);
    }

    //
    // Vectors
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b) {
      Lbeta_u(b) += Lx<NGHOST>(a, idx, z4c.beta_u, z4c.beta_u, m,a,b,k,j,i);
      LGam_u(b)  += Lx<NGHOST>(a, idx, z4c.beta_u, z4c.vGam_u,  m,a,b,k,j,i);
    }

    //
    // Tensors
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b)
    for(int c = 0; c < 3; ++c) {
      Lg_dd(a,b) += Lx<NGHOST>(c, idx, z4c.beta_u, z4c.g_dd, m,c,a,b,k,j,i);
      LA_dd(a,b) += Lx<NGHOST>(c, idx, z4c.beta_u, z4c.vA_dd, m,c,a,b,k,j,i);
    }

    // -----------------------------------------------------------------------------------
    // Get K from Khat
    //
    K = z4c.vKhat(m,k,j,i) + 2.*z4c.vTheta(m,k,j,i);

    // -----------------------------------------------------------------------------------
    // Inverse metric

    detg = adm::SpatialDet(z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i),
                              z4c.g_dd(m,0,2,k,j,i), z4c.g_dd(m,1,1,k,j,i),
                              z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i));
    adm::SpatialInv(1.0/detg,
               z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i), z4c.g_dd(m,0,2,k,j,i),
               z4c.g_dd(m,1,1,k,j,i), z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i),
               &g_uu(0,0), &g_uu(0,1), &g_uu(0,2),
               &g_uu(1,1), &g_uu(1,2), &g_uu(2,2));

    // -----------------------------------------------------------------------------------
    // Christoffel symbols

    for(int c = 0; c < 3; ++c)
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      Gamma_ddd(c,a,b) = 0.5*(dg_ddd(a,b,c) + dg_ddd(b,a,c) - dg_ddd(c,a,b));
    }
    for(int c = 0; c < 3; ++c)
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b)
    for(int d = 0; d < 3; ++d) {
      Gamma_udd(c,a,b) += g_uu(c,d)*Gamma_ddd(d,a,b);
    }
    // Gamma's computed from the conformal metric (not evolved)
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b)
    for(int c = 0; c < 3; ++c) {
      Gamma_u(a) += g_uu(b,c)*Gamma_udd(a,b,c);
    }

    // -----------------------------------------------------------------------------------
    // Curvature of conformal metric
    //
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      for(int c = 0; c < 3; ++c) {
        R_dd(a,b) += 0.5*(z4c.g_dd(m,c,a,k,j,i)*dGam_du(b,c) +
                          z4c.g_dd(m,c,b,k,j,i)*dGam_du(a,c) +
                          Gamma_u(c)*(Gamma_ddd(a,b,c) + Gamma_ddd(b,a,c)));
      }
      for(int c = 0; c < 3; ++c)
      for(int d = 0; d < 3; ++d) {
        R_dd(a,b) -= 0.5*g_uu(c,d)*ddg_dddd(c,d,a,b);
      }
      for(int c = 0; c < 3; ++c)
      for(int d = 0; d < 3; ++d)
      for(int e = 0; e < 3; ++e) {
        R_dd(a,b) += g_uu(c,d)*(
            Gamma_udd(e,c,a)*Gamma_ddd(b,e,d) +
            Gamma_udd(e,c,b)*Gamma_ddd(a,e,d) +
            Gamma_udd(e,a,d)*Gamma_ddd(e,c,b));
      }
    }

    // -----------------------------------------------------------------------------------
    // Derivatives of conformal factor phi
    //
    chi_guarded = (z4c.chi(m,k,j,i)>opt.chi_div_floor)
                    ? z4c.chi(m,k,j,i) : opt.chi_div_floor;
    oopsi4 = pow(chi_guarded, -4./opt.chi_psi_power);
    for(int a = 0; a < 3; ++a) {
      dphi_d(a) = dchi_d(a)/(chi_guarded * opt.chi_psi_power);
    }
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      Ddphi_dd(a,b) = ddchi_dd(a,b)/(chi_guarded * opt.chi_psi_power) -
        opt.chi_psi_power * dphi_d(a) * dphi_d(b);
      for(int c = 0; c < 3; ++c) {
        Ddphi_dd(a,b) -= Gamma_udd(c,a,b)*dphi_d(c);
      }
    }

    // -----------------------------------------------------------------------------------
    // Curvature contribution from conformal factor
    //
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      Rphi_dd(a,b) = 4.*dphi_d(a)*dphi_d(b) - 2.*Ddphi_dd(a,b);
      for(int c = 0; c < 3; ++c)
      for(int d = 0; d < 3; ++d) {
        Rphi_dd(a,b) -= 2.*z4c.g_dd(m,a,b,k,j,i) * g_uu(c,d)*(Ddphi_dd(c,d) +
            2.*dphi_d(c)*dphi_d(d));
      }
    }

    // -----------------------------------------------------------------------------------
    // Trace of the matter stress tensor
    //
    // mfac = 1/sqrt(gamma) of this stage if the sources are given as densities;
    // mE and S are the energy density and the trace of the stress of the particles,
    // the vacuum energy lam8 enters the equations below as E += lam8, S -= 3 lam8
    // (its trace-free stress vanishes)
    Real mfac = 1.0, mE = 0.0;
    Real mS_d[3] = {0.0, 0.0, 0.0};
    Real mS_dd[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
    if(!is_vacuum) {
      if (mdens) { mfac = pow(chi_guarded, -6./opt.chi_psi_power); }
      if (mstage) {
        const int ik = k - ks, ij = j - js, ii = i - is;
        Real g_inv[3][3];
        for (int a = 0; a < 3; ++a)
        for (int b = 0; b < 3; ++b) {
          g_inv[a][b] = g_uu(a,b);
        }
        const Real e0 = u_d0(m, Tmunu::I_Tmunu_E, ik, ij, ii);
        const Real de = u_d1(m, Tmunu::I_Tmunu_E, ik, ij, ii);
        const Real s0[3] = {
          u_d0(m, Tmunu::I_Tmunu_Sx, ik, ij, ii),
          u_d0(m, Tmunu::I_Tmunu_Sy, ik, ij, ii),
          u_d0(m, Tmunu::I_Tmunu_Sz, ik, ij, ii)
        };
        const Real ds[3] = {
          u_d1(m, Tmunu::I_Tmunu_Sx, ik, ij, ii),
          u_d1(m, Tmunu::I_Tmunu_Sy, ik, ij, ii),
          u_d1(m, Tmunu::I_Tmunu_Sz, ik, ij, ii)
        };
        const Real fac_cs = dt_stage * StageSourceLimiter(e0, de, s0, ds, g_inv, oopsi4, dt_stage);
        mE = mfac * (e0 + fac_cs * de);
        for (int a = 0; a < 3; ++a) {
          mS_d[a] = mfac * (s0[a] + fac_cs * ds[a]);
        }
        mS_dd[0][0] = mfac * (u_d0(m, Tmunu::I_Tmunu_Sxx, ik, ij, ii)
                              + fac_cs * u_d1(m, Tmunu::I_Tmunu_Sxx, ik, ij, ii));
        mS_dd[0][1] = mS_dd[1][0] = mfac * (u_d0(m, Tmunu::I_Tmunu_Sxy, ik, ij, ii)
                              + fac_cs * u_d1(m, Tmunu::I_Tmunu_Sxy, ik, ij, ii));
        mS_dd[0][2] = mS_dd[2][0] = mfac * (u_d0(m, Tmunu::I_Tmunu_Sxz, ik, ij, ii)
                              + fac_cs * u_d1(m, Tmunu::I_Tmunu_Sxz, ik, ij, ii));
        mS_dd[1][1] = mfac * (u_d0(m, Tmunu::I_Tmunu_Syy, ik, ij, ii)
                              + fac_cs * u_d1(m, Tmunu::I_Tmunu_Syy, ik, ij, ii));
        mS_dd[1][2] = mS_dd[2][1] = mfac * (u_d0(m, Tmunu::I_Tmunu_Syz, ik, ij, ii)
                              + fac_cs * u_d1(m, Tmunu::I_Tmunu_Syz, ik, ij, ii));
        mS_dd[2][2] = mfac * (u_d0(m, Tmunu::I_Tmunu_Szz, ik, ij, ii)
                              + fac_cs * u_d1(m, Tmunu::I_Tmunu_Szz, ik, ij, ii));
        for (int a = 0; a < 3; ++a)
        for (int b = 0; b < 3; ++b) {
          S += oopsi4 * g_inv[a][b] * mS_dd[a][b];
        }
      } else {
        mE = mfac * tmunu.E(m,k,j,i);
        for (int a = 0; a < 3; ++a) {
          mS_d[a] = mfac * tmunu.S_d(m,a,k,j,i);
          for (int b = 0; b < 3; ++b) {
            mS_dd[a][b] = mfac * tmunu.S_dd(m,a,b,k,j,i);
            S += oopsi4 * g_uu(a,b) * mS_dd[a][b];
          }
        }
      }
    }

    // -----------------------------------------------------------------------------------
    // 2nd covariant derivative of the lapse
    // TODO(JMF): This could potentially be sped up by calculating d_i phi d^i alpha
    // beforehand.
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b) {
      Ddalpha_dd(a,b) = ddalpha_dd(a,b)
                       - 2.*(dphi_d(a)*dalpha_d(b) + dphi_d(b)*dalpha_d(a));
      for(int c = 0; c < 3; ++c) {
        Ddalpha_dd(a,b) -= Gamma_udd(c,a,b)*dalpha_d(c);
        for(int d = 0; d < 3; ++d) {
            Ddalpha_dd(a,b) += 2.*z4c.g_dd(m,a,b,k,j,i) * g_uu(c,d)
            * dphi_d(c) * dalpha_d(d);
        }
      }
    }

    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b) {
      Ddalpha += oopsi4 * g_uu(a,b) * Ddalpha_dd(a,b);
    }

    // -----------------------------------------------------------------------------------
    // Contractions of A_ab, inverse, and derivatives
    //
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b)
    for(int c = 0; c < 3; ++c)
    for(int d = 0; d < 3; ++d) {
      AA_dd(a,b) += g_uu(c,d) * z4c.vA_dd(m,a,c,k,j,i) * z4c.vA_dd(m,d,b,k,j,i);
    }
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b) {
      AA += g_uu(a,b) * AA_dd(a,b);
    }
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b)
    for(int c = 0; c < 3; ++c)
    for(int d = 0; d < 3; ++d) {
      A_uu(a,b) += g_uu(a,c) * g_uu(b,d) * z4c.vA_dd(m,c,d,k,j,i);
    }
    // TODO(JMF): dchi_d/chi_guarded is opt.chi_psi_power * dphi_d.
    for(int a = 0; a < 3; ++a) {
      for(int b = 0; b < 3; ++b) {
          DA_u(a) -= (3./2.) * A_uu(a,b) * dchi_d(b) / chi_guarded;
          DA_u(a) -= (1./3.) * g_uu(a,b) * (2.*dKhat_d(b) + dTheta_d(b));
      }
      for(int b = 0; b < 3; ++b)
      for(int c = 0; c < 3; ++c) {
        DA_u(a) += Gamma_udd(a,b,c) * A_uu(b,c);
      }
    }

    // -----------------------------------------------------------------------------------
    // Ricci scalar
    //
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b) {
      R += oopsi4 * g_uu(a,b) * (R_dd(a,b) + Rphi_dd(a,b));
    }

    // -----------------------------------------------------------------------------------
    // Hamiltonian constraint
    //
    // Note that the matter term is *not* included here; this is included explicitly when
    // calculating d_t \Theta.
    Ht = R + (2./3.)*SQR(K) - AA;// - 16.*M_PI*tmunu.E(m,k,j,i);

    // -----------------------------------------------------------------------------------
    // Finalize advective (Lie) derivatives
    //
    // Shift vector contractions
    for(int a = 0; a < 3; ++a) {
      dbeta += dbeta_du(a,a);
    }
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b) {
      ddbeta_d(a) += (1./3.) * ddbeta_ddu(a,b,b);
    }

    // Finalize Lchi
    Lchi += (1./6.) * opt.chi_psi_power * chi_guarded * dbeta;

    // Finalize LGam_u (note that this is not a real Lie derivative)
    for(int a = 0; a < 3; ++a) {
      LGam_u(a) += (2./3.) * Gamma_u(a) * dbeta;
      for(int b = 0; b < 3; ++b) {
        LGam_u(a) += g_uu(a,b) * ddbeta_d(b) - Gamma_u(b) * dbeta_du(b,a);
        for(int c = 0; c < 3; ++c) {
          LGam_u(a) += g_uu(b,c) * ddbeta_ddu(b,c,a);
        }
      }
    }

    // Finalize Lg_dd and LA_dd
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      Lg_dd(a,b) -= (2./3.) * z4c.g_dd(m,a,b,k,j,i) * dbeta;
      for(int c = 0; c < 3; ++c) {
        Lg_dd(a,b) += dbeta_du(a,c) * z4c.g_dd(m,b,c,k,j,i);
        Lg_dd(a,b) += dbeta_du(b,c) * z4c.g_dd(m,a,c,k,j,i);
      }
    }
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      LA_dd(a,b) -= (2./3.) * z4c.vA_dd(m,a,b,k,j,i) * dbeta;
      for(int c = 0; c < 3; ++c) {
        LA_dd(a,b) += dbeta_du(b,c) * z4c.vA_dd(m,a,c,k,j,i);
        LA_dd(a,b) += dbeta_du(a,c) * z4c.vA_dd(m,b,c,k,j,i);
      }
    }

    // -----------------------------------------------------------------------------------
    // Assemble RHS
    //
    // Khat, chi, and Theta
    // damp_kappa1_over_alpha divides the damping coefficient by the lapse, so that the
    // constraints are damped at a fixed rate per unit of coordinate time (in conformal
    // time the lapse grows with the scale factor)
    const Real kappa1 = opt.damp_kappa1_over_alpha
                        ? opt.damp_kappa1/fmax(z4c.alpha(m,k,j,i), 1.0e-30)
                        : opt.damp_kappa1;
    const Real kappag = opt.damp_kappa1_over_alpha
                        ? opt.damp_kappa_gam/fmax(z4c.alpha(m,k,j,i), 1.0e-30)
                        : opt.damp_kappa_gam;
    rhs.vKhat(m,k,j,i) = - Ddalpha + z4c.alpha(m,k,j,i)
      * (AA + (1./3.)*SQR(K)) +
      LKhat + kappa1*(1 - opt.damp_kappa2)
      * z4c.alpha(m,k,j,i) * z4c.vTheta(m,k,j,i);
    // Matter term
    if(!is_vacuum) {
      rhs.vKhat(m,k,j,i) += 4.*M_PI * z4c.alpha(m,k,j,i) * (S + mE - 2.*lam8);
    }
    rhs.chi(m,k,j,i) = Lchi - (1./6.) * opt.chi_psi_power *
      chi_guarded * z4c.alpha(m,k,j,i) * K;
    // Parabolic relaxation of the Hamiltonian constraint (off unless damp_ch is set)
    if (opt.damp_ch != 0.0 || opt.damp_ch_dx != 0.0) {
      Real Hfull = Ht;
      if(!is_vacuum) {
        Hfull -= 16.*M_PI * (mE + lam8);
      }
      Real ch = opt.damp_ch + opt.damp_ch_dx * size.d_view(m).dx1;
      rhs.chi(m,k,j,i) += 0.5 * ch * pow(chi_guarded, opt.damp_ch_chipow) * Hfull;
    }
    rhs.vTheta(m,k,j,i) = LTheta + z4c.alpha(m,k,j,i) * (
        0.5*Ht - (2. + opt.damp_kappa2) * kappa1 * z4c.vTheta(m,k,j,i));
    // Matter term
    if(!is_vacuum) {
      rhs.vTheta(m,k,j,i) -= 8.*M_PI * z4c.alpha(m,k,j,i) * (mE + lam8);
    }
    // If BSSN is enabled, theta is disabled.
    rhs.vTheta(m,k,j,i) *= opt.use_z4c;
    // Gamma's
    for(int a = 0; a < 3; ++a) {
      rhs.vGam_u(m,a,k,j,i) = 2.*z4c.alpha(m,k,j,i)*DA_u(a) + LGam_u(a);
      rhs.vGam_u(m,a,k,j,i) -= 2.*z4c.alpha(m,k,j,i) * (kappa1 + kappag) *
          (z4c.vGam_u(m,a,k,j,i) - Gamma_u(a));
      for(int b = 0; b < 3; ++b) {
        rhs.vGam_u(m,a,k,j,i) -= 2. * A_uu(a,b) * dalpha_d(b);
        // Matter term
        if(!is_vacuum) {
          rhs.vGam_u(m,a,k,j,i) -= 16.*M_PI * z4c.alpha(m,k,j,i)
                              * g_uu(a,b) * mS_d[b];
        }
      }
    }

    // g and A
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      rhs.g_dd(m,a,b,k,j,i) = - 2. * z4c.alpha(m,k,j,i) * z4c.vA_dd(m,a,b,k,j,i)
                      + Lg_dd(a,b);
      rhs.vA_dd(m,a,b,k,j,i) = oopsi4 *
          (-Ddalpha_dd(a,b) + z4c.alpha(m,k,j,i) * (R_dd(a,b) + Rphi_dd(a,b)));
      rhs.vA_dd(m,a,b,k,j,i) -= (1./3.) * z4c.g_dd(m,a,b,k,j,i)
                             * (-Ddalpha + z4c.alpha(m,k,j,i)*R);
      rhs.vA_dd(m,a,b,k,j,i) += z4c.alpha(m,k,j,i) * (K*z4c.vA_dd(m,a,b,k,j,i)
                             - 2.*AA_dd(a,b));
      rhs.vA_dd(m,a,b,k,j,i) += LA_dd(a,b);
      // Matter term
      if(!is_vacuum) {
        rhs.vA_dd(m,a,b,k,j,i) -= 8.*M_PI * z4c.alpha(m,k,j,i) *
                (oopsi4*mS_dd[a][b]
                 - (1./3.)*S*z4c.g_dd(m,a,b,k,j,i));
      }
    }
    // lapse function
    // lapse_volume adds the term -c gamma^(1/6) alpha Khat (gamma^(1/6) = chi^(-1/2)
    // for chi_psi_power = -4).  With c = 1/3 and zero shift a homogeneous universe
    // has alpha = a as with lapse_harmonic = 1/3 (conformal time), and
    // alpha - gamma^(1/6) is constant in time at every point, so that the lapse falls
    // to zero where the volume element collapses, as with the 1+log condition.
    Real const f = opt.lapse_oplog * opt.lapse_harmonicf
                 + opt.lapse_harmonic * z4c.alpha(m,k,j,i)
                 + ((opt.lapse_volume != 0.0)
                    ? opt.lapse_volume/sqrt(fmax(chi_guarded, 1.0e-30)) : 0.0);
    rhs.alpha(m,k,j,i) = opt.lapse_advect * Lalpha
                       - f * z4c.alpha(m,k,j,i) * z4c.vKhat(m,k,j,i);
    // lapse_kdriver adds a driver towards constant mean curvature,
    //   -mu alpha_ref alpha (Khat - Khat_ref),
    // with Khat_ref the volume mean of Khat and alpha_ref the largest lapse of this
    // stage.  It vanishes in a homogeneous universe; where the matter contracts
    // relative to the mean the lapse falls exponentially.
    if (opt.lapse_kdriver != 0.0) {
      rhs.alpha(m,k,j,i) -= opt.lapse_kdriver * opt.lapse_ref_alpha * z4c.alpha(m,k,j,i)
                            * (z4c.vKhat(m,k,j,i) - opt.lapse_ref_khat);
    }

    if (opt.slow_start_lapse) {
      Real W2 = (z4c.chi(m,k,j,i) > opt.chi_min_floor)
                    ? z4c.chi(m,k,j,i) : opt.chi_min_floor;
      Real W = pow(W2, 0.5);
      rhs.alpha(m,k,j,i) += opt.ssl_damping_amp*(W-z4c.alpha(m,k,j,i))
                            *pow(W,opt.ssl_damping_index)*exp(-0.5*pow(time/
                            (opt.ssl_damping_time),2));
    }

    // shift vector
    for(int a = 0; a < 3; ++a) {
      rhs.beta_u(m,a,k,j,i) = opt.shift_ggamma * z4c.vGam_u(m,a,k,j,i)
                            + opt.shift_advect * Lbeta_u(a);
      rhs.beta_u(m,a,k,j,i) -= opt.shift_eta * z4c.beta_u(m,a,k,j,i);
      // FORCE beta = 0
      //rhs.beta_u(m,a,k,j,i) = 0;
    }

    // harmonic gauge terms
    for(int a = 0; a < 3; ++a) {
      rhs.beta_u(m,a,k,j,i) += opt.shift_alpha2ggamma *
                          SQR(z4c.alpha(m,k,j,i)) * z4c.vGam_u(m,a,k,j,i);
      for(int b = 0; b < 3; ++b) {
        rhs.beta_u(m,a,k,j,i) += opt.shift_hh * z4c.alpha(m,k,j,i) *
          chi_guarded * (0.5 * z4c.alpha(m,k,j,i) * dchi_d(b) - dalpha_d(b)) * g_uu(a,b);
      }
    }

    // drift control correction
    if (dc_on) {
      Real &x1min = size.d_view(m).x1min;
      Real &x1max = size.d_view(m).x1max;
      Real &x2min = size.d_view(m).x2min;
      Real &x2max = size.d_view(m).x2max;
      Real &x3min = size.d_view(m).x3min;
      Real &x3max = size.d_view(m).x3max;
      Real x1 = CellCenterX(i - is, nx1, x1min, x1max);
      Real x2 = CellCenterX(j - js, nx2, x2min, x2max);
      Real x3 = CellCenterX(k - ks, nx3, x3min, x3max);

      Real const r2 = SQR(x1 - dc_c[0]) + SQR(x2 - dc_c[1]) + SQR(x3 - dc_c[2]);
      Real const g  = Kokkos::exp(-r2 * dc_inv_s2);

      if (dc_variety == DriftControl::Relaxation) {
        for (int a = 0; a < 3; ++a) {
          rhs.beta_u(m,a,k,j,i) -= dc_inv_tau[a]
                                 * (z4c.beta_u(m,a,k,j,i) - dc_target[a]) * g;
          rhs.beta_u(m,a,k,j,i) -= dc_gsupp[a] * z4c.vGam_u(m,a,k,j,i) * g;
        }
      } else {
        for (int a = 0; a < 3; ++a) {
          rhs.beta_u(m,a,k,j,i) -= dc_corr[a] * g;
        }
      }
    }
  });

  // Lapse relaxation and tracker-dependent shift damping (z4c_gauge_ext.hpp), in a
  // loop of their own; nothing is done unless their parameters are given
  AddGaugeExt(pmy_pack, pmy_pack->pz4c,
              MakeGaugeExt(pmy_pack->pz4c->gext, pmy_pack->pz4c->ptracker));

  // ===================================================================================
  // Add dissipation for stability
  //
  Real &diss = pmy_pack->pz4c->diss;
  auto &u0 = pmy_pack->pz4c->u0;
  auto &u_rhs = pmy_pack->pz4c->u_rhs;
  if (pmy_pack->pz4c->use_punc_ko &&
      pmy_pack->pz4c->u_punc.extent_int(0) >= nmb) {
    auto &u_punc = pmy_pack->pz4c->u_punc;
    par_for("K-O Regular Field Dissipation",
    DevExeSpace(),0,nmb-1,0,nz4c-1,ks,ke,js,je,is,ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      Real idx[] = {1/size.d_view(m).dx1, 1/size.d_view(m).dx2, 1/size.d_view(m).dx3};
      for(int a = 0; a < 3; ++a) {
        u_rhs(m,n,k,j,i) += (Diss<NGHOST>(a, idx, u0,     m, n, k, j, i)
                           - Diss<NGHOST>(a, idx, u_punc, m, n, k, j, i))*diss;
      }
    });
  } else {
    par_for("K-O Dissipation",
    DevExeSpace(),0,nmb-1,0,nz4c-1,ks,ke,js,je,is,ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      Real idx[] = {1/size.d_view(m).dx1, 1/size.d_view(m).dx2, 1/size.d_view(m).dx3};
      for(int a = 0; a < 3; ++a) {
        u_rhs(m,n,k,j,i) += Diss<NGHOST>(a, idx, u0, m, n, k, j, i)*diss;
      }
    });
  }

  return TaskStatus::complete;
}

template TaskStatus Z4c::CalcRHS<2>(Driver *pdriver, int stage);
template TaskStatus Z4c::CalcRHS<3>(Driver *pdriver, int stage);
template TaskStatus Z4c::CalcRHS<4>(Driver *pdriver, int stage);
} // namespace z4c
