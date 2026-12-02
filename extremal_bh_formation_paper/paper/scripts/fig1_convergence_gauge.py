#!/usr/bin/env python3
"""Figure 1: Grid convergence, particle stability, slicing invariance, and discrete charge conservation."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


RUN_BASE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/extremal_bh_prod")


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
    runs = [
        ("R1_coarse", r"Coarse ($N_0=32$)", PAL["orange"], "-"),
        ("A4_q095", r"Baseline ($N_0=64$)", PAL["blue"], "-"),
        ("R3_fine", r"Fine ($N_0=96$)", PAL["green"], "-"),
        ("R4_np_high", r"High $N_p$ ($N_0=64$)", PAL["purple"], "--"),
        ("G1_mixed_slicing", r"Mixed slicing ($N_0=64$)", PAL["red"], "-."),
    ]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0, fig_h=5.2, left=0.76, right_pad=0.18, gap_x=0.80,
        bottom=0.52, top_pad=0.32, gap_y=0.72,
    )
    ax_h, ax_chi, ax_dq, ax_alp = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    for nm, label, col, ls in runs:
        rdir = RUN_BASE / nm
        ext = read_table(rdir / f"{nm}.extremal.hst", 30)
        hem = read_table(rdir / f"{nm}.horizon_em_0.txt", 18)
        t_ext = ext[:, 1]
        rms_h = np.maximum(ext[:, 15], 1e-16)
        q_em = ext[:, 8]
        dq_rel = np.maximum(np.abs(q_em - q_em[0]) / max(abs(q_em[0]), 1e-30), 1e-16)

        ax_h.semilogy(t_ext, rms_h, color=col, ls=ls, lw=1.5, label=label)
        ax_dq.semilogy(t_ext, dq_rel, color=col, ls=ls, lw=1.4, label=label)

        if len(hem) > 0:
            ax_chi.plot(hem[:, 1], hem[:, 9], color=col, ls=ls, lw=1.5, label=label)
            if nm in ("A4_q095", "G1_mixed_slicing", "R3_fine"):
                ax_alp.plot(hem[:, 1], hem[:, 13], color=col, ls=ls, lw=1.5, label=label)

    ax_h.set_xlim(0.0, 42.0)
    ax_h.set_ylim(2e-5, 2e-2)
    clean_log_axis(ax_h, "y")
    ax_h.set_ylabel(r"$\mathrm{RMS}(\mathcal{H})$")
    ax_h.set_xlabel(r"$t / M_0$")
    ax_h.legend(loc="upper right", fontsize=8.0, frameon=False)

    ax_chi.set_xlim(23.0, 42.0)
    ax_chi.set_ylim(0.92, 0.972)
    ax_chi.set_ylabel(r"Horizon $\chi_Q = Q_{\mathrm{AH}} / M_{\mathrm{CR}}$")
    ax_chi.set_xlabel(r"$t / M_0$")
    ax_chi.legend(loc="lower right", fontsize=8.0, frameon=False)

    ax_dq.set_xlim(0.0, 42.0)
    ax_dq.set_ylim(1e-16, 1e-12)
    clean_log_axis(ax_dq, "y")
    ax_dq.set_ylabel(r"$|Q_{\mathrm{em}}(t) - Q_{\mathrm{em}}(0)| / Q_{\mathrm{em}}(0)$")
    ax_dq.set_xlabel(r"$t / M_0$")

    ax_alp.axhline(0.190, color="grey", lw=0.9, ls=":")
    ax_alp.set_xlim(23.0, 42.0)
    ax_alp.set_ylim(0.166, 0.214)
    ax_alp.set_ylabel(r"Horizon mean lapse $\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_alp.set_xlabel(r"$t / M_0$")
    ax_alp.legend(loc="lower right", fontsize=8.0, frameon=False)

    save_pub_figure(fig, "fig1_convergence_gauge")


if __name__ == "__main__":
    main()
