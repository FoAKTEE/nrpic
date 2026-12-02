#!/usr/bin/env python3
"""Figure 5: 3D rotating Kerr-Newman collapse (C1, C2) and charged prolate gravitational-wave emission (C3)."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, clean_log_axis, make_grid2x2_fig, save_pub_figure


RUN_BASE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/extremal_bh_prod")
DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "campaign_summary.json"


def read_table(path, ncols):
    rows = []
    with open(path, "r") as fp:
        for ln in fp:
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            toks = s.split()
            if len(toks) >= ncols:
                rows.append([float(toks[i]) for i in range(ncols)])
    return np.asarray(rows, dtype=np.float64)


def main():
    fig, axes = make_grid2x2_fig(
        fig_w=8.0, fig_h=5.4, left=0.74, right_pad=0.18, gap_x=0.84,
        bottom=0.52, top_pad=0.32, gap_y=0.72,
    )
    ax_kn_t, ax_plane, ax_gw, ax_eb = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    c_specs = [
        ("C1_kn_mod", r"Mod. KN ($q/m=0.66$)", PAL["blue"], "-"),
        ("C2_kn_near_ext", r"Near-ext. KN ($q/m=0.84$)", PAL["red"], "-"),
        ("C3_prolate", r"Charged prolate ($q/m=0.90$)", PAL["green"], "--"),
    ]

    # Top-left & Top-right: Horizon spin/charge trajectories and KN extremal circle
    th = np.linspace(0.0, 0.5 * np.pi, 200)
    ax_plane.plot(np.cos(th), np.sin(th), **GUIDE, label=r"Extremal bound $\chi_{\mathrm{KN}}=1$")

    for nm, lbl, col, ls in c_specs:
        hem = read_table(RUN_BASE / nm / f"{nm}.horizon_em_0.txt", 18)
        t = hem[:, 1]
        chi_q = hem[:, 9]
        chi_s = hem[:, 10]
        chi_kn = hem[:, 11]

        ax_kn_t.plot(t, chi_kn, color=col, ls="-", lw=1.6, label=lbl)
        ax_kn_t.plot(t, chi_q, color=col, ls="--", lw=1.2)
        if np.max(chi_s) > 0.01:
            ax_kn_t.plot(t, chi_s, color=col, ls=":", lw=1.3)

        ax_plane.plot(chi_q, chi_s, color=col, ls=ls, lw=1.5)
        ax_plane.plot([chi_q[-1]], [chi_s[-1]], "o", color=col, ms=6, label=lbl)

        # Bottom-right: Magnetic field energy E_B(t)
        ext = read_table(RUN_BASE / nm / f"{nm}.extremal.hst", 30)
        ax_eb.semilogy(ext[:, 1], np.maximum(ext[:, 10], 1.0e-12), color=col, ls=ls, lw=1.5, label=lbl)

    ax_kn_t.axhline(1.0, **GUIDE)
    ax_kn_t.set_xlim(12.0, 45.0)
    ax_kn_t.set_ylim(0.0, 1.06)
    ax_kn_t.set_xlabel(r"$t / M_0$")
    ax_kn_t.set_ylabel(r"$\chi_{\mathrm{KN}}$ (solid), $\chi_Q$ (dash), $\chi_S$ (dot)")
    ax_kn_t.legend(loc=(0.04, 0.42), fontsize=7.4, frameon=False)

    ax_plane.set_xlim(0.0, 1.05)
    ax_plane.set_ylim(-0.03, 1.05)
    ax_plane.set_xlabel(r"Dimensionless charge $\chi_Q = Q_{\mathrm{AH}} / M_{\mathrm{CR}}$")
    ax_plane.set_ylabel(r"Dimensionless spin $\chi_S = S_{\mathrm{AH}} / M_{\mathrm{CR}}^2$")
    ax_plane.legend(loc="lower left", fontsize=7.5, frameon=False)

    # Bottom-left: Extracted l=2, m=0 Weyl curvature waveform r*Re(Psi_4^{2,0}) at r_ext=20 M_0
    r_ext = 20.0
    for nm, lbl, col, ls in (
        ("C3_prolate", r"Charged prolate", PAL["green"], "-"),
        ("C2_kn_near_ext", r"Near-ext. KN", PAL["red"], "-"),
        ("C1_kn_mod", r"Mod. KN", PAL["blue"], "--"),
    ):
        wf = read_table(RUN_BASE / nm / "waveforms" / "rpsi4_real_0020.txt", 5)
        u_ret = wf[:, 0] - r_ext
        # Column 4 (1-based) = index 3 is mode (2,0)
        ax_gw.plot(u_ret, wf[:, 3] * 1.0e2, color=col, ls=ls, lw=1.4, label=lbl)

    ax_gw.set_xlim(-15.0, 25.0)
    ax_gw.set_ylim(-3.0, 3.6)
    ax_gw.set_xlabel(r"Retarded time $(t - r_{\mathrm{ext}}) / M_0$")
    ax_gw.set_ylabel(r"$10^2\, r\,\mathrm{Re}\,\Psi_4^{(2,0)}$ ($r_{\mathrm{ext}}=20M_0$)")
    ax_gw.legend(loc="upper left", fontsize=7.2, frameon=False)

    ax_eb.set_xlim(0.0, 45.0)
    ax_eb.set_ylim(1.0e-7, 2.0e-1)
    clean_log_axis(ax_eb, "y")
    ax_eb.set_xlabel(r"$t / M_0$")
    ax_eb.set_ylabel(r"Magnetic field energy $E_B / M_0$")
    ax_eb.legend(loc="lower right", fontsize=7.3, frameon=False)

    save_pub_figure(fig, "fig5_kerr_newman_prolate")


if __name__ == "__main__":
    main()
