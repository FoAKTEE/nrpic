#!/usr/bin/env python3
"""Figure 5: 3D rotating Kerr-Newman collapse and charged prolate GW emission under DEC + GPG."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "dec_gpg_summary.json"


def main():
    dec = json.loads(DATA_JSON.read_text())
    dec_ts = dec["time_series"]
    dec_hem = dec["horizon_ts"]
    dec_wf = dec["waveform_ts"]

    fig, axes = make_grid2x2_fig(
        fig_w=8.0,
        fig_h=5.5,
        left=0.76,
        right_pad=0.18,
        gap_x=0.86,
        bottom=0.52,
        top_pad=0.35,
        gap_y=0.82,
    )
    ax_kn_t, ax_plane, ax_gw, ax_eb = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    c_specs = [
        ("C1_dec_gpg_kn_mod", r"Mod. KN ($0.66$)", PAL["blue"], "-", 31.5),
        ("C2_dec_gpg_kn_near_ext", r"Near-ext. KN ($0.84$)", PAL["red"], "-", 35.25),
        ("C3_dec_gpg_prolate", r"Prolate ($0.90$)", PAL["green"], "--", 31.75),
    ]

    # Top-right extremal circle
    th = np.linspace(0.0, 0.5 * np.pi, 200)
    ax_plane.plot(np.cos(th), np.sin(th), **GUIDE, label=r"Extremal bound $\chi_{\mathrm{KN}}=1$")

    for nm, lbl, col, ls, t_cut in c_specs:
        h = dec_hem.get(nm)
        if h:
            t_arr = np.asarray(h["time"], dtype=float)
            m = t_arr <= t_cut
            t = t_arr[m]
            chi_q = np.asarray(h["chi_Q"], dtype=float)[m]
            chi_s = np.asarray(h["chi_S"], dtype=float)[m]
            chi_kn = np.asarray(h["chi_KN"], dtype=float)[m]

            ax_kn_t.plot(t, chi_kn, color=col, ls="-", lw=1.6, label=lbl)
            ax_kn_t.plot(t, chi_q, color=col, ls="--", lw=1.2)
            if np.max(chi_s) > 0.01:
                ax_kn_t.plot(t, chi_s, color=col, ls=":", lw=1.35)

            ax_plane.plot(chi_q, chi_s, color=col, ls=ls, lw=1.55)
            ax_plane.plot([chi_q[-1]], [chi_s[-1]], "o", color=col, ms=6.0, label=lbl)

        d = dec_ts.get(nm)
        if d:
            t_e = np.asarray(d["time"], dtype=float)
            eb = np.asarray(d["E_B"], dtype=float)
            m_e = (t_e > 0.0) & (t_e <= t_cut)
            ax_eb.semilogy(t_e[m_e], np.maximum(eb[m_e], 1.0e-12), color=col, ls=ls, lw=1.55, label=lbl)

    ax_kn_t.axhline(1.0, **GUIDE)
    ax_kn_t.set_xlim(5.5, 36.0)
    ax_kn_t.set_ylim(-0.02, 1.07)
    ax_kn_t.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_kn_t.set_ylabel(r"$\chi_{\mathrm{KN}}$ (solid), $\chi_Q$ (dash), $\chi_S$ (dot)")
    ax_kn_t.set_title("3D horizon spin and charge evolution")
    ax_kn_t.legend(loc=(0.015, 0.015), fontsize=6.2, handlelength=1.15, labelspacing=0.35, frameon=False)

    ax_plane.set_xlim(0.0, 1.06)
    ax_plane.set_ylim(-0.04, 1.06)
    ax_plane.set_xlabel(r"Dimensionless charge $\chi_Q = Q_{\mathrm{AH}} / M_{\mathrm{CR}}$", labelpad=-1)
    ax_plane.set_ylabel(r"Dimensionless spin $\chi_S = S_{\mathrm{AH}} / M_{\mathrm{CR}}^2$")
    ax_plane.set_title("Kerr–Newman extremal bound")
    ax_plane.legend(loc=(0.02, 0.50), fontsize=6.6, frameon=False)

    # Bottom-left: Extracted l=2, m=0 Weyl curvature waveform at r_ext = 20 M_0
    r_ext = 20.0
    for nm, lbl, col, ls, t_cut in (
        ("C2_dec_gpg_kn_near_ext", r"Near-ext. KN", PAL["red"], "-", 35.8),
        ("C1_dec_gpg_kn_mod", r"Mod. KN", PAL["blue"], "--", 32.0),
        ("C3_dec_gpg_prolate", r"Charged prolate", PAL["green"], "-.", 31.75),
    ):
        wf = dec_wf.get(nm)
        if wf:
            t_w = np.asarray(wf["time"], dtype=float)
            m_w = t_w <= t_cut
            u_ret = t_w[m_w] - r_ext
            psi20 = np.asarray(wf["re_psi4_20"], dtype=float)[m_w] * 1.0e2
            ax_gw.plot(u_ret, psi20, color=col, ls=ls, lw=1.5, label=lbl)

    ax_gw.axhline(0.0, color="grey", lw=0.7, ls=":")
    ax_gw.set_xlim(-15.0, 16.5)
    ax_gw.set_ylim(-0.75, 1.05)
    ax_gw.set_xlabel(r"Retarded time $(t - r_{\mathrm{ext}}) / M_0$", labelpad=-1)
    ax_gw.set_ylabel(r"$10^2\, r\,\mathrm{Re}\,\Psi_4^{(2,0)}$ ($r_{\mathrm{ext}}=20M_0$)")
    ax_gw.set_title("Quadrupolar gravitational radiation")
    ax_gw.legend(loc="upper left", fontsize=7.2, frameon=False)

    ax_eb.set_xlim(0.0, 36.5)
    ax_eb.set_ylim(1.0e-3, 1.0)
    clean_log_axis(ax_eb, "y")
    ax_eb.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_eb.set_ylabel(r"Magnetic field energy $E_B / M_0$")
    ax_eb.set_title("Self-generated magnetic energy")
    ax_eb.legend(loc="upper left", fontsize=7.0, frameon=False)

    save_pub_figure(fig, "fig5_kerr_newman_prolate")


if __name__ == "__main__":
    main()
