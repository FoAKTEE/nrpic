#!/usr/bin/env python3
"""Working-note Figure 4: Suite 4 staggered DEC+Esirkepov vs collocated ablation and GPG extremal collapse."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cz_common import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_fig_pair

WORKTREE = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
RAW_S4_JSON = WORKTREE / "campaigns" / "data" / "suite4_dec_gpg_extremal.json"
SYNC_S4_JSON = WORKTREE / "covariant_gr_variational_paper" / "paper" / "data" / "dec_gpg_3d_summary.json"
BASE_JSON = WORKTREE / "extremal_bh_formation_paper" / "paper" / "data" / "campaign_summary.json"
OUT_FIG_DIR = WORKTREE / "figures"


def main():
    raw = json.loads(RAW_S4_JSON.read_text())
    synced = json.loads(SYNC_S4_JSON.read_text())
    base = json.loads(BASE_JSON.read_text())["runs"]

    runs = {r["name"]: r for r in raw.get("runs", [])}
    ts = synced.get("time_series", {})
    mx_ts = synced.get("maxwell_ts", {})

    fig, axes = make_grid2x2_fig(
        fig_w=8.2,
        fig_h=5.65,
        left=0.78,
        right_pad=0.20,
        gap_x=0.88,
        bottom=0.52,
        top_pad=0.38,
        gap_y=0.84,
    )
    ax_dive, ax_divb, ax_h, ax_lad = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: Controlled 2x2 ablation of local RMS(div E - 4pi rho_Q) at q/m = 0.98 (8,100x reduction)
    for nm, lbl, col, ls in (
        ("D_colloc_nodedner_1plog_q098", "Colloc (no clean)", PAL["orange"], ":"),
        ("D_colloc_dedner_1plog_q098", "Colloc + Dedner", PAL["blue"], "--"),
        ("D_dec_esirk_1plog_q098", r"DEC + Esirk ($1+\log$)", PAL["green"], "-"),
        ("D_dec_gpg_tetrad_q098", "DEC + Esirk + GPG", PAL["red"], "-"),
    ):
        d = mx_ts.get(nm) or ts.get(nm)
        if d and d.get("time"):
            ax_dive.semilogy(
                d["time"],
                np.maximum(d["rms_divE"], 1e-16),
                color=col,
                ls=ls,
                lw=1.55,
                label=lbl,
            )
    ax_dive.set_xlim(0.0, 38.5)
    ax_dive.set_ylim(4.0e-9, 2.0e-1)
    clean_log_axis(ax_dive, "y")
    ax_dive.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_dive.set_ylabel(r"$\mathrm{RMS}(\nabla_h\cdot\mathcal{E} - 4\pi\rho_{\mathcal{Q}})$")
    ax_dive.set_title(r"Local Gauss residual ($q/m=0.98$)")
    ax_dive.legend(loc="lower right", fontsize=6.8, frameon=False)

    # Top-right: Controlled 2x2 ablation of max|div B| at q/m = 0.999 (12 orders suppression)
    for nm, lbl, col, ls in (
        ("D_colloc_nodedner_1plog_q0999", "Colloc (no clean)", PAL["orange"], ":"),
        ("D_colloc_dedner_1plog_q0999", "Colloc + Dedner", PAL["blue"], "--"),
        ("D_dec_esirk_1plog_q0999", r"DEC + Esirk ($1+\log$)", PAL["green"], "-"),
        ("D_dec_gpg_tetrad_q0999", "DEC + Esirk + GPG", PAL["red"], "-"),
    ):
        d = mx_ts.get(nm) or ts.get(nm)
        if d and d.get("time"):
            t_arr = np.asarray(d["time"], dtype=float)
            v_arr = np.asarray(d["max_divB"], dtype=float)
            m = t_arr > 0.0
            ax_divb.semilogy(
                t_arr[m],
                np.maximum(v_arr[m], 1e-16),
                color=col,
                ls=ls,
                lw=1.55,
                label=lbl,
            )
    ax_divb.set_xlim(0.0, 38.5)
    ax_divb.set_ylim(1.0e-14, 5.0)
    clean_log_axis(ax_divb, "y")
    ax_divb.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_divb.set_ylabel(r"$\max|\nabla_h\cdot\mathcal{B}|$")
    ax_divb.set_title(r"Magnetic divergence ($q/m=0.999$)")
    ax_divb.legend(loc=(0.28, 0.33), fontsize=7.2, frameon=False)

    # Bottom-left: Hamiltonian constraint RMS(H) at q/m = 0.999 (GPG 47x lower than 1+log) + static MP
    for nm, lbl, col, ls in (
        ("D_dec_esirk_1plog_q0999", r"DEC + $1+\log$ ($0.999$)", PAL["green"], "-"),
        ("D_colloc_dedner_1plog_q0999", r"Colloc + Dedner ($0.999$)", PAL["blue"], "--"),
        ("D_dec_gpg_tetrad_q0999", r"DEC + GPG ($0.999$)", PAL["red"], "-"),
        ("L9_q100_mp_eq", r"Static MP ($q/m=1.00$)", PAL["purple"], "-."),
    ):
        d = ts.get(nm)
        if d and d.get("time"):
            ax_h.semilogy(
                d["time"],
                np.maximum(d["rms_H"], 1e-16),
                color=col,
                ls=ls,
                lw=1.55,
                label=lbl,
            )
    ax_h.set_xlim(0.0, 38.5)
    ax_h.set_ylim(1.5e-6, 3.0e-1)
    clean_log_axis(ax_h, "y")
    ax_h.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_h.set_ylabel(r"$\mathrm{RMS}(\mathcal{H})$")
    ax_h.set_title(r"Near-extremal constraint stability")
    ax_h.legend(loc="upper left", fontsize=7.1, frameon=False)

    # Bottom-right: Full DEC+GPG extremal ladder up to q/m = 0.9995 vs 1+log horizon lapse freeze-out
    lad_nms = [
        "L0_q000", "L1_q050", "L2_q075", "L3_q090", "L4_q095",
        "L5_q098", "L6_q0995", "L7_q0999", "L8_q09995",
    ]
    qs, chi_qs, epss, alps = [], [], [], []
    for nm in lad_nms:
        r = runs.get(nm)
        if r and r.get("ah_formed"):
            qs.append(float(r["q_over_m_input"]))
            chi_qs.append(float(r["ah_chi_Q"]))
            epss.append(float(r["ah_eps_ext"]))
            alps.append(float(r["ah_alpha_mean"]))
    ax_lad.plot(qs, chi_qs, "o-", color=PAL["red"], ms=4.5, lw=1.6, label=r"GPG $\chi_Q$")
    ax_lad.plot(qs, epss, "s--", color=PAL["blue"], ms=4.2, lw=1.45, label=r"GPG $\varepsilon_{\mathrm{ext}}$")
    ax_lad.plot(qs, alps, "^-", color=PAL["green"], ms=4.5, lw=1.45, label=r"GPG $\langle\alpha\rangle_{\mathrm{AH}}$")

    # Overlay 1+log horizon lapse freeze-out (baseline ladder + Suite 4 D_dec_esirk_1plog)
    q_1p = [float(base[n]["Q_p0"]) for n in ("A0_q000", "A1_q050", "A2_q075", "A3_q090", "A4_q095", "A5_q098", "A6_q0995")]
    a_1p = [float(base[n]["ah_alpha_mean"]) for n in ("A0_q000", "A1_q050", "A2_q075", "A3_q090", "A4_q095", "A5_q098", "A6_q0995")]
    if "D_dec_esirk_1plog_q0999" in runs and runs["D_dec_esirk_1plog_q0999"].get("ah_alpha_mean"):
        q_1p.append(0.999)
        a_1p.append(float(runs["D_dec_esirk_1plog_q0999"]["ah_alpha_mean"]))
    ax_lad.plot(q_1p, a_1p, "v:", color="k", mfc="white", ms=4.5, lw=1.2, label=r"$1+\log$ $\langle\alpha\rangle_{\mathrm{AH}}$")

    ax_lad.axhline(1.0, **GUIDE)
    ax_lad.set_xlim(-0.04, 1.05)
    ax_lad.set_ylim(0.0, 1.08)
    ax_lad.set_xlabel(r"Specific charge $q/m$", labelpad=-1)
    ax_lad.set_ylabel(r"$\chi_Q,\;\varepsilon_{\mathrm{ext}},\;\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_lad.set_title(r"DEC + GPG ladder ($q/m \to 0.9995$)")
    ax_lad.legend(loc=(0.02, 0.54), fontsize=6.7, frameon=False)

    save_fig_pair(fig, OUT_FIG_DIR, "wn_fig4_dec_gpg_extremal")


if __name__ == "__main__":
    main()
