#!/usr/bin/env python3
"""Figure 2: Spherical extremal charge ladder (A0-A8) and Majumdar-Papapetrou balance vs dynamical collapse."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


RUN_BASE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/extremal_bh_prod")
DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "campaign_summary.json"


def read_table(path, ncols):
    rows = []
    with open(path, "r") as fp:
        for ln in fp:
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            toks = s.split()
            if len(toks) >= ncols:
                rows.append([float(toks[i]) for i in range(ncols)])
    return np.asarray(rows, dtype=np.float64)


def main():
    summary = json.loads(DATA_JSON.read_text())["runs"]

    ladder = [
        ("A0_q000", 0.00, r"$q/m=0$", "#4F5D75"),
        ("A1_q050", 0.50, r"$0.50$", PAL["teal"]),
        ("A2_q075", 0.75, r"$0.75$", PAL["green"]),
        ("A3_q090", 0.90, r"$0.90$", PAL["orange"]),
        ("A4_q095", 0.95, r"$0.95$", PAL["blue"]),
        ("A5_q098", 0.98, r"$0.98$", PAL["purple"]),
        ("A6_q0995", 0.995, r"$0.995$", PAL["red"]),
        ("A8_q100_boost", 1.00, r"$1.00$ (boosted)", "k"),
    ]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0, fig_h=5.4, left=0.74, right_pad=0.66, gap_x=0.88,
        bottom=0.52, top_pad=0.32, gap_y=0.72,
    )
    ax_chi, ax_eps, ax_alp, ax_mass = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: chi_Q(t)
    for nm, qom, lbl, col in ladder:
        hem = read_table(RUN_BASE / nm / f"{nm}.horizon_em_0.txt", 18)
        if len(hem) > 0:
            ls = "--" if nm == "A8_q100_boost" else "-"
            ax_chi.plot(hem[:, 1], hem[:, 9], color=col, ls=ls, lw=1.5, label=lbl)
    ax_chi.axhline(1.0, **GUIDE)
    ax_chi.set_xlim(6.0, 48.0)
    ax_chi.set_ylim(-0.04, 1.06)
    ax_chi.set_ylabel(r"Horizon charge ratio $\chi_Q$")
    ax_chi.set_xlabel(r"$t / M_0$")
    ax_chi.legend(loc="lower right", ncol=2, fontsize=7.5, frameon=False)

    # Top-right: eps_ext and alpha_AH vs q/m for A0..A6 + A8
    static_nms = ["A0_q000", "A1_q050", "A2_q075", "A3_q090", "A4_q095", "A5_q098", "A6_q0995"]
    qs = np.array([summary[n]["Q_p0"] for n in static_nms])
    eps = np.array([summary[n]["ah_eps_ext"] for n in static_nms])
    alps = np.array([summary[n]["ah_alpha_mean"] for n in static_nms])

    ax_eps.plot(qs, eps, "o-", color=PAL["blue"], ms=5, lw=1.5, label=r"$\varepsilon_{\mathrm{ext}}$")
    ax_eps.plot(qs, alps, "s--", color=PAL["red"], ms=4.5, lw=1.4, label=r"$\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_eps.plot(
        [1.0], [summary["A8_q100_boost"]["ah_eps_ext"]],
        "*", color="k", ms=8, label=r"Boosted ($q/m=1$)",
    )
    ax_eps.plot([1.0], [summary["A8_q100_boost"]["ah_alpha_mean"]], "*", color=PAL["red"], ms=8)
    ax_eps.set_xlim(-0.05, 1.06)
    ax_eps.set_ylim(0.0, 1.06)
    ax_eps.set_xlabel(r"Specific charge $q / m$")
    ax_eps.set_ylabel(r"$\varepsilon_{\mathrm{ext}},\;\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_eps.legend(loc="lower left", fontsize=8.0, frameon=False)

    # Bottom-left: central lapse alpha_min(t) including static MP equilibrium A7
    lapse_runs = [
        ("A7_q100_mp", r"$q/m=1$ static MP", PAL["green"], "-"),
        ("A8_q100_boost", r"$q/m=1$ boosted", "k", "--"),
        ("A6_q0995", r"$q/m=0.995$", PAL["red"], "-"),
        ("A4_q095", r"$q/m=0.95$", PAL["blue"], "-"),
        ("A0_q000", r"$q/m=0$", "#4F5D75", "-."),
    ]
    for nm, lbl, col, ls in lapse_runs:
        ext = read_table(RUN_BASE / nm / f"{nm}.extremal.hst", 30)
        ax_alp.plot(ext[:, 1], np.maximum(ext[:, 18], 1e-3), color=col, ls=ls, lw=1.5, label=lbl)
    ax_alp.set_yscale("log")
    clean_log_axis(ax_alp, "y")
    ax_alp.set_xlim(0.0, 48.0)
    ax_alp.set_ylim(3e-3, 1.0)
    ax_alp.set_xlabel(r"$t / M_0$")
    ax_alp.set_ylabel(r"Minimum lapse $\alpha_{\min}$")
    ax_alp.legend(loc=(0.45, 0.44), fontsize=7.8, frameon=False)

    # Bottom-right: Final horizon masses & charge vs q/m + extremal bound M_irr/M_CR -> 1/sqrt(2)
    mcrs = np.array([summary[n]["ah_M_cr"] for n in static_nms])
    mirrs = np.array([summary[n]["ah_M_irr"] for n in static_nms])
    qahs = np.array([summary[n]["ah_Q"] for n in static_nms])

    ax_mass.plot(qs, mcrs, "o-", color=PAL["blue"], ms=5, lw=1.5, label=r"$M_{\mathrm{CR}}/M_0$")
    ax_mass.plot(qs, mirrs, "s-", color=PAL["orange"], ms=4.5, lw=1.5, label=r"$M_{\mathrm{irr}}/M_0$")
    ax_mass.plot(qs, qahs, "^-", color=PAL["red"], ms=4.5, lw=1.5, label=r"$Q_{\mathrm{AH}}/M_0$")
    ax_mass.plot([1.0], [summary["A8_q100_boost"]["ah_M_cr"]], "o", color="k", mfc="none", ms=7)
    ax_mass.plot([1.0], [summary["A8_q100_boost"]["ah_M_irr"]], "s", color="k", mfc="none", ms=6.5)
    ax_mass.axhline(0.5, color="grey", lw=0.9, ls=":")
    ax_mass.set_xlim(-0.05, 1.06)
    ax_mass.set_ylim(0.0, 1.08)
    ax_mass.set_xlabel(r"Specific charge $q / m$")
    ax_mass.set_ylabel(r"Horizon mass and charge ($M_0$)")
    ax_mass.legend(loc="lower left", fontsize=7.8, frameon=False)

    save_pub_figure(fig, "fig2_extremal_ladder")


if __name__ == "__main__":
    main()
