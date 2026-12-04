#!/usr/bin/env python3
"""
Live checkpoint dashboard for the 8x1-GPU M/16 1000-orbit constant-Mdot feeding
production suite (Wave 1: prod1000_wave1_nu01), in Cyclic Zoom style.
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
from matplotlib.colors import LogNorm
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Circle

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
WAVE1_DIR = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01")
FIG_LIVE_DIR = WT_ROOT / "figures" / "live_wave1"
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
MDOT0 = 3.0 * math.pi * 0.1 * (H_OVER_R ** 2) * math.sqrt(R_ORB)


def gamma0_ttw(q: float) -> float:
    return ((q / H_OVER_R) ** 2) * (R_ORB ** 4) * (OMEGA_ORB ** 2) if q > 0.0 else 0.0


def orbit_pos(t: float, q: float):
    q_eff = q if (q > 0.0 and t >= T_ORB) else 0.0
    r1 = R_ORB * q_eff / (1.0 + q_eff)
    r2 = R_ORB / (1.0 + q_eff)
    phi = OMEGA_ORB * t
    return (-r1 * math.cos(phi), -r1 * math.sin(phi)), (r2 * math.cos(phi), r2 * math.sin(phi)), 1.0 / (1.0 + q_eff)


def read_hst_safe(path: Path):
    cols, rows = [], []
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


def smooth_orbits(t_orb_arr, y, win=2.0):
    n = len(y)
    if n < 5:
        return y.copy()
    dt = np.median(np.diff(t_orb_arr))
    w = max(1, int(round(win / max(dt, 1e-6))))
    if w <= 1 or w >= n:
        return y.copy()
    cs = np.concatenate(([0.0], np.cumsum(y, dtype=np.float64)))
    out = np.empty(n, dtype=np.float64)
    hl = w // 2
    hr = w - hl
    for i in range(n):
        lo = i - hl
        hi = i + hr
        if lo < 0:
            lo, hi = 0, min(n, w)
        elif hi > n:
            hi, lo = n, max(0, n - w)
        out[i] = (cs[hi] - cs[lo]) / (hi - lo)
    return out


def load_bin(rdir: Path, idx: int):
    p = rdir / "bin" / f"emri_disk.mhd_w.{idx:05d}.bin"
    if p.exists():
        return bin_convert.read_binary(str(p))
    cands = sorted((rdir / "bin").glob("emri_disk.mhd_w.*.bin"))
    for c in reversed(cands):
        try:
            return bin_convert.read_binary(str(c))
        except Exception:
            continue
    raise FileNotFoundError(f"No readable bin in {rdir}")


def plot_amr(ax, data, xlim, ylim, norm, cmap):
    nx1, nx2 = data["nx1_mb"], data["nx2_mb"]
    geom = data["mb_geometry"]
    dens = data["mb_data"]["dens"]
    im = None
    for m in range(data["n_mbs"]):
        x0, x1, y0, y1, _, _ = geom[m]
        if x1 < xlim[0] or x0 > xlim[1] or y1 < ylim[0] or y0 > ylim[1]:
            continue
        xe = np.linspace(x0, x1, nx1 + 1)
        ye = np.linspace(y0, y1, nx2 + 1)
        arr = np.maximum(dens[m][0], norm.vmin)
        im = ax.pcolormesh(xe, ye, arr, cmap=cmap, norm=norm, shading="flat", rasterized=True)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal")
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orbit", type=int, required=True, help="Target orbit milestone (multiple of 20)")
    args = ap.parse_args()

    bin_idx = args.orbit // 20
    manifest = json.loads((WAVE1_DIR / "manifest.json").read_text())
    cases = {c["name"]: c for c in manifest["cases"]}

    d50 = load_bin(Path(cases["W1_Q50_nu01_M16"]["dir"]), bin_idx)
    d100 = load_bin(Path(cases["W1_Q100_nu01_M16"]["dir"]), bin_idx)
    d1000 = load_bin(Path(cases["W1_Q1000_nu01_M16"]["dir"]), bin_idx)
    d1e4 = load_bin(Path(cases["W1_Q1e4_nu01_M16"]["dir"]), bin_idx)
    orb_act = d100["time"] / T_ORB

    fig = plt.figure(figsize=(12.8, 8.1))
    gs_top = GridSpec(1, 3, left=0.065, right=0.90, top=0.91, bottom=0.54, wspace=0.10)
    gs_bot = GridSpec(1, 3, left=0.058, right=0.975, top=0.43, bottom=0.08, wspace=0.44)
    fig.suptitle(rf"Wave 1 High-Res $M/16$ Constant-$\dot{{M}}_0$ Feeding ($\alpha_0=0.1$, $t = {orb_act:.1f}\,T_{{\rm orb}}$, $32^2$ AMR)",
                 fontsize=12.0, y=0.97)

    norm = LogNorm(vmin=2e-2, vmax=4.0)
    im_top = None
    for idx_t, (dat, qval, tit) in enumerate([
        (d50, 50.0, r"$Q = 50$"),
        (d100, 100.0, r"$Q = 100$"),
        (d1000, 1000.0, r"$Q = 1000$"),
    ]):
        ax = fig.add_subplot(gs_top[0, idx_t])
        q = 1.0 / qval
        rh = R_ORB * (q / 3.0) ** (1.0 / 3.0)
        (x1, y1), (x2, y2), m1 = orbit_pos(dat["time"], q)
        im_top = plot_amr(ax, dat, (-28, 28), (-28, 28), norm=norm, cmap=cz.CMAP["dens"])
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

    # Bottom-left: Q=1e4 with uniform log Sigma scale
    ax = fig.add_subplot(gs_bot[0, 0])
    q = 1.0e-4
    (x1, y1), (x2, y2), m1 = orbit_pos(d1e4["time"], q)
    im4 = plot_amr(ax, d1e4, (-28, 28), (-28, 28), norm=norm, cmap=cz.CMAP["dens"])
    ax.add_patch(Circle((0, 0), R_ORB, fill=False, ec="white", lw=0.55, ls=":", alpha=0.6))
    ax.add_patch(Circle((x1, y1), 2.0 * m1, fill=True, fc="black", ec="white", lw=0.9, zorder=5))
    ax.plot(x2, y2, "o", mfc="none", mec="cyan", ms=5.5, mew=1.2, zorder=6)
    ax.set_xlabel(r"$x / M$"); ax.set_ylabel(r"$y / M$")
    ax.set_title(rf"$Q = 10^4$ ($t={d1e4['time']/T_ORB:.0f}\,T_{{\rm orb}}$)")
    cb4 = cz.side_colorbar(fig, ax, im4, label=r"$\Sigma$", size="4.5%", pad=0.04)
    cb4.minorticks_on()

    # Load all histories
    hsts = {}
    metrics = {"orbit_milestone": args.orbit, "orbit_actual": orb_act, "mdot0_target": MDOT0, "cases": {}}
    for cname, meta in cases.items():
        _, cm = read_hst_safe(Path(meta["dir"]) / "emri_disk.user.hst")
        hsts[cname] = cm
        if cm:
            torb = cm["time"] / T_ORB
            q_c = (1.0 / meta["Q"]) if meta["Q"] > 0 else 0.0
            g0 = gamma0_ttw(q_c)
            tail = torb >= max(torb[-1] - 5.0, 0.5 * torb[-1])
            metrics["cases"][cname] = {
                "orb_live": float(torb[-1]),
                "M_disk_frac": float(cm["M_disk"][-1] / cm["M_disk"][0]),
                "Mdot_bh1": float(np.mean(cm["Mdot_bh1"][tail])),
                "Mdot_sink2": float(np.mean(cm["Mdot_sink2"][tail])),
                "Mdot_out": float(np.mean(cm["Mdot_out"][tail])) if "Mdot_out" in cm else None,
                "T_cut_over_G0": float(np.mean(cm["T_grav_cut"][tail]) / g0) if g0 > 0 else None,
                "W_max": float(np.max(cm["W_max"])),
                "ncell_flr_max": float(np.max(cm["ncell_flr"])),
            }

    # Bottom-middle: Constant-Mdot outer feeding & accretion (const-nu vs const-alpha, all sink runs)
    ax = fig.add_subplot(gs_bot[0, 1])
    ax.axhline(1.0, color="k", lw=0.9, ls=":", label=r"Target $\dot{M}_0$")
    for cname, key, lab, col, ls in [
        ("W1_q0_nu01_M16",         "Mdot_out",   r"$\dot{M}_{\rm out}$ ($q=0$)",            "k",              "--"),
        ("W1_Q50_nu01_sink_M16",   "Mdot_bh1",   r"$\dot{M}_1$ ($Q=50$, $\nu$, sink)",      cz.PAL["green"],  "-"),
        ("W1_Q50_nu01_sink_M16",   "Mdot_sink2", r"$\dot{M}_2$ ($Q=50$, $\nu$, sink)",      cz.PAL["green"],  ":"),
        ("W1_Q100_nu01_sink_M16",  "Mdot_bh1",   r"$\dot{M}_1$ ($Q=100$, $\nu$, sink)",     cz.PAL["blue"],   "-"),
        ("W1_Q100_nu01_sink_M16",  "Mdot_sink2", r"$\dot{M}_2$ ($Q=100$, $\nu$, sink)",     cz.PAL["blue"],   ":"),
        ("W1_Q100_alpha01_ss_M16", "Mdot_bh1",   r"$\dot{M}_1$ ($Q=100$, $\alpha$, sink)",  cz.PAL["red"],    "-"),
        ("W1_Q100_alpha01_ss_M16", "Mdot_sink2", r"$\dot{M}_2$ ($Q=100$, $\alpha$, sink)",  cz.PAL["red"],    ":"),
    ]:
        cm = hsts.get(cname, {})
        if cm and key in cm:
            torb = cm["time"] / T_ORB
            y = smooth_orbits(torb, cm[key] / MDOT0, win=2.0)
            ax.plot(torb, y, color=col, ls=ls, lw=1.6, label=lab)
    ax.set_xlim(0, max(orb_act, 10.0))
    ax.set_ylim(0.0, 4.8)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$\dot{M} / \dot{M}_0$")
    ax.set_title(r"Constant-$\dot{M}_0$ Feeding & Sink Accretion")
    ax.legend(frameon=False, ncol=2, loc="upper right", fontsize=6.1, columnspacing=0.6, handlelength=1.6)

    # Bottom-right: Normalized GR torque across Q and viscosity prescription (no-sink + all sink runs)
    ax = fig.add_subplot(gs_bot[0, 2])
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    for cname, lab, col, ls in [
        ("W1_Q50_nu01_M16",        r"$Q=50$ ($\nu$)",            cz.PAL["red"],    "-"),
        ("W1_Q100_nu01_M16",       r"$Q=100$ ($\nu$)",           cz.PAL["blue"],   "-"),
        ("W1_Q1000_nu01_M16",      r"$Q=1000$ ($\nu$)",          cz.PAL["green"],  "-"),
        ("W1_Q1e4_nu01_M16",       r"$Q=10^4$ ($\nu$)",          cz.PAL["orange"], "-"),
        ("W1_Q50_nu01_sink_M16",   r"$Q=50$ ($\nu$, sink)",      cz.PAL["red"],    "--"),
        ("W1_Q100_nu01_sink_M16",  r"$Q=100$ ($\nu$, sink)",     cz.PAL["blue"],   "--"),
        ("W1_Q100_alpha01_ss_M16", r"$Q=100$ ($\alpha$, sink)",  "#7B2CBF",        ":"),
    ]:
        cm = hsts.get(cname, {})
        if cm:
            torb = cm["time"] / T_ORB
            g0 = gamma0_ttw(1.0 / cases[cname]["Q"])
            y = smooth_orbits(torb, cm["T_grav_cut"] / g0, win=2.0)
            ax.plot(torb, y, color=col, ls=ls, lw=1.6, label=lab)
    ax.set_xlim(0, max(orb_act, 10.0))
    ax.set_yscale("symlog", linthresh=0.1, linscale=0.5)
    ax.set_ylim(-14.0, 16.0)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax.set_title(r"Normalized GR Torque ($M/16$, symlog)")
    ax.legend(frameon=False, ncol=2, loc="lower center", fontsize=6.1, columnspacing=0.7, handlelength=1.8)

    fname = f"wave1_M16_orb_{args.orbit:04d}.png"
    out_wt = FIG_LIVE_DIR / fname
    out_art = ART_DIR / fname
    fig.savefig(out_wt, dpi=220)
    plt.close(fig)
    shutil.copy2(out_wt, out_art)
    print(f"SAVED_PNG={out_art}")
    print("METRICS_JSON=" + json.dumps(metrics))


if __name__ == "__main__":
    main()
