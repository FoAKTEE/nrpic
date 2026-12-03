#!/usr/bin/env python3
"""Working-note Figure 5: Suite 5 3D EMRI back-reaction, puncture ablation, and vacuum-subtracted GWs."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cz_common import GUIDE, PAL, clean_log_axis, disable_minor_x, make_grid2x2_fig, save_fig_pair

WORKTREE = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
DATA_JSON = WORKTREE / "campaigns" / "data" / "suite5_emri_variational.json"
OUT_FIG_DIR = WORKTREE / "figures"


def main():
    payload = json.loads(DATA_JSON.read_text())
    runs = {r["name"]: r for r in payload.get("runs", [])}
    ts = payload.get("time_series", {})
    wfs = payload.get("waveforms", {})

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
    ax_lz, ax_r, ax_ratio, ax_wf = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    specs = [
        ("E5_var_sph_bssn", "E5 Sph-Gauss (BSSN)", PAL["red"], "-"),
        ("E4_var_sph_z4c", "E4 Sph-Gauss (Z4c)", PAL["green"], "-"),
        ("E6_std_lagged_z4c", "E6 Lagged Std (Z4c)", PAL["blue"], "--"),
        ("E3_var_itd_nopunc_z4c", "E3 ITD no-P (Z4c)", PAL["orange"], "-."),
        ("E1_var_itd_punc_z4c", "E1 ITD+P (Z4c)", PAL["purple"], ":"),
        ("E2_var_itd_punc_bssn", "E2 ITD+P (BSSN)", PAL["teal"], ":"),
    ]
    for nm, lbl, col, ls in specs:
        d = ts.get(nm)
        if d and d.get("time"):
            t = np.asarray(d["time"], dtype=float)
            lz = np.asarray(d["Lz"], dtype=float)
            r_iso = np.asarray(d["r_iso"], dtype=float)
            ax_lz.plot(t, lz - lz[0], color=col, ls=ls, lw=1.55, label=lbl)
            ax_r.plot(t, r_iso, color=col, ls=ls, lw=1.55, label=lbl)

    ref_r = runs.get("E5_var_sph_bssn") or runs.get("E4_var_sph_z4c")
    if ref_r and ref_r.get("dLz_dt_1sf"):
        tr = np.linspace(0.0, 160.0, 100)
        ax_lz.plot(tr, float(ref_r["dLz_dt_1sf"]) * tr, **GUIDE, label="1SF RWZ ref")

    ax_lz.set_xlim(0.0, 162.0)
    ax_lz.set_ylim(-0.68, 2.30)
    ax_lz.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_lz.set_ylabel(r"$\Delta L_z\,[M_0]$")
    ax_lz.set_title(r"EMRI angular momentum ($q=10^{-3}$)")
    ax_lz.legend(loc="upper left", ncol=2, fontsize=6.2, columnspacing=0.6, handlelength=1.35, frameon=False)

    ax_r.set_xlim(0.0, 162.0)
    ax_r.set_ylim(0.0, 27.5)
    ax_r.set_xlabel(r"$t\,[M_0]$", labelpad=-1)
    ax_r.set_ylabel(r"Isotropic radius $r_{\mathrm{iso}}\,[M_0]$")
    ax_r.set_title(r"Orbital trajectory ($R_0=6.25\,M_0$)")
    ax_r.legend(loc="upper left", ncol=2, fontsize=6.2, columnspacing=0.6, handlelength=1.35, frameon=False)

    # Bottom-left: Log comparison of |dLz/dt / 1SF| and F_E^NR / F_E^1SF
    order = [
        ("E5_var_sph_bssn", "E5\nBSSN", PAL["red"]),
        ("E4_var_sph_z4c", "E4\nZ4c", PAL["green"]),
        ("E6_std_lagged_z4c", "E6\nLag", PAL["blue"]),
        ("E3_var_itd_nopunc_z4c", "E3\nno-P", PAL["orange"]),
        ("E1_var_itd_punc_z4c", "E1\nITD+P", PAL["purple"]),
        ("E2_var_itd_punc_bssn", "E2\nITD+P", PAL["teal"]),
    ]
    x = np.arange(len(order), dtype=float)
    w = 0.34
    ax_ratio.axhline(1.0, **GUIDE, label="Exact 1SF")
    first_in = first_out = first_fe = True
    for i, (nm, lbl, col) in enumerate(order):
        r = runs.get(nm, {})
        rat = r.get("dLz_dt_over_1sf")
        fe_nr, fe_1sf = r.get("F_E_NR"), r.get("F_E_1SF")
        if rat is not None:
            is_out = float(rat) < 0.0
            if is_out:
                ax_ratio.bar(
                    x[i] - 0.5 * w,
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
                    x[i] - 0.5 * w,
                    abs(float(rat)),
                    width=w,
                    color=col,
                    alpha=0.88,
                    label=(r"$\dot{L}_z/\dot{L}_z^{\mathrm{1SF}}$ ($\dot{L}_z<0$)" if first_in else None),
                )
                first_in = False
        if fe_nr is not None and fe_1sf is not None and float(fe_1sf) > 0:
            ax_ratio.bar(
                x[i] + 0.5 * w,
                float(fe_nr) / float(fe_1sf),
                width=w,
                color=PAL["slate"],
                alpha=0.75,
                label=(r"$F_E^{\mathrm{NR}}/F_E^{\mathrm{1SF}}$" if first_fe else None),
            )
            first_fe = False

    ax_ratio.set_yscale("log")
    ax_ratio.set_ylim(0.4, 1.5e5)
    clean_log_axis(ax_ratio, "y")
    ax_ratio.set_xticks(x)
    ax_ratio.set_xticklabels([l for _, l, _ in order], fontsize=7.4)
    disable_minor_x(ax_ratio)
    ax_ratio.set_ylabel(r"Ratio to 1SF RWZ")
    ax_ratio.set_title("Torque and radiated flux vs 1SF")
    ax_ratio.legend(loc="upper left", fontsize=6.4, frameon=False)

    # Bottom-right: Post-junk vacuum-subtracted r*Re(Psi_4^(2,2))/q at r_ext = 38 M_0
    for nm, lbl, col, ls in (
        ("E5_var_sph_bssn", "E5 Sph-Gauss (BSSN)", PAL["red"], "-"),
        ("E4_var_sph_z4c", "E4 Sph-Gauss (Z4c)", PAL["green"], "--"),
        ("E6_std_lagged_z4c", "E6 Lagged Std (Z4c)", PAL["blue"], ":"),
    ):
        wf = wfs.get(nm)
        if wf and wf.get("time"):
            tw = np.asarray(wf["time"], dtype=float)
            r_ext = float(wf.get("r_ext", 38.0))
            u = tw - r_ext
            re_v = np.asarray(wf["re_22_vacsub"], dtype=float) / 1.0e-3 * 1.0e2
            m = u >= 28.0
            ax_wf.plot(u[m], re_v[m], color=col, ls=ls, lw=1.5, label=lbl)

    amp_1sf = float(runs["E5_var_sph_bssn"]["abs_rPsi4_22_1SF"]) / 1.0e-3 * 1.0e2
    ax_wf.axhline(+amp_1sf, **GUIDE, label=r"$\pm|r\Psi_4^{(2,2)}|_{\mathrm{1SF}}$")
    ax_wf.axhline(-amp_1sf, **GUIDE)
    ax_wf.set_xlim(28.0, 123.0)
    ax_wf.set_ylim(-2.25, 2.95)
    ax_wf.set_xlabel(r"Retarded time $(t - r_{\mathrm{ext}})/M_0$", labelpad=-1)
    ax_wf.set_ylabel(r"$10^2\, r\,\mathrm{Re}\,\Psi_4^{(2,2)} / q$")
    ax_wf.set_title(r"Vacuum-subtracted $(2,2)$ GW ($r_{\mathrm{ext}}=38M_0$)")
    ax_wf.legend(loc="upper right", ncol=2, fontsize=6.2, columnspacing=0.6, handlelength=1.35, frameon=False)

    save_fig_pair(fig, OUT_FIG_DIR, "wn_fig5_emri")


if __name__ == "__main__":
    main()
