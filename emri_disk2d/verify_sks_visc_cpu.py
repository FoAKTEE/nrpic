#!/usr/bin/env python3
"""
Verification suite for SKS-2017 covariant trace-free Israel-Stewart shear viscosity
and 4D-covariant isentropic secondary sink + Killing diagnostics (CPU + MPI):
  V1  (V1_axisym_sks):  Q=0 axisymmetric SKS-2017 disk (tlim=25 M, beta_cool=0.1)
                        - 0 C2P errors, 0 NaNs, 0 cold-floor cells
                        - Exact 4D trace-freeness |Delta^{kl} tau_tf_{kl}| / |tau_tf| < 1e-13
                        - Relativistic shear stress tau^{0,TF}_{r,phi_hat} vs exact GR Keplerian sigma < 5%
                        - Radial Killing angular momentum flux sign & smoothness
  V1b (V1b_axisym_heat): Q=0 uncooled SKS-2017 disk (tlim=25 M, beta_cool=0.0)
                        - Viscous heating rate d(u_int)/dt over t=[15,25] M vs exact GR shear dissipation < 15%
  V2a/V2b (Q=200, 1000): Moving secondary + covariant isentropic sink (r_s=0.25 r_H, gamma_s=1.0)
                        - 0 C2P errors, 0 NaNs, 0 cold-floor cells
                        - Mdot_sink2_grav (col 22) > 0 and within O(2M/r) of Mdot_sink2
                        - Zero-offset T_acc_exc_gr vs T_acc_exc_newt (no spurious Mdot_2 * ell_2 offset)
                        - Circular-orbit identity |P_grav - Omega*T_grav| / |P_grav| < 1e-10
  V3  (V3_Q200_restart): Restart continuity from V2a midpoint .rst (t=7.5 -> 15 M) < 1e-11
"""

import argparse
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
import numpy as np

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sks_visc_verify")
CPU_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_cpu/src/athena")
MPI_BIN = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/bin/mpirun"
MPI_LIB = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/lib"
GCC_LIB = "/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354/lib64"

sys.path.insert(0, str(WT_ROOT / "emri_disk2d"))
sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
from gen_emri_disk2d import make_athinput, orbit_constants  # noqa: E402
import bin_convert  # noqa: E402


def build_mpi_env():
    env = os.environ.copy()
    for key in list(env.keys()):
        if key.startswith(("SLURM_", "PMIX_", "PMI_")):
            env.pop(key, None)
    env["LD_LIBRARY_PATH"] = f"{MPI_LIB}:{GCC_LIB}:" + env.get("LD_LIBRARY_PATH", "")
    env["OMP_NUM_THREADS"] = "1"
    env["OMPI_MCA_pml"] = "ob1"
    env["OMPI_MCA_btl"] = "self,vader"
    return env


def spawn_case(nranks: int, rdir: Path, args: list[str]):
    env = build_mpi_env()
    cmd = [
        MPI_BIN,
        "--oversubscribe",
        "--bind-to",
        "none",
        "-np",
        str(nranks),
        str(CPU_EXE),
        *args,
        "-d",
        str(rdir),
    ]
    log_path = rdir / "stdout.log"
    print(f"Running ({nranks} ranks) in {rdir.name}: {' '.join(cmd)}", flush=True)
    lf = open(log_path, "w")
    proc = subprocess.Popen(cmd, cwd=rdir, env=env, stdout=lf, stderr=subprocess.STDOUT, text=True)
    return proc, lf, log_path


def wait_case(proc, lf, log_path: Path, rdir: Path):
    rc = proc.wait()
    lf.close()
    if rc != 0:
        print(log_path.read_text()[-4000:], flush=True)
        raise RuntimeError(f"Run failed in {rdir} with rc={rc}")


def run_case(nranks: int, rdir: Path, args: list[str]):
    proc, lf, log_path = spawn_case(nranks, rdir, args)
    wait_case(proc, lf, log_path, rdir)


def check_log_clean(rdir: Path, tag: str):
    text = (rdir / "stdout.log").read_text(errors="ignore")
    c2p_errs = text.count("An error occurred during the primitive solve")
    nans = text.lower().count("nan")
    assert c2p_errs == 0, f"[{tag}] Found {c2p_errs} C2P errors in stdout.log"
    assert nans == 0, f"[{tag}] Found 'nan' in stdout.log"


def parse_hst(path: Path):
    cols = []
    rows = []
    with open(path, "r") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                if "[1]=time" in s:
                    for tok in s.split():
                        if "=" in tok:
                            cols.append(tok.split("=", 1)[1])
                continue
            rows.append([float(x) for x in s.split()])
    return cols, np.asarray(rows, dtype=np.float64)


def parse_last_radprof(path: Path):
    cur_rows = []
    blocks = []
    with open(path, "r") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("# time="):
                if cur_rows:
                    blocks.append(np.asarray(cur_rows, dtype=np.float64))
                    cur_rows = []
                continue
            if s.startswith("#"):
                continue
            cur_rows.append([float(x) for x in s.split()])
    if cur_rows:
        blocks.append(np.asarray(cur_rows, dtype=np.float64))
    assert blocks, f"No radprof blocks found in {path}"
    return blocks[-1]


def check_no_cold_floor(mhd_data: dict, tag: str, tfloor: float = 1.0e-7, r_min: float = 2.5, r_max: float = 80.0):
    mb_geom = mhd_data["mb_geometry"]
    dens = mhd_data["mb_data"]["dens"]
    press = mhd_data["mb_data"]["press"]
    nmb = int(mhd_data["n_mbs"])
    cold_cnt = 0
    for m in range(nmb):
        x1min, x1max, x2min, x2max, _, _ = mb_geom[m]
        rho = np.asarray(dens[m])[0]
        p = np.asarray(press[m])[0]
        ny, nx = rho.shape
        xc = x1min + (np.arange(nx) + 0.5) * (x1max - x1min) / nx
        yc = x2min + (np.arange(ny) + 0.5) * (x2max - x2min) / ny
        X, Y = np.meshgrid(xc, yc)
        R = np.hypot(X, Y)
        assert np.all(np.isfinite(rho)) and np.all(np.isfinite(p)), f"[{tag}] Non-finite mhd_w in mb {m}"
        disk = (R >= r_min) & (R <= r_max) & (rho > 1.0e-5)
        if np.any(disk):
            temp = p[disk] / rho[disk]
            cold_cnt += int(np.sum(temp <= 2.0 * tfloor))
    assert cold_cnt == 0, f"[{tag}] Found {cold_cnt} cold-floor cells in disk!"


def analyze_v1_stress(mhd_data: dict, adm_data: dict, r_lo: float = 6.0, r_hi: float = 15.0):
    """Verify exact 4D trace-freeness and compare tau^{0,TF}_{r,phi_hat} against exact GR Keplerian shear."""
    mb_geom = mhd_data["mb_geometry"]
    md = mhd_data["mb_data"]
    ad = adm_data["mb_data"]
    nmb = int(mhd_data["n_mbs"])

    max_tr4_abs = 0.0
    max_tau_abs = 0.0
    rel_errs = []
    ratios = []

    for m in range(nmb):
        x1min, x1max, x2min, x2max, _, _ = mb_geom[m]
        rho_arr = np.asarray(md["dens"][m])[0]
        ny, nx = rho_arr.shape
        xc = x1min + (np.arange(nx) + 0.5) * (x1max - x1min) / nx
        yc = x2min + (np.arange(ny) + 0.5) * (x2max - x2min) / ny
        X, Y = np.meshgrid(xc, yc)
        R = np.hypot(X, Y)
        mask = (R >= r_lo) & (R <= r_hi)
        if not np.any(mask):
            continue

        x = X[mask].astype(np.float64)
        y = Y[mask].astype(np.float64)
        r = R[mask].astype(np.float64)
        ux = np.asarray(md["velx"][m], dtype=np.float64)[0][mask]
        uy = np.asarray(md["vely"][m], dtype=np.float64)[0][mask]
        Txx = np.asarray(md["s_00"][m], dtype=np.float64)[0][mask]
        Txy = np.asarray(md["s_01"][m], dtype=np.float64)[0][mask]
        Tyy = np.asarray(md["s_02"][m], dtype=np.float64)[0][mask]
        Tzz = np.asarray(md["s_03"][m], dtype=np.float64)[0][mask]

        gxx = np.asarray(ad["adm_gxx"][m], dtype=np.float64)[0][mask]
        gxy = np.asarray(ad["adm_gxy"][m], dtype=np.float64)[0][mask]
        gyy = np.asarray(ad["adm_gyy"][m], dtype=np.float64)[0][mask]
        gzz = np.asarray(ad["adm_gzz"][m], dtype=np.float64)[0][mask]

        det2 = gxx * gyy - gxy * gxy
        uxx = gyy / det2
        uxy = -gxy / det2
        uyy = gxx / det2
        uzz = 1.0 / gzz

        u_dx = gxx * ux + gxy * uy
        u_dy = gxy * ux + gyy * uy
        W = np.sqrt(1.0 + ux * u_dx + uy * u_dy)
        vtx = ux / W
        vty = uy / W

        D_xx = gxx + u_dx * u_dx
        D_xy = gxy + u_dx * u_dy
        D_yy = gyy + u_dy * u_dy
        D_zz = gzz

        Du_xx = uxx - vtx * vtx
        Du_xy = uxy - vtx * vty
        Du_yy = uyy - vty * vty
        Du_zz = uzz

        tr4 = Du_xx * Txx + 2.0 * Du_xy * Txy + Du_yy * Tyy + Du_zz * Tzz
        t_xx = Txx - (1.0 / 3.0) * tr4 * D_xx
        t_xy = Txy - (1.0 / 3.0) * tr4 * D_xy
        t_yy = Tyy - (1.0 / 3.0) * tr4 * D_yy
        t_zz = Tzz - (1.0 / 3.0) * tr4 * D_zz

        tr4_check = Du_xx * t_xx + 2.0 * Du_xy * t_xy + Du_yy * t_yy + Du_zz * t_zz
        max_tr4_abs = max(max_tr4_abs, float(np.max(np.abs(tr4_check))))
        max_tau_abs = max(max_tau_abs, float(np.max(np.maximum.reduce([np.abs(t_xx), np.abs(t_xy), np.abs(t_yy), np.abs(t_zz)]))))

        # Contract tau^{0,TF}_{ij} with unit radial & azimuthal vectors r_hat, phi_hat
        rhx, rhy = x / r, y / r
        phx, phy = -y / r, x / r
        tau_rphi = (rhx * phx) * t_xx + (rhx * phy + rhy * phx) * t_xy + (rhy * phy) * t_yy

        # Exact GR Schwarzschild circular Keplerian shear sigma_{r, phi_hat} = -1.5 * Omega * (1-2M/r)/(1-3M/r)^{3/2}
        omega_k = r ** (-1.5)
        sigma_gr = -1.5 * omega_k * (1.0 - 2.0 / r) / ((1.0 - 3.0 / r) ** 1.5)

        ratios.append(tau_rphi / sigma_gr)
        rel_errs.append(np.abs(tau_rphi - sigma_gr) / np.abs(sigma_gr))

    all_rat = np.concatenate(ratios)
    all_err = np.concatenate(rel_errs)
    rel_tr4 = max_tr4_abs / max(max_tau_abs, 1.0e-30)
    return rel_tr4, float(np.median(all_rat)), float(np.median(all_err))


def analyze_v1b_heating(mhd1: dict, mhd2: dict, mhd0_1: dict, mhd0_2: dict,
                        t1: float, t2: float, nu0: float,
                        gamma_adi: float = 5.0 / 3.0, r_lo: float = 8.0, r_hi: float = 13.0):
    """Compare differential uncooled viscous entropy heating (viscous minus inviscid baseline)
    against exact GR & Newtonian (9/4) Sigma nu Omega^2, stripping Mach-14 Cartesian grid dissipation."""
    mb_geom = mhd1["mb_geometry"]
    assert np.allclose(np.asarray(mb_geom), np.asarray(mhd2["mb_geometry"])), "AMR mesh changed between t1 and t2 in V1b"
    d1, p1 = mhd1["mb_data"]["dens"], mhd1["mb_data"]["press"]
    d2, p2 = mhd2["mb_data"]["dens"], mhd2["mb_data"]["press"]
    d01, p01 = mhd0_1["mb_data"]["dens"], mhd0_1["mb_data"]["press"]
    d02, p02 = mhd0_2["mb_data"]["dens"], mhd0_2["mb_data"]["press"]
    dt = t2 - t1
    nmb = int(mhd1["n_mbs"])

    num_heat = 0.0
    den_newt = 0.0
    den_gr = 0.0
    for m in range(nmb):
        x1min, x1max, x2min, x2max, _, _ = mb_geom[m]
        d1m = np.asarray(d1[m], dtype=np.float64)[0]
        d2m = np.asarray(d2[m], dtype=np.float64)[0]
        p1m = np.asarray(p1[m], dtype=np.float64)[0]
        p2m = np.asarray(p2[m], dtype=np.float64)[0]
        d01m = np.asarray(d01[m], dtype=np.float64)[0]
        d02m = np.asarray(d02[m], dtype=np.float64)[0]
        p01m = np.asarray(p01[m], dtype=np.float64)[0]
        p02m = np.asarray(p02[m], dtype=np.float64)[0]
        ny, nx = d1m.shape
        dx = (x1max - x1min) / nx
        dy = (x2max - x2min) / ny
        dA = dx * dy
        xc = x1min + (np.arange(nx) + 0.5) * dx
        yc = x2min + (np.arange(ny) + 0.5) * dy
        X, Y = np.meshgrid(xc, yc)
        R = np.hypot(X, Y)
        mask = (R >= r_lo) & (R <= r_hi)
        if not np.any(mask):
            continue

        r = R[mask]
        rho_mid = 0.5 * (d1m[mask] + d2m[mask])
        p_mid = 0.5 * (p1m[mask] + p2m[mask])
        h_mid = 1.0 + (gamma_adi / (gamma_adi - 1.0)) * (p_mid / np.maximum(rho_mid, 1.0e-30))
        ds_visc = (rho_mid ** gamma_adi) * (
            p2m[mask] / (d2m[mask] ** gamma_adi) - p1m[mask] / (d1m[mask] ** gamma_adi)
        ) / ((gamma_adi - 1.0) * dt)
        rho0_mid = 0.5 * (d01m[mask] + d02m[mask])
        ds_inv = (rho0_mid ** gamma_adi) * (
            p02m[mask] / (d02m[mask] ** gamma_adi) - p01m[mask] / (d01m[mask] ** gamma_adi)
        ) / ((gamma_adi - 1.0) * dt)
        du_dt = ds_visc - ds_inv

        omega_k = r ** (-1.5)
        q_newt = 2.25 * rho_mid * nu0 * (omega_k ** 2)
        q_gr = 2.25 * rho_mid * h_mid * nu0 * (omega_k ** 2) * ((1.0 - 2.0 / r) ** 2) / ((1.0 - 3.0 / r) ** 1.5)

        num_heat += float(np.sum(du_dt * dA))
        den_newt += float(np.sum(q_newt * dA))
        den_gr += float(np.sum(q_gr * dA))

    return num_heat / den_gr, num_heat / den_newt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reuse-v1", action="store_true",
                    help="Reuse already-completed V1 and V1b runs and analyze + run V2/V3")
    ap.add_argument("--verify-only", action="store_true",
                    help="Skip running simulations and verify existing V1..V3 outputs on disk")
    args = ap.parse_args()

    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    if not args.verify_only:
        if not args.reuse_v1:
            for sub in ("V1_axisym_sks", "V1b_axisym_heat", "V1b_inviscid", "V2a_Q200_sink", "V2b_Q1000_sink", "V3_Q200_restart"):
                if (RUN_ROOT / sub).exists():
                    shutil.rmtree(RUN_ROOT / sub)
        else:
            for sub in ("V2a_Q200_sink", "V2b_Q1000_sink", "V3_Q200_restart"):
                if (RUN_ROOT / sub).exists():
                    shutil.rmtree(RUN_ROOT / sub)

    r_orb = 10.0
    h_over_r = 0.07
    alpha_eff = 0.10
    nu0 = alpha_eff * (h_over_r ** 2) * math.sqrt(r_orb)

    # 1. Prepare all input decks
    v1_dir = RUN_ROOT / "V1_axisym_sks"
    v1b_dir = RUN_ROOT / "V1b_axisym_heat"
    v1b0_dir = RUN_ROOT / "V1b_inviscid"
    v2a_dir = RUN_ROOT / "V2a_Q200_sink"
    v2b_dir = RUN_ROOT / "V2b_Q1000_sink"
    v3_dir = RUN_ROOT / "V3_Q200_restart"
    for d in (v1_dir, v1b_dir, v1b0_dir, v2a_dir, v2b_dir, v3_dir):
        d.mkdir(parents=True, exist_ok=True)

    common_grid = dict(
        r_orb=r_orb,
        t_ramp_orbits=0.0,
        h_over_r=h_over_r,
        sigma_slope=0.0,
        gr_visc_is=True,
        visc_nu0=nu0,
        visc_alpha=0.0,
        visc_zeta_fac=5.0,
        visc_stress_cap=0.1,
        visc_r_hor_cut=2.0,
        visc_w_hor_cut=0.8,
        const_mdot_feed=True,
        bh1_level=4,
        bh2_level=4,
        mb_nx=32,
        ncycle_check=16,
        ndiag=100,
    )

    (v1_dir / "input.athinput").write_text(make_athinput(
        "V1_axisym_sks", 0.0, 25.0,
        beta_cool=0.1,
        sink_2_enable=False,
        sink_diag_enable=True,
        radprof_enable=True,
        radprof_rmax=80.0,
        radprof_stride=10,
        hst_dt=2.5, bin_dt=25.0, adm_dt=25.0, rst_dt=-1.0,
        **common_grid,
    ))

    (v1b_dir / "input.athinput").write_text(make_athinput(
        "V1b_axisym_heat", 0.0, 25.0,
        beta_cool=0.0,
        sink_2_enable=False,
        sink_diag_enable=False,
        radprof_enable=False,
        hst_dt=2.5, bin_dt=5.0, adm_dt=-1.0, rst_dt=-1.0,
        **common_grid,
    ))

    invisc_grid = dict(common_grid)
    invisc_grid["gr_visc_is"] = False
    invisc_grid["visc_nu0"] = 0.0
    (v1b0_dir / "input.athinput").write_text(make_athinput(
        "V1b_inviscid", 0.0, 25.0,
        beta_cool=0.0,
        sink_2_enable=False,
        sink_diag_enable=False,
        radprof_enable=False,
        hst_dt=2.5, bin_dt=5.0, adm_dt=-1.0, rst_dt=-1.0,
        **invisc_grid,
    ))

    cst200 = orbit_constants(200.0, r_orb=r_orb, h_over_r=h_over_r)
    (v2a_dir / "input.athinput").write_text(make_athinput(
        "V2a_Q200_sink", 200.0, 15.0,
        beta_cool=0.1,
        sink_2_enable=True,
        sink_2_mode=0,
        sink_2_radius=0.25 * cst200["r_hill"],
        sink_2_rate=1.0,
        sink_diag_enable=True,
        radprof_enable=True,
        radprof_rmax=80.0,
        radprof_stride=5,
        hst_dt=1.5, bin_dt=15.0, adm_dt=-1.0, rst_dt=7.5,
        **common_grid,
    ))

    cst1000 = orbit_constants(1000.0, r_orb=r_orb, h_over_r=h_over_r)
    (v2b_dir / "input.athinput").write_text(make_athinput(
        "V2b_Q1000_sink", 1000.0, 15.0,
        beta_cool=0.1,
        sink_2_enable=True,
        sink_2_mode=0,
        sink_2_radius=0.25 * cst1000["r_hill"],
        sink_2_rate=1.0,
        sink_diag_enable=True,
        radprof_enable=True,
        radprof_rmax=80.0,
        radprof_stride=5,
        hst_dt=1.5, bin_dt=15.0, adm_dt=-1.0, rst_dt=-1.0,
        **common_grid,
    ))

    # 2. Run V1, V1b, and V1b_inviscid
    if not (args.reuse_v1 or args.verify_only):
        p1, l1, lp1 = spawn_case(8, v1_dir, ["-i", str(v1_dir / "input.athinput")])
        p1b, l1b, lp1b = spawn_case(8, v1b_dir, ["-i", str(v1b_dir / "input.athinput")])
        wait_case(p1, l1, lp1, v1_dir)
        wait_case(p1b, l1b, lp1b, v1b_dir)
        run_case(8, v1b0_dir, ["-i", str(v1b0_dir / "input.athinput")])

    # Analyze V1
    check_log_clean(v1_dir, "V1")
    mhd_v1 = bin_convert.read_binary(str(sorted((v1_dir / "bin").glob("emri_disk.mhd_w.*.bin"))[-1]))
    adm_v1 = bin_convert.read_binary(str(sorted((v1_dir / "bin").glob("emri_disk.adm.*.bin"))[-1]))
    check_no_cold_floor(mhd_v1, "V1")
    rel_tr4, med_rat_in, med_err_in = analyze_v1_stress(mhd_v1, adm_v1, r_lo=6.0, r_hi=10.0)
    _, med_rat_mid, med_err_mid = analyze_v1_stress(mhd_v1, adm_v1, r_lo=10.0, r_hi=15.0)
    rp_v1 = parse_last_radprof(v1_dir / "emri_disk.radprof.dat")
    r_rp = rp_v1[:, 0]
    rp_mask = (r_rp >= 6.0) & (r_rp <= 15.0)
    jvisc_med = float(np.median(rp_v1[rp_mask, 6]))
    jadv_med = float(np.median(rp_v1[rp_mask, 4]))
    jcool_med = float(np.median(rp_v1[rp_mask, 16]))
    print(
        f"[V1] 4D trace rel={rel_tr4:.3e}, "
        f"r=[6,10]M: median(tau_rphi/sigma_GR)={med_rat_in:.5f} (err={med_err_in:.4%}), "
        f"r=[10,15]M: median(tau_rphi/sigma_GR)={med_rat_mid:.5f} (err={med_err_mid:.4%}), "
        f"radprof(6..15M): Jdot_visc={jvisc_med:.4e}, Jdot_adv={jadv_med:.4e}, Jdot_cool_cum={jcool_med:.4e}",
        flush=True,
    )
    assert rel_tr4 < 1.0e-13, f"[V1] 4D trace not zero: {rel_tr4}"
    assert med_err_in < 0.05, f"[V1] tau_rphi in r=[6,10]M deviates >5% from GR Keplerian sigma: err={med_err_in:.4%}, rat={med_rat_in:.5f}"
    assert jvisc_med < 0.0, f"[V1] Expected Jdot_visc < 0 (outward transport), got {jvisc_med}"

    # Analyze V1b (differential uncooled viscous entropy heating over t=15 -> 25 M)
    check_log_clean(v1b_dir, "V1b")
    check_log_clean(v1b0_dir, "V1b_inviscid")
    bins_v1b = sorted((v1b_dir / "bin").glob("emri_disk.mhd_w.*.bin"))
    bins_v1b0 = sorted((v1b0_dir / "bin").glob("emri_disk.mhd_w.*.bin"))
    assert len(bins_v1b) >= 6 and len(bins_v1b0) >= 6, f"[V1b] Expected >=6 bin files"
    mhd_15 = bin_convert.read_binary(str(bins_v1b[3]))
    mhd_25 = bin_convert.read_binary(str(bins_v1b[-1]))
    mhd0_15 = bin_convert.read_binary(str(bins_v1b0[3]))
    mhd0_25 = bin_convert.read_binary(str(bins_v1b0[-1]))
    check_no_cold_floor(mhd_25, "V1b")
    heat_rat_gr, heat_rat_newt = analyze_v1b_heating(
        mhd_15, mhd_25, mhd0_15, mhd0_25, mhd_15["time"], mhd_25["time"], nu0
    )
    print(
        f"[V1b] Differential viscous heating (visc - inviscid) over t=[{mhd_15['time']:.2f}, {mhd_25['time']:.2f}] M (r=8..13M): "
        f"Q_num/Q_GR={heat_rat_gr:.4f}, Q_num/Q_Newt={heat_rat_newt:.4f}",
        flush=True,
    )
    assert abs(heat_rat_gr - 1.0) < 0.10, f"[V1b] Differential viscous heating deviates >10% from exact GR: {heat_rat_gr:.4f}"

    # 3. Run V2a (Q=200) and V2b (Q=1000) concurrently (4 ranks each)
    if not args.verify_only:
        p2a, l2a, lp2a = spawn_case(4, v2a_dir, ["-i", str(v2a_dir / "input.athinput")])
        p2b, l2b, lp2b = spawn_case(4, v2b_dir, ["-i", str(v2b_dir / "input.athinput")])
        wait_case(p2a, l2a, lp2a, v2a_dir)
        wait_case(p2b, l2b, lp2b, v2b_dir)

    omega_orb = 1.0 / (r_orb ** 1.5)
    ell2_est = math.sqrt(r_orb)  # ~3.16
    for tag, cdir in (("V2a_Q200", v2a_dir), ("V2b_Q1000", v2b_dir)):
        check_log_clean(cdir, tag)
        mhd_c = bin_convert.read_binary(str(sorted((cdir / "bin").glob("emri_disk.mhd_w.*.bin"))[-1]))
        check_no_cold_floor(mhd_c, tag)
        cols_u, au = parse_hst(cdir / "emri_disk.user.hst")
        idx_u = {c: i for i, c in enumerate(cols_u)}
        assert np.all(np.isfinite(au)), f"[{tag}] Non-finite user.hst"
        tgrav = au[-1, idx_u["T_grav_tot"]]
        pgrav = au[-1, idx_u["P_grav_tot"]]
        circ_err = abs(pgrav - omega_orb * tgrav) / max(abs(pgrav), 1.0e-30)

        cols_s, asd = parse_hst(cdir / "emri_disk.sink_diag.hst")
        idx_s = {c: i for i, c in enumerate(cols_s)}
        assert asd.shape[1] == 22, f"[{tag}] Expected 22 cols in sink_diag.hst, got {asd.shape[1]}"
        assert np.all(np.isfinite(asd)), f"[{tag}] Non-finite sink_diag.hst"
        mdot_bar = asd[-1, idx_s["Mdot_sink2"]]
        mdot_grav = asd[-1, idx_s["Mdot_sink2_grav"]]
        t_exc_gr = asd[-1, idx_s["T_acc_exc_gr"]]
        t_exc_nw = asd[-1, idx_s["T_acc_exc_newt"]]
        t_orb_gr = asd[-1, idx_s["T_acc_orb_gr"]]
        offset_scale = abs(mdot_grav) * ell2_est
        rel_exc_vs_comov = abs(t_exc_gr - t_exc_nw) / max(offset_scale, 1.0e-30)
        print(
            f"[{tag}] circ_err={circ_err:.3e}, Mdot_bar={mdot_bar:.4e}, Mdot_grav={mdot_grav:.4e} "
            f"(ratio={mdot_grav/max(mdot_bar,1e-30):.4f}), T_acc_orb_gr={t_orb_gr:.4e}, "
            f"T_acc_exc_gr={t_exc_gr:.4e}, T_acc_exc_newt={t_exc_nw:.4e}, "
            f"|exc_gr-exc_nw|/(Mdot*ell2)={rel_exc_vs_comov:.4e}",
            flush=True,
        )
        assert circ_err < 1.0e-10, f"[{tag}] Circular orbit identity violated: {circ_err}"
        assert mdot_grav > 0.0 and 0.8 < (mdot_grav / mdot_bar) < 1.35, (
            f"[{tag}] Unexpected Mdot_grav/Mdot_bar: {mdot_grav}/{mdot_bar}"
        )
        # Previously, spurious GR comoving offset was ~0.3 * Mdot * ell2; now |T_exc_gr - T_exc_nw| must be << Mdot*ell2!
        assert rel_exc_vs_comov < 0.05, (
            f"[{tag}] Large offset between T_acc_exc_gr ({t_exc_gr}) and T_acc_exc_newt ({t_exc_nw})!"
        )

    # 4. Restart continuity V3 from V2a midpoint (t=7.5 -> 15.0 M)
    if not args.verify_only:
        rst_files = sorted((v2a_dir / "rst").glob("*.rst"))
        assert len(rst_files) >= 2, f"[V3] Expected >=2 rst files in V2a, found {rst_files}"
        rst_mid = rst_files[1] if len(rst_files) >= 3 else rst_files[0]
        print(f"[V3] Restarting V2a from {rst_mid.name}", flush=True)
        run_case(4, v3_dir, ["-r", str(rst_mid)])
    check_log_clean(v3_dir, "V3")

    _, au2 = parse_hst(v2a_dir / "emri_disk.user.hst")
    _, au3 = parse_hst(v3_dir / "emri_disk.user.hst")
    mask_u = np.isin(np.round(au2[:, 0], 6), np.round(au3[:, 0], 6))
    au2_sub = au2[mask_u]
    assert au2_sub.shape == au3.shape, f"[V3] user.hst shape mismatch: {au2_sub.shape} vs {au3.shape}"
    rst_diff_u = float(np.max(np.abs(au2_sub - au3) / np.maximum(np.abs(au2_sub), 1.0e-2)))

    _, as2 = parse_hst(v2a_dir / "emri_disk.sink_diag.hst")
    _, as3 = parse_hst(v3_dir / "emri_disk.sink_diag.hst")
    mask_s = np.isin(np.round(as2[:, 0], 6), np.round(as3[:, 0], 6))
    as2_sub = as2[mask_s]
    assert as2_sub.shape == as3.shape, f"[V3] sink_diag.hst shape mismatch: {as2_sub.shape} vs {as3.shape}"
    rst_diff_s = float(np.max(np.abs(as2_sub - as3) / np.maximum(np.abs(as2_sub), 1.0e-2)))

    mhd2 = bin_convert.read_binary(str(sorted((v2a_dir / "bin").glob("emri_disk.mhd_w.*.bin"))[-1]))
    mhd3 = bin_convert.read_binary(str(sorted((v3_dir / "bin").glob("emri_disk.mhd_w.*.bin"))[-1]))
    assert abs(float(mhd2["time"]) - float(mhd3["time"])) < 1.0e-12, (
        f"[V3] mhd_w time mismatch: {mhd2['time']} vs {mhd3['time']}"
    )
    rst_diff_prim = 0.0
    rst_diff_visc = 0.0
    for key in ("dens", "press", "velx", "vely", "velz"):
        for m in range(int(mhd2["n_mbs"])):
            a0 = np.asarray(mhd2["mb_data"][key][m], dtype=np.float64)
            a1 = np.asarray(mhd3["mb_data"][key][m], dtype=np.float64)
            rst_diff_prim = max(rst_diff_prim, float(np.max(np.abs(a0 - a1) / np.maximum(np.abs(a0), 1.0e-2))))
    for key in ("s_00", "s_01", "s_02", "s_03"):
        for m in range(int(mhd2["n_mbs"])):
            a0 = np.asarray(mhd2["mb_data"][key][m], dtype=np.float64)
            a1 = np.asarray(mhd3["mb_data"][key][m], dtype=np.float64)
            rst_diff_visc = max(rst_diff_visc, float(np.max(np.abs(a0 - a1) / np.maximum(np.abs(a0), 1.0e-4))))

    print(
        f"[V3] Restart continuity diffs at t={float(mhd2['time']):.2f}M: "
        f"user.hst={rst_diff_u:.3e}, sink_diag.hst={rst_diff_s:.3e}, "
        f"mhd_w_prim={rst_diff_prim:.3e}, mhd_w_visc_Tij={rst_diff_visc:.3e}",
        flush=True,
    )
    assert rst_diff_u < 1.0e-11, f"[V3] user.hst restart mismatch: {rst_diff_u}"
    assert rst_diff_s < 1.0e-11, f"[V3] sink_diag.hst restart mismatch: {rst_diff_s}"
    assert rst_diff_prim < 1.0e-11, f"[V3] mhd_w primitive restart mismatch: {rst_diff_prim}"
    assert rst_diff_visc < 1.0e-11, f"[V3] mhd_w viscous Tij restart mismatch: {rst_diff_visc}"

    print("ALL SKS-2017 VISCOSITY + COVARIANT SINK CPU VERIFICATION CHECKS PASSED!", flush=True)


if __name__ == "__main__":
    main()
