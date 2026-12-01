#!/usr/bin/env python3
"""Linear reference for the tensor sector of stochastic inflation (kb/tensor_sota, analysis L1).

Solves, on a quadratic-potential background with the quadratic set-up of arXiv:2512.14649
(eps1 = 0.01 and H0 = 1e-5 M_Pl at the start; PRD_v2.tex L410-414), from a Bunch-Davies start:
  - the tensor mode equation of arXiv:2401.08530 (Stochastic_Inflation.tex L752),
        h'' + (3 - eps1) h' + (k/aH)^2 h = 0       (' = d/dN),
    per polarisation with e^s_ij e^s_ij = 2, so that P_T = 2 k^3 |h_s|^2 / pi^2;
  - the Mukhanov-Sasaki equation of the comoving curvature R,
        R'' + (3 - eps1 + d ln eps1/dN) R' + (k/aH)^2 R = 0,   P_R = k^3 |R|^2 / (2 pi^2);
and evaluates the tensor source S_h (Stochastic_Inflation.tex L775) and the scalar source S_R
(L575) with the window of arXiv:2512.14649 (W = (1 + tanh[s ln(sigma aH / k)])/2, s = 5,
sigma = 1). Reduced Planck mass M = 1. Writes results.json, modes.csv and two figures.

Compared with (locators in SOTA_TENSOR.md): P_T = 2 H^2/(pi^2 M^2) at k = aH (2201.10333 L1279);
Stewart-Lyth next order (gr-qc/9302019 main.tex L427-437); r = 16 eps (2006.16182 L719-722);
P_R = H^2/(8 pi^2 M^2 eps) (2203.13852 L748).
"""
import argparse
import csv
import json
import math
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python", "nrpic"))

GAMMA_E = 0.5772156649015329
C_T = math.log(2.0) + GAMMA_E - 1.0          # 0.2704 (gr-qc/9302019 L437)
C_S = 2.0 - math.log(2.0) - GAMMA_E          # 0.7296 (gr-qc/9302019 L432)


def background(eps0, H0, n_end):
    """Quadratic potential V = m^2 phi^2/2, M = 1. Start on the slow-roll attractor with
    eps1 = eps0 and H = H0 at N = 0 (iterated so that the exact eps1 and H match)."""
    phi0 = math.sqrt(2.0 / eps0)
    for _ in range(50):
        pN0 = -2.0 / phi0 * (1.0 + eps0 / 3.0)   # attractor to next order (adequate start)
        eps = 0.5 * pN0 ** 2
        phi0 *= math.sqrt(eps / eps0)
    pN0 = -2.0 / phi0 * (1.0 + eps0 / 3.0)
    eps = 0.5 * pN0 ** 2
    # m from H0: H^2 = V/(3 - eps)
    m2 = 2.0 * H0 ** 2 * (3.0 - eps) / phi0 ** 2

    def rhs(N, y):
        phi, pN = y
        e1 = 0.5 * pN ** 2
        dV_over_V = 2.0 / phi
        return [pN, -(3.0 - e1) * (pN + dV_over_V)]

    sol = solve_ivp(rhs, (0.0, n_end), [phi0, pN0], method="DOP853", rtol=1e-12, atol=1e-14,
                    dense_output=True)
    return sol, m2, phi0, pN0


class BG:
    def __init__(self, sol, m2):
        self.sol, self.m2 = sol, m2

    def at(self, N):
        phi, pN = self.sol.sol(N)
        e1 = 0.5 * pN ** 2
        V = 0.5 * self.m2 * phi ** 2
        H = math.sqrt(V / (3.0 - e1))
        # d ln eps1 / dN = 2 pN'/pN
        pNN = -(3.0 - e1) * (pN + 2.0 / phi)
        e2 = 2.0 * pNN / pN
        return H, e1, e2, phi, pN


def window(N, bg, k, s, sigma):
    H, e1, e2, _, _ = bg.at(N)
    x = s * (math.log(sigma) + N + math.log(H) - math.log(k))
    t = math.tanh(x)
    sech2 = 1.0 - t * t
    W = 0.5 * (1.0 + t)
    dlnaH = 1.0 - e1
    WN = 0.5 * s * dlnaH * sech2
    # d/dN of (1 - e1) = -e1 * e2
    WNN = 0.5 * s * (-e1 * e2) * sech2 + 0.5 * s * dlnaH * (-2.0 * t * sech2) * s * dlnaH
    return W, WN, WNN


def solve_mode(bg, k, kind, n_start, n_stop, nsample):
    """Complex mode from a Bunch-Davies start at n_start (k/aH >> 1) to n_stop."""
    H, e1, e2, phi, pN = bg.at(n_start)
    a = math.exp(n_start)
    aH = a * H
    tau = -1.0 / ((1.0 - e1) * aH)
    v = np.exp(-1j * k * tau) / math.sqrt(2.0 * k) * (1.0 - 1j / (k * tau))
    dv = np.exp(-1j * k * tau) / math.sqrt(2.0 * k) * (-1j * k * (1.0 - 1j / (k * tau)) + 1j / (k * tau * tau))
    if kind == "T":
        # h_s = sqrt(2) v / (a M); z_T = a M / sqrt(2); d ln z_T/dN = 1
        z = a / math.sqrt(2.0)
        dlnz = 1.0
    else:
        z = a * math.sqrt(2.0 * e1)
        dlnz = 1.0 + 0.5 * e2
    y0 = v / z
    yN0 = (dv - v * aH * dlnz) / (aH * z)

    def rhs(N, y):
        Hn, e1n, e2n, _, _ = bg.at(N)
        kaH = k / (math.exp(N) * Hn)
        fr = (3.0 - e1n) if kind == "T" else (3.0 - e1n + e2n)
        h, hN = y[0] + 1j * y[1], y[2] + 1j * y[3]
        hNN = -fr * hN - kaH * kaH * h
        return [hN.real, hN.imag, hNN.real, hNN.imag]

    tev = np.linspace(n_start, n_stop, nsample)
    sol = solve_ivp(rhs, (n_start, n_stop), [y0.real, y0.imag, yN0.real, yN0.imag],
                    method="DOP853", rtol=1e-10, atol=1e-30, t_eval=tev)
    h = sol.y[0] + 1j * sol.y[1]
    hN = sol.y[2] + 1j * sol.y[3]
    return tev, h, hN


def crossing(bg, k):
    lo, hi = 0.0, bg.sol.t[-1]
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        H = bg.at(mid)[0]
        if math.exp(mid) * H < k:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--eps0", type=float, default=0.01)
    ap.add_argument("--H0", type=float, default=1e-5)
    ap.add_argument("--nmodes", type=int, default=25)
    ap.add_argument("--ncross-min", type=float, default=6.0)
    ap.add_argument("--ncross-max", type=float, default=10.0)
    ap.add_argument("--sub", type=float, default=200.0, help="k/aH at the Bunch-Davies start")
    ap.add_argument("--after", type=float, default=7.0, help="e-folds after crossing to freeze-out")
    ap.add_argument("--s", type=float, default=5.0)
    ap.add_argument("--sigma", type=float, default=1.0)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    sol, m2, phi0, pN0 = background(args.eps0, args.H0, args.ncross_max + args.after + 2.0)
    bg = BG(sol, m2)
    H0, e10, e20, _, _ = bg.at(0.0)

    rows = []
    curves = {}
    a_ref = args.H0  # k = a H at N = 0 has k = H0
    ncs = np.linspace(args.ncross_min, args.ncross_max, args.nmodes)
    for nc_target in ncs:
        Hc_guess = bg.at(nc_target)[0]
        k = math.exp(nc_target) * Hc_guess
        nk = crossing(bg, k)
        Hk, e1k, e2k, _, _ = bg.at(nk)
        n0 = nk - math.log(args.sub)
        n1 = nk + args.after
        nsample = 4001
        NT, h, hN = solve_mode(bg, k, "T", n0, n1, nsample)
        NR, R, RN = solve_mode(bg, k, "S", n0, n1, nsample)
        PT = 2.0 * k ** 3 * abs(h[-1]) ** 2 / math.pi ** 2
        PR = k ** 3 * abs(R[-1]) ** 2 / (2.0 * math.pi ** 2)
        PT_lo = 2.0 * Hk ** 2 / math.pi ** 2
        PT_sl = PT_lo * (1.0 - C_T * e1k) ** 2
        delta = 0.5 * e2k - e1k   # d ln phidot / d ln a, with e2k = d ln eps1/dN
        PR_lo = Hk ** 2 / (8.0 * math.pi ** 2 * e1k)
        PR_sl = PR_lo * (1.0 + C_S * (2.0 * e1k + delta) - e1k) ** 2
        r = PT / PR
        r_lo = 16.0 * e1k
        r_sl = PT_sl / PR_sl
        # sources of paper A on the same time grid (cosmic-time derivatives via d/dt = H d/dN)
        Sh2, SR2, Wt = [], [], []
        for i, N in enumerate(NT):
            Hn, e1n, e2n, _, _ = bg.at(N)
            W, WN, WNN = window(N, bg, k, args.s, args.sigma)
            Wd = Hn * WN
            Wdd = Hn * Hn * (WNN - e1n * WN)
            hd = Hn * hN[i]
            Rd = Hn * RN[i]
            Sh = h[i] * Wdd + (2.0 * hd + 3.0 * Hn * h[i]) * Wd
            # L575: (3 - eps2) H R with the paper's eps2 = -d ln eps1/dN  ->  (3 + e2n) H R here
            SR = R[i] * Wdd + (2.0 * Rd + (3.0 + e2n) * Hn * R[i]) * Wd
            Sh2.append(abs(Sh) ** 2)
            SR2.append(abs(SR) ** 2)
            Wt.append(W)
        Sh2, SR2 = np.array(Sh2), np.array(SR2)
        a4 = np.exp(4.0 * NT)
        Hs = np.array([bg.at(N)[0] for N in NT])
        e1s = np.array([bg.at(N)[1] for N in NT])
        # Frobenius variance put into tilde K_ij per unit time (paper A L764-766, ||e^s||^2 = 2)
        vt = a4 * Sh2                                  # (1/4) a^4 * 2 pols * 2 * |S_h|^2
        vs = a4 * e1s ** 2 * (2.0 / 3.0) * SR2
        dt = np.gradient(NT) / Hs
        Vt, Vs = float(np.sum(vt * dt)), float(np.sum(vs * dt))
        ipk = int(np.argmax(vs))
        rows.append(dict(k=k, N_k=nk, H_k=Hk, eps1_k=e1k, dlneps_dN_k=e2k, P_T=PT, P_T_LO=PT_lo,
                         P_T_SL=PT_sl, P_R=PR, P_R_LO=PR_lo, P_R_SL=PR_sl, r=r, r_LO=r_lo, r_SL=r_sl,
                         noise_var_T=Vt, noise_var_S=Vs, noise_ratio=Vt / Vs,
                         noise_ratio_at_scalar_peak=float(vt[ipk] / vs[ipk])))
        curves[nk] = dict(N=NT - nk, PT=2.0 * k ** 3 * np.abs(h) ** 2 / math.pi ** 2,
                          PR=k ** 3 * np.abs(R) ** 2 / (2.0 * math.pi ** 2), vt=vt * dt, vs=vs * dt,
                          W=np.array(Wt), PT_lo=PT_lo)

    with open(os.path.join(args.out, "modes.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r_ in rows:
            w.writerow(r_)
    devLO = [r_["P_T"] / r_["P_T_LO"] - 1.0 for r_ in rows]
    devSL = [r_["P_T"] / r_["P_T_SL"] - 1.0 for r_ in rows]
    devRSL = [r_["P_R"] / r_["P_R_SL"] - 1.0 for r_ in rows]
    devrLO = [r_["r"] / r_["r_LO"] - 1.0 for r_ in rows]
    devrSL = [r_["r"] / r_["r_SL"] - 1.0 for r_ in rows]
    ratios = [r_["noise_ratio"] for r_ in rows]
    res = dict(
        setup=dict(eps1_start=e10, H_start=H0, m2=m2, phi0=phi0, dphi_dN0=pN0, M="reduced, 1",
                   window=dict(s=args.s, sigma=args.sigma), bd_start_k_over_aH=args.sub,
                   freeze_after_efolds=args.after, nmodes=args.nmodes),
        start_values=dict(P_T_LO_at_start=2.0 * H0 ** 2 / math.pi ** 2,
                          P_R_LO_at_start=H0 ** 2 / (8.0 * math.pi ** 2 * e10), r_LO_at_start=16.0 * e10),
        L1a=dict(PT_over_LO_minus1=[min(devLO), max(devLO)], PT_over_SL_minus1=[min(devSL), max(devSL)],
                 expected_LO_offset=[-2.0 * C_T * r_["eps1_k"] for r_ in (rows[0], rows[-1])]),
        L1b=dict(r_over_16eps_minus1=[min(devrLO), max(devrLO)], r_over_SL_minus1=[min(devrSL), max(devrSL)],
                 PR_over_SL_minus1=[min(devRSL), max(devRSL)]),
        L1c=dict(noise_var_ratio_T_over_S=[min(ratios), max(ratios)],
                 six_over_eps=[6.0 / rows[0]["eps1_k"], 6.0 / rows[-1]["eps1_k"]]),
    )
    with open(os.path.join(args.out, "results.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    P = fs.PAL
    ks = np.array([r_["k"] for r_ in rows])
    fig, axs = plt.subplots(3, 1, figsize=(fs.COLUMN_WIDTH, 6.4), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.96, top=0.98, bottom=0.08, hspace=0.06)
    ax = axs[0]
    ax.loglog(ks, [r_["P_T"] for r_ in rows], "o", color=P["red"], ms=3, label=r"$\mathcal{P}_T$ mode equation")
    ax.loglog(ks, [r_["P_T_LO"] for r_ in rows], "-", color=P["blue"], label=r"$2H_k^2/(\pi^2 M^2)$")
    ax.loglog(ks, [r_["P_R"] for r_ in rows], "s", color=P["orange"] if "orange" in P else "C1", ms=3,
              label=r"$\mathcal{P}_\mathcal{R}$ mode equation")
    ax.loglog(ks, [r_["P_R_LO"] for r_ in rows], "--", color=P["blue"], label=r"$H_k^2/(8\pi^2\epsilon_1 M^2)$")
    ax.set_ylabel("power")
    ax.legend(frameon=False, fontsize=7)
    ax = axs[1]
    ax.semilogx(ks, devLO, "o", color=P["red"], ms=3, label="vs leading order")
    ax.semilogx(ks, devSL, "s", color=P["green"] if "green" in P else "C2", ms=3, label="vs Stewart-Lyth")
    ax.semilogx(ks, [-2.0 * C_T * r_["eps1_k"] for r_ in rows], "-", color=P["blue"],
                label=r"$-2(\ln2+\gamma_E-1)\epsilon_1$")
    ax.axhline(0.0, color="0.6", lw=0.6)
    ax.set_ylabel(r"$\mathcal{P}_T/\mathcal{P}_T^{\rm ref}-1$")
    ax.legend(frameon=False, fontsize=7)
    ax = axs[2]
    ax.semilogx(ks, devrLO, "o", color=P["red"], ms=3, label=r"$r/(16\epsilon_1)-1$")
    ax.semilogx(ks, devrSL, "s", color=P["green"] if "green" in P else "C2", ms=3, label=r"$r/r_{\rm SL}-1$")
    ax.axhline(0.0, color="0.6", lw=0.6)
    ax.set_ylabel("ratio $-1$")
    ax.set_xlabel(r"$k$ [$M$ units, $a=1$ at start]")
    ax.legend(frameon=False, fontsize=7)
    fs.save(fig, os.path.join(args.out, "fig_linear_spectra"))

    fig, axs = plt.subplots(2, 1, figsize=(fs.COLUMN_WIDTH, 4.6), sharex=False)
    fig.subplots_adjust(left=0.2, right=0.96, top=0.98, bottom=0.1, hspace=0.35)
    nk_mid = sorted(curves.keys())[len(curves) // 2]
    c = curves[nk_mid]
    ax = axs[0]
    ax.semilogy(c["N"], c["PT"] / c["PT_lo"], color=P["red"], label=r"$\mathcal{P}_T(N)/[2H_k^2/\pi^2]$")
    ax.semilogy(c["N"], np.maximum(c["vt"] / max(c["vt"].max(), 1e-300), 1e-8), color=P["red"], ls="--",
                label="tensor source variance (norm.)")
    ax.semilogy(c["N"], np.maximum(c["vs"] / max(c["vt"].max(), 1e-300), 1e-8), color=P["blue"], ls="--",
                label="scalar source variance (same norm.)")
    ax.set_xlabel(r"$N-N_k$")
    ax.set_xlim(-3, 4)
    ax.set_ylim(1e-6, 1e3)
    ax.legend(frameon=False, fontsize=7)
    ax = axs[1]
    ax.semilogx(ks, ratios, "o", color=P["red"], ms=3, label="tensor / scalar noise variance")
    ax.semilogx(ks, [6.0 / r_["eps1_k"] for r_ in rows], "-", color=P["blue"], label=r"$6/\epsilon_1$")
    ax.set_xlabel(r"$k$")
    ax.set_ylabel(r"variance ratio in $\tilde K_{ij}$")
    ax.legend(frameon=False, fontsize=7)
    fs.save(fig, os.path.join(args.out, "fig_noise_ratio"))


if __name__ == "__main__":
    main()
