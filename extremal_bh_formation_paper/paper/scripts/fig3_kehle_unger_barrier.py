#!/usr/bin/env python3
"""Figure 3: Kehle-Unger dynamical extremal charging across the Coulomb barrier (Campaign B1)."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, make_grid2x2_fig, save_pub_figure


RUN_BASE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/extremal_bh_prod")
DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "campaign_summary.json"
Q_SHELL2 = 0.90  # M2 = 0.4, q2/m2 = 2.25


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


def parse_p_in_2(nm):
    # Tag format: B1_cal_p035 or B1_2_p115 -> last token pXXX gives p_in_2 * 100
    tok = nm.split("_")[-1]
    return float(tok[1:]) / 100.0


def main():
    summary = json.loads(DATA_JSON.read_text())["runs"]
    b1_names = [nm for nm in summary if nm.startswith("B1_") and summary[nm].get("ah_formed")]
    b1_items = sorted(((parse_p_in_2(nm), nm) for nm in b1_names), key=lambda x: x[0])

    palette = [
        "#4F5D75", PAL["teal"], PAL["blue"], PAL["green"],
        PAL["orange"], PAL["red"], PAL["purple"],
    ]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0, fig_h=5.2, left=0.74, right_pad=0.66, gap_x=0.88,
        bottom=0.52, top_pad=0.32, gap_y=0.72,
    )
    ax_traj, ax_bar, ax_mq, ax_eps = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    ps, chi_qs, etas, epss, r_areals, mcrs, qahs = [], [], [], [], [], [], []
    for idx, (pin2, nm) in enumerate(b1_items):
        r = summary[nm]
        ps.append(pin2)
        chi_qs.append(r["ah_chi_Q"])
        etas.append(r["ah_Q"] / Q_SHELL2)
        epss.append(r["ah_eps_ext"])
        r_areals.append(r["ah_R_areal"])
        mcrs.append(r["ah_M_cr"])
        qahs.append(r["ah_Q"])

        hem = read_table(RUN_BASE / nm / f"{nm}.horizon_em_0.txt", 18)
        col = palette[idx % len(palette)]
        ls = "--" if pin2 >= 1.5 else "-"
        ax_traj.plot(hem[:, 1], hem[:, 9], color=col, ls=ls, lw=1.5, label=rf"$p_{{\mathrm{{in}}}}={pin2:.2f}$")

        if nm in ("B1_1_p000", "B1_cal_p055", "B1_2_p115", "B1_3_p160"):
            ax_mq.plot(hem[:, 1], hem[:, 8], color=col, ls="-", lw=1.5, label=rf"$M_{{\mathrm{{CR}}}}$ ({pin2:.2f})")
            ax_mq.plot(hem[:, 1], hem[:, 5], color=col, ls="--", lw=1.3)

    ps = np.asarray(ps)
    chi_qs = np.asarray(chi_qs)
    etas = np.asarray(etas)
    epss = np.asarray(epss)
    r_areals = np.asarray(r_areals)

    # Top-left: Dynamical charging chi_Q(t) from Schwarzschild seed
    ax_traj.axhline(1.0, **GUIDE)
    ax_traj.set_xlim(5.5, 42.0)
    ax_traj.set_ylim(-0.04, 1.05)
    ax_traj.set_xlabel(r"$t / M_0$")
    ax_traj.set_ylabel(r"Horizon $\chi_Q = Q_{\mathrm{AH}} / M_{\mathrm{CR}}$")
    ax_traj.legend(loc=(0.015, 0.32), ncol=1, fontsize=6.8, handlelength=1.3, frameon=False)

    # Top-right: Coulomb barrier curve (chi_Q and capture fraction eta_cap vs p_in)
    l1 = ax_bar.plot(ps, chi_qs, "o-", color=PAL["blue"], ms=5, lw=1.6, label=r"$\chi_Q$")
    l2 = ax_bar.plot(ps, etas, "s--", color=PAL["red"], ms=4.5, lw=1.5, label=r"$\eta_{\mathrm{cap}} = Q_{\mathrm{AH}}/Q_{\mathrm{shell}}$")
    ax_bar.axhline(1.0, **GUIDE)
    ax_bar.set_xlim(-0.06, max(ps) + 0.08)
    ax_bar.set_ylim(0.0, 1.08)
    ax_bar.set_xlabel(r"Shell radial momentum $p_{\mathrm{in},2}$")
    ax_bar.set_ylabel(r"$\chi_Q,\;\eta_{\mathrm{cap}}$")
    ax_bar.legend(loc="lower right", fontsize=8.0, frameon=False)

    # Bottom-left: M_CR (solid) and Q_AH (dashed) evolution for representative momenta
    ax_mq.set_xlim(5.5, 42.0)
    ax_mq.set_ylim(0.0, 1.48)
    ax_mq.set_xlabel(r"$t / M_0$")
    ax_mq.set_ylabel(r"$M_{\mathrm{CR}}$ (solid), $Q_{\mathrm{AH}}$ (dashed)")
    ax_mq.legend(loc="upper left", ncol=2, fontsize=7.2, frameon=False)

    # Bottom-right: Sub-extremality eps_ext and areal radius R_areal vs p_in
    l3 = ax_eps.plot(ps, epss, "o-", color=PAL["green"], ms=5, lw=1.5, label=r"$\varepsilon_{\mathrm{ext}}$")
    ax_r = ax_eps.twinx()
    l4 = ax_r.plot(ps, r_areals, "^--", color=PAL["orange"], ms=5, lw=1.4, label=r"$R_{\mathrm{areal}}/M_0$")
    ax_eps.set_xlim(-0.06, max(ps) + 0.08)
    ax_eps.set_ylim(0.35, 1.06)
    ax_r.set_ylim(0.95, 1.92)
    ax_eps.set_xlabel(r"Shell radial momentum $p_{\mathrm{in},2}$")
    ax_eps.set_ylabel(r"Sub-extremality $\varepsilon_{\mathrm{ext}}$", color=PAL["green"])
    ax_r.set_ylabel(r"Areal radius $R_{\mathrm{areal}} / M_0$", color=PAL["orange"])
    ax_eps.tick_params(axis="y", labelcolor=PAL["green"])
    ax_r.tick_params(axis="y", labelcolor=PAL["orange"], direction="in", which="both")
    lines = l3 + l4
    ax_eps.legend(lines, [l.get_label() for l in lines], loc=(0.38, 0.72), fontsize=8.0, frameon=False)

    save_pub_figure(fig, "fig3_kehle_unger_barrier")


if __name__ == "__main__":
    main()
