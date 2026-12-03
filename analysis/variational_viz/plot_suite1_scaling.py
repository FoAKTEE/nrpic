#!/usr/bin/env python3
"""Working-note Figure 1: Raw 8-GPU NVIDIA B200 throughput, strong/weak scaling & MPI parity."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cz_common import (
    GUIDE,
    PAL,
    clean_log_axis,
    disable_minor_x,
    make_grid2x2_fig,
    save_fig_pair,
)

WORKTREE = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
DATA_JSON = WORKTREE / "campaigns" / "data" / "suite1_gpu_scaling.json"
OUT_FIG_DIR = WORKTREE / "figures"


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = payload["runs"]
    parity = payload.get("mpi_parity", {})

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.40,
        left=0.76,
        right_pad=0.20,
        gap_x=0.84,
        bottom=0.52,
        top_pad=0.36,
        gap_y=0.78,
    )
    ax_str, ax_weak, ax_part, ax_par = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: Strong scaling speedup at N_p = 1e6 across 1..8 B200 GPUs
    g_ideal = np.array([1.0, 2.0, 4.0, 8.0])
    ax_str.plot(g_ideal, g_ideal, **GUIDE, label="Ideal linear")
    mode_meta = [
        ("wu_most_std", "Standard NRPIC", PAL["blue"], "o-"),
        ("var_nrpic", "Variational ITD", PAL["red"], "s-"),
    ]
    for mode, lbl, col, fmt in mode_meta:
        sub = sorted(
            [r for r in runs if r["kind"] == "strong_scaling" and r["mode"] == mode and r.get("speedup")],
            key=lambda x: x["ngpu"],
        )
        if sub:
            ax_str.plot([r["ngpu"] for r in sub], [r["speedup"] for r in sub], fmt, color=col, ms=5.0, label=lbl)
    ax_str.set_xticks([1, 2, 4, 8])
    disable_minor_x(ax_str)
    ax_str.set_xlim(0.7, 8.5)
    ax_str.set_ylim(0.5, 8.8)
    ax_str.grid(True, color="#B0B0B0", lw=0.5, alpha=0.5)
    ax_str.set_xlabel(r"GPU count $N_{\mathrm{GPU}}$ (B200)", labelpad=-1)
    ax_str.set_ylabel(r"Strong speedup $S(N_{\mathrm{GPU}})$")
    ax_str.set_title(r"Strong scaling ($N_p = 10^6$)")
    ax_str.legend(loc="upper left", fontsize=7.8, frameon=False)

    # Top-right: Weak scaling efficiency (250k particles/GPU up to 2e6)
    ax_weak.axhline(1.0, **GUIDE, label="Ideal")
    for mode, lbl, col, fmt in mode_meta:
        sub = sorted(
            [r for r in runs if r["kind"] == "weak_scaling" and r["mode"] == mode and r.get("weak_efficiency")],
            key=lambda x: x["ngpu"],
        )
        if sub:
            ax_weak.plot(
                [r["ngpu"] for r in sub],
                [r["weak_efficiency"] for r in sub],
                fmt,
                color=col,
                ms=5.0,
                label=lbl,
            )
    ax_weak.set_xticks([1, 2, 4, 8])
    disable_minor_x(ax_weak)
    ax_weak.set_xlim(0.7, 8.5)
    ax_weak.set_ylim(0.0, 1.18)
    ax_weak.grid(True, color="#B0B0B0", lw=0.5, alpha=0.5)
    ax_weak.set_xlabel(r"GPU count $N_{\mathrm{GPU}}$ ($2.5\times 10^5$/GPU)", labelpad=-1)
    ax_weak.set_ylabel(r"Weak efficiency $\eta_{\mathrm{weak}}$")
    ax_weak.set_title("Weak scaling (clustered halo)")
    ax_weak.legend(loc=(0.43, 0.50), fontsize=7.8, frameon=False)

    # Bottom-left: Raw 8-GPU particle throughput (M particle-steps/s) vs N_p = 1e5..2e6
    p_modes = [
        ("wu_most_std", "Standard NRPIC", PAL["blue"], "o-"),
        ("var_nrpic", "Variational ITD", PAL["red"], "s-"),
        ("var_sidm", "Var. + AP-AW SIDM", PAL["green"], "^--"),
        ("var_emv_dec", "Var. + DEC EMV", PAL["orange"], "d:"),
    ]
    for mode, lbl, col, fmt in p_modes:
        sub = sorted(
            [
                r
                for r in runs
                if r["kind"] in ("particle_scaling", "particle_scaling_link")
                and r["mode"] == mode
                and r.get("particle_steps_per_s")
            ],
            key=lambda x: x["np"],
        )
        if sub:
            xs = [r["np"] for r in sub]
            ys = [r["particle_steps_per_s"] / 1.0e6 for r in sub]
            ax_part.loglog(xs, ys, fmt, color=col, ms=4.8, label=lbl)
    ax_part.set_xlim(7.5e4, 2.7e6)
    ax_part.set_ylim(0.45, 90.0)
    ax_part.grid(True, which="both", color="#B0B0B0", lw=0.45, alpha=0.45)
    clean_log_axis(ax_part, "y")
    ax_part.set_xlabel(r"Particle count $N_p$", labelpad=-1)
    ax_part.set_ylabel(r"Throughput $[10^6\,\mathrm{part\cdot step\,s^{-1}}]$")
    ax_part.set_title("8x B200 particle throughput")
    ax_part.legend(loc="upper left", ncol=1, fontsize=7.2, frameon=False)

    # Bottom-right: 1-GPU vs 8-GPU MPI parity residuals (sum_m diff is identically 0.0)
    metrics = [
        ("max_rel_diff_sum_mW", r"$\Delta\sum mW$"),
        ("max_rel_diff_int_E", r"$\Delta\int E$"),
        ("max_rel_diff_alpha_probe", r"$\Delta\alpha_c$"),
        ("max_traj_mom_diff", r"$\Delta u_{\mathrm{tr}}$"),
        ("max_traj_pos_diff", r"$\Delta x_{\mathrm{tr}}$"),
    ]
    x_pos = np.arange(len(metrics), dtype=float)
    pair_order = [
        ("parity_wu_most_std_N100000", r"Std ($10^5$)", PAL["blue"]),
        ("strong_wu_most_std_N1000000", r"Std ($10^6$)", PAL["teal"]),
        ("parity_var_nrpic_N100000", r"Var ($10^5$)", PAL["red"]),
        ("strong_var_nrpic_N1000000", r"Var ($10^6$)", PAL["orange"]),
    ]
    valid_pairs = [(k, lbl, col, parity[k]) for k, lbl, col in pair_order if k in parity and parity[k].get("valid")]
    width = 0.76 / max(len(valid_pairs), 1)
    for idx, (_, short_lbl, col, pval) in enumerate(valid_pairs):
        vals = [max(float(pval.get(mk) or 1.5e-17), 1.5e-17) for mk, _ in metrics]
        offs = (idx - 0.5 * (len(valid_pairs) - 1)) * width
        ax_par.bar(x_pos + offs, vals, width=width * 0.88, color=col, alpha=0.88, label=short_lbl)
    ax_par.axhline(2.220446e-16, **GUIDE, label=r"$\epsilon_{\mathrm{mach}}$")
    ax_par.set_yscale("log")
    ax_par.set_ylim(1e-17, 1e-12)
    clean_log_axis(ax_par, "y")
    ax_par.set_xticks(x_pos)
    ax_par.set_xticklabels([m[1] for m in metrics], fontsize=7.8)
    disable_minor_x(ax_par)
    ax_par.set_ylabel("1-GPU vs 8-GPU max diff")
    ax_par.set_title("8-GPU MPI parity audit")
    if valid_pairs:
        ax_par.legend(loc="upper left", ncol=2, fontsize=6.8, columnspacing=0.6, handlelength=1.4, frameon=False)

    save_fig_pair(fig, OUT_FIG_DIR, "wn_fig1_gpu_scaling_raw")


if __name__ == "__main__":
    main()
