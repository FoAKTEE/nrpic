#!/usr/bin/env python3
"""
Dedicated 2x2 Cyclic Zoom comparison of accretion rates (Mdot_1, Mdot_2, f_2) and
normalized Hill-cut gravitational torques (T_grav,cut / Gamma_0) across all M/16
constant-Mdot feeding runs (Wave 1 1000-orbit suite + Wave 2 viscosity sweep),
including every sink and no-sink simulation.
"""

import json
import math
import shutil
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
WAVE1_DIR = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01")
WAVE2_DIR = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave2_visc_sweep")
FIG_DIR = WT_ROOT / "figures"
ART_DIR = Path("/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/3a0f4953-591d-4f48-bdbb-740e864c8b02")
FIG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
import czstyle as cz

cz.use_style()

R_ORB = 10.0
OMEGA_ORB = R_ORB ** (-1.5)
T_ORB = 2.0 * math.pi / OMEGA_ORB
H_OVER_R = 0.07
MDOT0_ALPHA01 = 3.0 * math.pi * 0.1 * (H_OVER_R ** 2) * math.sqrt(R_ORB)


def gamma0_ttw(q: float) -> float:
    """Linear Type-I torque scale Gamma_0 = (q/h)^2 * Sigma_0 * r_p^4 * Omega_p^2."""
    return ((q / H_OVER_R) ** 2) * (R_ORB ** 4) * (OMEGA_ORB ** 2) if q > 0.0 else 0.0


def read_hst_safe(path: Path) -> dict:
    cols, rows = [], []
    if not path.exists():
        return {}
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
        return {}
    arr = np.asarray(rows, dtype=np.float64)
    return {c: arr[:, i] for i, c in enumerate(cols)}


def smooth_orbits(t_orb_arr, y, win=2.0):
    """Integer-orbit trailing/leading full-window boxcar average."""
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


def save_pair(fig, stem: str):
    for ext in ("png", "pdf"):
        out = FIG_DIR / f"{stem}.{ext}"
        fig.savefig(out, dpi=300)
    plt.close(fig)
    shutil.copy2(FIG_DIR / f"{stem}.png", ART_DIR / f"{stem}.png")
    print(f"SAVED_PAIR={FIG_DIR / stem}.{{png,pdf}}")


def main():
    m1 = json.loads((WAVE1_DIR / "manifest.json").read_text())
    m2 = json.loads((WAVE2_DIR / "manifest.json").read_text())
    cases1 = {c["name"]: c for c in m1["cases"]}
    cases2 = {c["name"]: c for c in m2["cases"]}

    hst1 = {k: read_hst_safe(Path(meta["dir"]) / "emri_disk.user.hst") for k, meta in cases1.items()}
    hst2 = {k: read_hst_safe(Path(meta["dir"]) / "emri_disk.user.hst") for k, meta in cases2.items()}

    w2_orbs = [cm["time"][-1] / T_ORB for cm in hst2.values() if cm]
    t_w2_live = max(w2_orbs) if w2_orbs else 200.0
    t_w2_min = min(w2_orbs) if w2_orbs else 200.0

    fig, axes = plt.subplots(2, 2, figsize=(11.8, 8.8))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.935, bottom=0.075, wspace=0.26, hspace=0.28)

    # Top-left: Wave 1 (1000 orbits, alpha0=0.10) Mdot / Mdot0 (no-sink vs all sink runs)
    ax = axes[0, 0]
    ax.axhline(1.0, color="k", lw=0.9, ls=":", label=r"Target $\dot{M}_0$")
    w1_mdot_specs = [
        ("W1_q0_nu01_M16",         "Mdot_out",   r"$\dot{M}_{\rm out}$ ($q=0$)",            "k",              "--", 1.5),
        ("W1_Q50_nu01_M16",        "Mdot_bh1",   r"$\dot{M}_1$ ($Q=50$, no sink)",          cz.PAL["orange"], "-.", 1.2),
        ("W1_Q100_nu01_M16",       "Mdot_bh1",   r"$\dot{M}_1$ ($Q=100$, no sink)",         "#7B2CBF",        "-.", 1.2),
        ("W1_Q50_nu01_sink_M16",   "Mdot_bh1",   r"$\dot{M}_1$ ($Q=50$, $\nu$, sink)",      cz.PAL["green"],  "-",  1.7),
        ("W1_Q50_nu01_sink_M16",   "Mdot_sink2", r"$\dot{M}_2$ ($Q=50$, $\nu$, sink)",      cz.PAL["green"],  ":",  1.7),
        ("W1_Q100_nu01_sink_M16",  "Mdot_bh1",   r"$\dot{M}_1$ ($Q=100$, $\nu$, sink)",     cz.PAL["blue"],   "-",  1.7),
        ("W1_Q100_nu01_sink_M16",  "Mdot_sink2", r"$\dot{M}_2$ ($Q=100$, $\nu$, sink)",     cz.PAL["blue"],   ":",  1.7),
        ("W1_Q100_alpha01_ss_M16", "Mdot_bh1",   r"$\dot{M}_1$ ($Q=100$, $\alpha$, sink)",  cz.PAL["red"],    "-",  1.7),
        ("W1_Q100_alpha01_ss_M16", "Mdot_sink2", r"$\dot{M}_2$ ($Q=100$, $\alpha$, sink)",  cz.PAL["red"],    ":",  1.7),
    ]
    for cname, key, lab, col, ls, lw in w1_mdot_specs:
        cm = hst1.get(cname, {})
        if cm and key in cm:
            torb = cm["time"] / T_ORB
            y = smooth_orbits(torb, cm[key] / MDOT0_ALPHA01, win=4.0)
            ax.plot(torb, y, color=col, ls=ls, lw=lw, label=lab)
    ax.set_xlim(0.0, 1000.0)
    ax.set_ylim(0.0, 5.4)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$\dot{M} / \dot{M}_0$")
    ax.set_title(r"Wave 1 ($M/16$, $\alpha_0=0.10$): Feeding & Sink Accretion")
    ax.legend(frameon=False, ncol=2, loc="upper right", fontsize=7.0, columnspacing=0.8, handlelength=1.8)

    # Top-right: Wave 1 + Wave 2 preferential accretion f2(t) across all 8 sink runs
    ax = axes[0, 1]
    sink_f2_specs = [
        (hst1.get("W1_Q100_nu01_sink_M16", {}),  r"$Q=100$, $\nu$ ($\alpha_0=0.10$)", cz.PAL["blue"],   "-",  True),
        (hst2.get("W2_Q100_nu003_M16", {}),      r"$Q=100$, $\nu$ ($\alpha_0=0.03$)", cz.PAL["green"],  "-",  False),
        (hst2.get("W2_Q100_nu001_M16", {}),      r"$Q=100$, $\nu$ ($\alpha_0=0.01$)", cz.PAL["orange"], "-",  False),
        (hst1.get("W1_Q100_alpha01_ss_M16", {}), r"$Q=100$, $\alpha=0.10$",           cz.PAL["red"],    "--", True),
        (hst2.get("W2_Q100_alpha003_ss_M16", {}),r"$Q=100$, $\alpha=0.03$",           "#7B2CBF",        "--", False),
        (hst1.get("W1_Q50_nu01_sink_M16", {}),   r"$Q=50$, $\nu$ ($\alpha_0=0.10$)",  cz.PAL["blue"],   "-.", True),
        (hst2.get("W2_Q50_nu003_M16", {}),       r"$Q=50$, $\nu$ ($\alpha_0=0.03$)",  cz.PAL["green"],  "-.", False),
        (hst2.get("W2_Q50_alpha01_ss_M16", {}),  r"$Q=50$, $\alpha=0.10$",            cz.PAL["red"],    ":",  False),
    ]
    x_right = t_w2_live * 1.03
    for cm, lab, col, ls, is_w1 in sink_f2_specs:
        if cm:
            torb = cm["time"] / T_ORB
            m1_all = smooth_orbits(torb, cm["Mdot_bh1"], 2.0)
            m2_all = smooth_orbits(torb, cm["Mdot_sink2"], 2.0)
            f2_all = m2_all / np.maximum(m1_all + m2_all, 1e-12)
            mask = torb <= t_w2_live
            ax.plot(torb[mask], f2_all[mask], color=col, ls=ls, lw=1.7, label=lab)
            if is_w1:
                tail = torb >= 900.0
                f2_asym = float(np.mean(cm["Mdot_sink2"][tail]) /
                                max(np.mean(cm["Mdot_bh1"][tail] + cm["Mdot_sink2"][tail]), 1e-12))
                ax.plot([x_right], [f2_asym], marker="D", ms=5.0, color=col, mec="k", mew=0.6, clip_on=False)
    ax.axvline(t_w2_min, color="#888888", lw=0.7, ls=":")
    ax.set_xlim(0.0, t_w2_live * 1.07)
    ax.set_ylim(0.0, 1.04)
    ax.set_xlabel(r"$t / T_{\rm orb}$ (diamonds mark W1 900–1000$T_{\rm orb}$ mean)")
    ax.set_ylabel(r"$f_2 = \dot{M}_2 / (\dot{M}_1 + \dot{M}_2)$")
    ax.set_title(r"All 8 $M/16$ Sink Runs: Preferential Accretion vs Viscosity")
    ax.legend(frameon=False, ncol=2, loc="lower right", fontsize=7.0, columnspacing=0.8, handlelength=1.8)

    # Bottom-left: Wave 1 (1000 orbits) Normalized GR Torque (no-sink vs all sink runs)
    ax = axes[1, 0]
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    w1_torq_specs = [
        ("W1_Q50_nu01_M16",        50.0,    r"$Q=50$ ($\nu$)",           cz.PAL["red"],    "-"),
        ("W1_Q100_nu01_M16",       100.0,   r"$Q=100$ ($\nu$)",          cz.PAL["blue"],   "-"),
        ("W1_Q1000_nu01_M16",      1000.0,  r"$Q=1000$ ($\nu$)",         cz.PAL["green"],  "-"),
        ("W1_Q1e4_nu01_M16",       10000.0, r"$Q=10^4$ ($\nu$)",         cz.PAL["orange"], "-"),
        ("W1_Q50_nu01_sink_M16",   50.0,    r"$Q=50$ ($\nu$, sink)",     cz.PAL["red"],    "--"),
        ("W1_Q100_nu01_sink_M16",  100.0,   r"$Q=100$ ($\nu$, sink)",    cz.PAL["blue"],   "--"),
        ("W1_Q100_alpha01_ss_M16", 100.0,   r"$Q=100$ ($\alpha$, sink)", "#7B2CBF",        ":"),
    ]
    for cname, qv, lab, col, ls in w1_torq_specs:
        cm = hst1.get(cname, {})
        if cm:
            torb = cm["time"] / T_ORB
            g0 = gamma0_ttw(1.0 / qv)
            y = smooth_orbits(torb, cm["T_grav_cut"] / g0, win=4.0)
            ax.plot(torb, y, color=col, ls=ls, lw=1.7, label=lab)
    ax.set_xlim(0.0, 1000.0)
    ax.set_yscale("symlog", linthresh=0.1, linscale=0.5)
    ax.set_ylim(-14.0, 16.0)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax.set_title(r"Wave 1 ($M/16$, 1000 $T_{\rm orb}$): No-Sink vs Sink Torque")
    ax.legend(frameon=False, ncol=2, loc="lower center", fontsize=7.0, columnspacing=0.9, handlelength=1.9)

    # Bottom-right: Wave 1 + Wave 2 Viscosity Sweep Normalized GR Torque (all 12 binary runs)
    ax = axes[1, 1]
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    w2_torq_specs = [
        (hst1.get("W1_Q1000_nu01_M16", {}),       1000.0, r"$Q=1000$, $\nu$ ($0.10$)", cz.PAL["blue"],   "-"),
        (hst2.get("W2_Q1000_nu003_M16", {}),      1000.0, r"$Q=1000$, $\nu$ ($0.03$)", cz.PAL["green"],  "-"),
        (hst2.get("W2_Q1000_nu001_M16", {}),      1000.0, r"$Q=1000$, $\nu$ ($0.01$)", cz.PAL["orange"], "-"),
        (hst2.get("W2_Q1000_alpha01_ss_M16", {}), 1000.0, r"$Q=1000$, $\alpha=0.10$",  cz.PAL["red"],    "--"),
        (hst1.get("W1_Q100_nu01_sink_M16", {}),   100.0,  r"$Q=100$s, $\nu$ ($0.10$)", cz.PAL["blue"],   ":"),
        (hst2.get("W2_Q100_nu003_M16", {}),       100.0,  r"$Q=100$s, $\nu$ ($0.03$)", cz.PAL["green"],  ":"),
        (hst2.get("W2_Q100_nu001_M16", {}),       100.0,  r"$Q=100$s, $\nu$ ($0.01$)", cz.PAL["orange"], ":"),
        (hst1.get("W1_Q100_alpha01_ss_M16", {}),  100.0,  r"$Q=100$s, $\alpha=0.10$",  cz.PAL["red"],    ":"),
        (hst2.get("W2_Q100_alpha003_ss_M16", {}), 100.0,  r"$Q=100$s, $\alpha=0.03$",  "#7B2CBF",        ":"),
        (hst1.get("W1_Q50_nu01_sink_M16", {}),    50.0,   r"$Q=50$s, $\nu$ ($0.10$)",  "#555555",        "-."),
        (hst2.get("W2_Q50_nu003_M16", {}),        50.0,   r"$Q=50$s, $\nu$ ($0.03$)",  "k",              "-."),
        (hst2.get("W2_Q50_alpha01_ss_M16", {}),   50.0,   r"$Q=50$s, $\alpha=0.10$",   cz.PAL["red"],    "-."),
    ]
    for cm, qv, lab, col, ls in w2_torq_specs:
        if cm:
            torb = cm["time"] / T_ORB
            mask = torb <= t_w2_live
            g0 = gamma0_ttw(1.0 / qv)
            y = smooth_orbits(torb[mask], cm["T_grav_cut"][mask] / g0, win=2.0)
            ax.plot(torb[mask], y, color=col, ls=ls, lw=1.6, label=lab)
    ax.set_xlim(0.0, t_w2_live * 1.07)
    ax.set_yscale("symlog", linthresh=0.03, linscale=0.5)
    ax.set_ylim(-20.0, 2.5)
    ax.set_yticks([-10.0, -1.0, -0.1, 0.0, 0.1, 1.0])
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax.set_title(r"Viscosity Sweep ($M/16$): $Q=1000$ vs All Sink Torques")
    ax.legend(frameon=False, ncol=2, loc="lower center", fontsize=6.4, columnspacing=0.8, handlelength=1.8)

    save_pair(fig, "fig_m16_mdot_torque_all_sinks")


if __name__ == "__main__":
    main()
