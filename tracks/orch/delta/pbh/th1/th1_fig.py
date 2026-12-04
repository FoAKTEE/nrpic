#!/usr/bin/env python3
"""Figures of TH-1 from the files of th1_compare.py.

    th1_fig.py fig1   OUT.png CMP.npz [title]          prototype of the left panel of Figure 1
    th1_fig.py fields OUT.png CMP.npz [title]          dphi, zeta_S, dK against N
    th1_fig.py sweep  OUT.png LABEL=CMP.npz ...        paired residual against the amplitude
"""
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402

COL = ["#1b6ca8", "#d1495b", "#2e933c", "#8a4fbf", "#e08a00", "#444444"]
LAB = dict(zeta1=r"$\zeta_1=\zeta_{\rm S}-(H/\Pi)\delta\phi$", phi=r"$\delta\phi$",
           zetaS=r"$\zeta_{\rm S}$", K=r"$\delta K$", reader=r"reader $\zeta$", Pi=r"$\delta\Pi$")


def pick_bins(nb):
    c = [0, 1, 3, 7, 15, 31]
    return [b for b in c if b < nb]


def usr_span(ax, d):
    n = d["ln_a"]
    m = d["eps2"] > 3.0
    if m.any():
        ax.axvspan(n[m][0], n[m][-1], color="0.92", zorder=0)


def fig1(out, fn, title=""):
    d = np.load(fn)
    n = d["ln_a"]
    M = len(d["seeds"])
    cnt = d["count"]
    nb = cnt.size
    bins = pick_bins(nb)
    fig = plt.figure(figsize=(12.5, 8.2))
    gs = fig.add_gridspec(3, 2, height_ratios=[3, 1.25, 1.25], hspace=0.07, wspace=0.2)
    a0, a1, a2 = (fig.add_subplot(gs[i, 0]) for i in range(3))
    b0, b1, b2 = (fig.add_subplot(gs[i, 1]) for i in range(3))
    k = "zeta1"
    for c, b in zip(COL, bins):
        th, sd = d[k + "_th_mean"][:, b], d[k + "_th_sd1"][:, b]/np.sqrt(M)
        mean, sem = d[k + "_ens_mean"][:, b], d[k + "_ens_sem"][:, b]
        a0.semilogy(n, th, "-", color=c, lw=1.3)
        a0.fill_between(n, np.maximum(th - sd, th*1e-3), th + sd, color=c, alpha=0.18, lw=0)
        a0.errorbar(n, mean, yerr=sem, fmt="o", ms=2.8, color=c, lw=0.8,
                    label=f"$|n|={b+1}$ ({int(cnt[b])} modes)")
        a1.fill_between(n, 1 - sd/th, 1 + sd/th, color=c, alpha=0.15, lw=0)
        a1.errorbar(n + 0.012*(bins.index(b) - 2), mean/th, yerr=sem/th, fmt="o", ms=2.5, color=c, lw=0.7)
        a1.plot(n, d[k + "_ratio"][:, b], "-", color=c, lw=0.9)
        a2.semilogy(n[1:], np.maximum(d[k + "_resid"][1:, b], 1e-9), "-", color=c, lw=1.1)
        if "reader_resid" in d and d["reader_resid"].shape[0]:
            a2.semilogy([n[-1]], [d["reader_resid"][-1, b]], "s", mfc="none", color=c, ms=5)
    for a in (a0, a1, a2):
        usr_span(a, d)
    hi = np.nanmax(d[k + "_th_mean"][:, bins])
    a0.set_ylim(hi*1e-9, hi*8)
    a1.tick_params(labelbottom=False)
    a2.set_ylabel(r"$|c_{\rm NR}-c_{\rm lin}|/|c_{\rm lin}|$")
    a2.set_ylim(1e-6, 1.0)
    a2.set_xlabel(r"$N-N_*$   (grey: $\epsilon_2>3$; lines: $\zeta_1$ on the NR slice; squares: full reader at $N_f$)")
    a0.set_ylabel(r"$\Delta^2_{\zeta}(k,N)$")
    a0.legend(fontsize=7.5, loc="lower right", ncol=2, title="linear theory (lines, band = estimator s.e.)\nNR ensemble (points)", title_fontsize=7.5)
    a0.set_title(f"{title}  {M} members" if title else f"{M} members", fontsize=10)
    a0.tick_params(labelbottom=False)
    a1.axhline(1.0, color="k", lw=0.6)
    a1.set_ylim(0.5, 1.5)
    a1.set_ylabel("NR / linear")
    a1.text(0.99, 0.06, "thin lines: paired ratio (same draws)", transform=a1.transAxes, ha="right", fontsize=7)
    # right: the spectrum at chosen times
    q = np.arange(1, nb + 1)
    eps2 = d["eps2"]
    m = eps2 > 3.0
    its = [0, len(n) - 1]
    if m.any():
        i0, i1 = np.nonzero(m)[0][[0, -1]]
        its = sorted(set([0, int(i0), int((i0 + i1)//2), int(i1), len(n) - 1]))
    else:
        its = sorted(set(np.linspace(0, len(n) - 1, 5).astype(int)))
    for c, it in zip(COL, its):
        th, sd = d[k + "_th_mean"][it], d[k + "_th_sd1"][it]/np.sqrt(M)
        mean, sem = d[k + "_ens_mean"][it], d[k + "_ens_sem"][it]
        ok = th > 0
        b0.loglog(q[ok], th[ok], "-", color=c, lw=1.2, label=f"$N-N_*={n[it]:.2f}$")
        b0.fill_between(q[ok], (th - sd)[ok], (th + sd)[ok], color=c, alpha=0.18, lw=0)
        b0.errorbar(q[ok], mean[ok], yerr=sem[ok], fmt="o", ms=2.8, color=c, lw=0.8)
        if it == its[-1]:
            b1.fill_between(q[ok], (1 - sd/th)[ok], (1 + sd/th)[ok], color=c, alpha=0.18, lw=0)
            b1.errorbar(q[ok], (mean/th)[ok], yerr=(sem/th)[ok], fmt="o", ms=2.8, color=c, lw=0.8)
            b1.semilogx(q[ok], d[k + "_ratio"][it][ok], "-", color=c, lw=0.9)
    if "reader_th_mean" in d and d["reader_th_mean"].shape[0]:
        th, mean, sem = d["reader_th_mean"][-1], d["reader_ens_mean"][-1], d["reader_ens_sem"][-1]
        b0.errorbar(q*1.04, mean, yerr=sem, fmt="s", ms=3.2, mfc="none", color="k", lw=0.8,
                    label=r"full reader $\zeta$ at $N_f$ (NR)")
        b0.loglog(q, th, "k:", lw=1.0, label=r"first-order reader (theory)")
        b1.errorbar(q*1.04, mean/th, yerr=sem/th, fmt="s", ms=3.2, mfc="none", color="k", lw=0.8)
    b0.set_ylabel(r"$\Delta^2_\zeta(k)$")
    b0.legend(fontsize=7.5, loc="best")
    b0.tick_params(labelbottom=False)
    b1.axhline(1.0, color="k", lw=0.6)
    b1.set_ylim(0.5, 1.5)
    b1.set_ylabel(r"NR / linear at $N_f$")
    b1.tick_params(labelbottom=False)
    b2.loglog(q, np.maximum(d[k + "_resid"][-1], 1e-9), "o-", color=COL[3], ms=3, lw=1.0, label=r"$\zeta_1$ (state on the NR slice)")
    if "reader_resid" in d and d["reader_resid"].shape[0]:
        b2.loglog(q, d["reader_resid"][-1], "ks-", mfc="none", ms=3.5, lw=1.0, label=r"full reader $\zeta$")
        b2.loglog(q, np.abs(d["reader_ratio"][-1] - 1), "k:", lw=1.0, label=r"full reader: $|$power ratio$-1|$")
    b2.set_ylim(1e-6, 1.0)
    b2.legend(fontsize=7, loc="lower right")
    b2.set_xlabel(r"$|n| = kL/2\pi$")
    b2.set_ylabel(r"departure from R0 at $N_f$")
    hi = np.nanmax(d[k + "_th_mean"][-1])
    b0.set_ylim(hi*1e-9, hi*8)
    for b_ in (b0, b1, b2):
        b_.set_xlim(0.8, nb*1.25)
    fig.savefig(out, dpi=140, bbox_inches="tight")
    if out.endswith(".png"):
        fig.savefig(out[:-4] + ".pdf", bbox_inches="tight")


def fields(out, fn, title=""):
    d = np.load(fn)
    n = d["ln_a"]
    M = len(d["seeds"])
    cnt = d["count"]
    bins = pick_bins(cnt.size)
    fig, axs = plt.subplots(2, 4, figsize=(16, 6.2), sharex=True,
                            gridspec_kw=dict(height_ratios=[3, 1.3], hspace=0.06))
    for j, k in enumerate(("phi", "zetaS", "K", "zeta1")):
        a0, a1 = axs[0, j], axs[1, j]
        for c, b in zip(COL, bins):
            th, sd = d[k + "_th_mean"][:, b], d[k + "_th_sd1"][:, b]/np.sqrt(M)
            mean, sem = d[k + "_ens_mean"][:, b], d[k + "_ens_sem"][:, b]
            a0.semilogy(n, th, "-", color=c, lw=1.2)
            a0.errorbar(n, mean, yerr=sem, fmt="o", ms=2.5, color=c, lw=0.7, label=f"$|n|={b+1}$")
            a1.semilogy(n[1:], np.maximum(d[k + "_resid"][1:, b], 1e-9), "-", color=c, lw=1.0)
        usr_span(a0, d)
        usr_span(a1, d)
        a0.set_title(LAB[k] + (f"  ({title})" if title and j == 0 else ""), fontsize=10)
        a1.set_xlabel(r"$N-N_*$")
        lo = np.nanmin(d[k + "_th_mean"][1:, bins])
        hi = np.nanmax(d[k + "_th_mean"][:, bins])
        a0.set_ylim(max(lo*0.3, hi*1e-14), hi*5)
    axs[0, 0].set_ylabel(r"$\Delta^2_X(k,N)$: theory (lines), NR (points)")
    axs[1, 0].set_ylabel(r"paired residual $|c_{\rm NR}-c_{\rm lin}|/|c_{\rm lin}|$")
    axs[0, 0].legend(fontsize=7.5)
    fig.savefig(out, dpi=130, bbox_inches="tight")


def sweep(out, items):
    lab, files = zip(*[x.split("=", 1) for x in items])
    ds = [np.load(f) for f in files]
    sc = np.array([float(d["scales"][0]) for d in ds])
    o = np.argsort(sc)
    ds, sc, lab = [ds[i] for i in o], sc[o], [lab[i] for i in o]
    n = ds[0]["ln_a"]
    nb = ds[0]["count"].size
    bins = pick_bins(nb)
    fig, axs = plt.subplots(1, 3, figsize=(15.5, 4.3))
    cm = plt.get_cmap("viridis")
    for i, d in enumerate(ds):
        c = cm(i/max(len(ds) - 1, 1))
        b = min(3, nb - 1)
        axs[0].semilogy(n[1:], np.maximum(d["zeta1_resid"][1:, b], 1e-9), "-", color=c, label=f"scale {sc[i]:g}")
        axs[0].semilogy(n[1:], np.maximum(d["phi_resid"][1:, b], 1e-9), ":", color=c)
    usr_span(axs[0], ds[0])
    axs[0].set_xlabel(r"$N-N_*$")
    axs[0].set_ylabel(r"paired residual, bin $|n|=%d$" % (min(3, nb - 1) + 1))
    axs[0].set_title(r"solid $\zeta_1$, dotted $\delta\phi$", fontsize=10)
    axs[0].legend(fontsize=7)
    for cc, b in zip(COL, bins):
        y = np.array([d["zeta1_resid"][-1, b] for d in ds])
        axs[1].loglog(sc, y, "o-", color=cc, label=f"$|n|={b+1}$")
        if all("reader_resid" in d and d["reader_resid"].shape[0] for d in ds):
            y = np.array([d["reader_resid"][-1, b] for d in ds])
            axs[1].loglog(sc, y, "s--", mfc="none", color=cc)
    mid = sc[len(sc)//2]
    axs[1].set_title(r"per bin at $N_f$: solid $\zeta_1$ (state), dashed full reader", fontsize=10)
    axs[1].axhline(0.1, color="0.5", lw=0.6)
    axs[1].set_xlabel("noise_mode_scale (amplitude)")
    axs[1].set_ylabel(r"paired residual at $N_f$")
    axs[1].legend(fontsize=7)
    sty = {"zeta1": ("o-", COL[0], r"$\zeta_1$"), "phi": ("x:", COL[0], r"$\delta\phi$"),
           "reader": ("s-", "k", r"full reader $\zeta$"), "zetaS": ("^-", COL[1], r"$\zeta_{\rm S}$"),
           "K": ("v-", COL[2], r"$\delta K$")}
    for k, (m, cc, l) in sty.items():
        key = k + "_tot_resid"
        if not all(key in d and np.size(d[key]) for d in ds):
            continue
        y = np.array([np.atleast_1d(d[key])[-1] for d in ds])
        axs[2].loglog(sc, y, m, color=cc, mfc="none", label=l)
    if all("reader_tot_ratio" in d and np.size(d["reader_tot_ratio"]) for d in ds):
        y = np.array([abs(np.atleast_1d(d["reader_tot_ratio"])[-1] - 1) for d in ds])
        axs[2].loglog(sc, y, "k:", label=r"full reader: $|$power ratio$-1|$")
        yr = np.array([np.atleast_1d(d["reader_tot_resid"])[-1] for d in ds])
        axs[2].loglog(sc, yr[-1]*sc/sc[-1], "--", color="0.5", lw=0.7, label=r"$\propto$ scale")
        axs[2].loglog(sc, y[-1]*(sc/sc[-1])**2, "-.", color="0.5", lw=0.7, label=r"$\propto$ scale$^2$")
    axs[2].set_title(r"all bins at $N_f$", fontsize=10)
    axs[2].set_xlabel("noise_mode_scale (amplitude)")
    axs[2].set_ylabel(r"paired residual at $N_f$")
    axs[2].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out, dpi=130)


if __name__ == "__main__":
    cmd, out = sys.argv[1], sys.argv[2]
    if cmd == "fig1":
        fig1(out, sys.argv[3], " ".join(sys.argv[4:]))
    elif cmd == "fields":
        fields(out, sys.argv[3], " ".join(sys.argv[4:]))
    elif cmd == "sweep":
        sweep(out, sys.argv[3:])
