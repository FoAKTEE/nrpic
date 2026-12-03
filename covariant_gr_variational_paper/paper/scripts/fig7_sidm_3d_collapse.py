#!/usr/bin/env python3
"""Generate Figure 7: 3D randomized-IC relativistic SIDM gravothermal collapse across sigma_sc/m."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, no_minor_labels, save_pub_figure


DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "sidm_3d_summary.json"


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = payload.get("runs", [])
    by_name = {r["name"]: r for r in runs}
    ts = payload.get("time_series", {})

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.48,
        left=0.76,
        right_pad=0.18,
        gap_x=0.84,
        bottom=0.52,
        top_pad=0.35,
        gap_y=0.84,
    )
    ax_alp, ax_u, ax_cons, ax_shape = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    # Top-left: Central lapse alpha_c(t) across sigma_sc/m (t in [0, 110 M])
    lapse_specs = [
        ("sidm0_s0_triax_N1000000_sd20261202", r"$\sigma_{\mathrm{sc}}/m = 0$", PAL["blue"], "-"),
        ("sidm1_s10_ap_aw_triax_N200000_sd20261202", r"$10\,M$", PAL["orange"], "--"),
        ("sidm2_s40_ap_aw_triax_N200000_sd20261202", r"$40\,M$", PAL["green"], "-"),
        ("sidm3_s100_triax_N1000000_sd20261202", r"$100\,M$", PAL["red"], "-"),
        ("sidm4_s300_ap_aw_triax_N200000_sd20261202", r"$300\,M$", "#7B3294", "-."),
        ("sidm5_s1500_triax_N1000000_sd20261202", r"$1500\,M$", "k", ":"),
    ]
    for nm, lbl, col, ls in lapse_specs:
        if nm in ts and ts[nm].get("time"):
            ax_alp.plot(ts[nm]["time"], ts[nm]["alpha_c"], color=col, ls=ls, lw=1.5, label=lbl)

    mc_x, mc_y = [], []
    for nm in (
        "sidm2_s40_binary_triax_N200000_sd20261202",
        "sidm3_s100_binary_triax_N200000_sd20261202",
        "sidm4_s300_binary_triax_N200000_sd20261202",
    ):
        r = by_name.get(nm)
        if r and r.get("throat_blowup_explicit_mc"):
            mc_x.append(float(r["t_end"]))
            mc_y.append(float(r["alpha_c_end"]))
    if mc_x:
        ax_alp.plot(mc_x, mc_y, "x", color="k", ms=5.8, mew=1.5, label="Explicit MC stall")

    ax_alp.set_xlim(0.0, 110.0)
    ax_alp.set_ylim(0.0, 0.84)
    ax_alp.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax_alp.set_ylabel(r"Central lapse $\alpha_c$")
    ax_alp.set_title("Gravothermal core collapse")
    ax_alp.legend(loc="lower left", ncol=1, fontsize=6.6, handlelength=1.4, labelspacing=0.22, frameon=False)

    # Top-right: Balberg-Shapiro-Inagaki U-shaped turnover t_BH(sigma_sc/m)
    ax_u.axhline(84.6, color=PAL["blue"], lw=1.1, ls="--", alpha=0.85, label=r"Vlasov ($2\times 10^5$)")
    ax_u.axhline(86.55, color=PAL["blue"], lw=1.0, ls=":", alpha=0.85, label=r"Vlasov ($10^6$)")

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
        label=r"AP-AW ($2\times 10^5$)",
    )

    s1m = [100.0, 1500.0]
    t1m = [
        float(by_name["sidm3_s100_triax_N1000000_sd20261202"]["t_bh"]),
        float(by_name["sidm5_s1500_triax_N1000000_sd20261202"]["t_bh"]),
    ]
    ax_u.plot(s1m, t1m, "*", color="k", ms=8.0, label=r"AP-AW ($10^6$)")
    t_rot = float(by_name["sidm3_s100_rot_rot_N1000000_sd20261202"]["t_bh"])
    ax_u.plot([100.0], [t_rot], "^", color=PAL["green"], ms=6.2, label="Rotating Kerr")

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
        label="Explicit MC",
    )
    t_cut = float(by_name["sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202"]["t_bh"])
    ax_u.plot([150.0], [t_cut], "D", color="#7B3294", ms=5.0, label=r"Cutoff $\sigma_{\mathrm{sc}}(v)$")

    ax_u.set_xscale("log")
    no_minor_labels(ax_u, "x")
    ax_u.set_xlim(6.0, 2600.0)
    ax_u.set_ylim(47.0, 93.0)
    ax_u.set_xlabel(r"Cross section $\sigma_{\mathrm{sc}}/m\,[M]$", labelpad=-1)
    ax_u.set_ylabel(r"Horizon formation $t_{\mathrm{BH}}\,[M]$")
    ax_u.set_title("Knudsen-regime turnover")
    ax_u.legend(loc="lower left", ncol=2, fontsize=6.3, columnspacing=0.5, handlelength=1.3, labelspacing=0.24, frameon=False)

    # Bottom-left: Stiff-throat 4-momentum conservation (AP-AW vs explicit binary MC)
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
        label=r"Const-$\sigma_{\mathrm{sc}}$ MC $|\Delta E|$",
    )
    ax_cons.loglog(
        [float(r["max_dx_over_mfp"]) for r in mc_const],
        [float(r["max_pair_abs_dP"]) for r in mc_const],
        "^:",
        color=PAL["orange"],
        ms=4.8,
        label=r"Const-$\sigma_{\mathrm{sc}}$ MC $|\Delta P|$",
    )
    if mc_cut:
        ax_cons.loglog(
            [float(mc_cut[0]["max_dx_over_mfp"])],
            [float(mc_cut[0]["max_pair_abs_dE"])],
            "D",
            color="#7B3294",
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
    ax_cons.set_xlabel(r"Peak stiffness $\max(\Delta x / \lambda_{\mathrm{mfp}})$", labelpad=-1)
    ax_cons.set_ylabel("4-momentum defect")
    ax_cons.set_title("Stiff-throat conservation")
    ax_cons.legend(loc="center right", fontsize=6.6, labelspacing=0.22, frameon=False)

    # Bottom-right: 3D triaxial sphericalization (c/a solid, b/a dashed) at N_p = 10^6
    shape_specs = [
        ("sidm0_s0_triax_N1000000_sd20261202", r"$\sigma_{\mathrm{sc}}/m = 0$", PAL["blue"]),
        ("sidm3_s100_triax_N1000000_sd20261202", r"$100\,M$", PAL["red"]),
        ("sidm5_s1500_triax_N1000000_sd20261202", r"$1500\,M$", PAL["green"]),
    ]
    for nm, lbl, col in shape_specs:
        if nm in ts and ts[nm].get("c_over_a"):
            t_s = ts[nm]["snap_time"]
            ax_shape.plot(t_s, ts[nm]["c_over_a"], "-", color=col, lw=1.6, label=rf"{lbl} ($c/a$)")
            ax_shape.plot(t_s, ts[nm]["b_over_a"], "--", color=col, lw=1.3, alpha=0.85, label=rf"{lbl} ($b/a$)")
    ax_shape.axhline(1.0, **GUIDE)
    ax_shape.set_xlim(0.0, 102.0)
    ax_shape.set_ylim(0.86, 1.02)
    ax_shape.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax_shape.set_ylabel(r"Halo axis ratios $c/a,\,b/a$")
    ax_shape.set_title("Collisional 3D sphericalization")
    ax_shape.legend(loc="lower left", ncol=2, fontsize=6.6, columnspacing=0.6, handlelength=1.4, frameon=False)

    save_pub_figure(fig, "fig7_sidm_3d_collapse")


if __name__ == "__main__":
    main()
