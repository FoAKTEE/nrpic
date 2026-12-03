#!/usr/bin/env python3
"""Figure 3: Kehle-Unger dynamical extremal charging across the Coulomb barrier under DEC + GPG."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, make_grid2x2_fig, save_pub_figure


DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "dec_gpg_summary.json"
Q_SHELL2 = 0.992


def main():
    dec = json.loads(DATA_JSON.read_text())
    runs = {r["name"]: r for r in dec["runs"]}
    dec_hem = dec["horizon_ts"]

    ku_runs = [
        r for r in runs.values()
        if r.get("group") == "B1_kehle_unger" and r.get("ah_formed") and r.get("p_in_2_input") is not None
    ]
    ku_runs.sort(key=lambda x: float(x["p_in_2_input"]))

    palette = [
        PAL["slate"], PAL["teal"], PAL["blue"], PAL["green"], PAL["red"], PAL["purple"],
    ]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.45,
        left=0.74,
        right_pad=0.66,
        gap_x=0.88,
        bottom=0.52,
        top_pad=0.35,
        gap_y=0.82,
    )
    ax_traj, ax_bar, ax_mq, ax_eps = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    ps, chi_qs, etas, epss, r_areals = [], [], [], [], []
    rep_nms = {"KU_1_pin000", "KU_2_pin055", "KU_4_pin115", "KU_6_pin175"}
    for idx, r in enumerate(ku_runs):
        nm = r["name"]
        pin2 = float(r["p_in_2_input"])
        ps.append(pin2)
        chi_qs.append(float(r["ah_chi_Q"]))
        etas.append(float(r["ah_Q"]) / Q_SHELL2)
        epss.append(float(r["ah_eps_ext"]))
        r_areals.append(float(r["ah_R_areal"]))

        h = dec_hem.get(nm)
        col = palette[idx % len(palette)]
        ls = "--" if pin2 >= 1.70 else "-"
        if h:
            t_arr = np.asarray(h["time"], dtype=float)
            m = t_arr <= 30.5 if nm != "KU_1_pin000" else t_arr <= 38.0
            ax_traj.plot(t_arr[m], np.asarray(h["chi_Q"], dtype=float)[m], color=col, ls=ls, lw=1.55, label=rf"$p_{{\mathrm{{in}},2}}={pin2:.2f}$")

            if nm in rep_nms:
                ax_mq.plot(t_arr[m], np.asarray(h["M_CR"], dtype=float)[m], color=col, ls="-", lw=1.55, label=rf"$p_{{\mathrm{{in}},2}}={pin2:.2f}$")
                ax_mq.plot(t_arr[m], np.asarray(h["Q_AH"], dtype=float)[m], color=col, ls="--", lw=1.3)

    ps = np.asarray(ps)
    chi_qs = np.asarray(chi_qs)
    etas = np.asarray(etas)
    epss = np.asarray(epss)
    r_areals = np.asarray(r_areals)

    # Top-left: Dynamical charging chi_Q(t) from Schwarzschild seed
    ax_traj.axhline(1.0, **GUIDE)
    ax_traj.set_xlim(5.5, 31.5)
    ax_traj.set_ylim(-0.04, 1.06)
    ax_traj.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_traj.set_ylabel(r"Horizon $\chi_Q = Q_{\mathrm{AH}} / M_{\mathrm{CR}}$")
    ax_traj.set_title("Dynamical horizon charging")
    ax_traj.legend(loc=(0.44, 0.14), ncol=2, fontsize=6.6, columnspacing=0.6, handlelength=1.3, frameon=False)

    # Top-right: Coulomb barrier curve (chi_Q and capture fraction eta_cap vs p_in_2)
    ax_bar.plot(ps, chi_qs, "o-", color=PAL["blue"], ms=4.8, lw=1.6, label=r"$\chi_Q$")
    ax_bar.plot(ps, etas, "s--", color=PAL["red"], ms=4.5, lw=1.5, label=r"$\eta_{\mathrm{cap}} = Q_{\mathrm{AH}}/Q_{\mathrm{shell}}$")
    ax_bar.axhline(1.0, **GUIDE)
    ax_bar.set_xlim(-0.08, max(ps) + 0.10)
    ax_bar.set_ylim(0.0, 1.09)
    ax_bar.set_xlabel(r"Shell radial momentum $p_{\mathrm{in},2}$", labelpad=-1)
    ax_bar.set_ylabel(r"$\chi_Q,\;\eta_{\mathrm{cap}}$")
    ax_bar.set_title("Coulomb barrier and turnover")
    ax_bar.legend(loc="lower right", fontsize=7.6, frameon=False)

    # Bottom-left: M_CR (solid) and Q_AH (dashed) evolution
    ax_mq.set_xlim(5.5, 31.5)
    ax_mq.set_ylim(0.0, 1.50)
    ax_mq.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_mq.set_ylabel(r"$M_{\mathrm{CR}}$ (solid), $Q_{\mathrm{AH}}$ (dashed)")
    ax_mq.set_title("Horizon mass and captured charge")
    ax_mq.legend(loc="upper left", ncol=2, fontsize=6.9, columnspacing=0.6, handlelength=1.35, frameon=False)

    # Bottom-right: Sub-extremality eps_ext and areal radius R_areal vs p_in_2
    l3 = ax_eps.plot(ps, epss, "o-", color=PAL["green"], ms=4.8, lw=1.55, label=r"$\varepsilon_{\mathrm{ext}}$")
    ax_r = ax_eps.twinx()
    l4 = ax_r.plot(ps, r_areals, "^--", color=PAL["orange"], ms=4.8, lw=1.45, label=r"$R_{\mathrm{areal}}/M_0$")
    ax_eps.set_xlim(-0.08, max(ps) + 0.10)
    ax_eps.set_ylim(0.38, 1.06)
    ax_r.set_ylim(0.92, 1.98)
    ax_eps.set_xlabel(r"Shell radial momentum $p_{\mathrm{in},2}$", labelpad=-1)
    ax_eps.set_ylabel(r"Sub-extremality $\varepsilon_{\mathrm{ext}}$", color=PAL["green"])
    ax_r.set_ylabel(r"Areal radius $R_{\mathrm{areal}} / M_0$", color=PAL["orange"])
    ax_eps.set_title("Extremality gap and horizon growth")
    ax_eps.tick_params(axis="y", labelcolor=PAL["green"])
    ax_r.tick_params(axis="y", labelcolor=PAL["orange"], direction="in", which="both")
    lines = l3 + l4
    ax_eps.legend(lines, [l.get_label() for l in lines], loc=(0.35, 0.72), fontsize=7.6, frameon=False)

    save_pub_figure(fig, "fig3_kehle_unger_barrier")


if __name__ == "__main__":
    main()
