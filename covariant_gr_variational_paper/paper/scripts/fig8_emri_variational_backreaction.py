#!/usr/bin/env python3
"""Generate Figure 8: 3D covariant variational EMRI back-reaction, puncture regularization, and GW extraction."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "emri_3d_summary.json"


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = {r["name"]: r for r in payload.get("runs", [])}
    ts = payload.get("time_series", {})
    wfs = payload.get("waveforms", {})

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
    ax_lz, ax_r, ax_ratio, ax_wf = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    emri_specs = [
        ("E5_var_sph_bssn", "Gaussian var. (BSSN)", PAL["red"], "-"),
        ("E4_var_sph_z4c", "Gaussian var. (Z4c)", PAL["green"], "-"),
        ("E6_std_lagged_z4c", "Lagged filter (Z4c)", PAL["blue"], "--"),
        ("E3_var_itd_nopunc_z4c", "ITD no puncture (Z4c)", PAL["orange"], "-."),
        ("E1_var_itd_punc_z4c", "ITD + puncture (Z4c)", "#7B3294", ":"),
        ("E2_var_itd_punc_bssn", "ITD + puncture (BSSN)", "#008080", ":"),
    ]

    # Top-left: Orbital angular momentum shift Delta L_z(t) & Top-right: Orbital radius r_iso(t)
    for nm, lbl, col, ls in emri_specs:
        d = ts.get(nm)
        if d and d.get("time"):
            t_arr = np.asarray(d["time"], dtype=float)
            lz_arr = np.asarray(d["Lz"], dtype=float)
            r_arr = np.asarray(d["r_iso"], dtype=float)
            ax_lz.plot(t_arr, lz_arr - lz_arr[0], color=col, ls=ls, lw=1.55, label=lbl)
            ax_r.plot(t_arr, r_arr, color=col, ls=ls, lw=1.55, label=lbl)

    ref_r = runs.get("E5_var_sph_bssn") or runs.get("E4_var_sph_z4c")
    if ref_r and ref_r.get("dLz_dt_1sf"):
        t_ref = np.linspace(0.0, 160.0, 100)
        ax_lz.plot(t_ref, float(ref_r["dLz_dt_1sf"]) * t_ref, **GUIDE, label="1SF RWZ")

    ax_lz.set_xlim(0.0, 162.0)
    ax_lz.set_ylim(-0.68, 2.35)
    ax_lz.set_xlabel(r"Time $t\,[M_0]$", labelpad=-1)
    ax_lz.set_ylabel(r"Angular-momentum shift $\Delta L_z\,[M_0]$")
    ax_lz.set_title(r"EMRI torque ($q=10^{-3},\,R_0=6.25M_0$)")
    ax_lz.legend(loc="upper left", ncol=2, fontsize=6.0, columnspacing=0.5, handlelength=1.3, frameon=False)

    ax_r.set_xlim(0.0, 162.0)
    ax_r.set_ylim(0.0, 27.5)
    ax_r.set_xlabel(r"Time $t\,[M_0]$", labelpad=-1)
    ax_r.set_ylabel(r"Isotropic orbital radius $r_{\mathrm{iso}}\,[M_0]$")
    ax_r.set_title("Inspiral radial trajectory")
    ax_r.legend(loc="upper left", ncol=2, fontsize=6.0, columnspacing=0.5, handlelength=1.3, frameon=False)

    # Bottom-left: Measured orbital torque and GW energy flux normalized to exact 1SF RWZ
    bar_runs = [
        ("E5_var_sph_bssn", "Gauss\nBSSN", PAL["red"]),
        ("E4_var_sph_z4c", "Gauss\nZ4c", PAL["green"]),
        ("E6_std_lagged_z4c", "Lagged\nZ4c", PAL["blue"]),
        ("E3_var_itd_nopunc_z4c", "ITD\nno-P", PAL["orange"]),
        ("E1_var_itd_punc_z4c", "ITD+P\nZ4c", "#7B3294"),
        ("E2_var_itd_punc_bssn", "ITD+P\nBSSN", "#008080"),
    ]
    x_pos = np.arange(len(bar_runs), dtype=float)
    w = 0.34
    ax_ratio.axhline(1.0, **GUIDE, label="Exact 1SF")
    first_in = first_out = first_fe = True
    for i, (nm, lbl, col) in enumerate(bar_runs):
        r = runs.get(nm, {})
        rat = r.get("dLz_dt_over_1sf")
        fe_nr, fe_1sf = r.get("F_E_NR"), r.get("F_E_1SF")
        if rat is not None:
            if float(rat) < 0.0:
                ax_ratio.bar(
                    x_pos[i] - 0.5 * w,
                    abs(float(rat)),
                    width=w,
                    color="none",
                    edgecolor=col,
                    hatch="///",
                    lw=1.1,
                    label=(r"$|\dot{L}_z/\dot{L}_z^{\mathrm{1SF}}|$ ($\dot{L}_z>0$)" if first_out else None),
                )
                first_out = False
            else:
                ax_ratio.bar(
                    x_pos[i] - 0.5 * w,
                    abs(float(rat)),
                    width=w,
                    color=col,
                    alpha=0.88,
                    label=(r"$\dot{L}_z/\dot{L}_z^{\mathrm{1SF}}$ ($\dot{L}_z<0$)" if first_in else None),
                )
                first_in = False
        if fe_nr is not None and fe_1sf is not None and float(fe_1sf) > 0:
            ax_ratio.bar(
                x_pos[i] + 0.5 * w,
                float(fe_nr) / float(fe_1sf),
                width=w,
                color="#4F5D75",
                alpha=0.75,
                label=(r"$F_E^{\mathrm{NR}}/F_E^{\mathrm{1SF}}$" if first_fe else None),
            )
            first_fe = False

    ax_ratio.set_yscale("log")
    ax_ratio.set_ylim(0.4, 1.5e5)
    clean_log_axis(ax_ratio, "y")
    ax_ratio.set_xticks(x_pos)
    ax_ratio.set_xticklabels([lbl for _, lbl, _ in bar_runs], fontsize=7.2)
    ax_ratio.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax_ratio.set_ylabel(r"Ratio to 1SF RWZ")
    ax_ratio.set_title("Torque and radiated flux vs 1SF")
    ax_ratio.legend(loc="upper left", fontsize=6.3, frameon=False)

    # Bottom-right: Post-junk vacuum-subtracted quadrupolar waveform r Re Psi_4^{(2,2)} / q
    for nm, lbl, col, ls in (
        ("E5_var_sph_bssn", "Gaussian var. (BSSN)", PAL["red"], "-"),
        ("E4_var_sph_z4c", "Gaussian var. (Z4c)", PAL["green"], "--"),
        ("E6_std_lagged_z4c", "Lagged filter (Z4c)", PAL["blue"], ":"),
    ):
        wf = wfs.get(nm)
        if wf and wf.get("time"):
            tw = np.asarray(wf["time"], dtype=float)
            r_ext = float(wf.get("r_ext", 38.0))
            u = tw - r_ext
            sig = np.asarray(wf["re_22_vacsub"], dtype=float) / 1.0e-3 * 1.0e2
            m = u >= 28.0
            ax_wf.plot(u[m], sig[m], color=col, ls=ls, lw=1.5, label=lbl)

    amp_1sf = float(runs["E5_var_sph_bssn"]["abs_rPsi4_22_1SF"]) / 1.0e-3 * 1.0e2
    ax_wf.axhline(+amp_1sf, **GUIDE, label=r"$\pm|r\Psi_4^{(2,2)}|_{\mathrm{1SF}}$")
    ax_wf.axhline(-amp_1sf, **GUIDE)
    ax_wf.set_xlim(28.0, 123.0)
    ax_wf.set_ylim(-2.25, 2.95)
    ax_wf.set_xlabel(r"Retarded time $(t - r_{\mathrm{ext}})/M_0$", labelpad=-1)
    ax_wf.set_ylabel(r"$10^2\, r\,\mathrm{Re}\,\Psi_4^{(2,2)} / q$")
    ax_wf.set_title(r"Vacuum-subtracted $(2,2)$ waveform")
    ax_wf.legend(loc="upper right", ncol=2, fontsize=6.1, columnspacing=0.55, handlelength=1.3, frameon=False)

    save_pub_figure(fig, "fig8_emri_variational_backreaction")


if __name__ == "__main__":
    main()
