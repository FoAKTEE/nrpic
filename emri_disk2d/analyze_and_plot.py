#!/usr/bin/env python3
"""
Full physics & numerical diagnostics analysis and Cyclic Zoom publication figure suite
for 2D equatorial relativistic EMRI-disk simulations (AthenaK DynGRMHD + dynamic AMR).

Outputs:
  - $WT/emri_disk2d/diagnostics_summary.json
  - $WT/figures/fig1_2d_density_mosaic.{png,pdf}
  - $WT/figures/fig1b_evolution_200orb.{png,pdf}
  - $WT/figures/fig2_amr_and_zooms.{png,pdf}
  - $WT/figures/fig3_radial_profiles_and_gap.{png,pdf}
  - $WT/figures/fig4_physics_torques_and_accretion.{png,pdf}
  - $WT/figures/fig5_numerical_diagnostics.{png,pdf}
  - $WT/figures/fig6_gpu_scaling_and_500orb_budget.{png,pdf}
"""

import json
import math
import re
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, TwoSlopeNorm
from matplotlib.patches import Circle, Rectangle
from matplotlib.ticker import NullFormatter, ScalarFormatter

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d")
PILOT_DIR = RUN_ROOT / "pilot_8x1gpu_visc01_rcut25_200orb"
SCALE_DIR = RUN_ROOT / "scaling_8gpu"
FIG_DIR = WT_ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
sys.path.insert(0, str(WT_ROOT / "athenak/vis/python"))

import czstyle as cz
import bin_convert

cz.use_style()

R_ORB = 10.0
OMEGA_ORB = R_ORB ** (-1.5)
T_ORB = 2.0 * math.pi / OMEGA_ORB
H_OVER_R = 0.07
GAMMA_AD = 5.0 / 3.0


def gamma0_ttw(q: float) -> float:
    """Linear Type-I torque normalization Gamma_0 = (q/h)^2 * Sigma_0 * r_p^4 * Omega_p^2."""
    if q <= 0.0:
        return 0.0
    sigma0 = 1.0
    return ((q / H_OVER_R) ** 2) * sigma0 * (R_ORB ** 4) * (OMEGA_ORB ** 2)


def read_hst(path: Path):
    cols = []
    rows = []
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
            rows.append([float(x) for x in s.split()])
    arr = np.asarray(rows, dtype=np.float64)
    col_map = {c: arr[:, i] for i, c in enumerate(cols)}
    return cols, col_map, arr


def smooth_orbits(t_orb_arr, y, win_orbits=2.0):
    """Integer-orbit boxcar moving average with full-window trailing/leading edges (zero phase bias)."""
    n = len(y)
    if n < 5:
        return y.copy()
    dt = np.median(np.diff(t_orb_arr))
    w = max(1, int(round(win_orbits / max(dt, 1e-6))))
    if w <= 1 or w >= n:
        return y.copy()
    cs = np.concatenate(([0.0], np.cumsum(y, dtype=np.float64)))
    out = np.empty(n, dtype=np.float64)
    half_l = w // 2
    half_r = w - half_l
    for i in range(n):
        lo = i - half_l
        hi = i + half_r
        if lo < 0:
            lo = 0
            hi = min(n, w)
        elif hi > n:
            hi = n
            lo = max(0, n - w)
        out[i] = (cs[hi] - cs[lo]) / (hi - lo)
    return out


def orbit_pos(t: float, q: float, t_ramp_orbits: float = 1.0):
    t_ramp = t_ramp_orbits * T_ORB
    if q <= 0.0:
        f = 0.0
    elif t_ramp > 0.0:
        if t <= 0.0:
            f = 0.0
        elif t < t_ramp:
            xi = t / t_ramp
            x2 = xi * xi
            f = x2 * x2 * xi * (126.0 - 420.0 * xi + 540.0 * x2 - 315.0 * x2 * xi + 70.0 * x2 * x2)
        else:
            f = 1.0
    else:
        f = 1.0
    q_eff = q * f
    r1 = R_ORB * q_eff / (1.0 + q_eff)
    r2 = R_ORB / (1.0 + q_eff)
    phi = OMEGA_ORB * t
    cp, sp = math.cos(phi), math.sin(phi)
    return (-r1 * cp, -r1 * sp), (r2 * cp, r2 * sp), 1.0 / (1.0 + q_eff)


def latest_bin(rdir: Path, prefix: str = "mhd_w") -> Path:
    files = sorted((rdir / "bin").glob(f"emri_disk.{prefix}.*.bin"))
    if not files:
        raise FileNotFoundError(f"No {prefix} bin files in {rdir / 'bin'}")
    return files[-1]


def list_bins(rdir: Path, prefix: str = "mhd_w") -> list[Path]:
    return sorted((rdir / "bin").glob(f"emri_disk.{prefix}.*.bin"))


def plot_amr_field(ax, data, var, xlim, ylim, *, norm=None, cmap=None, vmin=None, vmax=None,
                   draw_blocks=False, block_lw=0.45, block_alpha=0.55, transform_fn=None):
    nx1 = data["nx1_mb"]
    nx2 = data["nx2_mb"]
    geom = data["mb_geometry"]
    logi = data["mb_logical"]
    vals = data["mb_data"][var]
    lev_colors = {
        0: "#B0B0B0",
        1: "#7F7F7F",
        2: cz.PAL["green"],
        3: cz.PAL["yellow"],
        4: cz.PAL["blue"],
        5: cz.PAL["red"],
        6: "#FFFFFF",
    }
    im = None
    for m in range(data["n_mbs"]):
        x0, x1, y0, y1, _, _ = geom[m]
        if x1 < xlim[0] or x0 > xlim[1] or y1 < ylim[0] or y0 > ylim[1]:
            continue
        xe = np.linspace(x0, x1, nx1 + 1)
        ye = np.linspace(y0, y1, nx2 + 1)
        arr = vals[m][0]
        if transform_fn is not None:
            dx1 = (x1 - x0) / nx1
            dx2 = (y1 - y0) / nx2
            xc = x0 + (np.arange(nx1) + 0.5) * dx1
            yc = y0 + (np.arange(nx2) + 0.5) * dx2
            X, Y = np.meshgrid(xc, yc)
            arr = transform_fn(arr, X, Y)
        if norm is not None and isinstance(norm, LogNorm):
            arr = np.maximum(arr, norm.vmin)
        im = ax.pcolormesh(xe, ye, arr, cmap=cmap, norm=norm, vmin=vmin, vmax=vmax,
                           shading="flat", rasterized=True)
        if draw_blocks:
            lev = int(logi[m, 3])
            col = lev_colors.get(lev, "#FFFFFF")
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                                   fill=False, edgecolor=col, lw=block_lw, alpha=block_alpha))
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal")
    return im


def radial_profile(data, r_edges):
    nx1 = data["nx1_mb"]
    nx2 = data["nx2_mb"]
    geom = data["mb_geometry"]
    dens = data["mb_data"]["dens"]
    press = data["mb_data"]["press"]
    vx = data["mb_data"]["velx"]
    vy = data["mb_data"]["vely"]
    nb = len(r_edges) - 1
    w_sum = np.zeros(nb)
    rho_sum = np.zeros(nb)
    hr_sum = np.zeros(nb)
    vr_sum = np.zeros(nb)
    for m in range(data["n_mbs"]):
        x0, x1, y0, y1, _, _ = geom[m]
        dx1 = (x1 - x0) / nx1
        dx2 = (y1 - y0) / nx2
        xc = x0 + (np.arange(nx1) + 0.5) * dx1
        yc = y0 + (np.arange(nx2) + 0.5) * dx2
        X, Y = np.meshgrid(xc, yc)
        R = np.hypot(X, Y)
        dA = dx1 * dx2
        rho = dens[m][0]
        pr = press[m][0]
        ux = vx[m][0]
        uy = vy[m][0]
        h_ent = 1.0 + (GAMMA_AD / (GAMMA_AD - 1.0)) * (pr / np.maximum(rho, 1e-30))
        cs = np.sqrt(GAMMA_AD * pr / np.maximum(rho * h_ent, 1e-30))
        vK = np.sqrt(1.0 / np.sqrt(R * R + 1.0))
        hr = cs / vK
        ur = (X * ux + Y * uy) / np.maximum(R, 1e-12)
        idx = np.searchsorted(r_edges, R.ravel()) - 1
        valid = (idx >= 0) & (idx < nb)
        idx_v = idx[valid]
        r_v = rho.ravel()[valid]
        np.add.at(w_sum, idx_v, dA)
        np.add.at(rho_sum, idx_v, r_v * dA)
        np.add.at(hr_sum, idx_v, r_v * hr.ravel()[valid] * dA)
        np.add.at(vr_sum, idx_v, r_v * ur.ravel()[valid] * dA)
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    sig = rho_sum / np.maximum(w_sum, 1e-30)
    hr_prof = hr_sum / np.maximum(rho_sum, 1e-30)
    vr_prof = vr_sum / np.maximum(rho_sum, 1e-30)
    return r_mid, sig, hr_prof, vr_prof


def save_pair(fig, stem: str):
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300)
    fig.savefig(FIG_DIR / f"{stem}.pdf")
    plt.close(fig)
    print(f"Saved {FIG_DIR / stem}.{{png,pdf}}", flush=True)


def parse_stdout_perf(path: Path):
    txt = path.read_text()
    m_ct = re.search(r"cpu time used\s*=\s*([0-9.eE+-]+)", txt)
    m_zc = re.search(r"zone-cycles/cpu_second\s*=\s*([0-9.eE+-]+)", txt)
    m_cy = re.search(r"cycle=(\d+)", txt[::-1])
    cycles = [int(x) for x in re.findall(r"cycle=(\d+)", txt)]
    m_mb = re.search(r"Current number of MeshBlocks\s*=\s*(\d+)", txt)
    m_cr = re.search(r"(\d+)\s+MeshBlocks created,\s*(\d+)\s+deleted", txt)
    m_lb = re.search(r"load balancing efficiency\s*=\s*([0-9.eE+-]+)", txt)
    m_t0 = re.search(r"t0=([0-9.]+)\s+t1=([0-9.]+)", txt)
    wall = (float(m_t0.group(2)) - float(m_t0.group(1))) if m_t0 else (float(m_ct.group(1)) if m_ct else None)
    return {
        "cpu_time_s": float(m_ct.group(1)) if m_ct else None,
        "wall_time_s": wall,
        "zone_cycles_per_s": float(m_zc.group(1)) if m_zc else None,
        "final_cycle": max(cycles) if cycles else None,
        "final_nmb": int(m_mb.group(1)) if m_mb else None,
        "amr_created": int(m_cr.group(1)) if m_cr else None,
        "amr_deleted": int(m_cr.group(2)) if m_cr else None,
        "lb_eff": float(m_lb.group(1)) if m_lb else None,
        "clean_tlim": ("Terminating on time limit" in txt) or ("Terminating because simulation time reached tlim" in txt),
    }


def parse_peak_vram(path: Path):
    if not path.exists():
        return None
    vals = []
    with open(path, "r") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split(",")
            if len(parts) >= 3:
                try:
                    vals.append(int(parts[2].strip()))
                except ValueError:
                    pass
    return max(vals) if vals else None


def main():
    manifest = json.loads((PILOT_DIR / "manifest.json").read_text())
    cases_by_name = {c["name"]: c for c in manifest["cases"]}

    # Load all history files & stdout performance metrics
    hsts = {}
    summary = {"t_orb": T_ORB, "r_orb": R_ORB, "h_over_r": H_OVER_R, "stage5a_scaling": {}, "pilot_cases": {}}

    for name, meta in cases_by_name.items():
        rdir = Path(meta["dir"])
        _, cm, arr = read_hst(rdir / "emri_disk.user.hst")
        hsts[name] = cm
        perf = parse_stdout_perf(rdir / "stdout.log")
        vram = parse_peak_vram(rdir / "gpumem.csv")
        t_orb_arr = cm["time"] / T_ORB
        q = (1.0 / meta["Q"]) if meta["Q"] > 0 else 0.0
        g0 = gamma0_ttw(q)
        # Time average over second half of run
        half = t_orb_arr >= 0.5 * t_orb_arr[-1]
        tgrav_avg = float(np.mean(cm["T_grav_tot"][half]))
        tnewt_avg = float(np.mean(cm["T_newt_tot"][half]))
        tcut_avg = float(np.mean(cm["T_grav_cut"][half]))
        tin_avg = float(np.mean(cm["T_grav_in"][half]))
        tout_avg = float(np.mean(cm["T_grav_out"][half]))
        mdot1_avg = float(np.mean(cm["Mdot_bh1"][half]))
        mdot2_avg = float(np.mean(cm["Mdot_sink2"][half]))
        mdisk_rel = float((cm["M_disk"][-1] - cm["M_disk"][0]) / cm["M_disk"][0])
        lz_rel = float((cm["Lz_disk"][-1] - cm["Lz_disk"][0]) / cm["Lz_disk"][0])
        hr_end = float(cm["hr_num"][-1] / cm["M_disk"][-1])
        summary["pilot_cases"][name] = {
            "Q": meta["Q"],
            "q": q,
            "norbits_target": meta["norbits"],
            "norbits_reached": float(t_orb_arr[-1]),
            "bh_level": meta["bh_level"],
            "dx_min": meta["dx_min"],
            "r_hill": meta["r_hill"],
            "sink_2_enable": meta["sink_2_enable"],
            "gamma0_ttw": g0,
            "T_grav_avg": tgrav_avg,
            "T_newt_avg": tnewt_avg,
            "T_grav_over_T_newt": (tgrav_avg / tnewt_avg) if abs(tnewt_avg) > 1e-30 else None,
            "T_grav_over_gamma0": (tgrav_avg / g0) if g0 > 0 else None,
            "T_grav_cut_over_gamma0": (tcut_avg / g0) if g0 > 0 else None,
            "T_grav_cut_avg": tcut_avg,
            "T_grav_in_avg": tin_avg,
            "T_grav_out_avg": tout_avg,
            "Mdot_bh1_avg": mdot1_avg,
            "Mdot_sink2_avg": mdot2_avg,
            "M_disk_rel_change": mdisk_rel,
            "Lz_disk_rel_change": lz_rel,
            "H_over_R_final": hr_end,
            "rho_max_peak": float(np.max(cm["rho_max"])),
            "W_max_peak": float(np.max(cm["W_max"])),
            "ncell_flr_max": float(np.max(cm["ncell_flr"])),
            "nmb_min": float(np.min(cm["nmb_tot"])),
            "nmb_max": float(np.max(cm["nmb_tot"])),
            "peak_vram_MiB": vram,
            "perf": perf,
            "orbits_per_hr": (3600.0 * float(t_orb_arr[-1]) / perf["cpu_time_s"]) if perf["cpu_time_s"] else None,
        }

    # Parse Stage 5A scaling & 1-vs-8 GPU parity
    if (SCALE_DIR / "S_Q100_g1/stdout.log").exists():
        for g in (1, 2, 4, 8):
            sd = SCALE_DIR / f"S_Q100_g{g}"
            p = parse_stdout_perf(sd / "stdout.log")
            vram = parse_peak_vram(sd / "gpumem.csv")
            summary["stage5a_scaling"][f"g{g}"] = {
                "ngpus": g,
                "cpu_time_s": p["cpu_time_s"],
                "wall_time_s": p["wall_time_s"],
                "orbits_per_hr": (3600.0 / p["cpu_time_s"]) if p["cpu_time_s"] else None,
                "zone_cycles_per_s": p["zone_cycles_per_s"],
                "peak_vram_MiB": vram,
                "final_nmb": p["final_nmb"],
                "lb_eff": p["lb_eff"],
            }
        _, _, a1 = read_hst(SCALE_DIR / "S_Q100_g1/emri_disk.user.hst")
        _, _, a8 = read_hst(SCALE_DIR / "S_Q100_g8/emri_disk.user.hst")
        summary["stage5a_parity_1_vs_8"] = {
            "scaled_max_diff": float(np.max(np.abs(a1 - a8) / np.maximum(np.abs(a1), 1e-2))),
            "M_disk_rel_diff": float(np.max(np.abs(a1[:, 2] - a8[:, 2]) / np.abs(a1[:, 2]))),
            "T_grav_end_g1": float(a1[-1, 8]),
            "T_newt_end_g1": float(a1[-1, 12]),
            "T_grav_over_T_newt_end": float(a1[-1, 8] / a1[-1, 12]),
        }

    # Load final binary snapshots for radial profiles & 2D plots
    print("Loading binary snapshots...", flush=True)
    bin_final = {}
    for name, meta in cases_by_name.items():
        bin_final[name] = bin_convert.read_binary(str(latest_bin(Path(meta["dir"]), "mhd_w")))

    # Baseline radial profile from P0_single_bh_M4 at final time (for delta Sigma / Sigma_base)
    r_edges = np.geomspace(2.1, 110.0, 120)
    r_profs = {}
    for name, d in bin_final.items():
        r_profs[name] = radial_profile(d, r_edges)
    # Also t=0 pure power-law from P0
    d_p0_init = bin_convert.read_binary(str(list_bins(Path(cases_by_name["P0_single_bh_M4"]["dir"]), "mhd_w")[0]))
    r_profs["init_t0"] = radial_profile(d_p0_init, r_edges)

    r_mid_base, sig_base, _, _ = r_profs["P0_single_bh_M4"]

    # Record gap depths at r = r_orb in summary
    i_gap = (r_mid_base >= 8.5) & (r_mid_base <= 11.5)
    for name in ("P1_Q50_M4", "P2_Q100_M4", "P3_Q1000_M4", "P4_Q1e5_M4", "P5_Q100_sink_M4"):
        rm, sig, _, _ = r_profs[name]
        ratio = sig[i_gap] / np.maximum(sig_base[i_gap], 1e-30)
        summary["pilot_cases"][name]["gap_min_ratio_vs_q0"] = float(np.min(ratio))
        summary["pilot_cases"][name]["gap_mean_ratio_vs_q0"] = float(np.mean(ratio))

    # =====================================================================
    # FIGURE 1: 2D Density Mosaic at 200 orbits across Q = 50, 100, 1000, 1e5
    # =====================================================================
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.9))
    fig.subplots_adjust(left=0.075, right=0.90, top=0.94, bottom=0.065, wspace=0.36, hspace=0.26)

    mosaic_specs = [
        (axes[0, 0], "P1_Q50_M4",   r"$Q = 50$ ($t = 200\,T_{\rm orb}$)",   "log"),
        (axes[0, 1], "P2_Q100_M4",  r"$Q = 100$ ($t = 200\,T_{\rm orb}$)",  "log"),
        (axes[1, 0], "P3_Q1000_M4", r"$Q = 1000$ ($t = 200\,T_{\rm orb}$)", "log"),
        (axes[1, 1], "P4_Q1e5_M4",  r"$Q = 10^5$ ($t = 200\,T_{\rm orb}$)", "log"),
    ]
    for ax, cname, title, mode in mosaic_specs:
        d = bin_final[cname]
        q = summary["pilot_cases"][cname]["q"]
        r_hill = summary["pilot_cases"][cname]["r_hill"]
        (x1, y1), (x2, y2), m1 = orbit_pos(d["time"], q)
        im = plot_amr_field(ax, d, "dens", (-30, 30), (-30, 30),
                            norm=LogNorm(vmin=2e-2, vmax=4.0), cmap=cz.CMAP["dens"])
        cb = cz.side_colorbar(fig, ax, im, label=r"$\Sigma$", size="4%", pad=0.05)
        cb.minorticks_on()
        # Orbit circle, primary horizon, Hill sphere
        ax.add_patch(Circle((0, 0), R_ORB, fill=False, ec="white", lw=0.6, ls=":", alpha=0.6))
        ax.add_patch(Circle((x1, y1), 2.0 * m1, fill=True, fc="black", ec="white", lw=0.9, zorder=5))
        if r_hill > 0.3:
            ax.add_patch(Circle((x2, y2), r_hill, fill=False, ec="cyan", lw=1.0, ls="--", zorder=6))
        else:
            ax.plot(x2, y2, "o", mfc="none", mec="cyan", ms=6, mew=1.2, zorder=6)
        ax.set_xticks([-20, -10, 0, 10, 20])
        ax.set_yticks([-20, -10, 0, 10, 20])
        ax.set_xlabel(r"$x / M$")
        ax.set_ylabel(r"$y / M$")
        ax.set_title(title)
    save_pair(fig, "fig1_2d_density_mosaic")

    # =====================================================================
    # FIGURE 1B: 200-Orbit Evolution Sequence for Q = 100 (and Q = 50 comparison)
    # =====================================================================
    q100_bins = list_bins(Path(cases_by_name["P2_Q100_M4"]["dir"]), "mhd_w")
    target_orbs = [0, 20, 50, 100, 150, 200]
    chosen_bins = []
    for torb_t in target_orbs:
        best = min(q100_bins, key=lambda p: abs(bin_convert.read_binary(str(p))["time"] / T_ORB - torb_t))
        chosen_bins.append((torb_t, bin_convert.read_binary(str(best))))

    fig, axes = plt.subplots(2, 3, figsize=(11.6, 7.6))
    fig.subplots_adjust(left=0.06, right=0.91, top=0.93, bottom=0.08, wspace=0.14, hspace=0.24)
    im_ev = None
    for idx_p, (ax, (torb_t, d)) in enumerate(zip(axes.ravel(), chosen_bins)):
        q = 0.01
        r_hill = cases_by_name["P2_Q100_M4"]["r_hill"]
        (x1, y1), (x2, y2), m1 = orbit_pos(d["time"], q)
        im_ev = plot_amr_field(ax, d, "dens", (-28, 28), (-28, 28),
                               norm=LogNorm(vmin=3e-2, vmax=4.0), cmap=cz.CMAP["dens"])
        ax.add_patch(Circle((x1, y1), 2.0 * m1, fill=True, fc="black", ec="white", lw=0.9, zorder=5))
        ax.add_patch(Circle((x2, y2), r_hill, fill=False, ec="cyan", lw=0.9, ls="--", zorder=6))
        ax.set_title(rf"$Q=100,\ t = {d['time']/T_ORB:.0f}\,T_{{\rm orb}}$")
        if idx_p >= 3:
            ax.set_xlabel(r"$x / M$")
        else:
            ax.set_xticklabels([])
        if idx_p % 3 == 0:
            ax.set_ylabel(r"$y / M$")
        else:
            ax.set_yticklabels([])
    cax = fig.add_axes([0.925, 0.12, 0.018, 0.77])
    cb = fig.colorbar(im_ev, cax=cax, label=r"$\Sigma$")
    cb.minorticks_on()
    save_pair(fig, "fig1b_evolution_200orb")

    # =====================================================================
    # FIGURE 2: Dynamic 32^2 AMR Hierarchy & High-Res (M/16) vs M/4 Zooms
    # =====================================================================
    d_m16 = bin_final["P7_Q100_M16_25orb"]
    d_m4 = bin_final["P2_Q100_M4"]
    q100 = 0.01
    rh100 = cases_by_name["P2_Q100_M4"]["r_hill"]
    (x1_16, y1_16), (x2_16, y2_16), m1_16 = orbit_pos(d_m16["time"], q100)
    (x1_4, y1_4), (x2_4, y2_4), m1_4 = orbit_pos(d_m4["time"], q100)

    fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.9))
    fig.subplots_adjust(left=0.075, right=0.90, top=0.94, bottom=0.065, wspace=0.36, hspace=0.26)

    # Top-left: Global M/16 AMR meshblocks over [-40, 40]^2
    ax = axes[0, 0]
    im = plot_amr_field(ax, d_m16, "dens", (-40, 40), (-40, 40),
                        norm=LogNorm(vmin=3e-2, vmax=5.0), cmap=cz.CMAP["dens"],
                        draw_blocks=True, block_lw=0.45, block_alpha=0.65)
    ax.add_patch(Circle((x1_16, y1_16), 2.0 * m1_16, fill=True, fc="black", ec="white", lw=0.9))
    ax.add_patch(Circle((x2_16, y2_16), rh100, fill=False, ec="cyan", lw=1.0, ls="--"))
    ax.set_xticks([-30, -15, 0, 15, 30])
    ax.set_yticks([-30, -15, 0, 15, 30])
    ax.set_xlabel(r"$x / M$"); ax.set_ylabel(r"$y / M$")
    ax.set_title(rf"$M/16$ $32^2$ AMR ($t={d_m16['time']/T_ORB:.0f}\,T_{{\rm orb}}$, $N_{{\rm MB}}={d_m16['n_mbs']}$)")
    cb = cz.side_colorbar(fig, ax, im, label=r"$\Sigma$", size="4%", pad=0.05)
    cb.minorticks_on()

    # Top-right: Secondary wake & minidisk zoom at M/16 (L5 blocks)
    ax = axes[0, 1]
    im = plot_amr_field(ax, d_m16, "dens", (x2_16 - 4.0, x2_16 + 4.0), (y2_16 - 4.0, y2_16 + 4.0),
                        norm=LogNorm(vmin=1e-1, vmax=6.0), cmap=cz.CMAP["dens"],
                        draw_blocks=True, block_lw=0.75, block_alpha=0.75)
    ax.add_patch(Circle((x2_16, y2_16), rh100, fill=False, ec="cyan", lw=1.2, ls="--"))
    ax.plot(x2_16, y2_16, "+", color="white", ms=7, mew=1.3)
    ax.set_xlabel(r"$x / M$"); ax.set_ylabel(r"$y / M$")
    ax.set_title(r"Secondary Zoom ($M/16$ L5 blocks, $R_{\rm H}$ dashed)")
    cb = cz.side_colorbar(fig, ax, im, label=r"$\Sigma$", size="4%", pad=0.05)
    cb.minorticks_on()

    # Bottom-left: Primary BH1 horizon zoom at M/16 (L5 blocks + plunging accretion flow)
    ax = axes[1, 0]
    im = plot_amr_field(ax, d_m16, "dens", (x1_16 - 6.0, x1_16 + 6.0), (y1_16 - 6.0, y1_16 + 6.0),
                        norm=LogNorm(vmin=3e-2, vmax=4.0), cmap=cz.CMAP["dens"],
                        draw_blocks=True, block_lw=0.70, block_alpha=0.70)
    ax.add_patch(Circle((x1_16, y1_16), 2.0 * m1_16, fill=False, ec="white", lw=1.3))
    ax.add_patch(Circle((x1_16, y1_16), 1.15 * m1_16, fill=True, fc="black", ec="#CCCCCC", lw=0.8, ls=":"))
    ax.set_xlabel(r"$x / M$"); ax.set_ylabel(r"$y / M$")
    ax.set_title(r"Primary BH$_1$ Horizon Zoom ($r_+=2M$, $r_{\rm exc}=1.15M$)")
    cb = cz.side_colorbar(fig, ax, im, label=r"$\Sigma$", size="4%", pad=0.05)
    cb.minorticks_on()

    # Bottom-right: Secondary gap & minidisk zoom at 200 orbits (M/4 L3 blocks)
    ax = axes[1, 1]
    im = plot_amr_field(ax, d_m4, "dens", (x2_4 - 6.0, x2_4 + 6.0), (y2_4 - 6.0, y2_4 + 6.0),
                        norm=LogNorm(vmin=3e-2, vmax=5.0), cmap=cz.CMAP["dens"],
                        draw_blocks=True, block_lw=0.75, block_alpha=0.75)
    ax.add_patch(Circle((x2_4, y2_4), rh100, fill=False, ec="cyan", lw=1.2, ls="--"))
    ax.plot(x2_4, y2_4, "+", color="white", ms=7, mew=1.3)
    ax.set_xlabel(r"$x / M$"); ax.set_ylabel(r"$y / M$")
    ax.set_title(r"Secondary Gap Zoom ($M/4$ L3, $t=200\,T_{\rm orb}$)")
    cb = cz.side_colorbar(fig, ax, im, label=r"$\Sigma$", size="4%", pad=0.05)
    cb.minorticks_on()
    save_pair(fig, "fig2_amr_and_zooms")

    # =====================================================================
    # FIGURE 3: Radial Profiles, Gap Opening, Thermostat H/R & Resolution Check
    # =====================================================================
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.2))
    fig.subplots_adjust(left=0.085, right=0.97, top=0.94, bottom=0.08, wspace=0.25, hspace=0.26)

    q_styles = [
        ("P0_single_bh_M4", r"$q=0$ (base)", "k", "--"),
        ("P1_Q50_M4",       r"$Q=50$",       cz.PAL["red"], "-"),
        ("P2_Q100_M4",      r"$Q=100$",      cz.PAL["blue"], "-"),
        ("P3_Q1000_M4",     r"$Q=1000$",     cz.PAL["green"], "-"),
        ("P4_Q1e5_M4",      r"$Q=10^5$",     cz.PAL["orange"], "-"),
    ]

    # Top-left: Surface density Sigma(r) at 200 orbits vs initial pure power-law
    ax = axes[0, 0]
    rm0, sig0, _, _ = r_profs["init_t0"]
    ax.loglog(rm0, sig0, color="#888888", lw=1.4, ls=":", label=r"Initial ($t=0$)")
    for cname, lab, col, ls in q_styles:
        rm, sig, _, _ = r_profs[cname]
        ax.loglog(rm, sig, color=col, ls=ls, lw=1.7, label=lab)
    ax.axvline(6.0, color="#666666", lw=0.9, ls="--")
    ax.axvline(R_ORB, color="#666666", lw=0.9, ls=":")
    ax.set_xlim(2.2, 100.0); ax.set_ylim(2e-2, 4.0)
    ax.set_xlabel(r"$r / M$"); ax.set_ylabel(r"$\langle \Sigma \rangle_\phi$")
    ax.set_title(r"Viscous Disk & Gap Profiles ($200\,T_{\rm orb}$)")
    ax.legend(frameon=False, ncol=2, loc="upper right", fontsize=8.5)
    cz.no_minor_labels(ax)

    # Top-right: Relative gap profile Sigma / Sigma_{q=0}
    ax = axes[0, 1]
    ax.axhline(1.0, color="k", lw=0.9, ls=":")
    for cname, lab, col, ls in q_styles[1:]:
        rm, sig, _, _ = r_profs[cname]
        ax.plot(rm, sig / np.maximum(sig_base, 1e-30), color=col, ls=ls, lw=1.7, label=lab)
    rm_s, sig_s, _, _ = r_profs["P5_Q100_sink_M4"]
    ax.plot(rm_s, sig_s / np.maximum(sig_base, 1e-30), color=cz.PAL["blue"], ls="--", lw=1.4, label=r"$Q=100$ (sink)")
    ax.axvline(R_ORB, color="#666666", lw=0.9, ls=":")
    ax.set_xlim(4.0, 26.0); ax.set_ylim(0.0, 1.75)
    ax.set_xlabel(r"$r / M$"); ax.set_ylabel(r"$\Sigma(r) / \Sigma_{q=0}(r)$")
    ax.set_title(r"Relative Gap Depth vs Mass Ratio ($200\,T_{\rm orb}$)")
    ax.legend(frameon=False, ncol=2, loc="lower right", fontsize=8.5)

    # Bottom-left: Disk aspect ratio H/R(r)
    ax = axes[1, 0]
    ax.axhline(H_OVER_R, color="k", lw=1.0, ls=":", label=r"Target $H/R = 0.07$")
    for cname, lab, col, ls in q_styles:
        rm, _, hrp, _ = r_profs[cname]
        ax.semilogx(rm, hrp, color=col, ls=ls, lw=1.6, label=lab)
    ax.axvline(R_ORB, color="#666666", lw=0.9, ls=":")
    ax.set_xlim(3.0, 95.0); ax.set_ylim(0.04, 0.14)
    ax.set_xticks([3, 5, 10, 20, 50, 90])
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(r"$r / M$"); ax.set_ylabel(r"$H/R = c_s / v_K$")
    ax.set_title(r"$\beta$-Cooling Thermostat Stability ($200\,T_{\rm orb}$)")
    ax.legend(frameon=False, ncol=2, loc="upper right", fontsize=8.5)

    # Bottom-right: Resolution convergence of Sigma(r) at exact t = 20 orbits (M/4 vs M/8 vs M/16)
    ax = axes[1, 1]
    res_specs = [
        ("P2_Q100_M4",        20.0, r"$M/4$ (L3)",  cz.PAL["orange"], "-."),
        ("P6_Q100_M8_50orb",  20.0, r"$M/8$ (L4)",  cz.PAL["green"],  "--"),
        ("P7_Q100_M16_25orb", 20.0, r"$M/16$ (L5)", cz.PAL["blue"],   "-"),
    ]
    for cname, torb_cmp, lab, col, ls in res_specs:
        blist = list_bins(Path(cases_by_name[cname]["dir"]), "mhd_w")
        best = min(blist, key=lambda p: abs(bin_convert.read_binary(str(p))["time"] / T_ORB - torb_cmp))
        d_c = bin_convert.read_binary(str(best))
        rm, sig, _, _ = radial_profile(d_c, r_edges)
        ax.plot(rm, sig, color=col, ls=ls, lw=1.8, label=rf"{lab} ($t={d_c['time']/T_ORB:.0f}\,T_{{\rm orb}}$)")
    ax.axvline(R_ORB, color="#666666", lw=0.9, ls=":")
    ax.set_xlim(4.0, 24.0); ax.set_ylim(0.1, 1.8)
    ax.set_xlabel(r"$r / M$"); ax.set_ylabel(r"$\langle \Sigma \rangle_\phi$")
    ax.set_title(r"Resolution Convergence ($Q=100$, $M/4$ vs $M/8$ vs $M/16$)")
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    save_pair(fig, "fig3_radial_profiles_and_gap")

    # =====================================================================
    # FIGURE 4: Physics Diagnostics — Torques, Type-I Scaling & Accretion
    # =====================================================================
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.2))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.94, bottom=0.08, wspace=0.27, hspace=0.27)

    # Top-left: Normalized gravitational torque T_grav / Gamma_0 over 200 orbits
    ax = axes[0, 0]
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    for cname, lab, col, ls in q_styles[1:]:
        cm = hsts[cname]
        torb = cm["time"] / T_ORB
        g0 = summary["pilot_cases"][cname]["gamma0_ttw"]
        y = smooth_orbits(torb, cm["T_grav_cut"] / g0, win_orbits=3.0)
        ax.plot(torb, y, color=col, lw=1.7, label=lab)
    cms = hsts["P5_Q100_sink_M4"]
    torbs = cms["time"] / T_ORB
    g0s = summary["pilot_cases"]["P5_Q100_sink_M4"]["gamma0_ttw"]
    ax.plot(torbs, smooth_orbits(torbs, cms["T_grav_cut"] / g0s, win_orbits=3.0),
            color=cz.PAL["blue"], ls="--", lw=1.7, label=r"$Q=100$ (sink)")
    ax.set_xlim(0, 200)
    ax.set_yscale("symlog", linthresh=0.1, linscale=0.5)
    ax.set_ylim(-10.0, 5.5)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$T_{\rm grav,cut} / \Gamma_0$")
    ax.set_title(r"Normalized Gravitational Torque ($R_{\rm H}$-cut, symlog)")
    ax.legend(frameon=False, ncol=3, loc="lower center", fontsize=7.4, columnspacing=0.8, handlelength=1.7)

    # Top-right: Mass-ratio scaling |T_grav| & |T_newt| vs Q (compared to q^2 Type-I law)
    ax = axes[0, 1]
    qs_plot, tgr_plot, tnw_plot, tcut_plot, g0_plot = [], [], [], [], []
    for cname in ("P1_Q50_M4", "P2_Q100_M4", "P3_Q1000_M4", "P4_Q1e5_M4"):
        st = summary["pilot_cases"][cname]
        qs_plot.append(st["Q"])
        tgr_plot.append(abs(st["T_grav_avg"]))
        tnw_plot.append(abs(st["T_newt_avg"]))
        tcut_plot.append(abs(st["T_grav_cut_avg"]))
        g0_plot.append(st["gamma0_ttw"])
    qs_arr = np.array(qs_plot)
    ax.loglog(qs_arr, tgr_plot, "o-", color=cz.PAL["blue"], lw=1.8, ms=6, label=r"$|\langle T_{\rm grav}\rangle|$ (GR)")
    ax.loglog(qs_arr, tnw_plot, "s--", color=cz.PAL["red"], lw=1.4, ms=5, label=r"$|\langle T_{\rm newt}\rangle|$ (Newt)")
    ax.loglog(qs_arr, tcut_plot, "^:", color=cz.PAL["green"], lw=1.4, ms=5, label=r"$|\langle T_{\rm grav,cut}\rangle|$")
    st_s = summary["pilot_cases"]["P5_Q100_sink_M4"]
    ax.loglog([st_s["Q"]], [abs(st_s["T_grav_avg"])], "o", mfc="none", mec=cz.PAL["blue"],
              mew=1.6, ms=7.5, label=r"$|\langle T_{\rm grav}\rangle|$ (sink)")
    ax.loglog([st_s["Q"]], [abs(st_s["T_grav_cut_avg"])], "^", mfc="none", mec=cz.PAL["green"],
              mew=1.6, ms=7.5, label=r"$|\langle T_{\rm grav,cut}\rangle|$ (sink)")
    q_line = np.geomspace(40.0, 1.3e5, 80)
    ax.loglog(q_line, 1.0 * np.array([gamma0_ttw(1.0 / qv) for qv in q_line]),
              "k--", lw=1.2, alpha=0.75, label=r"$\Gamma_0 \propto Q^{-2}$")
    ax.set_xlabel(r"Mass ratio $Q = M_1 / M_2$")
    ax.set_ylabel(r"$|\langle T \rangle|$ (last 100 orbits)")
    ax.set_title(r"Torque Scaling vs Mass Ratio ($Q = 50 \ldots 10^5$)")
    ax.legend(frameon=False, loc="lower left", fontsize=7.8)
    cz.no_minor_labels(ax)

    # Bottom-left: Inner / outer / total torque decomposition for Q=100
    ax = axes[1, 0]
    cm100 = hsts["P2_Q100_M4"]
    torb100 = cm100["time"] / T_ORB
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    ax.plot(torb100, smooth_orbits(torb100, cm100["T_grav_in"], 3.0),
            color=cz.PAL["red"], lw=1.5, label=r"$T_{\rm in}\ (r < r_{\rm orb})$")
    ax.plot(torb100, smooth_orbits(torb100, cm100["T_grav_out"], 3.0),
            color=cz.PAL["blue"], lw=1.5, label=r"$T_{\rm out}\ (r > r_{\rm orb})$")
    ax.plot(torb100, smooth_orbits(torb100, cm100["T_grav_tot"], 3.0),
            color="k", lw=1.8, label=r"$T_{\rm grav,tot}$")
    ax.plot(torb100, smooth_orbits(torb100, cm100["T_newt_tot"], 3.0),
            color=cz.PAL["orange"], lw=1.3, ls="--", label=r"$T_{\rm newt,tot}$")
    ax.plot(torbs, smooth_orbits(torbs, cms["T_grav_tot"], 3.0),
            color="#7B2CBF", lw=1.5, ls="-.", label=r"$T_{\rm grav,tot}$ (sink)")
    ax.plot(torbs, smooth_orbits(torbs, cms["T_grav_cut"], 3.0),
            color=cz.PAL["green"], lw=1.5, ls=":", label=r"$T_{\rm grav,cut}$ (sink)")
    ax.set_xlim(0, 200)
    ax.set_ylim(-0.11, 0.34)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"Torque $T$")
    ax.set_title(r"$Q=100$ Inner/Outer & GR-vs-Newtonian Torque")
    ax.legend(frameon=False, ncol=2, loc="upper right", fontsize=7.6)

    # Bottom-right: Accretion rates onto primary BH1 & secondary sink
    ax = axes[1, 1]
    for cname, lab, col, ls in q_styles:
        cm = hsts[cname]
        torb = cm["time"] / T_ORB
        ax.semilogy(torb, np.maximum(smooth_orbits(torb, cm["Mdot_bh1"], 2.0), 1e-5),
                    color=col, ls=ls, lw=1.5, label=lab)
    ax.semilogy(torbs, np.maximum(smooth_orbits(torbs, cms["Mdot_bh1"], 2.0), 1e-5),
                color=cz.PAL["blue"], lw=1.6, ls="--", label=r"$\dot{M}_1$ ($Q=100$, sink)")
    ax.semilogy(torbs, np.maximum(smooth_orbits(torbs, cms["Mdot_sink2"], 2.0), 1e-5),
                color=cz.PAL["yellow"], lw=1.7, ls="-", label=r"$\dot{M}_2$ ($Q=100$, sink)")
    ax.set_xlim(0, 200)
    ax.set_ylim(5e-3, 1.2e-1)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$\dot{M}$")
    ax.set_title(r"Primary BH$_1$ & Secondary Sink Accretion Rates")
    ax.legend(frameon=False, ncol=2, loc="upper right", fontsize=7.6)
    cz.no_minor_labels(ax)
    save_pair(fig, "fig4_physics_torques_and_accretion")

    # =====================================================================
    # FIGURE 5: Numerical Diagnostics & Convergence
    # =====================================================================
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.2))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.94, bottom=0.08, wspace=0.27, hspace=0.27)

    # Top-left: Disk mass & angular momentum retention over 200 orbits
    ax = axes[0, 0]
    for cname, lab, col, ls in q_styles:
        cm = hsts[cname]
        torb = cm["time"] / T_ORB
        ax.plot(torb, cm["M_disk"] / cm["M_disk"][0], color=col, ls=ls, lw=1.6, label=lab)
    ax.set_xlim(0, 200)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$M_{\rm disk}(t) / M_{\rm disk}(0)$")
    ax.set_title(r"Global Disk Mass Evolution ($200\,T_{\rm orb}$)")
    ax.legend(frameon=False, ncol=2, loc="lower left", fontsize=8.5)

    # Top-right: Resolution convergence of T_grav_cut(t) (M/4 vs M/8 vs M/16 over 0..25 orbits)
    ax = axes[0, 1]
    ax.axhline(0.0, color="k", lw=0.8, ls=":")
    for cname, lab, col, ls in [
        ("P2_Q100_M4",        r"$M/4$ (L3)",  cz.PAL["orange"], "-."),
        ("P6_Q100_M8_50orb",  r"$M/8$ (L4)",  cz.PAL["green"],  "--"),
        ("P7_Q100_M16_25orb", r"$M/16$ (L5)", cz.PAL["blue"],   "-"),
    ]:
        cm = hsts[cname]
        torb = cm["time"] / T_ORB
        ys = smooth_orbits(torb, cm["T_grav_cut"], 2.0)
        mask = torb <= 25.0
        ax.plot(torb[mask], ys[mask], color=col, ls=ls, lw=1.8, label=lab)
    ax.set_xlim(0, 25)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$T_{\rm grav,cut}$")
    ax.set_title(r"Torque Convergence ($Q=100$, $M/4$ vs $M/8$ vs $M/16$)")
    ax.legend(frameon=False, loc="best", fontsize=8.5)

    # Bottom-left: Maximum Lorentz factor W_max(t) & density rho_max(t)
    ax = axes[1, 0]
    for cname, lab, col, ls in [
        ("P0_single_bh_M4",   r"$q=0$ ($M/4$)",    "k", "--"),
        ("P1_Q50_M4",         r"$Q=50$ ($M/4$)",   cz.PAL["red"], "-"),
        ("P2_Q100_M4",        r"$Q=100$ ($M/4$)",  cz.PAL["blue"], "-"),
        ("P7_Q100_M16_25orb", r"$Q=100$ ($M/16$)", cz.PAL["green"], ":"),
    ]:
        cm = hsts[cname]
        torb = cm["time"] / T_ORB
        ax.plot(torb, cm["W_max"], color=col, ls=ls, lw=1.5, label=lab)
    ax.set_xlim(0, 200)
    ax.set_ylim(1.80, 2.52)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"$W_{\max}(t)$")
    ax.set_title(r"Maximum Relativistic Lorentz Factor (Stability)")
    ax.legend(frameon=False, ncol=2, loc="lower right", fontsize=8.5)

    # Bottom-right: Dynamic AMR MeshBlock count N_MB(t) & floor count
    ax = axes[1, 1]
    for cname, lab, col, ls in [
        ("P0_single_bh_M4",   r"$q=0$ ($M/4$)",    "k", "--"),
        ("P1_Q50_M4",         r"$Q=50$ ($M/4$)",   cz.PAL["red"], "-"),
        ("P2_Q100_M4",        r"$Q=100$ ($M/4$)",  cz.PAL["blue"], "-"),
        ("P6_Q100_M8_50orb",  r"$Q=100$ ($M/8$)",  cz.PAL["green"], "-."),
        ("P7_Q100_M16_25orb", r"$Q=100$ ($M/16$)", cz.PAL["orange"], "-"),
    ]:
        cm = hsts[cname]
        torb = cm["time"] / T_ORB
        ax.plot(torb, cm["nmb_tot"], color=col, ls=ls, lw=1.5, label=lab)
    ax.set_xlim(0, 200)
    ax.set_xlabel(r"$t / T_{\rm orb}$"); ax.set_ylabel(r"Active $32^2$ MeshBlocks $N_{\rm MB}$")
    ax.set_title(r"Dynamic AMR Tracking Block Count $N_{\rm MB}(t)$")
    ax.legend(frameon=False, ncol=2, loc="center right", fontsize=8.5)
    save_pair(fig, "fig5_numerical_diagnostics")

    # =====================================================================
    # FIGURE 6: 8x B200 GPU Scaling, Memory & 500-Orbit Production Budget
    # =====================================================================
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.1))
    fig.subplots_adjust(left=0.065, right=0.98, top=0.87, bottom=0.16, wspace=0.30)

    # Panel 1: Stage 5A 1/2/4/8 B200 scaling (single-sim orbits/hr vs 8-GPU concurrent aggregate)
    ax = axes[0]
    gs = [1, 2, 4, 8]
    oph = [summary["stage5a_scaling"][f"g{g}"]["orbits_per_hr"] for g in gs]
    agg = [8.0 / g * o for g, o in zip(gs, oph)]
    ax.plot(gs, oph, "o-", color=cz.PAL["blue"], lw=1.8, ms=6, label="Single sim (orbits/hr)")
    ax.plot(gs, agg, "s--", color=cz.PAL["red"], lw=1.8, ms=6, label="8-GPU aggregate (orbits/hr)")
    ax.set_xticks(gs)
    ax.set_xlabel("GPUs per simulation (B200)")
    ax.set_ylabel(r"Throughput ($M/16$ orbits / hr)")
    ax.set_title(r"B200 Scaling ($Q=100$, $M/16$)")
    ax.legend(frameon=False, loc="center right", fontsize=8.5)

    # Panel 2: Throughput across resolutions in the 8x1-GPU pilot
    ax = axes[1]
    res_labels = [r"$M/4$" + "\n(L3)", r"$M/8$" + "\n(L4)", r"$M/16$" + "\n(L5)"]
    res_oph = [
        summary["pilot_cases"]["P2_Q100_M4"]["orbits_per_hr"],
        summary["pilot_cases"]["P6_Q100_M8_50orb"]["orbits_per_hr"],
        summary["pilot_cases"]["P7_Q100_M16_25orb"]["orbits_per_hr"],
    ]
    bars = ax.bar(res_labels, res_oph, color=[cz.PAL["orange"], cz.PAL["green"], cz.PAL["blue"]], width=0.55)
    for b, val in zip(bars, res_oph):
        ax.text(b.get_x() + b.get_width() / 2.0, val * 1.03, f"{val:.0f}", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, max(res_oph) * 1.22)
    ax.set_ylabel("Single-GPU throughput (orbits / hr)")
    ax.set_title("Viscous Disk Speed vs Resolution")

    # Panel 3: 500-orbit campaign wall-clock budget (all 4 Q + baseline concurrently on 8 B200 GPUs)
    ax = axes[2]
    oph_m16 = summary["pilot_cases"]["P7_Q100_M16_25orb"]["orbits_per_hr"] or oph[0]
    oph_m8 = summary["pilot_cases"]["P6_Q100_M8_50orb"]["orbits_per_hr"]
    oph_m4 = summary["pilot_cases"]["P2_Q100_M4"]["orbits_per_hr"]
    eta_labels = ["$M/4$\n(8×1)", "$M/8$\n(8×1)", "$M/16$\n(8×1)", "$M/16$\n(seq 8)"]
    eta_hrs = [
        500.0 / oph_m4,
        500.0 / oph_m8,
        500.0 / oph_m16,
        5.0 * (500.0 / oph[-1]),  # 5 cases sequentially on 8 GPUs
    ]
    bars = ax.bar(eta_labels, eta_hrs, color=[cz.PAL["orange"], cz.PAL["green"], cz.PAL["blue"], "#888888"], width=0.58)
    for b, val in zip(bars, eta_hrs):
        ax.text(b.get_x() + b.get_width() / 2.0, val * 1.03, f"{val:.1f} h", ha="center", va="bottom", fontsize=8.5)
    ax.set_ylim(0, max(eta_hrs) * 1.22)
    ax.set_ylabel("Total wall-clock time (hours)")
    ax.set_title("500-Orbit 5-Case Campaign Budget")
    summary["prod_500orb_budget_hours"] = {
        "concurrent_8x1gpu_M4": eta_hrs[0],
        "concurrent_8x1gpu_M8": eta_hrs[1],
        "concurrent_8x1gpu_M16": eta_hrs[2],
        "sequential_8gpu_5cases_M16": eta_hrs[3],
    }
    save_pair(fig, "fig6_gpu_scaling_and_500orb_budget")

    out_json = WT_ROOT / "emri_disk2d" / "diagnostics_summary.json"
    out_json.write_text(json.dumps(summary, indent=2))
    print(f"Wrote summary JSON: {out_json}", flush=True)


if __name__ == "__main__":
    main()
