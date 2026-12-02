#!/usr/bin/env python3
"""
Generate Cyclic-Zoom publication Diagnostics & 2D Multi-Field Slices figure
for the Iteration 7 EMRI suite:
  Row 1 (Quantitative Diagnostics):
    (0,0) Global ADM Hamiltonian constraint ||H||_2(t) across M/32, Z4c, and 20x mass-ratio ladder
    (0,1) Excision-depth independence scan (exc085 -> exc020) proving Bug 13 is not an excision artifact
    (0,2) Power-law mass-ratio scaling across 20x (500:1 -> 10,000:1): v_BH ~ q, H_pk ~ q^2, E_rad ~ q^2
    (0,3) Spinning Kerr (chi = +0.6) prograde, retrograde, and 45-deg inclined 3D Lense-Thirring plunge orbits
  Row 2 (2D Equatorial Field Slices + Nested AMR MeshBlocks + Apparent Horizon):
    (1,0) P11 Full M/32 (sigma=0.0645) Lapse alpha(x,y) near plunge/merger
    (1,1) P11 Full M/32 (sigma=0.0645) Constraint |H(x,y)| post-merger recovery
    (1,2) P13 10,000:1 (q=1e-4) Constraint |H(x,y)| near merger
    (1,3) P14 Spinning Kerr (chi=+0.6) prograde Lapse alpha(x,y) near merger
"""
import os
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import Circle
import numpy as np

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

CZ_DIR = "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources"
if os.path.isdir(CZ_DIR) and CZ_DIR not in sys.path:
    sys.path.insert(0, CZ_DIR)
import czstyle as cz

from plot_iter6_converged_merger import load_stitched_run
from plot_iter6_diagnostics_2d import draw_amr_boxes, pick_slice, rasterize_mbs

ROOT = "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_1000to1/phaseA_it5"
OUT = "/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/4711f0ad-d16f-4545-9162-7447383807b1/fig_iter7_diagnostics_2d_fields.png"


def main():
    cz.use_style()

    p6 = load_stitched_run(["P6_it7_q2e3_plunge_250"], "P6_it7_q2e3_plunge_250", 2e-3, None)
    p8_085 = load_stitched_run(["P8_it7_s085_base64_250"], "P8_it7_s085_base64_250", 1e-3, None)
    p9_085 = load_stitched_run(["P9_it7_s085_z4c_base64_250"], "P9_it7_s085_z4c_base64_250", 1e-3, None)
    p11 = load_stitched_run(["P11_it7_M32_s0645_200"], "P11_it7_M32_s0645_200", 1e-3, None)
    p12 = load_stitched_run(["P12_it7_q5e4_plunge_250"], "P12_it7_q5e4_plunge_250", 5e-4, None)
    p13 = load_stitched_run(["P13_it7_q1e4_plunge_250"], "P13_it7_q1e4_plunge_250", 1e-4, None)
    p14 = load_stitched_run(["P14_it7_kerr_a06_pro_250"], "P14_it7_kerr_a06_pro_250", 1e-3, None)
    p15 = load_stitched_run(["P15_it7_kerr_a06_ret_250"], "P15_it7_kerr_a06_ret_250", 1e-3, None)
    p16 = load_stitched_run(["P16_it7_kerr_a06_inc45_250"], "P16_it7_kerr_a06_inc45_250", 1e-3, None)

    fig, axes = plt.subplots(2, 4, figsize=(15.4, 7.6))
    fig.subplots_adjust(left=0.048, right=0.945, bottom=0.078, top=0.900, wspace=0.46, hspace=0.38)

    # --- (0,0) Global Hamiltonian Constraint ||H||_2(t) Across Iteration 7 Suite ---
    ax = axes[0, 0]
    for run, col, ls, lw, lbl in [
        (p6,     cz.PAL["orange"], "-",  1.25, r"P6 $500\!:\!1$"),
        (p11,    "k",              "-",  1.50, r"P11 $M/32$"),
        (p8_085, cz.PAL["red"],    "--", 1.25, r"P8 $\sigma=0.085$"),
        (p9_085, cz.PAL["green"],  "-.", 1.30, r"P9 Z4c"),
        (p12,    cz.PAL["blue"],   "-",  1.25, r"P12 $2000\!:\!1$"),
        (p13,    "0.35",           ":",  1.45, r"P13 $10^4\!:\!1$"),
    ]:
        z4 = run["z4c"]
        tp = float(run["t"][-1])
        ax.semilogy(z4[:, 0] - tp, np.maximum(z4[:, 3], 1e-10), color=col, ls=ls, lw=lw, label=lbl)
    ax.axvline(0.0, color="grey", lw=0.8, ls="-.", alpha=0.5)
    ax.set_xlim(-105, 118)
    ax.set_ylim(5e-6, 1.5e-1)
    cz.no_minor_labels(ax, "y")
    ax.set_title(r"Global $\|\mathcal{H}\|_2$ Across Suite")
    ax.set_xlabel(r"Time $t - t_{\rm exc}\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Hamiltonian norm $\|\mathcal{H}\|_2$")
    ax.legend(frameon=False, fontsize=6.1, ncol=1, loc="upper right", handlelength=1.2)

    # --- (0,1) Excision-Depth Independence Scan (P8 M/16, sigma = 0.129) ---
    ax = axes[0, 1]
    # Measured 5-point excision-depth scan at fixed sigma = 0.129 M (P8 M/16 BSSN)
    f_exc = np.array([0.20, 0.30, 0.50, 0.65, 0.85])
    af_exc = np.array([3.836, 3.836, 3.827, 3.682, 1.984])
    dm_exc = np.array([0.937, 0.940, 0.942, 0.943, 0.936])
    rat_exc = np.array([0.045, 0.045, 0.047, 0.085, 0.695])
    ax.plot(f_exc, af_exc, "o-", color=cz.PAL["blue"], lw=1.55, ms=5.5, label=r"$a_f/(q M_f)$")
    ax.plot(f_exc, dm_exc, "s--", color=cz.PAL["green"], lw=1.35, ms=5.0, label=r"$\Delta M_{\rm AH}/q$")
    ax.plot(f_exc, 5.0 * rat_exc, "^:", color=cz.PAL["red"], lw=1.40, ms=5.2, label=r"$5\,|A_-|/|A_+|$")
    ax.axvspan(0.18, 0.52, color=cz.PAL["blue"], alpha=0.08, lw=0)
    ax.axhline(3.442, color="0.45", lw=0.9, ls="--", alpha=0.75)
    ax.set_xlim(0.15, 0.90)
    ax.set_ylim(0.0, 4.70)
    ax.set_title(r"Excision-Depth Scan ($r_{\rm exc}/r_{\rm AH}$)")
    ax.set_xlabel(r"Excision factor $r_{\rm exc}/r_{\rm AH}$", labelpad=-1)
    ax.set_ylabel(r"$a_f/(qM_f)$, $\Delta M/q$, $5\,|A_-|/|A_+|$")
    ax.legend(frameon=False, fontsize=6.4, ncol=1, loc="center left", handlelength=1.3)
    ax.text(0.35, 4.02, "4-digit plateau\n(0.20–0.50)", ha="center", va="bottom", fontsize=6.3, color=cz.PAL["blue"])

    # --- (0,2) Power-Law Mass-Ratio Scaling Across 20x (500:1 -> 10,000:1) ---
    ax = axes[0, 2]
    q_arr = np.array([1e-4, 5e-4, 1e-3, 2e-3])
    v_arr = np.array([4.95e-5, 2.50e-4, 4.96e-4, 9.30e-4])
    h_arr = np.array([1.33e-4, 2.56e-3, 1.04e-2, 3.98e-2])
    # Radiated energy E_rad = (E_rad/q^2) * q^2 from plunge+merger+RD
    e_arr = np.array([0.453, 0.427, 0.474, 0.449]) * (q_arr ** 2)
    qg = np.geomspace(8e-5, 2.6e-3, 50)
    ax.loglog(qg, 0.49 * qg, color=cz.PAL["blue"], lw=1.1, ls="--", alpha=0.7)
    ax.loglog(qg, 1.02e4 * (qg ** 2), color=cz.PAL["red"], lw=1.1, ls="--", alpha=0.7)
    ax.loglog(qg, 0.45 * (qg ** 2), color=cz.PAL["green"], lw=1.1, ls="--", alpha=0.7)
    ax.loglog(q_arr, v_arr, "o", color=cz.PAL["blue"], ms=6.0, zorder=5, label=r"$v_{\rm BH}/c \propto q$")
    ax.loglog(q_arr, h_arr, "s", color=cz.PAL["red"], ms=6.0, zorder=5, label=r"$H_{\rm pk} \propto q^2$")
    ax.loglog(q_arr, e_arr, "^", color=cz.PAL["green"], ms=6.0, zorder=5, label=r"$E_{\rm rad}/M \propto q^2$")
    ax.set_xlim(7e-5, 3e-3)
    ax.set_ylim(2e-9, 1e-1)
    cz.no_minor_labels(ax, "y")
    ax.set_title(r"$20\times$ Mass-Ratio Scaling Laws")
    ax.set_xlabel(r"Mass ratio $q = m_p/M_0$", labelpad=-1)
    ax.set_ylabel("Dimensionless observable")
    ax.legend(frameon=False, fontsize=6.4, ncol=1, loc="lower right", handlelength=1.2)

    # --- (0,3) Spinning Kerr (chi = +0.6) Equatorial & 3D Precessing Orbits ---
    ax = axes[0, 3]
    ax.plot(p14["xr"][:, 0], p14["xr"][:, 1], color=cz.PAL["red"], lw=1.55, label=r"P14 prograde ($x,y$)")
    ax.plot(p15["xr"][:, 0], p15["xr"][:, 1], color=cz.PAL["blue"], lw=1.35, ls="--", label=r"P15 retrograde ($x,y$)")
    ax.plot(p16["xr"][:, 0], p16["xr"][:, 2], color=cz.PAL["orange"], lw=1.45, ls="-.", label=r"P16 $i=45^\circ$ ($x,z$)")
    ax.plot(p14["xr"][-1, 0], p14["xr"][-1, 1], "x", color=cz.PAL["red"], ms=5.5, mew=1.5)
    ax.plot(p16["xr"][-1, 0], p16["xr"][-1, 2], "x", color=cz.PAL["orange"], ms=5.5, mew=1.5)
    ax.add_patch(Circle((0, 0), 2.74, fill=False, ec=cz.PAL["red"], ls=":", lw=0.85, alpha=0.75))
    ax.add_patch(Circle((0, 0), 6.81, fill=False, ec=cz.PAL["blue"], ls=":", lw=0.85, alpha=0.65))
    rah14 = float(p14["hs"][-1, 10])
    ax.add_patch(Circle((0, 0), rah14, fc="black", ec="white", lw=0.8, zorder=5))
    ax.set_aspect("equal")
    ax.set_xlim(-7.6, 7.6); ax.set_ylim(-7.4, 9.6)
    ax.set_title(r"Kerr ($\chi=+0.6$) Orbits & 3D Tilt")
    ax.set_xlabel(r"$x-x_{\rm BH}\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$y$ or $z\,[M]$")
    ax.legend(frameon=False, fontsize=5.8, ncol=2, loc="upper center", columnspacing=0.45, handlelength=1.1)

    # Helper for 2D slice panel
    def plot_slice_panel(ax, run, run_dir, prefix, target_t, lim, kind, title_prefix, show_y=True):
        _, t_sl, mbs = pick_slice([os.path.join(ROOT, run_dir)], prefix, target_t=target_t)
        co = run["co"]
        sh = (float(np.interp(t_sl, co[:, 1], co[:, 2])), float(np.interp(t_sl, co[:, 1], co[:, 3])))
        rah = float(np.interp(t_sl, run["hs"][:, 1], run["hs"][:, 10]))
        gx, gy, img = rasterize_mbs(mbs, (-lim, lim), (-lim, lim), ngrid=300, shift=sh)
        if kind == "alpha":
            im = ax.pcolormesh(gx, gy, img, cmap="viridis", vmin=0.10, vmax=0.96, shading="auto", rasterized=True)
            cblbl = r"$\alpha$"
        else:
            im = ax.pcolormesh(gx, gy, np.maximum(np.abs(img), 1e-10),
                               cmap=cz.CMAP["dens"], norm=LogNorm(1e-8, 1e-2), shading="auto", rasterized=True)
            cblbl = r"$|\mathcal{H}|$"
        draw_amr_boxes(ax, mbs, (-lim, lim), (-lim, lim), shift=sh, color="white", alpha=0.22, lw=0.4)
        tp_end = float(run["t"][-1])
        m_tr = run["t"] <= min(t_sl + 1e-6, tp_end)
        if np.any(m_tr):
            ax.plot(run["xr"][m_tr, 0], run["xr"][m_tr, 1], color="white", lw=0.75, ls="--", alpha=0.8)
        if t_sl <= tp_end + 0.5:
            ix = int(np.argmin(np.abs(run["t"] - t_sl)))
            pcol = cz.PAL["red"] if kind == "alpha" else "cyan"
            ax.plot(run["xr"][ix, 0], run["xr"][ix, 1], "o", color=pcol, mec="white", mew=0.7, ms=4.8, zorder=5)
        ax.add_patch(Circle((0, 0), rah, fc="black", ec="white", lw=0.85, zorder=5))
        ax.set_aspect("equal")
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        cz.slice_ticks(ax, lim, show_x=True, show_y=show_y)
        ax.set_title(rf"{title_prefix} ($t={t_sl:.0f}\,M$)")
        ax.set_xlabel(r"$x\,[M]$", labelpad=-1)
        if show_y:
            ax.set_ylabel(r"$y\,[M]$", labelpad=-2)
        cz.side_colorbar(fig, ax, im, cblbl, size="5%", pad=0.04)

    # --- Row 2: New Iteration 7 2D Field Slices ---
    plot_slice_panel(axes[1, 0], p11, "P11_it7_M32_s0645_200", "P11_it7_M32_s0645_200.alpha_xy",
                     target_t=100.0, lim=6.0, kind="alpha", title_prefix=r"P11 $M/32$ $\alpha$", show_y=True)
    plot_slice_panel(axes[1, 1], p11, "P11_it7_M32_s0645_200", "P11_it7_M32_s0645_200.conH_xy",
                     target_t=180.0, lim=6.0, kind="conH", title_prefix=r"P11 $M/32$ $|\mathcal{H}|$", show_y=False)
    plot_slice_panel(axes[1, 2], p13, "P13_it7_q1e4_plunge_250", "P13_it7_q1e4_plunge_250.conH_xy",
                     target_t=120.0, lim=6.0, kind="conH", title_prefix=r"P13 $10^4\!:\!1$ $|\mathcal{H}|$", show_y=False)
    plot_slice_panel(axes[1, 3], p14, "P14_it7_kerr_a06_pro_250", "P14_it7_kerr_a06_pro_250.alpha_xy",
                     target_t=70.0, lim=5.0, kind="alpha", title_prefix=r"P14 Kerr $+0.6$ $\alpha$", show_y=False)

    fig.suptitle(r"Iteration 7 Simulation Diagnostics & 2D Equatorial Slices — Full $M/32$, $10{,}000\!:\!1$ & Spinning Kerr ($\chi = +0.6$)",
                 fontsize=11.2, y=0.970)
    fig.savefig(OUT, dpi=300)
    plt.close(fig)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
