#!/usr/bin/env python3
"""Figure 2: Spherical extremal charge ladder under staggered DEC + GPG up to q/m = 0.9995."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEC_JSON = DATA_DIR / "dec_gpg_summary.json"
BASE_SUM_JSON = DATA_DIR / "campaign_summary.json"
BASE_TS_JSON = DATA_DIR / "baseline_ts.json"


def main():
    dec = json.loads(DEC_JSON.read_text())
    base_sum = json.loads(BASE_SUM_JSON.read_text())["runs"]
    base_ts = json.loads(BASE_TS_JSON.read_text())["extremal_ts"]

    runs = {r["name"]: r for r in dec["runs"]}
    dec_ts = dec["time_series"]
    dec_hem = dec["horizon_ts"]

    # Clean horizon window cutoff per run (avoids late boundary reflection artifacts while showing full plateaus)
    ladder = [
        ("L0_q000", 0.00, r"$q/m=0$", PAL["slate"], "-", 33.5),
        ("L1_q050", 0.50, r"$0.50$", PAL["teal"], "-", 16.5),
        ("L2_q075", 0.75, r"$0.75$", PAL["green"], "-", 25.0),
        ("L3_q090", 0.90, r"$0.90$", PAL["orange"], "-", 30.0),
        ("L4_q095", 0.95, r"$0.95$", PAL["blue"], "-", 30.0),
        ("L5_q098", 0.98, r"$0.98$", PAL["purple"], "-", 30.0),
        ("L6_q0995", 0.995, r"$0.995$", "#C2185B", "-", 31.5),
        ("L8_q09995", 0.9995, r"$0.9995$", PAL["red"], "-", 38.0),
        ("L10_q100_boost", 1.00, r"$1.00$ (boost)", "k", "--", 30.0),
    ]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.5,
        left=0.76,
        right_pad=0.20,
        gap_x=0.86,
        bottom=0.52,
        top_pad=0.35,
        gap_y=0.82,
    )
    ax_chi, ax_eps, ax_alp, ax_mass = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: chi_Q(t) up to chi_Q = 0.99873 (L8_q09995)
    for nm, qom, lbl, col, ls, t_cut in ladder:
        h = dec_hem.get(nm)
        if not h:
            continue
        t_arr = np.asarray(h["time"], dtype=float)
        c_arr = np.asarray(h["chi_Q"], dtype=float)
        m = t_arr <= t_cut
        ax_chi.plot(t_arr[m], c_arr[m], color=col, ls=ls, lw=1.5, label=lbl)

    ax_chi.axhline(1.0, **GUIDE)
    ax_chi.set_xlim(5.5, 38.5)
    ax_chi.set_ylim(-0.04, 1.07)
    ax_chi.set_ylabel(r"Horizon charge ratio $\chi_Q$")
    ax_chi.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_chi.set_title("Approach to extremality")
    ax_chi.legend(loc="lower right", ncol=2, fontsize=6.7, columnspacing=0.6, handlelength=1.4, frameon=False)

    # Top-right: eps_ext and <alpha>_AH vs q/m (DEC+GPG vs 1+log freeze-out)
    static_nms = [
        "L0_q000", "L1_q050", "L2_q075", "L3_q090", "L4_q095",
        "L5_q098", "L6_q0995", "L7_q0999", "L8_q09995",
    ]
    qs = np.array([float(runs[n]["q_over_m_input"]) for n in static_nms])
    eps = np.array([float(runs[n]["ah_eps_ext"]) for n in static_nms])
    alps = np.array([float(runs[n]["ah_alpha_mean"]) for n in static_nms])

    ax_eps.plot(qs, eps, "o-", color=PAL["blue"], ms=4.5, lw=1.55, label=r"GPG $\varepsilon_{\mathrm{ext}}$")
    ax_eps.plot(qs, alps, "s-", color=PAL["red"], ms=4.3, lw=1.5, label=r"GPG $\langle\alpha\rangle_{\mathrm{AH}}$")

    # Contrast with 1+log trumpet freeze-out from baseline ladder + DEC 1+log at 0.999
    base_nms = ["A0_q000", "A1_q050", "A2_q075", "A3_q090", "A4_q095", "A5_q098", "A6_q0995"]
    q_1p = [float(base_sum[n]["Q_p0"]) for n in base_nms]
    a_1p = [float(base_sum[n]["ah_alpha_mean"]) for n in base_nms]
    if "D_dec_esirk_1plog_q0999" in runs and runs["D_dec_esirk_1plog_q0999"].get("ah_alpha_mean"):
        q_1p.append(0.999)
        a_1p.append(float(runs["D_dec_esirk_1plog_q0999"]["ah_alpha_mean"]))
    ax_eps.plot(q_1p, a_1p, "v:", color="k", mfc="white", ms=4.5, lw=1.2, label=r"$1+\log$ $\langle\alpha\rangle_{\mathrm{AH}}$")

    ax_eps.plot([1.0], [float(runs["L10_q100_boost"]["ah_eps_ext"])], "*", color="k", ms=7.5, label=r"Boosted ($q/m=1$)")
    ax_eps.plot([1.0], [float(runs["L10_q100_boost"]["ah_alpha_mean"])], "*", color=PAL["red"], ms=7.5)
    ax_eps.set_xlim(-0.05, 1.06)
    ax_eps.set_ylim(0.0, 1.07)
    ax_eps.set_xlabel(r"Specific charge $q / m$", labelpad=-1)
    ax_eps.set_ylabel(r"$\varepsilon_{\mathrm{ext}},\;\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_eps.set_title(r"Sub-extremality and horizon lapse")
    ax_eps.legend(loc=(0.02, 0.55), fontsize=6.8, frameon=False)

    # Bottom-left: central lapse alpha_min(t) including static 3D MP equilibrium L9_q100_mp_eq
    lapse_specs = [
        (dec_ts, "L9_q100_mp_eq", r"$q/m=1$ static MP", PAL["green"], "-"),
        (dec_ts, "D_dec_gpg_tetrad_q0999", r"$0.999$ (GPG)", PAL["blue"], "-"),
        (dec_ts, "L8_q09995", r"$0.9995$ (GPG)", PAL["red"], "-"),
        (dec_ts, "D_dec_esirk_1plog_q0999", r"$0.999$ ($1+\log$)", "k", "--"),
        (base_ts, "A0_q000", r"$q/m=0$ ($1+\log$)", PAL["slate"], "-."),
    ]
    for src_d, nm, lbl, col, ls in lapse_specs:
        d = src_d.get(nm)
        if d:
            ax_alp.plot(d["time"], np.maximum(d["alpha_min"], 1e-3), color=col, ls=ls, lw=1.5, label=lbl)
    ax_alp.set_yscale("log")
    clean_log_axis(ax_alp, "y")
    ax_alp.set_xlim(0.0, 38.5)
    ax_alp.set_ylim(1.0e-3, 1.35)
    ax_alp.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_alp.set_ylabel(r"Minimum lapse $\alpha_{\min}$")
    ax_alp.set_title("Static balance vs collapse lapse")
    ax_alp.legend(loc="lower left", ncol=2, fontsize=6.5, columnspacing=0.6, handlelength=1.35, frameon=False)

    # Bottom-right: Final horizon masses & charge vs q/m approaching M_irr/M_CR -> 1/2
    mcrs = np.array([float(runs[n]["ah_M_cr"]) for n in static_nms])
    mirrs = np.array([float(runs[n]["ah_M_irr"]) for n in static_nms])
    qahs = np.array([float(runs[n]["ah_Q"]) for n in static_nms])

    ax_mass.plot(qs, mcrs, "o-", color=PAL["blue"], ms=4.5, lw=1.55, label=r"$M_{\mathrm{CR}}/M_0$")
    ax_mass.plot(qs, mirrs, "s-", color=PAL["orange"], ms=4.3, lw=1.5, label=r"$M_{\mathrm{irr}}/M_0$")
    ax_mass.plot(qs, qahs, "^-", color=PAL["red"], ms=4.5, lw=1.5, label=r"$Q_{\mathrm{AH}}/M_0$")
    ax_mass.plot([1.0], [float(runs["L10_q100_boost"]["ah_M_cr"])], "o", color="k", mfc="none", ms=6.8)
    ax_mass.plot([1.0], [float(runs["L10_q100_boost"]["ah_M_irr"])], "s", color="k", mfc="none", ms=6.3)
    ax_mass.axhline(0.5, color="grey", lw=0.9, ls=":")
    ax_mass.set_xlim(-0.05, 1.06)
    ax_mass.set_ylim(0.0, 1.14)
    ax_mass.set_xlabel(r"Specific charge $q / m$", labelpad=-1)
    ax_mass.set_ylabel(r"Horizon mass and charge ($M_0$)")
    ax_mass.set_title("Christodoulou–Ruffini horizon budget")
    ax_mass.legend(loc="lower right", fontsize=7.4, frameon=False)

    save_pub_figure(fig, "fig2_extremal_ladder")


if __name__ == "__main__":
    main()
