#!/usr/bin/env python3
"""Figure 4: Weak cosmic censorship by kinetic charge shedding for globally overcharged |Q|/M_ADM > 1 clouds (B2)."""
from pathlib import Path
import json
import sys
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, "/home/schmidt/ssci-haiyangw/nrpic/athenak/vis/python")
import bin_convert
from plot_style import GUIDE, PAL, clean_log_axis, inch_axes, slice_ticks, truncate_cmap, use_style, save_pub_figure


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


def rasterize_equatorial_slice(bin_path, var_name="tmunu_E", half_width=8.0, npix=420):
    """Rasterize an AthenaK x3=0 AMR binary slice onto a uniform equatorial grid."""
    fd = bin_convert.read_binary(str(bin_path))
    coords = np.linspace(-half_width, half_width, npix)
    canvas = np.full((npix, npix), 1.0e-8, dtype=np.float64)

    geoms = fd["mb_geometry"]
    arrs = fd["mb_data"][var_name]
    # Sort coarsest first so finer AMR MeshBlocks overwrite coarser regions cleanly
    order = np.argsort([-(g[1] - g[0]) for g in geoms])
    for b in order:
        xmin, xmax, ymin, ymax = geoms[b][0], geoms[b][1], geoms[b][2], geoms[b][3]
        blk = arrs[b][0]
        ny_b, nx_b = blk.shape
        dx1 = (xmax - xmin) / nx_b
        dx2 = (ymax - ymin) / ny_b
        x1i = xmin + 0.5 * dx1
        x2i = ymin + 0.5 * dx2
        if xmax < -half_width or xmin > half_width or ymax < -half_width or ymin > half_width:
            continue
        ix = np.where((coords >= xmin) & (coords <= xmax))[0]
        iy = np.where((coords >= ymin) & (coords <= ymax))[0]
        if len(ix) == 0 or len(iy) == 0:
            continue
        ii = np.clip(np.round((coords[ix] - x1i) / dx1).astype(int), 0, nx_b - 1)
        jj = np.clip(np.round((coords[iy] - x2i) / dx2).astype(int), 0, ny_b - 1)
        canvas[np.ix_(iy, ix)] = blk[np.ix_(jj, ii)]
    return float(fd["time"]), canvas


def nearest_ah_radius(hem, t_target):
    if len(hem) == 0:
        return None
    idx = np.argmin(np.abs(hem[:, 1] - t_target))
    if abs(hem[idx, 1] - t_target) < 1.0:
        return float(hem[idx, 15])
    return None


def main():
    summary = json.loads(DATA_JSON.read_text())["runs"]
    use_style()

    fig = plt.figure(figsize=(8.0, 5.45))

    # Top row: 4 touching equatorial slice panels of tmunu_E for B2_q110_shed (Q/M_ADM = 1.118)
    snaps = ["00000", "00001", "00002", "00004"]
    panel = 1.54
    gap = 0.06
    left_s = 0.58
    y_slice = 3.52
    half_w = 8.0

    hem_110 = read_table(RUN_BASE / "B2_q110_shed" / "B2_q110_shed.horizon_em_0.txt", 18)
    cmap = truncate_cmap("magma", 0.12, 1.0)
    norm = LogNorm(vmin=3.0e-5, vmax=0.15)
    theta = np.linspace(0.0, 2.0 * np.pi, 180)

    im_ref = None
    for j, tag in enumerate(snaps):
        bpath = RUN_BASE / "B2_q110_shed" / "bin" / f"B2_q110_shed.tmunu.{tag}.bin"
        t_val, img = rasterize_equatorial_slice(bpath, "tmunu_E", half_width=half_w, npix=420)
        ax = inch_axes(fig, left_s + j * (panel + gap), y_slice, panel, panel)
        im_ref = ax.imshow(
            np.maximum(img, 1.0e-6),
            origin="lower",
            extent=(-half_w, half_w, -half_w, half_w),
            cmap=cmap,
            norm=norm,
            interpolation="bilinear",
        )
        r_ah = nearest_ah_radius(hem_110, t_val)
        if r_ah is not None:
            ax.plot(r_ah * np.cos(theta), r_ah * np.sin(theta), color="cyan", lw=1.2, ls="-")
        ax.set_title(rf"$t = {t_val:.0f}\,M_0$", fontsize=9.5, pad=4)
        ax.set_xlabel(r"$x / M_0$", fontsize=9.0, labelpad=2)
        if j == 0:
            ax.set_ylabel(r"$y / M_0$", fontsize=9.0, labelpad=2)
        slice_ticks(ax, half_w, show_x=True, show_y=(j == 0))

    cax = inch_axes(fig, left_s + 4 * panel + 3 * gap + 0.08, y_slice, 0.11, panel)
    cb = fig.colorbar(im_ref, cax=cax)
    cb.set_label(r"$T_{\mu\nu} n^\mu n^\nu$ ($M_0^{-2}$)", fontsize=9.0, labelpad=4)
    cb.ax.tick_params(direction="in", labelsize=8.5)

    # Bottom row: 2 side-by-side panels
    bot_y = 0.54
    bot_h = 2.15
    bot_w = 3.10
    gap_bot = 0.94
    ax_chi = inch_axes(fig, 0.72, bot_y, bot_w, bot_h)
    ax_disp = inch_axes(fig, 0.72 + bot_w + gap_bot, bot_y, bot_w, bot_h)

    b2_specs = [
        ("B2_q103_shed", r"$Q/M_{\mathrm{ADM}}=1.032$ (shedding)", PAL["blue"], "-"),
        ("B2_q110_shed", r"$Q/M_{\mathrm{ADM}}=1.118$ (shedding)", PAL["red"], "-"),
        ("B2_q120_shed", r"$Q/M_{\mathrm{ADM}}=1.210$ (shedding)", PAL["orange"], "-"),
        ("B2_q140_disp", r"$Q/M_{\mathrm{ADM}}=1.202$ (dispersal)", PAL["green"], "--"),
    ]

    for nm, lbl, col, ls in b2_specs:
        r = summary[nm]
        ext = read_table(RUN_BASE / nm / f"{nm}.extremal.hst", 30)
        sph = read_table(RUN_BASE / nm / f"{nm}.spheres.hst", 17)
        ax_disp.plot(ext[:, 1], ext[:, 18], color=col, ls=ls, lw=1.5, label=lbl)

        if r["ah_formed"]:
            hem = read_table(RUN_BASE / nm / f"{nm}.horizon_em_0.txt", 18)
            ax_chi.plot(hem[:, 1], hem[:, 9], color=col, ls=ls, lw=1.5, label=lbl)
            # Mark initial global overcharge Q_tot / M_ADM as horizontal dashed stub on left
            ax_chi.plot([8.0, 11.2], [r["init_Q_over_MADM"]] * 2, color=col, ls=":", lw=1.4)

    ax_chi.axhline(1.0, **GUIDE)
    ax_chi.set_xlim(7.5, 40.0)
    ax_chi.set_ylim(0.60, 1.28)
    ax_chi.set_xlabel(r"$t / M_0$")
    ax_chi.set_ylabel(r"Horizon $\chi_Q$ vs initial $Q_{\mathrm{tot}}/M_{\mathrm{ADM}}$")
    ax_chi.legend(loc="lower right", fontsize=7.6, frameon=False)

    ax_disp.set_xlim(0.0, 40.0)
    ax_disp.set_ylim(0.0, 1.02)
    ax_disp.set_xlabel(r"$t / M_0$")
    ax_disp.set_ylabel(r"Minimum lapse $\alpha_{\min}$")
    ax_disp.legend(loc="center right", fontsize=7.4, frameon=False)

    save_pub_figure(fig, "fig4_cosmic_censorship_shedding")


if __name__ == "__main__":
    main()
