#!/usr/bin/env python3
"""Figures of the NR measurement.

    fig_nr.py fig1 FIGDIR RESULTS_DIR tag[:label] ...     NR side of the left panel of Figure 1 (M1 amplitudes)
    fig_nr.py ens  FIGDIR PREFIX NAME                     one ensemble: spectra of the three variables, f_NL per
                                                          bin, time evolution, member histogram
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "analysis", "scripts"))
import figstyle as fs  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

VARS = (("zeta", r"$\zeta$ (reader)", fs.PAL["red"], "o"), ("zeta_S", r"$\zeta_{\rm S}$", fs.PAL["orange"], "s"),
        ("dphi", r"$-(H/\Pi)\,\delta\phi$", fs.PAL["green"], "^"))
FNL_DN = 5.0 / 12.0


def fig1(figdir, res, tags):
    cols = fs.series_colors(len(tags))
    fig, axs = plt.subplots(1, 3, figsize=(8, 3.1))
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.15, top=0.95, wspace=0.30)
    amps, fn = [], {v[0]: [] for v in VARS}
    feq = []
    for tag, c in zip(tags, cols):
        js = json.load(open(os.path.join(res, f"m1_p{tag}.json")))
        d = np.load(os.path.join(res, f"m1_p{tag}.npz"))
        ne = d["neff"]
        axs[0].plot(ne, d["calp_linear"], "--", color=c, lw=1.0)
        axs[0].errorbar(ne, d["calp_zeta"], yerr=d["calp_err_zeta"], fmt="o", ms=2.5, color=c, lw=0.8,
                        label=rf"$\mathcal{{P}}_{{\max}}={float(tag):g}$ ({js['members']})")
        r = np.array(js["variables"]["zeta"]["P_over_linear"])
        e = np.array(js["variables"]["zeta"]["P_over_linear_err"])
        axs[1].errorbar(ne * (1 + 0.015 * (tags.index(tag) - 1.5)), r, yerr=e, fmt="o", ms=2.5, color=c, lw=0.8)
        amps.append(float(tag))
        for v in VARS:
            a = js["variables"][v[0]]["amplitudes"]["peak"]
            fn[v[0]].append((a["local"], a["local_err"]))
        b = js["variables"]["zeta"]["fnl_bins"]["equil_peak"]
        feq.append((b["fnl"], b["err"]))
    axs[0].set_xscale("log")
    axs[0].set_yscale("log")
    axs[0].set_xlabel(r"$|n| = kL/2\pi$")
    axs[0].set_ylabel(r"$\mathcal{P}_\zeta(k)$ at $N_f$")
    axs[0].legend(fontsize=6.5, loc="lower center")
    axs[1].axhline(1.0, **fs.THIN, ls="--")
    axs[1].set_xscale("log")
    axs[1].set_xlabel(r"$|n|$")
    axs[1].set_ylabel(r"$\mathcal{P}_\zeta^{\rm NR}/\mathcal{P}^{\rm tree}$")
    amps = np.array(amps)
    for q, v in enumerate(VARS):
        y = np.array(fn[v[0]])
        axs[2].errorbar(amps * (1 + 0.06 * (q - 1)), y[:, 0], yerr=y[:, 1], fmt=v[3], ms=3.5, color=v[2], lw=1.0,
                        label=v[1])
    y = np.array(feq)
    axs[2].errorbar(amps * 1.12, y[:, 0], yerr=y[:, 1], fmt="o", ms=3.5, mfc="none", color="k", lw=0.8,
                    label=r"$\zeta$, equilateral bin at $k_p$")
    axs[2].axhline(FNL_DN, **fs.THIN, ls="--")
    axs[2].axhline(0.0, color="grey", lw=0.6, alpha=0.6)
    axs[2].text(amps[0] * 0.8, FNL_DN + 0.03, r"$5/12$ (one-patch $\delta N$ map)", fontsize=7)
    axs[2].set_xscale("log")
    axs[2].set_xlabel(r"$\mathcal{P}_{\max}$ (tree level)")
    axs[2].set_ylabel(r"$f_{\rm NL}^{\rm local}$, triangles with $k_p/2\leq k_i\leq 2k_p$")
    axs[2].legend(fontsize=6.5)
    fs.save(fig, os.path.join(figdir, "fig1_left_nr"))
    plt.close(fig)


def ens(figdir, prefix, name):
    js = json.load(open(prefix + ".json"))
    d = np.load(prefix + ".npz")
    ne = d["neff"]
    tri = d["tri"]
    fig, axs = plt.subplots(2, 2, figsize=(8, 6.4))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.95, wspace=0.26, hspace=0.26)
    ax = axs[0, 0]
    if "calp_linear" in d:
        ax.plot(ne, d["calp_linear"], "k--", lw=1.0, label="tree level (mode functions)")
    for v in VARS + (("zeta_1", r"$\zeta_1$ (first order)", "grey", "x"),):
        ax.errorbar(ne, d[f"calp_{v[0]}"], yerr=d[f"calp_err_{v[0]}"], fmt=v[3], ms=3, color=v[2], lw=0.8,
                    label=v[1])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel(r"$\mathcal{P}(k)$ at $N_f$")
    ax.legend(fontsize=7)
    ax = axs[0, 1]
    # f_NL of zeta per bin against the longest side, three families
    i, j, k = tri.T
    fam = {"equilateral": (i == j) & (j == k), "squeezed ($k_2\\geq3k_1$)": ne[j] >= 3 * ne[i],
           "folded ($k_3\\approx k_1+k_2$)": np.abs(ne[k] - ne[i] - ne[j]) <= 0.5}
    for (lab, m), c, mk in zip(fam.items(), (fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"]), "os^"):
        f, e = d["fnl_zeta"][m], d["fnl_err_zeta"][m]
        good = e < 1.0
        ax.errorbar(ne[k][m][good], f[good], yerr=e[good], fmt=mk, ms=3, color=c, lw=0.6, alpha=0.7, label=lab)
    ax.axhline(0.0, color="grey", lw=0.6)
    ax.set_xscale("log")
    ax.set_xlabel(r"longest side $|n_3|$")
    ax.set_ylabel(r"$\hat f_{\rm NL}$ of $\zeta$ per bin (error $<1$)")
    ax.set_ylim(-3, 4)
    ax.legend(fontsize=7)
    ax = axs[1, 0]
    if "t_calp" in d:
        lna = d["t_lna"]
        cs = fs.series_colors(4)
        shells = [q for q in (0, 1, 3, 7, min(len(ne) - 1, 11)) if q < len(ne)][:4]
        for q, c in zip(shells, cs):
            ax.semilogy(lna, d["t_calp"][:, 0, q], "-", color=c, marker="o", ms=2.5, label=rf"$|n|={ne[q]:.1f}$")
            ax.semilogy(lna, d["t_calp"][:, 2, q], ":", color=c, marker="x", ms=2.5)
        ax.set_xlabel(r"$N-N_*$")
        ax.set_ylabel(r"$\mathcal{P}(k,N)$: $\zeta_{\rm S}$ (solid), $\zeta_1$ (dotted)")
        ax.legend(fontsize=7)
    ax = axs[1, 1]
    for v in VARS:
        a = d[f"fnl_peak_members_{v[0]}"]
        ax.hist(a, bins=16, histtype="step", color=v[2],
                label=f"{v[1]}: {a.mean():+.3f}$\\pm${a.std(ddof=1) / np.sqrt(len(a)):.3f}")
    ax.set_xlabel(r"$\hat f_{\rm NL}^{\rm local}$ (peak bins), per member")
    ax.set_ylabel("members")
    ax.legend(fontsize=7)
    fig.suptitle(f"{name}: {js['members']} plain members, {js['n']}$^3$", fontsize=10, y=0.99)
    fs.save(fig, os.path.join(figdir, f"fig_ens_{name}"))
    plt.close(fig)


if __name__ == "__main__":
    fs.use_style()
    os.makedirs(sys.argv[2], exist_ok=True)
    if sys.argv[1] == "fig1":
        fig1(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        ens(sys.argv[2], sys.argv[3], sys.argv[4])
