#!/usr/bin/env python3
"""Generate Figure 10: Multi-rank strong/weak parallel scaling and particle-count efficiency."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "scaling_summary.json"


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = payload["runs"]
    parity = payload.get("mpi_parity", {})

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.40,
        left=0.76,
        right_pad=0.18,
        gap_x=0.84,
        bottom=0.52,
        top_pad=0.35,
        gap_y=0.82,
    )
    ax_str, ax_weak, ax_part, ax_par = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    ranks_ideal = np.array([1.0, 2.0, 4.0, 8.0])
    ax_str.plot(ranks_ideal, ranks_ideal, **GUIDE, label="Ideal scaling")
    for mode, lbl, col, fmt in (
        ("wu_most_std", "Standard reference", PAL["blue"], "o-"),
        ("var_nrpic", "Variational ITD", PAL["red"], "s-"),
    ):
        sub = sorted(
            [r for r in runs if r["kind"] == "strong_scaling" and r["mode"] == mode and r.get("speedup")],
            key=lambda x: x["n_ranks"],
        )
        if sub:
            ax_str.plot([r["n_ranks"] for r in sub], [r["speedup"] for r in sub], fmt, color=col, ms=5.0, label=lbl)
    ax_str.set_xticks([1, 2, 4, 8])
    ax_str.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax_str.set_xlim(0.7, 8.5)
    ax_str.set_ylim(0.5, 8.8)
    ax_str.grid(True, color="#B0B0B0", lw=0.5, alpha=0.5)
    ax_str.set_xlabel(r"MPI ranks $N_{\mathrm{rank}}$", labelpad=-1)
    ax_str.set_ylabel(r"Strong speedup $S(N_{\mathrm{rank}})$")
    ax_str.set_title(r"Strong scaling ($N_p = 10^6$)")
    ax_str.legend(loc="upper left", fontsize=8.0, frameon=False)

    ax_weak.axhline(1.0, **GUIDE, label="Ideal")
    for mode, lbl, col, fmt in (
        ("wu_most_std", "Standard reference", PAL["blue"], "o-"),
        ("var_nrpic", "Variational ITD", PAL["red"], "s-"),
    ):
        sub = sorted(
            [r for r in runs if r["kind"] == "weak_scaling" and r["mode"] == mode and r.get("weak_efficiency")],
            key=lambda x: x["n_ranks"],
        )
        if sub:
            ax_weak.plot(
                [r["n_ranks"] for r in sub],
                [r["weak_efficiency"] for r in sub],
                fmt,
                color=col,
                ms=5.0,
                label=lbl,
            )
    ax_weak.set_xticks([1, 2, 4, 8])
    ax_weak.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax_weak.set_xlim(0.7, 8.5)
    ax_weak.set_ylim(0.0, 1.18)
    ax_weak.grid(True, color="#B0B0B0", lw=0.5, alpha=0.5)
    ax_weak.set_xlabel(r"MPI ranks $N_{\mathrm{rank}}$ ($2.5\times 10^5$/rank)", labelpad=-1)
    ax_weak.set_ylabel(r"Weak efficiency $\eta_{\mathrm{weak}}$")
    ax_weak.set_title("Weak scaling (clustered halo)")
    ax_weak.legend(loc=(0.38, 0.50), fontsize=7.8, frameon=False)

    # Bottom-left: Normalized particle throughput ratio across N_p = 1e5..2e6 on 8 ranks
    for mode, lbl, col, fmt in (
        ("wu_most_std", "Standard reference", PAL["blue"], "o-"),
        ("var_nrpic", "Variational ITD", PAL["red"], "s-"),
        ("var_sidm", "Var. + AP-AW", PAL["green"], "^--"),
        ("var_emv_dec", "Var. + DEC EMV", PAL["orange"], "d:"),
    ):
        sub = sorted(
            [
                r
                for r in runs
                if r["kind"] in ("particle_scaling", "particle_scaling_link")
                and r["mode"] == mode
                and r.get("rel_particle_throughput")
            ],
            key=lambda x: x["n_particles"],
        )
        if sub:
            ax_part.loglog(
                [r["n_particles"] for r in sub],
                [r["rel_particle_throughput"] for r in sub],
                fmt,
                color=col,
                ms=4.8,
                label=lbl,
            )
    ax_part.set_xlim(7.5e4, 2.7e6)
    ax_part.set_ylim(0.14, 30.0)
    ax_part.grid(True, which="both", color="#B0B0B0", lw=0.45, alpha=0.45)
    clean_log_axis(ax_part, "y")
    ax_part.set_xlabel(r"Particle count $N_p$", labelpad=-1)
    ax_part.set_ylabel(r"Normalized particle rate $\mathcal{R}/\mathcal{R}_0$")
    ax_part.set_title(r"Multi-physics scaling ($N_{\mathrm{rank}} = 8$)")
    ax_part.legend(loc="upper left", fontsize=7.4, frameon=False)

    # Bottom-right: Single-rank vs eight-rank MPI parity (sum_m diff is identically 0.0)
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
        ("strong_wu_most_std_N1000000", r"Std ($10^6$)", "#008080"),
        ("parity_var_nrpic_N100000", r"Var ($10^5$)", PAL["red"]),
        ("strong_var_nrpic_N1000000", r"Var ($10^6$)", PAL["orange"]),
    ]
    valid_pairs = [(k, lbl, col, parity[k]) for k, lbl, col in pair_order if k in parity]
    width = 0.76 / max(len(valid_pairs), 1)
    for idx, (_, lbl, col, pval) in enumerate(valid_pairs):
        vals = [max(float(pval.get(mk) or 1.5e-17), 1.5e-17) for mk, _ in metrics]
        offs = (idx - 0.5 * (len(valid_pairs) - 1)) * width
        ax_par.bar(x_pos + offs, vals, width=width * 0.88, color=col, alpha=0.88, label=lbl)
    ax_par.axhline(2.220446e-16, **GUIDE, label=r"$\epsilon_{\mathrm{mach}}$")
    ax_par.set_yscale("log")
    ax_par.set_ylim(1e-17, 1e-12)
    clean_log_axis(ax_par, "y")
    ax_par.set_xticks(x_pos)
    ax_par.set_xticklabels([m[1] for m in metrics], fontsize=7.8)
    ax_par.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax_par.set_ylabel(r"$N_{\mathrm{rank}}=1$ vs $8$ residual")
    ax_par.set_title("Domain-decomposition parity")
    if valid_pairs:
        ax_par.legend(loc="upper left", ncol=2, fontsize=6.8, columnspacing=0.6, handlelength=1.4, frameon=False)

    save_pub_figure(fig, "fig10_parallel_scaling")


if __name__ == "__main__":
    main()
