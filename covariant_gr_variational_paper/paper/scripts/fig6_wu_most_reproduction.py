#!/usr/bin/env python3
"""Generate Figure 6: 3D relativistic NRPIC benchmark reproduction and variational ITD ablation."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, MASK_LINE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "wu_most_summary.json"


def staley_1plog_bound(tau_arr, r0=5.0, m_tot=1.0):
    """Exact Oppenheimer-Snyder cycloid R(tau) and Staley 1+log bound 1 + 6 ln(R/R0)."""
    eta = np.linspace(0.0, np.pi * 0.995, 4000)
    tau_eta = np.sqrt((r0 ** 3) / (8.0 * m_tot)) * (eta + np.sin(eta))
    r_eta = 0.5 * r0 * (1.0 + np.cos(eta))
    r_interp = np.interp(tau_arr, tau_eta, r_eta, left=r0, right=r_eta[-1])
    return 1.0 + 6.0 * np.log(np.maximum(r_interp / r0, 1e-6))


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = {r["name"]: r for r in payload.get("runs", [])}
    pairs = {p["case"]: p for p in payload.get("ablation_pairs", [])}
    ts = payload.get("time_series", {})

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
    ax_os, ax_prol, ax_st, ax_abl = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: Oppenheimer-Snyder central lapse alpha_c(tau_c) vs Staley 1+log analytic bound
    tau_grid = np.linspace(0.0, 5.2, 200)
    alp_bound = staley_1plog_bound(tau_grid)
    mask_b = alp_bound >= 0.0
    ax_os.plot(tau_grid[mask_b], alp_bound[mask_b], **GUIDE, label=r"Staley $1+6\ln(R/R_0)$")

    os_specs = [
        ("wm2_os_lat_N998592_sc_wu_most_std", r"Std lattice ($10^6$)", PAL["blue"], "-"),
        ("wm2_os_lat_N998592_sc_var_nrpic", r"Var. ITD lattice ($10^6$)", PAL["red"], "-"),
        ("wm2_os_mc_N1000000_s1_var_nrpic", r"Var. ITD MC ($10^6$)", PAL["green"], "--"),
        ("wm2_os_mc_N125000_s1_wu_most_std", r"Std MC ($1.25\times 10^5$)", PAL["orange"], ":"),
    ]
    for nm, lbl, col, ls in os_specs:
        d = ts.get(nm)
        if d and d.get("tau_c") and d.get("alpha_c"):
            ax_os.plot(d["tau_c"], d["alpha_c"], color=col, ls=ls, lw=1.55, label=lbl)
    ax_os.axvline(3.5, **MASK_LINE)
    ax_os.set_xlim(0.0, 12.2)
    ax_os.set_ylim(0.0, 1.06)
    ax_os.set_xlabel(r"Central proper time $\tau_c\,[M_0]$", labelpad=-1)
    ax_os.set_ylabel(r"Central lapse $\alpha_c$")
    ax_os.set_title("Oppenheimer–Snyder collapse")
    ax_os.legend(loc="upper right", fontsize=6.8, frameon=False)

    # Top-right: Cold prolate spheroid polar spindle Kretschmann invariant max|I|(t)
    for nm, lbl, col, ls in (
        ("wm3_prolate_N500000_var_nrpic", r"Var. ITD (unfiltered)", PAL["red"], "-"),
        ("wm3_prolate_N500000_wu_most_std", r"Standard filtered", PAL["blue"], "--"),
    ):
        d = ts.get(nm)
        if d and d.get("curv_time") and d.get("max_I"):
            ax_prol.semilogy(
                d["curv_time"],
                np.maximum(d["max_I"], 1e-6),
                color=col,
                ls=ls,
                lw=1.55,
                label=lbl,
            )
    ax_prol.axvline(22.6, **MASK_LINE, label=r"Spindle ($22.6\,M_0$)")
    ax_prol.axvline(31.6, **GUIDE, label=r"Horizon ($31.6\,M_0$)")
    ax_prol.set_xlim(0.0, 42.0)
    ax_prol.set_ylim(5.0e-4, 1.2e5)
    clean_log_axis(ax_prol, "y")
    ax_prol.set_xlabel(r"Time $t\,[M_0]$", labelpad=-1)
    ax_prol.set_ylabel(r"$\max|\mathcal{I}|\,[M_0^{-4}]$")
    ax_prol.set_title("Prolate spindle curvature")
    ax_prol.legend(loc="upper left", fontsize=6.3, handlelength=1.4, frameon=False)

    # Bottom-left: Relativistic cluster 5-model scan + migration (Var. ITD vs Std central-lapse sag)
    st_specs = [
        ("wm4a_yc0p900_N250000_var_nrpic", r"$y_c=0.900$ (var.)", PAL["blue"], "-"),
        ("wm4a_yc0p819_N1000000_var_nrpic", r"$y_c=0.819$ (var.)", PAL["green"], "-"),
        ("wm4a_yc0p605_N1000000_var_nrpic", r"$y_c=0.605$ (var.)", PAL["orange"], "-"),
        ("wm4a_yc0p500_N1000000_var_nrpic", r"$y_c=0.500$ (var.)", PAL["red"], "-"),
        ("wm4a_yc0p500_N1000000_wu_most_std", r"$y_c=0.500$ (std.)", PAL["red"], ":"),
        ("wm4b_mig_yc0p500_N500000_var_nrpic", r"$0.500$ mig. (var.)", "#7B3294", "-."),
        ("wm4a_yc0p283_N250000_var_nrpic", r"$y_c=0.283$ (var.)", "k", "--"),
    ]
    for nm, lbl, col, ls in st_specs:
        d = ts.get(nm)
        if d and d.get("time") and d.get("alpha_c"):
            ax_st.plot(d["time"], d["alpha_c"], color=col, ls=ls, lw=1.5, label=lbl)
    ax_st.set_xlim(0.0, 162.0)
    ax_st.set_ylim(0.0, 1.05)
    ax_st.set_xlabel(r"Time $t\,[M_0]$", labelpad=-1)
    ax_st.set_ylabel(r"Central lapse $\alpha_c$")
    ax_st.set_title("Relativistic cluster stability")
    ax_st.legend(loc="lower right", ncol=2, fontsize=6.0, columnspacing=0.5, handlelength=1.3, frameon=False)

    # Bottom-right: Paired variational ITD improvement factors across spherical, prolate, cluster, and binary tests
    cats = [
        ("OS\nlat", pairs["wm2_os_lat_N998592_sc"]["rms_H_improvement_ratio"], pairs["wm2_os_lat_N998592_sc"]["M_irr_err_improvement_ratio"], None),
        ("OS\nMC", pairs["wm2_os_mc_N1000000_s1"]["rms_H_improvement_ratio"], pairs["wm2_os_mc_N1000000_s1"]["M_irr_err_improvement_ratio"], None),
        ("Prol\n1M", pairs["wm3_prolate_N1000000"]["rms_H_improvement_ratio"], pairs["wm3_prolate_N1000000"]["M_irr_err_improvement_ratio"], None),
        ("ST\n0.90", pairs["wm4a_yc0p900_N250000"]["rms_H_improvement_ratio"], None, None),
        ("ST\n0.82", pairs["wm4a_yc0p819_N1000000"]["rms_H_improvement_ratio"], None, None),
        ("ST\nmig", pairs["wm4b_mig_yc0p500_N500000"]["rms_H_improvement_ratio"], None, None),
        ("Jeans\n1M", None, None, float(runs["wm5_jeans_N1000000_var_nrpic"]["t_end_hst"]) / float(runs["wm5_jeans_N1000000_wu_most_std"]["t_end_hst"])),
    ]
    x_idx = np.arange(len(cats), dtype=float)
    w = 0.34
    ax_abl.axhline(1.0, **GUIDE)
    f_h = f_m = f_t = True
    for i, (lbl, h_imp, m_imp, t_imp) in enumerate(cats):
        if h_imp is not None and m_imp is not None:
            ax_abl.bar(
                x_idx[i] - 0.5 * w,
                float(h_imp),
                width=w,
                color=PAL["blue"],
                alpha=0.88,
                label=(r"$\|\mathcal{H}\|_{\mathrm{std}} / \|\mathcal{H}\|_{\mathrm{var}}$" if f_h else None),
            )
            f_h = False
            ax_abl.bar(
                x_idx[i] + 0.5 * w,
                float(m_imp),
                width=w,
                color=PAL["red"],
                alpha=0.88,
                label=(r"$|\delta M_{\mathrm{irr}}|_{\mathrm{std}} / |\delta M_{\mathrm{irr}}|_{\mathrm{var}}$" if f_m else None),
            )
            f_m = False
        elif h_imp is not None:
            ax_abl.bar(
                x_idx[i],
                float(h_imp),
                width=0.48,
                color=PAL["blue"],
                alpha=0.88,
                label=(r"$\|\mathcal{H}\|_{\mathrm{std}} / \|\mathcal{H}\|_{\mathrm{var}}$" if f_h else None),
            )
            f_h = False
        elif t_imp is not None:
            ax_abl.bar(
                x_idx[i],
                float(t_imp),
                width=0.48,
                color=PAL["green"],
                alpha=0.88,
                label=(r"Survival $t_{\mathrm{var}} / t_{\mathrm{std}}$" if f_t else None),
            )
            f_t = False

    ax_abl.set_yscale("log")
    ax_abl.set_ylim(0.7, 45.0)
    clean_log_axis(ax_abl, "y")
    ax_abl.set_xticks(x_idx)
    ax_abl.set_xticklabels([c[0] for c in cats], fontsize=7.0)
    ax_abl.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax_abl.set_ylabel("Improvement factor (var. / std.)")
    ax_abl.set_title("Variational ITD ablation gains")
    ax_abl.legend(loc="upper right", fontsize=6.4, frameon=False)

    save_pub_figure(fig, "fig6_wu_most_reproduction")


if __name__ == "__main__":
    main()
