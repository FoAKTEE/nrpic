#!/usr/bin/env python3
"""Diagnostic plots for the 12-run Q=1e3, 1e4 sink convergence study (r_orb = 10 M).

Produces two publication-style figures (cz-figure-style):
  1. sink_study_torques.png:
       2x2 (Q=1e3 left, Q=1e4 right):
       - Top: Mdot_2 / Mdot_0 (solid) and f_2 = Mdot_2 / (Mdot_1 + Mdot_2) (dashed, twin or stacked)
       - Bottom: Gravitational torque (T_grav_cut/Gamma_0 solid, T_newt_cut/Gamma_0 dashed)
                 + Newtonian excess accretion torque (T_acc_exc_newt/Gamma_0 dotted)
  2. sink_study_radprof.png:
       2x2 (Q=1e3 left, Q=1e4 right):
       - Top: Time-averaged radial angular momentum fluxes (Jdot_adv, Jdot_visc,
              -Jdot_grav_cum, -Jdot_sink_cum, and conserved sum Jdot_net) / Jdot_0
       - Bottom: Mdot(r) / Mdot_0 and differential torque density dT_grav/dr (GR & Newt)
"""

import argparse
import json
import math
import shutil
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d")
STUDY_DIR = RUN_ROOT / "sink_study_Q1e3_Q1e4_r10"
DEFAULT_ART_DIR = Path(
    "/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/b2991c8d-90ca-4816-b43a-a3e1210e1a8a"
)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
import czstyle as cz  # noqa: E402

H_OVER_R = 0.07

CASE_STYLE = {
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
    blocks: list[tuple[float, np.ndarray]] = []
    cur_orb = None
    cur_rows = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("# time="):
                if cur_rows and cur_orb is not None:
                    blocks.append((cur_orb, np.asarray(cur_rows, dtype=np.float64)))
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
                vals = [float(x) for x in parts[:16]]
            except ValueError:
                continue
            if all(math.isfinite(v) for v in vals):
                cur_rows.append(vals)
    if cur_rows and cur_orb is not None:
        blocks.append((cur_orb, np.asarray(cur_rows, dtype=np.float64)))
    return blocks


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
    padded = np.pad(y, (half, half), mode="edge")
    return np.convolve(padded, np.ones(w, dtype=np.float64) / w, mode="valid")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact-dir", type=Path, default=DEFAULT_ART_DIR)
    ap.add_argument("--no-copy", action="store_true")
    args = ap.parse_args()

    manifest = json.loads((STUDY_DIR / "manifest.json").read_text())
    cases = manifest["cases"]
    t_orb = float(manifest["t_orb"])
    r_orb = float(manifest["r_orb"])
    omega_orb = r_orb ** (-1.5)

    sink_data: dict[str, np.ndarray | None] = {}
    user_data: dict[str, np.ndarray | None] = {}
    rad_data: dict[str, list[tuple[float, np.ndarray]]] = {}
    metrics = {}

    for c in cases:
        cdir = Path(c["dir"])
        cname = c["name"]
        sarr = read_table_safe(cdir / "emri_disk.sink_diag.hst", 21)
        uarr = read_table_safe(cdir / "emri_disk.user.hst", 22)
        rblks = parse_radprof_blocks(cdir / "emri_disk.radprof.dat")
        sink_data[cname] = sarr
        user_data[cname] = uarr
        rad_data[cname] = rblks

        if sarr is not None and len(sarr) >= 1:
            orbs = sarr[:, 0] / t_orb
            g0 = gamma0_ttw(float(c["q"]), r_orb)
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
                "stage": c["stage"],
                "Q": c["Q"],
                "mode": c["sink_2_mode_label"],
                "rs_over_rh": c["rs_over_rhill"],
                "rate": c["sink_2_rate"],
                "bh2_level": c["bh2_level"],
                "done": (cdir / ".done").exists(),
                "orb": tmax,
                "n_radprof": len(rblks),
                "Mdot1": m1,
                "Mdot2": m2,
                "Mdot2_over_M0": m2 / mdot0,
                "f2": f2,
                "T_grav_cut_G0": float(np.median(sarr[wmask, 5]) / g0),
                "T_newt_cut_G0": float(np.median(sarr[wmask, 7]) / g0),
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
    fig1, axes1 = plt.subplots(2, 2, figsize=(11.5, 7.6), sharex="col")
    fig1.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.08, wspace=0.22, hspace=0.14)

    for col_idx, (q_val, q_tex) in enumerate([(1000.0, r"10^3"), (10000.0, r"10^4")]):
        ax_m = axes1[0, col_idx]
        ax_t = axes1[1, col_idx]
        q_cases = [c for c in cases if int(round(c["Q"])) == int(round(q_val))]
        g0 = gamma0_ttw(1.0 / q_val, r_orb)
        max_o = 2.0

        for c in q_cases:
            cname = c["name"]
            sarr = sink_data.get(cname)
            if sarr is None or len(sarr) < 2:
                continue
            orbs = sarr[:, 0] / t_orb
            max_o = max(max_o, float(orbs[-1]))
            st = CASE_STYLE[cname]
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
                t_acc_exc = smooth_orbits(orbs, sarr[:, 14] / g0, win_orbs=win)
                ax_t.plot(orbs, t_acc_exc, color=st["color"], ls=":", lw=1.25, alpha=0.9)

        ax_m.axhline(1.0, color="grey", ls=":", lw=1.0, alpha=0.6)
        ax_m.set_title(rf"$Q = {q_tex}$ ($r_{{\rm orb}} = 10\,M$, $M/16$–$M/32$)", fontsize=11.0, pad=5)
        if col_idx == 0:
            ax_m.set_ylabel(r"$\dot{M}_2 / \dot{M}_0$")
        ax_m.set_xlim(0.0, max(10.0, 1.04 * max_o))
        if ax_m.get_legend_handles_labels()[0]:
            ax_m.legend(loc="best", ncol=2, fontsize=7.5, frameon=False)

        ax_t.axhline(0.0, color="grey", ls=":", lw=1.0, alpha=0.7)
        ax_t.set_xlabel(r"$t / T_{\rm orb}$", labelpad=1)
        if col_idx == 0:
            ax_t.set_ylabel(r"Torque $/ \Gamma_0$")
        # Style guide note inside torque panel
        ax_t.text(
            0.02, 0.04,
            r"solid: $T_{\rm grav,cut}$ (GR)  |  dashed: $T_{\rm newt,cut}$  |  dotted: $\delta T_{\rm acc,newt}$",
            transform=ax_t.transAxes, fontsize=7.3, color="#333333",
        )
        if ax_t.get_legend_handles_labels()[0]:
            ax_t.legend(loc="best", ncol=2, fontsize=7.3, frameon=False)

    out1 = fig_dir / "sink_study_torques.png"
    fig1.savefig(out1, dpi=220)
    plt.close(fig1)
    print(f"Saved sink torque figure: {out1}")

    # ------------------------------------------------------------------
    # Figure 2: Radial Angular Momentum Flux Profiles (adv, visc, grav, sink, net)
    # ------------------------------------------------------------------
    fig2, axes2 = plt.subplots(2, 2, figsize=(11.5, 7.6), sharex="col")
    fig2.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.08, wspace=0.22, hspace=0.14)

    for col_idx, (q_val, q_tex) in enumerate([(1000.0, r"10^3"), (10000.0, r"10^4")]):
        ax_j = axes2[0, col_idx]
        ax_d = axes2[1, col_idx]
        q_cases = [c for c in cases if int(round(c["Q"])) == int(round(q_val))]

        # Pick fiducial standard-sink case (or first available with radprof blocks) for Jdot decomposition
        fid_order = (
            ["SK02_Q1000_r05_g5_M16", "SK01_Q1000_r05_g05_M16", "SK03_Q1000_r05_g20_M16"]
            if int(round(q_val)) == 1000
            else ["SK04_Q1e4_r05_g5_M16", "SK11_Q1e4_r05_g5_M32", "SK08_Q1e4_r05_g20_M16"]
        )
        fid_case = None
        for fn in fid_order:
            if rad_data.get(fn):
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
            j0 = float(fid_case["mdot0_target"]) * (r_orb ** 2) * omega_orb
            j_adv = prof[:, 4] / j0
            j_visc = prof[:, 6] / j0
            j_grav = -prof[:, 12] / j0
            j_sink = -prof[:, 14] / j0
            j_net = j_adv + j_visc + j_grav + j_sink

            ax_j.plot(r_mid / r_orb, j_adv,  color=cz.PAL["blue"],   ls="--", lw=1.4, label=r"$\dot{J}_{\rm adv}$")
            ax_j.plot(r_mid / r_orb, j_visc, color=cz.PAL["red"],    ls=":",  lw=1.5, label=r"$\dot{J}_{\rm visc}$")
            ax_j.plot(r_mid / r_orb, j_grav, color=cz.PAL["green"],  ls="-.", lw=1.4, label=r"$-\dot{J}_{\rm grav}(<r)$")
            if fid_case["sink_2_enable"]:
                ax_j.plot(r_mid / r_orb, j_sink, color=cz.PAL["orange"], ls=":", lw=1.3, label=r"$-\dot{J}_{\rm sink}(<r)$")
            ax_j.plot(r_mid / r_orb, j_net,  color="#111111",        ls="-",  lw=1.8, label=r"$\dot{J}_{\rm net}$ (sum)")
            ax_j.axvline(1.0, color="grey", ls="--", lw=0.9, alpha=0.6)
            ax_j.axhline(0.0, color="grey", ls=":", lw=0.9, alpha=0.6)
            tag_parts = fid_case["name"].split("_")[2:4]
            ax_j.set_title(
                rf"$Q={q_tex}$ radial $\dot{{J}}(r)$ ({', '.join(tag_parts)}, $\bar{{t}}={tmax:.0f}\,T_{{\rm orb}}$)",
                fontsize=10.5, pad=5,
            )
            ax_j.legend(loc="best", ncol=2, fontsize=7.8, frameon=False)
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
            st = CASE_STYLE[c["name"]]
            mdot_r = prof[:, 3] / float(c["mdot0_target"])
            ax_d.plot(r_mid / r_orb, mdot_r, color=st["color"], ls="-", lw=1.45, label=st["label"])

        ax_d.axvline(1.0, color="grey", ls="--", lw=0.9, alpha=0.6)
        ax_d.axhline(1.0, color="grey", ls=":", lw=0.9, alpha=0.6)
        ax_d.set_xscale("log")
        ax_d.set_xlim(0.22, 9.0)
        ax_d.set_xticks([0.3, 0.5, 1.0, 2.0, 4.0, 8.0])
        ax_d.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax_d.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
        ax_d.set_xlabel(r"$r / r_{\rm orb}$", labelpad=1)
        if col_idx == 0:
            ax_d.set_ylabel(r"$\dot{M}(r) / \dot{M}_0$")
        if ax_d.get_legend_handles_labels()[0]:
            ax_d.legend(loc="best", ncol=2, fontsize=7.3, frameon=False)
        ax_j.set_xscale("log")
        ax_j.set_xlim(0.22, 9.0)
        ax_j.set_xticks([0.3, 0.5, 1.0, 2.0, 4.0, 8.0])
        ax_j.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())

    out2 = fig_dir / "sink_study_radprof.png"
    fig2.savefig(out2, dpi=220)
    plt.close(fig2)
    print(f"Saved radial Jdot figure: {out2}")

    if not args.no_copy and args.artifact_dir is not None:
        args.artifact_dir.mkdir(parents=True, exist_ok=True)
        for p in (out1, out2):
            dst = args.artifact_dir / p.name
            shutil.copy2(p, dst)
            print(f"Copied to artifact dir: {dst}")

    print("SINK_METRICS_JSON=" + json.dumps(metrics))


if __name__ == "__main__":
    main()
