#!/usr/bin/env python3
"""Working-note Figure 3: 3D randomized-IC SIDM Balberg-Shapiro-Inagaki turnover, entropy & AP-AW vs MC stability."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cz_common import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, no_minor_labels, save_fig_pair

WORKTREE = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
DATA_JSON = WORKTREE / "campaigns" / "data" / "suite3_sidm_3d.json"
OUT_FIG_DIR = WORKTREE / "figures"


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = payload.get("runs", [])
    by_name = {r["name"]: r for r in runs}
    ts = payload.get("time_series", {})

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.45,
        left=0.76,
        right_pad=0.20,
        gap_x=0.84,
        bottom=0.52,
        top_pad=0.36,
        gap_y=0.82,
    )
    ax_alp, ax_u, ax_ent, ax_cons = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: Central lapse alpha_c(t) across sigma_sc/m (t in [0, 110 M])
    lapse_specs = [
        ("sidm0_s0_triax_N1000000_sd20261202", r"$0$ ($10^6$)", PAL["blue"], "-"),
        ("sidm1_s10_ap_aw_triax_N200000_sd20261202", r"$10\,M$", PAL["orange"], "--"),
        ("sidm2_s40_ap_aw_triax_N200000_sd20261202", r"$40\,M$", PAL["green"], "-"),
        ("sidm3_s100_triax_N1000000_sd20261202", r"$100\,M$ ($10^6$)", PAL["red"], "-"),
        ("sidm4_s300_ap_aw_triax_N200000_sd20261202", r"$300\,M$ (opt)", PAL["purple"], "-."),
        ("sidm5_s1500_triax_N1000000_sd20261202", r"$1500\,M$ ($10^6$)", "k", ":"),
    ]
    for nm, lbl, col, ls in lapse_specs:
        if nm in ts and ts[nm].get("time"):
            ax_alp.plot(ts[nm]["time"], ts[nm]["alpha_c"], color=col, ls=ls, lw=1.5, label=lbl)

    # Mark where stiff explicit binary MC runs abort inside the Kn << 1 throat (exit=3)
    mc_blow_x, mc_blow_y = [], []
    for nm in (
        "sidm2_s40_binary_triax_N200000_sd20261202",
        "sidm3_s100_binary_triax_N200000_sd20261202",
        "sidm4_s300_binary_triax_N200000_sd20261202",
    ):
        r = by_name.get(nm)
        if r and r.get("throat_blowup_explicit_mc"):
            mc_blow_x.append(float(r["t_end"]))
            mc_blow_y.append(float(r["alpha_c_end"]))
    if mc_blow_x:
        ax_alp.plot(mc_blow_x, mc_blow_y, "x", color="k", ms=6.0, mew=1.6, label="MC throat stall")

    ax_alp.set_xlim(0.0, 110.0)
    ax_alp.set_ylim(0.0, 0.84)
    ax_alp.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax_alp.set_ylabel(r"Central lapse $\alpha_c$")
    ax_alp.set_title(r"3D SIDM collapse across $\sigma_{\mathrm{sc}}/m$")
    ax_alp.legend(loc="lower left", ncol=1, fontsize=6.5, handlelength=1.4, labelspacing=0.22, frameon=False)

    # Top-right: Balberg-Shapiro-Inagaki U-shaped turnover t_BH(sigma_sc/m)
    ax_u.axhline(84.6, color=PAL["blue"], lw=1.1, ls="--", alpha=0.8, label=r"Vlasov $0$ ($2\times 10^5$)")
    ax_u.axhline(86.55, color=PAL["blue"], lw=1.0, ls=":", alpha=0.8, label=r"Vlasov $0$ ($10^6$)")

    # AP-AW 2e5 sweep with 3-seed mean +/- std at 40 and 100 M
    sigs_ap = [10.0, 40.0, 100.0, 300.0, 1500.0]
    means_ap, stds_ap = [], []
    for sig in sigs_ap:
        vals = [
            float(r["t_bh"])
            for r in runs
            if abs(float(r["sigma_m"]) - sig) < 1e-6
            and r["coll_op"] == "ap_aw"
            and r["ic_mode"] == "triax"
            and r["np"] == 200_000
            and r.get("t_bh") is not None
        ]
        means_ap.append(float(np.mean(vals)))
        stds_ap.append(float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0)
    ax_u.errorbar(
        sigs_ap,
        means_ap,
        yerr=stds_ap,
        fmt="o-",
        color=PAL["red"],
        ms=5.0,
        capsize=3.0,
        lw=1.6,
        label=r"AP-AW ($2\times 10^5$, 3 seeds)",
    )

    # Flagship N_p = 1e6 AP-AW points (triax + rotating Kerr a_*=0.116)
    s1m = [100.0, 1500.0]
    t1m = [
        float(by_name["sidm3_s100_triax_N1000000_sd20261202"]["t_bh"]),
        float(by_name["sidm5_s1500_triax_N1000000_sd20261202"]["t_bh"]),
    ]
    ax_u.plot(s1m, t1m, "*", color="k", ms=8.0, label=r"AP-AW ($10^6$ triax)")
    t_rot = float(by_name["sidm3_s100_rot_rot_N1000000_sd20261202"]["t_bh"])
    ax_u.plot([100.0], [t_rot], "^", color=PAL["green"], ms=6.2, label=r"Rot. Kerr ($a_*=0.116$)")

    # Explicit binary MC points where AH formed (10M, 40M) + velocity-dependent cutoff (150M)
    ax_u.plot(
        [10.0, 40.0],
        [
            float(by_name["sidm1_s10_binary_triax_N200000_sd20261202"]["t_bh"]),
            float(by_name["sidm2_s40_binary_triax_N200000_sd20261202"]["t_bh"]),
        ],
        "s",
        color=PAL["orange"],
        mfc="white",
        mew=1.4,
        ms=5.2,
        label="Binary MC (pre-stall)",
    )
    t_cut = float(by_name["sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202"]["t_bh"])
    ax_u.plot([150.0], [t_cut], "D", color=PAL["purple"], ms=5.0, label=r"Cutoff $\sigma(v)$")

    ax_u.set_xscale("log")
    no_minor_labels(ax_u, "x")
    ax_u.set_xlim(6.0, 2600.0)
    ax_u.set_ylim(47.0, 93.0)
    ax_u.set_xlabel(r"Cross section $\sigma_{\mathrm{sc}}/m\,[M]$", labelpad=-1)
    ax_u.set_ylabel(r"Horizon formation time $t_{\mathrm{BH}}\,[M]$")
    ax_u.set_title("Balberg–Shapiro–Inagaki turnover")
    ax_u.legend(loc="lower left", ncol=2, fontsize=6.2, columnspacing=0.5, handlelength=1.3, labelspacing=0.24, frameon=False)

    # Bottom-left: Cumulative collisional entropy gain Delta S(t) >= 0 across sigma_sc/m
    ent_specs = [
        ("sidm1_s10_ap_aw_triax_N200000_sd20261202", r"$10\,M$", PAL["orange"], "--"),
        ("sidm2_s40_ap_aw_triax_N200000_sd20261202", r"$40\,M$", PAL["green"], "-"),
        ("sidm3_s100_triax_N1000000_sd20261202", r"$100\,M$ ($10^6$)", PAL["red"], "-"),
        ("sidm4_s300_ap_aw_triax_N200000_sd20261202", r"$300\,M$", PAL["purple"], "-."),
        ("sidm5_s1500_triax_N1000000_sd20261202", r"$1500\,M$ ($10^6$)", "k", ":"),
    ]
    for nm, lbl, col, ls in ent_specs:
        if nm in ts and ts[nm].get("cum_dS"):
            t_c = np.asarray(ts[nm]["coll_time"], dtype=float)
            ds_c = np.maximum(np.asarray(ts[nm]["cum_dS"], dtype=float), 1e-6)
            ax_ent.semilogy(t_c, ds_c, color=col, ls=ls, lw=1.5, label=lbl)
    ax_ent.set_xlim(0.0, 110.0)
    ax_ent.set_ylim(1e-5, 2.5e-1)
    clean_log_axis(ax_ent, "y")
    ax_ent.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax_ent.set_ylabel(r"Cumulative entropy gain $\Delta\mathcal{S}$")
    ax_ent.set_title(r"Ensemble $H$-theorem ($\Delta\mathcal{S} > 0$)")
    ax_ent.legend(loc="lower right", ncol=2, fontsize=6.8, columnspacing=0.6, handlelength=1.4, frameon=False)

    # Bottom-right: AP Max-Entropy AW vs Explicit Binary MC 4-momentum error vs max(dx / lambda_mfp)
    ap_pts = sorted(
        [r for r in runs if r["coll_op"] == "ap_aw" and r.get("max_dx_over_mfp") and r.get("ap_max_rel_dE")],
        key=lambda x: float(x["max_dx_over_mfp"]),
    )
    mc_const = sorted(
        [
            r for r in runs
            if r["coll_op"] == "binary"
            and r.get("sigma_model", "constant") == "constant"
            and r.get("max_dx_over_mfp")
            and r.get("max_pair_abs_dE")
        ],
        key=lambda x: float(x["max_dx_over_mfp"]),
    )
    mc_cut = [r for r in runs if r.get("sigma_model") == "cutoff" and r.get("max_dx_over_mfp")]
    ax_cons.loglog(
        [float(r["max_dx_over_mfp"]) for r in mc_const],
        [float(r["max_pair_abs_dE"]) for r in mc_const],
        "s--",
        color=PAL["blue"],
        ms=5.0,
        label=r"Const-$\sigma$ MC $|\Delta E|$",
    )
    ax_cons.loglog(
        [float(r["max_dx_over_mfp"]) for r in mc_const],
        [float(r["max_pair_abs_dP"]) for r in mc_const],
        "^:",
        color=PAL["orange"],
        ms=4.8,
        label=r"Const-$\sigma$ MC $|\Delta P|$",
    )
    if mc_cut:
        ax_cons.loglog(
            [float(mc_cut[0]["max_dx_over_mfp"])],
            [float(mc_cut[0]["max_pair_abs_dE"])],
            "D",
            color=PAL["purple"],
            ms=5.2,
            label=r"Cutoff MC $|\Delta E|$",
        )
    ax_cons.loglog(
        [float(r["max_dx_over_mfp"]) for r in ap_pts],
        [float(r["ap_max_rel_dE"]) for r in ap_pts],
        "o-",
        color=PAL["red"],
        ms=4.5,
        label=r"AP-AW $|\Delta E|/E$",
    )
    ax_cons.loglog(
        [float(r["max_dx_over_mfp"]) for r in ap_pts],
        [float(r["ap_max_rel_dP"]) for r in ap_pts],
        "v--",
        color=PAL["green"],
        ms=4.2,
        label=r"AP-AW $|\Delta P|/P$",
    )
    ax_cons.axvline(1.0, **GUIDE)
    ax_cons.set_xlim(0.2, 250.0)
    ax_cons.set_ylim(5e-16, 1e4)
    no_minor_labels(ax_cons, "x")
    clean_log_axis(ax_cons, "y")
    ax_cons.set_xlabel(r"Peak cell stiffness $\max(\Delta x / \lambda_{\mathrm{mfp}})$", labelpad=-1)
    ax_cons.set_ylabel("4-momentum defect")
    ax_cons.set_title("Stiff-throat conservation audit")
    ax_cons.legend(loc="center right", fontsize=6.6, labelspacing=0.22, frameon=False)

    save_fig_pair(fig, OUT_FIG_DIR, "wn_fig3_sidm_3d_raw")


if __name__ == "__main__":
    main()
