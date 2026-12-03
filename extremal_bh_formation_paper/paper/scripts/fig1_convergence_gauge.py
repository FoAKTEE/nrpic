#!/usr/bin/env python3
"""Figure 1: Grid convergence, staggered DEC local Gauss and divergence-B conservation, and GPG gauge."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEC_JSON = DATA_DIR / "dec_gpg_summary.json"
BASE_TS_JSON = DATA_DIR / "baseline_ts.json"


def main():
    dec = json.loads(DEC_JSON.read_text())
    base = json.loads(BASE_TS_JSON.read_text())

    dec_ts = dec["time_series"]
    dec_mx = dec["maxwell_ts"]
    dec_hem = dec["horizon_ts"]
    base_ts = base["extremal_ts"]
    base_hem = base["horizon_ts"]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.45,
        left=0.78,
        right_pad=0.18,
        gap_x=0.86,
        bottom=0.52,
        top_pad=0.35,
        gap_y=0.82,
    )
    ax_h, ax_dive, ax_divb, ax_alp = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: Hamiltonian constraint RMS(H) — baseline grid convergence (q/m=0.95) + GPG vs 1+log (q/m=0.999)
    for nm, lbl, col, ls in (
        ("R1_coarse", r"$N_0=32$ ($q/m=0.95$)", PAL["orange"], ":"),
        ("A4_q095", r"$N_0=64$ ($q/m=0.95$)", PAL["blue"], "--"),
        ("R3_fine", r"$N_0=96$ ($q/m=0.95$)", PAL["teal"], "-."),
    ):
        d = base_ts.get(nm)
        if d:
            ax_h.semilogy(d["time"], np.maximum(d["rms_H"], 1e-16), color=col, ls=ls, lw=1.4, label=lbl)

    for nm, lbl, col, ls in (
        ("D_dec_esirk_1plog_q0999", r"DEC, $1+\log$ ($0.999$)", PAL["green"], "-"),
        ("D_dec_gpg_tetrad_q0999", r"DEC + GPG ($0.999$)", PAL["red"], "-"),
    ):
        d = dec_ts.get(nm)
        if d:
            ax_h.semilogy(d["time"], np.maximum(d["rms_H"], 1e-16), color=col, ls=ls, lw=1.55, label=lbl)

    ax_h.set_xlim(0.0, 42.0)
    ax_h.set_ylim(8.0e-6, 2.5e-1)
    clean_log_axis(ax_h, "y")
    ax_h.set_ylabel(r"$\mathrm{RMS}(\mathcal{H})$")
    ax_h.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_h.set_title("Constraint convergence and GPG stability")
    ax_h.legend(loc="upper left", ncol=1, fontsize=6.9, frameon=False)

    # Top-right: Local Gauss-law residual RMS(div E - 4pi rho_Q) (collocated vs staggered DEC + Esirkepov)
    for nm, lbl, col, ls in (
        ("D_colloc_nodedner_1plog_q098", r"Collocated, no clean ($0.98$)", PAL["orange"], ":"),
        ("D_colloc_dedner_1plog_q098", r"Collocated + cleaning ($0.98$)", PAL["blue"], "--"),
        ("D_dec_gpg_tetrad_q0999", r"DEC + Esirkepov + GPG ($0.999$)", PAL["purple"], "-."),
        ("D_dec_esirk_1plog_q098", r"DEC + Esirkepov, $1+\log$ ($0.98$)", PAL["green"], "-"),
        ("D_dec_gpg_tetrad_q098", r"DEC + Esirkepov + GPG ($0.98$)", PAL["red"], "-"),
    ):
        d = dec_mx.get(nm) or dec_ts.get(nm)
        if d:
            ax_dive.semilogy(d["time"], np.maximum(d["rms_divE"], 1e-16), color=col, ls=ls, lw=1.5, label=lbl)

    ax_dive.set_xlim(0.0, 38.5)
    ax_dive.set_ylim(2.0e-9, 3.0e-1)
    clean_log_axis(ax_dive, "y")
    ax_dive.set_ylabel(r"$\mathrm{RMS}(\nabla_h\cdot\mathcal{E} - 4\pi\rho_{\mathcal{Q}})$")
    ax_dive.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_dive.set_title("Local Gauss-law conservation")
    ax_dive.legend(loc="lower right", fontsize=6.4, frameon=False)

    # Bottom-left: Local max|div B| (q/m=0.999, 12-order DEC drop) + global |dQ_em|/Q_em (~1e-15)
    for nm, lbl, col, ls in (
        ("D_colloc_nodedner_1plog_q0999", r"Collocated, no clean ($0.999$)", PAL["orange"], ":"),
        ("D_colloc_dedner_1plog_q0999", r"Collocated + cleaning ($0.999$)", PAL["blue"], "--"),
        ("D_dec_gpg_tetrad_q0999", r"DEC + GPG ($0.999$, $\Phi=0$)", PAL["red"], "-"),
        ("D_dec_esirk_1plog_q0999", r"DEC, $1+\log$ ($0.999$, $\Phi=0$)", PAL["green"], "-"),
    ):
        d = dec_mx.get(nm) or dec_ts.get(nm)
        if d:
            t_arr = np.asarray(d["time"], dtype=float)
            v_arr = np.asarray(d["max_divB"], dtype=float)
            m = t_arr > 0.0
            ax_divb.semilogy(t_arr[m], np.maximum(v_arr[m], 1e-16), color=col, ls=ls, lw=1.5, label=lbl)

    d_q = dec_ts.get("D_dec_gpg_tetrad_q0999")
    if d_q:
        t_q = np.asarray(d_q["time"], dtype=float)
        dq = np.maximum(np.asarray(d_q["rel_dQ_em"], dtype=float), 1.5e-16)
        m = t_q > 0.0
        ax_divb.semilogy(t_q[m], dq[m], color="k", ls="-.", lw=1.25, label=r"Global $|\Delta Q_{\mathrm{em}}|/Q_{\mathrm{em}}$")

    ax_divb.set_xlim(0.0, 38.5)
    ax_divb.set_ylim(1.0e-16, 6.0)
    clean_log_axis(ax_divb, "y")
    ax_divb.set_ylabel(r"$\max|\nabla_h\cdot\mathcal{B}|,\;|\Delta Q_{\mathrm{em}}|/Q_{\mathrm{em}}$")
    ax_divb.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_divb.set_title("Magnetic divergence and global charge")
    ax_divb.legend(loc=(0.24, 0.34), fontsize=6.7, frameon=False)

    # Bottom-right: Horizon mean lapse <alpha>_AH — GPG eliminates 1+log trumpet freeze-out
    for nm, lbl, col, ls in (
        ("D_dec_gpg_tetrad_q098", r"GPG ($q/m=0.98$)", PAL["blue"], "-"),
        ("D_dec_gpg_tetrad_q0999", r"GPG ($q/m=0.999$)", PAL["red"], "-"),
        ("D_dec_esirk_1plog_q098", r"$1+\log$ ($q/m=0.98$)", PAL["blue"], "--"),
        ("D_dec_esirk_1plog_q0999", r"$1+\log$ ($q/m=0.999$)", PAL["red"], "--"),
    ):
        h = dec_hem.get(nm)
        if h:
            ax_alp.plot(h["time"], h["alpha_mean"], color=col, ls=ls, lw=1.55, label=lbl)

    for nm, lbl, col, ls in (
        ("A4_q095", r"$1+\log$ ($q/m=0.95$)", PAL["slate"], ":"),
        ("G1_mixed_slicing", r"Mixed slicing ($q/m=0.95$)", PAL["green"], "-."),
    ):
        h = base_hem.get(nm)
        if h:
            ax_alp.plot(h["time"], h["alpha_mean"], color=col, ls=ls, lw=1.35, label=lbl)

    ax_alp.set_xlim(18.0, 42.0)
    ax_alp.set_ylim(0.09, 0.42)
    ax_alp.set_ylabel(r"Horizon mean lapse $\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_alp.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_alp.set_title(r"Horizon lapse: GPG vs $1+\log$")
    ax_alp.legend(loc="upper right", ncol=2, fontsize=6.5, columnspacing=0.6, handlelength=1.4, frameon=False)

    save_pub_figure(fig, "fig1_convergence_gauge")


if __name__ == "__main__":
    main()
