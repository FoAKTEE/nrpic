#!/usr/bin/env python3
"""Quick Cyclic Zoom preview figure of current CPU verification outputs (C1 & C2)."""

import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import Circle, Rectangle

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d")
FIG_DIR = WT_ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
sys.path.insert(0, str(WT_ROOT / "athenak/vis/python"))

import czstyle as cz
import bin_convert

cz.use_style()


def plot_amr_field(ax, data, var, xlim, ylim, norm=None, cmap=None, vmin=None, vmax=None,
                   draw_blocks=False, block_lw=0.45, block_alpha=0.55):
    nx1 = data["nx1_mb"]
    nx2 = data["nx2_mb"]
    geom = data["mb_geometry"]
    logi = data["mb_logical"]
    vals = data["mb_data"][var]
    lev_colors = {
        0: "#CCCCCC",
        1: "#999999",
        2: cz.PAL["green"],
        3: cz.PAL["yellow"],
        4: cz.PAL["blue"],
        5: cz.PAL["red"],
        6: "#FFFFFF",
    }
    im = None
    for m in range(data["n_mbs"]):
        x0, x1, y0, y1, _, _ = geom[m]
        if x1 < xlim[0] or x0 > xlim[1] or y1 < ylim[0] or y0 > ylim[1]:
            continue
        xe = np.linspace(x0, x1, nx1 + 1)
        ye = np.linspace(y0, y1, nx2 + 1)
        arr = vals[m][0]
        if norm is not None:
            arr = np.maximum(arr, norm.vmin)
        im = ax.pcolormesh(xe, ye, arr, cmap=cmap, norm=norm, vmin=vmin, vmax=vmax,
                           shading="flat", rasterized=True)
        if draw_blocks:
            lev = int(logi[m, 3])
            col = lev_colors.get(lev, "#FFFFFF")
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                                   fill=False, edgecolor=col, lw=block_lw, alpha=block_alpha))
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal")
    return im


def radial_profile(data, r_edges):
    nx1 = data["nx1_mb"]
    nx2 = data["nx2_mb"]
    geom = data["mb_geometry"]
    dens = data["mb_data"]["dens"]
    press = data["mb_data"]["press"]
    nb = len(r_edges) - 1
    w_sum = np.zeros(nb)
    rho_sum = np.zeros(nb)
    hr_sum = np.zeros(nb)
    gamma = 5.0 / 3.0
    for m in range(data["n_mbs"]):
        x0, x1, y0, y1, _, _ = geom[m]
        dx1 = (x1 - x0) / nx1
        dx2 = (y1 - y0) / nx2
        xc = x0 + (np.arange(nx1) + 0.5) * dx1
        yc = y0 + (np.arange(nx2) + 0.5) * dx2
        X, Y = np.meshgrid(xc, yc)
        R = np.hypot(X, Y)
        dA = dx1 * dx2
        rho = dens[m][0]
        pr = press[m][0]
        h_ent = 1.0 + (gamma / (gamma - 1.0)) * (pr / np.maximum(rho, 1e-30))
        cs = np.sqrt(gamma * pr / np.maximum(rho * h_ent, 1e-30))
        vK = np.sqrt(1.0 / np.sqrt(R * R + 1.0))
        hr = cs / vK
        idx = np.searchsorted(r_edges, R.ravel()) - 1
        valid = (idx >= 0) & (idx < nb)
        idx_v = idx[valid]
        r_v = rho.ravel()[valid]
        hr_v = hr.ravel()[valid]
        np.add.at(w_sum, idx_v, dA)
        np.add.at(rho_sum, idx_v, r_v * dA)
        np.add.at(hr_sum, idx_v, r_v * hr_v * dA)
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    sig = rho_sum / np.maximum(w_sum, 1e-30)
    hr_prof = hr_sum / np.maximum(rho_sum, 1e-30)
    return r_mid, sig, hr_prof


def main():
    c2_w = bin_convert.read_binary(str(RUN_ROOT / "cpu_checks/C2_Q100_np4/bin/emri_disk.mhd_w.00002.bin"))
    c2_a = bin_convert.read_binary(str(RUN_ROOT / "cpu_checks/C2_Q100_np4/bin/emri_disk.adm.00002.bin"))
    c1_w0 = bin_convert.read_binary(str(RUN_ROOT / "cpu_checks/C1_single_bh_eq/bin/emri_disk.mhd_w.00000.bin"))
    c1_w2 = bin_convert.read_binary(str(RUN_ROOT / "cpu_checks/C1_single_bh_eq/bin/emri_disk.mhd_w.00002.bin"))

    # Secondary position at t = c2_w["time"]
    t = c2_w["time"]
    q = 0.01
    r_orb = 10.0
    omega = r_orb ** (-1.5)
    phi = omega * t
    r2_c = r_orb / (1.0 + q)
    r1_c = r_orb * q / (1.0 + q)
    x2, y2 = r2_c * np.cos(phi), r2_c * np.sin(phi)
    x1, y1 = -r1_c * np.cos(phi), -r1_c * np.sin(phi)
    r_hill = r_orb * (q / 3.0) ** (1.0 / 3.0)

    fig, axes = plt.subplots(2, 2, figsize=(10.2, 8.8))
    fig.subplots_adjust(left=0.08, right=0.90, top=0.93, bottom=0.07, wspace=0.34, hspace=0.28)

    # Panel 1 (top-left): Global 2D density + AMR meshblocks
    ax = axes[0, 0]
    norm_rho = LogNorm(vmin=1e-3, vmax=3.0)
    im0 = plot_amr_field(ax, c2_w, "dens", (-30, 30), (-30, 30),
                         norm=norm_rho, cmap=cz.CMAP["dens"], draw_blocks=True, block_lw=0.45, block_alpha=0.55)
    ax.add_patch(Circle((x1, y1), 2.0 / (1.0 + q), fill=False, ec="white", lw=1.0, ls="-"))
    ax.add_patch(Circle((x2, y2), r_hill, fill=False, ec="cyan", lw=1.0, ls="--"))
    ax.set_xlabel(r"$x / M$")
    ax.set_ylabel(r"$y / M$")
    ax.set_title(rf"$\Sigma$ + $32^2$ AMR ($Q=100$, $t={t:.2f}\,M$, $N_{{\rm MB}}={c2_w['n_mbs']}$)")
    cb0 = cz.side_colorbar(fig, ax, im0, label=r"$\Sigma$", size="4%", pad=0.05)
    cb0.minorticks_on()

    # Panel 2 (top-right): Zoom around secondary BH2 showing L5 (M/16) blocks + early wake
    ax = axes[0, 1]
    im1 = plot_amr_field(ax, c2_w, "dens", (x2 - 4.0, x2 + 4.0), (y2 - 4.0, y2 + 4.0),
                         norm=LogNorm(vmin=0.3, vmax=3.0), cmap=cz.CMAP["dens"],
                         draw_blocks=True, block_lw=0.75, block_alpha=0.75)
    ax.add_patch(Circle((x2, y2), r_hill, fill=False, ec="cyan", lw=1.2, ls="--"))
    ax.plot(x2, y2, marker="+", color="white", ms=7, mew=1.3)
    ax.set_xlabel(r"$x / M$")
    ax.set_ylabel(r"$y / M$")
    ax.set_title(r"Secondary Zoom ($M/16$ L5 blocks, $R_{\rm H}$ dashed)")
    cb1 = cz.side_colorbar(fig, ax, im1, label=r"$\Sigma$", size="4%", pad=0.05)
    cb1.minorticks_on()

    # Panel 3 (bottom-left): ADM lapse alpha around primary KS BH1 + boosted isotropic BH2
    ax = axes[1, 0]
    im2 = plot_amr_field(ax, c2_a, "adm_alpha", (-16, 16), (-16, 16),
                         cmap="viridis", vmin=0.55, vmax=0.98, draw_blocks=False)
    ax.add_patch(Circle((x1, y1), 2.0 / (1.0 + q), fill=False, ec="white", lw=1.1))
    ax.add_patch(Circle((x2, y2), r_hill, fill=False, ec="cyan", lw=1.0, ls="--"))
    ax.set_xlabel(r"$x / M$")
    ax.set_ylabel(r"$y / M$")
    ax.set_title(r"ADM Lapse $\alpha$ (KS BH$_1$ + Isotropic BH$_2$)")
    cb2 = cz.side_colorbar(fig, ax, im2, label=r"$\alpha$", size="4%", pad=0.05)

    # Panel 4 (bottom-right): Initial vs t=5M single-BH equilibrium radial profile
    ax = axes[1, 1]
    r_edges = np.geomspace(2.2, 100.0, 90)
    rm0, sig0, hr0 = radial_profile(c1_w0, r_edges)
    rm2, sig2, hr2 = radial_profile(c1_w2, r_edges)
    ax.loglog(rm0, sig0, color=cz.PAL["blue"], lw=2.0, label=r"$\Sigma(r),\ t=0$")
    ax.loglog(rm2, sig2, color=cz.PAL["red"], lw=1.5, ls="--", label=rf"$\Sigma(r),\ t={c1_w2['time']:.1f}\,M$")
    ax.loglog(rm0, hr0, color=cz.PAL["green"], lw=1.6, label=r"$H/R,\ t=0$")
    ax.loglog(rm2, hr2, color=cz.PAL["orange"], lw=1.3, ls=":", label=rf"$H/R,\ t={c1_w2['time']:.1f}\,M$")
    ax.axvline(6.0, color="#666666", lw=0.9, ls="--")
    ax.axvline(10.0, color="#666666", lw=0.9, ls=":")
    ax.text(6.3, 2e-3, r"$r_{\rm ISCO}$", fontsize=9, color="#444444")
    ax.text(10.5, 2e-3, r"$r_{\rm orb}$", fontsize=9, color="#444444")
    ax.set_xlim(2.2, 100.0)
    ax.set_ylim(5e-4, 3.0)
    ax.set_xlabel(r"$r / M$")
    ax.set_ylabel(r"$\Sigma(r),\ H/R(r)$")
    ax.set_title(r"Single-BH ($q=0$) Relativistic Disk Equilibrium")
    ax.legend(frameon=False, ncol=2, loc="lower left", fontsize=8.5)
    cz.no_minor_labels(ax)

    out_png = FIG_DIR / "preview_cpu_ic_amr.png"
    fig.savefig(out_png, dpi=300)
    plt.close(fig)
    print(f"Saved preview figure: {out_png}")


if __name__ == "__main__":
    main()
