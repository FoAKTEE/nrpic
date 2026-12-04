"""One figure per module from the cached cases (PBH_CASE_CACHE). Usage: make_figures.py OUTDIR"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import figstyle as fs
import cases
import peaks as pk

fs.use_style()
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
B, R, Y, G, O = fs.SERIES


def fig_compaction():
    a = cases.ta1(64, 4, 500)
    b = cases.ta1(64, 2, 500)
    t2 = cases.ta2(64, 4)
    t3 = cases.ta3(64)
    fig, ax = plt.subplots(2, 2, figsize=(8, 6))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.95, wspace=0.28, hspace=0.3)
    p = ax[0, 0]
    for key, lab, col in (("c", r"$C$", R), ("cl", r"$C_l$", O), ("cbl", r"$\bar C_l$", G)):
        p.plot(a["r_over_s"], a[key + "_exact"], color="k", ls="--", lw=1.5)
        p.plot(a["r_over_s"][::2], a[key][::2], "o", ms=3.5, color=col, label=lab + " lattice")
    p.plot([], [], color="k", ls="--", label="exact")
    p.set_xlabel(r"$r/s$"); p.set_ylabel("compaction"); p.legend(ncol=2, fontsize=8, loc="upper center")
    p.set_ylim(top=1.45 * p.get_ylim()[1])
    p.set_title(r"T-a1: Gaussian $\zeta$, $\mu=0.5$, $64^3$, $s=4$ cells")
    p = ax[0, 1]
    for r, lab, col in ((a, "s = 4 cells", B), (b, "s = 2 cells", R)):
        p.semilogy(r["r_over_s"], np.abs(r["c"] - r["c_exact"]) + 1e-18, color=col, label=lab)
    p.axhline(1e-6, **fs.GUIDE); p.text(0.4, 2e-6, "criterion", fontsize=8)
    p.set_xlabel(r"$r/s$"); p.set_ylabel(r"$|C - C_{\rm exact}|$"); p.legend(); p.set_ylim(1e-17, 1e-4)
    p.set_title("T-a1: error, centre off the lattice")
    p = ax[1, 0]
    p.plot(t2["mu"], t2["cl_exact"], **fs.GUIDE); p.plot(t2["mu"], t2["c_exact"], **fs.GUIDE)
    p.plot(t2["mu"], t2["cl"], "o", ms=3.5, color=O, label=r"$C_l(r_m)$")
    p.plot(t2["mu"], t2["c"], "o", ms=3.5, color=R, label=r"$C(r_m)$")
    p.axvline(np.e / 2, **fs.MASK_LINE); p.axhline(4 / 3, **fs.MASK_LINE); p.axhline(2 / 3, **fs.MASK_LINE)
    p.text(np.e / 2 + 0.03, 0.05, "type II", fontsize=8)
    p.set_xlabel(r"amplitude $\mu$"); p.set_ylabel(r"at $r_m=\sqrt{2}s$"); p.legend()
    p.set_title("T-a2: scan through type II")
    p = ax[1, 1]
    for i, (lab, col) in enumerate(((r"$j_0$", B), (r"$G$", O), (r"$\bar G$", G))):
        p.plot(t3["y"], t3["kern_exact"][i], color="k", ls="--")
        p.plot(t3["y"][::2], t3["kern_num"][i][::2], "o", ms=3.5, color=col, label=lab)
    p.set_xlabel(r"$kr$"); p.set_ylabel("kernel"); p.legend(ncol=3)
    p.set_title("T-a3: plane wave, profile route")
    fs.save(fig, os.path.join(OUT, "fig_compaction"))


def fig_ricci():
    a, b, t = cases.ta4(64, 4), cases.ta4(128, 4), cases.ta4_tensor(64)
    fig, ax = plt.subplots(1, 3, figsize=(8, 3))
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.16, top=0.9, wspace=0.36)
    p = ax[0]
    p.plot(b["r_over_s"], b["c_exact"], **fs.GUIDE, label="exact (2.3)")
    p.plot(a["r_over_s"], a["c_r"], "o", ms=3.5, color=R, label=r"$C_R$ (2.5), $64^3$")
    p.plot(a["r_over_s"], a["c_w"], "x", ms=4, color=B, label=r"$C_W$ (13.4), $64^3$")
    p.set_xlabel(r"$r/s$"); p.set_ylabel("C"); p.legend(fontsize=8)
    p = ax[1]
    for r, sc, ls, lab in ((a, 1.0, "-", r"$64^3$"), (b, 16.0, "--", r"$16\times 128^3$")):
        p.semilogy(r["r_over_s"][1:], sc * np.abs(r["c_r"] - r["c_spec"])[1:], color=R, ls=ls, label=r"$C_R$ " + lab)
        p.semilogy(r["r_over_s"][1:], sc * np.abs(r["c_w"] - r["c_spec"])[1:], color=B, ls=ls, label=r"$C_W$ " + lab)
    p.set_xlabel(r"$r/s$"); p.set_ylabel("|difference from spectral C|"); p.legend(fontsize=7); p.set_ylim(1e-7, 1e-2)
    p.set_title("T-a4: fourth order", fontsize=10)
    p = ax[2]
    p.plot(t["eps"], np.abs(t["dcr_rm"]), "o-", color=R, label=r"$|C_R-C|$")
    p.plot(t["eps"], np.abs(t["dcw_rm"] - t["dcw_rm"][0]), "x-", color=B, label=r"$|C_W-C|$ minus its value at 0")
    p.set_xlabel("TT amplitude"); p.set_ylabel(r"at $r=\sqrt{2}s$"); p.legend(fontsize=7); p.set_yscale("log")
    p.set_title("tensor diagnostic", fontsize=10)
    fs.save(fig, os.path.join(OUT, "fig_ricci_compaction"))


def fig_peaks():
    f, c = cases.ta6(128, 16, 48), cases.ta6(64, 16, 48)
    nu = np.linspace(-1.0, 4.2, 60)
    vol = (2 * np.pi) ** 3
    rstar = f["rstar_cells"] * 2 * np.pi / 128
    th = np.array([pk.bbks_cumulative(v, f["gamma"], rstar) for v in nu]) * vol
    fig, ax = plt.subplots(2, 1, figsize=(4, 5), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
    fig.subplots_adjust(left=0.17, right=0.97, bottom=0.1, top=0.94, hspace=0.05)
    x = f["nus"][1:]
    ax[0].semilogy(nu, th, **fs.GUIDE, label="Bardeen et al.")
    ax[0].errorbar(x, f["mean"][1:], 3 * f["se"][1:], fmt="o", ms=4, color=R, label=r"$128^3$ (8 cells per wavelength)")
    ax[0].errorbar(x + 0.06, c["mean"][1:], 3 * c["se"][1:], fmt="s", ms=4, color=B, label=r"$64^3$ (4 cells)")
    ax[0].set_ylabel(r"maxima above $\nu$ per box"); ax[0].legend(fontsize=8)
    ax[0].set_title(r"T-a6: maxima of $\bar C_l(x;r_0)$, 48 fields ($3\sigma$ bars)", fontsize=10)
    ax[1].axhline(1.0, **fs.GUIDE)
    ax[1].errorbar(x, f["mean"][1:] / f["theory"][1:], 3 * f["se"][1:] / f["theory"][1:], fmt="o", ms=4, color=R)
    ax[1].errorbar(x + 0.06, c["mean"][1:] / c["theory"][1:], 3 * c["se"][1:] / c["theory"][1:], fmt="s", ms=4, color=B)
    ax[1].set_xlabel(r"$\nu$"); ax[1].set_ylabel("count / theory"); ax[1].set_ylim(0.7, 1.15)
    fs.save(fig, os.path.join(OUT, "fig_peaks"))


def fig_threshold():
    r = cases.ta7()
    fig, ax = plt.subplots(figsize=(4, 3))
    fig.subplots_adjust(left=0.16, right=0.97, bottom=0.16, top=0.9)
    ax.semilogx(r["q"], r["delta_c"], color=R, label=r"$\delta_c(q)$, series form [TO VERIFY K5]")
    ax.axhline(0.4, **fs.GUIDE); ax.axhline(2 / 3, **fs.GUIDE)
    ax.text(30, 0.41, "2/5", fontsize=8); ax.text(1.2e-3, 0.645, "2/3", fontsize=8)
    ax.set_xlabel("q"); ax.set_ylabel(r"$\delta_c$"); ax.legend(fontsize=8, loc="center left")
    ax.set_title("T-a7: limits of the shell threshold", fontsize=10)
    fs.save(fig, os.path.join(OUT, "fig_threshold"))


def fig_weights():
    fig, ax = plt.subplots(1, 3, figsize=(8, 3.2))
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.16, top=0.9, wspace=0.34)
    p = ax[0]
    for n, mk, off in ((64, "o", -0.08), (128, "s", 0.08)):
        r = cases.i0(n, 320)
        rows = r["W"]["rows"]
        nu = np.array([w["nu"] for w in rows])
        p.errorbar(nu + off, [w["est"] / w["exact"] for w in rows], [3 * w["se"] / w["exact"] for w in rows], fmt=mk,
                   ms=4, color=R, label=rf"mixture weight, ${n}^3$")
        p.errorbar(nu + off + 0.25, [r[f"F{int(v)}"]["rows"][0]["est"] / r[f"F{int(v)}"]["rows"][0]["exact"] for v in nu],
                   [3 * r[f"F{int(v)}"]["rows"][0]["se"] / r[f"F{int(v)}"]["rows"][0]["exact"] for v in nu], fmt=mk, ms=4,
                   color=G, mfc="none", label=rf"focused strata, ${n}^3$")
    p.axhline(1.0, **fs.GUIDE)
    p.set_xlabel(r"threshold $\nu$"); p.set_ylabel(r"estimate / $N_x Q(\nu)$"); p.legend(fontsize=7)
    p.set_title(r"I0: 320 fields, $3\sigma$ bars", fontsize=10); p.set_ylim(0.4, 1.9)
    p = ax[1]
    for n, mk in ((64, "o"), (128, "s")):
        rows = cases.i0(n, 320)["W"]["rows"]
        nu = np.array([w["nu"] for w in rows])
        p.semilogy(nu, [w["est"] / w["exact"] for w in rows], mk, ms=4, color=R, label=rf"mixture, ${n}^3$")
        p.semilogy(nu, [max(w["plain_ratio"], 1e-7) for w in rows], mk, ms=4, color=B, label=rf"plain $\phi/g(\nu_0)$, ${n}^3$")
    p.axhline(1.0, **fs.GUIDE)
    p.set_xlabel(r"threshold $\nu$"); p.set_ylabel(r"estimate / $N_x Q(\nu)$"); p.legend(fontsize=7)
    p.set_title("the plain weight: silent bias", fontsize=10)
    p = ax[2]
    w = cases.i0(128, 320)["W"]
    cond = ~np.isnan(w["nu_t"])
    p.semilogy(w["nu_t"][cond], w["w"][cond], ".", ms=3, color=R, label="mixture weight")
    p.semilogy(w["nu_t"][cond], w["w_plain"][cond], ".", ms=3, color=B, label="plain weight")
    x = np.linspace(3, 10, 50)
    p.semilogy(x, 128 ** 3 * 8 * np.exp(-0.5 * x * x) / np.sqrt(2 * np.pi), **fs.GUIDE, label=r"bound $N_x\phi/g$")
    p.set_xlabel(r"target $\nu_t$"); p.set_ylabel("weight"); p.legend(fontsize=7)
    p.set_title(r"280 conditioned, $128^3$", fontsize=10)
    fs.save(fig, os.path.join(OUT, "fig_weights"))


def fig_abundance():
    r = cases.ta8(200)
    v16, v64 = cases.ta8v(200, 16), cases.ta8v(200, 64)
    from scipy.special import ndtr
    fig, ax = plt.subplots(1, 3, figsize=(8, 3.2))
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.16, top=0.9, wspace=0.32)
    p = ax[0]
    x = np.linspace(6.5, 9.5, 200)
    for row, col in zip(r["rows"], (B, R, G)):
        c = row["curve"]
        ok = c["n"] > 0
        p.plot(x, ndtr((x - 8.0) / row["w_c"]), color=col, lw=1.0)
        p.errorbar(c["nu"][ok], c["p"][ok], [np.clip(c["p"][ok] - c["lo"][ok], 0, None), np.clip(c["hi"][ok] - c["p"][ok], 0, None)],
                   fmt="o", ms=3, color=col, label=rf"$w_c={row['w_c']}$")
    p.set_xlim(6.5, 9.5); p.set_xlabel(r"$\nu_t$"); p.set_ylabel(r"$p_{\rm coll}$"); p.legend(fontsize=8)
    p.set_title("T-a8: synthetic sigmoid, one seed", fontsize=10)
    p = ax[1]
    bins = np.linspace(-1.5, 1.0, 41)
    for row, col in zip(r["rows"], (B, R, G)):
        e = row["rep_ests"] / row["exact"]
        p.hist(np.log10(e[e > 0]), bins=bins, histtype="step", color=col, lw=1.5, label=rf"$w_c={row['w_c']}$")
        p.axvline(np.log10(row["beta"] / row["exact"]), color=col, lw=1.0, ls=":")
    p.axvline(0.0, **fs.GUIDE)
    p.set_xlabel(r"$\log_{10}$(estimate / exact)"); p.set_ylabel("replicas of 200"); p.legend(fontsize=8)
    p.set_title(r"6 unit strata $\times$ 32 (dotted: the fixed seed)", fontsize=9)
    p = ax[2]
    wc = [row["w_c"] for row in r["rows"]]
    p.plot(wc, [row["rep_cover3"] for row in r["rows"]], "o-", color=R, label=r"unit strata, 192 members")
    p.plot(wc, [row["rep_cover3"] for row in v16["rows"]], "s-", color=B, label=r"width 0.25, 192 members")
    p.plot(wc, [row["rep_cover3"] for row in v64["rows"]], "^-", color=G, label=r"width 0.25, 768 members")
    p.axhline(0.997, **fs.GUIDE)
    p.set_xlabel(r"$w_c$"); p.set_ylabel(r"coverage of $\pm 3$ s.e."); p.set_ylim(0.4, 1.02); p.legend(fontsize=7)
    p.set_title("is the error bar honest?", fontsize=10)
    fs.save(fig, os.path.join(OUT, "fig_abundance"))


def fig_allocation():
    import allocation as al
    orc = cases.alloc_oracle()
    grid = (192, 384, 768, 1536)
    wcs = (100, 200, 300)
    cols = (B, R, G)
    fig, ax = plt.subplots(2, 2, figsize=(8, 6.2))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.95, wspace=0.26, hspace=0.3)
    p = ax[0, 0]
    r = cases.alloc_sigmoid(200, 768, 200)
    e = r["edges"]
    st = al.TailStrata(*cases.ALLOC_RANGE)
    c = st.prob * st.pcoll(cases.ALLOC_NUC, 0.2)
    p.step(e, r["n_s_mean"] / r["n_s_mean"].sum(), where="post", color=R, label="members (mean of 200)")
    p.step(e, c / c.sum(), where="post", color=B, label=r"share of $\beta$: $P_s p_s$")
    sd = st.prob * np.sqrt(st.pcoll(cases.ALLOC_NUC, 0.2) * (1 - st.pcoll(cases.ALLOC_NUC, 0.2)))
    p.step(e, sd / sd.sum(), where="post", color="k", ls="--", lw=1.0, label="Neyman, exact sigmoid")
    p.axvline(np.median(r["nu_lo"]), color="0.5", alpha=0.4)
    p.set_xlim(6.0, 9.5); p.set_xlabel(r"stratum edge $\nu$"); p.set_ylabel("fraction"); p.legend(fontsize=7, loc="upper right")
    p.set_title(r"$w_c=0.2$, 768 members: where they go", fontsize=10)
    p = ax[0, 1]
    w = [row["w_c"] for row in orc["rows"]]
    for tau, ls, lab in ((0.0, ":", "all direct"), (0.05, "-", r"model share $\leq 5\%$"), (0.1, "--", r"$\leq 10\%$")):
        p.semilogy(w, [row[tau]["n_015dex"] for row in orc["rows"]], ls=ls, color="k", lw=1.5, label="ideal, " + lab)
    for wc, col in zip(wcs, cols):
        nn = [cases.alloc_sigmoid(wc, n, 200) for n in grid]
        need = [n * (x["log10_std"] / 0.15) ** 2 for n, x in zip(grid, nn)]
        p.semilogy([wc / 1000.0] * len(grid), need, "o", ms=4, color=col)
    p.plot([], [], "o", ms=4, color="0.3", label="realised (4 counts each)")
    p.axhline(768, color="0.5", alpha=0.4); p.axhline(1536, color="0.5", alpha=0.4)
    p.set_xlim(0.03, 0.42); p.set_ylim(8, 3e5)
    p.set_xlabel(r"$w_c$"); p.set_ylabel("members for 0.15 dex"); p.legend(fontsize=8, loc="upper left")
    p.set_title("cost of one amplitude", fontsize=10)
    p = ax[1, 0]
    for wc, col in zip(wcs, cols):
        nn = [cases.alloc_sigmoid(wc, n, 200) for n in grid]
        p.plot(grid, [x["cover_anchored"] for x in nn], "o-", color=col, label=rf"$w_c={wc / 1000}$ anchored")
        p.plot(grid, [x["cover_plain"] for x in nn], "s:", color=col, ms=4, lw=1.0)
    p.plot([], [], "s:", color="0.3", ms=4, lw=1.0, label=r"plain $\pm 3$ s.e.")
    p.axhline(0.95, **fs.GUIDE)
    p.set_xscale("log"); p.set_xticks(grid); p.set_xticklabels([str(g) for g in grid]); p.minorticks_off()
    p.set_ylim(0.7, 1.01); p.set_xlabel("members"); p.set_ylabel("coverage, 200 replicas"); p.legend(fontsize=8)
    p.set_title("is the interval honest?", fontsize=10)
    p = ax[1, 1]
    bins = np.linspace(-0.8, 0.8, 41)
    for wc, n, col in ((100, 192, B), (200, 768, R), (300, 1536, G)):
        x = cases.alloc_sigmoid(wc, n, 200)
        q = x["est"] / x["exact"]
        p.hist(np.log10(q[q > 0]), bins=bins, histtype="step", color=col, lw=1.5, label=rf"$w_c={wc / 1000}$, {n}")
    p.axvline(0.0, **fs.GUIDE)
    p.set_xlabel(r"$\log_{10}$(estimate / exact)"); p.set_ylabel("replicas of 200"); p.legend(fontsize=8)
    p.set_title("scatter of the estimate", fontsize=10)
    fs.save(fig, os.path.join(OUT, "fig_allocation"))


for fn in (fig_compaction, fig_ricci, fig_peaks, fig_threshold, fig_weights, fig_abundance, fig_allocation):
    fn()
    plt.close("all")
print("figures written to", OUT)
