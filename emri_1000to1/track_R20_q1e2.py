#!/usr/bin/env python3
"""
Pure-CPU live tracker, 1SF/2SF/PN comparator, junk-wave/eccentricity auditor,
and incremental GIF movie builder for the 4-GPU R0 = 20 M, q = 1/100 (0.01) suite
on reserved node gb211:
  - GPU 0: Q100_R20_M16_bssn       (Hero M/16 BSSN, COM frame)
  - GPU 1: Q100_R20_M16_bssn_q0vac (Exact topology-matched ghost vacuum twin)
  - GPU 2: Q100_R20_M16_z4c        (M/16 Z4c formulation twin, kappa1=0.02)
  - GPU 3: Q100_R20_M8_bssn_fast   (2.5x faster M/8 BSSN resolution & ecc scout)
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import sys

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Circle
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.signal import butter, filtfilt

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

CZ_DIR = "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources"
if os.path.isdir(CZ_DIR) and CZ_DIR not in sys.path:
    sys.path.insert(0, CZ_DIR)
import czstyle as cz

from analyze_emri_gw import (
    lm_col,
    load_waveform_spheres,
    r_areal_from_iso,
    read_single_traj,
    read_single_trajmet,
    safe_load_table,
    spec_eccentricity_control,
)
from pn_2sf_reference import EMRIReferenceModel
from render_emri_movie import draw_amr_blocks, rasterize_xy_slice, read_athenak_bin

BASE = "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_1000to1/R20_q1e2"
FIG_DIR = "/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/4711f0ad-d16f-4545-9162-7447383807b1"

RUN_SPECS = [
    ("Q100_R20_M16_bssn",        r"M/16 BSSN (Hero)",        cz.PAL["red"],   "-",  1.70),
    ("Q100_R20_M4p_sig075_bssn", r"M/4p $\sigma=0.75$ BSSN", cz.PAL["green"], "--", 1.45),
    ("Q100_R20_M8_bssn_fast",    r"M/8 BSSN (fast)",         cz.PAL["blue"],  "-.", 1.35),
    ("Q100_R20_M16_bssn_q0vac",  r"$q=0$ ghost vac",         "0.40",          ":",  1.25),
]


def lowpass_gw(u, z, fcut=0.025):
    """Zero-phase Butterworth low-pass filter to remove high-frequency AMR regrid hash."""
    if len(u) < 28:
        return z.copy()
    dt = float(np.median(np.diff(u)))
    if dt <= 0.0:
        return z.copy()
    wn = min(max(fcut / (0.5 / dt), 1e-4), 0.95)
    b, a = butter(4, wn, btype="low")
    return filtfilt(b, a, z.real) + 1j * filtfilt(b, a, z.imag)


def parse_log_speed(log_path):
    """Return (id_maxH, nmb, M_per_hr) from AthenaK log."""
    if not os.path.isfile(log_path):
        return math.nan, None, math.nan
    id_h = math.nan
    nmb = None
    pts = []
    with open(log_path, "r", errors="replace") as f:
        for line in f:
            if "id_solve" in line or "initial-data solve" in line:
                m = re.search(r"max\|H\|(?:\s*=|\s+[0-9.eE+-]+\s*->)\s*([0-9.eE+-]+)", line)
                if m:
                    id_h = float(m.group(1))
            if "Total number of MeshBlocks" in line or "nmb_thisrank" in line:
                m = re.search(r"Total number of MeshBlocks\s*=\s*(\d+)|nmb_thisrank\s*=?\s*(\d+)", line)
                if m:
                    nmb = int(m.group(1) or m.group(2))
            if "elapsed=" in line and "time=" in line:
                me = re.search(r"elapsed=([0-9.eE+-]+)\s+cycle=\d+\s+time=([0-9.eE+-]+)", line)
                if me:
                    pts.append((float(me.group(1)), float(me.group(2))))
    rate = math.nan
    if len(pts) >= 2 and pts[-1][0] > pts[0][0] + 1.0:
        # Use last half to reflect steady speed past id_solve
        i0 = max(0, len(pts) // 2 - 1)
        dt_w = pts[-1][0] - pts[i0][0]
        dt_m = pts[-1][1] - pts[i0][1]
        if dt_w > 0.5:
            rate = 3600.0 * dt_m / dt_w
    return id_h, nmb, rate


def load_run_live(name):
    d = os.path.join(BASE, name)
    if not os.path.isdir(d):
        return None
    meta_p = os.path.join(d, "run_meta.json")
    if not os.path.isfile(meta_p):
        return None
    with open(meta_p, "r") as f:
        meta = json.load(f)
    q = float(meta["q"])
    R0 = float(meta["R0"])
    radii = [float(r) for r in meta["extraction_radii"]]
    traj = read_single_traj(os.path.join(d, f"{name}.traj.bin"))
    tmet = read_single_trajmet(os.path.join(d, f"{name}.trajmet.bin"))
    co0 = safe_load_table(os.path.join(d, f"{name}.co_0.txt"), min_cols=5, tcol=1)
    hs = safe_load_table(os.path.join(d, f"{name}.horizon_summary_0.txt"), min_cols=12, tcol=1)
    z4c = safe_load_table(os.path.join(d, f"{name}.z4c.user.hst"), min_cols=10, tcol=0)
    nrp = safe_load_table(os.path.join(d, f"{name}.nrpic.hst"), min_cols=10, tcol=0)
    spheres = load_waveform_spheres(d, radii)
    id_h, nmb, mph = parse_log_speed(os.path.join(d, f"{name}.log"))

    if traj is None or len(traj) < 2:
        return {"name": name, "meta": meta, "ready": False, "id_h": id_h, "nmb": nmb, "mph": mph}

    t = traj[:, 0]
    xp = traj[:, 2:5]
    up = traj[:, 5:8]
    if co0 is not None and len(co0) > 1:
        xbh = np.column_stack([np.interp(t, co0[:, 1], co0[:, j]) for j in (2, 3, 4)])
    else:
        xbh = np.zeros_like(xp)
    xr = xp - xbh
    r_iso = np.linalg.norm(xr, axis=1)
    R_iso = r_areal_from_iso(r_iso)
    if tmet is not None and len(tmet) > 1:
        gzz = np.interp(t, tmet[:, 0], tmet[:, 11])
        Rg_raw = r_iso * np.sqrt(np.maximum(gzz, 1.0e-6))
        Rg_sub = Rg_raw - (Rg_raw[0] - R0)
    else:
        Rg_raw = R_iso.copy()
        Rg_sub = R_iso.copy()
    Rg = R_iso
    phi = np.unwrap(np.arctan2(xr[:, 1], xr[:, 0]))
    Lz = xr[:, 0] * up[:, 1] - xr[:, 1] * up[:, 0]
    dt_m = float(np.median(np.diff(t))) if len(t) > 1 else 0.5
    ks = max(1, int(round(8.0 / max(dt_m, 1e-4))))
    om = np.gradient(phi, t)
    if len(t) > 2 * ks + 4:
        om[ks:-ks] = (phi[2 * ks:] - phi[:-2 * ks]) / (t[2 * ks:] - t[:-2 * ks])
        om[:ks] = om[ks]
        om[-ks:] = om[-ks - 1]
    R_om = ((1.0 + q) / (np.maximum(np.abs(om), 1e-6) ** 2)) ** (1.0 / 3.0)

    return {
        "name": name, "meta": meta, "q": q, "R0": R0, "radii": radii, "ready": True,
        "t": t, "xp": xp, "xbh": xbh, "xr": xr, "r_iso": r_iso,
        "Rg": Rg, "Rg_raw": Rg_raw, "Rg_sub": Rg_sub,
        "phi": phi, "om": om, "R_om": R_om, "Lz": Lz,
        "co0": co0, "hs": hs, "z4c": z4c, "nrp": nrp, "spheres": spheres,
        "id_h": id_h, "nmb": nmb, "mph": mph,
    }


def subtract_vac_spheres(sp_emri, sp_vac, radii):
    """Topology-matched vacuum subtraction across common radii & time."""
    clean = {}
    for rad in radii:
        if rad not in sp_emri:
            continue
        sp = sp_emri[rad]
        if sp_vac is None or rad not in sp_vac:
            clean[rad] = {
                "t": sp["t"], "u": sp["u"], "r_star": sp["r_star"], "R_areal": sp["R_areal"],
                "re": sp["re"].copy(), "im": sp["im"].copy(), "sub": False,
            }
            continue
        vsp = sp_vac[rad]
        t_max = min(float(sp["t"][-1]), float(vsp["t"][-1]))
        mc = sp["t"] <= t_max + 1e-9
        re_c = sp["re"][mc].copy()
        im_c = sp["im"][mc].copy()
        nc = min(re_c.shape[1], vsp["re"].shape[1])
        for c in range(1, nc):
            re_c[:, c] -= np.interp(sp["t"][mc], vsp["t"], vsp["re"][:, c])
            im_c[:, c] -= np.interp(sp["t"][mc], vsp["t"], vsp["im"][:, c])
        clean[rad] = {
            "t": sp["t"][mc], "u": sp["u"][mc], "r_star": sp["r_star"], "R_areal": sp["R_areal"],
            "re": re_c, "im": im_c, "sub": True,
        }
    return clean


def align_ref_psi4(u_wf, psi_nr, ev_ref, u_align=100.0):
    """Align analytical reference rPsi4_22 in phase to NR waveform past initial junk."""
    if len(u_wf) < 12:
        return ev_ref["t"], ev_ref["rPsi4_22"]
    m_ref = ev_ref["t"] <= max(float(u_wf[-1]) + 20.0, 50.0)
    u_r = ev_ref["t"][m_ref]
    phi_nr = np.unwrap(np.angle(psi_nr))
    dphi = np.gradient(phi_nr, u_wf)
    cm = u_wf >= min(80.0, 0.5 * float(u_wf[-1]))
    sgn = float(np.median(dphi[cm])) if np.any(cm) else -1.0
    z_r = np.conj(ev_ref["rPsi4_22"][m_ref]) if sgn > 0 else ev_ref["rPsi4_22"][m_ref].copy()
    ua = min(u_align, float(u_wf[-1]) * 0.75)
    if ua >= float(u_wf[0]) + 5.0 and ua <= float(u_r[-1]):
        ph_nr = float(np.angle(np.interp(ua, u_wf, psi_nr.real) + 1j * np.interp(ua, u_wf, psi_nr.imag)))
        ph_rf = float(np.angle(np.interp(ua, u_r, z_r.real) + 1j * np.interp(ua, u_r, z_r.imag)))
        z_r = z_r * np.exp(1j * (ph_nr - ph_rf))
    return u_r, z_r


def plot_live_tracking(runs, vac_run, ref_models, out_png):
    cz.use_style()
    ev_1sf, ev_2sf, ev_pn = ref_models
    hero = runs.get("Q100_R20_M16_bssn")
    if hero is None or not hero["ready"]:
        hero = next((r for r in runs.values() if r and r["ready"] and r["q"] > 0), None)
    if hero is None:
        return

    t_max = max(float(r["t"][-1]) for r in runs.values() if r and r["ready"])
    fig, axes = plt.subplots(2, 3, figsize=(13.6, 7.6))
    fig.subplots_adjust(left=0.062, right=0.980, bottom=0.080, top=0.900, wspace=0.30, hspace=0.36)

    # --- (0,0) Relative Orbit + Primary BH COM Orbit Inset ---
    ax = axes[0, 0]
    ax.add_patch(Circle((0, 0), float(hero["meta"]["ic"]["r_iso"]), fill=False, ec="grey", ls=":", lw=1.0, label=r"$r_{\rm iso,0}=18.99\,M$"))
    for nm, lbl, col, ls, lw in RUN_SPECS:
        r = runs.get(nm)
        if r and r["ready"] and r["q"] > 0:
            st = max(1, len(r["t"]) // 2000)
            ax.plot(r["xr"][::st, 0], r["xr"][::st, 1], color=col, ls=ls, lw=lw, label=lbl)
    ax.plot(hero["xr"][0, 0], hero["xr"][0, 1], "o", color=cz.PAL["green"], ms=4.5, zorder=5)
    ax.plot(hero["xr"][-1, 0], hero["xr"][-1, 1], "o", color=cz.PAL["red"], ms=5.0, mec="k", mew=0.6, zorder=6)
    ax.add_patch(Circle((0, 0), 0.93, fc="k", ec="k", lw=0.6, zorder=5))
    ax.set_aspect("equal")
    ax.set_xlim(-22.5, 22.5); ax.set_ylim(-22.5, 25.5)
    ax.set_title(r"Equatorial COM Orbit ($R_0=20\,M$, $q=10^{-2}$)")
    ax.set_xlabel(r"$x-x_{\rm BH}\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$y-y_{\rm BH}\,[M]$")
    ax.legend(frameon=False, fontsize=6.3, ncol=1, loc="upper left", handlelength=1.2)
    # Inset showing SMBH reflex motion around COM (expected radius ~ 0.188 M)
    iax = inset_axes(ax, width="33%", height="33%", loc="lower right", borderpad=0.8)
    iax.add_patch(Circle((0, 0), 0.188, fill=False, ec="0.45", ls=":", lw=0.8))
    iax.plot(hero["xbh"][:, 0], hero["xbh"][:, 1], color=cz.PAL["red"], lw=1.15)
    iax.plot(hero["xbh"][-1, 0], hero["xbh"][-1, 1], "o", color="k", ms=3.0)
    iax.set_aspect("equal")
    iax.set_xlim(-0.26, 0.26); iax.set_ylim(-0.26, 0.26)
    iax.set_xticks([-0.2, 0.0, 0.2]); iax.set_yticks([-0.2, 0.0, 0.2])
    iax.tick_params(labelsize=6.0, direction="in", top=True, right=True)
    iax.set_title(r"$\mathbf{x}_{\rm BH}$ ($r\approx 0.19\,M$)", fontsize=6.5, pad=2)

    # --- (0,1) Areal Separation R_geom(t) vs 1SF / 2SF / 3.5PN ---
    ax = axes[0, 1]
    m1 = ev_1sf["t"] <= t_max; m2 = ev_2sf["t"] <= t_max; mp = ev_pn["t"] <= t_max
    ax.plot(ev_1sf["t"][m1], ev_1sf["R"][m1], color="k", ls="--", lw=1.25, label="1SF (RWZ)")
    ax.plot(ev_2sf["t"][m2], ev_2sf["R"][m2], color="0.35", ls="-", lw=1.25, alpha=0.85, label="2SF (Pound20)")
    ax.plot(ev_pn["t"][mp], ev_pn["R"][mp], color=cz.PAL["orange"], ls=":", lw=1.35, label="3.5PN/4PN")
    for nm, lbl, col, ls, lw in RUN_SPECS:
        r = runs.get(nm)
        if r and r["ready"]:
            st = max(1, len(r["t"]) // 2000)
            ax.plot(r["t"][::st], r["Rg"][::st], color=col, ls=ls, lw=lw, label=lbl)
    ax.set_xlim(0.0, max(t_max, 50.0))
    all_rg = np.concatenate([r["Rg"] for r in runs.values() if r and r["ready"]])
    rmin_p = min(19.95, float(np.min(all_rg)) - 0.01)
    rmax_p = max(20.05, float(np.max(all_rg)) + 0.02)
    ax.set_ylim(rmin_p, rmax_p)
    ax.set_title(r"Areal Separation $R_{\rm geom}(t)$ vs 1SF/2SF/PN")
    ax.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$R_{\rm geom}\,[M]$")
    ax.legend(frameon=False, fontsize=6.0, ncol=2, loc="upper left", columnspacing=0.45, handlelength=1.2)

    # --- (0,2) Orbital Phase Residual Delta Phi = Phi_NR - Phi_2SF & Delta Lz/Lz0 ---
    ax = axes[0, 2]
    ax.axhline(0.0, color="k", lw=0.9, ls="--", alpha=0.7)
    for nm, lbl, col, ls, lw in RUN_SPECS:
        r = runs.get(nm)
        if not (r and r["ready"]):
            continue
        st = max(1, len(r["t"]) // 1500)
        tt = r["t"][::st]
        if r["q"] > 0:
            phi_2 = np.interp(tt, ev_2sf["t"], ev_2sf["phi"])
            dphi = (r["phi"][::st] - r["phi"][0]) - (phi_2 - ev_2sf["phi"][0])
            ax.plot(tt, dphi, color=col, ls=ls, lw=lw, label=rf"$\Delta\Phi$ {lbl}")
        else:
            # Ghost test particle phase relative to exact Schwarzschild circular frequency 20^-1.5
            phi_s = (20.0 ** (-1.5)) * tt
            dphi = (r["phi"][::st] - r["phi"][0]) - phi_s
            ax.plot(tt, dphi, color=col, ls=ls, lw=lw, label=r"$\Delta\Phi$ $q=0$ ghost")
    # Also show 1SF - 2SF difference curve
    tt_r = ev_2sf["t"][m2]
    dphi_12 = np.interp(tt_r, ev_1sf["t"], ev_1sf["phi"]) - ev_2sf["phi"][m2]
    ax.plot(tt_r, dphi_12, color="0.45", ls="-.", lw=1.1, label=r"$\Phi_{\rm 1SF}-\Phi_{\rm 2SF}$")
    ax.set_xlim(0.0, max(t_max, 50.0))
    ax.set_title(r"Phase Tracking $\Delta\Phi(t)=\Phi_{\rm NR}-\Phi_{\rm 2SF}$")
    ax.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Phase residual $\Delta\Phi\,[\mathrm{rad}]$")
    ax.legend(frameon=False, fontsize=6.0, ncol=1, loc="lower left", handlelength=1.2)

    # --- (1,0) Topology-Matched Vac-Sub Waveform Re[rPsi4_22] vs 1SF/2SF ---
    ax = axes[1, 0]
    vac_sp = vac_run["spheres"] if (vac_run and vac_run["ready"]) else None
    hero_clean = subtract_vac_spheres(hero["spheres"], vac_sp, hero["radii"])
    plotted_wf = False
    u_ref_hi = 50.0
    col22 = lm_col(2, 2)
    has_r75 = 75.0 in hero_clean and np.any(hero_clean[75.0]["u"] > 5.0)
    raw_rad = 75.0 if has_r75 else 50.0
    for rad, col, ls in [(50.0, cz.PAL["green"], ":"), (75.0, cz.PAL["red"], "-"), (100.0, cz.PAL["blue"], "--")]:
        if rad in hero_clean and len(hero_clean[rad]["u"]) > 8:
            sp = hero_clean[rad]
            u = sp["u"]
            z22 = sp["re"][:, col22] + 1j * sp["im"][:, col22]
            if np.any(u > 5.0):
                mu = u > 5.0
                uu = u[mu]
                zz = z22[mu]
                zz_lp = lowpass_gw(uu, zz, fcut=0.025) if len(uu) >= 28 else zz
                if rad == raw_rad:
                    ax.plot(uu, 1e6 * zz.real, color="0.65", lw=0.55, alpha=0.20)
                ax.plot(uu, 1e6 * zz_lp.real, color=col, ls=ls, lw=1.35, label=rf"NR $r={rad:.0f}\,M$")
                u_ref_hi = max(u_ref_hi, float(u[-1]))
                plotted_wf = True
    if plotted_wf:
        valid_rads = [r for r in hero_clean if np.any(hero_clean[r]["u"] > 5.0)]
        rad0 = 75.0 if has_r75 else sorted(valid_rads)[0]
        sp0 = hero_clean[rad0]
        mu0 = sp0["u"] > 5.0
        u0 = sp0["u"][mu0]
        z0 = sp0["re"][mu0, col22] + 1j * sp0["im"][mu0, col22]
        z0_lp = lowpass_gw(u0, z0, fcut=0.025) if len(u0) >= 28 else z0
        ur, zr = align_ref_psi4(u0, z0_lp, ev_2sf, u_align=100.0)
        mr = (ur >= 5.0) & (ur <= u_ref_hi)
        ax.plot(ur[mr], 1e6 * zr[mr].real, color="k", ls="--", lw=1.1, label="2SF / 1SF RWZ")
        ax.legend(frameon=False, fontsize=6.3, ncol=2, loc="upper right", columnspacing=0.5, handlelength=1.2)
    else:
        ax.text(0.5, 0.5, r"Waveforms arrive at $r=50\,M$ for $u > 5\,M$", transform=ax.transAxes,
                ha="center", va="center", fontsize=7.5, color="0.45")
    ax.set_xlim(5.0, max(u_ref_hi, 60.0))
    ax.set_ylim(-2.8, 2.8)
    ax.set_title(r"Matched-Vac Waveform $10^6\,\mathrm{Re}[r\Psi_4^{22}]$")
    ax.set_xlabel(r"Retarded time $u\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$10^6\,\mathrm{Re}[r\Psi_4^{22}]\,[M^{-1}]$")

    # --- (1,1) Multi-Mode Amplitudes |rPsi4_lm| vs Exact 1SF ---
    ax = axes[1, 1]
    amps_1sf = ev_1sf  # exact RWZ predictions at R0=20, q=0.01:
    rad_m = 50.0 if (50.0 in hero_clean and len(hero_clean[50.0]["u"]) > 20) else sorted(hero_clean.keys())[0]
    sp_m = hero_clean.get(rad_m)
    if sp_m is not None and len(sp_m["u"]) > 8:
        um = sp_m["u"]
        for (l, m), col, ref_val, lbl in [
            ((2, 2), cz.PAL["red"],    1.4830e-6, r"$(2,2)$"),
            ((3, 3), cz.PAL["blue"],   5.5528e-7, r"$(3,3)$"),
            ((4, 4), cz.PAL["green"],  2.0536e-7, r"$(4,4)$"),
            ((2, 1), cz.PAL["orange"], 2.9673e-8, r"$(2,1)$"),
        ]:
            cm = lm_col(l, m)
            zm = sp_m["re"][:, cm] + 1j * sp_m["im"][:, cm]
            mu = um > 0.0
            if np.any(mu):
                um_u = um[mu]
                zm_u = zm[mu]
                zm_lp = lowpass_gw(um_u, zm_u, fcut=0.025) if len(um_u) >= 28 else zm_u
                ax.semilogy(um_u, np.maximum(np.abs(zm_lp), 1e-10), color=col, lw=1.25, label=lbl)
            ax.axhline(ref_val, color=col, ls="--", lw=0.9, alpha=0.7)
        ax.set_xlim(0.0, max(float(um[-1]), 50.0))
    ax.set_ylim(5e-9, 5e-5)
    cz.no_minor_labels(ax, "y")
    ax.set_title(rf"Multi-Mode Hierarchy vs RWZ ($r={rad_m:.0f}\,M$)")
    ax.set_xlabel(r"Retarded time $u\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$|r\Psi_4^{\ell m}|\,[M^{-1}]$")
    ax.legend(frameon=False, fontsize=6.4, ncol=2, loc="upper right", columnspacing=0.5, handlelength=1.2)

    # --- (1,2) Global ||H||_2(t) & Horizon Mass Drift ---
    ax = axes[1, 2]
    for nm, lbl, col, ls, lw in RUN_SPECS:
        r = runs.get(nm)
        if r and r["ready"] and r["z4c"] is not None:
            z4 = r["z4c"]
            ax.semilogy(z4[:, 0], np.maximum(z4[:, 3], 1e-11), color=col, ls=ls, lw=lw, label=lbl)
    ax.set_xlim(0.0, max(t_max, 50.0))
    ax.set_ylim(1e-6, 1.0)
    cz.no_minor_labels(ax, "y")
    ax.set_title(r"Global ADM Constraint $\|\mathcal{H}\|_2(t)$")
    ax.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Global $L_2$ norm $\|\mathcal{H}\|_2$")
    ax.legend(frameon=False, fontsize=6.0, ncol=1, loc="lower right", handlelength=1.2)

    n_orb = float((hero["phi"][-1] - hero["phi"][0]) / (2.0 * math.pi))
    fig.suptitle(
        rf"Live 4-GPU $100\!:\!1$ ($q=0.01$) EMRI From $R_0=20\,M$ — $t={float(hero['t'][-1]):.1f}\,M$ ({n_orb:.2f} orbits, $v_{{\rm speed}}={hero['mph']:.0f}\,M/\mathrm{{hr}}$)",
        fontsize=11.0, y=0.970,
    )
    fig.savefig(out_png, dpi=300)
    plt.close(fig)
    print(f"Wrote {out_png}")


def plot_junk_and_ecc(runs, vac_run, ref_model, out_png):
    cz.use_style()
    hero = runs.get("Q100_R20_M16_bssn")
    m8 = runs.get("Q100_R20_M8_bssn_fast")
    if hero is None or not hero["ready"]:
        hero = m8
    if hero is None or not hero["ready"]:
        return

    vac_sp = vac_run["spheres"] if (vac_run and vac_run["ready"]) else None
    hero_clean = subtract_vac_spheres(hero["spheres"], vac_sp, hero["radii"])
    col22 = lm_col(2, 2)

    fig, axes = plt.subplots(2, 2, figsize=(11.8, 7.6))
    fig.subplots_adjust(left=0.072, right=0.975, bottom=0.080, top=0.900, wspace=0.28, hspace=0.36)

    # --- (0,0) Raw vs Topology-Matched Vac-Sub |rPsi4_22| (Junk Cleanliness) ---
    ax = axes[0, 0]
    rad_j = 50.0 if 50.0 in hero["spheres"] else sorted(hero["spheres"].keys())[0]
    if rad_j in hero["spheres"] and rad_j in hero_clean:
        raw_sp = hero["spheres"][rad_j]
        cln_sp = hero_clean[rad_j]
        z_raw = raw_sp["re"][:, col22] + 1j * raw_sp["im"][:, col22]
        z_cln = cln_sp["re"][:, col22] + 1j * cln_sp["im"][:, col22]
        ax.semilogy(raw_sp["u"], np.maximum(np.abs(z_raw), 1e-11), color="0.55", lw=1.0, ls=":", label=rf"Raw NR ($r={rad_j:.0f}\,M$)")
        ax.semilogy(cln_sp["u"], np.maximum(np.abs(z_cln), 1e-11), color=cz.PAL["red"], lw=0.80, alpha=0.35, label="Matched-Vac (raw)")
        m_lp = cln_sp["u"] >= 15.0
        if np.sum(m_lp) >= 28:
            z_cln_lp = lowpass_gw(cln_sp["u"][m_lp], z_cln[m_lp], fcut=0.025)
            ax.semilogy(cln_sp["u"][m_lp], np.maximum(np.abs(z_cln_lp), 1e-11), color=cz.PAL["red"], lw=1.60, label="Matched-Vac LP")
        if vac_sp and rad_j in vac_sp:
            vsp = vac_sp[rad_j]
            z_vac = vsp["re"][:, col22] + 1j * vsp["im"][:, col22]
            ax.semilogy(vsp["u"], np.maximum(np.abs(z_vac), 1e-11), color=cz.PAL["blue"], lw=1.05, ls="--", label="Ghost vac twin")
    ax.axhline(1.4830e-6, color="k", ls="--", lw=1.0, label="Exact 1SF RWZ")
    ax.set_xlim(-60.0, max(float(hero["t"][-1]) - 30.0, 60.0))
    ax.set_ylim(1e-10, 5e-4)
    cz.no_minor_labels(ax, "y")
    ax.set_title("Junk-Wave Suppression via Matched-AMR Vac Twin")
    ax.set_xlabel(r"Retarded time $u\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$|r\Psi_4^{22}|\,[M^{-1}]$")
    ax.legend(frameon=False, fontsize=6.6, ncol=2, loc="upper right", columnspacing=0.5, handlelength=1.2)

    # --- (0,1) Constraint Junk Decay (||H||_2 & ||M||_2) ---
    ax = axes[0, 1]
    t_mx = max(float(r["t"][-1]) for r in runs.values() if r and r["ready"])
    for nm, lbl, col, ls, lw in RUN_SPECS:
        r = runs.get(nm)
        if r and r["ready"] and r["z4c"] is not None:
            z4 = r["z4c"]
            ax.semilogy(z4[:, 0], np.maximum(z4[:, 3], 1e-11), color=col, ls=ls, lw=lw, label=rf"$\|\mathcal{{H}}\|_2$ {lbl}")
    if hero["z4c"] is not None:
        z4 = hero["z4c"]
        ax.semilogy(z4[:, 0], np.maximum(z4[:, 4], 1e-11), color=cz.PAL["orange"], ls=":", lw=1.2, label=r"$\|\mathcal{M}\|_2$ Hero")
    ax.set_xlim(0.0, min(t_mx, 600.0) if t_mx > 100.0 else max(t_mx, 40.0))
    ax.set_ylim(1e-6, 1.0)
    cz.no_minor_labels(ax, "y")
    ax.set_title(r"Initial-Data & SSL Gauge-Wave Cleanliness")
    ax.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"Constraint $L_2$ norm")
    ax.legend(frameon=False, fontsize=6.2, ncol=1, loc="lower right", handlelength=1.2)

    # Pick longest non-vacuum run for eccentricity diagnostics
    scout = hero
    if m8 and m8["ready"] and float(m8["t"][-1]) > float(hero["t"][-1]):
        scout = m8
    t_s = scout["t"]; Rg_s = scout["Rg"]; om_s = scout["om"]
    dr_ref = ref_model.initial_dr_dt(20.0, 0.01, model="2SF")
    ecc = spec_eccentricity_control(t_s, Rg_s, om_s, 20.0, dr_ref, t_junk=60.0)

    # --- (1,0) SpEC Epicyclic R_geom(t) Eccentricity Diagnostic ---
    ax = axes[1, 0]
    st = max(1, len(t_s) // 1500)
    ax.plot(t_s[::st], Rg_s[::st], color=cz.PAL["red"], lw=1.5, label=rf"{scout['name']} $R_{{\rm geom}}$")
    if hero is not scout:
        st_h = max(1, len(hero["t"]) // 1500)
        ax.plot(hero["t"][::st_h], hero["Rg"][::st_h], color=cz.PAL["blue"], lw=1.35, ls="--", label=r"M/16 Hero $R_{\rm geom}$")
    ax.axhline(20.0, color="k", ls=":", lw=0.9, alpha=0.65)
    ax.set_xlim(0.0, max(float(t_s[-1]), 50.0))
    ax.set_title(rf"SpEC $R(t)$ Epicyclic Fit ($e_R={ecc['e_nr']:.2e}$)" if not math.isnan(ecc["e_nr"]) else r"Radial Separation $R_{\rm geom}(t)$")
    ax.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$R_{\rm geom}\,[M]$")
    ax.legend(frameon=False, fontsize=6.6, loc="upper left", handlelength=1.2)
    ax.text(0.97, 0.06,
            rf"$R_{{\rm base}}={ecc['R_base']:.4f}\,M$" + "\n"
            + rf"$\omega_{{\rm sc,rec}}={1.0 + ecc['d_om_frac']:.6f}$, $\Delta v_r={ecc['vr_add_spec']:+.2e}$",
            transform=ax.transAxes, ha="right", fontsize=6.8)

    # --- (1,1) Orbital Frequency & dOmega/dt Eccentricity Diagnostic ---
    ax = axes[1, 1]
    for nm, lbl, col, ls, lw in RUN_SPECS[:3]:
        r = runs.get(nm)
        if r and r["ready"]:
            mt = r["t"] >= 20.0
            if np.any(mt):
                ax.plot(r["t"][mt], 1e3 * r["om"][mt], color=col, ls=ls, lw=lw, label=lbl)
    om_c = (20.0 ** (-1.5)) * math.sqrt(1.01)
    ax.axhline(1e3 * om_c, color="k", ls="--", lw=1.0, label=rf"$\Omega_{{\rm circ}}={1e3*om_c:.4f}\times 10^{{-3}}$")
    ax.set_xlim(20.0, max(float(t_s[-1]), 60.0))
    ax.set_title(rf"SpEC $\Omega(t)$ Tracking ($e_{{d\Omega}}={ecc['e_spec_dOm']:.2e}$)" if not math.isnan(ecc["e_spec_dOm"]) else r"Orbital Frequency $10^3\,\Omega(t)$")
    ax.set_xlabel(r"Time $t\,[M]$", labelpad=-1)
    ax.set_ylabel(r"$10^3\,\Omega(t)\,[M^{-1}]$")
    ax.legend(frameon=False, fontsize=6.4, ncol=2, loc="upper right", columnspacing=0.45, handlelength=1.2)

    fig.suptitle(r"Iteration 8 ($R_0=20\,M$, $q=0.01$) — Junk-Wave Cleanliness & SpEC Eccentricity Control",
                 fontsize=11.0, y=0.970)
    fig.savefig(out_png, dpi=300)
    plt.close(fig)
    print(f"Wrote {out_png}")
    return scout["name"], ecc


def build_live_gif(hero, vac_run, ev_2sf, out_gif, out_latest, fps=6, overwrite=False):
    if hero is None or not hero["ready"]:
        return 0, 0
    name = hero["name"]
    d = os.path.join(BASE, name)
    a_files = sorted(glob.glob(os.path.join(d, "bin", f"{name}.alpha_xy.*.bin")))
    h_files = sorted(glob.glob(os.path.join(d, "bin", f"{name}.conH_xy.*.bin")))
    if not a_files:
        return 0, 0
    h_map = {}
    for hp in h_files:
        m = re.search(r"\.(\d{5})\.bin$", hp)
        if m:
            h_map[m.group(1)] = hp

    frame_dir = os.path.join(d, "movie_frames_live")
    os.makedirs(frame_dir, exist_ok=True)
    vac_sp = vac_run["spheres"] if (vac_run and vac_run["ready"]) else None
    clean = subtract_vac_spheres(hero["spheres"], vac_sp, hero["radii"])
    rad_w = 50.0 if (50.0 in clean and len(clean[50.0]["u"]) > 5) else (sorted(clean.keys())[0] if clean else None)
    col22 = lm_col(2, 2)

    u_wf = np.array([]); z_wf = np.array([]); z_wf_lp = np.array([])
    rstar = 55.0; u_ref = np.array([]); z_ref = np.array([])
    if rad_w is not None:
        sp = clean[rad_w]
        u_wf = sp["u"]
        z_wf = sp["re"][:, col22] + 1j * sp["im"][:, col22]
        rstar = sp["r_star"]
        mw_all = u_wf >= 10.0
        if np.sum(mw_all) >= 28:
            z_lp_sub = lowpass_gw(u_wf[mw_all], z_wf[mw_all], fcut=0.025)
            z_wf_lp = z_wf.copy()
            z_wf_lp[mw_all] = z_lp_sub
            u_ref, z_ref = align_ref_psi4(u_wf[mw_all], z_lp_sub, ev_2sf, u_align=100.0)
        else:
            z_wf_lp = z_wf.copy()
            if len(u_wf) > 12:
                u_ref, z_ref = align_ref_psi4(u_wf, z_wf, ev_2sf, u_align=100.0)

    t_tr = hero["t"]; xr = hero["xr"]; xbh = hero["xbh"]; Rg = hero["Rg"]; phi = hero["phi"]
    hs = hero["hs"]
    lim = 24.0
    cz.use_style()
    rendered = 0
    for ap in a_files:
        m = re.search(r"\.(\d{5})\.bin$", ap)
        if not m:
            continue
        tag = m.group(1)
        out_png = os.path.join(frame_dir, f"frame_{tag}.png")
        if os.path.isfile(out_png) and not overwrite:
            continue
        try:
            t_s, vlist_a, mbs_a = read_athenak_bin(ap)
        except (EOFError, OSError, ValueError):
            continue
        mbs_h = None
        if tag in h_map:
            try:
                _, _, mbs_h = read_athenak_bin(h_map[tag])
            except (EOFError, OSError, ValueError):
                mbs_h = None

        k_cur = max(0, min(int(np.searchsorted(t_tr, t_s, side="right")) - 1, len(t_tr) - 1))
        sh = (float(xbh[k_cur, 0]), float(xbh[k_cur, 1]))
        rah = float(np.interp(t_s, hs[:, 1], hs[:, 10])) if (hs is not None and len(hs) > 0) else 0.93
        n_orb = float((phi[k_cur] - phi[0]) / (2.0 * math.pi))

        va = vlist_a.index("z4c_alpha") if "z4c_alpha" in vlist_a else 0
        gx, gy, img_a = rasterize_xy_slice(mbs_a, va, (-lim, lim), (-lim, lim), ngrid=260, shift=sh)

        fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4))
        fig.subplots_adjust(left=0.052, right=0.985, bottom=0.13, top=0.83, wspace=0.28)

        # Panel 1: 2D Lapse alpha(x,y)
        ax = axes[0]
        im0 = ax.pcolormesh(gx, gy, img_a, cmap="viridis", vmin=0.35, vmax=1.0, shading="auto", rasterized=True)
        draw_amr_blocks(ax, mbs_a, (-lim, lim), (-lim, lim), shift=sh, max_bw=4.1)
        st = max(1, (k_cur + 1) // 1000)
        ax.plot(xr[:k_cur+1:st, 0], xr[:k_cur+1:st, 1], color="white", lw=0.95, alpha=0.75)
        ax.plot(xr[k_cur, 0], xr[k_cur, 1], "o", color=cz.PAL["red"], mec="white", mew=0.8, ms=5.5, zorder=6)
        ax.add_patch(Circle((0, 0), rah, fc="black", ec="white", lw=0.8, zorder=6))
        ax.set_aspect("equal"); ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.set_title(rf"Lapse $\alpha(x,y)$ ($N_{{\rm orb}}={n_orb:.2f}$)")
        ax.set_xlabel(r"$x-x_{\rm BH}\,[M]$", labelpad=-1)
        ax.set_ylabel(r"$y-y_{\rm BH}\,[M]$")
        cz.side_colorbar(fig, ax, im0, r"$\alpha$", size="4.5%", pad=0.04)

        # Panel 2: 2D |con_H(x,y)|
        ax = axes[1]
        if mbs_h is not None:
            gx_h, gy_h, img_h = rasterize_xy_slice(mbs_h, 0, (-lim, lim), (-lim, lim), ngrid=260, shift=sh)
            im1 = ax.pcolormesh(gx_h, gy_h, np.maximum(np.abs(img_h), 1e-10),
                                cmap=cz.CMAP["dens"], norm=LogNorm(1e-9, 1e-3), shading="auto", rasterized=True)
            draw_amr_blocks(ax, mbs_h, (-lim, lim), (-lim, lim), shift=sh, max_bw=4.1)
            cz.side_colorbar(fig, ax, im1, r"$|\mathcal{H}|$", size="4.5%", pad=0.04)
        ax.plot(xr[k_cur, 0], xr[k_cur, 1], "o", color="cyan", mec="black", mew=0.7, ms=5.5, zorder=6)
        ax.add_patch(Circle((0, 0), rah, fc="black", ec="white", lw=0.8, zorder=6))
        ax.set_aspect("equal"); ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.set_title(rf"Constraint $|\mathcal{{H}}(x,y)|$ ($R={Rg[k_cur]:.3f}\,M$)")
        ax.set_xlabel(r"$x-x_{\rm BH}\,[M]$", labelpad=-1)

        # Panel 3: Growing Waveform vs 2SF/1SF
        ax = axes[2]
        u_cur = t_s - rstar
        u_hi = max(float(u_wf[-1]) if len(u_wf) else 80.0, 120.0)
        if len(u_ref):
            mr = (u_ref >= 10.0) & (u_ref <= u_hi)
            ax.plot(u_ref[mr], 1e6 * z_ref[mr].real, color="k", ls="--", lw=1.05, alpha=0.75, label="2SF/1SF RWZ")
        if len(u_wf) and u_cur > 10.0:
            mw = (u_wf >= 10.0) & (u_wf <= u_cur)
            if np.any(mw):
                ax.plot(u_wf[mw], 1e6 * z_wf[mw].real, color="0.65", lw=0.60, alpha=0.20)
                ax.plot(u_wf[mw], 1e6 * z_wf_lp[mw].real, color=cz.PAL["red"], lw=1.45, label=rf"NR LP ($r={rad_w:.0f}\,M$)")
            ax.axvline(u_cur, color=cz.PAL["blue"], ls=":", lw=1.0)
        ax.set_xlim(10.0, u_hi); ax.set_ylim(-2.6, 2.6)
        ax.set_title(rf"Matched-Vac $10^6\,\mathrm{{Re}}[r\Psi_4^{{22}}]$ ($u={max(u_cur, 0.0):.0f}\,M$)")
        ax.set_xlabel(r"Retarded time $u\,[M]$", labelpad=-1)
        ax.set_ylabel(r"$10^6\,\mathrm{Re}[r\Psi_4^{22}]$")
        ax.legend(frameon=False, fontsize=7.0, loc="upper right", handlelength=1.2)

        fig.suptitle(rf"{name} ($R_0=20\,M$, $q=0.01$) — $t = {t_s:.1f}\,M$", fontsize=11.0, y=0.955)
        fig.savefig(out_png, dpi=140)
        plt.close(fig)
        rendered += 1

    frames = sorted(glob.glob(os.path.join(frame_dir, "frame_*.png")))
    if frames:
        imgs = [Image.open(p).convert("RGB") for p in frames]
        dur_ms = int(round(1000.0 / max(fps, 1)))
        imgs[0].save(out_gif, save_all=True, append_images=imgs[1:], duration=dur_ms, loop=0)
        shutil.copy2(frames[-1], out_latest)
        print(f"Wrote GIF ({len(frames)} frames, {rendered} new): {out_gif}")
    return len(frames), rendered


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--overwrite-frames", action="store_true")
    ap.add_argument("--gif-run", default="Q100_R20_M16_bssn")
    args = ap.parse_args()

    runs = {}
    print("=== LIVE 4-GPU R0 = 20 M, q = 0.01 SUITE TRACKER ===")
    for nm, lbl, _, _, _ in RUN_SPECS:
        r = load_run_live(nm)
        runs[nm] = r
        if r is None or not r["ready"]:
            id_h = r["id_h"] if r else math.nan
            nmb = r["nmb"] if r else None
            print(f"  {nm:26s}: initializing (id_H={id_h:.2e}, nmb={nmb})")
            continue
        t_end = float(r["t"][-1])
        t_z = float(r["z4c"][-1, 0]) if (r["z4c"] is not None and len(r["z4c"])) else t_end
        n_orb = float((r["phi"][-1] - r["phi"][0]) / (2.0 * math.pi))
        rg_e = float(r["Rg"][-1]); rom_e = float(r["R_om"][-1])
        xbh_e = float(np.linalg.norm(r["xbh"][-1]))
        dlz = float(r["Lz"][-1] - r["Lz"][0])
        h_l2 = float(r["z4c"][-1, 3]) if (r["z4c"] is not None and len(r["z4c"])) else math.nan
        mah = float(r["hs"][-1, 2]) if (r["hs"] is not None and len(r["hs"])) else math.nan
        hrms = float(r["hs"][-1, 8]) if (r["hs"] is not None and len(r["hs"])) else math.nan
        esum = float(r["nrp"][-1, 8]) if (r["nrp"] is not None and len(r["nrp"]) and r["nrp"].shape[1] > 8) else 0.0
        print(
            f"  {nm:26s}: t={t_end:6.1f}M ({n_orb:.3f} orb) Rg={rg_e:.4f} R_Om={rom_e:.4f} |xBH|={xbh_e:.4f} "
            f"dLz={dlz:+.3e} H_L2={h_l2:.2e} M_AH={mah:.6f} H_rms={hrms:.2e} "
            f"id_H={r['id_h']:.2e} nmb={r['nmb']} speed={r['mph']:.0f}M/hr"
        )

    vac_run = runs.get("Q100_R20_M16_bssn_q0vac")
    ref = EMRIReferenceModel()
    t_mx = max([float(r["t"][-1]) for r in runs.values() if r and r["ready"]] + [60.0]) + 40.0
    ev_1sf = ref.evolve_inspiral("1SF", R0=20.0, q=0.01, t_max=t_mx, dt=0.5)
    ev_2sf = ref.evolve_inspiral("2SF", R0=20.0, q=0.01, t_max=t_mx, dt=0.5)
    ev_pn = ref.evolve_inspiral("3.5PN", R0=20.0, q=0.01, t_max=t_mx, dt=0.5)

    out_track = os.path.join(FIG_DIR, "fig_R20_q1e2_live_tracking.png")
    out_je = os.path.join(FIG_DIR, "fig_R20_q1e2_junk_and_ecc.png")
    out_gif = os.path.join(FIG_DIR, "anim_R20_q1e2_live.gif")
    out_latest = os.path.join(FIG_DIR, "anim_R20_q1e2_latest.png")

    plot_live_tracking(runs, vac_run, (ev_1sf, ev_2sf, ev_pn), out_track)
    je_res = plot_junk_and_ecc(runs, vac_run, ref, out_je)
    if je_res is not None:
        sc_nm, ecc = je_res
        print(
            f"  [SpEC Ecc Fit ({sc_nm})]: e_R={ecc['e_nr']:.3e}, e_dOm={ecc['e_spec_dOm']:.3e}, "
            f"omega_scale_rec={1.0 + ecc['d_om_frac']:.6f}, vr_add_rec={ecc['vr_add_spec']:+.3e}"
        )

    if not args.no_gif:
        gif_hero = runs.get(args.gif_run)
        if gif_hero is None or not gif_hero["ready"]:
            gif_hero = runs.get("Q100_R20_M16_bssn") or runs.get("Q100_R20_M8_bssn_fast")
        build_live_gif(gif_hero, vac_run, ev_2sf, out_gif, out_latest, overwrite=args.overwrite_frames)


if __name__ == "__main__":
    main()
