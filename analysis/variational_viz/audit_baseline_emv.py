#!/usr/bin/env python3
"""Audit baseline collocated extremal_bh_prod runs: local divE/divB vs global charge & 1+log freeze-out."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cz_common import (
    GUIDE,
    PAL,
    clean_log_axis,
    make_grid2x2_fig,
    read_hst_table,
    save_fig_pair,
    write_json,
)

RUN_BASE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/extremal_bh_prod")
WORKTREE = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
SUMMARY_JSON = WORKTREE / "extremal_bh_formation_paper" / "paper" / "data" / "campaign_summary.json"
OUT_FIG_DIR = WORKTREE / "figures"
OUT_AUDIT_JSON = Path(__file__).resolve().parent / "baseline_emv_audit.json"


def main():
    summary = json.loads(SUMMARY_JSON.read_text())["runs"]

    conv_runs = [
        ("R1_coarse", r"Coarse ($N_0=32$)", PAL["orange"], "-"),
        ("A4_q095", r"Baseline ($N_0=64$)", PAL["blue"], "-"),
        ("R3_fine", r"Fine ($N_0=96$)", PAL["green"], "-"),
        ("R4_np_high", r"High $N_p$ ($N_0=64$)", PAL["purple"], "--"),
    ]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.35,
        left=0.76,
        right_pad=0.20,
        gap_x=0.84,
        bottom=0.52,
        top_pad=0.36,
        gap_y=0.78,
    )
    ax_dive, ax_divb, ax_dq, ax_lapse = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    audit = {"convergence_runs": {}, "ladder_freezeout": []}

    for nm, lbl, col, ls in conv_runs:
        cmap, arr = read_hst_table(RUN_BASE / nm / f"{nm}.extremal.hst")
        t = arr[:, cmap["time"]]
        rms_dive = np.maximum(arr[:, cmap["rms_divE"]], 1e-16)
        max_dive = np.maximum(arr[:, cmap["max_divE"]], 1e-16)
        max_divb = np.maximum(arr[:, cmap["max_divB"]], 1e-16)
        q_em = arr[:, cmap["Q_em"]]
        dq_rel = np.maximum(np.abs(q_em - q_em[0]) / max(abs(q_em[0]), 1e-30), 1e-16)
        rms_h = np.maximum(arr[:, cmap["rms_H"]], 1e-16)

        ax_dive.semilogy(t, rms_dive, color=col, ls=ls, lw=1.5, label=lbl)
        ax_divb.semilogy(t, max_divb, color=col, ls=ls, lw=1.5, label=lbl)
        ax_dq.semilogy(t, dq_rel, color=col, ls=ls, lw=1.4, label=lbl)

        late_mask = t >= 25.0
        audit["convergence_runs"][nm] = {
            "t_final": float(t[-1]),
            "rms_divE_init": float(rms_dive[0]),
            "rms_divE_max": float(np.max(rms_dive)),
            "rms_divE_late_median": float(np.median(rms_dive[late_mask])) if np.any(late_mask) else float(rms_dive[-1]),
            "max_divE_max": float(np.max(max_dive)),
            "max_divB_max": float(np.max(max_divb)),
            "max_divB_late_median": float(np.median(max_divb[late_mask])) if np.any(late_mask) else float(max_divb[-1]),
            "rel_dQ_em_max": float(np.max(dq_rel)),
            "rms_H_late_median": float(np.median(rms_h[late_mask])) if np.any(late_mask) else float(rms_h[-1]),
        }

    # Top-left: local RMS(div E - 4pi rho_Q) in baseline collocated solver
    ax_dive.set_xlim(0.0, 42.0)
    ax_dive.set_ylim(5e-5, 2.0e-1)
    clean_log_axis(ax_dive, "y")
    ax_dive.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_dive.set_ylabel(r"$\mathrm{RMS}(\nabla_h\cdot\mathcal{E} - 4\pi\rho_{\mathcal{Q}})$")
    ax_dive.set_title("Collocated local Gauss residual")
    ax_dive.legend(loc="lower right", fontsize=7.8, frameon=False)

    # Top-right: max |div B| in baseline collocated solver
    ax_divb.set_xlim(0.0, 42.0)
    ax_divb.set_ylim(1e-5, 25.0)
    clean_log_axis(ax_divb, "y")
    ax_divb.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_divb.set_ylabel(r"$\max|\nabla_h\cdot\mathcal{B}|$")
    ax_divb.set_title("Collocated magnetic divergence")
    ax_divb.legend(loc="upper right", ncol=2, fontsize=7.0, columnspacing=0.7, handlelength=1.4, frameon=False)

    # Bottom-left: global charge conservation (shows why global Q alone hides local divE!)
    ax_dq.set_xlim(0.0, 42.0)
    ax_dq.set_ylim(1e-16, 1e-12)
    clean_log_axis(ax_dq, "y")
    ax_dq.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_dq.set_ylabel(r"$|Q_{\mathrm{em}}(t) - Q_{\mathrm{em}}(0)| / Q_{\mathrm{em}}(0)$")
    ax_dq.set_title("Global charge conservation")
    ax_dq.legend(loc="upper left", fontsize=7.8, frameon=False)

    # Bottom-right: 1+log horizon lapse freeze-out vs sub-extremality eps_ext across ladder A0..A6 + A8
    ladder_nms = ["A0_q000", "A1_q050", "A2_q075", "A3_q090", "A4_q095", "A5_q098", "A6_q0995", "A8_q100_boost"]
    eps_arr, alp_ah_arr, alp_min_arr, chi_q_arr = [], [], [], []
    for nm in ladder_nms:
        r = summary[nm]
        eps_arr.append(r["ah_eps_ext"])
        alp_ah_arr.append(r["ah_alpha_mean"])
        alp_min_arr.append(r["alpha_min_end"])
        chi_q_arr.append(r["ah_chi_Q"])
        audit["ladder_freezeout"].append({
            "run": nm,
            "q_over_m": r["Q_p0"],
            "ah_chi_Q": r["ah_chi_Q"],
            "ah_eps_ext": r["ah_eps_ext"],
            "ah_alpha_mean": r["ah_alpha_mean"],
            "alpha_min_end": r["alpha_min_end"],
            "rms_divE_max": r["rms_divE_max"],
        })

    eps_arr = np.asarray(eps_arr)
    alp_ah_arr = np.asarray(alp_ah_arr)
    alp_min_arr = np.asarray(alp_min_arr)

    eps_ref = np.logspace(-1.05, 0.0, 60)
    ax_lapse.loglog(eps_ref, 0.38 * eps_ref, **GUIDE, label=r"$\propto \varepsilon_{\mathrm{ext}}$")
    ax_lapse.loglog(eps_arr[:-1], alp_ah_arr[:-1], "o-", color=PAL["blue"], ms=5, label=r"$1+\log$ $\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_lapse.loglog(eps_arr[:-1], alp_min_arr[:-1], "s--", color=PAL["red"], ms=4.5, label=r"$1+\log$ $\alpha_{\min}$")
    ax_lapse.loglog([eps_arr[-1]], [alp_ah_arr[-1]], "*", color="k", ms=8, label=r"Boosted $q/m=1$")

    ax_lapse.set_xlim(0.09, 1.25)
    ax_lapse.set_ylim(5e-3, 1.4)
    clean_log_axis(ax_lapse, "x")
    clean_log_axis(ax_lapse, "y")
    ax_lapse.set_xlabel(r"Horizon sub-extremality $\varepsilon_{\mathrm{ext}}$", labelpad=-1)
    ax_lapse.set_ylabel(r"Lapse ($\langle\alpha\rangle_{\mathrm{AH}},\,\alpha_{\min}$)")
    ax_lapse.set_title(r"$1+\log$ lapse freeze-out")
    ax_lapse.legend(loc="upper left", ncol=2, fontsize=7.2, columnspacing=0.8, handlelength=1.5, frameon=False)

    write_json(OUT_AUDIT_JSON, audit)
    save_fig_pair(fig, OUT_FIG_DIR, "wn_fig0_baseline_emv_audit")


if __name__ == "__main__":
    main()
