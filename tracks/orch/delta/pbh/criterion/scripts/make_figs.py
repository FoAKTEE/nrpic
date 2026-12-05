"""Figures of the criterion study (called by analyse.py). House style: analysis/scripts/figstyle.py."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "analysis", "scripts")))
sys.path.insert(0, HERE)


def _probit(nu, nu_c, w):
    from scipy.special import ndtr
    return ndtr((nu - nu_c) / max(w, 1e-6))


def make(out, mp, cv, key, memB, memC, res, memE=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    import crit_lib as cl
    fs.use_style()
    blue, red, green, orange = fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"], fs.PAL["orange"]

    # ---------------------------------------------------------------- 1: the mean profile, three averages
    fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.6), sharey=True)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.14, top=0.92, wspace=0.05)
    for ax, rung, title in zip(axs, ("R0", "R3"), ("Gaussian $\\zeta$ (R0)", "$\\zeta=-2\\ln(1-\\zeta_g/2)$ (R3)")):
        g = {k: cv[f"{key}_{rung}_{k}"] for k in ("a", "X", "A_rsh", "A_rbar", "Cc_rsh", "clm")}
        t1 = g["clm"] <= cl.CL2
        ax.axhspan(0.4 * 0.98, 0.4 * 1.02, color="grey", alpha=0.25, lw=0)
        ax.axhline(0.4, **fs.GUIDE)
        ax.plot(g["X"][t1], g["Cc_rsh"][t1], color=blue, label="coordinate weight, inside $r_{\\rm sh}$")
        ax.plot(g["X"][t1], g["A_rbar"][t1], color=red, ls="--", label="areal weight, inside $\\bar r$ (pipeline)")
        ax.plot(g["X"][t1], g["A_rsh"][t1], color=red, label="areal weight, inside $r_{\\rm sh}$ (M1, literature)")
        ax.axvline(g["X"][t1][-1], **fs.MASK_LINE)
        if memC is not None:
            o = [m[f"{rung}_b32"] for m in memC]
            ax.plot([x["X"] for x in o], [x["A_rbar"] for x in o], "o", ms=2.2, color="k", alpha=0.35, mew=0,
                    label="lattice peaks, areal inside $\\bar r$")
            ax.plot([x["X"] for x in o], [x["A_rsh_m64"] for x in o], "s", ms=2.2, color=green, alpha=0.45, mew=0,
                    label="lattice peaks, areal inside $r_{\\rm sh}$ ($|n|\\leq 8$)")
        ax.set_xlim(0.45, 1.2)
        ax.set_ylim(0.30, 0.72)
        ax.set_xlabel("$\\bar{\\mathcal{C}}_l$ of the peak (maximum over centre and radius)")
        ax.set_title(title)
    axs[0].set_ylabel("volume average of $\\mathcal{C}$")
    axs[0].legend(loc="upper left", fontsize=7, ncol=1, handlelength=1.6, borderaxespad=0.3)
    fig.savefig(os.path.join(out, "fig_meanprofile.png"), dpi=200)
    plt.close(fig)

    # ---------------------------------------------------------------- 2: reproduction and the plateau
    if memB is not None and memC is not None:
        import json
        ref = json.load(open(os.path.join(HERE, "..", "..", "th2", "results", "beta_members_1e-2.json")))
        fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.6))
        fig.subplots_adjust(left=0.085, right=0.985, bottom=0.14, top=0.92, wspace=0.24)
        ax = axs[0]
        for rung, col in (("R0", blue), ("R3", red)):
            ax.plot([r[rung]["cbar_nl"] for r in ref], [m[f"{rung}_b32"]["A_rbar"] for m in memB], "o", ms=3,
                    color=col, alpha=0.7, mew=0, label=rung)
        ax.plot([0.3, 0.5], [0.3, 0.5], **fs.THIN)
        ax.set_xlabel("$\\bar{\\mathcal{C}}(\\bar r)$, TH-2's file (analysis modules)")
        ax.set_ylabel("$\\bar{\\mathcal{C}}(\\bar r)$, this work (own code)")
        ax.set_xlim(0.33, 0.48)
        ax.set_ylim(0.33, 0.48)
        ax.legend(loc="upper left")
        ax.set_title("the same 86 members")
        ax = axs[1]
        nu = np.array([m["nu_t"] for m in memC])
        for rung, col in (("R0", blue), ("R3", red)):
            A = np.array([m[f"{rung}_b32"]["A_rbar"] for m in memC])
            ax.plot(nu, A, "o", ms=2.2, color=col, alpha=0.3, mew=0)
            ed = np.arange(5.0, 9.51, 0.5)
            mid = 0.5 * (ed[:-1] + ed[1:])
            mean = np.array([A[(nu >= lo) & (nu < hi)].mean() for lo, hi in zip(ed[:-1], ed[1:])])
            sd = np.array([A[(nu >= lo) & (nu < hi)].std() for lo, hi in zip(ed[:-1], ed[1:])])
            ax.errorbar(mid, mean, yerr=sd, color=col, marker="s", ms=4, lw=1.5, capsize=2, label=f"{rung}: mean, s.d.")
        ax.axhline(0.4, **fs.GUIDE)
        ax.set_xlabel("$\\nu_t$ (height of the Gaussian $\\bar{\\mathcal{C}}_l$ at the centre)")
        ax.set_ylabel("$\\bar{\\mathcal{C}}(\\bar r)$ of the main peak")
        ax.set_ylim(0.30, 0.50)
        ax.legend(loc="lower right")
        ax.set_title("384 conditioned members")
        fig.savefig(os.path.join(out, "fig_repro.png"), dpi=200)
        plt.close(fig)

    # ---------------------------------------------------------------- 3: collapse fraction per candidate
    if memC is not None:
        nu = np.array(res["C_nu"])
        show = ["K0", "A1", "A2", "A2_8", "Bfull", "B8", "S587", "S587_8", "L1g", "L1p", "Zm", "T2_8"]
        fig, axs = plt.subplots(3, 4, figsize=(fs.FULL_WIDTH, 6.0), sharex=True, sharey=True)
        fig.subplots_adjust(left=0.07, right=0.985, bottom=0.08, top=0.94, wspace=0.06, hspace=0.30)
        ed = np.arange(5.0, 9.51, 0.25)
        mid = 0.5 * (ed[:-1] + ed[1:])
        xs = np.linspace(5.0, 9.5, 300)
        for ax, c in zip(axs.ravel(), show):
            lab = []
            for rung, col in (("R0", blue), ("R3", red)):
                hit = np.array(res["C_lam"][f"{rung}_b32"][c]) <= 1.0
                fr = np.array([hit[(nu >= lo) & (nu < hi)].mean() for lo, hi in zip(ed[:-1], ed[1:])])
                ax.plot(mid, fr, "o", ms=2.5, color=col, mew=0)
                row = res["C"][rung][c]
                if np.isfinite(row["nu_c"]):
                    ax.plot(xs, _probit(xs, row["nu_c"], row["w_c"]), color=col, lw=1.2)
                    lab.append(f"{rung} {row['nu_c']:.2f}, {row['w_c']:.2f}")
                else:
                    lab.append(f"{rung} none")
            ax.set_title(c + "\n" + "; ".join(lab), fontsize=7)
            ax.set_ylim(-0.05, 1.05)
        for ax in axs[-1]:
            ax.set_xlabel("$\\nu_t$")
        for ax in axs[:, 0]:
            ax.set_ylabel("collapse fraction")
        fig.savefig(os.path.join(out, "fig_candidates.png"), dpi=200)
        plt.close(fig)

        # ------------------------------------------------------------ 4: critical scale against height
        show = ["A1", "A2", "A2_8", "B8", "L1p", "Zm"]
        fig, axs = plt.subplots(2, 3, figsize=(fs.FULL_WIDTH, 5.0), sharex=True, sharey=True)
        fig.subplots_adjust(left=0.08, right=0.985, bottom=0.10, top=0.94, wspace=0.06, hspace=0.18)
        for ax, c in zip(axs.ravel(), show):
            for rung, col in (("R0", blue), ("R3", red)):
                lam = np.array(res["C_lam"][f"{rung}_b32"][c])
                ax.plot(nu, lam, "o", ms=2.0, color=col, alpha=0.5, mew=0, label=rung)
            ax.axhline(1.0, **fs.GUIDE)
            ax.set_yscale("log")
            ax.set_ylim(0.55, 2.3)
            ax.set_title(c, fontsize=9)
        axs[0, 0].legend(loc="upper right")
        for ax in axs[-1]:
            ax.set_xlabel("$\\nu_t$")
        for ax in axs[:, 0]:
            ax.set_ylabel("critical scale $\\lambda_c$")
            ax.set_yticks([0.6, 0.8, 1.0, 1.5, 2.0])
            ax.set_yticklabels(["0.6", "0.8", "1", "1.5", "2"])
        fig.savefig(os.path.join(out, "fig_lambda.png"), dpi=200)
        plt.close(fig)

        # ------------------------------------------------------------ 5: profiles of some members
        pm = [m for m in memC if "prof_R3_b32" in m]
        if pm:
            pm = pm[::2][:8]
            fig, axs = plt.subplots(2, 4, figsize=(fs.FULL_WIDTH, 4.4), sharex=True, sharey=True)
            fig.subplots_adjust(left=0.07, right=0.985, bottom=0.11, top=0.93, wspace=0.06, hspace=0.20)
            for ax, m in zip(axs.ravel(), pm):
                p = m["prof_R3_b32"]
                r = np.array(p["r"]) / m["R3_b32"]["rbar"]
                ax.plot(r, p["cl"], color=red, lw=1.0, label="$\\mathcal{C}_l$, all modes")
                ax.plot(r, p["cl8"], color=blue, lw=1.5, label="$\\mathcal{C}_l$, $|n|\\leq 8$")
                ax.plot(r, p["cbl"], color="k", lw=1.0, ls=":", label="$\\bar{\\mathcal{C}}_l$")
                ax.axhline(4.0 / 3.0, **fs.MASK_LINE)
                ax.axvline(1.0, color="grey", lw=0.8, alpha=0.5)
                ax.set_title(f"$\\nu_t$ = {m['nu_t']:.2f}", fontsize=8)
                ax.set_ylim(-0.2, 1.6)
                ax.set_xlim(0, 1.6)
                ax.set_xticks([0, 0.5, 1.0, 1.5])
                ax.set_xticklabels(["0", "0.5", "1", "1.5"])
            axs[0, 0].legend(loc="upper left", fontsize=6.5)
            for ax in axs[-1]:
                ax.set_xlabel("$r/\\bar r$")
            for ax in axs[:, 0]:
                ax.set_ylabel("linear compaction")
            fig.savefig(os.path.join(out, "fig_profiles.png"), dpi=200)
            plt.close(fig)

    # ---------------------------------------------------------------- 6: the three constructions (run E)
    if memE is not None:
        fig, axs = plt.subplots(2, 2, figsize=(fs.FULL_WIDTH, 5.6), sharex=True, sharey="row")
        fig.subplots_adjust(left=0.085, right=0.985, bottom=0.09, top=0.94, wspace=0.05, hspace=0.16)
        nu = np.array([m["nu_t"] for m in memE])
        ed = np.arange(5.0, 9.51, 0.5)
        mid = 0.5 * (ed[:-1] + ed[1:])
        series = (("R", "k", "-", "reader (angular mean of $\\zeta$)"), ("G", blue, "-", "geometric (area-weighted Ricci)"),
                  ("Gp", blue, "--", "geometric, box mean removed"), ("S", red, "-", "plain shell mean of the Ricci scalar"),
                  ("Sp", red, "--", "plain shell mean, box mean removed"))
        for i, (suffix, rowname) in enumerate((("", "all modes"), ("_8", "$|n|\\leq 8$"))):
            for j, rung in enumerate(("R0", "R3")):
                ax = axs[i, j]
                for k, col, ls, lab in series:
                    y = np.array([m[rung + suffix][f"A{k}_rsh"] for m in memE])
                    mean = np.array([y[(nu >= lo) & (nu < hi)].mean() for lo, hi in zip(ed[:-1], ed[1:])])
                    sd = np.array([y[(nu >= lo) & (nu < hi)].std() for lo, hi in zip(ed[:-1], ed[1:])])
                    ax.plot(mid, mean, color=col, ls=ls, lw=1.5, label=lab)
                    fs_band = dict(color=col, alpha=0.12, lw=0)
                    ax.fill_between(mid, mean - sd, mean + sd, **fs_band)
                ax.axhline(0.4, **fs.MASK_LINE)
                ax.set_title(f"{rung}, {rowname}", fontsize=9)
                if i == 1:
                    ax.set_xlabel("$\\nu_t$")
            axs[i, 0].set_ylabel("areal average of $\\mathcal{C}$ inside $r_{\\rm sh}$")
        axs[0, 0].set_ylim(0.0, 1.38)
        axs[1, 0].set_ylim(0.30, 0.56)
        axs[0, 0].legend(loc="upper left", fontsize=7)
        fig.savefig(os.path.join(out, "fig_weightings.png"), dpi=200)
        plt.close(fig)
