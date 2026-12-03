// Independent adversarial C++ standalone unit audit for variational-nrpic solver headers.
// Tests directly against athenak/src/particles/{nrpic_kernels.hpp, nrpic_tetrad.hpp,
// nrpic_boltzmann_ap.hpp, nrpic_collide.hpp} under -DNRPIC_STANDALONE.
//
// Compile & run on Slurm highmem:
//   g++ -O3 -std=c++17 -DNRPIC_STANDALONE -I athenak/src \
//       tests/audit_suite/audit_cpp_units.cpp -o tests/audit_suite/_audit_cpp_units -lm

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>

#include "particles/nrpic_kernels.hpp"
#include "particles/nrpic_collide.hpp"
#include "particles/nrpic_boltzmann_ap.hpp"

// Minimal standalone stubs for EmPoint / EmvMpNone / EmvMpBackground to compile nrpic_tetrad.hpp
namespace nrpic {
struct EmPoint { Real E[3]; Real B[3]; };
struct EmvMpNone { static constexpr bool active = false; };
struct EmvMpBackground { bool active = false; Real sign_override = 0.0; };
KOKKOS_INLINE_FUNCTION
void EmvApplyMpCorrection(const EmvMpBackground &, const AdmPoint &, const Real[3],
                          const Real[3], const Real, const Real, Real[3]) {}
} // namespace nrpic

#include "particles/nrpic_tetrad.hpp"

using namespace nrpic;

namespace {

int g_failures = 0;

void Check(bool cond, const char *name, double val, double tol) {
  std::printf("  [%s] %-48s val=%.3e (tol=%.3e)\n",
              cond ? "PASS" : "FAIL", name, val, tol);
  if (!cond) ++g_failures;
}

// 1. ITD B-spline adjoint reciprocity R = P^T (TSC p=2 and PCS p=3) + WindowC4
void TestItdAndWindowC4() {
  std::printf("\n[1] Variational B-spline ITD (R = P^T) & WindowC4 Audit\n");
  std::mt19937_64 rng(20261202ULL);
  std::uniform_real_distribution<double> u01(0.0, 1.0);
  std::normal_distribution<double> gauss(0.0, 1.0);

  const int N = 12;
  const double dx = 0.25;
  const int np = 80;
  std::vector<double> grid_v(N * N * N);
  for (double &x : grid_v) x = gauss(rng);

  std::vector<double> part_u(np);
  std::vector<double> pos(3 * np);
  for (int p = 0; p < np; ++p) {
    part_u[p] = gauss(rng);
    for (int d = 0; d < 3; ++d) pos[3 * p + d] = u01(rng) * N * dx;
  }

  for (int mode = 0; mode < 2; ++mode) {
    const int nb = (mode == 0) ? 3 : 4;
    std::vector<double> Ru(N * N * N, 0.0);
    std::vector<double> Pv(np, 0.0);
    double max_pou = 0.0, max_dsum = 0.0, max_wdiff = 0.0;

    for (int p = 0; p < np; ++p) {
      double w[3][4] = {}, dw[3][4] = {}, cw[3][4] = {};
      int idx[3][4] = {};
      for (int d = 0; d < 3; ++d) {
        const double xi = pos[3 * p + d] / dx - 0.5;
        if (nb == 3) {
          const int i0 = static_cast<int>(std::floor(xi + 0.5));
          const double s = xi - static_cast<double>(i0);
          QuadraticBSplineWeights(s, w[d], dw[d]);
          // Compare directly against CloudWeights formula (nrpic_cloud.hpp L39-44)
          cw[d][0] = 0.5 * (0.5 - s) * (0.5 - s);
          cw[d][1] = 0.75 - s * s;
          cw[d][2] = 0.5 * (0.5 + s) * (0.5 + s);
          for (int a = 0; a < 3; ++a) {
            idx[d][a] = ((i0 + a - 1) % N + N) % N;
            max_wdiff = std::fmax(max_wdiff, std::fabs(w[d][a] - cw[d][a]));
          }
          max_pou = std::fmax(max_pou, std::fabs(w[d][0] + w[d][1] + w[d][2] - 1.0));
          max_dsum = std::fmax(max_dsum, std::fabs(dw[d][0] + dw[d][1] + dw[d][2]));
        } else {
          const int i0 = static_cast<int>(std::floor(xi));
          const double s = xi - static_cast<double>(i0);
          BSplineWeights(s, w[d], dw[d]);
          const double om = 1.0 - s;
          cw[d][0] = om * om * om / 6.0;
          cw[d][1] = (3.0 * s * s * s - 6.0 * s * s + 4.0) / 6.0;
          cw[d][2] = (-3.0 * s * s * s + 3.0 * s * s + 3.0 * s + 1.0) / 6.0;
          cw[d][3] = s * s * s / 6.0;
          for (int a = 0; a < 4; ++a) {
            idx[d][a] = ((i0 + a - 1) % N + N) % N;
            max_wdiff = std::fmax(max_wdiff, std::fabs(w[d][a] - cw[d][a]));
          }
          max_pou = std::fmax(max_pou, std::fabs(w[d][0] + w[d][1] + w[d][2] + w[d][3] - 1.0));
          max_dsum = std::fmax(max_dsum, std::fabs(dw[d][0] + dw[d][1] + dw[d][2] + dw[d][3]));
        }
      }

      for (int a = 0; a < nb; ++a) {
        for (int b = 0; b < nb; ++b) {
          for (int c = 0; c < nb; ++c) {
            const double wt_g = w[0][a] * w[1][b] * w[2][c];
            const double wt_s = cw[0][a] * cw[1][b] * cw[2][c];
            const int cell = (idx[2][c] * N + idx[1][b]) * N + idx[0][a];
            Pv[p] += wt_g * grid_v[cell];
            Ru[cell] += wt_s * part_u[p];
          }
        }
      }
    }

    double lhs = 0.0, rhs = 0.0;
    for (int i = 0; i < N * N * N; ++i) lhs += Ru[i] * grid_v[i];
    for (int p = 0; p < np; ++p) rhs += part_u[p] * Pv[p];
    const double rel = std::fabs(lhs - rhs) / std::fmax(std::fabs(lhs), 1.0);
    Check(rel < 1e-14, mode == 0 ? "ITD TSC (p=2) <R u, v> == <u, P v>" : "ITD PCS (p=3) <R u, v> == <u, P v>", rel, 1e-14);
    Check(max_wdiff < 1e-15, mode == 0 ? "ITD TSC gather==CloudWeights" : "ITD PCS gather==CloudWeights", max_wdiff, 1e-15);
    Check(max_pou < 1e-15 && max_dsum < 1e-14, mode == 0 ? "ITD TSC PoU & sum(dw)==0" : "ITD PCS PoU & sum(dw)==0", std::fmax(max_pou, max_dsum), 1e-14);
  }

  // WindowC4 derivative check against 4th-order FD (optimal h for each derivative order)
  double max_d1_err = 0.0, max_d2_from_d1_err = 0.0, max_d2_from_c_err = 0.0;
  const double rin = 0.5, rout = 2.0, h1 = 1e-3, hd = 1e-4, h2 = 2e-3;
  for (int k = 1; k < 20; ++k) {
    const double s = rin + (rout - rin) * (static_cast<double>(k) / 20.0);
    double c0, d1, d2, cp, cm, cp2, cm2, d1p, d1m, d1p2, d1m2, dummy;
    WindowC4(s, rin, rout, c0, d1, d2);
    WindowC4(s + h1, rin, rout, cp, dummy, dummy);
    WindowC4(s - h1, rin, rout, cm, dummy, dummy);
    WindowC4(s + 2*h1, rin, rout, cp2, dummy, dummy);
    WindowC4(s - 2*h1, rin, rout, cm2, dummy, dummy);
    const double fd1 = (cm2 - 8*cm + 8*cp - cp2) / (12*h1);
    max_d1_err = std::fmax(max_d1_err, std::fabs(d1 - fd1));

    WindowC4(s + hd, rin, rout, dummy, d1p, dummy);
    WindowC4(s - hd, rin, rout, dummy, d1m, dummy);
    WindowC4(s + 2*hd, rin, rout, dummy, d1p2, dummy);
    WindowC4(s - 2*hd, rin, rout, dummy, d1m2, dummy);
    const double fd2_via_d1 = (d1m2 - 8*d1m + 8*d1p - d1p2) / (12*hd);
    max_d2_from_d1_err = std::fmax(max_d2_from_d1_err, std::fabs(d2 - fd2_via_d1));

    double cp_b, cm_b, cp2_b, cm2_b, dA, dB;
    WindowC4(s + h2, rin, rout, cp_b, dA, dB);
    WindowC4(s - h2, rin, rout, cm_b, dA, dB);
    WindowC4(s + 2*h2, rin, rout, cp2_b, dA, dB);
    WindowC4(s - 2*h2, rin, rout, cm2_b, dA, dB);
    const double fd2_c = (-cm2_b + 16*cm_b - 30*c0 + 16*cp_b - cp2_b) / (12*h2*h2);
    max_d2_from_c_err = std::fmax(max_d2_from_c_err, std::fabs(d2 - fd2_c));
  }
  Check(max_d1_err < 1e-10, "WindowC4 analytic d1 vs FD4(chi)", max_d1_err, 1e-10);
  Check(max_d2_from_d1_err < 1e-10, "WindowC4 analytic d2 vs FD4(d1)", max_d2_from_d1_err, 1e-10);
  Check(max_d2_from_c_err < 1e-7, "WindowC4 analytic d2 vs FD4(chi, h=2e-3)", max_d2_from_c_err, 1e-7);
}

// 2. Quadratic time weights for Picard-GLRK
void TestQuadraticTime() {
  std::printf("\n[2] Quadratic Time Interpolation Weights Audit\n");
  double max_val_err = 0.0, max_der_err = 0.0;
  for (double r : {0.5, 1.0, 1.37, 2.13}) {
    const double dt = 0.3, dtp = dt / r;
    auto poly = [](double t) { return 1.7 - 2.3 * t + 0.91 * t * t; };
    auto dpoly = [](double t) { return -2.3 + 1.82 * t; };
    const double fm1 = poly(-dtp), f0 = poly(0.0), f1 = poly(dt);
    for (double tau : {0.0, 0.2113248654051871, 0.5, 0.7886751345948129, 1.0}) {
      double wm1, w0, w1, dm1, d0, d1;
      QuadraticTimeWeights(tau, r, wm1, w0, w1);
      QuadraticTimeDerivWeights(tau, r, dm1, d0, d1);
      const double t = tau * dt;
      max_val_err = std::fmax(max_val_err, std::fabs(wm1*fm1 + w0*f0 + w1*f1 - poly(t)));
      max_der_err = std::fmax(max_der_err, std::fabs((dm1*fm1 + d0*f0 + d1*f1)/dt - dpoly(t)));
    }
  }
  Check(max_val_err < 1e-14, "QuadraticTimeWeights exact on P2", max_val_err, 1e-14);
  Check(max_der_err < 1e-14, "QuadraticTimeDerivWeights exact on P2", max_der_err, 1e-14);
}

// 3. Orthonormal 4D tetrad & deep-throat extremal Majumdar-Papapetrou balance
struct AnalyticMPMetric {
  double M = 1.0;
  bool IsStatic() const { return true; }
  void EvalAt(const Real, const Real x[3], AdmPoint &ap) const {
    const double r = std::sqrt(x[0]*x[0] + x[1]*x[1] + x[2]*x[2]);
    const double U = 1.0 + M / r;
    ap.alp = 1.0 / U;
    const double dU_dr = -M / (r * r);
    const double dalp_dr = -dU_dr / (U * U);
    const double dg_dr = 2.0 * U * dU_dr;
    for (int i = 0; i < 3; ++i) {
      ap.beta[i] = 0.0;
      const double ni = x[i] / r;
      ap.dalp[i] = dalp_dr * ni;
      for (int j = 0; j < 3; ++j) {
        ap.g[i][j] = (i == j) ? (U * U) : 0.0;
        ap.dbeta[i][j] = 0.0;
        for (int k = 0; k < 3; ++k) {
          ap.dg[i][j][k] = (j == k) ? (dg_dr * ni) : 0.0;
        }
      }
    }
  }
  void EvalDtGamma(const Real, const Real[3], const Real, Real dtg[3][3]) const {
    for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) dtg[i][j] = 0.0;
  }
};

struct AnalyticMPField {
  double M = 1.0;
  bool active = true;
  void EvalAt(const Real, const Real x[3], EmPoint &ep) const {
    // In isotropic MP: alpha = 1/U, gamma_ij = U^2 delta_ij, sqrt(gamma) = U^3.
    // Electrostatic potential Phi = 1/U => E_i = d_i(1/U) = d_i alpha (wait: force = q alpha E^i = q d^i alpha).
    // Wait: for balance -grad_i alpha + qm * alpha * E_i = 0 => E_i = (d_i alpha)/alpha = -d_i U / U = M x_i / (U r^3).
    // Contravariant E^i = gamma^{ij} E_j = M x_i / (U^3 r^3), so densitized calE^i = sqrt(gamma) E^i = M x_i / r^3!
    const double r = std::sqrt(x[0]*x[0] + x[1]*x[1] + x[2]*x[2]);
    const double r3 = r * r * r;
    for (int i = 0; i < 3; ++i) {
      ep.E[i] = M * x[i] / r3;
      ep.B[i] = 0.0;
    }
  }
};

void TestTetradAndMP() {
  std::printf("\n[3] 4D Orthonormal Tetrad & Deep-Throat Extremal MP Audit\n");
  // Non-diagonal shifted curved metric
  AdmPoint ap{};
  ap.alp = 0.43;
  ap.beta[0] = 0.35; ap.beta[1] = -0.22; ap.beta[2] = 0.18;
  ap.g[0][0] = 2.4; ap.g[0][1] = 0.3; ap.g[0][2] = -0.2;
  ap.g[1][0] = 0.3; ap.g[1][1] = 1.9; ap.g[1][2] = 0.25;
  ap.g[2][0] = -0.2; ap.g[2][1] = 0.25; ap.g[2][2] = 3.1;

  // Build 4D metric g_{mu nu}
  double g4[4][4] = {};
  double b2 = 0.0;
  for (int i = 0; i < 3; ++i)
    for (int j = 0; j < 3; ++j)
      b2 += ap.g[i][j] * ap.beta[i] * ap.beta[j];
  g4[0][0] = -ap.alp * ap.alp + b2;
  for (int i = 0; i < 3; ++i) {
    double bi = 0.0;
    for (int j = 0; j < 3; ++j) bi += ap.g[i][j] * ap.beta[j];
    g4[0][i + 1] = g4[i + 1][0] = bi;
    for (int j = 0; j < 3; ++j) g4[i + 1][j + 1] = ap.g[i][j];
  }

  for (int tk : {kTriadSymmetric, kTriadCholesky}) {
    double e[4][4], ecov[4][4];
    Triad tr;
    ComputeAdmTetrad4D(ap, tk, e, ecov, tr);
    double max_ortho = 0.0;
    for (int a = 0; a < 4; ++a) {
      for (int b = 0; b < 4; ++b) {
        double s = 0.0;
        for (int mu = 0; mu < 4; ++mu)
          for (int nu = 0; nu < 4; ++nu)
            s += g4[mu][nu] * e[a][mu] * e[b][nu];
        const double eta = (a == b) ? ((a == 0) ? -1.0 : 1.0) : 0.0;
        max_ortho = std::fmax(max_ortho, std::fabs(s - eta));
      }
    }
    Check(max_ortho < 1e-14, tk == kTriadSymmetric ? "Tetrad4D symmetric g(e_a,e_b)==eta_ab" : "Tetrad4D Cholesky g(e_a,e_b)==eta_ab", max_ortho, 1e-14);
  }

  // Deep throat MP static balance at r = 0.01 (U = 101, gamma_rr = 10201!)
  AnalyticMPMetric mpmet;
  AnalyticMPField mpfld;
  EmvMpNone mpnone;
  double x[3] = {0.006, 0.007, 0.003872983346207417};  // r = 0.01 -> U = 101
  double u[3] = {0.0, 0.0, 0.0};
  double dtau = 0.0;
  const double x0[3] = {x[0], x[1], x[2]};
  for (int step = 0; step < 50; ++step) {
    PushGL4TetradEmv(mpmet, mpfld, mpnone, kTriadSymmetric, 0.1, 1e-14, 40, 1, x, u, 1.0, 1.0, dtau);
  }
  const double drift = std::sqrt((x[0]-x0[0])*(x[0]-x0[0]) + (x[1]-x0[1])*(x[1]-x0[1]) + (x[2]-x0[2])*(x[2]-x0[2]));
  Check(drift < 1e-14, "Deep-throat MP (U=101, 50 GL4 steps) drift", drift, 1e-14);
}

// 4. AP Max-Entropy Juttner Anderson-Witting & ParticleCellApAwStepT
void TestApMaxEntropyBoltzmann() {
  std::printf("\n[4] AP Max-Entropy Juttner Boltzmann & ParticleCellApAw Audit\n");
  const int n1d = 7;
  const double pmax = 3.5;
  const double dp = 2.0 * pmax / (n1d - 1);
  const int nv = n1d * n1d * n1d;
  std::vector<double> px(nv), py(nv), pz(nv), d3p(nv), fin(nv), fout(nv), fcur(nv);
  int idx = 0;
  for (int k = 0; k < n1d; ++k) {
    for (int j = 0; j < n1d; ++j) {
      for (int i = 0; i < n1d; ++i) {
        px[idx] = -pmax + i * dp;
        py[idx] = -pmax + j * dp;
        pz[idx] = -pmax + k * dp;
        d3p[idx] = dp * dp * dp;
        // Shift slightly off origin so null eps=0 avoids p=0 singularity
        if (std::fabs(px[idx]) < 1e-12 && std::fabs(py[idx]) < 1e-12 && std::fabs(pz[idx]) < 1e-12) {
          px[idx] = 0.15 * dp;
        }
        ++idx;
      }
    }
  }

  for (int eps_i = 0; eps_i <= 1; ++eps_i) {
    const double eps = static_cast<double>(eps_i);
    for (int k = 0; k < nv; ++k) {
      const double e1 = std::sqrt(eps + (px[k]-0.8)*(px[k]-0.8) + py[k]*py[k] + pz[k]*pz[k]);
      const double e2 = std::sqrt(eps + (px[k]+0.5)*(px[k]+0.5) + (py[k]-0.4)*(py[k]-0.4) + pz[k]*pz[k]);
      fin[k] = 0.6 * std::exp(-1.3 * e1) + 0.4 * std::exp(-1.1 * e2);
    }

    double worst_cons = 0.0, worst_minf = 1e9, min_dS_minus_dkl = 1e9;
    bool all_conv = true;
    for (double ratio : {1e-4, 1e-2, 1.0, 1e2, 1e6}) {
      const double dt = 1.0, tau_R = 1.0 / ratio, alp = 0.73;
      auto res = boltzmann::MaxEntropyAwStepT(
          nv, dt, tau_R, alp, (eps_i == 1), 6, 1e-15,
          [&](int k, Real p[3], Real &Ek, Real &w) {
            p[0] = px[k]; p[1] = py[k]; p[2] = pz[k];
            Ek = std::sqrt(eps + p[0]*p[0] + p[1]*p[1] + p[2]*p[2]);
            w = d3p[k];
          },
          [&](int k) { return fin[k]; },
          [&](int k, Real v) { fout[k] = v; },
          [&](int k) { return fcur[k]; },
          [&](int k, Real v) { fcur[k] = v; });
      const double c_err = std::fmax(res.rel_dE, std::fmax(res.rel_dP, (eps_i == 1) ? res.rel_dN : 0.0));
      worst_cons = std::fmax(worst_cons, c_err);
      worst_minf = std::fmin(worst_minf, res.min_f_out);
      min_dS_minus_dkl = std::fmin(min_dS_minus_dkl, res.dS_entropy - res.d_kl);
      all_conv = all_conv && res.converged && (res.dS_entropy >= -1e-14);
    }
    Check(all_conv && worst_cons < 1e-14, eps_i ? "MaxEntropyAW massive 4-mom & N cons" : "MaxEntropyAW null 4-mom cons", worst_cons, 1e-14);
    Check(worst_minf > 0.0, eps_i ? "MaxEntropyAW massive strict positivity" : "MaxEntropyAW null strict positivity", worst_minf, 0.0);
    Check(min_dS_minus_dkl >= -1e-13, eps_i ? "MaxEntropyAW massive dS >= D_KL >= 0" : "MaxEntropyAW null dS >= D_KL >= 0", min_dS_minus_dkl, -1e-13);
  }

  // ParticleCellApAwStepT: conservation, H-theorem, AND MPI tag-order invariance!
  const int nc = 64;
  std::vector<double> m_arr(nc, 0.01);
  std::vector<std::uint64_t> tags(nc);
  std::vector<double> q0(3 * nc), q_fwd(3 * nc), q_rev(3 * nc);
  std::mt19937_64 rng(999111ULL);
  std::normal_distribution<double> nd(0.0, 1.0);
  for (int k = 0; k < nc; ++k) {
    tags[k] = 1000ULL + static_cast<std::uint64_t>(k * 7);
    // Strongly anisotropic relativistic cell
    q0[3*k + 0] = 1.4 * nd(rng) + 0.5;
    q0[3*k + 1] = 0.25 * nd(rng);
    q0[3*k + 2] = 0.25 * nd(rng);
  }
  q_fwd = q0;
  for (int k = 0; k < nc; ++k) {
    for (int d = 0; d < 3; ++d) q_rev[3*k + d] = q0[3*(nc - 1 - k) + d];
  }

  auto st_fwd = boltzmann::ParticleCellApAwStepT(
      nc, 0.82, 0.5, 1.0, 200.0, kCollSigmaConstant, 1.0, 2.0/3.0,
      12345ULL, 77ULL, 5ULL,
      [&](int k) { return m_arr[k]; },
      [&](int k) { return tags[k]; },
      [&](int k, Real v[3]) { v[0]=q_fwd[3*k]; v[1]=q_fwd[3*k+1]; v[2]=q_fwd[3*k+2]; },
      [&](int k, const Real v[3]) { q_fwd[3*k]=v[0]; q_fwd[3*k+1]=v[1]; q_fwd[3*k+2]=v[2]; });

  auto st_rev = boltzmann::ParticleCellApAwStepT(
      nc, 0.82, 0.5, 1.0, 200.0, kCollSigmaConstant, 1.0, 2.0/3.0,
      12345ULL, 77ULL, 5ULL,
      [&](int k) { return m_arr[nc - 1 - k]; },
      [&](int k) { return tags[nc - 1 - k]; },
      [&](int k, Real v[3]) { v[0]=q_rev[3*k]; v[1]=q_rev[3*k+1]; v[2]=q_rev[3*k+2]; },
      [&](int k, const Real v[3]) { q_rev[3*k]=v[0]; q_rev[3*k+1]=v[1]; q_rev[3*k+2]=v[2]; });

  double max_order_diff = 0.0;
  for (int k = 0; k < nc; ++k) {
    for (int d = 0; d < 3; ++d) {
      max_order_diff = std::fmax(max_order_diff, std::fabs(q_fwd[3*k + d] - q_rev[3*(nc - 1 - k) + d]));
    }
  }
  Check(st_fwd.projected && st_fwd.rel_dE < 1e-14 && st_fwd.rel_dP < 1e-14,
        "ParticleCellApAw 4-mom cons (sigma=200)", std::fmax(st_fwd.rel_dE, st_fwd.rel_dP), 1e-14);
  Check(st_fwd.dS_cell > 0.0, "ParticleCellApAw anisotropic dS_cell > 0", st_fwd.dS_cell, 0.0);
  Check(max_order_diff < 1e-13, "ParticleCellApAw particle-order invariance", max_order_diff, 1e-13);
}

} // namespace

int main() {
  TestItdAndWindowC4();
  TestQuadraticTime();
  TestTetradAndMP();
  TestApMaxEntropyBoltzmann();
  std::printf("\n=== STANDALONE C++ AUDIT SUMMARY: %d failures ===\n", g_failures);
  return (g_failures == 0) ? 0 : 1;
}
