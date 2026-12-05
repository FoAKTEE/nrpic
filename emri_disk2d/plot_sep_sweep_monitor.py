#!/usr/bin/env python3
"""Live diagnostic monitor figure for the 8x1-GPU M/4 separation sweep (Q=1e3, 1e4)."""

import argparse
import json
import math
import shutil
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import Circle
import numpy as np

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d")
SEP_DIR = RUN_ROOT / "sep_sweep_Q1e3_Q1e4_M4"
WAVE1_DIR = RUN_ROOT / "prod1000_wave1_nu01"
DEFAULT_ART_DIR = Path(
    "/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/cb61b2ca-66b8-4418-afbe-69cf81b9fb49"
)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
sys.path.insert(0, str(WT_ROOT / "athenak/vis/python"))

import bin_convert  # noqa: E402
import czstyle as cz  # noqa: E402

H_OVER_R = 0.07
R_CUT = 2.5

# History columns in emri_disk.user.hst (22 columns)
COL_TIME = 0
COL_DT = 1
COL_TGRAV_TOT = 8
COL_TGRAV_CUT = 11
COL_WMAX = 16
COL_NCFLR = 17
COL_NMB = 18
COL_X2 = 19
COL_Y2 = 20

SEP_COLORS = {
    10.0: "#333333",
    15.0: cz.PAL["blue"],
    25.0: cz.PAL["green"],
    40.0: cz.PAL["orange"],
    60.0: cz.PAL["red"],
}


def omega_orb(r_orb: float, m_tot: float = 1.0) -> float:
    return math.sqrt(m_tot) * (r_orb ** (-1.5))


def t_orb(r_orb: float, m_tot: float = 1.0) -> float:
    return 2.0 * math.pi / omega_orb(r_orb, m_tot)


def gamma0_ttw(q: float, r_orb: float) -> float:
    return ((q / H_OVER_R) ** 2) * r_orb


def orbit_pos_analytic(t: float, q: float, r_orb: float) -> tuple[float, float]:
    r2 = r_orb / (1.0 + q)
    phi = omega_orb(r_orb) * t
    return r2 * math.cos(phi), r2 * math.sin(phi)


def read_hst_safe(path: Path) -> np.ndarray | None:
    if not path.exists():
        return None
    rows = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < 22:
                continue
            try:
                vals = [float(x) for x in parts[:22]]
            except ValueError:
                continue
            rows.append(vals)
    if not rows:
        return None
    arr = np.asarray(rows, dtype=np.float64)
    # Keep monotonic increasing time across restarts
    order = np.argsort(arr[:, COL_TIME], kind="mergesort")
    arr = arr[order]
    keep = np.ones(len(arr), dtype=bool)
    keep[:-1] = np.diff(arr[:, COL_TIME]) > 0.0
    return arr[keep]


def smooth_orbits(t_orbs: np.ndarray, y: np.ndarray, win_orbs: float = 5.0) -> np.ndarray:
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
    padded = np.pad(y, (half, half), mode="edge")
    kernel = np.ones(w, dtype=np.float64) / w
    return np.convolve(padded, kernel, mode="valid")


def load_bin(case_dir: Path, target_orbit: int | None) -> tuple[dict | None, Path | None]:
    bin_dir = case_dir / "bin"
    if not bin_dir.exists():
        return None, None
    files = sorted(bin_dir.glob("emri_disk.mhd_w.*.bin"))
    if not files:
        return None, None

    candidates: list[Path] = []
    if target_orbit is not None:
        idx = int(round(target_orbit / 10.0))
        exact = bin_dir / f"emri_disk.mhd_w.{idx:05d}.bin"
        if exact.exists():
            candidates.append(exact)
    for p in reversed(files):
        if p not in candidates:
            candidates.append(p)

    for p in candidates:
        try:
            if p.stat().st_size < 1024:
                continue
            data = bin_convert.read_binary(str(p))
            if "mb_data" in data and "dens" in data["mb_data"] and data["n_mbs"] > 0:
                return data, p
        except Exception:
            continue
    return None, None


def bh2_pos_for_snapshot(
    hst: np.ndarray | None, snap_time: float, q: float, r_orb: float
) -> tuple[float, float]:
    if hst is not None and len(hst) >= 2:
        t_hst = hst[:, COL_TIME]
        if t_hst[0] <= snap_time <= t_hst[-1]:
            x2 = float(np.interp(snap_time, t_hst, hst[:, COL_X2]))
            y2 = float(np.interp(snap_time, t_hst, hst[:, COL_Y2]))
            return x2, y2
    return orbit_pos_analytic(snap_time, q, r_orb)


def plot_sigma_panel(
    ax: plt.Axes,
    case: dict,
    hst: np.ndarray | None,
    snap: dict | None,
    cmap,
    norm: LogNorm,
    show_x: bool,
    show_y: bool,
):
    r_orb = float(case["r_orb"])
    q = float(case["q"])
    q_label = "10^3" if int(round(case["Q"])) == 1000 else "10^4"
    t_orb_case = float(case["t_orb"])
    r_hill = float(case["r_hill"])
    half = 2.2 * r_orb

    ax.set_aspect("equal")
    ax.set_xlim(-half, half)
    ax.set_ylim(-half, half)
    ax.set_facecolor("#12081b")

    if snap is not None:
        t_snap = float(snap["time"])
        orb_snap = t_snap / t_orb_case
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

        x2_pos, y2_pos = bh2_pos_for_snapshot(hst, t_snap, q, r_orb)
        ax.add_patch(
            Circle((x2_pos, y2_pos), r_hill, fill=False, ec="w", ls="-", lw=0.9, alpha=0.9)
        )
        ax.plot(x2_pos, y2_pos, marker="+", color="w", ms=5.0, mew=0.9)
        title_str = rf"$Q={q_label},\;r_{{\rm orb}}={int(r_orb)}\,M\;({orb_snap:.0f}\,T_{{\rm orb}})$"
    else:
        orb_hst = float(hst[-1, COL_TIME] / t_orb_case) if hst is not None else 0.0
        ax.text(
            0.0,
            0.0,
            f"Awaiting first bin\n($t={orb_hst:.2f}\\,T_{{\\rm orb}}$)",
            color="w",
            ha="center",
            va="center",
            fontsize=8.5,
        )
        title_str = rf"$Q={q_label},\;r_{{\rm orb}}={int(r_orb)}\,M\;({orb_hst:.1f}\,T_{{\rm orb}})$"

    ax.add_patch(Circle((0.0, 0.0), r_orb, fill=False, ec="w", ls="--", lw=0.75, alpha=0.6))
    ax.add_patch(Circle((0.0, 0.0), R_CUT, fill=False, ec="w", ls=":", lw=0.75, alpha=0.7))

    tick_lim = 1.5 * r_orb
    ticks = [-tick_lim, 0.0, tick_lim]
    fmt = mpl.ticker.FuncFormatter(lambda v, _: "0" if abs(v) < 1e-9 else f"{v:g}")
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    if show_x:
        ax.set_xlabel(r"$x\,[M]$", labelpad=2)
    if show_y:
        ax.set_ylabel(r"$y\,[M]$", labelpad=1)
    ax.set_title(title_str, fontsize=10.0, pad=4)


def plot_torque_panels(
    ax_ts: plt.Axes,
    ax_scale: plt.Axes,
    cases: list[dict],
    hst_map: dict[str, np.ndarray | None],
):
    # Include Wave 1 r_orb=10 M baselines (cap at 300 orbits for clean visual parity)
    baseline_specs = [
        ("W1_Q1000_nu01_M16", 1000.0, 10.0, WAVE1_DIR / "W1_Q1000_nu01_M16" / "emri_disk.user.hst"),
        ("W1_Q1e4_nu01_M16", 10000.0, 10.0, WAVE1_DIR / "W1_Q1e4_nu01_M16" / "emri_disk.user.hst"),
    ]
    all_series = []
    for name, q_val, r_orb, path in baseline_specs:
        arr = read_hst_safe(path)
        if arr is not None:
            torb = t_orb(r_orb)
            orbs = arr[:, COL_TIME] / torb
            mask = orbs <= 300.0
            if np.any(mask):
                all_series.append((name, q_val, r_orb, arr[mask], True))

    for case in cases:
        arr = hst_map.get(case["name"])
        if arr is not None and len(arr) >= 2:
            all_series.append((case["name"], float(case["Q"]), float(case["r_orb"]), arr, False))

    scaling_pts: dict[float, list[tuple[float, float, float, float]]] = {1000.0: [], 10000.0: []}
    max_orb_seen = 10.0

    for name, q_val, r_orb, arr, is_base in all_series:
        torb = t_orb(r_orb)
        orbs = arr[:, COL_TIME] / torb
        g0 = gamma0_ttw(1.0 / q_val, r_orb)
        tnorm = arr[:, COL_TGRAV_CUT] / g0
        max_orb_seen = max(max_orb_seen, float(orbs[-1]))

        color = SEP_COLORS.get(r_orb, "#555555")
        ls = "-" if int(round(q_val)) == 1000 else "--"
        win = min(5.0, max(0.5, 0.25 * float(orbs[-1])))
        sm = smooth_orbits(orbs, tnorm, win_orbs=win)

        q_lbl = "10^3" if int(round(q_val)) == 1000 else "10^4"
        tag = f"r={int(r_orb)}" + (" (W1 M/16)" if is_base else "")
        lbl = rf"$Q={q_lbl},\;r_{{\rm orb}}={int(r_orb)}\,M$" + (" (W1)" if is_base else "")
        lw = 1.2 if is_base else 1.55
        alpha = 0.75 if is_base else 0.95

        if not is_base:
            ax_ts.plot(orbs, tnorm, color=color, ls=ls, lw=0.45, alpha=0.18)
        ax_ts.plot(orbs, sm, color=color, ls=ls, lw=lw, alpha=alpha, label=lbl)

        # Late-time scaling window: avoid t < 1 T_orb ramp; prefer [0.5*tmax, tmax] or [200, 300]
        if orbs[-1] > 1.25:
            if orbs[-1] >= 120.0:
                wmask = orbs >= max(60.0, 0.5 * orbs[-1])
            else:
                wmask = orbs >= max(1.05, 0.4 * orbs[-1])
            if np.count_nonzero(wmask) >= 3:
                vals = tnorm[wmask]
                med = float(np.median(vals))
                p10 = float(np.percentile(vals, 10))
                p90 = float(np.percentile(vals, 90))
                scaling_pts[q_val].append((r_orb, med, med - p10, p90 - med))

    ax_ts.axhline(0.0, color="grey", lw=1.0, ls=":", alpha=0.7)
    ax_ts.set_xlim(0.0, min(305.0, max(25.0, 1.04 * max_orb_seen)))
    ax_ts.set_xlabel(r"$t / T_{\rm orb}$", labelpad=1)
    ax_ts.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax_ts.set_title(r"Cutoff gravitational torque evolution ($r > 2.5\,M$)", fontsize=10.5, pad=5)
    ax_ts.legend(loc="best", ncol=2, fontsize=7.5, frameon=False, handlelength=2.0)

    # Bottom-right: scaling vs orbital separation
    ax_scale.axhline(0.0, color="grey", lw=1.0, ls=":", alpha=0.7)
    style_q = {
        1000.0: dict(color=cz.PAL["blue"], marker="o", ls="-", mfc=cz.PAL["blue"], offset=0.98, label=r"$Q=10^3$ ($q=10^{-3}$)"),
        10000.0: dict(color=cz.PAL["red"], marker="s", ls="--", mfc="white", offset=1.02, label=r"$Q=10^4$ ($q=10^{-4}$)"),
    }
    for q_val, st in style_q.items():
        pts = sorted(scaling_pts[q_val], key=lambda item: item[0])
        if not pts:
            continue
        rs = np.array([p[0] for p in pts], dtype=np.float64)
        meds = np.array([p[1] for p in pts], dtype=np.float64)
        elo = np.array([p[2] for p in pts], dtype=np.float64)
        ehi = np.array([p[3] for p in pts], dtype=np.float64)
        ax_scale.errorbar(
            rs * st["offset"],
            meds,
            yerr=[elo, ehi],
            color=st["color"],
            marker=st["marker"],
            mfc=st["mfc"],
            mec=st["color"],
            ls=st["ls"],
            lw=1.5,
            ms=6.0,
            capsize=3.0,
            label=st["label"],
        )

    ax_scale.set_xscale("log")
    seps = [10, 15, 25, 40, 60]
    ax_scale.set_xticks(seps)
    ax_scale.get_xaxis().set_major_formatter(mpl.ticker.ScalarFormatter())
    ax_scale.get_xaxis().set_minor_formatter(mpl.ticker.NullFormatter())
    ax_scale.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax_scale.set_xlim(8.5, 72.0)
    ax_scale.set_xlabel(r"$r_{\rm orb}\,[M]$", labelpad=1)
    ax_scale.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax_scale.set_title(r"Late-time torque vs. separation ($10\,M$ W1 ref + sweep)", fontsize=10.5, pad=5)
    ax_scale.legend(loc="best", ncol=1, fontsize=8.5, frameon=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orbit", type=int, default=None, help="Target orbit multiple of 10 (e.g. 20)")
    ap.add_argument("--out", type=Path, default=None, help="Explicit output PNG path")
    ap.add_argument("--artifact-dir", type=Path, default=DEFAULT_ART_DIR)
    ap.add_argument("--no-copy", action="store_true")
    args = ap.parse_args()

    manifest_path = SEP_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    cases = manifest["cases"]

    hst_map: dict[str, np.ndarray | None] = {}
    snaps: dict[str, dict | None] = {}
    max_orb = 0.0
    for case in cases:
        cdir = Path(case["dir"])
        hst = read_hst_safe(cdir / "emri_disk.user.hst")
        hst_map[case["name"]] = hst
        if hst is not None:
            max_orb = max(max_orb, float(hst[-1, COL_TIME] / float(case["t_orb"])))
        snap, _ = load_bin(cdir, args.orbit)
        snaps[case["name"]] = snap

    cz.use_style()
    fig = plt.figure(figsize=(14.4, 11.2))
    outer = gridspec.GridSpec(
        2, 1, figure=fig, height_ratios=[1.55, 1.0], hspace=0.28,
        left=0.06, right=0.92, top=0.94, bottom=0.06,
    )
    top_gs = gridspec.GridSpecFromSubplotSpec(2, 4, subplot_spec=outer[0], wspace=0.22, hspace=0.24)
    bot_gs = gridspec.GridSpecFromSubplotSpec(1, 2, subplot_spec=outer[1], wspace=0.22)

    cmap = cz.CMAP["dens"]
    norm = LogNorm(vmin=2e-2, vmax=4.0)

    # Row 0: Q=1000 (indices 0..3), Row 1: Q=10000 (indices 4..7)
    for row in range(2):
        for col in range(4):
            case = cases[row * 4 + col]
            ax = fig.add_subplot(top_gs[row, col])
            plot_sigma_panel(
                ax,
                case,
                hst_map[case["name"]],
                snaps[case["name"]],
                cmap,
                norm,
                show_x=(row == 1),
                show_y=(col == 0),
            )

    # Colorbar alongside top 2x4 block
    ax_tr = fig.axes[3]
    ax_br = fig.axes[7]
    pos_tr = ax_tr.get_position()
    pos_br = ax_br.get_position()
    cax = fig.add_axes([pos_tr.x1 + 0.012, pos_br.y0, 0.014, pos_tr.y1 - pos_br.y0])
    sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label(r"$\Sigma$", rotation=0, labelpad=10)
    cz.no_minor_labels(cax, "y")

    ax_ts = fig.add_subplot(bot_gs[0, 0])
    ax_scale = fig.add_subplot(bot_gs[0, 1])
    plot_torque_panels(ax_ts, ax_scale, cases, hst_map)

    tag = f"{args.orbit:04d}" if args.orbit is not None else f"{int(round(max_orb)):04d}"
    fig_dir = WT_ROOT / "figures" / "live_sep_sweep"
    fig_dir.mkdir(parents=True, exist_ok=True)
    out_path = args.out if args.out is not None else (fig_dir / f"sep_sweep_M4_orb_{tag}.png")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig.savefig(out_path, dpi=220)
    plt.close(fig)
    print(f"Saved monitor figure: {out_path}")

    if not args.no_copy and args.artifact_dir is not None:
        args.artifact_dir.mkdir(parents=True, exist_ok=True)
        art_dst = args.artifact_dir / out_path.name
        shutil.copy2(out_path, art_dst)
        print(f"Copied monitor figure to artifact dir: {art_dst}")


if __name__ == "__main__":
    main()
