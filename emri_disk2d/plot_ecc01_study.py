#!/usr/bin/env python3
"""Diagnostic & comparison plots for the eccentric (e = 0.1, p = 10 M) EMRI wave
(agndisk_sks_ecc01_lr200) against matched circular (e = 0, r_orb = 10 M) baselines
(S01..S04 in agndisk_sks_lr200).

Produces three publication-style figures (cz-figure-style):
  1. ecc01_torques_migration.png:
       3x2 (Q=200 left, Q=1000 right):
       - Row 1: T_r-averaged Mdot_2 / Mdot_0 (+ faint raw trace & matched e=0 dashed)
       - Row 2: T_r-averaged T_grav_cut/G0 (solid), P_grav_cut/(Om*G0) (dashed),
                T_newt_cut/G0 (dotted)
       - Row 3: Exact relativistic secular rates from KerrEccGeodesic.secular_rates:
                <a_dot> / rdot_0 (solid) and a * <e_dot> / rdot_0 (dashed)
  2. ecc01_phase_radprof.png:
       3x2 (Q=200 left, Q=1000 right):
       - Row 1: Radial-phase-folded Mdot_2(chi)/Mdot_0 (median + 10-90% band)
                vs chi/pi in [0, 2], with matched circular S01..S04 steady lines
       - Row 2: Radial-phase-folded T_grav_cut(chi)/G0 (solid + band) and
                P_grav_cut(chi)/(Om*G0) (dashed) vs chi/pi
       - Row 3: Time-averaged radial mass-flux Mdot(r)/Mdot_0 (eccentric solid vs
                circular dashed) with shaded eccentric excursion [r_p/p, r_a/p]
  3. ecc01_waves_2d.png:
       2x4 (E01..E04):
       - Top: Global 2D spiral density waves Sigma(x, y) with eccentric annulus
              [r_p, r_a], geodesic arc over +-0.5 T_r, r_cut, and BH2 Hill circle
       - Bottom: Zoom +-2.8 r_H around BH2 with r_H, sink r_s, and velocity arrow
"""

import argparse
import json
import math
import re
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
ECC_DIR = RUN_ROOT / "agndisk_sks_ecc01_lr200"
CIRC_DIR = RUN_ROOT / "agndisk_sks_lr200"
DEFAULT_ART_DIR = Path(
    "/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/48ed162c-b0b0-49ca-b44e-28304996f3ef"
)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
sys.path.insert(0, str(WT_ROOT / "emri_disk2d"))
import bin_convert  # noqa: E402
import czstyle as cz  # noqa: E402
from kerr_ecc_geodesic import KerrEccGeodesic  # noqa: E402

H_OVER_R = 0.07
R_CUT = 2.5

CIRC_MATCH = {
    "E01_Q200_a010_p10_e01_M16": "S01_Q200_a010_r10_M16",
    "E02_Q200_a003_p10_e01_M16": "S02_Q200_a003_r10_M16",
    "E03_Q1000_a010_p10_e01_M16": "S03_Q1000_a010_r10_M16",
    "E04_Q1000_a003_p10_e01_M16": "S04_Q1000_a003_r10_M16",
}


def alpha_color(alpha_eff: float) -> str:
    return cz.PAL["blue"] if alpha_eff >= 0.06 else cz.PAL["red"]


def alpha_label(alpha_eff: float) -> str:
    return rf"$\alpha={alpha_eff:.2f}$"


def q_tex_label(q_val: float) -> str:
    qi = int(round(q_val))
    if qi == 1000:
        return "10^3"
    if qi == 10000:
        return "10^4"
    return str(qi)


def gamma0_ttw(q: float, r_ref: float = 10.0) -> float:
    return ((q / H_OVER_R) ** 2) * r_ref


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


def parse_stdout_errors(path: Path) -> dict:
    c2p = 0
    pic = 0
    nan_l = 0
    cyc = None
    t_last = None
    if path.exists():
        pat = re.compile(r"cycle=(\d+)\s+time=([0-9eE.+\-]+)")
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if "An error occurred during the primitive solve" in line:
                    c2p += 1
                if "PICARD_UNCONVERGED" in line:
                    pic += 1
                if "nan" in line.lower():
                    nan_l += 1
                m = pat.search(line)
                if m:
                    cyc = int(m.group(1))
                    t_last = float(m.group(2))
    return {"c2p": c2p, "pic": pic, "nan": nan_l, "cycle": cyc, "time": t_last}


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


def rolling_time_avg(t: np.ndarray, y: np.ndarray, win_t: float) -> np.ndarray:
    """Exact time-window boxcar average over [t_i - win_t/2, t_i + win_t/2]."""
    n = len(t)
    if n < 3 or win_t <= 0.0:
        return y.copy()
    half = 0.5 * win_t
    dt = np.diff(t)
    cum_int = np.concatenate(([0.0], np.cumsum(0.5 * (y[:-1] + y[1:]) * dt)))
    t_lo = np.maximum(t[0], t - half)
    t_hi = np.minimum(t[-1], t + half)
    int_lo = np.interp(t_lo, t, cum_int)
    int_hi = np.interp(t_hi, t, cum_int)
    span = np.maximum(t_hi - t_lo, 1e-30)
    return (int_hi - int_lo) / span


def phase_fold_bins(chi_unwrap: np.ndarray, y: np.ndarray, n_bins: int = 36):
    """Fold onto chi mod 2pi and return (chi_over_pi, p10, p50, p90) with periodic endpoints."""
    chi_mod = np.mod(chi_unwrap, 2.0 * math.pi)
    edges = np.linspace(0.0, 2.0 * math.pi, n_bins + 1)
    mids = 0.5 * (edges[:-1] + edges[1:])
    p10 = np.full(n_bins, np.nan)
    p50 = np.full(n_bins, np.nan)
    p90 = np.full(n_bins, np.nan)
    idx = np.clip(np.digitize(chi_mod, edges) - 1, 0, n_bins - 1)
    for b in range(n_bins):
        vals = y[idx == b]
        if len(vals) >= 3:
            p10[b], p50[b], p90[b] = np.percentile(vals, [10.0, 50.0, 90.0])
        elif len(vals) >= 1:
            p10[b] = p50[b] = p90[b] = float(np.median(vals))
    # Periodic wrap at 0 and 2*pi
    x_wrap = np.concatenate(([0.0], mids / math.pi, [2.0]))
    def wrap_arr(a):
        end = 0.5 * (a[0] + a[-1])
        return np.concatenate(([end], a, [end]))
    return x_wrap, wrap_arr(p10), wrap_arr(p50), wrap_arr(p90)


def bh2_pos_ecc(uarr: np.ndarray | None, geo: KerrEccGeodesic, t_snap: float, q: float) -> tuple[float, float]:
    if uarr is not None and len(uarr) >= 2:
        t_hst = uarr[:, 0]
        if t_hst[0] <= t_snap <= t_hst[-1]:
            x2 = float(np.interp(t_snap, t_hst, uarr[:, 19]))
            y2 = float(np.interp(t_snap, t_hst, uarr[:, 20]))
            return x2, y2
    st = geo.state_at_time(t_snap)
    fac = 1.0 / (1.0 + q)
    return fac * st["x_rel"], fac * st["y_rel"]


def plot_global_ecc_panel(
    ax: plt.Axes,
    case: dict,
    geo: KerrEccGeodesic,
    uarr: np.ndarray | None,
    snap: dict,
    cmap,
    norm: LogNorm,
    show_x: bool,
    show_y: bool,
):
    q = float(case["q"])
    q_tex = q_tex_label(case["Q"])
    alpha_eff = float(case["alpha_eff"])
    t_phi = float(case["t_phi"])
    t_rad = float(case["t_rad"])
    r_hill = float(case["r_hill"])
    half = 24.0

    ax.set_aspect("equal")
    ax.set_xlim(-half, half)
    ax.set_ylim(-half, half)
    ax.set_facecolor("#12081b")

    t_snap = float(snap["time"])
    orb_snap = t_snap / t_phi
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

    fac = 1.0 / (1.0 + q)
    # Swept eccentric annulus [r_p, r_a]
    ax.add_patch(Circle((0.0, 0.0), fac * geo.r_peri, fill=False, ec="w", ls="--", lw=0.65, alpha=0.55))
    ax.add_patch(Circle((0.0, 0.0), fac * geo.r_apo, fill=False, ec="w", ls="--", lw=0.65, alpha=0.55))
    ax.add_patch(Circle((0.0, 0.0), R_CUT, fill=False, ec="w", ls=":", lw=0.75, alpha=0.7))

    # Geodesic trajectory arc over [t_snap - 0.5*T_r, t_snap + 0.5*T_r]
    t_arc = np.linspace(max(0.0, t_snap - 0.5 * t_rad), t_snap + 0.5 * t_rad, 160)
    x_arc = np.empty_like(t_arc)
    y_arc = np.empty_like(t_arc)
    for k, tk in enumerate(t_arc):
        stk = geo.state_at_time(float(tk))
        x_arc[k] = fac * stk["x_rel"]
        y_arc[k] = fac * stk["y_rel"]
    ax.plot(x_arc, y_arc, color="w", ls="-", lw=0.85, alpha=0.80)

    x2, y2 = bh2_pos_ecc(uarr, geo, t_snap, q)
    st_now = geo.state_at_time(t_snap)
    chi_pi = (st_now["chi"] % (2.0 * math.pi)) / math.pi
    r_now = st_now["r"]

    ax.add_patch(Circle((x2, y2), r_hill, fill=False, ec="w", ls="-", lw=0.95, alpha=0.95))
    ax.plot(x2, y2, marker="+", color="w", ms=4.5, mew=0.85)

    ticks = [-15.0, 0.0, 15.0]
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

    ax.set_title(
        rf"$Q={q_tex},\,\alpha={alpha_eff:.2f}$ ($t={orb_snap:.1f}\,T_\phi$)"
        + "\n"
        + rf"$r={r_now:.2f}\,M,\,\chi={chi_pi:.2f}\pi$",
        fontsize=8.6,
        pad=4,
    )


def plot_zoom_ecc_panel(
    ax: plt.Axes,
    case: dict,
    geo: KerrEccGeodesic,
    uarr: np.ndarray | None,
    snap: dict,
    cmap,
    norm: LogNorm,
    show_x: bool,
    show_y: bool,
):
    q = float(case["q"])
    r_hill = float(case["r_hill"])
    half_h = 2.8
    half_m = half_h * r_hill

    t_snap = float(snap["time"])
    x2, y2 = bh2_pos_ecc(uarr, geo, t_snap, q)
    st_now = geo.state_at_time(t_snap)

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
    rs_h = float(case["rs_over_rhill"])
    if rs_h > 0.0:
        ax.add_patch(Circle((0.0, 0.0), rs_h, fill=False, ec="#00e5ff", ls="--", lw=1.0, alpha=0.95))
    ax.plot(0.0, 0.0, marker="+", color="w", ms=5.0, mew=0.9)

    # Instantaneous velocity direction arrow outside r_H
    vx, vy = st_now["vx_rel"], st_now["vy_rel"]
    vmag = math.hypot(vx, vy)
    if vmag > 1e-12:
        ux, uy = vx / vmag, vy / vmag
        ax.annotate(
            "",
            xy=(2.05 * ux, 2.05 * uy),
            xytext=(1.25 * ux, 1.25 * uy),
            arrowprops=dict(arrowstyle="->", color="w", lw=1.15, shrinkA=0, shrinkB=0),
        )
    vr = st_now["dr_dt"]
    dir_txt = rf"$\dot{{r}}={vr:+.3f}$"
    ax.text(
        0.04, 0.94, dir_txt,
        transform=ax.transAxes, ha="left", va="top",
        color="w", fontsize=7.6,
        bbox=dict(boxstyle="round,pad=0.16", fc="#000000", ec="none", alpha=0.45),
    )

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ecc-dir", type=Path, default=ECC_DIR)
    ap.add_argument("--circ-dir", type=Path, default=CIRC_DIR)
    ap.add_argument("--artifact-dir", type=Path, default=DEFAULT_ART_DIR)
    ap.add_argument("--no-copy", action="store_true")
    args = ap.parse_args()

    ecc_man = json.loads((args.ecc_dir / "manifest.json").read_text())
    circ_man = json.loads((args.circ_dir / "manifest.json").read_text())
    circ_by_name = {c["name"]: c for c in circ_man["cases"]}

    p_orb = float(ecc_man.get("p_orb", 10.0))
    ecc_val = float(ecc_man.get("ecc", 0.1))
    geo = KerrEccGeodesic(p=p_orb, ecc=ecc_val, a1=0.0, m_geo=1.0)
    cases = ecc_man["cases"]
    q_values = sorted({int(round(float(c["Q"]))) for c in cases})

    ecc_sink: dict[str, np.ndarray | None] = {}
    ecc_user: dict[str, np.ndarray | None] = {}
    ecc_rad: dict[str, list[tuple[float, np.ndarray]]] = {}
    circ_sink: dict[str, np.ndarray | None] = {}
    circ_rad: dict[str, list[tuple[float, np.ndarray]]] = {}
    metrics: dict[str, dict] = {}

    for c in cases:
        cname = c["name"]
        cdir = Path(c["dir"])
        sarr = read_table_safe(cdir / "emri_disk.sink_diag.hst", 36)
        uarr = read_table_safe(cdir / "emri_disk.user.hst", 22)
        rblks = parse_radprof_blocks(cdir / "emri_disk.radprof.dat")
        ecc_sink[cname] = sarr
        ecc_user[cname] = uarr
        ecc_rad[cname] = rblks

        mname = CIRC_MATCH.get(cname)
        if mname and mname in circ_by_name:
            mdir = Path(circ_by_name[mname]["dir"])
            circ_sink[cname] = read_table_safe(mdir / "emri_disk.sink_diag.hst", 22)
            circ_rad[cname] = parse_radprof_blocks(mdir / "emri_disk.radprof.dat")
        else:
            circ_sink[cname] = None
            circ_rad[cname] = []

        err_info = parse_stdout_errors(cdir / "stdout.log")
        if sarr is not None and len(sarr) >= 5:
            t = sarr[:, 0]
            t_phi = float(c["t_phi"])
            t_rad = float(c["t_rad"])
            q = float(c["q"])
            m1 = 1.0 / (1.0 + q)
            m2 = q / (1.0 + q)
            mdot0 = float(c["mdot0_target"])
            g0 = gamma0_ttw(q, p_orb)
            rdot0 = 2.0 * g0 * math.sqrt(geo.a_semi / m1) / m2

            n_rad = int(t[-1] / t_rad)
            n_start = max(5, n_rad // 2)
            mask = (t >= n_start * t_rad) & (t <= n_rad * t_rad)
            if np.count_nonzero(mask) < 10:
                mask = t >= 0.5 * t[-1]
            dt_w = np.gradient(t[mask])
            w_sum = float(np.sum(dt_w))

            def tavg(col: int) -> float:
                return float(np.sum(sarr[mask, col] * dt_w) / w_sum)

            m1_dot = tavg(2) / mdot0
            m2_dot = tavg(3) / mdot0
            m2_grav_ratio = tavg(21) / max(tavg(3), 1e-30)
            T_grav_cut = tavg(5)
            T_newt_cut = tavg(7)
            T_acc_exc_gr = tavg(11)
            T_acc_exc_nw = tavg(14)
            T_grav_gas_cut = tavg(23)
            P_grav_gas_cut = tavg(25)
            P_grav_cut = tavg(26)
            P_newt_cut = tavg(28)
            P_acc_exc_gr = tavg(30)
            P_acc_exc_nw = tavg(31)

            sec_dir = geo.secular_rates(P_grav_cut + P_acc_exc_gr, T_grav_cut + T_acc_exc_gr, m1=m1, m2=m2)
            sec_gas = geo.secular_rates(P_grav_gas_cut + P_acc_exc_gr, T_grav_gas_cut + T_acc_exc_gr, m1=m1, m2=m2)
            sec_nwt = geo.secular_rates(P_newt_cut + P_acc_exc_nw, T_newt_cut + T_acc_exc_nw, m1=m1, m2=m2)

            metrics[cname] = {
                "gpu": int(c["gpu_id"]),
                "Q": float(c["Q"]),
                "alpha": float(c["alpha_eff"]),
                "t_max": float(t[-1]),
                "orbs_phi": float(t[-1] / t_phi),
                "orbs_rad": float(t[-1] / t_rad),
                "avg_rad_cycles": [n_start, n_rad],
                "Mdot1_over_M0": m1_dot,
                "Mdot2_over_M0": m2_dot,
                "f2": m2_dot / max(m1_dot + m2_dot, 1e-30),
                "Mdot2_grav_ratio": m2_grav_ratio,
                "T_grav_cut_G0": T_grav_cut / g0,
                "T_grav_gas_cut_G0": T_grav_gas_cut / g0,
                "T_newt_cut_G0": T_newt_cut / g0,
                "dT_acc_gr_G0": T_acc_exc_gr / g0,
                "P_grav_cut_OmG0": P_grav_cut / (geo.omega_phi * g0),
                "P_grav_gas_cut_OmG0": P_grav_gas_cut / (geo.omega_phi * g0),
                "P_newt_cut_OmG0": P_newt_cut / (geo.omega_phi * g0),
                "dP_acc_gr_OmG0": P_acc_exc_gr / (geo.omega_phi * g0),
                "adot_dir_rdot0": sec_dir["adot_gr"] / rdot0,
                "aedot_dir_rdot0": geo.a_semi * sec_dir["edot_gr"] / rdot0,
                "pdot_dir_rdot0": sec_dir["pdot_gr"] / rdot0,
                "adot_gas_rdot0": sec_gas["adot_gr"] / rdot0,
                "aedot_gas_rdot0": geo.a_semi * sec_gas["edot_gr"] / rdot0,
                "adot_nwt_rdot0": sec_nwt["adot_gr"] / rdot0,
                "aedot_nwt_rdot0": geo.a_semi * sec_nwt["edot_gr"] / rdot0,
                "W_max": float(np.max(uarr[:, 16])) if uarr is not None else None,
                "flr_max": int(np.max(uarr[:, 17])) if uarr is not None else None,
                "c2p": err_info["c2p"],
                "pic": err_info["pic"],
                "nan": err_info["nan"],
                "n_bin": len(list((cdir / "bin").glob("emri_disk.mhd_w.*.bin"))),
                "n_rst": len(list((cdir / "rst").glob("*.rst"))),
                "n_radprof": len(rblks),
            }

    cz.use_style()
    fig_dir = WT_ROOT / "figures" / "live_ecc01_study"
    fig_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: list[Path] = []

    # ------------------------------------------------------------------
    # Figure 1: Time evolution — Mdot_2, Killing Torque & Power, Secular (a_dot, e_dot)
    # ------------------------------------------------------------------
    fig1, axes1 = plt.subplots(3, 2, figsize=(10.6, 9.2), sharex="col", squeeze=False)
    fig1.subplots_adjust(left=0.088, right=0.98, top=0.935, bottom=0.115, wspace=0.20, hspace=0.14)

    for col_idx, q_val in enumerate(q_values):
        q_tex = q_tex_label(q_val)
        ax_m, ax_t, ax_s = axes1[0, col_idx], axes1[1, col_idx], axes1[2, col_idx]
        q_cases = [c for c in cases if int(round(float(c["Q"]))) == q_val]
        max_orb = 0.0
        t_vals_steady = []
        s_vals_steady = []

        for c in q_cases:
            cname = c["name"]
            sarr = ecc_sink.get(cname)
            if sarr is None or len(sarr) < 5:
                continue
            col_c = alpha_color(float(c["alpha_eff"]))
            lbl_a = alpha_label(float(c["alpha_eff"]))
            t = sarr[:, 0]
            t_phi = float(c["t_phi"])
            t_rad = float(c["t_rad"])
            orbs = t / t_phi
            max_orb = max(max_orb, float(orbs[-1]))
            q = float(c["q"])
            m1 = 1.0 / (1.0 + q)
            m2 = q / (1.0 + q)
            mdot0 = float(c["mdot0_target"])
            g0 = gamma0_ttw(q, p_orb)
            rdot0 = 2.0 * g0 * math.sqrt(geo.a_semi / m1) / m2

            # Restrict rolling T_r-averaged curves to full interior windows [0.5*T_r, t_max - 0.5*T_r]
            full_win = (t >= 0.5 * t_rad) & (t <= t[-1] - 0.5 * t_rad)

            # Row 1: Mdot_2 / Mdot_0
            m2_raw = sarr[:, 3] / mdot0
            m2_avg = rolling_time_avg(t, m2_raw, t_rad)
            ax_m.plot(orbs, m2_raw, color=col_c, ls="-", lw=0.55, alpha=0.18)
            ax_m.plot(orbs[full_win], m2_avg[full_win], color=col_c, ls="-", lw=1.75, label=rf"$e=0.1$, {lbl_a}")

            csarr = circ_sink.get(cname)
            if csarr is not None and len(csarr) >= 5:
                cmeta = circ_by_name[CIRC_MATCH[cname]]
                c_torb = float(cmeta["t_orb"])
                c_orbs = csarr[:, 0] / c_torb
                cmask = c_orbs <= float(orbs[full_win][-1])
                if np.count_nonzero(cmask) >= 5:
                    cm2 = rolling_time_avg(csarr[cmask, 0], csarr[cmask, 3] / float(cmeta["mdot0_target"]), 2.0 * c_torb)
                    ax_m.plot(c_orbs[cmask], cm2, color=col_c, ls="--", lw=1.2, alpha=0.75, label=rf"$e=0$, {lbl_a}")

            # Row 2: T_r-averaged Killing Torque, Power, Newtonian Torque
            t_gr = rolling_time_avg(t, sarr[:, 5], t_rad)
            p_gr = rolling_time_avg(t, sarr[:, 26], t_rad)
            t_nw = rolling_time_avg(t, sarr[:, 7], t_rad)
            ax_t.plot(orbs[full_win], t_gr[full_win] / g0, color=col_c, ls="-", lw=1.7, label=lbl_a)
            ax_t.plot(orbs[full_win], p_gr[full_win] / (geo.omega_phi * g0), color=col_c, ls="--", lw=1.35, alpha=0.92)
            ax_t.plot(orbs[full_win], t_nw[full_win] / g0, color=col_c, ls=":", lw=1.15, alpha=0.80)
            post = full_win & (orbs >= 6.0)
            if np.any(post):
                t_vals_steady.extend((t_gr[post] / g0).tolist())
                t_vals_steady.extend((p_gr[post] / (geo.omega_phi * g0)).tolist())
                t_vals_steady.extend((t_nw[post] / g0).tolist())

            # Row 3: Secular evolution (a_dot / rdot0 solid, a * e_dot / rdot0 dashed)
            t_acc = rolling_time_avg(t, sarr[:, 11], t_rad)
            p_acc = rolling_time_avg(t, sarr[:, 30], t_rad)
            adot_arr = np.empty_like(t)
            aedot_arr = np.empty_like(t)
            for idx_k in range(len(t)):
                sec = geo.secular_rates(
                    float(p_gr[idx_k] + p_acc[idx_k]),
                    float(t_gr[idx_k] + t_acc[idx_k]),
                    m1=m1,
                    m2=m2,
                )
                adot_arr[idx_k] = sec["adot_gr"] / rdot0
                aedot_arr[idx_k] = geo.a_semi * sec["edot_gr"] / rdot0

            sm = full_win & (orbs >= 4.0)
            ax_s.plot(orbs[sm], adot_arr[sm], color=col_c, ls="-", lw=1.7, label=rf"$\langle\dot{{a}}\rangle/\dot{{r}}_0$, {lbl_a}")
            ax_s.plot(orbs[sm], aedot_arr[sm], color=col_c, ls="--", lw=1.45, alpha=0.92, label=rf"$a\langle\dot{{e}}\rangle/\dot{{r}}_0$, {lbl_a}")
            if np.any(post):
                s_vals_steady.extend(adot_arr[post].tolist())
                s_vals_steady.extend(aedot_arr[post].tolist())

        ax_m.axhline(1.0, color="grey", ls=":", lw=0.9, alpha=0.6)
        ax_m.set_title(rf"$Q = {q_tex}$ ($p = 10\,M,\ e = 0.1$, SKS-2017, $M/16$)", fontsize=10.5, pad=5)
        ax_m.set_xlim(0.0, max(10.0, 1.03 * max_orb))
        ymin_m, ymax_m = ax_m.get_ylim()
        ax_m.set_ylim(0.0, ymax_m * 1.18)
        ax_m.legend(loc="upper right", ncol=2, fontsize=7.5, frameon=False)

        ax_t.axhline(0.0, color="grey", ls=":", lw=0.9, alpha=0.7)
        if t_vals_steady:
            lo_t, hi_t = float(np.percentile(t_vals_steady, 1.0)), float(np.percentile(t_vals_steady, 99.0))
            pad_t = max(0.05, 0.28 * (hi_t - lo_t))
            ax_t.set_ylim(lo_t - 0.55 * pad_t, hi_t + 1.15 * pad_t)
        ax_t.legend(loc="upper right", ncol=2, fontsize=7.8, frameon=False)

        ax_s.axhline(0.0, color="grey", ls=":", lw=0.9, alpha=0.7)
        if s_vals_steady:
            lo_s, hi_s = float(np.percentile(s_vals_steady, 1.0)), float(np.percentile(s_vals_steady, 99.0))
            pad_s = max(0.05, 0.28 * (hi_s - lo_s))
            ax_s.set_ylim(lo_s - 0.65 * pad_s, hi_s + 1.25 * pad_s)
        ax_s.legend(loc="upper right", ncol=2, fontsize=7.3, frameon=False)
        ax_s.set_xlabel(r"Time $t / T_\phi$", labelpad=1)

        if col_idx == 0:
            ax_m.set_ylabel(r"$\dot{M}_2 / \dot{M}_0$")
            ax_t.set_ylabel(r"Torque $/ \Gamma_0$,  Power $/ (\Omega_\phi \Gamma_0)$")
            ax_s.set_ylabel(r"Secular rate $/ \dot{r}_0$")

    fig1.text(
        0.088, 0.012,
        r"Rolling full-$T_r$ averages ($T_r = 317.6\,M = 1.582\,T_\phi$; interior $[0.5\,T_r,\,t_{\max}-0.5\,T_r]$)." + "\n"
        r"Middle — solid: $T_{\rm grav,cut}/\Gamma_0$  |  dashed: $P_{\rm grav,cut}/(\Omega_\phi\Gamma_0)$  |  dotted: $T_{\rm newt,cut}/\Gamma_0$.   "
        r"Bottom — direct BH2 GR + excess accretion ($\mu=M_1 M_2/M$).",
        fontsize=7.6, color="#333333",
    )
    out1 = fig_dir / "ecc01_torques_migration.png"
    fig1.savefig(out1, dpi=300)
    plt.close(fig1)
    saved_paths.append(out1)
    print(f"Saved eccentric torque/migration figure: {out1}")

    # ------------------------------------------------------------------
    # Figure 2: Radial-Phase-Folded Modulation (chi/pi) & Radial Mass-Flux Profile
    # ------------------------------------------------------------------
    fig2 = plt.figure(figsize=(10.6, 9.5))
    gs_top = fig2.add_gridspec(2, 2, left=0.088, right=0.98, top=0.935, bottom=0.415, wspace=0.20, hspace=0.14)
    gs_bot = fig2.add_gridspec(1, 2, left=0.088, right=0.98, top=0.31, bottom=0.11, wspace=0.20)

    for col_idx, q_val in enumerate(q_values):
        q_tex = q_tex_label(q_val)
        ax_pm = fig2.add_subplot(gs_top[0, col_idx])
        ax_pt = fig2.add_subplot(gs_top[1, col_idx], sharex=ax_pm)
        ax_rp = fig2.add_subplot(gs_bot[0, col_idx])
        q_cases = [c for c in cases if int(round(float(c["Q"]))) == q_val]
        n_starts, n_rads = [], []

        for c in q_cases:
            cname = c["name"]
            sarr = ecc_sink.get(cname)
            if sarr is None or len(sarr) < 20:
                continue
            col_c = alpha_color(float(c["alpha_eff"]))
            lbl_a = alpha_label(float(c["alpha_eff"]))
            t = sarr[:, 0]
            t_rad = float(c["t_rad"])
            q = float(c["q"])
            mdot0 = float(c["mdot0_target"])
            g0 = gamma0_ttw(q, p_orb)

            n_rad = int(t[-1] / t_rad)
            n_start = max(5, n_rad // 2)
            n_starts.append(n_start)
            n_rads.append(n_rad)
            mask = (t >= n_start * t_rad) & (t <= n_rad * t_rad)
            if np.count_nonzero(mask) < 36:
                mask = t >= 0.5 * t[-1]
            chi_sub = sarr[mask, 33]

            # Phase-folded Mdot_2 / Mdot_0
            x_chi, m10, m50, m90 = phase_fold_bins(chi_sub, sarr[mask, 3] / mdot0, n_bins=36)
            ax_pm.plot(x_chi, m50, color=col_c, ls="-", lw=1.7, label=rf"$e=0.1$, {lbl_a}")
            ax_pm.fill_between(x_chi, m10, m90, color=col_c, alpha=0.18, lw=0)

            csarr = circ_sink.get(cname)
            if csarr is not None and len(csarr) >= 10:
                cmeta = circ_by_name[CIRC_MATCH[cname]]
                c_orbs = csarr[:, 0] / float(cmeta["t_orb"])
                cmask = c_orbs >= max(20.0, 0.5 * float(c_orbs[-1]))
                c_m2_med = float(np.median(csarr[cmask, 3] / float(cmeta["mdot0_target"])))
                ax_pm.axhline(c_m2_med, color=col_c, ls="--", lw=1.15, alpha=0.75, label=rf"$e=0$ med, {lbl_a}")

            # Phase-folded Torque & Power
            x_chi, t10, t50, t90 = phase_fold_bins(chi_sub, sarr[mask, 5] / g0, n_bins=36)
            _, p10, p50, p90 = phase_fold_bins(chi_sub, sarr[mask, 26] / (geo.omega_phi * g0), n_bins=36)
            ax_pt.plot(x_chi, t50, color=col_c, ls="-", lw=1.7, label=rf"$T_{{\rm grav}}/\Gamma_0$, {lbl_a}")
            ax_pt.fill_between(x_chi, t10, t90, color=col_c, alpha=0.18, lw=0)
            ax_pt.plot(x_chi, p50, color=col_c, ls="--", lw=1.45, label=rf"$P_{{\rm grav}}/(\Omega_\phi\Gamma_0)$, {lbl_a}")

            # Radial mass-flux profile Mdot(r) / Mdot_0
            rblks = ecc_rad.get(cname, [])
            if rblks:
                tmax_r = rblks[-1][0]
                use_b = [b for o, b in rblks if o >= max(1.0, 0.5 * tmax_r)]
                if not use_b:
                    use_b = [rblks[-1][1]]
                prof = np.mean(np.stack(use_b, axis=0), axis=0)
                ax_rp.plot(prof[:, 0] / p_orb, prof[:, 3] / mdot0, color=col_c, ls="-", lw=1.65, label=rf"$e=0.1$, {lbl_a}")

            crblks = circ_rad.get(cname, [])
            if crblks:
                cmeta = circ_by_name[CIRC_MATCH[cname]]
                ctmax = crblks[-1][0]
                cuse = [b for o, b in crblks if o >= max(1.0, 0.5 * ctmax)]
                if not cuse:
                    cuse = [crblks[-1][1]]
                cprof = np.mean(np.stack(cuse, axis=0), axis=0)
                ax_rp.plot(
                    cprof[:, 0] / float(cmeta["r_orb"]),
                    cprof[:, 3] / float(cmeta["mdot0_target"]),
                    color=col_c, ls="--", lw=1.15, alpha=0.75,
                    label=rf"$e=0$, {lbl_a}",
                )

        # Formatting for phase-folded rows
        for ax_p in (ax_pm, ax_pt):
            ax_p.axvline(1.0, color="grey", ls="--", lw=0.95, alpha=0.65)
            ax_p.set_xlim(0.0, 2.0)
            ax_p.set_xticks([0.0, 0.5, 1.0, 1.5, 2.0])
        plt.setp(ax_pm.get_xticklabels(), visible=False)
        rad_lbl = rf"[{min(n_starts)}, {max(n_rads)}]\,T_r" if n_rads else r"T_r"
        ax_pm.set_title(rf"$Q = {q_tex}$ — Radial-phase-folded (${rad_lbl}$, $e=0.1$)", fontsize=10.3, pad=5)
        ym0, ym1 = ax_pm.get_ylim()
        ax_pm.set_ylim(max(0.0, ym0 * 0.85), ym1 * 1.24)
        ax_pm.legend(loc="upper right", ncol=2, fontsize=7.4, frameon=False)

        ax_pt.axhline(0.0, color="grey", ls=":", lw=0.9, alpha=0.7)
        yt0, yt1 = ax_pt.get_ylim()
        ax_pt.set_ylim(yt0 - 0.08 * (yt1 - yt0), yt1 + 0.30 * (yt1 - yt0))
        ax_pt.legend(loc="upper right", ncol=2, fontsize=7.3, frameon=False)
        ax_pt.set_xlabel(r"Radial anomaly $\chi / \pi$  ($0$: pericenter, $1$: apocenter)", labelpad=1)

        # Formatting for radial profile row
        ax_rp.axvspan(geo.r_peri / p_orb, geo.r_apo / p_orb, color="grey", alpha=0.18, lw=0)
        ax_rp.axvline(1.0, color="grey", ls="--", lw=0.85, alpha=0.55)
        ax_rp.axhline(1.0, color="grey", ls=":", lw=0.9, alpha=0.6)
        ax_rp.set_xscale("log")
        ax_rp.set_xlim(0.22, 9.0)
        ax_rp.set_xticks([0.3, 0.5, 1.0, 2.0, 4.0, 8.0])
        ax_rp.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax_rp.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
        yr0, yr1 = ax_rp.get_ylim()
        ax_rp.set_ylim(yr0, yr1 * 1.20)
        ax_rp.legend(loc="upper right", ncol=2, fontsize=7.3, frameon=False)
        ax_rp.set_xlabel(r"$r / p$", labelpad=1)

        if col_idx == 0:
            ax_pm.set_ylabel(r"$\dot{M}_2(\chi) / \dot{M}_0$")
            ax_pt.set_ylabel(r"Torque $/ \Gamma_0$,  Power $/ (\Omega_\phi \Gamma_0)$")
            ax_rp.set_ylabel(r"$\dot{M}(r) / \dot{M}_0$")

    fig2.text(
        0.088, 0.012,
        r"Top & middle: medians and 10–90% inter-cycle bands over complete second-half radial periods ($T_r = 317.6\,M$)." + "\n"
        r"Bottom: time-averaged $\dot{M}(r)/\dot{M}_0$ (eccentric solid vs circular dashed); shaded band marks eccentric excursion $[r_p, r_a] = [9.09, 11.11]\,M$.",
        fontsize=7.6, color="#333333",
    )
    out2 = fig_dir / "ecc01_phase_radprof.png"
    fig2.savefig(out2, dpi=300)
    plt.close(fig2)
    saved_paths.append(out2)
    print(f"Saved eccentric phase/radprof figure: {out2}")

    # ------------------------------------------------------------------
    # Figure 3: 2D Spiral Density Waves & Circumsecondary Zoom (E01..E04)
    # ------------------------------------------------------------------
    snapped: list[tuple[dict, dict]] = []
    for c in cases:
        snap, _ = load_latest_bin(Path(c["dir"]))
        if snap is not None:
            snapped.append((c, snap))

    if snapped:
        cmap_d = cz.CMAP["dens"]
        norm_glob = LogNorm(0.08, 3.0)
        norm_zoom = LogNorm(0.05, 5.0)
        sm_glob = mpl.cm.ScalarMappable(norm=norm_glob, cmap=cmap_d)
        sm_glob.set_array([])
        sm_zoom = mpl.cm.ScalarMappable(norm=norm_zoom, cmap=cmap_d)
        sm_zoom.set_array([])

        ncol = len(snapped)
        fig3, axes3 = plt.subplots(2, ncol, figsize=(3.05 * ncol + 1.1, 6.9), squeeze=False)
        fig3.subplots_adjust(left=0.055, right=0.895, top=0.885, bottom=0.115, wspace=0.14, hspace=0.28)
        for j, (c, snap) in enumerate(snapped):
            uarr = ecc_user.get(c["name"])
            plot_global_ecc_panel(
                axes3[0, j], c, geo, uarr, snap, cmap_d, norm_glob,
                show_x=True, show_y=(j == 0),
            )
            plot_zoom_ecc_panel(
                axes3[1, j], c, geo, uarr, snap, cmap_d, norm_zoom,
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

        fig3.text(
            0.055, 0.016,
            r"Top: global $\Sigma(x,y)$ (dashed $[r_p, r_a]=[9.09, 11.11]\,M$, white solid geodesic arc over $\pm 0.5\,T_r$, dotted $r_{\rm cut}=2.5\,M$, white $r_{\rm H}$).  "
            r"Bottom: zoom $\pm 2.8\,r_{\rm H}$ around BH2 (white $r_{\rm H}$, cyan dashed $r_s$, white arrow $\hat{\mathbf{v}}_2$).",
            fontsize=7.8, color="#333333",
        )
        out3 = fig_dir / "ecc01_waves_2d.png"
        fig3.savefig(out3, dpi=300)
        plt.close(fig3)
        saved_paths.append(out3)
        print(f"Saved eccentric 2D wave figure: {out3}")

    if not args.no_copy and args.artifact_dir is not None:
        args.artifact_dir.mkdir(parents=True, exist_ok=True)
        for p in saved_paths:
            dst = args.artifact_dir / p.name
            shutil.copy2(p, dst)
            print(f"Copied to artifact dir: {dst}")

    print("ECC01_METRICS_JSON=" + json.dumps(metrics))


if __name__ == "__main__":
    main()
