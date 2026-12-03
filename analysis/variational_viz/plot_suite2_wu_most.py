#!/usr/bin/env python3
"""Working-note Figure 2: Wu & Most (2611.12831) full reproduction (WM-1..WM-5) & variational ablation."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cz_common import GUIDE, MASK_LINE, PAL, clean_log_axis, disable_minor_x, make_grid2x2_fig, save_fig_pair

WORKTREE = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
REPRO_JSON = WORKTREE / "campaigns" / "data" / "suite2_wu_most_repro.json"
ABL_JSON = WORKTREE / "campaigns" / "data" / "suite2_var_ablation.json"
REF_JSON = Path(__file__).resolve().parent / "wu_most_ref.json"
OUT_FIG_DIR = WORKTREE / "figures"


def staley_bound(tau, r0=5.0, m_tot=1.0):
    eta = np.linspace(0.0, np.pi * 0.995, 4000)
    tau_eta = np.sqrt((r0 ** 3) / (8.0 * m_tot)) * (eta + np.sin(eta))
    r_eta = 0.5 * r0 * (1.0 + np.cos(eta))
    r_val = np.interp(tau, tau_eta, r_eta, left=r0, right=r_eta[-1])
    return 1.0 + 6.0 * np.log(np.maximum(r_val / r0, 1e-6))


def main():
    payload = json.loads(REPRO_JSON.read_text())
    abl = json.loads(ABL_JSON.read_text()) if ABL_JSON.exists() else {"pairs": []}
    _ref = json.loads(REF_JSON.read_text()) if REF_JSON.exists() else {}
    runs = {r["name"]: r for r in payload.get("runs", [])}
    pairs = {p["case"]: p for p in abl.get("pairs", [])}
    ts = payload.get("time_series", {})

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
    ax_os, ax_prol, ax_st, ax_abl = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: WM-2 Oppenheimer-Snyder central lapse vs Staley 1+log bound
    tau_g = np.linspace(0.0, 5.2, 200)
    ab = staley_bound(tau_g)
    ax_os.plot(tau_g[ab >= 0], ab[ab >= 0], **GUIDE, label=r"Staley $1+6\ln(R/R_0)$")
    for nm, lbl, col, ls in (
        ("wm2_os_lat_N998592_sc_wu_most_std", r"Std lattice ($10^6$)", PAL["blue"], "-"),
        ("wm2_os_lat_N998592_sc_var_nrpic", r"Var ITD lattice ($10^6$)", PAL["red"], "-"),
        ("wm2_os_mc_N1000000_s1_var_nrpic", r"Var ITD MC ($10^6$)", PAL["green"], "--"),
        ("wm2_os_mc_N125000_s1_wu_most_std", r"Std MC ($1.25\times 10^5$)", PAL["orange"], ":"),
    ):
        d = ts.get(nm)
        if d and d.get("tau_c"):
            ax_os.plot(d["tau_c"], d["alpha_c"], color=col, ls=ls, lw=1.55, label=lbl)
    ax_os.axvline(3.5, **MASK_LINE)
    ax_os.set_xlim(0.0, 12.2)
    ax_os.set_ylim(0.0, 1.06)
    ax_os.set_xlabel(r"Central proper time $\tau_c\,[M_0]$", labelpad=-1)
    ax_os.set_ylabel(r"Central lapse $\alpha_c$")
    ax_os.set_title("WM-2 Oppenheimer–Snyder collapse")
    ax_os.legend(loc="upper right", fontsize=6.8, frameon=False)

    # Top-right: WM-3 Cold prolate spheroid spindle Kretschmann invariant max|I|(t)
    for nm, lbl, col, ls in (
        ("wm3_prolate_N500000_var_nrpic", r"Var ITD ($n_f=0$)", PAL["red"], "-"),
        ("wm3_prolate_N500000_wu_most_std", r"Std filtered", PAL["blue"], "--"),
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
    ax_prol.set_title("WM-3 Prolate spindle curvature")
    ax_prol.legend(loc="upper left", fontsize=6.4, handlelength=1.4, frameon=False)

    # Bottom-left: WM-4a/4b Shapiro-Teukolsky 5-model scan + migration (Var vs Std sag on y_c=0.500)
    for nm, lbl, col, ls in (
        ("wm4a_yc0p900_N250000_var_nrpic", r"$y_c=0.900$ (var)", PAL["blue"], "-"),
        ("wm4a_yc0p819_N1000000_var_nrpic", r"$y_c=0.819$ (var)", PAL["green"], "-"),
        ("wm4a_yc0p605_N1000000_var_nrpic", r"$y_c=0.605$ (var)", PAL["orange"], "-"),
        ("wm4a_yc0p500_N1000000_var_nrpic", r"$y_c=0.500$ (var)", PAL["red"], "-"),
        ("wm4a_yc0p500_N1000000_wu_most_std", r"$y_c=0.500$ (std)", PAL["red"], ":"),
        ("wm4b_mig_yc0p500_N500000_var_nrpic", r"$0.500$ mig. (var)", PAL["purple"], "-."),
        ("wm4a_yc0p283_N250000_var_nrpic", r"$y_c=0.283$ (var)", "k", "--"),
    ):
        d = ts.get(nm)
        if d and d.get("time"):
            ax_st.plot(d["time"], d["alpha_c"], color=col, ls=ls, lw=1.5, label=lbl)
    ax_st.set_xlim(0.0, 162.0)
    ax_st.set_ylim(0.0, 1.05)
    ax_st.set_xlabel(r"Time $t\,[M_0]$", labelpad=-1)
    ax_st.set_ylabel(r"Central lapse $\alpha_c$")
    ax_st.set_title("WM-4a/4b Relativistic clusters")
    ax_st.legend(loc="lower right", ncol=2, fontsize=6.1, columnspacing=0.55, handlelength=1.3, frameon=False)

    # Bottom-right: Variational ITD improvement factors across WM-2..WM-5 (var_nrpic over wu_most_std)
    cats = [
        ("OS\nlat", pairs["wm2_os_lat_N998592_sc"]["rms_H_improvement_ratio"], pairs["wm2_os_lat_N998592_sc"]["M_irr_err_improvement_ratio"], None),
        ("OS\nMC", pairs["wm2_os_mc_N1000000_s1"]["rms_H_improvement_ratio"], pairs["wm2_os_mc_N1000000_s1"]["M_irr_err_improvement_ratio"], None),
        ("Prol\n1M", pairs["wm3_prolate_N1000000"]["rms_H_improvement_ratio"], pairs["wm3_prolate_N1000000"]["M_irr_err_improvement_ratio"], None),
        ("ST\n0.90", pairs["wm4a_yc0p900_N250000"]["rms_H_improvement_ratio"], None, None),
        ("ST\n0.82", pairs["wm4a_yc0p819_N1000000"]["rms_H_improvement_ratio"], None, None),
        ("ST\nmig", pairs["wm4b_mig_yc0p500_N500000"]["rms_H_improvement_ratio"], None, None),
        ("Jeans\n1M", None, None, float(runs["wm5_jeans_N1000000_var_nrpic"]["t_end_hst"]) / float(runs["wm5_jeans_N1000000_wu_most_std"]["t_end_hst"])),
    ]
    x = np.arange(len(cats), dtype=float)
    w = 0.34
    ax_abl.axhline(1.0, **GUIDE)
    f_h = f_m = f_t = True
    for i, (lbl, h_imp, m_imp, t_imp) in enumerate(cats):
        if h_imp is not None and m_imp is not None:
            ax_abl.bar(x[i] - 0.5 * w, float(h_imp), width=w, color=PAL["blue"], alpha=0.88,
                       label=(r"$\|\mathcal{H}\|_{\mathrm{std}} / \|\mathcal{H}\|_{\mathrm{var}}$" if f_h else None))
            f_h = False
            ax_abl.bar(x[i] + 0.5 * w, float(m_imp), width=w, color=PAL["red"], alpha=0.88,
                       label=(r"$|\delta M_{\mathrm{irr}}|_{\mathrm{std}} / |\delta M_{\mathrm{irr}}|_{\mathrm{var}}$" if f_m else None))
            f_m = False
        elif h_imp is not None:
            ax_abl.bar(x[i], float(h_imp), width=0.48, color=PAL["blue"], alpha=0.88,
                       label=(r"$\|\mathcal{H}\|_{\mathrm{std}} / \|\mathcal{H}\|_{\mathrm{var}}$" if f_h else None))
            f_h = False
        elif t_imp is not None:
            ax_abl.bar(x[i], float(t_imp), width=0.48, color=PAL["green"], alpha=0.88,
                       label=(r"Survival $t_{\mathrm{var}}/t_{\mathrm{std}}$" if f_t else None))
            f_t = False
    ax_abl.set_yscale("log")
    ax_abl.set_ylim(0.7, 45.0)
    clean_log_axis(ax_abl, "y")
    ax_abl.set_xticks(x)
    ax_abl.set_xticklabels([c[0] for c in cats], fontsize=7.0)
    disable_minor_x(ax_abl)
    ax_abl.set_ylabel("Improvement factor (var / std)")
    ax_abl.set_title("Variational gains across WM-2–WM-5")
    ax_abl.legend(loc="upper right", fontsize=6.4, frameon=False)

    save_fig_pair(fig, OUT_FIG_DIR, "wn_fig2_wu_most")


if __name__ == "__main__":
    main()
