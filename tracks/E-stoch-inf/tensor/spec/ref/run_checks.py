#!/usr/bin/env python3
"""Unit tests and checks R1-R5, R9 of tensor/spec JOURNAL entry 1, with figures.

Usage: python3 -I run_checks.py OUTDIR   (writes OUTDIR/checks.json and OUTDIR/fig_*.png/pdf)
"""
import json
import math
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tensor_ref as tr  # noqa: E402
import figstyle  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def r1_desitter():
    """Exact de Sitter: numerical h against (1 - i x) e^{ix}; P_t at x = 1e-3."""
    bg = tr.DeSitter()
    amp = 1e-5
    ms = tr.ModeSolver(bg, amp, x_start=200.0, rtol=1e-12)
    out = {}
    curves = {}
    for k in (1.0, 10.0, 50.0):
        N0 = ms.n_start(k)
        Ns = np.linspace(N0, math.log(k) + math.log(1e3), 1500)
        h, hN = ms.solve(k, Ns, "t")
        x = k / np.exp(Ns)
        hex_ = math.sqrt(2) * amp / math.sqrt(2 * k**3) * (1 - 1j * x) * np.exp(1j * x)
        err = np.abs(h - hex_) / np.abs(hex_)
        Pt = 2 * k**3 / math.pi**2 * np.abs(h[-1]) ** 2
        Pt_ex = 2 * amp**2 / math.pi**2
        # residual of the exact solution in the printed form of P0:752 (k^2 without a^-2)
        # and in the corrected form, at x = 1 (N = ln k): h_NN + 3 h_N + q h, q = (k/a)^2 or k^2
        Nc = math.log(k)
        xc = 1.0
        f = (1 - 1j * xc) * np.exp(1j * xc)
        fN = -xc * xc * np.exp(1j * xc)          # d/dN
        fNN = (2 * xc * xc + 1j * xc**3) * np.exp(1j * xc)  # d/dN of -x^2 e^{ix}: (2x^2 + i x^3) e^{ix}
        res_ok = fNN + 3 * fN + xc**2 * f
        res_p0 = fNN + 3 * fN + (k / 1.0) ** 2 * f  # H = 1: k^2 instead of (k/a)^2 = x^2
        out["k=%g" % k] = dict(max_rel_err=float(err.max()), Pt_over_exact=float(Pt / Pt_ex),
                               residual_corrected=float(abs(res_ok)),
                               residual_printed_k2=float(abs(res_p0)), a_at_x1=float(math.exp(Nc)))
        curves[k] = (Ns - math.log(k), err)
    return out, curves


def r2_start():
    """Start at k/aH = 100, 200, 400 on the quadratic deck; frozen |h| at N = 8."""
    bg = tr.Background("sr")
    amp = tr.DECKS["sr"]["hstar_mpl"]
    res = {}
    for k in (1.0, 16.0, 64.0):
        vals = []
        for xs in (100.0, 200.0, 400.0):
            ms = tr.ModeSolver(bg, amp, x_start=xs)
            h, _ = ms.solve(k, [8.0], "t")
            vals.append(abs(h[0]))
        vals = np.array(vals)
        res["k=%g" % k] = dict(abs_h=[float(v) for v in vals],
                               rel_spread=float((vals.max() - vals.min()) / vals[1]))
    return res


def r3_polarisations(N=256):
    n = tr.hemisphere(4096)
    out = {}
    for proj, ng in (("continuum", 4), ("stencil", 2), ("stencil", 3), ("stencil", 4)):
        kap = tr.kappa_of(n, N, ng, proj)
        ep, ex, khat, e1, e2 = tr.polarisations(kap, n)
        kn = np.linalg.norm(kap, axis=1)
        tr_p = np.abs(np.einsum("mii->m", ep)).max()
        tr_x = np.abs(np.einsum("mii->m", ex)).max()
        div_p = np.abs(np.einsum("mij,mj->mi", ep, kap)).max(axis=1) / kn
        div_x = np.abs(np.einsum("mij,mj->mi", ex, kap)).max(axis=1) / kn
        npp = np.einsum("mij,mij->m", ep, ep)
        nxx = np.einsum("mij,mij->m", ex, ex)
        npx = np.einsum("mij,mij->m", ep, ex)
        sym = max(np.abs(ep - ep.transpose(0, 2, 1)).max(), np.abs(ex - ex.transpose(0, 2, 1)).max())
        hand = np.abs(np.einsum("mi,mi->m", np.cross(e1, e2), khat) - 1.0).max()
        out["%s_ng%d" % (proj, ng)] = dict(
            modes=int(len(n)), max_trace=float(max(tr_p, tr_x)),
            max_div=float(max(div_p.max(), div_x.max())),
            max_norm_err=float(max(np.abs(npp - 2).max(), np.abs(nxx - 2).max(), np.abs(npx).max())),
            max_asym=float(sym), max_handedness_err=float(hand))
    return out


def sourced_system(bg, amp, k, Nend, qlat2=None, Nout=None):
    """R4/R9: the first-order (g = h^>, A = At^>) system with S_At = -(1/2) S_h from t* on.

    Phase 1: mode from Bunch-Davies to N = 0. Phase 2: (h, h_N, g, A) together.
    g' = -2 A/H; A' = [(1/2) q^2/a^2 g - 3 H A - (1/2) S_h]/H, q^2 = k^2 (continuum) or qlat2.
    """
    ms = tr.ModeSolver(bg, amp, rtol=1e-12)
    h0, hN0 = ms.solve(k, [0.0], "t")
    h0, hN0 = h0[0], hN0[0]
    q2 = k * k if qlat2 is None else qlat2

    def win(N):
        return tr.window_fast(k, N, bg)

    H0 = bg.fast(0.0)[0]
    W, Wd, _ = win(0.0)
    hd0 = hN0 * H0
    g0 = W * h0
    A0 = -0.5 * (Wd * h0 + W * hd0)

    def f(N, y):
        h = y[0] + 1j * y[1]
        hN = y[2] + 1j * y[3]
        g = y[4] + 1j * y[5]
        A = y[6] + 1j * y[7]
        H, e1, _e2 = bg.fast(N)
        a2 = math.exp(2 * N)
        hNN = -(3 - e1) * hN - k * k / (a2 * H * H) * h
        hd = H * hN
        Wv, Wdv, Wddv = win(N)
        Sh = h * Wddv + (2 * hd + 3 * H * h) * Wdv
        gN = -2 * A / H
        AN = (0.5 * q2 / a2 * g - 3 * H * A - 0.5 * Sh) / H
        return [hN.real, hN.imag, hNN.real, hNN.imag, gN.real, gN.imag, AN.real, AN.imag]

    y0 = [h0.real, h0.imag, hN0.real, hN0.imag, g0.real, g0.imag, A0.real, A0.imag]
    if Nout is None:
        Nout = np.linspace(0, Nend, 400)
    sol = solve_ivp(f, (0.0, Nend), y0, method="DOP853", rtol=1e-11, atol=1e-13 * abs(h0), t_eval=Nout)
    h = sol.y[0] + 1j * sol.y[1]
    g = sol.y[4] + 1j * sol.y[5]
    W = tr.window(k, sol.t, bg)[0]
    return sol.t, h, g, W


def r4_split():
    out = {}
    curves = {}
    for case, Nend in (("sr", 8.0), ("usr", 10.0)):
        bg = tr.Background(case)
        amp = tr.DECKS[case]["hstar_mpl"]
        for k in (1.0, 8.0, 64.0):
            N, h, g, W = sourced_system(bg, amp, k, Nend)
            ref = W * h
            scale = np.abs(ref).max()
            err = np.abs(g - ref) / scale
            out["%s_k=%g" % (case, k)] = dict(max_rel_err=float(err.max()),
                                             final_ratio=float(abs(g[-1]) / abs(ref[-1])))
            curves[(case, k)] = (N, err)
    return out, curves


def r5_table1():
    """Table I of P1 (P1:405-417) with Mpl = 1, integrated from N0 to the deck's phi*."""
    sq8pi = math.sqrt(8 * math.pi)
    out = {}
    # quadratic, potential-position fixing (S section 5.1)
    e1, e2, H0, p = 0.01, -0.02, 1e-5, 2
    phi0 = -abs((3 - e1) * p / (math.sqrt(2 * e1) * (e2 / 2 + e1 - 3)))
    lam = abs(math.sqrt(2 * e1) * (e2 / 2 + e1 - 3) / ((3 - e1) * p)) ** p * H0**2 * (3 - e1)
    V = lambda f: lam * f * f  # noqa: E731
    dV = lambda f: 2 * lam * f  # noqa: E731
    out["sr"] = _table1_run(V, dV, phi0, math.sqrt(2 * e1), "sr", sq8pi)
    out["sr"].update(phi0=phi0, lam=lam)
    # inflection, H0 fixing
    L_, v = 1.86e-6, 0.198
    par = dict(potential="inflection", lam=L_, vev=v)
    Vi, dVi = tr.potential(par)
    phi0 = -1.2
    out["usr"] = _table1_run(Vi, dVi, phi0, -dVi(phi0) / Vi(phi0), "usr", sq8pi)
    return out


def _table1_run(V, dV, phi0, phiN0, case, sq8pi):
    target = tr.DECKS[case]["phi0"] * sq8pi

    def rhs(N, y):
        f, fN = y
        e1 = 0.5 * fN * fN
        H2 = V(f) / (3 - e1)
        return [fN, -(3 - e1) * fN - dV(f) / H2]

    def ev(N, y):
        return y[0] - target
    ev.terminal = True
    sol = solve_ivp(rhs, (0, 20), [phi0, phiN0], method="DOP853", rtol=1e-13, atol=1e-15,
                    events=ev)
    Nstar = float(sol.t_events[0][0])
    f, fN = sol.y_events[0][0]
    e1 = 0.5 * fN * fN
    H = math.sqrt(V(f) / (3 - e1))
    deck_phiN = tr.DECKS[case]["pi0"] * sq8pi  # code units: Pi_code = dphi_code/dt_code, H_code(t*) = 1
    return dict(Nstar_minus_N0=Nstar, Hstar=H, Hstar_deck=tr.DECKS[case]["hstar_mpl"],
                Hstar_rel=H / tr.DECKS[case]["hstar_mpl"] - 1, eps1=e1,
                phiN=fN, phiN_deck=deck_phiN, phiN_rel=fN / deck_phiN - 1)


def r9_lattice(N=256, ng=4):
    """Diagnostic residual and lattice dispersion (SPEC 6.3)."""
    n = tr.hemisphere(4096)
    dx = 2 * math.pi / N
    k = n.astype(float)
    kn = np.linalg.norm(k, axis=1)
    qh = tr.qh_symbol(k * dx, ng) / dx
    qq2 = tr.qq2_symbol(k * dx, ng) / dx**2
    ep, ex, *_ = tr.polarisations(qh, n)
    res_p = np.einsum("ma,maa->m", qh**2 - qq2, ep) / kn**2
    res_x = np.einsum("ma,maa->m", qh**2 - qq2, ex) / kn**2
    disp = qq2.sum(axis=1) / kn**2 - 1.0
    q = np.sqrt((n * n).sum(axis=1))
    bins = np.arange(1, 65)
    stats = {"shell_|n|": [], "max_res": [], "rms_res": [], "disp_min": [], "disp_max": []}
    for b in bins:
        m = (q >= b - 0.5) & (q < b + 0.5)
        if not np.any(m):
            continue
        r = np.concatenate([res_p[m], res_x[m]])
        stats["shell_|n|"].append(int(b))
        stats["max_res"].append(float(np.abs(r).max()))
        stats["rms_res"].append(float(np.sqrt((r * r).mean())))
        stats["disp_min"].append(float(disp[m].min()))
        stats["disp_max"].append(float(disp[m].max()))
    # frozen-amplitude effect of the lattice dispersion: sample directions at |n| = 8, 16, 32, 48, 64
    bg = tr.Background("sr")
    amp = tr.DECKS["sr"]["hstar_mpl"]
    eff = {}
    for nn in (8, 16, 32, 48, 64):
        dirs = {"axis": (nn, 0, 0), "face": (round(nn / math.sqrt(2)), round(nn / math.sqrt(2)), 0),
                "diag": (round(nn / math.sqrt(3)),) * 3}
        for name, v in dirs.items():
            v = np.array(v, dtype=float)
            kk = float(np.linalg.norm(v))
            qq2v = float((tr.qq2_symbol(v * dx, ng) / dx**2).sum())
            Nn, h, g, W = sourced_system(bg, amp, kk, 8.0, qlat2=qq2v, Nout=np.array([8.0]))
            eff["n=%d_%s" % (nn, name)] = dict(k=kk, qq2_over_k2=qq2v / kk**2,
                                               frozen_ratio_minus_1=float(abs(g[-1]) / abs(W[-1] * h[-1]) - 1))
    return stats, eff


def figures(outdir, c1, c4, stats, eff):
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.2))
    ax = axs[0]
    for k, (x, e) in c1.items():
        ax.semilogy(x, np.maximum(e, 1e-17), label=r"$k=%g$" % k)
    ax.set_xlabel(r"$N - \ln k$  ($=-\ln(k/aH)$)")
    ax.set_ylabel(r"$|h-h_{\rm dS}|/|h_{\rm dS}|$")
    ax.set_title("R1 exact de Sitter")
    ax.legend(frameon=False, fontsize=8)
    ax = axs[1]
    for (case, k), (N, e) in c4.items():
        ax.semilogy(N, np.maximum(e, 1e-17), ls="-" if case == "sr" else "--",
                    label="%s, $|n|=%g$" % (case, k))
    ax.set_xlabel(r"$N - N_*$")
    ax.set_ylabel(r"$|h^> - W h|/\max|W h|$")
    ax.set_title("R4 split = paper's form")
    ax.legend(frameon=False, fontsize=7, ncol=2)
    ax = axs[2]
    s = np.array(stats["shell_|n|"])
    ax.semilogy(s, stats["max_res"], label=r"max $|\sum_a(q_{h,a}^2-q_{q,a}^2)\epsilon_{aa}|/k^2$")
    ax.semilogy(s, stats["rms_res"], label="rms of the same")
    ax.semilogy(s, np.maximum(np.abs(stats["disp_min"]), 1e-17), ls=":",
                label=r"max $|q_q^2/k^2-1|$ (dispersion)")
    for key, v in eff.items():
        nn = int(key.split("_")[0][2:])
        ax.semilogy([nn], [max(abs(v["frozen_ratio_minus_1"]), 1e-17)], "k.", ms=4)
    ax.semilogy([], [], "k.", label=r"frozen $|g/(Wh)|-1$ (sampled)")
    ax.set_xlabel(r"shell $|n|$ ($256^3$, nghost 4)")
    ax.set_title("R9 lattice")
    ax.legend(frameon=False, fontsize=6.5, loc="lower right")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_checks"))
    plt.close(fig)


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    res = {}
    res["R1"], c1 = r1_desitter()
    res["R2"] = r2_start()
    res["R3"] = r3_polarisations()
    res["R4"], c4 = r4_split()
    res["R5"] = r5_table1()
    stats, eff = r9_lattice()
    res["R9"] = dict(shells=stats, frozen=eff)
    figures(outdir, c1, c4, stats, eff)
    with open(os.path.join(outdir, "checks.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    # short summary on stdout
    for key in ("R1", "R2", "R3", "R4", "R5"):
        print(key, json.dumps(res[key])[:1500])
    print("R9 frozen", json.dumps(eff))
    print("R9 top shell", {k: v[-1] for k, v in stats.items()})


if __name__ == "__main__":
    main()
