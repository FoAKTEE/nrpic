#!/usr/bin/env python3
"""Figure 4: Weak cosmic censorship by kinetic charge shedding for globally overcharged clouds under DEC + GPG."""
from pathlib import Path
import json
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import GUIDE, PAL, inch_axes, slice_ticks, truncate_cmap, use_style, save_pub_figure


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEC_JSON = DATA_DIR / "dec_gpg_summary.json"
SLICES_NPZ = DATA_DIR / "b2_slices.npz"


def nearest_ah_radius(hem_dict, t_target):
    if not hem_dict or not hem_dict.get("time"):
        return None
    t_arr = np.asarray(hem_dict["time"], dtype=float)
    r_arr = np.asarray(hem_dict["meanradius"], dtype=float)
    idx = int(np.argmin(np.abs(t_arr - t_target)))
    if abs(t_arr[idx] - t_target) < 1.2:
        return float(r_arr[idx])
    return None


def main():
    dec = json.loads(DEC_JSON.read_text())
    runs = {r["name"]: r for r in dec["runs"]}
    dec_ts = dec["time_series"]
    dec_hem = dec["horizon_ts"]
    sl = np.load(SLICES_NPZ)

    use_style()
    fig = plt.figure(figsize=(8.0, 5.55))

    # Top row: 4 touching equatorial cell-by-cell pcolormesh slices of enclosed radial electric flux r^2 |E|
    # for the staggered DEC + GPG shedding run B2_dec_q115_shed (Q_tot/M_ADM = 1.178)
    coords = sl["coords"]
    half_w = float(sl["half_width"])
    dec_times = sl["dec_times"]
    dec_r2e = sl["dec_r2E"]

    panel = 1.54
    gap = 0.06
    left_s = 0.58
    y_slice = 3.58

    hem_115 = dec_hem.get("B2_dec_q115_shed", {})
    cmap = truncate_cmap("inferno", 0.06, 0.98)
    theta = np.linspace(0.0, 2.0 * np.pi, 180)

    im_ref = None
    for j in range(len(dec_times)):
        t_val = float(dec_times[j])
        img = dec_r2e[j]
        ax = inch_axes(fig, left_s + j * (panel + gap), y_slice, panel, panel)
        im_ref = ax.pcolormesh(
            coords,
            coords,
            img,
            cmap=cmap,
            vmin=0.0,
            vmax=1.35,
            shading="auto",
            rasterized=True,
        )
        ax.set_aspect("equal")
        ax.set_xlim(-half_w, half_w)
        ax.set_ylim(-half_w, half_w)
        r_ah = nearest_ah_radius(hem_115, t_val)
        if r_ah is not None:
            ax.plot(r_ah * np.cos(theta), r_ah * np.sin(theta), color="cyan", lw=1.25, ls="-")
        ax.set_title(rf"$t = {t_val:.0f}\,M_0$", fontsize=9.5, pad=4)
        ax.set_xlabel(r"$x / M_0$", fontsize=9.0, labelpad=2)
        if j == 0:
            ax.set_ylabel(r"$y / M_0$", fontsize=9.0, labelpad=2)
        slice_ticks(ax, half_w, show_x=True, show_y=(j == 0))

    cax = inch_axes(fig, left_s + 4 * panel + 3 * gap + 0.08, y_slice, 0.11, panel)
    cb = fig.colorbar(im_ref, cax=cax)
    cb.set_label(r"Enclosed flux $r^2 |\mathcal{E}|$ ($M_0$)", fontsize=8.8, labelpad=4)
    cb.ax.tick_params(direction="in", labelsize=8.5)

    # Bottom row: 2 side-by-side panels (DEC + GPG shedding vs complete Coulomb dispersal)
    bot_y = 0.54
    bot_h = 2.18
    bot_w = 3.10
    gap_bot = 0.94
    ax_chi = inch_axes(fig, 0.72, bot_y, bot_w, bot_h)
    ax_disp = inch_axes(fig, 0.72 + bot_w + gap_bot, bot_y, bot_w, bot_h)

    b2_specs = [
        ("B2_dec_q105_shed", r"$Q/M_{\mathrm{ADM}}=1.057$ (shedding)", PAL["blue"], "-"),
        ("B2_dec_q115_shed", r"$Q/M_{\mathrm{ADM}}=1.178$ (shedding)", PAL["red"], "-"),
        ("B2_dec_q140_disp", r"$Q/M_{\mathrm{ADM}}=1.202$ (dispersal)", PAL["green"], "--"),
    ]

    for nm, lbl, col, ls in b2_specs:
        r = runs.get(nm)
        d = dec_ts.get(nm)
        if not r or not d:
            continue
        t_ext = np.asarray(d["time"], dtype=float)
        alp = np.asarray(d["alpha_min"], dtype=float)
        m_ext = t_ext <= 29.5
        ax_disp.plot(t_ext[m_ext], alp[m_ext], color=col, ls=ls, lw=1.55, label=lbl)

        if r.get("ah_formed") and nm in dec_hem:
            h = dec_hem[nm]
            t_h = np.asarray(h["time"], dtype=float)
            c_h = np.asarray(h["chi_Q"], dtype=float)
            m_h = t_h <= 29.5
            ax_chi.plot(t_h[m_h], c_h[m_h], color=col, ls=ls, lw=1.55, label=lbl)
            q_over_m = float(r["init_Q_over_MADM"])
            ax_chi.plot([8.2, 11.4], [q_over_m, q_over_m], color=col, ls=":", lw=1.5)

    ax_chi.axhline(1.0, **GUIDE)
    ax_chi.set_xlim(7.8, 30.0)
    ax_chi.set_ylim(0.62, 1.24)
    ax_chi.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_chi.set_ylabel(r"Horizon $\chi_Q$ vs initial $Q_{\mathrm{tot}}/M_{\mathrm{ADM}}$")
    ax_chi.set_title("Sub-extremal horizon after charge shedding")
    ax_chi.legend(loc="upper right", fontsize=7.2, frameon=False)

    ax_disp.set_xlim(0.0, 30.0)
    ax_disp.set_ylim(0.0, 1.02)
    ax_disp.set_xlabel(r"$t / M_0$", labelpad=-1)
    ax_disp.set_ylabel(r"Minimum lapse $\alpha_{\min}$")
    ax_disp.set_title("Collapse shedding vs Coulomb dispersal")
    ax_disp.legend(loc="center right", fontsize=7.2, frameon=False)

    save_pub_figure(fig, "fig4_cosmic_censorship_shedding")


if __name__ == "__main__":
    main()
