#!/usr/bin/env python3
"""
Render a single 20-orbit live checkpoint dashboard (Cyclic Zoom style) from the
running 8x1-GPU power-law EMRI-disk pilot suite and copy it into the conversation
artifact directory for live embedding.
"""

import argparse
import json
import math
import shutil
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, TwoSlopeNorm
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Circle

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
PILOT_DIR = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/pilot_8x1gpu_visc01_rcut25_200orb")
FIG_LIVE_DIR = WT_ROOT / "figures" / "live"
ART_DIR = Path("/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/3a0f4953-591d-4f48-bdbb-740e864c8b02")
FIG_LIVE_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
sys.path.insert(0, str(WT_ROOT / "athenak/vis/python"))

import czstyle as cz
import bin_convert

cz.use_style()

R_ORB = 10.0
OMEGA_ORB = R_ORB ** (-1.5)
T_ORB = 2.0 * math.pi / OMEGA_ORB
H_OVER_R = 0.07


def gamma0_ttw(q: float) -> float:
    return ((q / H_OVER_R) ** 2) * (R_ORB ** 4) * (OMEGA_ORB ** 2) if q > 0.0 else 0.0


def orbit_pos(t: float, q: float):
    q_eff = q if (q > 0.0 and t >= T_ORB) else 0.0
    r1 = R_ORB * q_eff / (1.0 + q_eff)
    r2 = R_ORB / (1.0 + q_eff)
    phi = OMEGA_ORB * t
    return (-r1 * math.cos(phi), -r1 * math.sin(phi)), (r2 * math.cos(phi), r2 * math.sin(phi)), 1.0 / (1.0 + q_eff)


def read_hst_safe(path: Path):
    cols = []
    rows = []
    if not path.exists():
        return cols, {}
    with open(path, "r") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                if "[1]=time" in s and not cols:
                    for tok in s.split():
                        if "=" in tok:
                            cols.append(tok.split("=", 1)[1])
                continue
            parts = s.split()
            if len(parts) == len(cols):
                try:
                    rows.append([float(x) for x in parts])
                except ValueError:
                    continue
    if not rows:
        return cols, {}
    arr = np.asarray(rows, dtype=np.float64)
    return cols, {c: arr[:, i] for i, c in enumerate(cols)}


def smooth_orb(t_arr, y, win=2.0):
    if len(t_arr) < 5:
        return y
    dt = np.median(np.diff(t_arr))
    w = max(1, int(round(win / max(dt, 1e-6))))
    if w <= 1 or w >= len(y):
        return y
    return np.convolve(y, np.ones(w) / w, mode="same")


def load_bin_at_index(rdir: Path, idx: int):
    p = rdir / "bin" / f"emri_disk.mhd_w.{idx:05d}.bin"
    if p.exists():
        return bin_convert.read_binary(str(p))
    cands = sorted((rdir / "bin").glob("emri_disk.mhd_w.*.bin"))
    for cand in reversed(cands):
        try:
            return bin_convert.read_binary(str(cand))
        except Exception:
            continue
    raise FileNotFoundError(f"No readable bin in {rdir}")


def rasterize_uniform(data, var, xlim, ylim, n=320):
    """Sample AMR binary onto a uniform 2D grid (cell-center nearest inside each MB) for clean 2D diffs."""
    xs = np.linspace(xlim[0], xlim[1], n)
    ys = np.linspace(ylim[0], ylim[1], n)
    out = np.full((n, n), np.nan, dtype=np.float64)
    nx1, nx2 = data["nx1_mb"], data["nx2_mb"]
    geom = data["mb_geometry"]
    vals = data["mb_data"][var]
    # Paint coarser first, finer overrides
    order = np.argsort(data["mb_logical"][:, 3])
    for m in order:
        x0, x1, y0, y1, _, _ = geom[m]
        if x1 < xlim[0] or x0 > xlim[1] or y1 < ylim[0] or y0 > ylim[1]:
            continue
        ix = np.where((xs >= x0) & (xs <= x1))[0]
        iy = np.where((ys >= y0) & (ys <= y1))[0]
        if len(ix) == 0 or len(iy) == 0:
            continue
        dx1, dx2 = (x1 - x0) / nx1, (y1 - y0) / nx2
        ci = np.clip(((xs[ix] - x0) / dx1).astype(int), 0, nx1 - 1)
        cj = np.clip(((ys[iy] - y0) / dx2).astype(int), 0, nx2 - 1)
        out[np.ix_(iy, ix)] = vals[m][0][np.ix_(cj, ci)]
    return xs, ys, out


def plot_amr(ax, data, xlim, ylim, *, norm=None, cmap=None):
    nx1, nx2 = data["nx1_mb"], data["nx2_mb"]
    geom = data["mb_geometry"]
    vals = data["mb_data"]["dens"]
    im = None
    for m in range(data["n_mbs"]):
        x0, x1, y0, y1, _, _ = geom[m]
        if x1 < xlim[0] or x0 > xlim[1] or y1 < ylim[0] or y0 > ylim[1]:
            continue
        xe = np.linspace(x0, x1, nx1 + 1)
        ye = np.linspace(y0, y1, nx2 + 1)
        arr = vals[m][0]
        if isinstance(norm, LogNorm):
            arr = np.maximum(arr, norm.vmin)
        im = ax.pcolormesh(xe, ye, arr, cmap=cmap, norm=norm, shading="flat", rasterized=True)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal")
    return im


def radial_sigma(data, r_edges):
    nx1, nx2 = data["nx1_mb"], data["nx2_mb"]
    geom = data["mb_geometry"]
    dens = data["mb_data"]["dens"]
    nb = len(r_edges) - 1
    w_sum = np.zeros(nb)
    r_sum = np.zeros(nb)
    for m in range(data["n_mbs"]):
        x0, x1, y0, y1, _, _ = geom[m]
        dx1, dx2 = (x1 - x0) / nx1, (y1 - y0) / nx2
        X, Y = np.meshgrid(x0 + (np.arange(nx1) + 0.5) * dx1, y0 + (np.arange(nx2) + 0.5) * dx2)
        R = np.hypot(X, Y).ravel()
        dA = dx1 * dx2
        idx = np.searchsorted(r_edges, R) - 1
        ok = (idx >= 0) & (idx < nb)
        np.add.at(w_sum, idx[ok], dA)
        np.add.at(r_sum, idx[ok], dens[m][0].ravel()[ok] * dA)
    return 0.5 * (r_edges[:-1] + r_edges[1:]), r_sum / np.maximum(w_sum, 1e-30)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orbit", type=int, required=True, help="Target orbit milestone (e.g. 20, 40, ..., 200)")
    args = ap.parse_args()

    bin_idx = args.orbit // 10
    manifest = json.loads((PILOT_DIR / "manifest.json").read_text())
    cases = {c["name"]: c for c in manifest["cases"]}

    d0 = load_bin_at_index(Path(cases["P0_single_bh_M4"]["dir"]), bin_idx)
    d50 = load_bin_at_index(Path(cases["P1_Q50_M4"]["dir"]), bin_idx)
    d100 = load_bin_at_index(Path(cases["P2_Q100_M4"]["dir"]), bin_idx)
    d1000 = load_bin_at_index(Path(cases["P3_Q1000_M4"]["dir"]), bin_idx)
    d1e5 = load_bin_at_index(Path(cases["P4_Q1e5_M4"]["dir"]), bin_idx)
    dsink = load_bin_at_index(Path(cases["P5_Q100_sink_M4"]["dir"]), bin_idx)

    r_edges = np.geomspace(2.2, 100.0, 110)
    rm, s0 = radial_sigma(d0, r_edges)
    _, s50 = radial_sigma(d50, r_edges)
    _, s100 = radial_sigma(d100, r_edges)
    _, s1000 = radial_sigma(d1000, r_edges)
    _, s1e5 = radial_sigma(d1e5, r_edges)
    _, ssink = radial_sigma(dsink, r_edges)

    orb_actual = d100["time"] / T_ORB

    fig = plt.figure(figsize=(12.8, 8.1))
    gs_top = GridSpec(1, 3, left=0.065, right=0.90, top=0.91, bottom=0.54, wspace=0.10)
    gs_bot = GridSpec(1, 3, left=0.058, right=0.975, top=0.43, bottom=0.08, wspace=0.46)
    fig.suptitle(rf"2D EMRI Viscous Disk ($\alpha_0=0.1$ const $\nu$, $r_{{\rm cut}}=2.5\,M$, $t = {orb_actual:.1f}\,T_{{\rm orb}}$, $M/4$, $32^2$ AMR)",
                 fontsize=12.0, y=0.97)

    # Top row: Q=50, Q=100, Q=1000 sharing ONE colorbar on the right
    top_specs = [
        (0, d50,   50.0,   r"$Q = 50$"),
        (1, d100,  100.0,  r"$Q = 100$"),
        (2, d1000, 1000.0, r"$Q = 1000$"),
    ]
    im_top = None
    for idx_t, dat, qval, tit in top_specs:
        ax = fig.add_subplot(gs_top[0, idx_t])
        q = 1.0 / qval
        rh = R_ORB * (q / 3.0) ** (1.0 / 3.0)
        (x1, y1), (x2, y2), m1 = orbit_pos(dat["time"], q)
        im_top = plot_amr(ax, dat, (-28, 28), (-28, 28), norm=LogNorm(vmin=2e-2, vmax=4.0), cmap=cz.CMAP["dens"])
        ax.add_patch(Circle((0, 0), R_ORB, fill=False, ec="white", lw=0.55, ls=":", alpha=0.6))
        ax.add_patch(Circle((x1, y1), 2.0 * m1, fill=True, fc="black", ec="white", lw=0.9, zorder=5))
        ax.add_patch(Circle((x2, y2), rh, fill=False, ec="cyan", lw=1.0, ls="--", zorder=6))
        ax.set_xlabel(r"$x / M$")
        if idx_t == 0:
            ax.set_ylabel(r"$y / M$")
        else:
            ax.set_yticklabels([])
        ax.set_title(rf"{tit} ($t={dat['time']/T_ORB:.0f}\,T_{{\rm orb}}$)")
    cax_top = fig.add_axes([0.915, 0.54, 0.016, 0.37])
    cb_top = fig.colorbar(im_top, cax=cax_top, label=r"$\Sigma$")
    cb_top.minorticks_on()

    # Bottom-left: Q=1e5 using the EXACT SAME log Sigma scale & colormap as Q=50, 100, 1000
    ax = fig.add_subplot(gs_bot[0, 0])
    im_w = plot_amr(ax, d1e5, (-28, 28), (-28, 28), norm=LogNorm(vmin=2e-2, vmax=4.0), cmap=cz.CMAP["dens"])
    (x1, y1), (x2, y2), m1 = orbit_pos(d1e5["time"], 1e-5)
    ax.add_patch(Circle((0, 0), R_ORB, fill=False, ec="white", lw=0.55, ls=":", alpha=0.6))
    ax.add_patch(Circle((x1, y1), 2.0 * m1, fill=True, fc="black", ec="white", lw=0.9, zorder=5))
    ax.plot(x2, y2, "o", mfc="none", mec="cyan", ms=6, mew=1.2, zorder=6)
    ax.set_xlabel(r"$x / M$"); ax.set_ylabel(r"$y / M$")
    ax.set_title(rf"$Q = 10^5$ ($t={d1e5['time']/T_ORB:.0f}\,T_{{\rm orb}}$)")
    cbw = cz.side_colorbar(fig, ax, im_w, label=r"$\Sigma$", size="4.5%", pad=0.04)
    cbw.minorticks_on()

    # Bottom-middle: Relative radial gap profiles Sigma(r) / Sigma_{q=0}(r)
    ax = fig.add_subplot(gs_bot[0, 1])
    ax.axhline(1.0, color="k", lw=0.9, ls=":")
    ax.plot(rm, s50 / np.maximum(s0, 1e-30), color=cz.PAL["red"], lw=1.7, label=r"$Q=50$")
    ax.plot(rm, s100 / np.maximum(s0, 1e-30), color=cz.PAL["blue"], lw=1.7, label=r"$Q=100$")
    ax.plot(rm, ssink / np.maximum(s0, 1e-30), color=cz.PAL["blue"], lw=1.3, ls="--", label=r"$Q=100$ (sink)")
    ax.plot(rm, s1000 / np.maximum(s0, 1e-30), color=cz.PAL["green"], lw=1.6, label=r"$Q=1000$")
    ax.plot(rm, s1e5 / np.maximum(s0, 1e-30), color=cz.PAL["orange"], lw=1.4, label=r"$Q=10^5$")
    ax.axvline(R_ORB, color="#666666", lw=0.9, ls=":")
    ax.set_xlim(4.0, 26.0)
    ax.set_ylim(0.0, 1.55)
    ax.set_xlabel(r"$r / M$"); ax.set_ylabel(r"$\Sigma(r) / \Sigma_{q=0}(r)$")
    ax.set_title(r"Radial Gap Profile vs $q=0$ Baseline")
    ax.legend(frameon=False, ncol=2, loc="lower right", fontsize=8.3)

    # Bottom-right: Live normalized torque T_grav_cut / Gamma_0 (symlog so all 4 Q are readable)
    ax = fig.add_subplot(gs_bot[0, 2])
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    metrics = {"orbit_milestone": args.orbit, "orbit_actual": float(orb_actual), "cases": {}}
    i_gap = (rm >= 8.5) & (rm <= 11.5)
    for cname, s_arr, lab, col in [
        ("P1_Q50_M4",   s50,   r"$Q=50$",   cz.PAL["red"]),
        ("P2_Q100_M4",  s100,  r"$Q=100$",  cz.PAL["blue"]),
        ("P3_Q1000_M4", s1000, r"$Q=1000$", cz.PAL["green"]),
        ("P4_Q1e5_M4",  s1e5,  r"$Q=10^5$", cz.PAL["orange"]),
    ]:
        _, cm = read_hst_safe(Path(cases[cname]["dir"]) / "emri_disk.user.hst")
        q = 1.0 / cases[cname]["Q"]
        g0 = gamma0_ttw(q)
        torb = cm["time"] / T_ORB
        mask = torb <= max(orb_actual + 0.5, 2.0)
        y = smooth_orb(torb[mask], cm["T_grav_cut"][mask] / g0, win=min(3.0, max(0.5, orb_actual / 10.0)))
        ax.plot(torb[mask], y, color=col, lw=1.6, label=lab)
        win_m = (torb >= max(2.0, orb_actual - 5.0)) & (torb <= orb_actual + 0.5)
        t_rec = float(np.mean(cm["T_grav_cut"][win_m] / g0)) if np.any(win_m) else float(cm["T_grav_cut"][-1] / g0)
        gap_min = float(np.min(s_arr[i_gap] / np.maximum(s0[i_gap], 1e-30)))
        metrics["cases"][cname] = {
            "orb_live": float(torb[-1]),
            "gap_min": gap_min,
            "T_cut_over_G0": t_rec,
            "T_tot_over_T_newt": float(np.mean(cm["T_grav_tot"][win_m]) / np.mean(cm["T_newt_tot"][win_m]))
                if (np.any(win_m) and abs(np.mean(cm["T_newt_tot"][win_m])) > 1e-30) else None,
            "M_disk_frac": float(cm["M_disk"][-1] / cm["M_disk"][0]),
            "W_max": float(np.max(cm["W_max"])),
            "rho_max": float(np.max(cm["rho_max"])),
            "ncell_flr_max": float(np.max(cm["ncell_flr"])),
        }

    for extra in ("P0_single_bh_M4", "P5_Q100_sink_M4", "P6_Q100_M8_50orb", "P7_Q100_M16_25orb"):
        _, cm = read_hst_safe(Path(cases[extra]["dir"]) / "emri_disk.user.hst")
        if cm:
            metrics["cases"][extra] = {
                "orb_live": float(cm["time"][-1] / T_ORB),
                "M_disk_frac": float(cm["M_disk"][-1] / cm["M_disk"][0]),
                "W_max": float(np.max(cm["W_max"])),
                "rho_max": float(np.max(cm["rho_max"])),
                "ncell_flr_max": float(np.max(cm["ncell_flr"])),
            }

    ax.set_yscale("symlog", linthresh=0.5)
    ax.set_xlim(0, max(20.0, orb_actual))
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax.set_title(r"Normalized GR Torque ($R_{\rm H}$-cut, symlog)")
    ax.legend(frameon=False, ncol=2, loc="best", fontsize=8.3)

    out_wt = FIG_LIVE_DIR / f"live_visc_orb_{args.orbit:03d}.png"
    out_art = ART_DIR / f"live_visc_orb_{args.orbit:03d}.png"
    fig.savefig(out_wt, dpi=300)
    plt.close(fig)
    shutil.copy2(out_wt, out_art)
    print(f"SAVED_PNG={out_art}")
    print("METRICS_JSON=" + json.dumps(metrics))


if __name__ == "__main__":
    main()
