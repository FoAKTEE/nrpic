"""Figures and summary tables of TH-2 from the result files in th2/results (copied from the registered runs).

  python make_figs.py RESULTS FIGDIR
Writes FIGDIR/fig_*.{png,pdf} and RESULTS/summary.json (beta table, amplitude for f_PBH = 1 per rung).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "m1", "scripts")))
import figstyle as fs  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from scipy.special import log_ndtr, ndtr  # noqa: E402

TAGS = ["1e-3", "2e-3", "5e-3", "1e-2", "1.5e-2", "2e-2"]
BETA_F1 = 2.6e-15          # DESIGN 2.6: f_PBH = 1 at 1e-12 M_sun   [verify K7]
COL = dict(R0="k", R1=fs.PAL["blue"], R2=fs.PAL["green"], R3=fs.PAL["red"], R4=fs.PAL["orange"])


def jl(res, name):
    p = os.path.join(res, name)
    return json.load(open(p)) if os.path.exists(p) else None


def fig_fnl(res, figd, tag="1e-2"):
    d = np.load(os.path.join(res, f"inin_{tag}.npz"))
    j = jl(res, f"inin_{tag}.json")
    nl, tri, f = d["nlist"], d["tri"], d["f"]
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
    fig.subplots_adjust(left=0.08, right=0.985, bottom=0.14, top=0.97, wspace=0.24)
    a = ax[0]
    eq = (tri[:, 0] == tri[:, 1]) & (tri[:, 1] == tri[:, 2])
    a.plot(nl[tri[eq, 0]]/4, f[eq], "-", color=fs.PAL["red"], label="equilateral $(k,k,k)$")
    fo = [(i, t) for i, t in enumerate(tri) if t[0] == t[1] and abs(nl[t[2]] - 2*nl[t[0]]) < 1e-3*nl[t[2]]]
    a.plot([nl[t[2]]/4 for _, t in fo], [f[i] for i, _ in fo], "--", color=fs.PAL["blue"], label="folded $(k/2,k/2,k)$")
    sq = (tri[:, 0] == 0) & (tri[:, 1] == tri[:, 2])
    a.plot(nl[tri[sq, 1]]/4, f[sq], ":", color=fs.PAL["green"], label="box squeezed $(k_p/4,k,k)$")
    ks, ns1 = d["ks"], d["ns1"]
    a.plot(ks, -5/12*ns1, **fs.GUIDE, label=r"$\frac{5}{12}(1-n_s)$")
    s = [x for x in j["squeezed"] if x["ratio"] == 1e4]
    a.plot([x["kS"] for x in s], [x["f"] for x in s], "o", color="k", ms=4, label="squeezed, $k_L=10^{-4}k$")
    a.axhline(5/12, color="grey", lw=1.0)
    a.set_xscale("log")
    a.set_xlim(0.2, 16)
    a.set_ylim(-1.7, 0.8)
    a.set_xlabel("$k/k_p$")
    a.set_ylabel(r"$f_{\rm NL}$ at $N_0=7.2$")
    a.legend(fontsize=8, loc="lower right")
    a = ax[1]
    t = d["times"]
    for i, (ls, lab) in enumerate(zip((":", "-", "--"), ("$k_p/4$", "$k_p$", "$4k_p$"))):
        a.plot(t, d["t_f"][i], ls, color=fs.PAL["red"], label=r"$\zeta$, " + lab)
        a.plot(t, d["t_fbulk"][i], ls, color=fs.PAL["blue"], label=r"$u=-\delta\phi/\phi_N$, " + lab)
    a.plot(d["N"], 5/6*d["eta"], color="grey", lw=1.0, label=r"$5\eta_H/6$")
    a.axhline(5/12, color="grey", lw=1.0)
    a.set_xlim(0.4, 7.2)
    a.set_ylim(-1.0, 3.2)
    a.set_xlabel("$N$")
    a.set_ylabel(r"equilateral $f_{\rm NL}(N)$")
    a.legend(fontsize=8, ncol=2, loc="upper right")
    fs.save(fig, os.path.join(figd, "fig_fnl"))
    plt.close(fig)


def fig_map(res, figd, tag="1e-2"):
    d = np.load(os.path.join(res, f"deltan_{tag}.npz"))
    lam, z = d["lam"], d["z_2.5"]
    ok = np.isfinite(z)
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
    fig.subplots_adjust(left=0.08, right=0.985, bottom=0.15, top=0.97, wspace=0.26)
    a = ax[0]
    x = np.linspace(-1.5, 1.95, 400)
    a.plot(lam[ok], z[ok], "o", ms=2.5, color=fs.PAL["red"], label=r"$\delta N$ of the background, $N_b=2.5$")
    a.plot(x, -2*np.log(1 - x/2), **fs.GUIDE, label=r"$-2\ln(1-\zeta_g/2)$")
    xs = np.linspace(-1.5, 0.3332, 300)
    a.plot(xs, -np.log(1 - 3*xs)/3, color=fs.PAL["blue"], ls=":", label=r"$-\frac{1}{3}\ln(1-3\zeta_g)$")
    a.plot(x, x, color="grey", lw=1.0, label="linear")
    a.plot(x, x + x*x/4, color=fs.PAL["green"], ls="--", lw=1.0, label="to $f_{\\rm NL}$")
    a.plot(x, x + x*x/4 + x**3/12, color=fs.PAL["orange"], ls="-.", lw=1.0, label="to $g_{\\rm NL}$")
    a.set_xlim(-1.5, 2.05)
    a.set_ylim(-1.5, 8)
    a.set_xlabel(r"$\zeta_g$")
    a.set_ylabel(r"$\zeta$")
    a.legend(fontsize=8, loc="upper left")
    a = ax[1]
    m = ok & (np.abs(lam) > 0.03) & (lam < 1.95)
    for key, ls in (("z_2.5", "-"), ("z_1.5", "--")):
        zz = d[key]
        a.plot(lam[m], zz[m]/(-2*np.log(1 - lam[m]/2)) - 1, ls, color=fs.PAL["red"], label=f"$N_b$ = {key[2:]}")
    a.set_xlabel(r"$\zeta_g$")
    a.set_ylabel(r"$\zeta/[-2\ln(1-\zeta_g/2)]-1$")
    a.legend(fontsize=8)
    fs.save(fig, os.path.join(figd, "fig_deltan_map"))
    plt.close(fig)


def fig_tail(res, figd, tag="1e-2"):
    d = np.load(os.path.join(res, f"pdf_{tag}.npz"))
    j = jl(res, f"pdf_{tag}.json")
    b = jl(res, f"beta_{tag}.json")
    fig = plt.figure(figsize=(8, 4.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[3, 1], left=0.09, right=0.985, bottom=0.11, top=0.97, hspace=0.0, wspace=0.24)
    nu = d["nu"]
    a = fig.add_subplot(gs[0, 0])
    r = fig.add_subplot(gs[1, 0], sharex=a)
    lab = dict(R0="R0 Gaussian", R1="R1 Edgeworth ($f_{\\rm NL}$)", R2="R2 Edgeworth ($g_{\\rm NL},\\tau_{\\rm NL}$, loop)",
               R3="R3 $\\delta N$, all orders")
    for k in ("R0", "R1", "R2", "R3"):
        y = d["tail_" + k]
        a.plot(nu, np.where(y > 0, y, np.nan), color=COL[k], label=lab[k])
        if k != "R3":
            neg = y <= 0
            if neg.any():
                a.plot(nu[neg], np.abs(y[neg]) + 1e-300, color=COL[k], lw=0.8, ls=(0, (1, 1)))
            r.plot(nu, y/d["tail_R3"], color=COL[k])
    a.plot(nu, d["tail_R1f"], color=COL["R1"], ls="--", lw=1.0, label="field level, to $f_{\\rm NL}$")
    a.plot(nu, d["tail_R2f"], color=COL["R2"], ls="--", lw=1.0, label="field level, to $g_{\\rm NL}$")
    r.plot(nu, d["tail_R1f"]/d["tail_R3"], color=COL["R1"], ls="--", lw=1.0)
    r.plot(nu, d["tail_R2f"]/d["tail_R3"], color=COL["R2"], ls="--", lw=1.0)
    if b is not None:
        for k, c in (("R0", COL["R0"]), ("R3", COL["R3"])):
            if "nu_c" in b[k]:
                a.axvline(b[k]["nu_c"], color=c, lw=0.8, ls=":")
    a.set_yscale("log")
    a.set_xlim(3, 9)
    a.set_ylim(1e-21, 1e-2)
    a.set_ylabel(r"$P(\bar{\mathcal{C}}_l(r_0)>\nu\sigma)$")
    a.legend(fontsize=7.5, loc="lower left")
    plt.setp(a.get_xticklabels(), visible=False)
    r.set_yscale("log")
    r.set_ylim(1e-4, 30)
    r.axhline(1, color=COL["R3"], lw=1.0)
    r.set_xlabel(r"$\nu=\bar{\mathcal{C}}_l/\sigma$")
    r.set_ylabel("ratio to R3")
    # zeta
    a2 = fig.add_subplot(gs[0, 1])
    r2 = fig.add_subplot(gs[1, 1], sharex=a2)
    x = d["zeta_x"]
    for k in ("R0", "R1", "R2", "R3"):
        y = d["zeta_" + k]
        a2.plot(x, np.where(y > 0, y, np.nan), color=COL[k], label=k)
        if k != "R3":
            r2.plot(x, y/d["zeta_R3"], color=COL[k])
    if "zeta_R4" in d:
        x4, y4 = d["zeta_R4_x"], d["zeta_R4"]
        a2.plot(x4, y4, "o", ms=3.5, color=COL["R4"], label="R4 one-patch stochastic $\\delta N$ (M1 agent)")
        r2.plot(x4, y4/np.interp(x4, x, d["zeta_R3"]), "o", ms=3.5, color=COL["R4"])
    a2.set_yscale("log")
    a2.set_xlim(3, 9)
    a2.set_ylim(1e-21, 1e-2)
    a2.set_ylabel(r"$P(\zeta-\langle\zeta\rangle>\nu\sigma_\zeta)$")
    a2.legend(fontsize=7.5, loc="lower left")
    plt.setp(a2.get_xticklabels(), visible=False)
    r2.set_yscale("log")
    r2.set_ylim(1e-4, 30)
    r2.axhline(1, color=COL["R3"], lw=1.0)
    r2.set_xlabel(r"$\nu=(\zeta-\langle\zeta\rangle)/\sigma_\zeta$")
    fs.save(fig, os.path.join(figd, f"fig_tail_proto_{tag}"))
    plt.close(fig)


def fig_oneloop(res, figd):
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.15, top=0.97, wspace=0.26)
    for tag, c in zip(("2e-3", "1e-2", "2e-2"), (fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"])):
        j = jl(res, f"pdf_{tag}.json")
        if j is None:
            continue
        d = np.load(os.path.join(res, f"pdf_{tag}.npz"))
        n = np.arange(d["power_ratio"].size)
        sel = (n >= 1) & (n <= 32)
        ax[0].plot(n[sel]/4, d["power_ratio"][sel] - 1, "o", ms=3, color=c, label=f"all orders (lattice), $P_{{\\max}}$ = {tag}")
        sh = j["one_loop"]["shells"]
        nn = sorted(int(k) for k in sh)
        ax[0].plot([k/4 for k in nn], [sh[str(k)]["p22_over_p"] + sh[str(k)]["p13_over_p"] for k in nn], "-", color=c,
                   label="one loop of the map")
    ax[0].set_xscale("log")
    ax[0].set_yscale("log")
    ax[0].set_xlabel("$k/k_p$")
    ax[0].set_ylabel(r"$\Delta\mathcal{P}_\zeta/\mathcal{P}_\zeta$")
    ax[0].legend(fontsize=7.5)
    amps, v1, vm = [], [], []
    for tag in TAGS:
        j = jl(res, f"pdf_{tag}.json")
        if j is None:
            continue
        amps.append(j["pmax"])
        v1.append(j["one_loop"]["var_c_ratio"] - 1)
        vm.append(j["mc_free"]["var_c_ratio"] - 1)
    ax[1].loglog(amps, v1, "-", color=fs.PAL["blue"], label=r"one loop, var $\bar{\mathcal{C}}_l$")
    ax[1].loglog(amps, vm, "o", color=fs.PAL["red"], label="all orders (lattice)")
    ax[1].set_xlabel(r"$P_{\max}$")
    ax[1].set_ylabel(r"$\Delta\sigma^2/\sigma^2$ of $\bar{\mathcal{C}}_l(r_0)$")
    ax[1].legend(fontsize=8)
    fs.save(fig, os.path.join(figd, "fig_oneloop"))
    plt.close(fig)


def summary(res, figd):
    rows = {}
    for tag in TAGS:
        b, p = jl(res, f"beta_{tag}.json"), jl(res, f"pdf_{tag}.json")
        if b is None:
            continue
        row = dict(pmax=b["pmax"], sig_c=b["sig_c"])
        for r in ("R0", "R1f", "R2f", "R3"):
            x = b[r]
            row[r] = dict(nu_c=x.get("nu_c"), w_c=x.get("w_c"), beta=x["beta"], se=x["se"], n_events=x["n_events"],
                          log10_beta=float(np.log10(x["beta"])) if x["beta"] > 0 else None,
                          log10_beta_patch=x.get("log10_beta_patch"), cbl_c=x.get("cbl_c"))
        # Edgeworth rungs: the tail of Cbar_l at the Gaussian threshold c = nu_c(R0) sigma, times beta_R0/Q
        if p is not None and row["R0"]["nu_c"] is not None:
            d = np.load(os.path.join(res, f"pdf_{tag}.npz"))
            c0 = row["R0"]["nu_c"]
            for r in ("R1", "R2", "R3", "R0", "R1f", "R2f"):
                v = float(np.interp(c0, d["nu"], d["tail_" + r]))
                row.setdefault("tail_at_nuc0", {})[r] = v
        rows[tag] = row
    # amplitude for beta = BETA_F1: ln beta linear in 1/P_max between neighbouring amplitudes
    amp = {}
    for r in ("R0", "R1f", "R2f", "R3"):
        pts = [(1/rows[t]["pmax"], rows[t][r]["log10_beta"]) for t in rows if rows[t][r]["log10_beta"] is not None]
        pts.sort()
        if len(pts) >= 2:
            x = np.array([q[0] for q in pts])
            y = np.array([q[1] for q in pts])
            tgt = np.log10(BETA_F1)
            if y.min() < tgt < y.max():
                amp[r] = float(1/np.interp(tgt, y[::-1], x[::-1]))
            else:
                amp[r] = None
        # the same from the probit single-patch probability
        pts = [(1/rows[t]["pmax"], rows[t][r]["log10_beta_patch"]) for t in rows if rows[t][r]["log10_beta_patch"] is not None]
        pts.sort()
        if len(pts) >= 2:
            x = np.array([q[0] for q in pts])
            y = np.array([q[1] for q in pts])
            tgt = np.log10(BETA_F1)
            amp[r + "_patch"] = float(1/np.interp(tgt, y[::-1], x[::-1])) if y.min() < tgt < y.max() else None
    out = dict(beta_target=BETA_F1, rows=rows, pmax_fpbh1=amp)
    json.dump(out, open(os.path.join(res, "summary.json"), "w"), indent=1)
    # figure
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.3))
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.15, top=0.97, wspace=0.26)
    lab = dict(R0="R0", R1f="field level to $f_{\\rm NL}$", R2f="field level to $g_{\\rm NL}$", R3="R3")
    col = dict(R0=COL["R0"], R1f=COL["R1"], R2f=COL["R2"], R3=COL["R3"])
    for r in ("R0", "R1f", "R2f", "R3"):
        pm = [rows[t]["pmax"] for t in rows if rows[t][r]["log10_beta"] is not None]
        lb = [rows[t][r]["log10_beta"] for t in rows if rows[t][r]["log10_beta"] is not None]
        ax[0].plot(pm, lb, "o-", color=col[r], ms=3.5, label=lab[r])
        pm = [rows[t]["pmax"] for t in rows if rows[t][r]["nu_c"] is not None]
        nc = [rows[t][r]["nu_c"]*rows[t]["sig_c"] for t in rows if rows[t][r]["nu_c"] is not None]
        ax[1].plot(pm, nc, "o-", color=col[r], ms=3.5, label=lab[r])
    ax[0].axhline(np.log10(BETA_F1), color="grey", lw=1.0)
    ax[0].set_xscale("log")
    ax[0].set_ylim(-60, 0)
    ax[0].set_xlabel(r"$P_{\max}$")
    ax[0].set_ylabel(r"$\log_{10}\beta$")
    ax[0].legend(fontsize=8, loc="lower right")
    ax[1].set_xscale("log")
    ax[1].set_xlabel(r"$P_{\max}$")
    ax[1].set_ylabel(r"$\nu_c\,\sigma$: critical Gaussian $\bar{\mathcal{C}}_{l}(r_0)$")
    ax[1].legend(fontsize=8)
    fs.save(fig, os.path.join(figd, "fig_beta"))
    plt.close(fig)
    return out


if __name__ == "__main__":
    res, figd = sys.argv[1], sys.argv[2]
    os.makedirs(figd, exist_ok=True)
    fs.use_style()
    for fn in (fig_fnl, fig_map):
        try:
            fn(res, figd)
        except Exception as e:
            print("skipped", fn.__name__, repr(e))
    for tag in TAGS:
        try:
            fig_tail(res, figd, tag)
        except Exception as e:
            print("skipped tail", tag, repr(e))
    for fn in (fig_oneloop, summary):
        try:
            o = fn(res, figd)
            if o:
                print(json.dumps(o["pmax_fpbh1"]))
        except Exception as e:
            print("skipped", fn.__name__, repr(e))
