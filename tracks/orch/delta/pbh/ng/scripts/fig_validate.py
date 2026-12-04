#!/usr/bin/env python3
"""Figures of the synthetic validation and of the member counts.

    fig_validate.py RESULTS_DIR FIG_DIR [case[@RUNDIR] ...] [counts@RUNDIR]     (cases as in validate.py)
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "analysis", "scripts"))
import common as C  # noqa: E402
import estimators as E  # noqa: E402
import figstyle as fs  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def one_case(res, figdir, case):
    tag = case.replace(":", "_")
    d = np.load(os.path.join(res, f"validate_{tag}.npz"))
    js = json.load(open(os.path.join(res, f"validate_{tag}.json")))
    model = "m1" if case.startswith("m1") else "m0"
    kp = 4.0 if model == "m1" else 8.0
    grid = C.grid_for(model, js["n"])
    true = grid.model(d["p_input"])
    fnls = list(d["fnl"])
    nmem = d["bisum"].shape[1]
    L3 = grid.box ** 3
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"]]
    fig, axs = plt.subplots(2, 2, figsize=(8, 6.4))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.95, wspace=0.26, hspace=0.28)
    ax = axs[0, 0]
    for q, f in enumerate(fnls):
        r = js["per_fnl"][q]
        ax.errorbar(grid.neff * (1 + 0.02 * (q - 1)), r["P_ratio"], yerr=r["P_ratio_err"], fmt="o", ms=3,
                    color=cols[q], label=rf"$f_{{\rm NL}}={f:g}$", lw=1.0)
    ax.axhline(1.0, **fs.THIN, ls="--")
    ax.set_xscale("log")
    ax.set_xlabel(r"shell $|n|$")
    ax.set_ylabel(r"$\hat P/P_{\rm input}$")
    ax.set_ylim(0.9, max(1.3, 1.05 * max(np.max(r["P_ratio"]) for r in js["per_fnl"])))
    ax.legend()
    ax = axs[0, 1]
    bh = d["bisum"][0] / (L3 * grid.ntri)
    ratio = bh.var(0, ddof=1) / true["var"]
    sym = grid.sym
    for s, c, lab in ((1.0, fs.PAL["blue"], "three shells"), (2.0, fs.PAL["red"], "two equal"),
                      (6.0, "k", "all equal")):
        m = sym == s
        ax.plot(grid.ntri[m], ratio[m], "o", ms=3 if s < 6 else 4, color=c, label=lab, alpha=0.6 if s < 6 else 1)
    ax.axhline(1.0, **fs.THIN, ls="--")
    e = np.sqrt(2.0 / (nmem - 1))
    ax.axhspan(1 - 3 * e, 1 + 3 * e, color="grey", alpha=0.15, lw=0)
    ax.set_xscale("log")
    ax.set_xlabel(r"closed triangles in the bin, $N_\triangle$")
    ax.set_ylabel(r"Var$\,\hat B$ / $[s L^3\langle P_1P_2P_3\rangle/N_\triangle]$, Gaussian")
    ax.legend()
    ax = axs[1, 0]
    order = np.lexsort((grid.tri[:, 2], grid.tri[:, 1], grid.tri[:, 0]))
    x = np.arange(len(order))
    for q, f in enumerate(fnls):
        fb = (d["bisum"][q] / (L3 * grid.ntri)) / true["t_local"]
        m_, e_ = fb.mean(0), fb.std(0, ddof=1) / np.sqrt(nmem)
        good = e_[order] < 0.5 * max(1.0, abs(f)) + 0.25
        ax.errorbar(x[good], m_[order][good], yerr=e_[order][good], fmt=".", ms=2, lw=0.5, color=cols[q], alpha=0.7)
        ax.axhline(f, color=cols[q], lw=1.0, ls="--")
    ax.set_xlabel(r"triangle bin (ordered by $k_1\leq k_2\leq k_3$; bins with small error only)")
    ax.set_ylabel(r"$\hat f_{\rm NL}$ per bin (mean of %d members)" % nmem)
    ax.set_ylim(-1.5, 4.5)
    ax = axs[1, 1]
    selp = grid.select("range", lo=0.5 * kp, hi=2.0 * kp)
    for q, f in enumerate(fnls):
        bh = d["bisum"][q] / (L3 * grid.ntri)
        am, s1 = E.template_amplitude(bh, true["t_local"], true["var"], selp)
        ax.hist(am - f, bins=30, histtype="step", color=cols[q], density=True,
                label=rf"$f_{{\rm NL}}={f:g}$: {am.mean():.3f}$\pm${am.std(ddof=1) / np.sqrt(nmem):.3f}")
    xx = np.linspace(-4 * s1, 4 * s1, 200)
    ax.plot(xx, np.exp(-0.5 * (xx / s1) ** 2) / np.sqrt(2 * np.pi) / s1, "k--", lw=1.0,
            label=rf"Gaussian $\sigma_1={s1:.3f}$")
    ax.set_xlabel(r"$\hat f_{\rm NL}^{\rm local}$(peak bins) $-$ input, per member")
    ax.set_ylabel("density")
    ax.legend(fontsize=7, ncol=1)
    fig.suptitle(f"synthetic validation, {case}, {nmem} members, {js['n']}$^3$", fontsize=10, y=0.99)
    fs.save(fig, os.path.join(figdir, f"fig_validate_{tag}"))
    plt.close(fig)


def counts_fig(res, figdir):
    p = os.path.join(res, "counts.json")
    if not os.path.exists(p):
        return
    js = json.load(open(p))["cases"]
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.4))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.15, top=0.93, wspace=0.28)
    amps = [float(t) for t in C.M1_AMPS]
    for sel, c, lab in (("peak", fs.PAL["red"], r"peak bins ($k_p/2\leq k\leq 2k_p$)"),
                        ("peak_equil_bin", fs.PAL["blue"], "equilateral bin at $k_p$"),
                        ("all", fs.PAL["green"], "all bins")):
        for n, ls in ((128, "-"), (256, "--")):
            y = [js[f"m1:{t}:{n}"]["sigma1"][sel]["local"] for t in C.M1_AMPS]
            axs[0].loglog(amps, y, ls, color=c, marker="o", ms=3, label=lab if n == 128 else None)
            if sel != "all" and n == 128:
                for tgt, l2 in (("0.1", "-"), ("0.3", ":")):
                    m = [js[f"m1:{t}:{n}"]["members"][f"{sel}:{tgt}"]["members"] for t in C.M1_AMPS]
                    axs[1].loglog(amps, m, l2, color=c, marker="o", ms=3,
                                  label=rf"$\sigma(f_{{\rm NL}})={tgt}$" if sel == "peak" else None)
    axs[0].set_xlabel(r"$\mathcal{P}_{\max}$")
    axs[0].set_ylabel(r"one-member $\sigma_1(f_{\rm NL}^{\rm local})$, Gaussian")
    axs[0].set_ylim(2e-3, 60)
    axs[0].legend(fontsize=7, loc="upper right", title=r"solid: $128^3$ band; dashed: $256^3$ band", title_fontsize=7)
    axs[1].set_xlabel(r"$\mathcal{P}_{\max}$")
    axs[1].set_ylabel("plain members")
    axs[1].legend(fontsize=7)
    fs.save(fig, os.path.join(figdir, "fig_counts"))
    plt.close(fig)


if __name__ == "__main__":
    res, figdir = sys.argv[1:3]
    fs.use_style()
    os.makedirs(figdir, exist_ok=True)
    for arg in (sys.argv[3:] or ["m1:1e-2"]):          # case or case@directory-of-its-run
        case, _, d = arg.partition("@")
        if case == "counts":
            counts_fig(d or res, figdir)
        else:
            one_case(d or res, figdir, case)
