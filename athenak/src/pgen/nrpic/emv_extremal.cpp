//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file emv_extremal.cpp
//! \brief Problem generator and diagnostics for 3+1 Einstein-Maxwell-Vlasov (EMV)
//! extremal black hole formation simulations (init_mode = single_cloud, two_shell_ku,
//! axisym_table).

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <string>
#include <type_traits>
#include <unistd.h>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "geodesic-grid/gauss_legendre.hpp"
#include "utils/inline_interpolator.hpp"
#include "z4c/z4c.hpp"
#include "z4c/z4c_amr.hpp"
#include "z4c/fastflow.hpp"
#include "maxwell/maxwell.hpp"
#include "particles/particles.hpp"
#include "particles/nrpic_kernels.hpp"
#include "pgen/pgen.hpp"

namespace {

constexpr int kRadN = 8192;

struct RadChunk10 { Real r[10]; };

[[noreturn]] void ExtremalFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in emv_extremal.cpp" << std::endl << msg << std::endl;
#if MPI_PARALLEL_ENABLED
  MPI_Abort(MPI_COMM_WORLD, 1);
#endif
  std::exit(EXIT_FAILURE);
}

std::string TrimStr(const std::string &s) {
  const size_t b = s.find_first_not_of(" \t\r\n");
  if (b == std::string::npos) return "";
  const size_t e = s.find_last_not_of(" \t\r\n");
  return s.substr(b, e - b + 1);
}

// Septic C^3 smooth step mapping [0, 1] -> [0, 1] with 3 vanishing derivatives at ends.
inline Real SmoothStepC3(const Real t_raw) {
  const Real t = std::max(static_cast<Real>(0.0), std::min(static_cast<Real>(1.0), t_raw));
  const Real t4 = t * t * t * t;
  return t4 * (35.0 + t * (-84.0 + t * (70.0 - 20.0 * t)));
}

// C^5 compactly supported ball kernel: f(r/R) = (1 - s^2)^5 for s < 1.
inline Real BallKernelC5(const Real r, const Real R) {
  if (!(r < R) || R <= 0.0) return 0.0;
  const Real s = r / R;
  const Real o = 1.0 - s * s;
  return o * o * o * o * o;
}

// C^5 compactly supported spherical shell kernel on [R_in, R_out].
inline Real ShellKernelC5(const Real r, const Real R_in, const Real R_out) {
  if (!(r > R_in && r < R_out) || !(R_out > R_in)) return 0.0;
  const Real r_mid = 0.5 * (R_in + R_out);
  const Real dr = 0.5 * (R_out - R_in);
  const Real s = (r - r_mid) / dr;
  const Real o = 1.0 - s * s;
  return o * o * o * o * o;
}

// C^5 compactly supported prolate spheroid kernel in cylindrical (rho, z).
inline Real SpheroidKernelC5(const Real rho, const Real z,
                             const Real a_perp, const Real a_z) {
  if (a_perp <= 0.0 || a_z <= 0.0) return 0.0;
  const Real s2 = (rho / a_perp) * (rho / a_perp) + (z / a_z) * (z / a_z);
  if (!(s2 < 1.0)) return 0.0;
  const Real o = 1.0 - s2;
  return o * o * o * o * o;
}

// 4-point uniform-grid cubic Lagrange weights centered on [i0, i0+3] at fractional t.
KOKKOS_INLINE_FUNCTION
void CubicLagrange4(const Real t, int npts, int &i0, Real w[4]) {
  int k = static_cast<int>(floor(t)) - 1;
  if (k < 0) k = 0;
  if (k > npts - 4) k = npts - 4;
  i0 = k;
  const Real x = t - static_cast<Real>(k);
  w[0] = -(x - 1.0) * (x - 2.0) * (x - 3.0) / 6.0;
  w[1] = 0.5 * x * (x - 2.0) * (x - 3.0);
  w[2] = -0.5 * x * (x - 1.0) * (x - 3.0);
  w[3] = x * (x - 1.0) * (x - 2.0) / 6.0;
}

struct ExtremalDiagConfig {
  bool configured = false;
  std::string fname_ext;
  std::string fname_sph;
  std::vector<Real> sphere_radii;
  int sphere_ntheta = 24;
  GaussLegendreGrid *gl_grid = nullptr;
  MeshBlockPack *gl_pack = nullptr;
  Real init_madm = 0.0;
  Real init_qtot = 0.0;
  Real init_jadm = 0.0;
  Real init_m0 = 0.0;
};

ExtremalDiagConfig g_ext_diag;

template <typename T, typename = void>
struct HasDecMaxwellExt : std::false_type {};

template <typename T>
struct HasDecMaxwellExt<
    T, std::void_t<decltype(std::declval<T *>()->IsDecStaggered()),
                   decltype(std::declval<T *>()->e_face),
                   decltype(std::declval<T *>()->b_face)>>
    : std::true_type {};

template <typename MaxT>
void FillDecFacesFromCellAvg(MaxT *pmx, MeshBlockPack *pmbp) {
  if constexpr (HasDecMaxwellExt<MaxT>::value) {
    if (pmx == nullptr || !pmx->IsDecStaggered()) return;
    pmx->ExchangeFieldGhosts();
    auto &indcs = pmbp->pmesh->mb_indcs;
    const int nmb1 = pmbp->nmb_thispack - 1;
    const int is = indcs.is, ie = indcs.ie;
    const int js = indcs.js, je = indcs.je;
    const int ks = indcs.ks, ke = indcs.ke;
    auto ef = pmx->e_face;
    auto bf = pmx->b_face;
    auto u0 = pmx->u0;
    const int iex = MaxT::I_EM_EX, iey = MaxT::I_EM_EY, iez = MaxT::I_EM_EZ;
    const int ibx = MaxT::I_EM_BX, iby = MaxT::I_EM_BY, ibz = MaxT::I_EM_BZ;
    par_for("emv_ext_dec_f1", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie + 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      ef.x1f(m, k, j, i) = 0.5 * (u0(m, iex, k, j, i - 1) + u0(m, iex, k, j, i));
      bf.x1f(m, k, j, i) = 0.5 * (u0(m, ibx, k, j, i - 1) + u0(m, ibx, k, j, i));
    });
    par_for("emv_ext_dec_f2", DevExeSpace(), 0, nmb1, ks, ke, js, je + 1, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      ef.x2f(m, k, j, i) = 0.5 * (u0(m, iey, k, j - 1, i) + u0(m, iey, k, j, i));
      bf.x2f(m, k, j, i) = 0.5 * (u0(m, iby, k, j - 1, i) + u0(m, iby, k, j, i));
    });
    par_for("emv_ext_dec_f3", DevExeSpace(), 0, nmb1, ks, ke + 1, js, je, is, ie,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      ef.x3f(m, k, j, i) = 0.5 * (u0(m, iez, k - 1, j, i) + u0(m, iez, k, j, i));
      bf.x3f(m, k, j, i) = 0.5 * (u0(m, ibz, k - 1, j, i) + u0(m, ibz, k, j, i));
    });
  } else {
    (void) pmx;
    (void) pmbp;
  }
}

struct RadialComponentSpec {
  bool is_shell = false;
  Real M0 = 0.0;
  Real Q_target = 0.0;
  Real q_in = 0.0;
  Real q_out = 0.0;
  bool variable_qm = false;
  Real r_trans = 0.0;
  Real w_trans = 1.0;
  Real R1 = 4.0;
  Real R_in = 0.0;
  Real p_in = 0.0;
  Real vel_rscale = 1.0;
  bool uniform_v = false;
  Real u_tang = 0.0;
  Real omega_spin = 0.0;
  Real norm_amp = 0.0;  // sets integral 4*pi r^2 rho0 = M0

  inline Real Rho0(const Real r) const {
    const Real k = is_shell ? ShellKernelC5(r, R_in, R1) : BallKernelC5(r, R1);
    return norm_amp * k;
  }

  inline Real QOverM(const Real r) const {
    if (!variable_qm) return q_in;
    const Real t = (r - (r_trans - 0.5 * w_trans)) / w_trans;
    return q_in + (q_out - q_in) * SmoothStepC3(t);
  }

  inline Real Ur(const Real r) const {
    if (p_in == 0.0) return 0.0;
    if (is_shell && uniform_v) return -p_in;
    return -p_in * (r / std::sqrt(vel_rscale * vel_rscale + r * r));
  }
};

struct RadialIDTable {
  int nr = kRadN;
  Real r_scale = 1.0;
  Real r_max = 512.0;
  Real dxi = 0.0;
  Real M_ADM = 0.0;
  Real Q_tot = 0.0;
  Real J_ADM = 0.0;
  Real M0_tot = 0.0;
  Real psi_center = 1.0;
  std::vector<Real> r;
  std::vector<Real> psi;
  std::vector<Real> q_over_r3;
  std::vector<Real> aL_over_r2;
  std::vector<Real> g_spin;
  std::vector<Real> comp_Q;
};

RadialIDTable SolveRadialConstraints(const std::vector<RadialComponentSpec> &comps,
                                     const Real r_scale, const Real r_max,
                                     const bool solve_psi) {
  RadialIDTable tab;
  tab.nr = kRadN;
  tab.r_scale = r_scale;
  tab.r_max = r_max;
  const Real xi_max = std::asinh(r_max / r_scale);
  tab.dxi = xi_max / static_cast<Real>(tab.nr - 1);

  tab.r.resize(tab.nr);
  for (int k = 0; k < tab.nr; ++k) {
    tab.r[k] = r_scale * std::sinh(static_cast<Real>(k) * tab.dxi);
  }

  std::vector<RadialComponentSpec> cs = comps;
  tab.M0_tot = 0.0;
  tab.comp_Q.assign(cs.size(), 0.0);
  for (size_t ic = 0; ic < cs.size(); ++ic) {
    auto &c = cs[ic];
    Real integ = 0.0, qinteg = 0.0;
    Real prev = 0.0, qprev = 0.0;
    for (int k = 0; k < tab.nr; ++k) {
      const Real rk = tab.r[k];
      const Real kern = c.is_shell ? ShellKernelC5(rk, c.R_in, c.R1) : BallKernelC5(rk, c.R1);
      const Real val = 4.0 * M_PI * rk * rk * kern;
      const Real qval = c.QOverM(rk) * val;
      if (k > 0) {
        const Real dr = rk - tab.r[k - 1];
        integ += 0.5 * (prev + val) * dr;
        qinteg += 0.5 * (qprev + qval) * dr;
      }
      prev = val;
      qprev = qval;
    }
    if (!(integ > 0.0)) {
      ExtremalFatal("Zero density integral in SolveRadialConstraints");
    }
    c.norm_amp = c.M0 / integ;
    tab.comp_Q[ic] = c.norm_amp * qinteg;
    tab.M0_tot += c.M0;
  }

  std::vector<Real> rho0(tab.nr, 0.0), rhoq(tab.nr, 0.0), Sr(tab.nr, 0.0), romega(tab.nr, 0.0);
  std::vector<Real> q_enc(tab.nr, 0.0), aL_int(tab.nr, 0.0), J_enc(tab.nr, 0.0);

  for (int k = 0; k < tab.nr; ++k) {
    const Real rk = tab.r[k];
    for (const auto &c : cs) {
      const Real r0c = c.Rho0(rk);
      rho0[k] += r0c;
      rhoq[k] += c.QOverM(rk) * r0c;
      Sr[k] += r0c * c.Ur(rk);
      romega[k] += r0c * c.omega_spin;
    }
    if (k > 0) {
      const Real dr = rk - tab.r[k - 1];
      const Real r_prev = tab.r[k - 1];
      q_enc[k] = q_enc[k - 1] +
                 0.5 * (4.0 * M_PI * (r_prev * r_prev * rhoq[k - 1] + rk * rk * rhoq[k])) * dr;
      aL_int[k] = aL_int[k - 1] +
                  0.5 * (r_prev * r_prev * r_prev * Sr[k - 1] + rk * rk * rk * Sr[k]) * dr;
      const Real j0 = (8.0 * M_PI / 3.0) * r_prev * r_prev * r_prev * r_prev * romega[k - 1];
      const Real j1 = (8.0 * M_PI / 3.0) * rk * rk * rk * rk * romega[k];
      J_enc[k] = J_enc[k - 1] + 0.5 * (j0 + j1) * dr;
    }
  }
  tab.Q_tot = q_enc.back();
  tab.J_ADM = J_enc.back();

  tab.q_over_r3.resize(tab.nr);
  tab.aL_over_r2.resize(tab.nr);
  tab.g_spin.resize(tab.nr);
  std::vector<Real> E2(tab.nr, 0.0), A2(tab.nr, 0.0);

  tab.q_over_r3[0] = (4.0 * M_PI / 3.0) * rhoq[0];
  tab.aL_over_r2[0] = 0.0;
  tab.g_spin[0] = (8.0 * M_PI / 5.0) * romega[0];
  for (int k = 1; k < tab.nr; ++k) {
    const Real rk = tab.r[k];
    const Real r2 = rk * rk;
    const Real r3 = r2 * rk;
    const Real r5 = r3 * r2;
    const Real q3 = q_enc[k] / r3;
    const Real aL = 12.0 * M_PI * aL_int[k] / r3;
    tab.q_over_r3[k] = q3;
    tab.aL_over_r2[k] = aL / r2;
    tab.g_spin[k] = 3.0 * J_enc[k] / r5;
    const Real Er = q_enc[k] / r2;
    E2[k] = Er * Er;
    A2[k] = (2.0 / 3.0) * aL * aL;
  }

  tab.psi.assign(tab.nr, 1.0);
  if (!solve_psi) {
    return tab;
  }

  // Geometric factors for conservative radial Laplacian
  std::vector<Real> rh(tab.nr - 1), a_coef(tab.nr, 0.0), c_coef(tab.nr, 0.0);
  for (int k = 0; k < tab.nr - 1; ++k) {
    rh[k] = 0.5 * (tab.r[k] + tab.r[k + 1]);
  }
  const Real V0 = (rh[0] * rh[0] * rh[0]) / 3.0;
  c_coef[0] = (rh[0] * rh[0]) / (V0 * (tab.r[1] - tab.r[0]));
  for (int k = 1; k < tab.nr - 1; ++k) {
    const Real Vk = (rh[k] * rh[k] * rh[k] - rh[k - 1] * rh[k - 1] * rh[k - 1]) / 3.0;
    a_coef[k] = (rh[k - 1] * rh[k - 1]) / (Vk * (tab.r[k] - tab.r[k - 1]));
    c_coef[k] = (rh[k] * rh[k]) / (Vk * (tab.r[k + 1] - tab.r[k]));
  }

  const Real r_core = std::max(0.5, 0.3 * comps[0].R1);
  for (int k = 0; k < tab.nr; ++k) {
    tab.psi[k] = 1.0 + tab.M0_tot / (2.0 * std::sqrt(tab.r[k] * tab.r[k] + r_core * r_core));
  }

  auto eval_res = [&](const std::vector<Real> &psi, std::vector<Real> &res,
                      std::vector<Real> &dS) -> Real {
    Real max_res = 0.0;
    for (int k = 0; k < tab.nr; ++k) {
      const Real pk = psi[k];
      const Real rk = tab.r[k];
      const Real ip = 1.0 / pk;
      const Real ip2 = ip * ip;
      const Real ip4 = ip2 * ip2;

      Real S = 0.0, Sp = 0.0;
      for (const auto &c : cs) {
        const Real r0c = c.Rho0(rk);
        if (r0c > 0.0) {
          const Real ur = c.Ur(rk);
          const Real u2 = ur * ur + c.u_tang * c.u_tang;
          const Real W = std::sqrt(1.0 + ip4 * u2);
          S += 2.0 * M_PI * r0c * ip * W;
          Sp -= 2.0 * M_PI * r0c * ip2 * (1.0 + 3.0 * ip4 * u2) / W;
        }
      }
      const Real Eterm = 0.25 * E2[k] * ip2 * ip;
      const Real Aterm = 0.125 * A2[k] * ip4 * ip2 * ip;
      S += Eterm + Aterm;
      Sp -= 3.0 * Eterm * ip + 7.0 * Aterm * ip;
      dS[k] = Sp;

      Real lap = 0.0;
      if (k == 0) {
        lap = c_coef[0] * (psi[1] - psi[0]);
        res[k] = lap + S;
      } else if (k < tab.nr - 1) {
        lap = a_coef[k] * psi[k - 1] - (a_coef[k] + c_coef[k]) * pk + c_coef[k] * psi[k + 1];
        res[k] = lap + S;
      } else {
        const Real alpha_bc = tab.r[k] / (tab.r[k] - tab.r[k - 1]);
        res[k] = alpha_bc * (pk - psi[k - 1]) + (pk - 1.0);
        dS[k] = 0.0;
      }
      max_res = std::max(max_res, std::fabs(res[k]));
    }
    return max_res;
  };

  const int N = tab.nr;
  std::vector<Real> res(N), dS(N), sub(N), diag(N), sup(N), rhs(N), dpsi(N), trial(N);
  std::vector<Real> c_prime(N), d_prime(N), res_try(N), dS_try(N);

  Real max_res = eval_res(tab.psi, res, dS);
  for (int it = 0; it < 60 && max_res > 1.0e-13; ++it) {
    sub[0] = 0.0;
    diag[0] = -c_coef[0] + dS[0];
    sup[0] = c_coef[0];
    rhs[0] = -res[0];
    for (int k = 1; k < N - 1; ++k) {
      sub[k] = a_coef[k];
      diag[k] = -(a_coef[k] + c_coef[k]) + dS[k];
      sup[k] = c_coef[k];
      rhs[k] = -res[k];
    }
    const Real alpha_bc = tab.r[N - 1] / (tab.r[N - 1] - tab.r[N - 2]);
    sub[N - 1] = -alpha_bc;
    diag[N - 1] = alpha_bc + 1.0;
    sup[N - 1] = 0.0;
    rhs[N - 1] = -res[N - 1];

    c_prime[0] = sup[0] / diag[0];
    d_prime[0] = rhs[0] / diag[0];
    for (int k = 1; k < N; ++k) {
      const Real denom = diag[k] - sub[k] * c_prime[k - 1];
      c_prime[k] = (k < N - 1) ? (sup[k] / denom) : 0.0;
      d_prime[k] = (rhs[k] - sub[k] * d_prime[k - 1]) / denom;
    }
    dpsi[N - 1] = d_prime[N - 1];
    for (int k = N - 2; k >= 0; --k) {
      dpsi[k] = d_prime[k] - c_prime[k] * dpsi[k + 1];
    }

    Real lam = 1.0;
    bool accepted = false;
    for (int ls = 0; ls < 12; ++ls) {
      bool pos_ok = true;
      for (int k = 0; k < N; ++k) {
        trial[k] = tab.psi[k] + lam * dpsi[k];
        if (!(trial[k] > 0.1)) { pos_ok = false; break; }
      }
      if (pos_ok) {
        const Real nr = eval_res(trial, res_try, dS_try);
        if (nr < max_res || ls == 11) {
          tab.psi.swap(trial);
          res.swap(res_try);
          dS.swap(dS_try);
          max_res = nr;
          accepted = true;
          break;
        }
      }
      lam *= 0.5;
    }
    if (!accepted) break;
  }

  tab.psi_center = tab.psi[0];
  tab.M_ADM = 2.0 * tab.r[N - 1] * (tab.psi[N - 1] - 1.0);
  if (global_variable::my_rank == 0) {
    std::cout << "EMV_EXTREMAL radial solver: M0=" << tab.M0_tot
              << " Q_tot=" << tab.Q_tot << " M_ADM=" << tab.M_ADM
              << " Q/M_ADM=" << ((tab.M_ADM > 0.0) ? tab.Q_tot / tab.M_ADM : 0.0)
              << " psi(0)=" << tab.psi_center
              << " max_res=" << std::scientific << max_res << std::fixed << std::endl;
  }
  return tab;
}

struct AxisymTableMeta {
  int nr = 0;
  int nmu = 0;
  Real r_scale = 1.0;
  Real r_max = 256.0;
  std::string mode;
  Real M0 = 1.0;
  Real Q_tot = 0.0;
  Real M_ADM = 1.0;
  Real J_ADM = 0.0;
  Real q_over_m = 0.0;
  Real R_cloud = 4.0;
  Real ellip = 1.0;
  Real omega_spin = 0.0;
  Real p_in = 0.0;
  Real r_v = 1.0;
  Real u_tang = 0.0;
  std::vector<Real> psi;
  std::vector<Real> Er_tilde;
  std::vector<Real> Ez_tilde;
};

AxisymTableMeta LoadAxisymTable(const std::string &fname) {
  std::ifstream fin(fname);
  if (!fin.is_open()) {
    ExtremalFatal("Cannot open axisym table_file: " + fname);
  }
  AxisymTableMeta meta;
  std::string line;
  auto parse_kv = [&](const std::string &k, const std::string &v) {
    if (k == "nr") meta.nr = std::stoi(v);
    else if (k == "nmu") meta.nmu = std::stoi(v);
    else if (k == "r_scale") meta.r_scale = std::stod(v);
    else if (k == "r_max") meta.r_max = std::stod(v);
    else if (k == "mode") meta.mode = v;
    else if (k == "M0") meta.M0 = std::stod(v);
    else if (k == "Q_tot") meta.Q_tot = std::stod(v);
    else if (k == "M_ADM") meta.M_ADM = std::stod(v);
    else if (k == "J_ADM") meta.J_ADM = std::stod(v);
    else if (k == "q_over_m") meta.q_over_m = std::stod(v);
    else if (k == "R_cloud") meta.R_cloud = std::stod(v);
    else if (k == "ellip") meta.ellip = std::stod(v);
    else if (k == "omega_spin") meta.omega_spin = std::stod(v);
    else if (k == "p_in") meta.p_in = std::stod(v);
    else if (k == "r_v") meta.r_v = std::stod(v);
    else if (k == "u_tang") meta.u_tang = std::stod(v);
  };

  while (std::getline(fin, line)) {
    const std::string t = TrimStr(line);
    if (t.empty()) continue;
    if (t[0] == '#') {
      std::string body = TrimStr(t.substr(1));
      std::istringstream iss(body);
      std::vector<std::string> toks;
      std::string tok;
      while (iss >> tok) toks.push_back(tok);
      for (size_t i = 0; i + 2 < toks.size(); ++i) {
        if (toks[i + 1] == "=") {
          parse_kv(toks[i], toks[i + 2]);
          i += 2;
        }
      }
      continue;
    }
    if (meta.nr < 8 || meta.nmu < 8) {
      ExtremalFatal("Malformed axisym table header in " + fname);
    }
    const size_t ntot = static_cast<size_t>(meta.nr) * static_cast<size_t>(meta.nmu);
    if (meta.psi.empty()) {
      meta.psi.reserve(ntot);
      meta.Er_tilde.reserve(ntot);
      meta.Ez_tilde.reserve(ntot);
    }
    std::istringstream iss(t);
    Real p, er, ez;
    if (!(iss >> p >> er >> ez)) {
      ExtremalFatal("Bad row in axisym table " + fname);
    }
    meta.psi.push_back(p);
    meta.Er_tilde.push_back(er);
    meta.Ez_tilde.push_back(ez);
  }
  const size_t ntot = static_cast<size_t>(meta.nr) * static_cast<size_t>(meta.nmu);
  if (meta.psi.size() != ntot) {
    ExtremalFatal("Axisym table row count mismatch in " + fname + ": got " +
                  std::to_string(meta.psi.size()) + ", expected " + std::to_string(ntot));
  }
  return meta;
}

inline void OrthoBasis(const Real x[3], Real e1[3], Real e2[3]) {
  const Real r = std::sqrt(x[0] * x[0] + x[1] * x[1] + x[2] * x[2]);
  if (!(r > 0.0)) {
    e1[0] = 1.0; e1[1] = 0.0; e1[2] = 0.0;
    e2[0] = 0.0; e2[1] = 1.0; e2[2] = 0.0;
    return;
  }
  const Real n[3] = {x[0] / r, x[1] / r, x[2] / r};
  Real seed[3] = {0.0, 0.0, 1.0};
  if (std::fabs(n[2]) > 0.9) {
    seed[0] = 1.0; seed[1] = 0.0; seed[2] = 0.0;
  }
  e1[0] = seed[1] * n[2] - seed[2] * n[1];
  e1[1] = seed[2] * n[0] - seed[0] * n[2];
  e1[2] = seed[0] * n[1] - seed[1] * n[0];
  const Real nrm1 = std::sqrt(e1[0] * e1[0] + e1[1] * e1[1] + e1[2] * e1[2]);
  e1[0] /= nrm1; e1[1] /= nrm1; e1[2] /= nrm1;
  e2[0] = n[1] * e1[2] - n[2] * e1[1];
  e2[1] = n[2] * e1[0] - n[0] * e1[2];
  e2[2] = n[0] * e1[1] - n[1] * e1[0];
}

struct ParticleInitRec {
  Real x[3];
  Real u[3];
  Real m;
  Real q;
  int sp;
};

void AppendRadialLatticeParticles(const RadialComponentSpec &c,
                                  const int nlat,
                                  const int sp_id,
                                  const bool use_axisym_spheroid,
                                  const Real ellip,
                                  const Real mesh_min[3],
                                  const Real mesh_max[3],
                                  std::vector<ParticleInitRec> &out) {
  const Real R_outer = c.R1;
  Real a_perp = R_outer, a_z = R_outer;
  if (use_axisym_spheroid && ellip > 0.0) {
    a_perp = R_outer * std::pow(ellip, -1.0 / 3.0);
    a_z = R_outer * std::pow(ellip, 2.0 / 3.0);
  }
  const Real Lx = std::max(R_outer, a_perp);
  const Real Ly = std::max(R_outer, a_perp);
  const Real Lz = std::max(R_outer, a_z);
  const Real dx = 2.0 * Lx / static_cast<Real>(nlat);
  const Real dy = 2.0 * Ly / static_cast<Real>(nlat);
  const Real dz = 2.0 * Lz / static_cast<Real>(nlat);

  std::vector<ParticleInitRec> raw;
  Real sum_w = 0.0, sum_qw = 0.0;

  for (int kz = 0; kz < nlat; ++kz) {
    const Real z = -Lz + (static_cast<Real>(kz) + 0.5) * dz;
    if (z <= mesh_min[2] || z >= mesh_max[2]) continue;
    for (int jy = 0; jy < nlat; ++jy) {
      const Real y = -Ly + (static_cast<Real>(jy) + 0.5) * dy;
      if (y <= mesh_min[1] || y >= mesh_max[1]) continue;
      for (int ix = 0; ix < nlat; ++ix) {
        const Real x = -Lx + (static_cast<Real>(ix) + 0.5) * dx;
        if (x <= mesh_min[0] || x >= mesh_max[0]) continue;
        const Real rho = std::sqrt(x * x + y * y);
        const Real r = std::sqrt(x * x + y * y + z * z);
        const Real w = use_axisym_spheroid
            ? SpheroidKernelC5(rho, z, a_perp, a_z)
            : (c.is_shell ? ShellKernelC5(r, c.R_in, c.R1) : BallKernelC5(r, c.R1));
        if (!(w > 1.0e-12)) continue;

        const Real ur = c.Ur(r);
        const Real inv_r = (r > 0.0) ? (1.0 / r) : 0.0;
        const Real ux_b = ur * x * inv_r - c.omega_spin * y;
        const Real uy_b = ur * y * inv_r + c.omega_spin * x;
        const Real uz_b = ur * z * inv_r;
        const Real qm = c.QOverM(r);

        if (std::fabs(c.u_tang) > 0.0) {
          const Real pos[3] = {x, y, z};
          Real e1[3], e2[3];
          OrthoBasis(pos, e1, e2);
          const Real ut = c.u_tang;
          const Real dirs[4][3] = {
            { e1[0],  e1[1],  e1[2]},
            {-e1[0], -e1[1], -e1[2]},
            { e2[0],  e2[1],  e2[2]},
            {-e2[0], -e2[1], -e2[2]}
          };
          for (int d = 0; d < 4; ++d) {
            ParticleInitRec rec;
            rec.x[0] = x; rec.x[1] = y; rec.x[2] = z;
            rec.u[0] = ux_b + ut * dirs[d][0];
            rec.u[1] = uy_b + ut * dirs[d][1];
            rec.u[2] = uz_b + ut * dirs[d][2];
            rec.m = 0.25 * w;
            rec.q = 0.25 * w * qm;
            rec.sp = sp_id;
            raw.push_back(rec);
            sum_w += rec.m;
            sum_qw += rec.q;
          }
        } else {
          ParticleInitRec rec;
          rec.x[0] = x; rec.x[1] = y; rec.x[2] = z;
          rec.u[0] = ux_b; rec.u[1] = uy_b; rec.u[2] = uz_b;
          rec.m = w;
          rec.q = w * qm;
          rec.sp = sp_id;
          raw.push_back(rec);
          sum_w += w;
          sum_qw += w * qm;
        }
      }
    }
  }

  if (raw.empty() || !(sum_w > 0.0)) {
    ExtremalFatal("Particle lattice produced zero active particles inside mesh");
  }
  const Real scale_m = c.M0 / sum_w;
  const Real scale_q = (std::fabs(c.Q_target) > 0.0 && std::fabs(sum_qw) > 0.0)
      ? (c.Q_target / sum_qw) : scale_m;
  for (auto &rec : raw) {
    rec.m *= scale_m;
    rec.q *= scale_q;
    out.push_back(rec);
  }
}

void UploadParticlesRank0Safe(MeshBlockPack *pmbp, const std::vector<ParticleInitRec> &recs) {
  particles::Particles *pp = pmbp->ppart;
  if (pp->nr_multirank && global_variable::my_rank != 0) {
    return;
  }
  const int np = static_cast<int>(recs.size());
  pp->SetNumberOfParticles(np);
  HostArray2D<Real> rh("rh_ext", pp->nrdata, np);
  HostArray2D<int> ih("ih_ext", pp->nidata, np);
  const int gids = pmbp->gids;
  for (int p = 0; p < np; ++p) {
    rh(IPX, p) = recs[p].x[0];
    rh(IPY, p) = recs[p].x[1];
    rh(IPZ, p) = recs[p].x[2];
    rh(IPVX, p) = recs[p].u[0];
    rh(IPVY, p) = recs[p].u[1];
    rh(IPVZ, p) = recs[p].u[2];
    rh(IPM, p) = recs[p].m;
    rh(IPTAU, p) = 0.0;
    if (pp->nrdata > IPQ) {
      rh(IPQ, p) = recs[p].q;
    }
    ih(PGID, p) = gids;
    ih(PTAG, p) = p;
    ih(PSP, p) = recs[p].sp;
    ih(PPERI, p) = 0;
  }
  Kokkos::deep_copy(pp->prtcl_rdata, rh);
  Kokkos::deep_copy(pp->prtcl_idata, ih);
}

template <int NGHOST>
void EvalSphereDiagnostics(Mesh *pm, const GaussLegendreGrid &gl,
                           const std::vector<Real> &radii,
                           const std::vector<Real> &m0_enc,
                           const std::vector<Real> &qp_enc,
                           FILE *fp_sph) {
  MeshBlockPack *pmbp = pm->pmb_pack;
  const auto indcs = pm->mb_indcs;
  const auto size = pmbp->pmb->mb_size;
  const int nmb = pmbp->nmb_thispack;
  const int nangles = gl.nangles;
  const auto polar_pos = gl.polar_pos;
  const auto int_w = gl.int_weights;

  const auto u_adm = pmbp->padm->u_adm;
  const auto u_z4c = pmbp->pz4c->u0;
  const auto u_em = pmbp->pmaxwell->u0;

  const Real r_box_max = std::min({std::fabs(pm->mesh_size.x1min),
                                   std::fabs(pm->mesh_size.x1max),
                                   std::fabs(pm->mesh_size.x2min),
                                   std::fabs(pm->mesh_size.x2max),
                                   std::fabs(pm->mesh_size.x3min),
                                   std::fabs(pm->mesh_size.x3max)}) - 0.5;

  const int i_ex = maxwell::Maxwell::I_EM_EX;
  const int i_ey = maxwell::Maxwell::I_EM_EY;
  const int i_ez = maxwell::Maxwell::I_EM_EZ;
  const int i_bx = maxwell::Maxwell::I_EM_BX;
  const int i_by = maxwell::Maxwell::I_EM_BY;
  const int i_bz = maxwell::Maxwell::I_EM_BZ;
  const int i_alp = z4c::Z4c::I_Z4C_ALPHA;
  const int i_chi = z4c::Z4c::I_Z4C_CHI;
  const int i_gxx = adm::ADM::I_ADM_GXX, i_gxy = adm::ADM::I_ADM_GXY, i_gxz = adm::ADM::I_ADM_GXZ;
  const int i_gyy = adm::ADM::I_ADM_GYY, i_gyz = adm::ADM::I_ADM_GYZ, i_gzz = adm::ADM::I_ADM_GZZ;
  const int i_kxx = adm::ADM::I_ADM_KXX, i_kxy = adm::ADM::I_ADM_KXY, i_kxz = adm::ADM::I_ADM_KXZ;
  const int i_kyy = adm::ADM::I_ADM_KYY, i_kyz = adm::ADM::I_ADM_KYZ, i_kzz = adm::ADM::I_ADM_KZZ;

  const int ns = static_cast<int>(radii.size());
  for (int s = 0; s < ns; ++s) {
    const Real r_s = radii[s];
    if (!(r_s > 0.0) || r_s > r_box_max) continue;

    array_sum::GlobalSum sums;
    Real th_out_max = -1.0e100;

    Kokkos::parallel_reduce("emv_ext_sphere",
    Kokkos::RangePolicy<>(DevExeSpace(), 0, nangles),
    KOKKOS_LAMBDA(const int &p, array_sum::GlobalSum &lsum, Real &lth_max) {
      const Real th = polar_pos.d_view(p, 0);
      const Real ph = polar_pos.d_view(p, 1);
      const Real sinth = Kokkos::sin(th);
      const Real costh = Kokkos::cos(th);
      const Real sinph = Kokkos::sin(ph);
      const Real cosph = Kokkos::cos(ph);
      if (!(sinth > 0.0)) return;

      const Real nx = sinth * cosph;
      const Real ny = sinth * sinph;
      const Real nz = costh;
      Real pos[3] = {r_s * nx, r_s * ny, r_s * nz};

      int m_own = -1;
      for (int m = 0; m < nmb; ++m) {
        const auto &b = size.d_view(m);
        if (pos[0] >= b.x1min && pos[0] < b.x1max &&
            pos[1] >= b.x2min && pos[1] < b.x2max &&
            pos[2] >= b.x3min && pos[2] < b.x3max) {
          m_own = m;
          break;
        }
      }
      if (m_own < 0) return;

      auto iw = IndicesAndWeights<NGHOST>(indcs, size, pos, nmb);
      if (iw.ii0 < 0) return;

      const int gind_arr[3][3] = {
        {i_gxx, i_gxy, i_gxz},
        {i_gxy, i_gyy, i_gyz},
        {i_gxz, i_gyz, i_gzz}
      };
      const int kind_arr[3][3] = {
        {i_kxx, i_kxy, i_kxz},
        {i_kxy, i_kyy, i_kyz},
        {i_kxz, i_kyz, i_kzz}
      };

      Real g[3][3], K[3][3], dg[3][3][3];
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          const Real gv = InterpolateLagrange<NGHOST>(u_adm, gind_arr[a][b], indcs, iw);
          const Real Kv = InterpolateLagrange<NGHOST>(u_adm, kind_arr[a][b], indcs, iw);
          g[a][b] = g[b][a] = gv;
          K[a][b] = K[b][a] = Kv;
          for (int c = 0; c < 3; ++c) {
            const Real dgv = InterpolateLagrangeDeriv<NGHOST>(
                u_adm, gind_arr[a][b], indcs, size, pos, iw, c);
            dg[c][a][b] = dg[c][b][a] = dgv;
          }
        }
      }

      const Real detg = adm::SpatialDet(g[0][0], g[0][1], g[0][2],
                                        g[1][1], g[1][2], g[2][2]);
      if (!(detg > 0.0)) return;
      const Real sdetg = Kokkos::sqrt(detg);
      Real gu[3][3];
      adm::SpatialInv(1.0 / detg, g[0][0], g[0][1], g[0][2], g[1][1], g[1][2], g[2][2],
                      &gu[0][0], &gu[0][1], &gu[0][2], &gu[1][1], &gu[1][2], &gu[2][2]);
      gu[1][0] = gu[0][1]; gu[2][0] = gu[0][2]; gu[2][1] = gu[1][2];

      const Real nvec[3] = {nx, ny, nz};
      Real mu[3] = {0.0, 0.0, 0.0};
      Real norm2 = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          mu[a] += gu[a][b] * nvec[b];
        }
        norm2 += nvec[a] * mu[a];
      }
      if (!(norm2 > 0.0)) return;
      const Real u = Kokkos::sqrt(norm2);
      const Real su[3] = {mu[0] / u, mu[1] / u, mu[2] / u};

      const Real dXth[3] = {r_s * costh * cosph, r_s * costh * sinph, -r_s * sinth};
      const Real dXph[3] = {-r_s * sinth * sinph, r_s * sinth * cosph, 0.0};
      Real h11 = 0.0, h12 = 0.0, h22 = 0.0;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          h11 += dXth[a] * dXth[b] * g[a][b];
          h12 += dXth[a] * dXph[b] * g[a][b];
          h22 += dXph[a] * dXph[b] * g[a][b];
        }
      }
      const Real deth = h11 * h22 - h12 * h12;
      if (!(deth > 0.0)) return;
      const Real dA = int_w.d_view(p) * Kokkos::sqrt(deth) / sinth;

      Real div_s = 0.0;
      Real K_tr = 0.0, K_nn = 0.0;
      const Real inv_r = 1.0 / r_s;
      for (int a = 0; a < 3; ++a) {
        for (int b = 0; b < 3; ++b) {
          Real Gkn = 0.0;
          for (int l = 0; l < 3; ++l) {
            Gkn += 0.5 * mu[l] * (dg[a][b][l] + dg[b][a][l] - dg[l][a][b]);
          }
          const Real ddr = (((a == b) ? 1.0 : 0.0) - nvec[a] * nvec[b]) * inv_r;
          const Real qab = gu[a][b] - su[a] * su[b];
          div_s += qab * (ddr - Gkn);
          K_tr += gu[a][b] * K[a][b];
          K_nn += su[a] * su[b] * K[a][b];
        }
      }
      div_s /= u;
      const Real th_out = div_s + K_nn - K_tr;
      const Real th_in  = -div_s + K_nn - K_tr;

      const Real Ex = InterpolateLagrange<NGHOST>(u_em, i_ex, indcs, iw);
      const Real Ey = InterpolateLagrange<NGHOST>(u_em, i_ey, indcs, iw);
      const Real Ez = InterpolateLagrange<NGHOST>(u_em, i_ez, indcs, iw);
      const Real Bx = InterpolateLagrange<NGHOST>(u_em, i_bx, indcs, iw);
      const Real By = InterpolateLagrange<NGHOST>(u_em, i_by, indcs, iw);
      const Real Bz = InterpolateLagrange<NGHOST>(u_em, i_bz, indcs, iw);
      const Real alp = InterpolateLagrange<NGHOST>(u_z4c, i_alp, indcs, iw);
      const Real chi = InterpolateLagrange<NGHOST>(u_z4c, i_chi, indcs, iw);

      const Real inv_sgu = 1.0 / (sdetg * u);
      const Real Edot = (Ex * nx + Ey * ny + Ez * nz) * inv_sgu;
      const Real Bdot = (Bx * nx + By * ny + Bz * nz) * inv_sgu;

      array_sum::GlobalSum v;
      v.the_array[0] = dA;
      v.the_array[1] = dA * Edot;
      v.the_array[2] = dA * Bdot;
      v.the_array[3] = dA * th_out;
      v.the_array[4] = dA * th_in;
      v.the_array[5] = dA * th_out * th_in;
      v.the_array[6] = dA * alp;
      v.the_array[7] = dA * chi;
      for (int q = 8; q < NREDUCTION_VARIABLES; ++q) { v.the_array[q] = 0.0; }
      lsum += v;
      lth_max = Kokkos::fmax(lth_max, th_out);
    }, Kokkos::Sum<array_sum::GlobalSum>(sums), Kokkos::Max<Real>(th_out_max));

#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, sums.the_array, 8, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
    MPI_Allreduce(MPI_IN_PLACE, &th_out_max, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
#endif

    const Real area = sums.the_array[0];
    if (!(area > 0.0) || global_variable::my_rank != 0 || fp_sph == nullptr) continue;

    const Real R_areal = std::sqrt(area / (4.0 * M_PI));
    const Real Q_S = sums.the_array[1] / (4.0 * M_PI);
    const Real P_S = sums.the_array[2] / (4.0 * M_PI);
    const Real th_out_mean = sums.the_array[3] / area;
    const Real th_in_mean = sums.the_array[4] / area;
    const Real m_H = std::sqrt(area / (16.0 * M_PI)) *
                     (1.0 + sums.the_array[5] / (16.0 * M_PI));
    const Real m_EM = (R_areal > 0.0) ? (m_H + (Q_S * Q_S + P_S * P_S) / (2.0 * R_areal)) : m_H;
    const Real comp_2mR = (R_areal > 0.0) ? (2.0 * m_EM / R_areal) : 0.0;
    const Real alp_mean = sums.the_array[6] / area;
    const Real chi_mean = sums.the_array[7] / area;

    std::fprintf(fp_sph,
                 "%d %.15e %.8e %.15e %.15e %.15e %.15e %.15e %.15e %.15e "
                 "%.15e %.15e %.15e %.15e %.15e %.15e %.15e\n",
                 pm->ncycle, pm->time, r_s, area, R_areal, Q_S, P_S,
                 th_out_mean, (th_out_max > -1.0e50 ? th_out_max : NAN), th_in_mean,
                 m_H, m_EM, comp_2mR, alp_mean, chi_mean, m0_enc[s], qp_enc[s]);
  }
}

void EmvExtremalHistory(HistoryData *pdata, Mesh *pm) {
  pdata->nhist = 1;
  pdata->label[0] = "extremal_diag";
  pdata->hdata[0] = 0.0;

  MeshBlockPack *pmbp = pm->pmb_pack;
  if (pmbp->pz4c == nullptr || pmbp->padm == nullptr || pmbp->pmaxwell == nullptr) {
    return;
  }

  pmbp->pmaxwell->ComputeDiagnostics();
  const auto &mdiag = pmbp->pmaxwell->diag;

  const auto indcs = pm->mb_indcs;
  const auto size = pmbp->pmb->mb_size;
  const int nmb = pmbp->nmb_thispack;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nmkji = nmb * nx3 * nx2 * nx1;
  const int nkji = nx3 * nx2 * nx1;
  const int nji = nx2 * nx1;

  const auto u_adm = pmbp->padm->u_adm;
  const auto u_z4c = pmbp->pz4c->u0;
  const auto u_con = pmbp->pz4c->u_con;
  const auto u_em = pmbp->pmaxwell->u0;
  const Real ex_chi = std::max(pmbp->pz4c->opt.excise_chi, pmbp->pmaxwell->opt.excise_chi);

  const int i_alp = z4c::Z4c::I_Z4C_ALPHA;
  const int i_chi = z4c::Z4c::I_Z4C_CHI;
  const int i_con_h = z4c::Z4c::I_CON_H;
  const int i_con_m = z4c::Z4c::I_CON_M;
  const int i_gxx = adm::ADM::I_ADM_GXX, i_gxy = adm::ADM::I_ADM_GXY, i_gxz = adm::ADM::I_ADM_GXZ;
  const int i_gyy = adm::ADM::I_ADM_GYY, i_gyz = adm::ADM::I_ADM_GYZ, i_gzz = adm::ADM::I_ADM_GZZ;
  const int i_ex = maxwell::Maxwell::I_EM_EX, i_ey = maxwell::Maxwell::I_EM_EY, i_ez = maxwell::Maxwell::I_EM_EZ;
  const int i_bx = maxwell::Maxwell::I_EM_BX, i_by = maxwell::Maxwell::I_EM_BY, i_bz = maxwell::Maxwell::I_EM_BZ;

  array_sum::GlobalSum gsum;
  Real alp_min = 1.0e100, chi_min = 1.0e100;
  Real max_B2 = 0.0, max_H = 0.0;

  Kokkos::parallel_reduce("emv_ext_vol",
  Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
  KOKKOS_LAMBDA(const int &idx, array_sum::GlobalSum &lsum,
                Real &lalp_min, Real &lchi_min, Real &lmax_b2, Real &lmax_h) {
    const int m = idx / nkji;
    int rem = idx - m * nkji;
    const int k = rem / nji + ks;
    rem %= nji;
    const int j = rem / nx1 + js;
    const int i = rem % nx1 + is;

    const Real vol = size.d_view(m).dx1 * size.d_view(m).dx2 * size.d_view(m).dx3;
    const Real alp = u_z4c(m, i_alp, k, j, i);
    const Real chi = u_z4c(m, i_chi, k, j, i);
    lalp_min = Kokkos::fmin(lalp_min, alp);
    lchi_min = Kokkos::fmin(lchi_min, chi);
    if (chi < ex_chi) return;

    const Real H = u_con(m, i_con_h, k, j, i);
    const Real M2 = u_con(m, i_con_m, k, j, i);

    const Real gxx = u_adm(m, i_gxx, k, j, i), gxy = u_adm(m, i_gxy, k, j, i),
               gxz = u_adm(m, i_gxz, k, j, i), gyy = u_adm(m, i_gyy, k, j, i),
               gyz = u_adm(m, i_gyz, k, j, i), gzz = u_adm(m, i_gzz, k, j, i);
    const Real detg = adm::SpatialDet(gxx, gxy, gxz, gyy, gyz, gzz);
    Real dEe = 0.0, dEb = 0.0, b2_phys = 0.0;
    if (detg > 0.0) {
      const Real Ex = u_em(m, i_ex, k, j, i), Ey = u_em(m, i_ey, k, j, i),
                 Ez = u_em(m, i_ez, k, j, i);
      const Real Bx = u_em(m, i_bx, k, j, i), By = u_em(m, i_by, k, j, i),
                 Bz = u_em(m, i_bz, k, j, i);
      const Real E2c = gxx * Ex * Ex + gyy * Ey * Ey + gzz * Ez * Ez +
                       2.0 * (gxy * Ex * Ey + gxz * Ex * Ez + gyz * Ey * Ez);
      const Real B2c = gxx * Bx * Bx + gyy * By * By + gzz * Bz * Bz +
                       2.0 * (gxy * Bx * By + gxz * Bx * Bz + gyz * By * Bz);
      const Real sdetg = Kokkos::sqrt(detg);
      const Real inv_8pisg = 1.0 / (8.0 * M_PI * sdetg);
      dEe = vol * E2c * inv_8pisg;
      dEb = vol * B2c * inv_8pisg;
      b2_phys = B2c / detg;
    }

    array_sum::GlobalSum v;
    v.the_array[0] = vol;
    v.the_array[1] = vol * H * H;
    v.the_array[2] = vol * M2;
    v.the_array[3] = dEe;
    v.the_array[4] = dEb;
    for (int q = 5; q < NREDUCTION_VARIABLES; ++q) { v.the_array[q] = 0.0; }
    lsum += v;
    lmax_b2 = Kokkos::fmax(lmax_b2, b2_phys);
    lmax_h = Kokkos::fmax(lmax_h, Kokkos::fabs(H));
  }, Kokkos::Sum<array_sum::GlobalSum>(gsum), Kokkos::Min<Real>(alp_min),
     Kokkos::Min<Real>(chi_min), Kokkos::Max<Real>(max_B2), Kokkos::Max<Real>(max_H));

#if MPI_PARALLEL_ENABLED
  MPI_Allreduce(MPI_IN_PLACE, gsum.the_array, 5, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
  Real mins[2] = {alp_min, chi_min};
  Real maxs[2] = {max_B2, max_H};
  MPI_Allreduce(MPI_IN_PLACE, mins, 2, MPI_ATHENA_REAL, MPI_MIN, MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE, maxs, 2, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
  alp_min = mins[0]; chi_min = mins[1];
  max_B2 = maxs[0]; max_H = maxs[1];
#endif

  const Real vol_tot = gsum.the_array[0];
  const Real rms_H = (vol_tot > 0.0) ? std::sqrt(gsum.the_array[1] / vol_tot) : 0.0;
  const Real rms_M = (vol_tot > 0.0) ? std::sqrt(std::max(static_cast<Real>(0.0),
                                                           gsum.the_array[2]) / vol_tot) : 0.0;
  const Real E_E = gsum.the_array[3];
  const Real E_B = gsum.the_array[4];
  const Real max_B = std::sqrt(std::max(static_cast<Real>(0.0), max_B2));

  // Particle totals and per-sphere enclosed rest mass & charge
  const int ns = static_cast<int>(g_ext_diag.sphere_radii.size());
  std::vector<Real> m0_enc(ns, 0.0), qp_enc(ns, 0.0);
  long np_active = 0;
  Real M0_active = 0.0, Qp_active = 0.0;
  long np_frozen = 0;

  if (pmbp->ppart != nullptr) {
    particles::Particles *pp = pmbp->ppart;
    np_frozen = pp->emv_nfrozen;
    const int np = pp->nprtcl_thispack;
    const auto pr = pp->prtcl_rdata;
    const auto pi = pp->prtcl_idata;
    const int nrdata = pp->nrdata;

    array_sum::GlobalSum ptot;
    if (np > 0) {
      Kokkos::parallel_reduce("emv_ext_ptot",
      Kokkos::RangePolicy<>(DevExeSpace(), 0, np),
      KOKKOS_LAMBDA(const int &p, array_sum::GlobalSum &ls) {
        if (pi(PGID, p) < 0) return;
        array_sum::GlobalSum v;
        v.the_array[0] = 1.0;
        v.the_array[1] = pr(IPM, p);
        v.the_array[2] = (nrdata > IPQ) ? pr(IPQ, p) : 0.0;
        for (int q = 3; q < NREDUCTION_VARIABLES; ++q) { v.the_array[q] = 0.0; }
        ls += v;
      }, Kokkos::Sum<array_sum::GlobalSum>(ptot));
    }
#if MPI_PARALLEL_ENABLED
    MPI_Allreduce(MPI_IN_PLACE, ptot.the_array, 3, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
#endif
    np_active = static_cast<long>(ptot.the_array[0] + 0.5);
    M0_active = ptot.the_array[1];
    Qp_active = ptot.the_array[2];

    // Enclosed counts in chunks of up to 10 spheres per GlobalSum
    for (int s0 = 0; s0 < ns; s0 += 10) {
      const int nchunk = std::min(10, ns - s0);
      RadChunk10 rads;
      for (int c = 0; c < 10; ++c) {
        rads.r[c] = (c < nchunk) ? g_ext_diag.sphere_radii[s0 + c] : 0.0;
      }
      array_sum::GlobalSum csum;
      if (np > 0) {
        Kokkos::parallel_reduce("emv_ext_penc",
        Kokkos::RangePolicy<>(DevExeSpace(), 0, np),
        KOKKOS_LAMBDA(const int &p, array_sum::GlobalSum &ls) {
          if (pi(PGID, p) < 0) return;
          const Real x = pr(IPX, p), y = pr(IPY, p), z = pr(IPZ, p);
          const Real rp2 = x * x + y * y + z * z;
          const Real mp = pr(IPM, p);
          const Real qp = (nrdata > IPQ) ? pr(IPQ, p) : 0.0;
          array_sum::GlobalSum v;
          for (int q = 0; q < NREDUCTION_VARIABLES; ++q) { v.the_array[q] = 0.0; }
          for (int c = 0; c < nchunk; ++c) {
            if (rp2 < rads.r[c] * rads.r[c]) {
              v.the_array[2 * c + 0] = mp;
              v.the_array[2 * c + 1] = qp;
            }
          }
          ls += v;
        }, Kokkos::Sum<array_sum::GlobalSum>(csum));
      }
#if MPI_PARALLEL_ENABLED
      MPI_Allreduce(MPI_IN_PLACE, csum.the_array, 2 * nchunk, MPI_ATHENA_REAL, MPI_SUM,
                    MPI_COMM_WORLD);
#endif
      for (int c = 0; c < nchunk; ++c) {
        m0_enc[s0 + c] = csum.the_array[2 * c + 0];
        qp_enc[s0 + c] = csum.the_array[2 * c + 1];
      }
    }
  }

  // Apparent horizon summary from FastFlow 0 if configured
  int ah_found = 0;
  Real ah_M_irr = NAN, ah_Q = NAN, ah_M_cr = NAN;
  Real ah_chi_q = NAN, ah_chi_s = NAN, ah_chi_kn = NAN, ah_eps_ext = NAN;
  Real ah_alpha_mean = NAN, ah_alpha_min = NAN;
  if (!pmbp->pz4c->pfastflow.empty()) {
    const auto &ff = pmbp->pz4c->pfastflow[0];
    if (ff->ah_found) {
      ah_found = 1;
      ah_M_irr = ff->ah_M_irr;
      ah_Q = ff->ah_Q;
      ah_M_cr = ff->ah_M_cr;
      ah_chi_q = ff->ah_chi_q;
      ah_chi_s = ff->ah_chi_s;
      ah_chi_kn = ff->ah_chi_kn;
      ah_eps_ext = ff->ah_eps_ext;
      ah_alpha_mean = ff->ah_alpha_mean;
      ah_alpha_min = ff->ah_alpha_min;
    }
  }

  if (global_variable::my_rank == 0 && !g_ext_diag.fname_ext.empty()) {
    const bool new_file = (access(g_ext_diag.fname_ext.c_str(), F_OK) != 0);
    FILE *fp = std::fopen(g_ext_diag.fname_ext.c_str(), "a");
    if (fp != nullptr) {
      if (new_file) {
        std::fprintf(fp,
                     "# 1:cycle 2:time 3:dt 4:nmb_total 5:np_active 6:np_frozen "
                     "7:M0_active 8:Qp_active 9:Q_em 10:E_E 11:E_B 12:max_B "
                     "13:max_divE 14:rms_divE 15:max_divB 16:rms_H 17:rms_M "
                     "18:max_H 19:alpha_min 20:chi_min 21:ah_found 22:ah_M_irr "
                     "23:ah_Q 24:ah_M_cr 25:ah_chi_q 26:ah_chi_s 27:ah_chi_kn "
                     "28:ah_eps_ext 29:ah_alpha_mean 30:ah_alpha_min\n");
      }
      std::fprintf(fp,
                   "%d %.15e %.15e %d %ld %ld %.15e %.15e %.15e %.15e %.15e %.15e "
                   "%.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %d %.15e "
                   "%.15e %.15e %.15e %.15e %.15e %.15e %.15e %.15e\n",
                   pm->ncycle, pm->time, pm->dt, pm->nmb_total, np_active, np_frozen,
                   M0_active, Qp_active, mdiag.Q_tot, E_E, E_B, max_B,
                   mdiag.max_divE, mdiag.rms_divE, mdiag.max_divB, rms_H, rms_M,
                   max_H, alp_min, chi_min, ah_found, ah_M_irr,
                   ah_Q, ah_M_cr, ah_chi_q, ah_chi_s, ah_chi_kn,
                   ah_eps_ext, ah_alpha_mean, ah_alpha_min);
      std::fclose(fp);
    }
  }

  // Spherical surface diagnostics (<basename>.spheres.hst)
  if (!g_ext_diag.sphere_radii.empty() && !g_ext_diag.fname_sph.empty()) {
    if (g_ext_diag.gl_grid == nullptr || g_ext_diag.gl_pack != pmbp) {
      delete g_ext_diag.gl_grid;
      g_ext_diag.gl_grid = new GaussLegendreGrid(pmbp, g_ext_diag.sphere_ntheta, 1.0);
      g_ext_diag.gl_pack = pmbp;
    }
    FILE *fp_sph = nullptr;
    if (global_variable::my_rank == 0) {
      const bool new_sph = (access(g_ext_diag.fname_sph.c_str(), F_OK) != 0);
      fp_sph = std::fopen(g_ext_diag.fname_sph.c_str(), "a");
      if (fp_sph != nullptr && new_sph) {
        std::fprintf(fp_sph,
                     "# 1:cycle 2:time 3:r_s 4:area 5:R_areal 6:Q_S 7:P_S "
                     "8:th_out_mean 9:th_out_max 10:th_in_mean 11:m_H 12:m_EM "
                     "13:comp_2mR 14:alpha_mean 15:chi_mean 16:M0_enc 17:Qp_enc\n");
      }
    }
    switch (indcs.ng) {
      case 2: EvalSphereDiagnostics<2>(pm, *g_ext_diag.gl_grid, g_ext_diag.sphere_radii,
                                       m0_enc, qp_enc, fp_sph); break;
      case 3: EvalSphereDiagnostics<3>(pm, *g_ext_diag.gl_grid, g_ext_diag.sphere_radii,
                                       m0_enc, qp_enc, fp_sph); break;
      case 4: EvalSphereDiagnostics<4>(pm, *g_ext_diag.gl_grid, g_ext_diag.sphere_radii,
                                       m0_enc, qp_enc, fp_sph); break;
      default: break;
    }
    if (fp_sph != nullptr) {
      std::fclose(fp_sph);
    }
  }
}

void EmvExtremalRefinement(MeshBlockPack *pmbp) {
  if (pmbp->pz4c != nullptr && pmbp->pz4c->pamr != nullptr) {
    pmbp->pz4c->pamr->Refine(pmbp);
  }
}

void EmvExtremalFinalize(ParameterInput * /*pin*/, Mesh *pm) {
  delete g_ext_diag.gl_grid;
  g_ext_diag.gl_grid = nullptr;
  g_ext_diag.gl_pack = nullptr;
  if (global_variable::my_rank == 0 && pm != nullptr) {
    std::cout << "EMV_EXTREMAL finalized at time=" << pm->time
              << " cycle=" << pm->ncycle << std::endl;
  }
}

} // namespace

//----------------------------------------------------------------------------------------
//! \fn void ProblemGenerator::EmvExtremal(ParameterInput *pin, const bool restart)
//! \brief Sets initial data and diagnostics for extremal black hole formation in EMV.

void ProblemGenerator::EmvExtremal(ParameterInput *pin, const bool restart) {
  MeshBlockPack *pmbp = pmy_mesh_->pmb_pack;
  if (pmbp->pz4c == nullptr || pmbp->padm == nullptr ||
      pmbp->pmaxwell == nullptr || pmbp->ppart == nullptr) {
    ExtremalFatal("emv_extremal requires <z4c>, <adm>, <maxwell>, and <particles>");
  }

  // Always configure diagnostics & callbacks on both fresh runs and restarts
  const std::string basename = pin->GetString("job", "basename");
  g_ext_diag.fname_ext = basename + ".extremal.hst";
  g_ext_diag.fname_sph = basename + ".spheres.hst";
  g_ext_diag.sphere_ntheta = std::max(8, pin->GetOrAddInteger("problem", "sphere_ntheta", 24));
  const std::string r_list = pin->GetOrAddString(
      "problem", "sphere_radii", "0.75,1.0,1.5,2.0,3.0,5.0,8.0,15.0,25.0");
  g_ext_diag.sphere_radii.clear();
  {
    std::stringstream ss(r_list);
    std::string tok;
    while (std::getline(ss, tok, ',')) {
      const std::string tr = TrimStr(tok);
      if (!tr.empty()) {
        g_ext_diag.sphere_radii.push_back(std::stod(tr));
      }
    }
  }
  g_ext_diag.configured = true;

  user_hist = true;
  user_hist_func = &EmvExtremalHistory;
  user_ref_func = &EmvExtremalRefinement;
  pgen_final_func = &EmvExtremalFinalize;

  if (restart) return;

  particles::Particles *pp = pmbp->ppart;
  if (!pp->nr_particle_file.empty() || !pp->nr_inline.empty()) {
    ExtremalFatal("emv_extremal generates its own particles; omit <particles> particle_file/nparticles");
  }

  const std::string init_mode = pin->GetOrAddString("problem", "init_mode", "single_cloud");
  const std::string lapse_init = pin->GetOrAddString("problem", "lapse_init", "precollapse");
  const bool precollapse = (lapse_init == "precollapse");
  const bool gpg_init = (lapse_init == "gpg");
  if (!precollapse && !gpg_init && lapse_init != "unit") {
    ExtremalFatal("<problem> lapse_init must be 'precollapse', 'unit', or 'gpg'");
  }

  auto indcs = pmy_mesh_->mb_indcs;
  auto size = pmbp->pmb->mb_size;
  const int ng = indcs.ng;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2 * ng, n2 = nx2 + 2 * ng, n3 = nx3 + 2 * ng;
  const int nmb = pmbp->nmb_thispack;

  const Real mesh_min[3] = {
    pmy_mesh_->mesh_size.x1min, pmy_mesh_->mesh_size.x2min, pmy_mesh_->mesh_size.x3min
  };
  const Real mesh_max[3] = {
    pmy_mesh_->mesh_size.x1max, pmy_mesh_->mesh_size.x2max, pmy_mesh_->mesh_size.x3max
  };
  Real max_corner = 0.0;
  for (int d = 0; d < 3; ++d) {
    const Real b = std::max(std::fabs(mesh_min[d]), std::fabs(mesh_max[d]));
    max_corner += b * b;
  }
  const Real r_solver_min = std::max(512.0, 2.0 * std::sqrt(max_corner));

  std::vector<ParticleInitRec> p_recs;

  if (init_mode == "single_cloud" || init_mode == "two_shell_ku") {
    std::vector<RadialComponentSpec> comps;
    std::vector<int> nlats;

    if (init_mode == "single_cloud") {
      RadialComponentSpec c;
      c.is_shell = false;
      c.M0 = pin->GetOrAddReal("problem", "M0", 1.0);
      c.R1 = pin->GetOrAddReal("problem", "R_cloud", 4.0);
      c.q_in = pin->GetOrAddReal("problem", "q_over_m", 0.0);
      if (pin->DoesParameterExist("problem", "q_over_m_outer")) {
        c.variable_qm = true;
        c.q_out = pin->GetReal("problem", "q_over_m_outer");
        c.r_trans = pin->GetOrAddReal("problem", "r_trans", 0.5 * c.R1);
        c.w_trans = std::max(1.0e-4, pin->GetOrAddReal("problem", "w_trans", 0.3 * c.R1));
      } else {
        c.q_out = c.q_in;
      }
      c.p_in = pin->GetOrAddReal("problem", "p_in", 0.0);
      c.vel_rscale = pin->GetOrAddReal("problem", "vel_rscale", c.R1);
      c.u_tang = pin->GetOrAddReal("problem", "u_tang", 0.0);
      c.omega_spin = pin->GetOrAddReal("problem", "omega_spin", 0.0);
      comps.push_back(c);
      nlats.push_back(std::max(4, pin->GetOrAddInteger("problem", "nlat", 36)));
    } else {
      RadialComponentSpec c1;
      c1.is_shell = false;
      c1.M0 = pin->GetOrAddReal("problem", "M1", 0.6);
      c1.R1 = pin->GetOrAddReal("problem", "R1", 2.0);
      c1.q_in = pin->GetOrAddReal("problem", "q_over_m_1", 0.0);
      c1.q_out = c1.q_in;
      c1.p_in = pin->GetOrAddReal("problem", "p_in_1", 0.15);
      c1.vel_rscale = pin->GetOrAddReal("problem", "vel_rscale_1", 0.25 * c1.R1);
      c1.u_tang = pin->GetOrAddReal("problem", "u_tang_1", 0.0);
      comps.push_back(c1);
      nlats.push_back(std::max(4, pin->GetOrAddInteger("problem", "nlat1", 32)));

      RadialComponentSpec c2;
      c2.is_shell = true;
      c2.M0 = pin->GetOrAddReal("problem", "M2", 0.4);
      c2.R_in = pin->GetOrAddReal("problem", "R2_in", 4.0);
      c2.R1 = pin->GetOrAddReal("problem", "R2_out", 8.0);
      c2.q_in = pin->GetOrAddReal("problem", "q_over_m_2", 2.0);
      c2.q_out = c2.q_in;
      c2.p_in = pin->GetOrAddReal("problem", "p_in_2", 0.4);
      c2.vel_rscale = pin->GetOrAddReal("problem", "vel_rscale_2", 1.0);
      c2.uniform_v = pin->GetOrAddBoolean("problem", "shell_uniform_v", true);
      c2.u_tang = pin->GetOrAddReal("problem", "u_tang_2", 0.0);
      comps.push_back(c2);
      nlats.push_back(std::max(4, pin->GetOrAddInteger("problem", "nlat2", 44)));
    }

    Real R_outer = 1.0;
    for (const auto &c : comps) R_outer = std::max(R_outer, c.R1);
    const Real r_scale = std::max(0.1, 0.25 * R_outer);
    const Real r_max = std::max(r_solver_min, pin->GetOrAddReal("problem", "r_solver_max", 512.0));
    const RadialIDTable idt = SolveRadialConstraints(comps, r_scale, r_max, true);

    g_ext_diag.init_m0 = idt.M0_tot;
    g_ext_diag.init_qtot = idt.Q_tot;
    g_ext_diag.init_madm = idt.M_ADM;
    g_ext_diag.init_jadm = idt.J_ADM;

    // Cross-check Majumdar-Papapetrou exact solution when static q/m = +/-1
    if (init_mode == "single_cloud" && !comps[0].variable_qm &&
        std::fabs(std::fabs(comps[0].q_in) - 1.0) < 1.0e-12 &&
        comps[0].p_in == 0.0 && comps[0].u_tang == 0.0 && comps[0].omega_spin == 0.0) {
      // Exact MP U(r) = psi^2 satisfies d^2 U/dr^2 + (2/r) dU/dr = -4*pi*rho0
      std::vector<Real> mp_rhs(idt.nr, 0.0), mp_U(idt.nr, 1.0);
      RadialComponentSpec cp = comps[0];
      Real integ = 0.0, prev = 0.0;
      for (int k = 0; k < idt.nr; ++k) {
        const Real rk = idt.r[k];
        const Real v = 4.0 * M_PI * rk * rk * BallKernelC5(rk, cp.R1);
        if (k > 0) integ += 0.5 * (prev + v) * (rk - idt.r[k - 1]);
        prev = v;
      }
      cp.norm_amp = cp.M0 / integ;
      std::vector<Real> m_enc(idt.nr, 0.0);
      for (int k = 1; k < idt.nr; ++k) {
        const Real dr = idt.r[k] - idt.r[k - 1];
        const Real f0 = 4.0 * M_PI * idt.r[k - 1] * idt.r[k - 1] * cp.Rho0(idt.r[k - 1]);
        const Real f1 = 4.0 * M_PI * idt.r[k] * idt.r[k] * cp.Rho0(idt.r[k]);
        m_enc[k] = m_enc[k - 1] + 0.5 * (f0 + f1) * dr;
      }
      mp_U[idt.nr - 1] = 1.0 + m_enc.back() / idt.r.back();
      for (int k = idt.nr - 2; k >= 1; --k) {
        const Real dr = idt.r[k + 1] - idt.r[k];
        const Real r0 = idt.r[k], r1 = idt.r[k + 1];
        const Real dU0 = -m_enc[k] / (r0 * r0);
        const Real dU1 = -m_enc[k + 1] / (r1 * r1);
        mp_U[k] = mp_U[k + 1] - 0.5 * (dU0 + dU1) * dr;
      }
      mp_U[0] = mp_U[1];
      Real max_mp_err = 0.0;
      for (int k = 0; k < idt.nr; ++k) {
        max_mp_err = std::max(max_mp_err, std::fabs(idt.psi[k] - std::sqrt(mp_U[k])));
      }
      if (global_variable::my_rank == 0) {
        std::cout << "EMV_EXTREMAL Majumdar-Papapetrou exact check: max |psi - sqrt(U)| = "
                  << std::scientific << max_mp_err << std::fixed << std::endl;
      }
    }

    // Upload 1D radial arrays to device
    DualArray1D<Real> d_psi("ext_psi", idt.nr);
    DualArray1D<Real> d_q3("ext_q3", idt.nr);
    DualArray1D<Real> d_aL2("ext_aL2", idt.nr);
    DualArray1D<Real> d_gs("ext_gs", idt.nr);
    for (int k = 0; k < idt.nr; ++k) {
      d_psi.h_view(k) = idt.psi[k];
      d_q3.h_view(k) = idt.q_over_r3[k];
      d_aL2.h_view(k) = idt.aL_over_r2[k];
      d_gs.h_view(k) = idt.g_spin[k];
    }
    d_psi.modify<HostMemSpace>(); d_psi.sync<DevExeSpace>();
    d_q3.modify<HostMemSpace>();  d_q3.sync<DevExeSpace>();
    d_aL2.modify<HostMemSpace>(); d_aL2.sync<DevExeSpace>();
    d_gs.modify<HostMemSpace>();  d_gs.sync<DevExeSpace>();

    const int nr_tab = idt.nr;
    const Real inv_rscale = 1.0 / idt.r_scale;
    const Real inv_dxi = 1.0 / idt.dxi;
    const Real r_tab_max = idt.r_max;
    const Real Q_ext = idt.Q_tot;
    const Real M_ext = idt.M_ADM;
    const Real J_ext = idt.J_ADM;

    auto adm = pmbp->padm->adm;
    auto u0 = pmbp->pmaxwell->u0;
    const int i_ex = maxwell::Maxwell::I_EM_EX;
    const int i_ey = maxwell::Maxwell::I_EM_EY;
    const int i_ez = maxwell::Maxwell::I_EM_EZ;
    const int i_bx = maxwell::Maxwell::I_EM_BX;
    const int i_by = maxwell::Maxwell::I_EM_BY;
    const int i_bz = maxwell::Maxwell::I_EM_BZ;
    const int i_psi = maxwell::Maxwell::I_EM_PSI;
    const int i_phi = maxwell::Maxwell::I_EM_PHI;

    par_for("emv_ext_radial_mesh", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r2 = x * x + y * y + z * z;
      const Real r = Kokkos::sqrt(r2);

      Real psi = 1.0, q3 = 0.0, aL2 = 0.0, gs = 0.0;
      if (r >= r_tab_max) {
        const Real r3 = r2 * r;
        psi = 1.0 + M_ext / (2.0 * r);
        q3 = Q_ext / r3;
        aL2 = 0.0;
        gs = 3.0 * J_ext / (r3 * r2);
      } else {
        const Real xi = Kokkos::asinh(r * inv_rscale);
        const Real t = xi * inv_dxi;
        int i0 = 0;
        Real w[4];
        CubicLagrange4(t, nr_tab, i0, w);
        psi = q3 = aL2 = gs = 0.0;
        for (int s = 0; s < 4; ++s) {
          psi += w[s] * d_psi.d_view(i0 + s);
          q3  += w[s] * d_q3.d_view(i0 + s);
          aL2 += w[s] * d_aL2.d_view(i0 + s);
          gs  += w[s] * d_gs.d_view(i0 + s);
        }
      }

      const Real psi2 = psi * psi;
      const Real psi4 = psi2 * psi2;
      const Real ipsi2 = 1.0 / psi2;
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = precollapse ? ipsi2 : 1.0;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;

      const Real coord[3] = {x, y, z};
      const Real vspin[3] = {-y, x, 0.0};
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          const Real Abar_L = aL2 * (coord[a] * coord[b] - ((a == b) ? (r2 / 3.0) : 0.0));
          const Real Abar_S = gs * (coord[a] * vspin[b] + coord[b] * vspin[a]);
          adm.vK_dd(m, a, b, k, j, i) = ipsi2 * (Abar_L + Abar_S);
        }
      }

      u0(m, i_ex, k, j, i) = q3 * x;
      u0(m, i_ey, k, j, i) = q3 * y;
      u0(m, i_ez, k, j, i) = q3 * z;
      u0(m, i_bx, k, j, i) = 0.0;
      u0(m, i_by, k, j, i) = 0.0;
      u0(m, i_bz, k, j, i) = 0.0;
      u0(m, i_psi, k, j, i) = 0.0;
      u0(m, i_phi, k, j, i) = 0.0;
    });

    for (size_t ic = 0; ic < comps.size(); ++ic) {
      comps[ic].Q_target = idt.comp_Q[ic];
      AppendRadialLatticeParticles(comps[ic], nlats[ic], static_cast<int>(ic),
                                   false, 1.0, mesh_min, mesh_max, p_recs);
    }

  } else if (init_mode == "axisym_table") {
    const std::string tfile = pin->GetString("problem", "table_file");
    const AxisymTableMeta meta = LoadAxisymTable(tfile);
    const int nlat = std::max(4, pin->GetOrAddInteger("problem", "nlat", 36));
    const Real xi_max = std::asinh(meta.r_max / meta.r_scale);
    const Real dxi = xi_max / static_cast<Real>(meta.nr - 1);
    const Real dmu = 1.0 / static_cast<Real>(meta.nmu - 1);

    // Optional spin / radial infall curvature for spherical axisymmetric clouds
    RadialComponentSpec c;
    c.is_shell = false;
    c.M0 = meta.M0;
    c.Q_target = meta.Q_tot;
    c.q_in = meta.q_over_m;
    c.q_out = meta.q_over_m;
    c.R1 = meta.R_cloud;
    c.p_in = meta.p_in;
    c.vel_rscale = meta.r_v;
    c.u_tang = meta.u_tang;
    c.omega_spin = meta.omega_spin;

    const bool use_spheroid = (std::fabs(meta.ellip - 1.0) > 1.0e-8);
    const RadialIDTable rcurv = SolveRadialConstraints(
        {c}, std::max(0.1, 0.25 * meta.R_cloud),
        std::max(r_solver_min, meta.r_max), false);

    g_ext_diag.init_m0 = meta.M0;
    g_ext_diag.init_qtot = meta.Q_tot;
    g_ext_diag.init_madm = meta.M_ADM;
    g_ext_diag.init_jadm = (std::fabs(meta.J_ADM) > 0.0) ? meta.J_ADM : rcurv.J_ADM;

    if (global_variable::my_rank == 0) {
      std::cout << "EMV_EXTREMAL axisym_table: file=" << tfile
                << " mode=" << meta.mode << " M0=" << meta.M0
                << " Q_tot=" << meta.Q_tot << " M_ADM=" << meta.M_ADM
                << " J_ADM=" << g_ext_diag.init_jadm << " ellip=" << meta.ellip
                << " omega_spin=" << meta.omega_spin << std::endl;
    }

    DualArray2D<Real> d_psi2("ax_psi", meta.nr, meta.nmu);
    DualArray2D<Real> d_er2("ax_er", meta.nr, meta.nmu);
    DualArray2D<Real> d_ez2("ax_ez", meta.nr, meta.nmu);
    for (int ir = 0; ir < meta.nr; ++ir) {
      for (int im = 0; im < meta.nmu; ++im) {
        const size_t idx = static_cast<size_t>(ir) * static_cast<size_t>(meta.nmu) + im;
        d_psi2.h_view(ir, im) = meta.psi[idx];
        d_er2.h_view(ir, im) = meta.Er_tilde[idx];
        d_ez2.h_view(ir, im) = meta.Ez_tilde[idx];
      }
    }
    d_psi2.modify<HostMemSpace>(); d_psi2.sync<DevExeSpace>();
    d_er2.modify<HostMemSpace>();  d_er2.sync<DevExeSpace>();
    d_ez2.modify<HostMemSpace>();  d_ez2.sync<DevExeSpace>();

    DualArray1D<Real> d_aL2("ax_aL2", rcurv.nr);
    DualArray1D<Real> d_gs("ax_gs", rcurv.nr);
    for (int k = 0; k < rcurv.nr; ++k) {
      d_aL2.h_view(k) = use_spheroid ? 0.0 : rcurv.aL_over_r2[k];
      d_gs.h_view(k) = use_spheroid ? 0.0 : rcurv.g_spin[k];
    }
    d_aL2.modify<HostMemSpace>(); d_aL2.sync<DevExeSpace>();
    d_gs.modify<HostMemSpace>();  d_gs.sync<DevExeSpace>();

    const int nr_ax = meta.nr, nmu_ax = meta.nmu;
    const Real inv_rs_ax = 1.0 / meta.r_scale;
    const Real inv_dxi_ax = 1.0 / dxi;
    const Real inv_dmu_ax = 1.0 / dmu;
    const Real rmax_ax = meta.r_max;
    const Real Madm_ax = meta.M_ADM, Qtot_ax = meta.Q_tot;

    const int nr_c = rcurv.nr;
    const Real inv_rs_c = 1.0 / rcurv.r_scale;
    const Real inv_dxi_c = 1.0 / rcurv.dxi;
    const Real rmax_c = rcurv.r_max;
    const Real J_ext = use_spheroid ? 0.0 : rcurv.J_ADM;

    auto adm = pmbp->padm->adm;
    auto u0 = pmbp->pmaxwell->u0;
    const int i_ex = maxwell::Maxwell::I_EM_EX;
    const int i_ey = maxwell::Maxwell::I_EM_EY;
    const int i_ez = maxwell::Maxwell::I_EM_EZ;
    const int i_bx = maxwell::Maxwell::I_EM_BX;
    const int i_by = maxwell::Maxwell::I_EM_BY;
    const int i_bz = maxwell::Maxwell::I_EM_BZ;
    const int i_psi = maxwell::Maxwell::I_EM_PSI;
    const int i_phi = maxwell::Maxwell::I_EM_PHI;

    par_for("emv_ext_axisym_mesh", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      const Real x = CellCenterX(i - is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
      const Real y = CellCenterX(j - js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
      const Real z = CellCenterX(k - ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
      const Real r2 = x * x + y * y + z * z;
      const Real r = Kokkos::sqrt(r2);

      Real psi = 1.0, Er = 0.0, Ez = 0.0;
      if (r >= rmax_ax) {
        const Real r3 = r2 * r;
        psi = 1.0 + Madm_ax / (2.0 * r);
        Er = Qtot_ax / r3;
        Ez = Er;
      } else {
        const Real xi = Kokkos::asinh(r * inv_rs_ax);
        const Real tr = xi * inv_dxi_ax;
        const Real mu = (r > 0.0) ? (Kokkos::fabs(z) / r) : 0.0;
        const Real tm = mu * inv_dmu_ax;
        int ir0 = 0, im0 = 0;
        Real wr[4], wm[4];
        CubicLagrange4(tr, nr_ax, ir0, wr);
        CubicLagrange4(tm, nmu_ax, im0, wm);
        psi = Er = Ez = 0.0;
        for (int a = 0; a < 4; ++a) {
          for (int b = 0; b < 4; ++b) {
            const Real w = wr[a] * wm[b];
            psi += w * d_psi2.d_view(ir0 + a, im0 + b);
            Er  += w * d_er2.d_view(ir0 + a, im0 + b);
            Ez  += w * d_ez2.d_view(ir0 + a, im0 + b);
          }
        }
      }

      Real aL2 = 0.0, gs = 0.0;
      if (!use_spheroid) {
        if (r >= rmax_c) {
          gs = 3.0 * J_ext / (r2 * r2 * r);
        } else {
          const Real xi_c = Kokkos::asinh(r * inv_rs_c);
          int ic0 = 0;
          Real wc[4];
          CubicLagrange4(xi_c * inv_dxi_c, nr_c, ic0, wc);
          for (int s = 0; s < 4; ++s) {
            aL2 += wc[s] * d_aL2.d_view(ic0 + s);
            gs  += wc[s] * d_gs.d_view(ic0 + s);
          }
        }
      }

      const Real psi2 = psi * psi;
      const Real psi4 = psi2 * psi2;
      const Real ipsi2 = 1.0 / psi2;
      adm.psi4(m, k, j, i) = psi4;
      adm.alpha(m, k, j, i) = precollapse ? ipsi2 : 1.0;
      adm.beta_u(m, 0, k, j, i) = 0.0;
      adm.beta_u(m, 1, k, j, i) = 0.0;
      adm.beta_u(m, 2, k, j, i) = 0.0;

      const Real coord[3] = {x, y, z};
      const Real vspin[3] = {-y, x, 0.0};
      for (int a = 0; a < 3; ++a) {
        for (int b = a; b < 3; ++b) {
          adm.g_dd(m, a, b, k, j, i) = (a == b) ? psi4 : 0.0;
          const Real Abar_L = aL2 * (coord[a] * coord[b] - ((a == b) ? (r2 / 3.0) : 0.0));
          const Real Abar_S = gs * (coord[a] * vspin[b] + coord[b] * vspin[a]);
          adm.vK_dd(m, a, b, k, j, i) = ipsi2 * (Abar_L + Abar_S);
        }
      }

      u0(m, i_ex, k, j, i) = Er * x;
      u0(m, i_ey, k, j, i) = Er * y;
      u0(m, i_ez, k, j, i) = Ez * z;
      u0(m, i_bx, k, j, i) = 0.0;
      u0(m, i_by, k, j, i) = 0.0;
      u0(m, i_bz, k, j, i) = 0.0;
      u0(m, i_psi, k, j, i) = 0.0;
      u0(m, i_phi, k, j, i) = 0.0;
    });

    AppendRadialLatticeParticles(c, nlat, 0, use_spheroid, meta.ellip,
                                 mesh_min, mesh_max, p_recs);
  } else {
    ExtremalFatal("<problem> init_mode = '" + init_mode + "' not recognized");
  }

  switch (ng) {
    case 2: pmbp->pz4c->ADMToZ4c<2>(pmbp, pin); break;
    case 3: pmbp->pz4c->ADMToZ4c<3>(pmbp, pin); break;
    case 4: pmbp->pz4c->ADMToZ4c<4>(pmbp, pin); break;
    default: ExtremalFatal("Unsupported nghost in emv_extremal");
  }
  pmbp->pz4c->Z4cToADM(pmbp);

  // Enforce requested initial lapse explicitly after ADMToZ4c
  {
    auto adm = pmbp->padm->adm;
    auto z4c_v = pmbp->pz4c->z4c;
    const Real gpg_floor = gpg_init ? pin->GetOrAddReal("problem", "gpg_alpha_floor", 0.5) : 0.0;
    par_for("emv_ext_lapse", DevExeSpace(), 0, nmb - 1, 0, n3 - 1, 0, n2 - 1, 0, n1 - 1,
    KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
      Real alp = 1.0;
      if (precollapse) {
        alp = 1.0 / Kokkos::sqrt(adm.psi4(m, k, j, i));
      } else if (gpg_init) {
        // Extremal-safe GPG initial lapse: smooth bounded lapse >= gpg_floor (no throat freeze-out)
        const Real inv_psi2 = 1.0 / Kokkos::sqrt(adm.psi4(m, k, j, i));
        alp = gpg_floor + (1.0 - gpg_floor) * inv_psi2;
      }
      adm.alpha(m, k, j, i) = alp;
      z4c_v.alpha(m, k, j, i) = alp;
    });
  }

  FillDecFacesFromCellAvg(pmbp->pmaxwell, pmbp);
  pmbp->pmaxwell->ZeroCurrent();
  UploadParticlesRank0Safe(pmbp, p_recs);

  if (global_variable::my_rank == 0) {
    std::cout << "EMV_EXTREMAL initialized mode=" << init_mode
              << " np_rank0=" << p_recs.size()
              << " lapse_init=" << lapse_init << std::endl;
  }
}
