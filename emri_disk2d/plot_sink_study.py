#!/usr/bin/env python3
"""Diagnostic plots for the 12-run Q=1e3, 1e4 sink convergence study (r_orb = 10 M).

Produces three publication-style figures (cz-figure-style):
  1. sink_study_torques.png:
       2x2 (Q=1e3 left, Q=1e4 right):
       - Top: Mdot_2 / Mdot_0
       - Bottom: Gravitational torque (T_grav_cut/Gamma_0 solid, T_newt_cut/Gamma_0 dashed)
                 + Newtonian excess accretion torque (T_acc_exc_newt/Gamma_0 dotted)
                 + Wave 1 10 M no-sink baseline overlay (thin grey)
  2. sink_study_radprof.png:
       2x2 (Q=1e3 left, Q=1e4 right):
       - Top: Time-averaged radial angular momentum fluxes (Jdot_adv, Jdot_visc,
              -Jdot_grav_cum, -Jdot_sink_cum, and conserved sum Jdot_net) / Jdot_0
       - Bottom: Mdot(r) / Mdot_0 across all active cases
  3. sink_study_waves_2d.png:
       Global 2D spiral density waves Sigma(x, y) + zoomed circumsecondary/minidisk
       snapshots around BH2 with Hill (r_H) and sink (r_s) circles.
"""

import argparse
import json
import math
import shutil
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import Circle
import numpy as np

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d")
STUDY_DIR = RUN_ROOT / "agndisk_sks_lr200"
WAVE1_DIR = RUN_ROOT / "prod1000_wave1_nu01"
DEFAULT_ART_DIR = Path(
    "/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/cf459606-9fb0-4c15-b1a7-c89dcc1bacfc"
)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
import bin_convert  # noqa: E402
import czstyle as cz  # noqa: E402

H_OVER_R = 0.07
R_CUT = 2.5

CASE_STYLE = {
    # SKS-2017 AGN-disk low-res 200-orbit 8-GPU campaign (M/16, 64^2, r_s = 0.25 r_H, gamma_s = 1.0)
    "S01_Q200_a010_r10_M16":  dict(color=cz.PAL["blue"],   label=r"$r_{\rm orb}=10M,\,\alpha=0.10$"),
    "S02_Q200_a003_r10_M16":  dict(color=cz.PAL["red"],    label=r"$r_{\rm orb}=10M,\,\alpha=0.03$"),
    "S05_Q200_a010_r20_M16":  dict(color=cz.PAL["green"],  label=r"$r_{\rm orb}=20M,\,\alpha=0.10$"),
    "S06_Q200_a003_r20_M16":  dict(color=cz.PAL["orange"], label=r"$r_{\rm orb}=20M,\,\alpha=0.03$"),
    "S03_Q1000_a010_r10_M16": dict(color=cz.PAL["blue"],   label=r"$r_{\rm orb}=10M,\,\alpha=0.10$"),
    "S04_Q1000_a003_r10_M16": dict(color=cz.PAL["red"],    label=r"$r_{\rm orb}=10M,\,\alpha=0.03$"),
    "S07_Q1000_a010_r20_M16": dict(color=cz.PAL["green"],  label=r"$r_{\rm orb}=20M,\,\alpha=0.10$"),
    "S08_Q1000_a003_r20_M16": dict(color=cz.PAL["orange"], label=r"$r_{\rm orb}=20M,\,\alpha=0.03$"),
    # High-res M/32 64^2 1000-orbit campaign (r_s = 0.25 r_H)
    "HR01_Q1000_r025_g01_M32": dict(color=cz.PAL["orange"], label=r"$0.25r_{\rm H}$, $\gamma=0.1$"),
    "HR02_Q1000_r025_g05_M32": dict(color=cz.PAL["blue"],   label=r"$0.25r_{\rm H}$, $\gamma=0.5$"),
    "HR03_Q1000_r025_g1_M32":  dict(color=cz.PAL["green"],  label=r"$0.25r_{\rm H}$, $\gamma=1$"),
    "HR04_Q1000_r025_g5_M32":  dict(color=cz.PAL["red"],    label=r"$0.25r_{\rm H}$, $\gamma=5$"),
    "HR05_Q1e4_r025_g01_M32":  dict(color=cz.PAL["orange"], label=r"$0.25r_{\rm H}$, $\gamma=0.1$"),
    "HR06_Q1e4_r025_g05_M32":  dict(color=cz.PAL["blue"],   label=r"$0.25r_{\rm H}$, $\gamma=0.5$"),
    "HR07_Q1e4_r025_g1_M32":   dict(color=cz.PAL["green"],  label=r"$0.25r_{\rm H}$, $\gamma=1$"),
    "HR08_Q1e4_r025_g5_M32":   dict(color=cz.PAL["red"],    label=r"$0.25r_{\rm H}$, $\gamma=5$"),
    # Archival M/16 pilot study (sink_study_Q1e3_Q1e4_r10)
    "SK01_Q1000_r05_g05_M16":  dict(color=cz.PAL["orange"], label=r"$0.5r_{\rm H}$, $\gamma=0.5$"),
    "SK02_Q1000_r05_g5_M16":   dict(color=cz.PAL["blue"],   label=r"$0.5r_{\rm H}$, $\gamma=5$"),
    "SK03_Q1000_r05_g20_M16":  dict(color=cz.PAL["green"],  label=r"$0.5r_{\rm H}$, $\gamma=20$"),
    "SK05_Q1000_r025_g5_M16":  dict(color=cz.PAL["red"],    label=r"$0.25r_{\rm H}$, $\gamma=5$"),
    "SK06_Q1000_r025_g20_M32": dict(color=cz.PAL["yellow"], label=r"$0.25r_{\rm H}$, $\gamma=20$ ($M/32$)"),
    "SK09_Q1000_nosink_M16":   dict(color="#222222",        label=r"no sink ($M/16$)"),
    "SK04_Q1e4_r05_g5_M16":    dict(color=cz.PAL["blue"],   label=r"$0.5r_{\rm H}$, $\gamma=5$ ($M/16$)"),
    "SK07_Q1e4_r05_g05_M16":   dict(color=cz.PAL["orange"], label=r"$0.5r_{\rm H}$, $\gamma=0.5$ ($M/16$)"),
    "SK08_Q1e4_r05_g20_M16":   dict(color=cz.PAL["green"],  label=r"$0.5r_{\rm H}$, $\gamma=20$ ($M/16$)"),
    "SK11_Q1e4_r05_g5_M32":    dict(color=cz.PAL["red"],    label=r"$0.5r_{\rm H}$, $\gamma=5$ ($M/32$)"),
    "SK12_Q1e4_r025_g5_M32":   dict(color=cz.PAL["yellow"], label=r"$0.25r_{\rm H}$, $\gamma=5$ ($M/32$)"),
    "SK10_Q1e4_nosink_M16":    dict(color="#222222",        label=r"no sink ($M/16$)"),
}


def gamma0_ttw(q: float, r_orb: float = 10.0) -> float:
    return ((q / H_OVER_R) ** 2) * r_orb


def read_table_safe(path: Path, ncols: int) -> np.ndarray | None:
    if not path.exists():
        return None
    rows = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < ncols:
                continue
            try:
                vals = [float(x) for x in parts[:ncols]]
            except ValueError:
                continue
            if all(math.isfinite(v) for v in vals):
                rows.append(vals)
    if not rows:
        return None
    arr = np.asarray(rows, dtype=np.float64)
    order = np.argsort(arr[:, 0], kind="mergesort")
    arr = arr[order]
    keep = np.ones(len(arr), dtype=bool)
    keep[:-1] = np.diff(arr[:, 0]) > 0.0
    return arr[keep]


def parse_radprof_blocks(path: Path) -> list[tuple[float, np.ndarray]]:
    if not path.exists():
        return []
    by_key: dict[float, tuple[float, np.ndarray]] = {}
    cur_orb = None
    cur_rows = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("# time="):
                if cur_rows and cur_orb is not None:
                    by_key[round(cur_orb, 3)] = (cur_orb, np.asarray(cur_rows, dtype=np.float64))
                cur_rows = []
                cur_orb = None
                for tok in s.split():
                    if tok.startswith("orb="):
                        try:
                            cur_orb = float(tok.split("=", 1)[1])
                        except ValueError:
                            cur_orb = None
                continue
            if s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < 16:
                continue
            try:
                vals = [float(x) for x in parts[:17]]
                if len(vals) == 16:
                    vals.append(0.0)
            except ValueError:
                continue
            if all(math.isfinite(v) for v in vals):
                cur_rows.append(vals)
    if cur_rows and cur_orb is not None:
        by_key[round(cur_orb, 3)] = (cur_orb, np.asarray(cur_rows, dtype=np.float64))
    return [by_key[k] for k in sorted(by_key)]


def load_latest_bin(case_dir: Path) -> tuple[dict | None, Path | None]:
    bin_dir = case_dir / "bin"
    if not bin_dir.exists():
        return None, None
    files = sorted(bin_dir.glob("emri_disk.mhd_w.*.bin"))
    for p in reversed(files):
        try:
            if p.stat().st_size < 1024:
                continue
            data = bin_convert.read_binary(str(p))
            if "mb_data" in data and "dens" in data["mb_data"] and data.get("n_mbs", 0) > 0:
                return data, p
        except Exception:
            continue
    return None, None


def bh2_pos(uarr: np.ndarray | None, t_snap: float, q: float, r_orb: float) -> tuple[float, float]:
    if uarr is not None and len(uarr) >= 2:
        t_hst = uarr[:, 0]
        if t_hst[0] <= t_snap <= t_hst[-1]:
            x2 = float(np.interp(t_snap, t_hst, uarr[:, 19]))
            y2 = float(np.interp(t_snap, t_hst, uarr[:, 20]))
            return x2, y2
    r2 = r_orb / (1.0 + q)
    phi = (r_orb ** (-1.5)) * t_snap
    return r2 * math.cos(phi), r2 * math.sin(phi)


def q_tex_label(q_val: float) -> str:
    qi = int(round(q_val))
    if qi == 1000:
        return "10^3"
    if qi == 10000:
        return "10^4"
    return str(qi)


def plot_wave_global_panel(
    ax: plt.Axes,
    case: dict,
    uarr: np.ndarray | None,
    snap: dict,
    cmap,
    norm: LogNorm,
    show_x: bool,
    show_y: bool,
):
    r_orb = float(case["r_orb"])
    q = float(case["q"])
    q_tex = q_tex_label(case["Q"])
    t_orb = float(case["t_orb"])
    r_hill = float(case["r_hill"])
    half = max(22.0, 2.2 * r_orb)

    ax.set_aspect("equal")
    ax.set_xlim(-half, half)
    ax.set_ylim(-half, half)
    ax.set_facecolor("#12081b")

    t_snap = float(snap["time"])
    orb_snap = t_snap / t_orb
    geom = snap["mb_geometry"]
    dens = snap["mb_data"]["dens"]
    for mb in range(int(snap["n_mbs"])):
        x0, x1, y0, y1, _, _ = geom[mb]
        if x1 < -half or x0 > half or y1 < -half or y0 > half:
            continue
        vals = np.maximum(dens[mb][0, :, :], 1e-12)
        ny_blk, nx_blk = vals.shape
        xe = np.linspace(x0, x1, nx_blk + 1, dtype=np.float64)
        ye = np.linspace(y0, y1, ny_blk + 1, dtype=np.float64)
        ax.pcolormesh(xe, ye, vals, cmap=cmap, norm=norm, shading="auto", rasterized=True)

    x2, y2 = bh2_pos(uarr, t_snap, q, r_orb)
    ax.add_patch(Circle((0.0, 0.0), r_orb, fill=False, ec="w", ls="--", lw=0.75, alpha=0.6))
    ax.add_patch(Circle((0.0, 0.0), R_CUT, fill=False, ec="w", ls=":", lw=0.75, alpha=0.7))
    ax.add_patch(Circle((x2, y2), r_hill, fill=False, ec="w", ls="-", lw=0.95, alpha=0.95))
    ax.plot(x2, y2, marker="+", color="w", ms=4.5, mew=0.85)

    t_lim_tick = 15.0 if half <= 25.0 else 30.0
    ticks = [-t_lim_tick, 0.0, t_lim_tick]
    fmt = mpl.ticker.FuncFormatter(lambda v, _: "0" if abs(v) < 1e-9 else f"{v:g}")
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    if show_x:
        ax.set_xlabel(r"$x\,[M]$", labelpad=1)
    if show_y:
        ax.set_ylabel(r"$y\,[M]$", labelpad=1)
    else:
        ax.yaxis.set_major_formatter(mpl.ticker.NullFormatter())

    st_lbl = CASE_STYLE.get(case["name"], dict(label=case["name"]))["label"]
    ax.set_title(
        rf"$Q={q_tex}$: {st_lbl}" + "\n" + rf"($t={orb_snap:.0f}\,T_{{\rm orb}}$)",
        fontsize=8.6, pad=4,
    )


def plot_wave_zoom_panel(
    ax: plt.Axes,
    case: dict,
    uarr: np.ndarray | None,
    snap: dict,
    cmap,
    norm: LogNorm,
    show_x: bool,
    show_y: bool,
):
    r_orb = float(case["r_orb"])
    q = float(case["q"])
    r_hill = float(case["r_hill"])
    half_h = 2.8
    half_m = half_h * r_hill

    t_snap = float(snap["time"])
    x2, y2 = bh2_pos(uarr, t_snap, q, r_orb)

    ax.set_aspect("equal")
    ax.set_xlim(-half_h, half_h)
    ax.set_ylim(-half_h, half_h)
    ax.set_facecolor("#12081b")

    geom = snap["mb_geometry"]
    dens = snap["mb_data"]["dens"]
    for mb in range(int(snap["n_mbs"])):
        x0, x1, y0, y1, _, _ = geom[mb]
        if x1 < x2 - half_m or x0 > x2 + half_m or y1 < y2 - half_m or y0 > y2 + half_m:
            continue
        vals = np.maximum(dens[mb][0, :, :], 1e-12)
        ny_blk, nx_blk = vals.shape
        xe = (np.linspace(x0, x1, nx_blk + 1, dtype=np.float64) - x2) / r_hill
        ye = (np.linspace(y0, y1, ny_blk + 1, dtype=np.float64) - y2) / r_hill
        ax.pcolormesh(xe, ye, vals, cmap=cmap, norm=norm, shading="auto", rasterized=True)

    ax.add_patch(Circle((0.0, 0.0), 1.0, fill=False, ec="w", ls="-", lw=1.0, alpha=0.95))
    if case.get("sink_2_enable"):
        rs_h = float(case["rs_over_rhill"])
        if rs_h > 0.0:
            ax.add_patch(Circle((0.0, 0.0), rs_h, fill=False, ec="#00e5ff", ls="--", lw=1.0, alpha=0.95))
    ax.plot(0.0, 0.0, marker="+", color="w", ms=5.0, mew=0.9)

    ticks = [-2.0, 0.0, 2.0]
    fmt = mpl.ticker.FuncFormatter(lambda v, _: "0" if abs(v) < 1e-9 else f"{v:g}")
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    if show_x:
        ax.set_xlabel(r"$(x - x_2) / r_{\rm H}$", labelpad=1)
    if show_y:
        ax.set_ylabel(r"$(y - y_2) / r_{\rm H}$", labelpad=1)
    else:
        ax.yaxis.set_major_formatter(mpl.ticker.NullFormatter())


def smooth_orbits(t_orbs: np.ndarray, y: np.ndarray, win_orbs: float = 3.0) -> np.ndarray:
    if len(t_orbs) < 3 or win_orbs <= 0.0:
        return y.copy()
    dt_med = float(np.median(np.diff(t_orbs)))
    if not np.isfinite(dt_med) or dt_med <= 0.0:
        return y.copy()
    w = int(round(win_orbs / dt_med))
    if w < 3:
        return y.copy()
    if w % 2 == 0:
        w += 1
    w = min(w, len(y) if len(y) % 2 == 1 else max(1, len(y) - 1))
    if w < 3:
        return y.copy()
    half = w // 2
    n = len(y)
    cs = np.concatenate(([0.0], np.cumsum(y, dtype=np.float64)))
    idx = np.arange(n)
    lo = np.maximum(0, idx - half)
    hi = np.minimum(n, idx + half + 1)
    return (cs[hi] - cs[lo]) / (hi - lo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study-dir", type=Path, default=STUDY_DIR)
    ap.add_argument("--artifact-dir", type=Path, default=DEFAULT_ART_DIR)
    ap.add_argument("--no-copy", action="store_true")
    args = ap.parse_args()

    manifest = json.loads((args.study_dir / "manifest.json").read_text())
    cases = manifest["cases"]
    norbits_target = float(manifest.get("norbits", 200.0))
    mb_nx_meta = int(manifest.get("mb_nx", 64))
    rs_meta = manifest.get("rs_over_rhill", None)
    q_values = sorted({int(round(float(c["Q"]))) for c in cases})
    if len(q_values) > 2:
        q_values = q_values[:2]
    is_sks_study = (manifest.get("visc_scheme") == "sks2017_trace_free_is")

    sink_data: dict[str, np.ndarray | None] = {}
    user_data: dict[str, np.ndarray | None] = {}
    rad_data: dict[str, list[tuple[float, np.ndarray]]] = {}
    metrics = {}

    for c in cases:
        cdir = Path(c["dir"])
        cname = c["name"]
        r_orb_c = float(c.get("r_orb", manifest.get("r_orb", 10.0)))
        t_orb_c = float(c.get("t_orb", manifest.get("t_orb", 2.0 * math.pi * (r_orb_c ** 1.5))))
        sarr = read_table_safe(cdir / "emri_disk.sink_diag.hst", 22)
        if sarr is None:
            sarr = read_table_safe(cdir / "emri_disk.sink_diag.hst", 21)
        uarr = read_table_safe(cdir / "emri_disk.user.hst", 22)
        rblks = parse_radprof_blocks(cdir / "emri_disk.radprof.dat")
        sink_data[cname] = sarr
        user_data[cname] = uarr
        rad_data[cname] = rblks

        if sarr is not None and len(sarr) >= 1:
            orbs = sarr[:, 0] / t_orb_c
            g0 = gamma0_ttw(float(c["q"]), r_orb_c)
            mdot0 = float(c["mdot0_target"])
            tmax = float(orbs[-1])
            if tmax >= 40.0:
                wmask = orbs >= max(20.0, 0.5 * tmax)
            elif tmax > 1.2:
                wmask = orbs >= max(1.05, 0.4 * tmax)
            else:
                wmask = np.ones(len(orbs), dtype=bool)
            m1 = float(np.median(sarr[wmask, 2]))
            m2 = float(np.median(sarr[wmask, 3]))
            f2 = m2 / max(m1 + m2, 1e-30)
            metrics[cname] = {
                "gpu": c["gpu_id"],
                "stage": c.get("stage", 1),
                "Q": c["Q"],
                "r_orb": r_orb_c,
                "alpha": c.get("alpha_eff", 0.1),
                "mode": c["sink_2_mode_label"],
                "rs_over_rh": c["rs_over_rhill"],
                "rate": c["sink_2_rate"],
                "bh2_level": c["bh2_level"],
                "done": (cdir / ".done").exists(),
                "orb": tmax,
                "n_radprof": len(rblks),
                "Mdot1": m1,
                "Mdot2": m2,
                "Mdot2_grav": float(np.median(sarr[wmask, 21])) if sarr.shape[1] >= 22 else m2,
                "Mdot2_over_M0": m2 / mdot0,
                "f2": f2,
                "T_grav_cut_G0": float(np.median(sarr[wmask, 5]) / g0),
                "T_newt_cut_G0": float(np.median(sarr[wmask, 7]) / g0),
                "T_acc_orb_gr_G0": float(np.median(sarr[wmask, 10]) / g0),
                "T_acc_exc_gr_G0": float(np.median(sarr[wmask, 11]) / g0),
                "T_acc_orb_newt_G0": float(np.median(sarr[wmask, 13]) / g0),
                "T_acc_exc_newt_G0": float(np.median(sarr[wmask, 14]) / g0),
                "T_acc_spin_newt_G0": float(np.median(sarr[wmask, 15]) / g0),
                "M_sink_zone": float(np.median(sarr[wmask, 18])),
                "rho_sink_max": float(np.median(sarr[wmask, 20])),
                "W_max": float(uarr[:, 16].max()) if uarr is not None else None,
                "flr_max": int(uarr[:, 17].max()) if uarr is not None else None,
            }

    cz.use_style()
    fig_dir = WT_ROOT / "figures" / "live_sink_study"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Figure 1: Sink convergence — Mdot_2 / f_2 & Gravitational + Accretion Torques
    # ------------------------------------------------------------------
    ncol_q = max(len(q_values), 1)
    fig1, axes1 = plt.subplots(2, ncol_q, figsize=(5.75 * ncol_q, 7.8), sharex="col", squeeze=False)
    fig1.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.115, wspace=0.22, hspace=0.14)

    for col_idx, q_val in enumerate(q_values):
        q_tex = q_tex_label(q_val)
        ax_m = axes1[0, col_idx]
        ax_t = axes1[1, col_idx]
        q_cases = [c for c in cases if int(round(float(c["Q"]))) == q_val]
        max_o = 0.0
        has_active = False

        for c in q_cases:
            cname = c["name"]
            sarr = sink_data.get(cname)
            if sarr is None or len(sarr) < 2:
                continue
            has_active = True
            r_orb_c = float(c.get("r_orb", manifest.get("r_orb", 10.0)))
            t_orb_c = float(c.get("t_orb", manifest.get("t_orb", 2.0 * math.pi * (r_orb_c ** 1.5))))
            g0 = gamma0_ttw(float(c["q"]), r_orb_c)
            orbs = sarr[:, 0] / t_orb_c
            max_o = max(max_o, float(orbs[-1]))
            st = CASE_STYLE.get(cname, dict(color=cz.PAL["blue"], label=cname))
            mdot0 = float(c["mdot0_target"])
            win = min(3.0, max(0.25, 0.15 * float(orbs[-1])))

            if c["sink_2_enable"]:
                m2_norm = smooth_orbits(orbs, sarr[:, 3] / mdot0, win_orbs=win)
                ax_m.plot(orbs, m2_norm, color=st["color"], ls="-", lw=1.6, label=st["label"])

            t_gr = smooth_orbits(orbs, sarr[:, 5] / g0, win_orbs=win)
            t_nw = smooth_orbits(orbs, sarr[:, 7] / g0, win_orbs=win)
            ax_t.plot(orbs, t_gr, color=st["color"], ls="-", lw=1.55, label=st["label"])
            ax_t.plot(orbs, t_nw, color=st["color"], ls="--", lw=1.05, alpha=0.8)
            if c["sink_2_enable"]:
                acc_col = 11 if is_sks_study else 14
                t_acc_exc = smooth_orbits(orbs, sarr[:, acc_col] / g0, win_orbs=win)
                ax_t.plot(orbs, t_acc_exc, color=st["color"], ls=":", lw=1.25, alpha=0.9)

        # Overlay Wave 1 10 M no-sink baseline (M/16) only for archival non-SKS Q=1000/1e4 studies
        if has_active and not is_sks_study and q_val in (1000, 10000):
            r_orb_w1 = 10.0
            t_orb_w1 = 2.0 * math.pi * (r_orb_w1 ** 1.5)
            g0_w1 = gamma0_ttw(1.0 / q_val, r_orb_w1)
            w1_name = "W1_Q1000_nu01_M16" if q_val == 1000 else "W1_Q1e4_nu01_M16"
            w1_arr = read_table_safe(WAVE1_DIR / w1_name / "emri_disk.user.hst", 22)
            if w1_arr is not None and len(w1_arr) >= 2:
                w1_orbs = w1_arr[:, 0] / t_orb_w1
                cap = min(norbits_target, max(2.0, 1.04 * max_o))
                wmask = w1_orbs <= cap
                if np.count_nonzero(wmask) >= 2:
                    w1_o = w1_orbs[wmask]
                    w1_win = min(3.0, max(0.25, 0.15 * float(w1_o[-1])))
                    w1_t = smooth_orbits(w1_o, w1_arr[wmask, 11] / g0_w1, win_orbs=w1_win)
                    ax_t.plot(
                        w1_o, w1_t, color="#555555", ls="-", lw=1.1, alpha=0.75, zorder=1,
                        label=r"Wave 1 no-sink ($M/16$)",
                    )
        elif not has_active:
            ax_m.text(
                0.5, 0.5, rf"Awaiting data ($Q={q_tex}$)",
                transform=ax_m.transAxes, ha="center", va="center", color="#444444",
            )
            ax_t.text(
                0.5, 0.5, rf"Awaiting data ($Q={q_tex}$)",
                transform=ax_t.transAxes, ha="center", va="center", color="#444444",
            )

        ax_m.axhline(1.0, color="grey", ls=":", lw=1.0, alpha=0.6)
        if is_sks_study:
            title_sub = rf"SKS-2017, $M/16$, $\gamma_s=1$, $r_s={rs_meta:g}\,r_{{\rm H}}$"
        elif mb_nx_meta == 64 and rs_meta is not None:
            title_sub = rf"$r_{{\rm orb}} = 10\,M$, $M/32$, $64^2$, $r_s={rs_meta:g}\,r_{{\rm H}}$"
        else:
            title_sub = r"$r_{\rm orb} = 10\,M$, $M/16$–$M/32$"
        ax_m.set_title(rf"$Q = {q_tex}$ ({title_sub})", fontsize=10.5, pad=5)
        if col_idx == 0:
            ax_m.set_ylabel(r"$\dot{M}_2 / \dot{M}_0$")
        ax_m.set_xlim(0.0, max(2.0, 1.04 * max_o) if has_active else 10.0)
        if ax_m.get_legend_handles_labels()[0]:
            ax_m.legend(loc="best", ncol=2, fontsize=7.5, frameon=False)

        ax_t.axhline(0.0, color="grey", ls=":", lw=1.0, alpha=0.7)
        ax_t.set_xlabel(r"$t / T_{\rm orb}$", labelpad=1)
        if col_idx == 0:
            ax_t.set_ylabel(r"Torque $/ \Gamma_0$")
        if ax_t.get_legend_handles_labels()[0]:
            ax_t.legend(loc="best", ncol=2, fontsize=7.3, frameon=False)

    acc_lbl = r"\delta T_{\rm acc,exc,GR}" if is_sks_study else r"\delta T_{\rm acc,newt}"
    fig1.text(
        0.08, 0.018,
        rf"Bottom panels — solid: $T_{{\rm grav,cut}}$ (GR)  |  dashed: $T_{{\rm newt,cut}}$  |  dotted: ${acc_lbl}$.",
        fontsize=8.0, color="#333333",
    )

    out1 = fig_dir / "sink_study_torques.png"
    fig1.savefig(out1, dpi=220)
    plt.close(fig1)
    print(f"Saved sink torque figure: {out1}")

    # ------------------------------------------------------------------
    # Figure 2: Radial Angular Momentum Flux Profiles (adv, visc, grav, sink, cool, net)
    # ------------------------------------------------------------------
    fig2, axes2 = plt.subplots(2, ncol_q, figsize=(5.75 * ncol_q, 7.6), sharex="col", squeeze=False)
    fig2.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.08, wspace=0.22, hspace=0.14)

    for col_idx, q_val in enumerate(q_values):
        q_tex = q_tex_label(q_val)
        ax_j = axes2[0, col_idx]
        ax_d = axes2[1, col_idx]
        q_cases = [c for c in cases if int(round(float(c["Q"]))) == q_val]

        fid_order = [
            "S01_Q200_a010_r10_M16", "S03_Q1000_a010_r10_M16",
            "HR02_Q1000_r025_g05_M32", "HR03_Q1000_r025_g1_M32",
            "HR06_Q1e4_r025_g05_M32", "HR07_Q1e4_r025_g1_M32",
            "SK02_Q1000_r05_g5_M16", "SK04_Q1e4_r05_g5_M16",
        ]
        fid_case = None
        for fn in fid_order:
            if rad_data.get(fn) and any(c["name"] == fn for c in q_cases):
                fid_case = next(c for c in q_cases if c["name"] == fn)
                break
        if fid_case is None:
            for c in q_cases:
                if rad_data.get(c["name"]):
                    fid_case = c
                    break

        if fid_case is not None:
            blks = rad_data[fid_case["name"]]
            tmax = blks[-1][0]
            use_blks = [b for o, b in blks if o >= max(1.0, 0.5 * tmax)]
            if not use_blks:
                use_blks = [blks[-1][1]]
            prof = np.mean(np.stack(use_blks, axis=0), axis=0)
            r_mid = prof[:, 0]
            r_orb_f = float(fid_case.get("r_orb", manifest.get("r_orb", 10.0)))
            omega_f = r_orb_f ** (-1.5)
            j0 = float(fid_case["mdot0_target"]) * (r_orb_f ** 2) * omega_f
            j_adv = prof[:, 4] / j0
            j_visc = prof[:, 6] / j0
            j_grav = -prof[:, 12] / j0
            j_sink = -prof[:, 14] / j0
            j_cool = -prof[:, 16] / j0 if prof.shape[1] >= 17 else np.zeros_like(j_adv)
            j_net = j_adv + j_visc + j_grav + j_sink + j_cool

            ax_j.plot(r_mid / r_orb_f, j_adv,  color=cz.PAL["blue"],   ls="--", lw=1.4, label=r"$\dot{J}_{\rm adv}$")
            ax_j.plot(r_mid / r_orb_f, j_visc, color=cz.PAL["red"],    ls=":",  lw=1.5, label=r"$\dot{J}_{\rm visc}$")
            ax_j.plot(r_mid / r_orb_f, j_grav, color=cz.PAL["green"],  ls="-.", lw=1.4, label=r"$-\dot{J}_{\rm grav}(<r)$")
            if fid_case["sink_2_enable"]:
                ax_j.plot(r_mid / r_orb_f, j_sink, color=cz.PAL["orange"], ls=":", lw=1.3, label=r"$-\dot{J}_{\rm sink}(<r)$")
            if np.max(np.abs(j_cool)) > 1.0e-5:
                ax_j.plot(r_mid / r_orb_f, j_cool, color=cz.PAL["yellow"], ls="--", lw=1.2, label=r"$-\dot{J}_{\rm cool}(<r)$")
            ax_j.plot(r_mid / r_orb_f, j_net,  color="#111111",        ls="-",  lw=1.8, label=r"$\dot{J}_{\rm net}$ (sum)")
            ax_j.axvline(1.0, color="grey", ls="--", lw=0.9, alpha=0.6)
            ax_j.axhline(0.0, color="grey", ls=":", lw=0.9, alpha=0.6)
            tag_parts = fid_case["name"].split("_")[2:4]
            ax_j.set_title(
                rf"$Q={q_tex}$ radial $\dot{{J}}(r)$ ({', '.join(tag_parts)}, $\bar{{t}}={tmax:.0f}\,T_{{\rm orb}}$)",
                fontsize=10.5, pad=5,
            )
            ax_j.legend(loc="lower left", ncol=2, fontsize=7.5, frameon=False)
        else:
            ax_j.text(0.5, 0.5, "Awaiting radprof.dat", transform=ax_j.transAxes, ha="center", va="center")
            ax_j.set_title(rf"$Q={q_tex}$ radial $\dot{{J}}(r)$", fontsize=10.5, pad=5)

        if col_idx == 0:
            ax_j.set_ylabel(r"$\dot{J}(r) / (\dot{M}_0 r_{\rm orb}^2 \Omega_{\rm orb})$")

        # Bottom row: Mdot(r) / Mdot_0 across all active cases for this Q
        for c in q_cases:
            blks = rad_data.get(c["name"], [])
            if not blks:
                continue
            tmax = blks[-1][0]
            use_blks = [b for o, b in blks if o >= max(1.0, 0.5 * tmax)]
            if not use_blks:
                use_blks = [blks[-1][1]]
            prof = np.mean(np.stack(use_blks, axis=0), axis=0)
            r_mid = prof[:, 0]
            r_orb_c = float(c.get("r_orb", manifest.get("r_orb", 10.0)))
            st = CASE_STYLE.get(c["name"], dict(color=cz.PAL["blue"], label=c["name"]))
            mdot_r = prof[:, 3] / float(c["mdot0_target"])
            ax_d.plot(r_mid / r_orb_c, mdot_r, color=st["color"], ls="-", lw=1.45, label=st["label"])

        ax_d.axvline(1.0, color="grey", ls="--", lw=0.9, alpha=0.6)
        ax_d.axhline(1.0, color="grey", ls=":", lw=0.9, alpha=0.6)
        ax_j.set_xscale("log")
        ax_j.set_xlim(0.22, 9.0)
        ax_d.set_xscale("log")
        ax_d.set_xlim(0.22, 9.0)
        ax_d.set_xticks([0.3, 0.5, 1.0, 2.0, 4.0, 8.0])
        ax_d.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax_d.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
        ax_j.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
        ax_d.set_xlabel(r"$r / r_{\rm orb}$", labelpad=1)
        if col_idx == 0:
            ax_d.set_ylabel(r"$\dot{M}(r) / \dot{M}_0$")
        if ax_d.get_legend_handles_labels()[0]:
            ymin_d, ymax_d = ax_d.get_ylim()
            ax_d.set_ylim(ymin_d, ymax_d * 1.15)
            ax_d.legend(loc="upper right", ncol=2, fontsize=7.3, frameon=False)

    out2 = fig_dir / "sink_study_radprof.png"
    fig2.savefig(out2, dpi=220)
    plt.close(fig2)
    print(f"Saved radial Jdot figure: {out2}")

    # ------------------------------------------------------------------
    # Figure 3: 2D Spiral Density Waves + Circumsecondary/Minidisk Zoom
    # ------------------------------------------------------------------
    style_order = list(CASE_STYLE.keys())
    ordered_cases = sorted(
        cases,
        key=lambda c: style_order.index(c["name"]) if c["name"] in style_order else 999,
    )
    snapped: list[tuple[dict, dict]] = []
    for c in ordered_cases:
        snap, _ = load_latest_bin(Path(c["dir"]))
        if snap is not None:
            snapped.append((c, snap))

    out3 = fig_dir / "sink_study_waves_2d.png"
    saved_paths = [out1, out2]
    if snapped:
        cmap_d = cz.CMAP["dens"]
        norm_glob = LogNorm(0.08, 3.0)
        norm_zoom = LogNorm(0.05, 5.0)
        sm_glob = mpl.cm.ScalarMappable(norm=norm_glob, cmap=cmap_d)
        sm_glob.set_array([])
        sm_zoom = mpl.cm.ScalarMappable(norm=norm_zoom, cmap=cmap_d)
        sm_zoom.set_array([])

        if len(snapped) <= 6:
            ncol = len(snapped)
            fig3, axes3 = plt.subplots(2, ncol, figsize=(3.1 * ncol + 1.15, 6.8), squeeze=False)
            fig3.subplots_adjust(left=0.065, right=0.895, top=0.89, bottom=0.105, wspace=0.14, hspace=0.26)
            for j, (c, snap) in enumerate(snapped):
                uarr = user_data.get(c["name"])
                plot_wave_global_panel(
                    axes3[0, j], c, uarr, snap, cmap_d, norm_glob,
                    show_x=True, show_y=(j == 0),
                )
                plot_wave_zoom_panel(
                    axes3[1, j], c, uarr, snap, cmap_d, norm_zoom,
                    show_x=True, show_y=(j == 0),
                )
            fig3.canvas.draw()
            p0 = axes3[0, -1].get_position()
            p1 = axes3[1, -1].get_position()
            cax0 = fig3.add_axes([p0.x1 + 0.015, p0.y0, 0.016, p0.height])
            cb0 = fig3.colorbar(sm_glob, cax=cax0)
            cb0.set_label(r"$\Sigma$ (global)", fontsize=9.5)
            cb0.set_ticks([0.1, 0.3, 1.0, 3.0])
            cb0.ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
            cz.no_minor_labels(cb0.ax, "y")

            cax1 = fig3.add_axes([p1.x1 + 0.015, p1.y0, 0.016, p1.height])
            cb1 = fig3.colorbar(sm_zoom, cax=cax1)
            cb1.set_label(r"$\Sigma$ (zoom)", fontsize=9.5)
            cb1.set_ticks([0.1, 0.3, 1.0, 3.0])
            cb1.ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
            cz.no_minor_labels(cb1.ax, "y")
        else:
            q_lo = q_values[0]
            q_hi = q_values[1] if len(q_values) > 1 else q_values[0]
            grp1 = [(c, s) for c, s in snapped if int(round(float(c["Q"]))) == q_lo]
            grp2 = [(c, s) for c, s in snapped if int(round(float(c["Q"]))) == q_hi] if q_hi != q_lo else []
            ncol = max(len(grp1), len(grp2), 1)
            fig3, axes3 = plt.subplots(4, ncol, figsize=(2.85 * ncol + 1.15, 12.6), squeeze=False)
            fig3.subplots_adjust(left=0.055, right=0.90, top=0.94, bottom=0.055, wspace=0.14, hspace=0.42)
            for row_base, group in [(0, grp1), (2, grp2)]:
                for j in range(ncol):
                    if j < len(group):
                        c, snap = group[j]
                        uarr = user_data.get(c["name"])
                        plot_wave_global_panel(
                            axes3[row_base, j], c, uarr, snap, cmap_d, norm_glob,
                            show_x=True, show_y=(j == 0),
                        )
                        plot_wave_zoom_panel(
                            axes3[row_base + 1, j], c, uarr, snap, cmap_d, norm_zoom,
                            show_x=True, show_y=(j == 0),
                        )
                    else:
                        axes3[row_base, j].set_visible(False)
                        axes3[row_base + 1, j].set_visible(False)
            fig3.canvas.draw()
            for r_glob, r_zoom in [(0, 1), (2, 3)]:
                pg = axes3[r_glob, 0].get_position()
                pz = axes3[r_zoom, 0].get_position()
                x_right = max(axes3[r_glob, j].get_position().x1 for j in range(ncol))
                cax_g = fig3.add_axes([x_right + 0.014, pg.y0, 0.015, pg.height])
                cbg = fig3.colorbar(sm_glob, cax=cax_g)
                cbg.set_label(r"$\Sigma$ (global)", fontsize=9.0)
                cbg.set_ticks([0.1, 0.3, 1.0, 3.0])
                cbg.ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
                cz.no_minor_labels(cbg.ax, "y")

                cax_z = fig3.add_axes([x_right + 0.014, pz.y0, 0.015, pz.height])
                cbz = fig3.colorbar(sm_zoom, cax=cax_z)
                cbz.set_label(r"$\Sigma$ (zoom)", fontsize=9.0)
                cbz.set_ticks([0.1, 0.3, 1.0, 3.0])
                cbz.ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
                cz.no_minor_labels(cbz.ax, "y")

        fig3.text(
            0.065, 0.012,
            r"Top: global spiral density waves (dashed $r_{\rm orb}$, dotted $r_{\rm cut}=2.5\,M$, white $r_{\rm H}$).  "
            r"Bottom: zoom $\pm 2.8\,r_{\rm H}$ around BH2 (white $r_{\rm H}$, cyan dashed $r_s$).",
            fontsize=8.0, color="#333333",
        )
        fig3.savefig(out3, dpi=220)
        plt.close(fig3)
        saved_paths.append(out3)
        print(f"Saved 2D wave figure: {out3}")

    if not args.no_copy and args.artifact_dir is not None:
        args.artifact_dir.mkdir(parents=True, exist_ok=True)
        for p in saved_paths:
            dst = args.artifact_dir / p.name
            shutil.copy2(p, dst)
            print(f"Copied to artifact dir: {dst}")

    print("SINK_METRICS_JSON=" + json.dumps(metrics))


if __name__ == "__main__":
    main()
