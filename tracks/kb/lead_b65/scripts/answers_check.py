#!/usr/bin/env python3
"""kb lead batch 65: checks behind the answers to Track E (f1_kernel, f8, f4).

Every formula is typed from a located line of a stored source (kb-data/raw/arxiv/<id>/<v>/src);
nothing from the raw store is imported or executed. Predictions: tracks/kb/JOURNAL.md entry b65-4.

A1  mean of (1-d^2)^2 over [-1,1] (sympy)
A2  2005.12306 T(s,t) (L331-336): t-average at large s against 8/15 and against L515-517
A3  2005.12306 (Omega1) L307-310 by 2D quadrature, narrow peaks, against (Omega4) L376-382 and (main1)
    L411-413 with (Omega2) L389-394
A4  same, broad peak Delta = 1.5, against (IR) L537-541 and the IR branch of (Omega11) L759-760
A5  2105.01659 one-loop spectrum L560-568 in dimensionless form against F^2 int dv du D D/(u^2 v^2)
F1  2405.10692 background with the printed parameters (L745, L683-692, L718): kink time, n_* vs phi0
F2  linear lattice variance with (L748-756) over |n| <= 32 and over all 64^3 modes
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import sympy as sp
from scipy import integrate, optimize, special

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SQ2 = np.sqrt(2.0)


# ---------------------------------------------------------------- A1
def part_a1():
    d = sp.symbols("d", real=True)
    val = sp.integrate((1 - d ** 2) ** 2, (d, -1, 1)) / 2
    return {"mean_(1-d^2)^2": str(val), "equals_8_15": bool(sp.simplify(val - sp.Rational(8, 15)) == 0)}


# ---------------------------------------------------------------- A2
def T_st(s, t):
    """2005.12306 L331-336."""
    e = np.exp(SQ2 * s)
    em = np.exp(-SQ2 * s)
    c2 = np.cosh(SQ2 * t)
    sh2 = np.sinh(SQ2 * t) ** 2
    a = 0.25 * (c2 - 0.25 * em - e * sh2) ** 2
    b = (c2 - 1.5 * em) ** 4
    num = 3.0 - 4.0 * e * np.cosh(t / SQ2) ** 2
    den = 3.0 - 4.0 * e * np.sinh(t / SQ2) ** 2
    lg = np.log(np.abs(num / den)) - 2.0 / (c2 - 1.5 * em)
    th = (2.0 * np.exp(s / SQ2) * np.cosh(t / SQ2) - np.sqrt(3.0)) > 0
    return a * b * (lg ** 2 + np.pi ** 2 * th)


def part_a2():
    x, w = np.polynomial.legendre.leggauss(400)
    out = []
    for s in [4.0, 6.0, 10.0, 20.0, 40.0]:
        xi = SQ2 * np.arcsinh(np.exp(-s / SQ2) / 2.0)          # L341-343
        t = xi * x
        integ = xi * np.sum(w * T_st(s, t))
        r_avg = integ / (2.0 * xi * T_st(s, 0.0))
        r_l517 = integ / (8.0 / (15.0 * SQ2) * s ** 2 * np.exp(-s / SQ2))
        out.append({"s": s, "ratio_to_2xiT0": float(r_avg), "ratio_to_L517": float(r_l517)})
    return {"rows": out}


# ---------------------------------------------------------------- A3, A4
def T_uv(u, v):
    """2005.12306 L268-269, written without division by u^2+v^2-3."""
    f = (4 * v ** 2 - (1 + v ** 2 - u ** 2) ** 2) / (4 * u * v)
    X = (u ** 2 + v ** 2 - 3) / (2 * u * v)
    lg = np.log(np.abs((3 - (u + v) ** 2) / (3 - (u - v) ** 2)))
    th = (u + v - np.sqrt(3.0)) > 0
    return 0.25 * f ** 2 * (X ** 2 * (X * lg - 2) ** 2 + np.pi ** 2 * X ** 4 * th)


def omega_num_narrow(kappa, delta, nv=240, nu=240, width=7.0):
    """(Omega1) L307-310 with A_R = 1, quadrature in ln v and ln u over the triangle."""
    lk = np.log(kappa)
    xv, wv = np.polynomial.legendre.leggauss(nv)
    xu, wu = np.polynomial.legendre.leggauss(nu)
    a, b = -lk - width * delta, -lk + width * delta
    lv = 0.5 * (b - a) * xv + 0.5 * (a + b)
    wlv = 0.5 * (b - a) * wv
    tot = 0.0
    for lvi, wvi in zip(lv, wlv):
        v = np.exp(lvi)
        lo = max(np.log(max(abs(1 - v), 1e-300)), a)
        hi = min(np.log(1 + v), b)
        if hi <= lo:
            continue
        lu = 0.5 * (hi - lo) * xu + 0.5 * (hi + lo)
        wlu = 0.5 * (hi - lo) * wu
        u = np.exp(lu)
        g = np.exp(-((lu + lk) ** 2 + (lvi + lk) ** 2) / (2 * delta ** 2))
        tot += wvi * np.sum(wlu * T_uv(u, v) / (u ** 2 * v ** 2) * g * u * v)
    return 3.0 / (2 * np.pi) / delta ** 2 * tot


def omega4(kappa, delta):
    """(Omega4) L376-382, A_R = 1."""
    ke = kappa * np.exp(delta ** 2)
    erfp = special.erf(np.arcsinh(ke / 2) / delta) - special.erf(np.arccosh(max(ke / 2, 1.0)) / delta)
    q = 1 - 1.5 * ke ** 2
    br = (0.5 * q * np.log(abs(1 - 4 / (3 * ke ** 2))) - 1) ** 2 + np.pi ** 2 / 4 * q ** 2 * (2 - np.sqrt(3) * ke > 0)
    return 3 * kappa ** 2 * np.exp(delta ** 2) * erfp * (1 - 0.25 * ke ** 2) ** 2 * q ** 2 * br


def omega_delta(kappa):
    """(Omega2) L389-394, A_R = 1."""
    q = 1 - 1.5 * kappa ** 2
    br = (0.5 * np.log(abs(1 - 4 / (3 * kappa ** 2))) - 1 / q) ** 2 + np.pi ** 2 / 4 * (2 - np.sqrt(3) * kappa > 0)
    return 3 * kappa ** 2 * (1 - 0.25 * kappa ** 2) ** 2 * q ** 4 * br * (2 - kappa > 0)


def part_a3():
    res = {}
    for delta in [0.05, 0.1]:
        rows = []
        for kappa in np.geomspace(1e-3, 0.6, 30):
            on = omega_num_narrow(kappa, delta)
            o4 = omega4(kappa, delta)
            m1 = special.erf(np.arcsinh(kappa / 2) / delta) * omega_delta(kappa)
            rows.append({"kappa": float(kappa), "num": float(on), "omega4": float(o4), "main1": float(m1),
                         "r4": float(on / o4), "rmain1": float(on / m1)})
        res["delta=%g" % delta] = rows
    return res


def omega_num_broad(kappa, delta, nv=800, nd=64, width=8.0):
    """(Omega1) for v >= 2 (u = v + d, d in [-1, 1]); the region v < 2 is suppressed by
    exp(-ln^2(2 kappa)/Delta^2) and is left out (its size is bounded in the output)."""
    lk = np.log(kappa)
    a, b = np.log(2.0), -lk + width * delta
    xv, wv = np.polynomial.legendre.leggauss(nv)
    xd, wd = np.polynomial.legendre.leggauss(nd)
    lv = 0.5 * (b - a) * xv + 0.5 * (a + b)
    wlv = 0.5 * (b - a) * wv
    v = np.exp(lv)[:, None]
    u = v + xd[None, :]
    g = np.exp(-((np.log(u) + lk) ** 2 + (np.log(v) + lk) ** 2) / (2 * delta ** 2))
    integ = T_uv(u, v) / (u ** 2 * v ** 2) * g
    tot = np.sum(wlv[:, None] * v * wd[None, :] * integ)
    left_out = np.exp(-(np.log(2 * kappa)) ** 2 / delta ** 2)
    return 3.0 / (2 * np.pi) / delta ** 2 * tot, float(left_out)


def part_a4():
    delta = 1.5
    rows = []
    for kappa in [1e-4, 3e-4, 1e-3, 3e-3]:
        on, lo = omega_num_broad(kappa, delta)
        br = (np.log(kappa) + 1.5 * delta ** 2) ** 2 + delta ** 2 / 2
        ir = 8 / (5 * np.sqrt(np.pi)) * np.exp(9 * delta ** 2 / 4) / delta * kappa ** 3 * br      # L537-541
        o11 = 3 / np.sqrt(np.pi) * np.exp(9 * delta ** 2 / 4) / delta * kappa ** 3 * br         # L759-760
        rows.append({"kappa": kappa, "num": float(on), "IR_L539": float(ir), "Omega11_L759": float(o11),
                     "r_L539": float(on / ir), "r_L759": float(on / o11), "left_out_bound": lo})
    return {"delta": delta, "rows": rows, "coef_ratio_L539_over_L759": float((8 / 5) / 3)}


# ---------------------------------------------------------------- A5
def part_a5():
    sig, A, k = 0.5, 1.0, 1.0

    def D(q):
        return A / np.sqrt(2 * np.pi * sig ** 2) * np.exp(-np.log(q) ** 2 / (2 * sig ** 2))

    def P(q):
        return 2 * np.pi ** 2 * D(q) / q ** 3

    xq, wq = np.polynomial.legendre.leggauss(600)
    a, b = -10 * sig, 10 * sig
    lq = 0.5 * (b - a) * xq + 0.5 * (a + b)
    wl = 0.5 * (b - a) * wq
    xm, wm = np.polynomial.legendre.leggauss(600)
    q = np.exp(lq)[:, None]
    mu = xm[None, :]
    kq = np.sqrt(k ** 2 + q ** 2 - 2 * k * q * mu)
    inner = np.sum(wm[None, :] * P(np.maximum(kq, 1e-300)) * (kq > 1e-12), axis=1)
    I3 = 2 * (2 * np.pi) / (2 * np.pi) ** 3 * np.sum(wl * (np.exp(lq) ** 3) * P(np.exp(lq)) * inner)
    route1 = k ** 3 / (2 * np.pi ** 2) * I3                      # F_NL = 1
    # route 2: int dv int du D(vk) D(uk) / (u^2 v^2) over the triangle (quadrature in ln v, ln u)
    tot = 0.0
    xu, wu = np.polynomial.legendre.leggauss(600)
    for lvi, wvi in zip(lq, wl):
        v = np.exp(lvi)
        lo = max(np.log(max(abs(1 - v), 1e-300)), a)
        hi = min(np.log(1 + v), b)
        if hi <= lo:
            continue
        lu = 0.5 * (hi - lo) * xu + 0.5 * (hi + lo)
        u = np.exp(lu)
        tot += wvi * v * np.sum(0.5 * (hi - lo) * wu * u * D(v * k) * D(u * k) / (u ** 2 * v ** 2))
    return {"sigma": sig, "route1_3d": float(route1), "route2_uv": float(tot),
            "rel_diff": float(abs(route1 - tot) / abs(tot))}


# ---------------------------------------------------------------- F1, F2
H0 = 1e-5
V0 = 3 * H0 ** 2
AP = np.sqrt(9 * H0 ** 6 / (4 * np.pi ** 2 * 8.5e-10))         # L745
AM = AP / 1700.0
PHI_I, VARPI_I = 1.93e-2, -5.45e-7


def kink_time(phi0):
    def Vp(phi):
        return AP if phi > phi0 else AM

    def V(phi):
        return V0 + (AP if phi > phi0 else AM) * (phi - phi0)

    def rhs(N, y):
        phi, vp = y
        H = np.sqrt((0.5 * vp ** 2 + V(phi)) / 3.0)
        return [vp / H, -3 * vp - Vp(phi) / H]

    ev = lambda N, y: y[0] - phi0
    ev.terminal = True
    sol = integrate.solve_ivp(rhs, [0, 5], [PHI_I, VARPI_I], events=ev, rtol=1e-12, atol=1e-16)
    N0 = float(sol.t_events[0][0])
    y0 = sol.y_events[0][0]
    H0n = np.sqrt((0.5 * VARPI_I ** 2 + V(PHI_I)) / 3.0)
    Hk = np.sqrt((0.5 * y0[1] ** 2 + V(y0[0])) / 3.0)
    return N0, float(np.exp(N0) * Hk / H0n)


def P_formula(k, lam=1700.0):
    """2405.10692 L748-756, P/P_IR, k in units of the kink mode."""
    t1 = 9 * (lam - 1) ** 2 / k ** 6 * (np.sin(k) - k * np.cos(k)) ** 4
    t2 = (3 * (lam - 1) / (2 * k ** 3) * ((k ** 2 - 1) * np.sin(2 * k) + 2 * k * np.cos(2 * k)) + lam) ** 2
    return t1 + t2


def part_f():
    kp = optimize.minimize_scalar(lambda k: -P_formula(k), bounds=(2.5, 3.8), method="bounded",
                                  options={"xatol": 1e-10}).x
    rows = []
    for phi0 in [-3e-4, -1e-4, -5e-5, 0.0, 5e-5, 1e-4, 3e-4]:
        N0, nk = kink_time(phi0)
        rows.append({"phi0": phi0, "N0": N0, "n_kink": nk, "n_star": float(kp * nk)})
    # phi0 interval with n_* rounding to 4.47
    f = lambda p: kink_time(p)[1] * kp
    lo = optimize.brentq(lambda p: f(p) - 4.475, -2e-3, 2e-3)
    hi = optimize.brentq(lambda p: f(p) - 4.465, -2e-3, 2e-3)
    # F2: lattice variance at phi0 = 0
    nk0 = kink_time(0.0)[1]
    r = np.arange(-31, 33)
    mx, my, mz = np.meshgrid(r, r, r, indexing="ij")
    m = np.sqrt(mx ** 2 + my ** 2 + mz ** 2).ravel()
    m = m[m > 0]
    w = 8.5e-10 * P_formula(m / nk0) / (4 * np.pi * m ** 3)
    sph = float(np.sqrt(np.sum(w[m <= 32])))
    cube = float(np.sqrt(np.sum(w)))
    curve = {"phi0": list(np.linspace(-3e-4, 3e-4, 25))}
    curve["n_star"] = [float(f(p)) for p in curve["phi0"]]
    return {"k_peak_over_k0": float(kp), "rows": rows, "phi0_interval_for_4.47": [float(min(lo, hi)), float(max(lo, hi))],
            "sigma_sphere_n_le_32": sph, "sigma_all_64cube": cube, "n_kink_phi0_0": nk0, "_curve": curve}


# ---------------------------------------------------------------- figure
def figure(res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    P = figstyle.PAL
    fig, axs = plt.subplots(2, 2, figsize=(figstyle.FULL_WIDTH, 6.4))
    ax = axs[0, 0]
    rr = res["A2"]["rows"]
    s = [r["s"] for r in rr]
    ax.plot(s, [r["ratio_to_2xiT0"] for r in rr], "o-", color=P["blue"], label="$\\int T\\,dt/(2\\xi T(s,0))$")
    ax.plot(s, [r["ratio_to_L517"] for r in rr], "s-", color=P["red"], label="$\\int T\\,dt$ / L517 form")
    ax.axhline(8 / 15, **figstyle.GUIDE, label="8/15")
    ax.axhline(1.0, **figstyle.MASK_LINE)
    ax.set_xscale("log"); ax.set_xlabel("$s$"); ax.set_ylabel("ratio")
    ax.set_title("(a) 2005.12306 kernel L331-336, $t$-average", fontsize=9); ax.legend(fontsize=7)
    ax = axs[0, 1]
    for key, col in [("delta=0.05", P["blue"]), ("delta=0.1", P["red"])]:
        rows = res["A3"][key]
        kk = [r["kappa"] for r in rows]
        ax.plot(kk, [r["r4"] for r in rows], "-", color=col, label="num / (Omega4), $\\Delta$=%s" % key[6:])
        ax.plot(kk, [r["rmain1"] for r in rows], ":", color=col, label="num / (main1)")
        ax.axvline(2 * float(key[6:]), **figstyle.MASK_LINE)
    ax.axhline(8 / 15, **figstyle.GUIDE)
    ax.set_xscale("log"); ax.set_xlabel("$\\kappa=k/k_*$"); ax.set_ylabel("ratio")
    ax.set_ylim(0.3, 1.3)
    ax.set_title("(b) narrow peak: quadrature over erf form", fontsize=9); ax.legend(fontsize=6.5)
    ax = axs[1, 0]
    rows = res["A4"]["rows"]
    kk = [r["kappa"] for r in rows]
    ax.loglog(kk, [r["num"] for r in rows], "o", color=P["blue"], label="quadrature, $\\Delta=1.5$")
    ax.loglog(kk, [r["IR_L539"] for r in rows], "-", color=P["red"], label="(IR) L537-541, $8/(5\\sqrt{\\pi})$")
    ax.loglog(kk, [r["Omega11_L759"] for r in rows], "--", color=P["yellow"], label="(Omega11) L759, $3/\\sqrt{\\pi}$")
    ax.set_xlabel("$\\kappa$"); ax.set_ylabel("$\\Omega_{\\rm GW,r}/\\mathcal{A}^2$")
    ax.set_title("(c) broad peak, infrared", fontsize=9); ax.legend(fontsize=7)
    ax = axs[1, 1]
    cv = res["F"]["_curve"]
    ax.plot(np.array(cv["phi0"]) * 1e4, cv["n_star"], color=P["blue"], label="$n_*$ from L745 background and L748-756")
    ax.axhspan(4.465, 4.475, color="grey", alpha=0.3, label="printed $n_*=4.47$ (L758)")
    ax.set_xlabel("$\\phi_0$ [$10^{-4}M_{\\rm Pl}$]"); ax.set_ylabel("$n_*$")
    ax.set_title("(d) 2405.10692: $\\sigma_\\zeta$ |n|<=32: %.4f, all: %.4f" % (res["F"]["sigma_sphere_n_le_32"],
                 res["F"]["sigma_all_64cube"]), fontsize=9)
    ax.legend(fontsize=7)
    fig.tight_layout()
    figstyle.save(fig, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR"))
    a = ap.parse_args()
    if not a.out:
        ap.error("no output directory")
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    res = {"A1": part_a1(), "A2": part_a2(), "A3": part_a3(), "A4": part_a4(), "A5": part_a5(), "F": part_f()}
    figure(res, os.path.join(a.out, "fig_answers"))
    clean = {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")} for k, v in res.items()}
    clean["wall_s"] = time.time() - t0
    with open(os.path.join(a.out, "results.json"), "w") as f:
        json.dump(clean, f, indent=1, default=str)
    print(json.dumps({k: v for k, v in clean.items() if k != "A3"}, indent=1, default=str))


if __name__ == "__main__":
    main()
