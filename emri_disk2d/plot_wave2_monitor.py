#!/usr/bin/env python3
"""
Live checkpoint dashboard for Wave 2 (prod1000_wave2_visc_sweep): 8x1-GPU M/16 1000-orbit
viscosity magnitude & prescription sweep (const-nu alpha0=0.03, 0.01 vs Shakura-Sunyaev
alpha=0.10, 0.03 across Q = 50, 100, 1000), compared directly against Wave 1 (alpha0=0.10).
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
WAVE2_DIR = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave2_visc_sweep")
FIG_LIVE_DIR = WT_ROOT / "figures" / "live_wave2"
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
        lo, hi = i - hl, i + hr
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
    m2 = json.loads((WAVE2_DIR / "manifest.json").read_text())
    cases2 = {c["name"]: c for c in m2["cases"]}
    m1 = json.loads((WAVE1_DIR / "manifest.json").read_text())
    cases1 = {c["name"]: c for c in m1["cases"]}

    # Top row: Q=100 across viscosity sweep: nu alpha0=0.03, nu alpha0=0.01, alpha=0.03
    d_q100_n003 = load_bin(Path(cases2["W2_Q100_nu003_M16"]["dir"]), bin_idx)
    d_q100_n001 = load_bin(Path(cases2["W2_Q100_nu001_M16"]["dir"]), bin_idx)
    d_q100_a003 = load_bin(Path(cases2["W2_Q100_alpha003_ss_M16"]["dir"]), bin_idx)
    # Bottom-left: Q=1000 low viscosity (nu alpha0=0.01) showing deep gap opening at low nu!
    d_q1000_n001 = load_bin(Path(cases2["W2_Q1000_nu001_M16"]["dir"]), bin_idx)
    orb_act = d_q100_n003["time"] / T_ORB

    fig = plt.figure(figsize=(12.8, 8.1))
    gs_top = GridSpec(1, 3, left=0.065, right=0.90, top=0.91, bottom=0.54, wspace=0.10)
    gs_bot = GridSpec(1, 3, left=0.058, right=0.975, top=0.43, bottom=0.08, wspace=0.44)
    fig.suptitle(rf"Wave 2 High-Res $M/16$ Viscosity Sweep (Constant-$\dot{{M}}_0$ Feeding, $t = {orb_act:.1f}\,T_{{\rm orb}}$, $32^2$ AMR)",
                 fontsize=12.0, y=0.97)

    norm = LogNorm(vmin=2e-2, vmax=4.0)
    im_top = None
    for idx_t, (dat, qval, tit) in enumerate([
        (d_q100_n003, 100.0, r"$Q=100$, const $\nu$ ($\alpha_0=0.03$)"),
        (d_q100_n001, 100.0, r"$Q=100$, const $\nu$ ($\alpha_0=0.01$)"),
        (d_q100_a003, 100.0, r"$Q=100$, $\alpha$-disk ($\alpha=0.03$)"),
    ]):
        ax = fig.add_subplot(gs_top[0, idx_t])
        q = 1.0 / qval
        rh = R_ORB * (q / 3.0) ** (1.0 / 3.0)
        (x1, y1), (x2, y2), m1_bh = orbit_pos(dat["time"], q)
        im_top = plot_amr(ax, dat, (-28, 28), (-28, 28), norm=norm, cmap=cz.CMAP["dens"])
        ax.add_patch(Circle((0, 0), R_ORB, fill=False, ec="white", lw=0.55, ls=":", alpha=0.6))
        ax.add_patch(Circle((x1, y1), 2.0 * m1_bh, fill=True, fc="black", ec="white", lw=0.9, zorder=5))
        ax.add_patch(Circle((x2, y2), rh, fill=False, ec="cyan", lw=1.0, ls="--", zorder=6))
        ax.set_xlabel(r"$x / M$")
        if idx_t == 0:
            ax.set_ylabel(r"$y / M$")
        else:
            ax.set_yticklabels([])
        ax.set_title(tit, fontsize=10.5)
    cax_top = fig.add_axes([0.915, 0.54, 0.016, 0.37])
    cb_top = fig.colorbar(im_top, cax=cax_top, label=r"$\Sigma$")
    cb_top.minorticks_on()

    # Bottom-left: Q=1000 low viscosity (alpha0=0.01)
    ax = fig.add_subplot(gs_bot[0, 0])
    q = 1.0e-3
    rh = R_ORB * (q / 3.0) ** (1.0 / 3.0)
    (x1, y1), (x2, y2), m1_bh = orbit_pos(d_q1000_n001["time"], q)
    im4 = plot_amr(ax, d_q1000_n001, (-28, 28), (-28, 28), norm=norm, cmap=cz.CMAP["dens"])
    ax.add_patch(Circle((0, 0), R_ORB, fill=False, ec="white", lw=0.55, ls=":", alpha=0.6))
    ax.add_patch(Circle((x1, y1), 2.0 * m1_bh, fill=True, fc="black", ec="white", lw=0.9, zorder=5))
    ax.add_patch(Circle((x2, y2), rh, fill=False, ec="cyan", lw=1.0, ls="--", zorder=6))
    ax.set_xlabel(r"$x / M$"); ax.set_ylabel(r"$y / M$")
    ax.set_title(r"$Q=1000$, const $\nu$ ($\alpha_0=0.01$)", fontsize=10.5)
    cb4 = cz.side_colorbar(fig, ax, im4, label=r"$\Sigma$", size="4.5%", pad=0.04)
    cb4.minorticks_on()

    # Load histories (Wave 2 + Wave 1 reference for alpha0=0.10)
    hsts2 = {}
    metrics = {"orbit_milestone": args.orbit, "orbit_actual": orb_act, "cases": {}}
    for cname, meta in cases2.items():
        _, cm = read_hst_safe(Path(meta["dir"]) / "emri_disk.user.hst")
        hsts2[cname] = cm
        if cm:
            torb = cm["time"] / T_ORB
            g0 = gamma0_ttw(1.0 / meta["Q"])
            tail = torb >= max(torb[-1] - 5.0, 0.5 * torb[-1])
            m1_avg = float(np.mean(cm["Mdot_bh1"][tail]))
            m2_avg = float(np.mean(cm["Mdot_sink2"][tail]))
            f2 = (m2_avg / (m1_avg + m2_avg)) if (meta["sink_2_enable"] and (m1_avg + m2_avg) > 0) else 0.0
            metrics["cases"][cname] = {
                "orb_live": float(torb[-1]),
                "visc_mode": meta["visc_mode"],
                "alpha_eff": meta["alpha_eff"],
                "mdot0_target": meta["mdot0_target"],
                "Mdot_bh1": m1_avg,
                "Mdot_sink2": m2_avg,
                "f2": f2,
                "Mdot_out": float(np.mean(cm["Mdot_out"][tail])) if "Mdot_out" in cm else None,
                "T_cut_over_G0": float(np.mean(cm["T_grav_cut"][tail]) / g0) if g0 > 0 else None,
                "W_max": float(np.max(cm["W_max"])),
                "ncell_flr_max": float(np.max(cm["ncell_flr"])),
            }

    _, cm_w1_q100_nu = read_hst_safe(Path(cases1["W1_Q100_nu01_sink_M16"]["dir"]) / "emri_disk.user.hst")
    _, cm_w1_q100_al = read_hst_safe(Path(cases1["W1_Q100_alpha01_ss_M16"]["dir"]) / "emri_disk.user.hst")
    _, cm_w1_q50_nu_sink = read_hst_safe(Path(cases1["W1_Q50_nu01_sink_M16"]["dir"]) / "emri_disk.user.hst")
    _, cm_w1_q1000_nu = read_hst_safe(Path(cases1["W1_Q1000_nu01_M16"]["dir"]) / "emri_disk.user.hst")

    # Bottom-middle: Preferential accretion fraction f2(t) across all 8 sink runs (Q=100 & Q=50)
    ax = fig.add_subplot(gs_bot[0, 1])
    for cm, lab, col, ls in [
        (cm_w1_q100_nu,                           r"$Q=100$, $\nu$ ($\alpha_0=0.10$)", cz.PAL["blue"],   "-"),
        (hsts2.get("W2_Q100_nu003_M16", {}),      r"$Q=100$, $\nu$ ($\alpha_0=0.03$)", cz.PAL["green"],  "-"),
        (hsts2.get("W2_Q100_nu001_M16", {}),      r"$Q=100$, $\nu$ ($\alpha_0=0.01$)", cz.PAL["orange"], "-"),
        (cm_w1_q100_al,                           r"$Q=100$, $\alpha=0.10$",           cz.PAL["red"],    "--"),
        (hsts2.get("W2_Q100_alpha003_ss_M16", {}),r"$Q=100$, $\alpha=0.03$",           "#7B2CBF",        "--"),
        (cm_w1_q50_nu_sink,                       r"$Q=50$, $\nu$ ($\alpha_0=0.10$)",  cz.PAL["blue"],   "-."),
        (hsts2.get("W2_Q50_nu003_M16", {}),       r"$Q=50$, $\nu$ ($\alpha_0=0.03$)",  cz.PAL["green"],  "-."),
        (hsts2.get("W2_Q50_alpha01_ss_M16", {}),  r"$Q=50$, $\alpha=0.10$",            cz.PAL["red"],    ":"),
    ]:
        if cm:
            torb = cm["time"] / T_ORB
            mask = torb <= max(orb_act, 10.0)
            m1_a = smooth_orbits(torb[mask], cm["Mdot_bh1"][mask], 2.0)
            m2_a = smooth_orbits(torb[mask], cm["Mdot_sink2"][mask], 2.0)
            f2_a = m2_a / np.maximum(m1_a + m2_a, 1e-12)
            ax.plot(torb[mask], f2_a, color=col, ls=ls, lw=1.6, label=lab)
    ax.set_xlim(0, max(orb_act, 10.0))
    ax.set_ylim(0.0, 1.05)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$f_2 = \dot{M}_2 / (\dot{M}_1 + \dot{M}_2)$")
    ax.set_title(r"Preferential Accretion $f_2$ (All Sink Runs)")
    ax.legend(frameon=False, ncol=2, loc="lower right", fontsize=5.6, columnspacing=0.6, handlelength=1.6)

    # Bottom-right: Normalized GR torque T_cut / Gamma_0 across viscosity (Q=1000 + Q=100/50 sink runs)
    ax = fig.add_subplot(gs_bot[0, 2])
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    for cm, qv, lab, col, ls in [
        (cm_w1_q1000_nu,                          1000.0, r"$Q=1000$, $\nu$ ($0.10$)", cz.PAL["blue"],   "-"),
        (hsts2.get("W2_Q1000_nu003_M16", {}),     1000.0, r"$Q=1000$, $\nu$ ($0.03$)", cz.PAL["green"],  "-"),
        (hsts2.get("W2_Q1000_nu001_M16", {}),     1000.0, r"$Q=1000$, $\nu$ ($0.01$)", cz.PAL["orange"], "-"),
        (hsts2.get("W2_Q1000_alpha01_ss_M16", {}),1000.0, r"$Q=1000$, $\alpha=0.10$",  cz.PAL["red"],    "--"),
        (cm_w1_q100_nu,                           100.0,  r"$Q=100$s, $\nu$ ($0.10$)", cz.PAL["blue"],   ":"),
        (hsts2.get("W2_Q100_nu003_M16", {}),      100.0,  r"$Q=100$s, $\nu$ ($0.03$)", cz.PAL["green"],  ":"),
        (hsts2.get("W2_Q100_nu001_M16", {}),      100.0,  r"$Q=100$s, $\nu$ ($0.01$)", cz.PAL["orange"], ":"),
        (cm_w1_q100_al,                           100.0,  r"$Q=100$s, $\alpha=0.10$",  cz.PAL["red"],    ":"),
        (hsts2.get("W2_Q100_alpha003_ss_M16", {}),100.0,  r"$Q=100$s, $\alpha=0.03$",  "#7B2CBF",        ":"),
        (cm_w1_q50_nu_sink,                       50.0,   r"$Q=50$s, $\nu$ ($0.10$)",  "#555555",        "-."),
        (hsts2.get("W2_Q50_nu003_M16", {}),       50.0,   r"$Q=50$s, $\nu$ ($0.03$)",  "k",              "-."),
        (hsts2.get("W2_Q50_alpha01_ss_M16", {}),  50.0,   r"$Q=50$s, $\alpha=0.10$",   cz.PAL["red"],    "-."),
    ]:
        if cm:
            torb = cm["time"] / T_ORB
            mask = torb <= max(orb_act, 10.0)
            g0 = gamma0_ttw(1.0 / qv)
            y = smooth_orbits(torb[mask], cm["T_grav_cut"][mask] / g0, 2.0)
            ax.plot(torb[mask], y, color=col, ls=ls, lw=1.5, label=lab)
    ax.set_xlim(0, max(orb_act, 10.0))
    ax.set_yscale("symlog", linthresh=0.03, linscale=0.5)
    ax.set_ylim(-20.0, 2.5)
    ax.set_yticks([-10.0, -1.0, -0.1, 0.0, 0.1, 1.0])
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax.set_title(r"Normalized GR Torque vs Viscosity ($M/16$)")
    ax.legend(frameon=False, ncol=2, loc="lower center", fontsize=5.3, columnspacing=0.6, handlelength=1.6)

    fname = f"wave2_M16_orb_{args.orbit:04d}.png"
    out_wt = FIG_LIVE_DIR / fname
    out_art = ART_DIR / fname
    fig.savefig(out_wt, dpi=220)
    plt.close(fig)
    shutil.copy2(out_wt, out_art)
    print(f"SAVED_PNG={out_art}")
    print("METRICS_JSON=" + json.dumps(metrics))


if __name__ == "__main__":
    main()
