#!/usr/bin/env python3
"""Generate Figure 9: 3D staggered DEC+Esirkepov local Gauss conservation and GPG near-extremal collapse."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "dec_gpg_3d_summary.json"


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = {r["name"]: r for r in payload.get("runs", [])}
    ts = payload.get("time_series", {})
    mx_ts = payload.get("maxwell_ts", {})

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.55,
        left=0.78,
        right_pad=0.18,
        gap_x=0.86,
        bottom=0.52,
        top_pad=0.36,
        gap_y=0.84,
    )
    ax_dive, ax_divb, ax_gpg, ax_ku = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: Controlled 2x2 ablation of local RMS(div E - 4pi rho_Q) at q/m = 0.98
    abl_q98 = [
        ("D_colloc_nodedner_1plog_q098", "Collocated (no cleaning)", PAL["orange"], ":"),
        ("D_colloc_dedner_1plog_q098", "Collocated + cleaning", PAL["blue"], "--"),
        ("D_dec_esirk_1plog_q098", r"DEC + Esirkepov ($1+\log$)", PAL["green"], "-"),
        ("D_dec_gpg_tetrad_q098", "DEC + Esirkepov + GPG", PAL["red"], "-"),
    ]
    for nm, lbl, col, ls in abl_q98:
        d = mx_ts.get(nm) or ts.get(nm)
        if d and d.get("time"):
            t_arr = np.asarray(d["time"], dtype=float)
            dive = np.maximum(np.asarray(d["rms_divE"], dtype=float), 1e-16)
            ax_dive.semilogy(t_arr, dive, color=col, ls=ls, lw=1.55, label=lbl)

    ax_dive.set_xlim(0.0, 38.5)
    ax_dive.set_ylim(4.0e-9, 2.0e-1)
    clean_log_axis(ax_dive, "y")
    ax_dive.set_xlabel(r"Time $t\,[M_0]$", labelpad=-1)
    ax_dive.set_ylabel(r"$\mathrm{RMS}(\nabla_h\cdot\mathcal{E} - 4\pi\rho_{\mathcal{Q}})$")
    ax_dive.set_title(r"Local Gauss conservation ($q/m=0.98$)")
    ax_dive.legend(loc="lower right", fontsize=6.8, frameon=False)

    # Top-right: Controlled 2x2 ablation of max|div B| at q/m = 0.999 (zero cleaning in DEC)
    abl_q999 = [
        ("D_colloc_nodedner_1plog_q0999", "Collocated (no cleaning)", PAL["orange"], ":"),
        ("D_colloc_dedner_1plog_q0999", "Collocated + cleaning", PAL["blue"], "--"),
        ("D_dec_esirk_1plog_q0999", r"DEC + Esirkepov ($1+\log$)", PAL["green"], "-"),
        ("D_dec_gpg_tetrad_q0999", "DEC + Esirkepov + GPG", PAL["red"], "-"),
    ]
    for nm, lbl, col, ls in abl_q999:
        d = mx_ts.get(nm) or ts.get(nm)
        if d and d.get("time"):
            t_arr = np.asarray(d["time"], dtype=float)
            divb = np.maximum(np.asarray(d["max_divB"], dtype=float), 1e-16)
            m = t_arr > 0.0
            ax_divb.semilogy(t_arr[m], divb[m], color=col, ls=ls, lw=1.55, label=lbl)

    ax_divb.set_xlim(0.0, 38.5)
    ax_divb.set_ylim(1.0e-14, 5.0)
    clean_log_axis(ax_divb, "y")
    ax_divb.set_xlabel(r"Time $t\,[M_0]$", labelpad=-1)
    ax_divb.set_ylabel(r"$\max|\nabla_h\cdot\mathcal{B}|$")
    ax_divb.set_title(r"Magnetic divergence ($q/m=0.999$)")
    ax_divb.legend(loc=(0.24, 0.34), fontsize=7.0, frameon=False)

    # Bottom-left: Extremal charge ladder chi_Q, eps_ext, and <alpha>_AH up to q/m = 0.9995
    ladder_nms = [
        "L0_q000", "L1_q050", "L2_q075", "L3_q090", "L4_q095",
        "L5_q098", "L6_q0995", "L7_q0999", "L8_q09995",
    ]
    qs, chi_qs, epss, alp_gpg = [], [], [], []
    for nm in ladder_nms:
        r = runs.get(nm)
        if r and r.get("ah_formed"):
            qs.append(float(r["q_over_m_input"]))
            chi_qs.append(float(r["ah_chi_Q"]))
            epss.append(float(r["ah_eps_ext"]))
            alp_gpg.append(float(r["ah_alpha_mean"]))
    if qs:
        ax_gpg.plot(qs, chi_qs, "o-", color=PAL["red"], ms=4.5, lw=1.6, label=r"GPG $\chi_Q$")
        ax_gpg.plot(qs, epss, "s--", color=PAL["blue"], ms=4.2, lw=1.45, label=r"GPG $\varepsilon_{\mathrm{ext}}$")
        ax_gpg.plot(qs, alp_gpg, "^-", color=PAL["green"], ms=4.5, lw=1.45, label=r"GPG $\langle\alpha\rangle_{\mathrm{AH}}$")

    # Overlay 1+log ablation horizon lapse points at q/m = 0.98, 0.999
    q_1plog, a_1plog = [], []
    for qv, tag in ((0.98, "q098"), (0.999, "q0999")):
        r_1p = runs.get(f"D_dec_esirk_1plog_{tag}")
        if r_1p and r_1p.get("ah_formed") and r_1p.get("ah_alpha_mean"):
            q_1plog.append(qv)
            a_1plog.append(float(r_1p["ah_alpha_mean"]))
    if q_1plog:
        ax_gpg.plot(q_1plog, a_1plog, "v", color="k", mfc="white", ms=6.0, mew=1.2, label=r"$1+\log$ $\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_gpg.axhline(1.0, **GUIDE)
    ax_gpg.set_xlim(-0.04, 1.05)
    ax_gpg.set_ylim(0.0, 1.08)
    ax_gpg.set_xlabel(r"Specific charge $q/m$", labelpad=-1)
    ax_gpg.set_ylabel(r"Horizon $\chi_Q,\;\varepsilon_{\mathrm{ext}},\;\langle\alpha\rangle_{\mathrm{AH}}$")
    ax_gpg.set_title("GPG extremal charge ladder")
    ax_gpg.legend(loc=(0.02, 0.53), fontsize=6.7, frameon=False)

    # Bottom-right: Kehle-Unger dynamical charging barrier under DEC + GPG + tetrad
    ku_runs = [
        r
        for r in runs.values()
        if r.get("group") == "B1_kehle_unger" and r.get("ah_formed") and r.get("p_in_2_input") is not None
    ]
    ku_runs.sort(key=lambda x: float(x["p_in_2_input"]))
    if ku_runs:
        ps = [float(r["p_in_2_input"]) for r in ku_runs]
        cqs = [float(r["ah_chi_Q"]) for r in ku_runs]
        epss_ku = [float(r["ah_eps_ext"]) for r in ku_runs]
        etas = [float(r["ah_Q"]) / 0.992 for r in ku_runs]
        ax_ku.plot(ps, cqs, "o-", color=PAL["red"], ms=4.8, lw=1.6, label=r"$\chi_Q$")
        ax_ku.plot(ps, etas, "s--", color=PAL["blue"], ms=4.5, lw=1.5, label=r"Capture $\eta_{\mathrm{cap}}$")
        ax_ku.plot(ps, epss_ku, "^:", color=PAL["green"], ms=4.5, lw=1.45, label=r"$\varepsilon_{\mathrm{ext}}$")
    ax_ku.axhline(1.0, **GUIDE)
    ax_ku.set_xlim(-0.08, 1.85)
    ax_ku.set_ylim(0.0, 1.08)
    ax_ku.set_xlabel(r"Shell radial momentum $p_{\mathrm{in},2}$", labelpad=-1)
    ax_ku.set_ylabel(r"$\chi_Q,\;\eta_{\mathrm{cap}},\;\varepsilon_{\mathrm{ext}}$")
    ax_ku.set_title("DEC + GPG Coulomb barrier")
    ax_ku.legend(loc="lower right", fontsize=7.3, frameon=False)

    save_pub_figure(fig, "fig9_dec_gpg_extremal_3d")


if __name__ == "__main__":
    main()
