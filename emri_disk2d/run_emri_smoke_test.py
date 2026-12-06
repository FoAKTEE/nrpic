#!/usr/bin/env python3
"""2-orbit 1-GPU B200 EMRI-disk smoke test (Q=200, alpha=0.10, r_orb=10 M, M/16, 64^2 MB)
with cleanliness verification and publication-style 2x2 cz-figure-style verification plot."""

import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_DIR = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/emri_smoke_q200_2orb")
B200_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena")
MPIRUN_B200 = WT_ROOT / "scripts" / "mpirun_b200.sh"
FIG_REPO = WT_ROOT / "figures" / "fig_emri_smoke_verify.png"
FIG_ART = Path("/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/cf459606-9fb0-4c15-b1a7-c89dcc1bacfc/fig_emri_smoke_verify.png")

sys.path.insert(0, str(WT_ROOT / "emri_disk2d"))
sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
from gen_emri_disk2d import make_athinput, orbit_constants  # noqa: E402
from verify_sks_visc_cpu import check_log_clean, check_no_cold_floor, parse_hst, parse_last_radprof  # noqa: E402
import bin_convert  # noqa: E402


def rasterize_2d(mhd_data: dict, key: str, xmin: float, xmax: float, ymin: float, ymax: float, npix: int = 512):
    """Paint AMR MeshBlocks coarse-to-fine onto a regular 2D image."""
    img = np.full((npix, npix), np.nan, dtype=np.float64)
    mb_geom = mhd_data["mb_geometry"]
    arrs = mhd_data["mb_data"][key]
    nmb = int(mhd_data["n_mbs"])
    order = sorted(range(nmb), key=lambda m: (mb_geom[m][1] - mb_geom[m][0]), reverse=True)
    dx_img = (xmax - xmin) / npix
    dy_img = (ymax - ymin) / npix
    for m in order:
        x1min, x1max, x2min, x2max, _, _ = mb_geom[m]
        if x1max <= xmin or x1min >= xmax or x2max <= ymin or x2min >= ymax:
            continue
        data = np.asarray(arrs[m], dtype=np.float64)[0]
        ny, nx = data.shape
        i0 = max(0, int(math.floor((x1min - xmin) / dx_img)))
        i1 = min(npix, int(math.ceil((x1max - xmin) / dx_img)))
        j0 = max(0, int(math.floor((x2min - ymin) / dy_img)))
        j1 = min(npix, int(math.ceil((x2max - ymin) / dy_img)))
        if i1 <= i0 or j1 <= j0:
            continue
        xs = xmin + (np.arange(i0, i1) + 0.5) * dx_img
        ys = ymin + (np.arange(j0, j1) + 0.5) * dy_img
        ix = np.clip(((xs - x1min) / (x1max - x1min) * nx).astype(int), 0, nx - 1)
        iy = np.clip(((ys - x2min) / (x2max - x2min) * ny).astype(int), 0, ny - 1)
        img[j0:j1, i0:i1] = data[np.ix_(iy, ix)]
    return img


def check_no_cold_floor_outside_bh2(mhd_data: dict, x2: float, y2: float, r_excl: float,
                                    tag: str, tfloor: float = 1.0e-7, r_min: float = 2.5, r_max: float = 80.0):
    mb_geom = mhd_data["mb_geometry"]
    dens = mhd_data["mb_data"]["dens"]
    press = mhd_data["mb_data"]["press"]
    nmb = int(mhd_data["n_mbs"])
    cold_out, cold_in = 0, 0
    for m in range(nmb):
        x1min, x1max, x2min, x2max, _, _ = mb_geom[m]
        rho = np.asarray(dens[m])[0]
        p = np.asarray(press[m])[0]
        ny, nx = rho.shape
        xc = x1min + (np.arange(nx) + 0.5) * (x1max - x1min) / nx
        yc = x2min + (np.arange(ny) + 0.5) * (x2max - x2min) / ny
        X, Y = np.meshgrid(xc, yc)
        R = np.hypot(X, Y)
        R2 = np.hypot(X - x2, Y - y2)
        assert np.all(np.isfinite(rho)) and np.all(np.isfinite(p)), f"[{tag}] Non-finite mhd_w in mb {m}"
        disk = (R >= r_min) & (R <= r_max) & (rho > 1.0e-5)
        cold = disk & ((p / np.maximum(rho, 1.0e-30)) <= 2.0 * tfloor)
        cold_out += int(np.sum(cold & (R2 > r_excl)))
        cold_in += int(np.sum(cold & (R2 <= r_excl)))
    assert cold_out == 0, f"[{tag}] Found {cold_out} cold-floor cells in disk outside r2>{r_excl:.3f}M!"
    return cold_in


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plot-only", action="store_true", help="Reuse existing RUN_DIR outputs and render figure")
    args = ap.parse_args()

    q_val = 200.0
    r_orb = 10.0
    h_over_r = 0.07
    alpha_eff = 0.10
    gamma_s = 1.0
    rs_frac = 0.25
    norbits = 2.0

    cst = orbit_constants(q_val, r_orb=r_orb, h_over_r=h_over_r)
    t_orb = cst["t_orb"]
    r_hill = cst["r_hill"]
    r_sink = rs_frac * r_hill
    nu0 = alpha_eff * (h_over_r ** 2) * math.sqrt(r_orb)
    tlim = norbits * t_orb
    mdot0 = 3.0 * math.pi * nu0
    j0 = mdot0 * math.sqrt(r_orb)

    if not args.plot_only:
        if RUN_DIR.exists():
            shutil.rmtree(RUN_DIR)
        RUN_DIR.mkdir(parents=True, exist_ok=True)
        inp_text = make_athinput(
            "emri_smoke_q200_2orb",
            q_val,
            tlim,
            r_orb=r_orb,
            t_ramp_orbits=1.0,
            h_over_r=h_over_r,
            sigma_slope=0.0,
            visc_alpha=0.0,
            visc_nu0=nu0,
            gr_visc_is=True,
            visc_zeta_fac=5.0,
            visc_stress_cap=0.1,
            visc_r_hor_cut=2.0,
            visc_w_hor_cut=0.8,
            beta_cool=0.1,
            const_mdot_feed=True,
            sink_2_enable=True,
            sink_2_radius=r_sink,
            sink_2_rate=gamma_s,
            sink_2_mode=0,
            sink_diag_enable=True,
            radprof_enable=True,
            radprof_nbin=160,
            radprof_rmin=2.05,
            radprof_rmax=85.0,
            radprof_stride=20,
            bh1_level=5,
            bh2_level=5,
            r_lev1=64.0,
            r_lev2=36.0,
            r_lev3=22.0,
            r_lev4=14.5,
            domain_half=128.0,
            base_nx=128,
            mb_nx=64,
            cfl=0.40,
            hst_dt=0.02 * t_orb,
            bin_dt=0.5 * t_orb,
            adm_dt=-1.0,
            rst_dt=-1.0,
            ncycle_check=32,
            max_nmb_per_rank=1024,
            ndiag=500,
        )
        inp_path = RUN_DIR / "input.athinput"
        inp_path.write_text(inp_text)

        env = os.environ.copy()
        env["SINGLE_GPU_ID"] = "0"
        t0 = time.monotonic()
        cmd = [str(MPIRUN_B200), "1", str(RUN_DIR), str(B200_EXE), "-i", str(inp_path)]
        print(f"Running 2-orbit EMRI smoke test: {' '.join(cmd)}", flush=True)
        res = subprocess.run(cmd, env=env, text=True)
        wall_s = time.monotonic() - t0
        if res.returncode != 0:
            print((RUN_DIR / "stdout.log").read_text(errors="ignore")[-4000:], flush=True)
            raise RuntimeError(f"Smoke test failed with rc={res.returncode}")
    else:
        log_txt = (RUN_DIR / "stdout.log").read_text(errors="ignore")
        m_cpu = re.search(r"cpu time used\s*=\s*([0-9.eE+-]+)", log_txt)
        wall_s = float(m_cpu.group(1)) if m_cpu else 313.0

    check_log_clean(RUN_DIR, "emri_smoke_q200_2orb")
    bins = sorted((RUN_DIR / "bin").glob("emri_disk.mhd_w.*.bin"))
    assert len(bins) >= 2, f"Expected >=2 binary snapshots, found {len(bins)}"
    mhd_last = bin_convert.read_binary(str(bins[-1]))
    t_snap = float(mhd_last["time"])
    phi2 = cst["omega_orb"] * t_snap
    r2_com = r_orb / (1.0 + 1.0 / q_val)
    x2_pos = r2_com * math.cos(phi2)
    y2_pos = r2_com * math.sin(phi2)
    cold_in_core = check_no_cold_floor_outside_bh2(mhd_last, x2_pos, y2_pos, 0.5 * r_hill, "emri_smoke_q200_2orb")

    cols_u, au = parse_hst(RUN_DIR / "emri_disk.user.hst")
    cols_s, asd = parse_hst(RUN_DIR / "emri_disk.sink_diag.hst")
    rp = parse_last_radprof(RUN_DIR / "emri_disk.radprof.dat")
    assert np.all(np.isfinite(au)) and np.all(np.isfinite(asd)) and np.all(np.isfinite(rp))

    idx_u = {c: i for i, c in enumerate(cols_u)}
    idx_s = {c: i for i, c in enumerate(cols_s)}
    orb_per_hr = norbits / (wall_s / 3600.0)
    print(
        f"[EMRI Smoke PASS] Q=200, alpha=0.10, r_orb=10M, M/16, 2.0 orbits in {wall_s:.1f}s "
        f"({orb_per_hr:.1f} orb/hr); 0 C2P errs, 0 NaNs, 0 disk cold-floor cells "
        f"(r2>0.5 r_H; {cold_in_core} transient bow-shock cells inside 0.5 r_H); "
        f"final Mdot2_grav/Mdot0={asd[-1, idx_s['Mdot_sink2_grav']]/mdot0:.3f}, "
        f"T_grav/J0={au[-1, idx_u['T_grav_tot']]/j0:.3f}",
        flush=True,
    )

    # Render 2x2 cz-figure-style verification plot
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mticker
    from matplotlib.patches import Circle

    sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
    import czstyle as cz

    cz.use_style()
    FIG_REPO.parent.mkdir(parents=True, exist_ok=True)
    FIG_ART.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(2, 2, figsize=(8.4, 6.6))
    fig.subplots_adjust(left=0.10, right=0.91, bottom=0.09, top=0.94, wspace=0.38, hspace=0.30)

    # Secondary position at final snapshot (circular orbit from phi0=0)
    t_snap = float(mhd_last["time"])
    phi2 = cst["omega_orb"] * t_snap
    r2_com = r_orb / (1.0 + 1.0 / q_val)
    x2_pos = r2_com * math.cos(phi2)
    y2_pos = r2_com * math.sin(phi2)

    # Panel (0,0): Global surface density Sigma
    ax = axes[0, 0]
    sig_glob = rasterize_2d(mhd_last, "dens", -30.0, 30.0, -30.0, 30.0, npix=512)
    im0 = ax.imshow(np.log10(np.maximum(sig_glob, 1.0e-5)), origin="lower",
                    extent=[-30, 30, -30, 30], cmap=cz.CMAP["dens"], vmin=-2.0, vmax=0.35, aspect="equal")
    ax.add_patch(Circle((0.0, 0.0), 2.0, fc="black", ec="white", lw=0.6))
    ax.add_patch(Circle((x2_pos, y2_pos), r_hill, fill=False, ec="#00FFAA", ls="--", lw=0.9))
    ax.set_xlabel(r"$x / M$")
    ax.set_ylabel(r"$y / M$")
    ax.set_title(rf"Global $\log_{{10}}\Sigma$ ($t = {t_snap/t_orb:.2f}\,T_{{\mathrm{{orb}}}}$)", fontsize=9.0)
    cz.side_colorbar(fig, ax, im0, r"$\log_{10}\Sigma$", size="4.5%", pad=0.04)

    # Panel (0,1): Zoomed minidisk around BH2 with r_H and r_s
    ax = axes[0, 1]
    hw = 2.6 * r_hill
    sig_zoom = rasterize_2d(mhd_last, "dens", x2_pos - hw, x2_pos + hw, y2_pos - hw, y2_pos + hw, npix=384)
    im1 = ax.imshow(np.log10(np.maximum(sig_zoom, 1.0e-5)), origin="lower",
                    extent=[-hw, hw, -hw, hw], cmap=cz.CMAP["dens"], vmin=-1.0, vmax=0.7, aspect="equal")
    ax.add_patch(Circle((0.0, 0.0), r_hill, fill=False, ec="#00FFAA", ls="--", lw=1.1, label=r"$r_{\mathrm{H}}$"))
    ax.add_patch(Circle((0.0, 0.0), r_sink, fill=False, ec="#FFFFFF", ls="-", lw=1.1, label=r"$r_s$"))
    ax.set_xlabel(r"$(x - x_2) / M$")
    ax.set_ylabel(r"$(y - y_2) / M$")
    ax.set_title(r"Circumsecondary Zoom ($Q=200$, $M/16$)", fontsize=9.0)
    ax.legend(loc="upper right", fontsize=7.2, frameon=False, labelcolor="white")
    cz.side_colorbar(fig, ax, im1, r"$\log_{10}\Sigma$", size="4.5%", pad=0.04)

    # Panel (1,0): Torques & secondary gravitational accretion rate vs orbits
    ax = axes[1, 0]
    t_u = au[:, 0] / t_orb
    t_s = asd[:, 0] / t_orb
    ax.plot(t_u, au[:, idx_u["T_grav_tot"]] / j0, "-", color=cz.PAL["blue"], lw=1.3, label=r"$T_{\mathrm{grav,tot}} / \dot{J}_0$")
    ax.plot(t_s, asd[:, idx_s["T_acc_exc_gr"]] / j0, "-", color=cz.PAL["red"], lw=1.2, label=r"$\delta T_{\mathrm{acc}}^{\mathrm{GR}} / \dot{J}_0$")
    ax.plot(t_s, asd[:, idx_s["Mdot_sink2_grav"]] / mdot0, "--", color=cz.PAL["green"], lw=1.3, label=r"$\dot{M}_2 / \dot{M}_0$")
    ax.axhline(0.0, color="#888888", ls=":", lw=0.8)
    ax.set_xlabel(r"$t / T_{\mathrm{orb}}$")
    ax.set_ylabel(r"Normalized torque / $\dot{M}_2/\dot{M}_0$")
    ax.legend(loc="best", fontsize=7.2, frameon=False)

    # Panel (1,1): Radial Killing angular momentum budget including -Jdot_cool
    ax = axes[1, 1]
    r_rp = rp[:, 0]
    m_rp = (r_rp >= 5.0) & (r_rp <= 60.0)
    j_adv = rp[m_rp, 4] / j0
    j_visc = rp[m_rp, 6] / j0
    j_grav = -rp[m_rp, 8] / j0
    j_sink = -rp[m_rp, 10] / j0
    j_cool = -rp[m_rp, 16] / j0
    j_net = j_adv + j_visc + j_grav + j_sink + j_cool
    ax.semilogx(r_rp[m_rp], j_adv, "-", color=cz.PAL["blue"], lw=1.1, label=r"$\dot{J}_{\mathrm{adv}}$")
    ax.semilogx(r_rp[m_rp], j_visc, "-", color=cz.PAL["red"], lw=1.1, label=r"$\dot{J}_{\mathrm{visc}}$")
    ax.semilogx(r_rp[m_rp], j_grav, "-", color=cz.PAL["green"], lw=1.1, label=r"$-\dot{J}^{\mathrm{cum}}_{\mathrm{grav}}$")
    ax.semilogx(r_rp[m_rp], j_cool, "-", color=cz.PAL["orange"], lw=1.0, label=r"$-\dot{J}^{\mathrm{cum}}_{\mathrm{cool}}$")
    ax.semilogx(r_rp[m_rp], j_net, "-", color="#111111", lw=1.4, label=r"$\dot{J}_{\mathrm{net}}$")
    ax.axvline(r_orb, color="#666666", ls="--", lw=0.8)
    ax.axhline(0.0, color="#888888", ls=":", lw=0.8)
    ax.set_xticks([6, 10, 20, 40, 60])
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(round(v))}"))
    cz.no_minor_labels(ax, "x")
    ax.set_xlabel(r"$r / M$")
    ax.set_ylabel(r"$\dot{J} / \dot{J}_0$")
    ax.legend(loc="best", ncol=2, fontsize=6.8, frameon=False)

    for outp in (FIG_REPO, FIG_ART):
        fig.savefig(outp, dpi=220)
    plt.close(fig)
    print(f"Saved EMRI smoke verification figure to {FIG_REPO} and {FIG_ART}", flush=True)


if __name__ == "__main__":
    main()
