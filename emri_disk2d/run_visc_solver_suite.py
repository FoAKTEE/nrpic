#!/usr/bin/env python3
"""
Comprehensive verification, convergence, and 1..8 B200 GPU weak-scaling suite
for the covariant trace-free SKS-2017 simplified Israel-Stewart shear-viscosity
solver in AthenaK DynGRMHD.

Stages (select via --stage cpu | gpu1 | scale8 | plot | all):
  cpu    : 1D shear_wave convergence, 1D shear_gauss (SKS-2017 Fig. 1),
           1D sound_wave pure-shear trace-free attenuation, 1D viscous shock_tube
           (strong + moderate self-convergence)
  gpu1   : 2D Taylor-Green vortex convergence, 2D viscous KH/turbulence (Re=500),
           2D Kerr-Schild axisymmetric disk convergence (M/4, M/8, M/16 + zeta_0),
           and 1-GPU AMR EMRI-disk Ideal vs SKS-2017 throughput
  scale8 : 1, 2, 4, 8 B200 GPU weak scaling on uniform 2D viscous turbulence
           (2048x1024 = 2.1M cells/GPU -> 16.8M cells at 8 GPUs), Ideal vs SKS-2017
  plot   : Publication-grade cz-figure-style figures for paper & artifacts
"""

import argparse
import json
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
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/visc_solver_suite")
CPU_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_cpu/src/athena")
B200_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena")
MPIRUN_B200 = WT_ROOT / "scripts" / "mpirun_b200.sh"
MPI_BIN = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/bin/mpirun"
MPI_LIB = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/lib"
GCC_LIB = "/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354/lib64"
RESULTS_JSON = WT_ROOT / "emri_disk2d" / "visc_solver_suite_results.json"
PAPER_FIG_DIR = WT_ROOT / "emri_disk2d_paper" / "paper" / "figures"
ART_DIR = Path("/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/cf459606-9fb0-4c15-b1a7-c89dcc1bacfc")

sys.path.insert(0, str(WT_ROOT / "emri_disk2d"))
sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
from gen_emri_disk2d import make_athinput, orbit_constants  # noqa: E402
import bin_convert  # noqa: E402


def build_cpu_env():
    env = os.environ.copy()
    for k in list(env.keys()):
        if k.startswith(("SLURM_", "PMIX_", "PMI_")):
            env.pop(k, None)
    env["LD_LIBRARY_PATH"] = f"{MPI_LIB}:{GCC_LIB}:" + env.get("LD_LIBRARY_PATH", "")
    env["OMP_NUM_THREADS"] = "1"
    env["OMPI_MCA_pml"] = "ob1"
    env["OMPI_MCA_btl"] = "self,vader"
    return env


def run_cpu(rdir: Path, inp_text: str, nranks: int = 1):
    if rdir.exists():
        shutil.rmtree(rdir)
    rdir.mkdir(parents=True, exist_ok=True)
    inp = rdir / "input.athinput"
    inp.write_text(inp_text)
    cmd = [MPI_BIN, "--oversubscribe", "--bind-to", "none", "-np", str(nranks),
           str(CPU_EXE), "-i", str(inp), "-d", str(rdir)]
    t0 = time.perf_counter()
    with open(rdir / "stdout.log", "w") as lf:
        rc = subprocess.call(cmd, cwd=rdir, env=build_cpu_env(), stdout=lf, stderr=subprocess.STDOUT)
    dt_wall = time.perf_counter() - t0
    if rc != 0:
        print((rdir / "stdout.log").read_text()[-3000:], flush=True)
        raise RuntimeError(f"CPU run {rdir.name} failed with rc={rc}")
    check_stdout_clean(rdir)
    return dt_wall


def run_b200(rdir: Path, inp_text: str, ngpu: int = 1, gpu_ids: str | None = None):
    if rdir.exists():
        shutil.rmtree(rdir)
    rdir.mkdir(parents=True, exist_ok=True)
    inp = rdir / "input.athinput"
    inp.write_text(inp_text)
    env = os.environ.copy()
    if gpu_ids is not None:
        env["GPU_IDS"] = gpu_ids
    elif ngpu == 1:
        env["SINGLE_GPU_ID"] = os.environ.get("SINGLE_GPU_ID", "0")
    else:
        env["GPU_IDS"] = ",".join(str(i) for i in range(ngpu))
    cmd = [str(MPIRUN_B200), str(ngpu), str(rdir), str(B200_EXE), "-i", str(inp)]
    t0 = time.perf_counter()
    rc = subprocess.call(cmd, env=env)
    dt_wall = time.perf_counter() - t0
    if rc != 0:
        print((rdir / "stdout.log").read_text()[-3000:], flush=True)
        raise RuntimeError(f"B200 run {rdir.name} (ngpu={ngpu}) failed with rc={rc}")
    check_stdout_clean(rdir)
    return dt_wall


def check_stdout_clean(rdir: Path):
    txt = (rdir / "stdout.log").read_text(errors="ignore")
    c2p = txt.count("An error occurred during the primitive solve")
    nans = len(re.findall(r"\bnan\b", txt, flags=re.IGNORECASE))
    assert c2p == 0, f"[{rdir.name}] Found {c2p} C2P errors!"
    assert nans == 0, f"[{rdir.name}] Found NaN in stdout.log!"


def parse_perf(rdir: Path):
    txt = (rdir / "stdout.log").read_text(errors="ignore")
    zc = None
    cpu_t = None
    ncycles = None
    m_zc = re.search(r"zone-cycles/cpu_second\s*=\s*([0-9.eE+-]+)", txt)
    if m_zc:
        zc = float(m_zc.group(1))
    m_ct = re.search(r"cpu time used\s*=\s*([0-9.eE+-]+)", txt)
    if m_ct:
        cpu_t = float(m_ct.group(1))
    all_cyc = re.findall(r"cycle=(\d+)", txt)
    if all_cyc:
        ncycles = int(all_cyc[-1])
    return dict(zone_cycles_per_s=zc, cpu_time=cpu_t, ncycles=ncycles)


def make_bench_input(
    test_id: str,
    *,
    ndim: int = 1,
    nx1: int = 128,
    nx2: int = 1,
    mb_nx1: int = 64,
    mb_nx2: int = 1,
    x1min: float = 0.0,
    x1max: float = 1.0,
    x2min: float = 0.0,
    x2max: float = 1.0,
    bc1: str = "periodic",
    bc2: str = "periodic",
    gamma_adi: float = 4.0 / 3.0,
    cfl: float = 0.25,
    tlim: float = 0.5,
    nlim: int = -1,
    gr_visc_is: bool = True,
    visc_nu0: float = 1.0e-2,
    visc_zeta_const: float = 50.0,
    visc_stress_cap: float = 0.0,
    fofc: bool = True,
    reconstruct: str = "ppmx",
    bin_dt: float = 0.5,
    hst_dt: float = 0.05,
    extra_prob: dict | None = None,
) -> str:
    visc_block = ""
    if gr_visc_is:
        visc_block = f"""
nscalars        = 4
gr_visc_is      = true
visc_nu0        = {visc_nu0:.12g}
visc_alpha      = 0.0
visc_zeta_const = {visc_zeta_const:.12g}
visc_stress_cap = {visc_stress_cap:.6f}
visc_r_hor_cut  = -1.0
visc_w_hor_cut  = 1.0"""
    extra_str = ""
    if extra_prob:
        for k, v in extra_prob.items():
            extra_str += f"\n{k} = {v}"

    out_blocks = ""
    if hst_dt > 0.0:
        out_blocks += f"""
<output1>
file_type = hst
dt        = {hst_dt:.8g}
data_format = %20.15e
"""
    if bin_dt > 0.0:
        out_blocks += f"""
<output2>
file_type        = bin
variable         = mhd_w
id               = mhd_w
double_precision = true
dt               = {bin_dt:.8g}
"""
    return f"""<comment>
problem = SKS-2017 benchmark {test_id}

<job>
basename = bench

<mesh>
nghost = 4
nx1    = {nx1}
x1min  = {x1min:.12g}
x1max  = {x1max:.12g}
ix1_bc = {bc1}
ox1_bc = {bc1}

nx2    = {nx2}
x2min  = {x2min:.12g}
x2max  = {x2max:.12g}
ix2_bc = {bc2}
ox2_bc = {bc2}

nx3    = 1
x3min  = -0.5
x3max  = 0.5
ix3_bc = periodic
ox3_bc = periodic

<meshblock>
nx1 = {mb_nx1}
nx2 = {mb_nx2}
nx3 = 1

<time>
evolution  = dynamic
integrator = rk3
cfl_number = {cfl:.4f}
nlim       = {nlim}
tlim       = {tlim:.12g}
ndiag      = 200

<coord>
a      = 0.0
excise = false

<mhd>
eos             = ideal
dyn_eos         = ideal
dyn_error       = reset_floor
reconstruct     = {reconstruct}
rsolver         = hlle
dfloor          = 1.0e-10
tfloor          = 1.0e-10
dthreshold      = 1.02
gamma           = {gamma_adi:.15g}
dyn_scratch     = 1
fofc            = {"true" if fofc else "false"}
enforce_maximum = true
gamma_max       = 20.0{visc_block}

<adm>
dynamic = false

<problem>
pgen_name = gr_visc_bench
test_id   = {test_id}{extra_str}
{out_blocks}
"""


def stitch_1d(bin_path: Path):
    data = bin_convert.read_binary(str(bin_path))
    geom = data["mb_geometry"]
    md = data["mb_data"]
    nmb = int(data["n_mbs"])
    xs = []
    fields = {k: [] for k in md.keys()}
    for m in range(nmb):
        x0, x1 = float(geom[m][0]), float(geom[m][1])
        arr0 = np.asarray(md["dens"][m], dtype=np.float64)[0, 0, :]
        nx = len(arr0)
        dx = (x1 - x0) / nx
        xs.append(x0 + (np.arange(nx) + 0.5) * dx)
        for k in fields:
            fields[k].append(np.asarray(md[k][m], dtype=np.float64)[0, 0, :])
    x_all = np.concatenate(xs)
    order = np.argsort(x_all)
    out = {"time": float(data["time"]), "x": x_all[order]}
    for k in fields:
        out[k] = np.concatenate(fields[k])[order]
    return out


def stitch_2d(bin_path: Path, nx_tot: int, ny_tot: int, x1min=0.0, x1max=1.0, x2min=0.0, x2max=1.0):
    data = bin_convert.read_binary(str(bin_path))
    geom = data["mb_geometry"]
    md = data["mb_data"]
    nmb = int(data["n_mbs"])
    dx = (x1max - x1min) / nx_tot
    dy = (x2max - x2min) / ny_tot
    out = {"time": float(data["time"])}
    for k in md.keys():
        out[k] = np.zeros((ny_tot, nx_tot), dtype=np.float64)
    for m in range(nmb):
        x0, x1, y0, y1, _, _ = geom[m]
        arr0 = np.asarray(md["dens"][m], dtype=np.float64)[0]
        ny, nx = arr0.shape
        i0 = int(round((x0 - x1min) / dx))
        j0 = int(round((y0 - x2min) / dy))
        for k in md.keys():
            out[k][j0:j0 + ny, i0:i0 + nx] = np.asarray(md[k][m], dtype=np.float64)[0]
    out["x"] = x1min + (np.arange(nx_tot) + 0.5) * dx
    out["y"] = x2min + (np.arange(ny_tot) + 0.5) * dy
    return out


def compute_tau_tf_flat(d: dict):
    """Evaluate exact 4D trace-free tau^{0,TF}_{ij} in flat Minkowski from stitched mhd_w fields."""
    ux = d["velx"]
    uy = d["vely"]
    W = np.sqrt(1.0 + ux * ux + uy * uy)
    vtx, vty = ux / W, uy / W
    Txx, Txy, Tyy, Tzz = d["s_00"], d["s_01"], d["s_02"], d["s_03"]
    Dxx, Dxy, Dyy, Dzz = 1.0 + ux * ux, ux * uy, 1.0 + uy * uy, 1.0
    Duxx, Duxy, Duyy, Duzz = 1.0 - vtx * vtx, -vtx * vty, 1.0 - vty * vty, 1.0
    tr4 = Duxx * Txx + 2.0 * Duxy * Txy + Duyy * Tyy + Duzz * Tzz
    txx = Txx - (1.0 / 3.0) * tr4 * Dxx
    txy = Txy - (1.0 / 3.0) * tr4 * Dxy
    tyy = Tyy - (1.0 / 3.0) * tr4 * Dyy
    tzz = Tzz - (1.0 / 3.0) * tr4 * Dzz
    return txx, txy, tyy, tzz


def conv_orders(ns: list[int], errs: list[float]) -> list[float]:
    orders = []
    for i in range(1, len(ns)):
        orders.append(math.log(errs[i - 1] / max(errs[i], 1.0e-30)) / math.log(ns[i] / ns[i - 1]))
    return orders


def richardson_1d(ns: list[int], arrs: list[np.ndarray], scale: float = 1.0):
    """Unbiased consecutive coarse-vs-fine L1 diffs and 3-level Richardson orders."""
    diffs = []
    for k in range(len(ns) - 1):
        fac = ns[k + 1] // ns[k]
        fine_c = arrs[k + 1].reshape(ns[k], fac).mean(axis=1)
        diffs.append(float(np.mean(np.abs(arrs[k] - fine_c))) / max(scale, 1.0e-30))
    orders = []
    for k in range(len(diffs) - 1):
        orders.append(math.log(diffs[k] / max(diffs[k + 1], 1.0e-30)) / math.log(ns[k + 1] / ns[k]))
    return diffs, orders


def richardson_2d(ns: list[int], fields_list: list[tuple[np.ndarray, ...]], scale: float = 1.0):
    """Unbiased 2D consecutive coarse-vs-fine L1 diffs and 3-level Richardson orders."""
    diffs = []
    for k in range(len(ns) - 1):
        fac = ns[k + 1] // ns[k]
        n = ns[k]
        d_acc = 0.0
        for comp in range(len(fields_list[k])):
            fc = fields_list[k + 1][comp].reshape(n, fac, n, fac).mean(axis=(1, 3))
            d_acc += float(np.mean(np.abs(fields_list[k][comp] - fc)))
        diffs.append((d_acc / len(fields_list[k])) / max(scale, 1.0e-30))
    orders = []
    for k in range(len(diffs) - 1):
        orders.append(math.log(diffs[k] / max(diffs[k + 1], 1.0e-30)) / math.log(ns[k + 1] / ns[k]))
    return diffs, orders


def analyze_ks_disk_area_weighted(mhd_data: dict, adm_data: dict, r_lo: float = 6.0, r_hi: float = 15.0, nbins: int = 18):
    """Area-weighted curved Kerr-Schild shear stress analysis + radial profile + exact dx audit."""
    mb_geom = mhd_data["mb_geometry"]
    md = mhd_data["mb_data"]
    ad = adm_data["mb_data"]
    nmb = int(mhd_data["n_mbs"])

    r_list, w_list, rat_list, err_list, tau_list = [], [], [], [], []
    dx_vals = []
    for m in range(nmb):
        x1min, x1max, x2min, x2max, _, _ = mb_geom[m]
        rho_arr = np.asarray(md["dens"][m], dtype=np.float64)[0]
        ny, nx = rho_arr.shape
        dx = (x1max - x1min) / nx
        dy = (x2max - x2min) / ny
        xc = x1min + (np.arange(nx) + 0.5) * dx
        yc = x2min + (np.arange(ny) + 0.5) * dy
        X, Y = np.meshgrid(xc, yc)
        R = np.hypot(X, Y)
        mask = (R >= r_lo) & (R <= r_hi)
        if not np.any(mask):
            continue
        dx_vals.append(dx)
        x = X[mask]
        y = Y[mask]
        r = R[mask]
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
        uxx, uxy, uyy, uzz = gyy / det2, -gxy / det2, gxx / det2, 1.0 / gzz
        u_dx = gxx * ux + gxy * uy
        u_dy = gxy * ux + gyy * uy
        W = np.sqrt(1.0 + ux * u_dx + uy * u_dy)
        vtx, vty = ux / W, uy / W

        D_xx, D_xy, D_yy, D_zz = gxx + u_dx * u_dx, gxy + u_dx * u_dy, gyy + u_dy * u_dy, gzz
        Du_xx, Du_xy, Du_yy, Du_zz = uxx - vtx * vtx, uxy - vtx * vty, uyy - vty * vty, uzz
        tr4 = Du_xx * Txx + 2.0 * Du_xy * Txy + Du_yy * Tyy + Du_zz * Tzz
        t_xx = Txx - (1.0 / 3.0) * tr4 * D_xx
        t_xy = Txy - (1.0 / 3.0) * tr4 * D_xy
        t_yy = Tyy - (1.0 / 3.0) * tr4 * D_yy

        rhx, rhy = x / r, y / r
        phx, phy = -y / r, x / r
        tau_rphi = (rhx * phx) * t_xx + (rhx * phy + rhy * phx) * t_xy + (rhy * phy) * t_yy
        omega_k = r ** (-1.5)
        sigma_gr = -1.5 * omega_k * (1.0 - 2.0 / r) / ((1.0 - 3.0 / r) ** 1.5)

        r_list.append(r)
        w_list.append(np.full_like(r, dx * dy))
        rat_list.append(tau_rphi / sigma_gr)
        err_list.append(np.abs(tau_rphi - sigma_gr) / np.abs(sigma_gr))
        tau_list.append(tau_rphi)

    r_all = np.concatenate(r_list)
    w_all = np.concatenate(w_list)
    rat_all = np.concatenate(rat_list)
    err_all = np.concatenate(err_list)
    tau_all = np.concatenate(tau_list)

    def wmedian(vals, weights):
        idx = np.argsort(vals)
        v_s, w_s = vals[idx], weights[idx]
        cw = np.cumsum(w_s)
        return float(v_s[np.searchsorted(cw, 0.5 * cw[-1])])

    edges = np.linspace(r_lo, r_hi, nbins + 1)
    r_centers = 0.5 * (edges[:-1] + edges[1:])
    tau_prof = np.zeros(nbins, dtype=np.float64)
    rat_prof = np.zeros(nbins, dtype=np.float64)
    for b in range(nbins):
        bm = (r_all >= edges[b]) & (r_all < edges[b + 1])
        tau_prof[b] = float(np.sum(tau_all[bm] * w_all[bm]) / np.sum(w_all[bm]))
        rat_prof[b] = float(np.sum(rat_all[bm] * w_all[bm]) / np.sum(w_all[bm]))

    return dict(
        dx_annulus_min=float(min(dx_vals)),
        dx_annulus_max=float(max(dx_vals)),
        wmed_tau_over_sigma_GR=wmedian(rat_all, w_all),
        wmed_rel_err=wmedian(err_all, w_all),
        wl1_rel_err=float(np.sum(err_all * w_all) / np.sum(w_all)),
        tau_prof=tau_prof,
        r_bins=r_centers.tolist(),
        tau_over_sigma_prof=rat_prof.tolist(),
    )


def load_results() -> dict:
    if RESULTS_JSON.exists():
        return json.loads(RESULTS_JSON.read_text())
    return {}


def save_results(res: dict):
    RESULTS_JSON.write_text(json.dumps(res, indent=2) + "\n")


# ----------------------------------------------------------------------------------------
# STAGE CPU: Tests 1-4 (1D shear_wave, shear_gauss, sound_wave, shock_tube)
# ----------------------------------------------------------------------------------------
def run_stage_cpu(results: dict):
    print("=== STAGE CPU: 1D Relativistic Viscous Benchmarks ===", flush=True)
    base = RUN_ROOT / "cpu_1d"
    base.mkdir(parents=True, exist_ok=True)

    # Test 1a: 1D Shear-Wave Telegraph Convergence
    nu_sw, zeta_sw, amp_sw, tlim_sw = 1.0e-2, 50.0, 1.0e-4, 0.5
    kx = 2.0 * math.pi
    gamma_d = 0.5 * zeta_sw * (1.0 - math.sqrt(1.0 - 4.0 * nu_sw * kx * kx / zeta_sw))
    ns_sw = [32, 64, 128, 256]
    err_vy_sw, err_tau_sw, gam_err_sw = [], [], []
    for nx in ns_sw:
        cdir = base / f"T1a_shear_wave_N{nx}"
        inp = make_bench_input(
            "shear_wave", ndim=1, nx1=nx, mb_nx1=min(nx, 64),
            x1min=0.0, x1max=1.0, bc1="periodic",
            gamma_adi=4.0 / 3.0, cfl=0.20, tlim=tlim_sw,
            gr_visc_is=True, visc_nu0=nu_sw, visc_zeta_const=zeta_sw, visc_stress_cap=0.0,
            fofc=False, bin_dt=tlim_sw, hst_dt=-1.0,
            extra_prob=dict(rho0=1.0, p0=1.0, amp=amp_sw),
        )
        run_cpu(cdir, inp, nranks=1)
        d = stitch_1d(sorted((cdir / "bin").glob("bench.mhd_w.*.bin"))[-1])
        t = d["time"]
        x = d["x"]
        vy = d["vely"] / np.sqrt(1.0 + d["velx"]**2 + d["vely"]**2)
        vy_ex = amp_sw * math.exp(-gamma_d * t) * np.sin(kx * x)
        _, txy, _, _ = compute_tau_tf_flat(d)
        txy_ex = (zeta_sw / (zeta_sw - gamma_d)) * amp_sw * kx * math.exp(-gamma_d * t) * np.cos(kx * x)
        e_vy = float(np.mean(np.abs(vy - vy_ex))) / amp_sw
        e_tx = float(np.mean(np.abs(txy - txy_ex))) / (amp_sw * kx)
        # Measure Fourier mode decay rate
        a_num = 2.0 * float(np.mean(vy * np.sin(kx * x)))
        gam_num = -math.log(max(a_num / amp_sw, 1.0e-30)) / t
        err_vy_sw.append(e_vy)
        err_tau_sw.append(e_tx)
        gam_err_sw.append(abs(gam_num - gamma_d) / gamma_d)
    ord_vy = conv_orders(ns_sw, err_vy_sw)
    ord_tx = conv_orders(ns_sw, err_tau_sw)
    print(f"[T1a shear_wave] N={ns_sw}, L1_vy={err_vy_sw}, orders_vy={[round(o,2) for o in ord_vy]}, "
          f"gam_rel_err={gam_err_sw[-1]:.3e}", flush=True)
    results["T1a_shear_wave"] = dict(
        N=ns_sw, gamma_d_exact=gamma_d, L1_vy=err_vy_sw, orders_vy=ord_vy,
        L1_tau_xy=err_tau_sw, orders_tau_xy=ord_tx,
        gamma_rel_err=gam_err_sw,
    )

    # Test 1b: 1D SKS-2017 Spreading Gaussian Shear Layer (Fig. 1 of SKS-2017)
    nu_sg, zeta_sg, v0_sg, t0_sg, tlim_sg = 1.0e-2, 50.0, 0.1, 1.0, 3.0
    ns_sg = [64, 128, 256, 512]
    err_sg, vy_sg_list = [], []
    for nx in ns_sg:
        cdir = base / f"T1b_shear_gauss_N{nx}"
        inp = make_bench_input(
            "shear_gauss", ndim=1, nx1=nx, mb_nx1=min(nx, 64),
            x1min=-2.0, x1max=2.0, bc1="outflow",
            gamma_adi=4.0 / 3.0, cfl=0.25, tlim=tlim_sg,
            gr_visc_is=True, visc_nu0=nu_sg, visc_zeta_const=zeta_sg, visc_stress_cap=0.0,
            fofc=True, bin_dt=tlim_sg, hst_dt=-1.0,
            extra_prob=dict(rho0=1.0, p0=1.0, v0=v0_sg, t0=t0_sg),
        )
        run_cpu(cdir, inp, nranks=1)
        d = stitch_1d(sorted((cdir / "bin").glob("bench.mhd_w.*.bin"))[-1])
        t = d["time"]
        x = d["x"]
        vy = d["vely"] / np.sqrt(1.0 + d["velx"]**2 + d["vely"]**2)
        vy_ex = v0_sg * math.sqrt(t0_sg / (t0_sg + t)) * np.exp(-(x * x) / (4.0 * nu_sg * (t0_sg + t)))
        err_sg.append(float(np.mean(np.abs(vy - vy_ex))) / v0_sg)
        vy_sg_list.append(vy)
    # Unbiased 3-level Richardson convergence (Audit M3)
    rich_d_sg, rich_ord_sg = richardson_1d(ns_sg, vy_sg_list, scale=v0_sg)
    print(f"[T1b shear_gauss] N={ns_sg}, L1_vs_NR_Gauss={[round(e, 5) for e in err_sg]}, "
          f"rich_L1={rich_d_sg}, rich_orders={[round(o, 2) for o in rich_ord_sg]}", flush=True)
    results["T1b_shear_gauss"] = dict(
        N=ns_sg, L1_vs_NR_gauss=err_sg,
        rich_N=ns_sg[:-1], rich_L1=rich_d_sg, rich_orders=rich_ord_sg,
    )

    # Test 2: 1D Viscous Sound-Wave Pure-Shear Attenuation (Zero Bulk Viscosity Proof!)
    nu_ac, zeta_ac, amp_ac = 2.0e-3, 200.0, 1.0e-4
    gam_ac = 4.0 / 3.0
    h0_ac = 1.0 + (gam_ac / (gam_ac - 1.0)) * 1.0  # 5.0
    cs0_ac = math.sqrt(gam_ac / h0_ac)             # sqrt(4/15) = 0.516398
    # Causal check: cs0^2 + (4/3)*nu*zeta = 0.2667 + 0.5333 = 0.800 < 0.99
    roots = np.roots([1.0, zeta_ac, (cs0_ac**2 + (4.0 / 3.0) * nu_ac * zeta_ac) * kx**2,
                      zeta_ac * cs0_ac**2 * kx**2])
    osc_roots = [r for r in roots if abs(r.imag) > 1.0e-6]
    gamma_ac_exact = -float(osc_roots[0].real)  # damping rate > 0 (~ (2/3) nu k^2)
    omega_ac_exact = abs(float(osc_roots[0].imag))
    gamma_traceful_ref = nu_ac * kx * kx        # traceful SKS would give ~ nu k^2 (50% larger!)

    t1_ac = 0.5 / cs0_ac
    t2_ac = 2.5 / cs0_ac
    ns_ac = [32, 64, 128, 256]
    gam_ac_num_list, gam_ac_err_list = [], []
    for nx in ns_ac:
        cdir = base / f"T2_sound_wave_N{nx}"
        inp = make_bench_input(
            "sound_wave", ndim=1, nx1=nx, mb_nx1=min(nx, 64),
            x1min=0.0, x1max=1.0, bc1="periodic",
            gamma_adi=gam_ac, cfl=0.20, tlim=t2_ac,
            gr_visc_is=True, visc_nu0=nu_ac, visc_zeta_const=zeta_ac, visc_stress_cap=0.0,
            fofc=False, bin_dt=t1_ac, hst_dt=-1.0,
            extra_prob=dict(rho0=1.0, p0=1.0, amp=amp_ac),
        )
        run_cpu(cdir, inp, nranks=1)
        bf = sorted((cdir / "bin").glob("bench.mhd_w.*.bin"))
        d1 = stitch_1d(bf[1])   # t = 0.5/cs
        d2 = stitch_1d(bf[-1])  # t = 2.5/cs
        a1 = abs(2.0 * np.mean((d1["dens"] - 1.0) * np.exp(-1j * kx * d1["x"])))
        a2 = abs(2.0 * np.mean((d2["dens"] - 1.0) * np.exp(-1j * kx * d2["x"])))
        g_num = -math.log(max(a2 / max(a1, 1.0e-30), 1.0e-30)) / (d2["time"] - d1["time"])
        gam_ac_num_list.append(g_num)
        gam_ac_err_list.append(abs(g_num - gamma_ac_exact) / gamma_ac_exact)
    ord_ac = conv_orders(ns_ac, gam_ac_err_list)
    print(f"[T2 sound_wave] exact_TF={gamma_ac_exact:.6f} (traceful_ref={gamma_traceful_ref:.6f}), "
          f"num={[round(g,6) for g in gam_ac_num_list]}, rel_err={[f'{e:.3e}' for e in gam_ac_err_list]}, "
          f"orders={[round(o,2) for o in ord_ac]}", flush=True)
    results["T2_sound_wave"] = dict(
        N=ns_ac, gamma_exact_TF=gamma_ac_exact, gamma_traceful_ref=gamma_traceful_ref,
        omega_exact=omega_ac_exact, gamma_num=gam_ac_num_list,
        rel_err=gam_ac_err_list, orders=ord_ac,
    )

    # Test 3: 1D Relativistic Viscous Shock Tube (Strictly causal zeta=25: cs_L^2 + 4/3 nu zeta = 0.846 < 0.99)
    strong_profiles = {}
    for label, nu_s, use_v in [("inviscid", 0.0, False), ("nu2e-3", 2.0e-3, True), ("nu1e-2", 1.0e-2, True)]:
        cdir = base / f"T3a_shock_strong_{label}"
        inp = make_bench_input(
            "shock_tube", ndim=1, nx1=512, mb_nx1=64,
            x1min=-0.5, x1max=0.5, bc1="outflow",
            gamma_adi=5.0 / 3.0, cfl=0.30, tlim=0.35,
            gr_visc_is=use_v, visc_nu0=nu_s, visc_zeta_const=25.0, visc_stress_cap=0.1,
            fofc=True, bin_dt=0.35, hst_dt=-1.0,
            extra_prob=dict(xshock=0.0, dl=10.0, pl=13.33, vl=0.0, dr=1.0, pr=0.01, vr=0.0),
        )
        run_cpu(cdir, inp, nranks=2)
        d = stitch_1d(sorted((cdir / "bin").glob("bench.mhd_w.*.bin"))[-1])
        vx = d["velx"] / np.sqrt(1.0 + d["velx"]**2)
        prof_info = dict(
            max_vx=float(np.max(vx)),
            min_rho=float(np.min(d["dens"])),
            max_rho=float(np.max(d["dens"])),
        )
        if use_v:
            txx, txy, tyy, tzz = compute_tau_tf_flat(d)
            sym_err = float(np.max(np.abs(tyy - tzz))) / max(float(np.max(np.abs(txx))), 1.0e-30)
            prof_info["tyy_tzz_sym_err"] = sym_err
            prof_info["peak_tau_xx"] = float(np.min(txx))
        strong_profiles[label] = prof_info

    # Test 3b: Moderate viscous shock Richardson convergence (N=128, 256, 512, 1024; causal sum = 0.590)
    ns_sh = [128, 256, 512, 1024]
    sh_rho_list, sh_vx_list = [], []
    for nx in ns_sh:
        cdir = base / f"T3b_shock_conv_N{nx}"
        inp = make_bench_input(
            "shock_tube", ndim=1, nx1=nx, mb_nx1=64,
            x1min=-0.5, x1max=0.5, bc1="outflow",
            gamma_adi=5.0 / 3.0, cfl=0.30, tlim=0.35,
            gr_visc_is=True, visc_nu0=5.0e-3, visc_zeta_const=50.0, visc_stress_cap=0.1,
            fofc=True, bin_dt=0.35, hst_dt=-1.0,
            extra_prob=dict(xshock=0.0, dl=4.0, pl=1.0, vl=0.0, dr=1.0, pr=0.1, vr=0.0),
        )
        run_cpu(cdir, inp, nranks=2)
        d = stitch_1d(sorted((cdir / "bin").glob("bench.mhd_w.*.bin"))[-1])
        sh_rho_list.append(d["dens"])
        sh_vx_list.append(d["velx"] / np.sqrt(1.0 + d["velx"]**2))
    sh_d_rho, sh_ord_rho = richardson_1d(ns_sh, sh_rho_list, scale=1.0)
    sh_d_vx, sh_ord_vx = richardson_1d(ns_sh, sh_vx_list, scale=1.0)
    print(f"[T3 shock_tube] strong={strong_profiles}\n"
          f"                rich N={ns_sh[:-1]}, L1_rho={sh_d_rho}, rich_ord_rho={[round(o,2) for o in sh_ord_rho]}, "
          f"L1_vx={sh_d_vx}, rich_ord_vx={[round(o,2) for o in sh_ord_vx]}", flush=True)
    results["T3_shock_tube"] = dict(
        strong=strong_profiles,
        rich_N=ns_sh[:-1], ref_N=ns_sh[-1],
        rich_L1_rho=sh_d_rho, rich_ord_rho=sh_ord_rho,
        rich_L1_vx=sh_d_vx, rich_ord_vx=sh_ord_vx,
    )
    save_results(results)


# ----------------------------------------------------------------------------------------
# STAGE GPU1: Tests 4-7 (2D Taylor-Green, 2D KH Roll-up, 2D Curved KS Disk, CPU-GPU Parity, AMR)
# ----------------------------------------------------------------------------------------
def run_stage_gpu1(results: dict):
    print("=== STAGE GPU1: 2D Taylor-Green, KH Roll-up, Curved Kerr-Schild Disk & CPU-GPU Parity ===", flush=True)
    base = RUN_ROOT / "gpu1_2d"
    base.mkdir(parents=True, exist_ok=True)

    # Test 4a: 2D Taylor-Green Vortex Convergence (Strictly causal zeta=25: cs^2 + 4/3 nu zeta = 0.643 < 0.99)
    nu_tg, zeta_tg, v0_tg, tlim_tg = 5.0e-3, 25.0, 0.05, 1.0
    gam_tg = 5.0 / 3.0
    k2_tg = 2.0 * (2.0 * math.pi) ** 2  # 8 pi^2
    gam_v_tg = 0.5 * zeta_tg * (1.0 - math.sqrt(1.0 - 4.0 * nu_tg * k2_tg / zeta_tg))
    gam_ek_exact = 2.0 * gam_v_tg

    ns_tg = [32, 64, 128, 256]
    tg_ek_err, tg_econs_hst, tg_snaps = [], [], []
    for n in ns_tg:
        cdir = base / f"T4a_taylor_green_N{n}"
        inp = make_bench_input(
            "taylor_green", ndim=2, nx1=n, nx2=n, mb_nx1=min(n, 64), mb_nx2=min(n, 64),
            x1min=0.0, x1max=1.0, x2min=0.0, x2max=1.0, bc1="periodic", bc2="periodic",
            gamma_adi=gam_tg, cfl=0.30, tlim=tlim_tg,
            gr_visc_is=True, visc_nu0=nu_tg, visc_zeta_const=zeta_tg, visc_stress_cap=0.0,
            fofc=False, bin_dt=0.1, hst_dt=0.1,
            extra_prob=dict(rho0=1.0, p0=1.0, v0=v0_tg),
        )
        run_b200(cdir, inp, ngpu=1)
        bf = sorted((cdir / "bin").glob("bench.mhd_w.*.bin"))
        d1 = stitch_2d(bf[1], n, n)    # t = 0.1
        df = stitch_2d(bf[-1], n, n)   # t = 1.0
        hst = np.loadtxt(cdir / "bench.mhd.hst")
        # Total conserved energy (u0[IEN], includes E_visc) from double-precision .hst
        et0_hst, etf_hst = float(hst[0, 6]), float(hst[-1, 6])
        tg_econs_hst.append(abs(etf_hst - et0_hst) / max(abs(et0_hst), 1.0e-30))

        def ek_only(d):
            ux, uy = d["velx"], d["vely"]
            W = np.sqrt(1.0 + ux * ux + uy * uy)
            vx, vy = ux / W, uy / W
            rho, p = d["dens"], d["press"]
            h = 1.0 + (gam_tg / (gam_tg - 1.0)) * p / rho
            return float(np.mean(0.5 * rho * h * (vx * vx + vy * vy)))

        ek1 = ek_only(d1)
        ekf = ek_only(df)
        gam_ek_num = -math.log(max(ekf / max(ek1, 1.0e-30), 1.0e-30)) / (df["time"] - d1["time"])
        tg_ek_err.append(abs(gam_ek_num - gam_ek_exact) / gam_ek_exact)
        W_f = np.sqrt(1.0 + df["velx"]**2 + df["vely"]**2)
        tg_snaps.append((df["velx"] / W_f, df["vely"] / W_f))
    tg_rich_d, tg_rich_ord = richardson_2d(ns_tg, tg_snaps, scale=v0_tg)
    print(f"[T4a taylor_green] N={ns_tg}, zeta={zeta_tg}, Ek_rate_err={[f'{e:.3e}' for e in tg_ek_err]}, "
          f"rich_L1_v={tg_rich_d}, rich_orders={[round(o,2) for o in tg_rich_ord]}, "
          f"E_cons_hst={max(tg_econs_hst):.2e}", flush=True)
    results["T4a_taylor_green"] = dict(
        N=ns_tg, nu=nu_tg, zeta=zeta_tg, gam_ek_exact=gam_ek_exact, ek_rate_rel_err=tg_ek_err,
        rich_N=ns_tg[:-1], rich_L1_v=tg_rich_d, rich_orders=tg_rich_ord,
        max_energy_drift_hst=max(tg_econs_hst),
    )

    # Test 4b: 2D Relativistic Viscous Kelvin-Helmholtz Shear-Layer Roll-up (Re_L = 500, Re_a = 12.5)
    nu_kh, zeta_kh, v0_kh, tlim_kh = 4.0e-4, 50.0, 0.20, 6.0
    ns_kh = [128, 256, 512]
    kh_summary = {}
    kh_fields = []
    for n in ns_kh:
        cdir = base / f"T4b_kh_rollup_Re500_N{n}"
        inp = make_bench_input(
            "kh_turb", ndim=2, nx1=n, nx2=n, mb_nx1=64, mb_nx2=64,
            x1min=0.0, x1max=1.0, x2min=0.0, x2max=1.0, bc1="periodic", bc2="periodic",
            gamma_adi=5.0 / 3.0, cfl=0.35, tlim=tlim_kh,
            gr_visc_is=True, visc_nu0=nu_kh, visc_zeta_const=zeta_kh, visc_stress_cap=0.1,
            fofc=True, bin_dt=1.0, hst_dt=0.25,
            extra_prob=dict(rho0=1.0, p0=1.0, v0=v0_kh, amp=0.02, drho_kh=0.25, a_sh=0.025, sig_y=0.05),
        )
        wall = run_b200(cdir, inp, ngpu=1)
        bf = sorted((cdir / "bin").glob("bench.mhd_w.*.bin"))
        ek_ts, m_ts = [], []
        for bp in bf:
            d = stitch_2d(bp, n, n)
            W = np.sqrt(1.0 + d["velx"]**2 + d["vely"]**2)
            vx, vy = d["velx"] / W, d["vely"] / W
            ek_ts.append((d["time"], float(np.mean(0.5 * d["dens"] * (vx * vx + vy * vy)))))
            m_ts.append(float(np.mean(d["dens"] * W)))
        df = stitch_2d(bf[-1], n, n)
        W_f = np.sqrt(1.0 + df["velx"]**2 + df["vely"]**2)
        vx_f, vy_f = df["velx"] / W_f, df["vely"] / W_f
        fx = np.fft.fft2(vx_f) / (n * n)
        fy = np.fft.fft2(vy_f) / (n * n)
        p2d = 0.5 * (np.abs(fx)**2 + np.abs(fy)**2)
        freq = np.fft.fftfreq(n, d=1.0 / n)
        KX, KY = np.meshgrid(freq, freq)
        KM = np.round(np.hypot(KX, KY)).astype(int)
        k_bins = list(range(1, 33))
        ek_spec = [float(np.sum(p2d[KM == kb])) for kb in k_bins]
        dx = 1.0 / n
        dvydx = (np.roll(vy_f, -1, axis=1) - np.roll(vy_f, 1, axis=1)) / (2.0 * dx)
        dvxdy = (np.roll(vx_f, -1, axis=0) - np.roll(vx_f, 1, axis=0)) / (2.0 * dx)
        enstrophy = float(np.mean((dvydx - dvxdy) ** 2))
        kh_summary[str(n)] = dict(
            wall_s=wall,
            mass_drift=abs(m_ts[-1] - m_ts[0]) / m_ts[0],
            ek_t=[e[0] for e in ek_ts],
            ek_val=[e[1] for e in ek_ts],
            enstrophy_final=enstrophy,
            k_bins=k_bins,
            E_k=ek_spec,
        )
        kh_fields.append((df["dens"], vx_f, vy_f))
    z128 = kh_summary["128"]["enstrophy_final"]
    z256 = kh_summary["256"]["enstrophy_final"]
    z512 = kh_summary["512"]["enstrophy_final"]
    z_rich_ord = math.log(abs(z128 - z256) / max(abs(z256 - z512), 1.0e-30)) / math.log(2.0)
    kh_d_rho, kh_ord_rho = richardson_2d(ns_kh, [(f[0],) for f in kh_fields], scale=1.0)
    kh_d_v, kh_ord_v = richardson_2d(ns_kh, [(f[1], f[2]) for f in kh_fields], scale=v0_kh)
    print(f"[T4b kh_rollup Re_L=500] enstrophy(128,256,512)={[round(z128,4), round(z256,4), round(z512,4)]}, "
          f"Z_rich_ord={z_rich_ord:.2f}, rich_ord_rho={kh_ord_rho[0]:.2f}, rich_ord_v={kh_ord_v[0]:.2f}", flush=True)
    results["T4b_kh_rollup"] = dict(
        Re_L=500.0, Re_a=12.5, nu=nu_kh, zeta=zeta_kh, runs=kh_summary,
        enstrophy_rich_order=z_rich_ord,
        rich_L1_rho=kh_d_rho, rich_ord_rho=kh_ord_rho,
        rich_L1_v=kh_d_v, rich_ord_v=kh_ord_v,
    )

    # Test 5a: Genuine Uniform-Annulus Kerr-Schild Axisymmetric Disk Spatial Convergence (Audit C1)
    # Uniformly refine ENTIRE hierarchy via base_nx = 128, 256, 512 with bh1_level=3, r_lev3=16 M, mb_nx=64
    # => EVERY cell in r in [6, 15] M sits on a SINGLE UNIFORM LEVEL L3 with dx = M/4, M/8, M/16!
    from verify_sks_visc_cpu import check_no_cold_floor
    nu_disk = 0.10 * (0.07 ** 2) * math.sqrt(10.0)
    disk_res = {}
    tau_profs = []
    for bnx, tag in [(128, "M4"), (256, "M8"), (512, "M16")]:
        cdir = base / f"T5a_ks_disk_{tag}"
        inp = make_athinput(
            f"T5a_ks_disk_{tag}", 0.0, 100.0,
            r_orb=10.0, t_ramp_orbits=0.0, h_over_r=0.07, sigma_slope=0.0,
            gr_visc_is=True, visc_nu0=nu_disk, visc_alpha=0.0,
            visc_zeta_fac=5.0, visc_stress_cap=0.1,
            beta_cool=0.1, const_mdot_feed=True,
            sink_2_enable=False, sink_diag_enable=True, radprof_enable=True,
            radprof_rmax=80.0, radprof_stride=20,
            base_nx=bnx, bh1_level=3, bh2_level=3, mb_nx=64,
            r_lev1=64.0, r_lev2=32.0, r_lev3=16.0, r_lev4=-1.0,
            hst_dt=5.0, bin_dt=100.0, adm_dt=100.0, rst_dt=-1.0, ndiag=500,
        )
        inp = inp.replace("id        = mhd_w", "id        = mhd_w\ndouble_precision = true")
        inp = inp.replace("id        = adm", "id        = adm\ndouble_precision = true")
        wall = run_b200(cdir, inp, ngpu=1)
        mhd = bin_convert.read_binary(str(sorted((cdir / "bin").glob("emri_disk.mhd_w.*.bin"))[-1]))
        adm = bin_convert.read_binary(str(sorted((cdir / "bin").glob("emri_disk.adm.*.bin"))[-1]))
        check_no_cold_floor(mhd, f"T5a_{tag}", r_min=(4.0 if tag == "M4" else 2.5))
        st = analyze_ks_disk_area_weighted(mhd, adm, r_lo=6.0, r_hi=15.0)
        assert abs(st["dx_annulus_min"] - st["dx_annulus_max"]) < 1.0e-12, f"Non-uniform annulus in {tag}: {st}"
        tau_profs.append(st["tau_prof"])
        disk_res[tag] = dict(
            base_nx=bnx, bh1_level=3,
            dx_annulus=st["dx_annulus_min"],
            wall_s=wall,
            wmed_tau_over_sigma_GR=st["wmed_tau_over_sigma_GR"],
            wmed_rel_err=st["wmed_rel_err"],
            wl1_rel_err=st["wl1_rel_err"],
            r_bins=st["r_bins"],
            tau_over_sigma_prof=st["tau_over_sigma_prof"],
        )
    # 3-level Richardson convergence of azimuthally averaged tau_{r,phi}(r) across M/4, M/8, M/16
    d_48 = float(np.mean(np.abs(tau_profs[0] - tau_profs[1])))
    d_816 = float(np.mean(np.abs(tau_profs[1] - tau_profs[2])))
    t5a_rich_ord = math.log(d_48 / max(d_816, 1.0e-30)) / math.log(2.0)

    # Test 5b: Relaxation-rate zeta_0 convergence on uniform-annulus M/8 (base_nx=256, bh1_level=3, r_lev3=16 M)
    zeta_res = {}
    for zfac in (2.5, 5.0, 10.0):
        ztag = f"z{str(zfac).replace('.', 'p')}"
        cdir = base / f"T5b_ks_disk_M8_{ztag}"
        inp = make_athinput(
            f"T5b_M8_{ztag}", 0.0, 100.0,
            r_orb=10.0, t_ramp_orbits=0.0, h_over_r=0.07, sigma_slope=0.0,
            gr_visc_is=True, visc_nu0=nu_disk, visc_alpha=0.0,
            visc_zeta_fac=zfac, visc_stress_cap=0.1,
            beta_cool=0.1, const_mdot_feed=True,
            sink_2_enable=False, sink_diag_enable=True, radprof_enable=False,
            base_nx=256, bh1_level=3, bh2_level=3, mb_nx=64,
            r_lev1=64.0, r_lev2=32.0, r_lev3=16.0, r_lev4=-1.0,
            hst_dt=5.0, bin_dt=100.0, adm_dt=100.0, rst_dt=-1.0, ndiag=500,
        )
        inp = inp.replace("id        = mhd_w", "id        = mhd_w\ndouble_precision = true")
        inp = inp.replace("id        = adm", "id        = adm\ndouble_precision = true")
        run_b200(cdir, inp, ngpu=1)
        mhd = bin_convert.read_binary(str(sorted((cdir / "bin").glob("emri_disk.mhd_w.*.bin"))[-1]))
        adm = bin_convert.read_binary(str(sorted((cdir / "bin").glob("emri_disk.adm.*.bin"))[-1]))
        check_no_cold_floor(mhd, f"T5b_{ztag}")
        st = analyze_ks_disk_area_weighted(mhd, adm, r_lo=6.0, r_hi=15.0)
        zeta_res[str(zfac)] = dict(
            dx_annulus=st["dx_annulus_min"],
            wmed_tau_over_sigma_GR=st["wmed_tau_over_sigma_GR"],
            wmed_rel_err=st["wmed_rel_err"],
            wl1_rel_err=st["wl1_rel_err"],
            r_bins=st["r_bins"],
            tau_over_sigma_prof=st["tau_over_sigma_prof"],
        )
    print(f"[T5 ks_disk] spatial={disk_res}, tau_rich_ord={t5a_rich_ord:.2f} (d48={d_48:.3e}, d816={d_816:.3e})\n"
          f"             zeta_conv={zeta_res}", flush=True)
    results["T5_ks_disk"] = dict(
        spatial=disk_res, tau_prof_rich_diffs=[d_48, d_816], tau_prof_rich_order=t5a_rich_ord,
        zeta_conv=zeta_res,
    )

    # Test 7: Formal Float64 CPU-vs-GPU Parity Cross-Check (Audit M7)
    # Covers: (a) T3a strong viscous shock (active stress cap + FOFC),
    #         (b) T4a 2D Taylor-Green (plm), and (c) 2D curved Kerr-Schild disk (excision + cooling + plm)
    parity_res = {}
    parity_specs = [
        ("shock_strong_cap", make_bench_input(
            "shock_tube", ndim=1, nx1=256, mb_nx1=64,
            x1min=-0.5, x1max=0.5, bc1="outflow",
            gamma_adi=5.0 / 3.0, cfl=0.30, tlim=0.25,
            gr_visc_is=True, visc_nu0=1.0e-2, visc_zeta_const=25.0, visc_stress_cap=0.1,
            fofc=True, reconstruct="plm", bin_dt=0.25, hst_dt=-1.0,
            extra_prob=dict(xshock=0.0, dl=10.0, pl=13.33, vl=0.0, dr=1.0, pr=0.01, vr=0.0),
        ), "bench"),
        ("taylor_green_2d", make_bench_input(
            "taylor_green", ndim=2, nx1=32, nx2=32, mb_nx1=32, mb_nx2=32,
            x1min=0.0, x1max=1.0, x2min=0.0, x2max=1.0, bc1="periodic", bc2="periodic",
            gamma_adi=5.0 / 3.0, cfl=0.30, tlim=0.5,
            gr_visc_is=True, visc_nu0=5.0e-3, visc_zeta_const=25.0, visc_stress_cap=0.0,
            fofc=False, reconstruct="plm", bin_dt=0.5, hst_dt=-1.0,
            extra_prob=dict(rho0=1.0, p0=1.0, v0=0.05),
        ), "bench"),
        ("ks_disk_curved", make_athinput(
            "T7_ks_parity", 0.0, 5.0,
            r_orb=10.0, t_ramp_orbits=0.0, h_over_r=0.07, sigma_slope=0.0,
            gr_visc_is=True, visc_nu0=nu_disk, visc_alpha=0.0,
            visc_zeta_fac=5.0, visc_stress_cap=0.1,
            beta_cool=0.1, const_mdot_feed=True,
            sink_2_enable=False, sink_diag_enable=False, radprof_enable=False,
            base_nx=128, bh1_level=3, bh2_level=3, mb_nx=64,
            r_lev1=64.0, r_lev2=32.0, r_lev3=16.0, r_lev4=-1.0,
            hst_dt=5.0, bin_dt=5.0, adm_dt=-1.0, rst_dt=-1.0, ndiag=200,
        ).replace("reconstruct     = ppmx", "reconstruct     = plm")
         .replace("id        = mhd_w", "id        = mhd_w\ndouble_precision = true"), "emri_disk"),
    ]
    for pname, pinp, bpref in parity_specs:
        d_cpu = base / f"T7_parity_{pname}_cpu"
        d_gpu = base / f"T7_parity_{pname}_gpu"
        run_cpu(d_cpu, pinp, nranks=1)
        run_b200(d_gpu, pinp, ngpu=1)
        bc = bin_convert.read_binary(str(sorted((d_cpu / "bin").glob(f"{bpref}.mhd_w.*.bin"))[-1]))
        bg = bin_convert.read_binary(str(sorted((d_gpu / "bin").glob(f"{bpref}.mhd_w.*.bin"))[-1]))
        var_diffs = {}
        max_all = 0.0
        for k in ["dens", "velx", "vely", "press", "s_00", "s_01", "s_02", "s_03"]:
            ac = np.concatenate([np.asarray(x, dtype=np.float64).ravel() for x in bc["mb_data"][k]])
            ag = np.concatenate([np.asarray(x, dtype=np.float64).ravel() for x in bg["mb_data"][k]])
            mdiff = float(np.max(np.abs(ag - ac)))
            var_diffs[k] = mdiff
            max_all = max(max_all, mdiff)
        parity_res[pname] = dict(max_abs_diff=max_all, per_var=var_diffs)
        assert max_all < 1.0e-10, f"[T7 {pname}] CPU-GPU parity failed: max_abs_diff={max_all}"
    parity_summary = {k: f"{v['max_abs_diff']:.3e}" for k, v in parity_res.items()}
    print(f"[T7 CPU-vs-GPU float64 parity] {parity_summary}", flush=True)
    results["T7_cpu_gpu_parity"] = parity_res

    # Test 6a: 1-GPU AMR EMRI-disk Ideal vs SKS-2017 Throughput Overhead (Q=200, M/16, 64^2 MB, 0.5 orbit)
    cst200 = orbit_constants(200.0, r_orb=10.0, h_over_r=0.07)
    amr_oh = {}
    for mode, use_v in [("ideal", False), ("sks_visc", True)]:
        cdir = base / f"T6a_amr_emri_{mode}"
        inp = make_athinput(
            f"T6a_amr_emri_{mode}", 200.0, 0.5 * cst200["t_orb"],
            r_orb=10.0, t_ramp_orbits=0.5, h_over_r=0.07, sigma_slope=0.0,
            gr_visc_is=use_v, visc_nu0=(nu_disk if use_v else 0.0), visc_alpha=0.0,
            visc_zeta_fac=5.0, visc_stress_cap=0.1,
            beta_cool=0.1, const_mdot_feed=True,
            sink_2_enable=True, sink_2_radius=0.25 * cst200["r_hill"], sink_2_rate=1.0, sink_2_mode=0,
            sink_diag_enable=True, radprof_enable=False,
            bh1_level=5, bh2_level=5, mb_nx=64,
            hst_dt=0.1 * cst200["t_orb"], bin_dt=-1.0, adm_dt=-1.0, rst_dt=-1.0, ndiag=500,
        )
        wall = run_b200(cdir, inp, ngpu=1)
        perf = parse_perf(cdir)
        amr_oh[mode] = dict(wall_s=wall, orb_per_hr=0.5 / (wall / 3600.0), **perf)
    amr_oh["visc_wall_overhead_pct"] = 100.0 * (amr_oh["sks_visc"]["wall_s"] / amr_oh["ideal"]["wall_s"] - 1.0)
    amr_oh["visc_zc_overhead_pct"] = 100.0 * (amr_oh["ideal"]["zone_cycles_per_s"] / amr_oh["sks_visc"]["zone_cycles_per_s"] - 1.0)
    print(f"[T6a AMR EMRI 1-GPU] ideal={amr_oh['ideal']['orb_per_hr']:.1f} orb/hr ({amr_oh['ideal']['zone_cycles_per_s']:.3e} zc/s), "
          f"sks_visc={amr_oh['sks_visc']['orb_per_hr']:.1f} orb/hr ({amr_oh['sks_visc']['zone_cycles_per_s']:.3e} zc/s), "
          f"zc_overhead={amr_oh['visc_zc_overhead_pct']:+.1f}%, wall_overhead={amr_oh['visc_wall_overhead_pct']:+.1f}%", flush=True)
    results["T6a_amr_overhead"] = amr_oh
    save_results(results)


# ----------------------------------------------------------------------------------------
# STAGE SCALE8: Multi-GPU B200 Weak Scaling (1, 2, 4, 8 GPUs, Ideal vs SKS-2017, 3 repeats x 1000 cycles)
# ----------------------------------------------------------------------------------------
def run_stage_scale8(results: dict):
    print("=== STAGE SCALE8: 1..8 B200 GPU Weak Scaling (3 repeats x 1000 cycles, Ideal vs SKS-2017) ===", flush=True)
    base = RUN_ROOT / "scale8_b200"
    base.mkdir(parents=True, exist_ok=True)

    configs = [
        (1, 2048, 1024, 2.0, 1.0),
        (2, 2048, 2048, 2.0, 2.0),
        (4, 4096, 2048, 4.0, 2.0),
        (8, 4096, 4096, 4.0, 4.0),
    ]
    nlim_ws = 1000
    n_rep = 3
    ws_out = {"cells_per_gpu": 2048 * 1024, "mb_nx": 128, "nlim": nlim_ws, "n_repeats": n_rep,
              "node": "gb211 (single-node NVLink, uniform 2D KH load)", "ideal": [], "sks_visc": []}

    for mode, use_v in [("ideal", False), ("sks_visc", True)]:
        base_zc = None
        for ngpu, nx1, nx2, lx, ly in configs:
            zc_reps, wall_reps, cpu_reps = [], [], []
            for rep in range(n_rep):
                cdir = base / f"WS_{mode}_g{ngpu}_r{rep}"
                inp = make_bench_input(
                    "kh_turb", ndim=2, nx1=nx1, nx2=nx2, mb_nx1=128, mb_nx2=128,
                    x1min=0.0, x1max=lx, x2min=0.0, x2max=ly, bc1="periodic", bc2="periodic",
                    gamma_adi=5.0 / 3.0, cfl=0.35, tlim=10.0, nlim=nlim_ws,
                    gr_visc_is=use_v, visc_nu0=(4.0e-4 if use_v else 0.0),
                    visc_zeta_const=50.0, visc_stress_cap=0.1,
                    fofc=True, bin_dt=-1.0, hst_dt=-1.0,
                    extra_prob=dict(rho0=1.0, p0=1.0, v0=0.20, amp=0.02, drho_kh=0.25, a_sh=0.025, sig_y=0.05),
                )
                wall = run_b200(cdir, inp, ngpu=ngpu)
                perf = parse_perf(cdir)
                zc_reps.append(float(perf["zone_cycles_per_s"]))
                wall_reps.append(float(wall))
                cpu_reps.append(float(perf["cpu_time"]))
            tot_cells = nx1 * nx2
            zc_mean = float(np.mean(zc_reps))
            zc_std = float(np.std(zc_reps, ddof=1)) if n_rep > 1 else 0.0
            if base_zc is None:
                base_zc = zc_mean
            eff_mean = zc_mean / (ngpu * base_zc)
            eff_std = zc_std / (ngpu * base_zc)
            entry = dict(
                ngpu=ngpu, nx1=nx1, nx2=nx2, total_cells=tot_cells,
                wall_s_mean=float(np.mean(wall_reps)),
                cpu_time_mean=float(np.mean(cpu_reps)),
                ncycles=nlim_ws,
                zone_cycles_per_s=zc_mean,
                zone_cycles_per_s_std=zc_std,
                zone_cycles_per_s_reps=zc_reps,
                zc_per_s_per_gpu=zc_mean / ngpu,
                weak_efficiency=eff_mean,
                weak_efficiency_std=eff_std,
            )
            ws_out[mode].append(entry)
            print(f"[WeakScale {mode:8s} {ngpu} GPU] cells={tot_cells/1e6:.2f}M, "
                  f"zc/s={zc_mean:.3e} +/- {zc_std:.2e} ({zc_mean/ngpu:.3e}/GPU), "
                  f"eff={eff_mean:.3%} +/- {eff_std:.2%}, cpu_t={np.mean(cpu_reps):.2f}s", flush=True)

    overheads = []
    for i in range(len(configs)):
        z_id = ws_out["ideal"][i]["zone_cycles_per_s"]
        z_vs = ws_out["sks_visc"][i]["zone_cycles_per_s"]
        overheads.append(dict(ngpu=configs[i][0], slowdown_factor=z_id / z_vs,
                              overhead_pct=100.0 * (z_id / z_vs - 1.0)))
    ws_out["visc_overhead"] = overheads
    print(f"[WeakScale overhead] {overheads}", flush=True)
    results["T6b_weak_scaling"] = ws_out
    save_results(results)


# ----------------------------------------------------------------------------------------
# STAGE PLOT: cz-figure-style publication figures
# ----------------------------------------------------------------------------------------
def run_stage_plot(results: dict):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, "/home/schmidt/ssci-haiyangw/.gemini/config/skills/cz-figure-style/resources")
    import czstyle as cz

    cz.use_style()
    PAPER_FIG_DIR.mkdir(parents=True, exist_ok=True)
    ART_DIR.mkdir(parents=True, exist_ok=True)

    # Figure 1: 2x2 Solver Verification & Convergence
    import matplotlib.ticker as mticker
    fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.7))
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.10, top=0.96, wspace=0.28, hspace=0.30)

    # Panel (0,0): Smooth L1 / 3-level Richardson convergence (Shear Wave, Sound Wave, Gaussian Shear, Taylor-Green)
    ax = axes[0, 0]
    t1a = results["T1a_shear_wave"]
    t1b = results["T1b_shear_gauss"]
    t2 = results["T2_sound_wave"]
    t4a = results["T4a_taylor_green"]
    ax.loglog(t1a["N"], t1a["L1_vy"], "o-", color=cz.PAL["blue"], label=r"1D shear $v_y$")
    ax.loglog(t2["N"], t2["rel_err"], "s-", color=cz.PAL["red"], label=r"1D sound $\gamma_{\mathrm{TF}}$")
    ax.loglog(t1b["rich_N"], t1b["rich_L1"], "^-", color=cz.PAL["green"], label=r"1D Gauss (Rich.)")
    ax.loglog(t4a["rich_N"], t4a["rich_L1_v"], "D-", color=cz.PAL["orange"], label="2D Taylor\u2013Green (Rich.)")
    nref = np.array([32.0, 256.0])
    ax.loglog(nref, 1.5 * (nref / 32.0) ** (-2.0) * t1a["L1_vy"][0], "--", color="#555555", lw=1.0, label=r"$\propto N^{-2}$")
    ax.set_xticks([32, 64, 128, 256])
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(round(v))}"))
    cz.no_minor_labels(ax, "x")
    ax.set_xlabel(r"$N$")
    ax.set_ylabel(r"Relative $L_1$ error / diff.")
    ax.legend(loc="lower left", ncol=1, fontsize=7.2, frameon=False)

    # Panel (0,1): 1D Strong Relativistic Viscous Shock Tube profiles (strictly causal zeta=25)
    ax = axes[0, 1]
    base_1d = RUN_ROOT / "cpu_1d"
    for lbl, col, ls, title in [
        ("inviscid", "#222222", "--", r"$\nu = 0$"),
        ("nu2e-3", cz.PAL["blue"], "-", r"$\nu = 2\times 10^{-3}$"),
        ("nu1e-2", cz.PAL["red"], "-", r"$\nu = 10^{-2}$"),
    ]:
        p = sorted((base_1d / f"T3a_shock_strong_{lbl}" / "bin").glob("bench.mhd_w.*.bin"))[-1]
        d = stitch_1d(p)
        vx = d["velx"] / np.sqrt(1.0 + d["velx"]**2)
        ax.plot(d["x"], vx, ls, color=col, lw=1.2, label=title)
    ax.set_xlim(-0.45, 0.45)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$v^x$")
    ax.legend(loc="upper left", ncol=1, fontsize=7.5, frameon=False)

    # Panel (1,0): 2D Viscous KH Roll-up (Re_L = 500, Re_a = 12.5) Energy Spectrum E(k)
    ax = axes[1, 0]
    t4b = results["T4b_kh_rollup"]["runs"]
    for n, col, ls in [("128", cz.PAL["orange"], "--"), ("256", cz.PAL["blue"], "-."), ("512", cz.PAL["green"], "-")]:
        ax.loglog(t4b[n]["k_bins"], t4b[n]["E_k"], ls, color=col, lw=1.2, label=rf"${n}^2$")
    ax.set_xlabel(r"$k / 2\pi$")
    ax.set_ylabel(r"$E(k)$")
    ax.legend(loc="lower left", ncol=1, fontsize=7.5, frameon=False)

    # Panel (1,1): Curved Kerr-Schild 2D Disk Uniform-Annulus Shear Stress Recovery (r in [6, 15] M)
    ax = axes[1, 1]
    t5sp = results["T5_ks_disk"]["spatial"]
    t5zt = results["T5_ks_disk"]["zeta_conv"]
    for tag, col, ls, lbl in [
        ("M4", cz.PAL["orange"], "--", r"$M/4$ ($\zeta_0=5$)"),
        ("M8", cz.PAL["blue"], "-.", r"$M/8$ ($\zeta_0=5$)"),
        ("M16", cz.PAL["green"], "-", r"$M/16$ ($\zeta_0=5$)"),
    ]:
        ax.plot(t5sp[tag]["r_bins"], t5sp[tag]["tau_over_sigma_prof"], ls, color=col, lw=1.25, label=lbl)
    ax.plot(t5zt["10.0"]["r_bins"], t5zt["10.0"]["tau_over_sigma_prof"], "-", color=cz.PAL["red"], lw=1.25,
            label=r"$M/8$ ($\zeta_0=10$)")
    ax.axhline(1.0, color="#333333", ls=":", lw=1.0, label="GR Navier\u2013Stokes")
    ax.set_xlim(6.0, 15.0)
    ax.set_ylim(0.92, 1.04)
    ax.set_xlabel(r"$r / M$")
    ax.set_ylabel(r"$\langle \tau_{r\phi} / \sigma_{\mathrm{GR}} \rangle_\phi$")
    ax.legend(loc="lower right", ncol=1, fontsize=7.0, frameon=False)

    for outp in (PAPER_FIG_DIR / "fig_solver_convergence.pdf",
                 PAPER_FIG_DIR / "fig_solver_convergence.png",
                 ART_DIR / "fig_solver_convergence.png"):
        fig.savefig(outp, dpi=220)
    plt.close(fig)

    # Figure 2: 1..8 B200 GPU Weak Scaling (3 repeats x 1000 cycles, single-node NVLink)
    if "T6b_weak_scaling" in results:
        ws = results["T6b_weak_scaling"]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 2.95))
        fig.subplots_adjust(left=0.10, right=0.98, bottom=0.18, top=0.93, wspace=0.28)
        ng = [e["ngpu"] for e in ws["ideal"]]
        zc_id = [e["zone_cycles_per_s"] / 1.0e9 for e in ws["ideal"]]
        zc_id_s = [e["zone_cycles_per_s_std"] / 1.0e9 for e in ws["ideal"]]
        zc_vs = [e["zone_cycles_per_s"] / 1.0e9 for e in ws["sks_visc"]]
        zc_vs_s = [e["zone_cycles_per_s_std"] / 1.0e9 for e in ws["sks_visc"]]
        ef_id = [100.0 * e["weak_efficiency"] for e in ws["ideal"]]
        ef_id_s = [100.0 * e["weak_efficiency_std"] for e in ws["ideal"]]
        ef_vs = [100.0 * e["weak_efficiency"] for e in ws["sks_visc"]]
        ef_vs_s = [100.0 * e["weak_efficiency_std"] for e in ws["sks_visc"]]

        ax1.errorbar(ng, zc_id, yerr=zc_id_s, fmt="o-", color=cz.PAL["blue"], lw=1.4, capsize=2.5, label="Ideal DynGRMHD")
        ax1.errorbar(ng, zc_vs, yerr=zc_vs_s, fmt="s-", color=cz.PAL["red"], lw=1.4, capsize=2.5, label="SKS-2017 Viscous")
        ax1.plot(ng, [zc_id[0] * g for g in ng], "--", color=cz.PAL["blue"], alpha=0.55, lw=0.95, label="Linear (ideal)")
        ax1.plot(ng, [zc_vs[0] * g for g in ng], ":", color=cz.PAL["red"], alpha=0.65, lw=1.0, label="Linear (SKS-2017)")
        ax1.set_xticks(ng)
        ax1.set_xlabel(r"$N_{\mathrm{GPU}}$ (NVIDIA B200)")
        ax1.set_ylabel(r"Throughput ($10^9$ zone-cycles s$^{-1}$)")
        ax1.legend(loc="upper left", ncol=1, fontsize=7.0, frameon=False)

        ax2.errorbar(ng, ef_id, yerr=ef_id_s, fmt="o-", color=cz.PAL["blue"], lw=1.4, capsize=2.5, label="Ideal efficiency")
        ax2.errorbar(ng, ef_vs, yerr=ef_vs_s, fmt="s-", color=cz.PAL["red"], lw=1.4, capsize=2.5, label="SKS-2017 efficiency")
        ax2.axhline(100.0, ls="--", color="#666666", lw=0.9)
        ax2.set_xticks(ng)
        ax2.set_ylim(55.0, 108.0)
        ax2.set_xlabel(r"$N_{\mathrm{GPU}}$ (NVIDIA B200)")
        ax2.set_ylabel("Weak-scaling efficiency (%)")
        ax2.legend(loc="lower left", ncol=1, fontsize=7.2, frameon=False)

        for outp in (PAPER_FIG_DIR / "fig_weak_scaling.pdf",
                     PAPER_FIG_DIR / "fig_weak_scaling.png",
                     ART_DIR / "fig_weak_scaling.png"):
            fig.savefig(outp, dpi=220)
        plt.close(fig)

    # Figure 3: 2D Viscous KH Roll-up (Re_L=500, 512^2) + Kerr-Schild Relaxation Convergence
    kh_bin = sorted((RUN_ROOT / "gpu1_2d" / "T4b_kh_rollup_Re500_N512" / "bin").glob("bench.mhd_w.*.bin"))
    if kh_bin and "T5_ks_disk" in results:
        df_kh = stitch_2d(kh_bin[-1], 512, 512)
        W_kh = np.sqrt(1.0 + df_kh["velx"]**2 + df_kh["vely"]**2)
        vx_kh = df_kh["velx"] / W_kh
        vy_kh = df_kh["vely"] / W_kh
        dx_kh = 1.0 / 512.0
        vor_kh = ((np.roll(vy_kh, -1, axis=1) - np.roll(vy_kh, 1, axis=1)) -
                  (np.roll(vx_kh, -1, axis=0) - np.roll(vx_kh, 1, axis=0))) / (2.0 * dx_kh)
        vlim = float(np.percentile(np.abs(vor_kh), 99.5))

        fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.15))
        fig.subplots_adjust(left=0.06, right=0.98, bottom=0.17, top=0.89, wspace=0.48)

        im0 = axes[0].imshow(df_kh["dens"], origin="lower", extent=[0, 1, 0, 1],
                             cmap=cz.CMAP["dens"], vmin=0.72, vmax=1.28, aspect="equal")
        axes[0].set_xlabel(r"$x$")
        axes[0].set_ylabel(r"$y$")
        axes[0].set_title(r"KH roll-up $\mathrm{Re}_L=500$ ($512^2$, $\rho$)", fontsize=8.8)
        cz.side_colorbar(fig, axes[0], im0, r"$\rho$", size="5%", pad=0.04)

        im1 = axes[1].imshow(vor_kh, origin="lower", extent=[0, 1, 0, 1],
                             cmap="RdBu_r", vmin=-vlim, vmax=vlim, aspect="equal")
        axes[1].set_xlabel(r"$x$")
        axes[1].yaxis.set_major_formatter(mticker.NullFormatter())
        axes[1].set_title(r"Vorticity $\omega_z$ ($t=6$)", fontsize=8.8)
        cz.side_colorbar(fig, axes[1], im1, r"$\omega_z$", size="5%", pad=0.04)

        t5 = results["T5_ks_disk"]
        zc = t5["zeta_conv"]
        zvals = [2.5, 5.0, 10.0]
        zerrs = [100.0 * zc[str(z)]["wmed_rel_err"] for z in zvals]
        ax2 = axes[2]
        ax2.loglog(zvals, zerrs, "o-", color=cz.PAL["blue"], lw=1.5, label=r"$|\tau_{r\phi}/\sigma_{\mathrm{GR}} - 1|$")
        zref = np.array([2.5, 10.0])
        ax2.loglog(zref, zerrs[0] * (zref / 2.5) ** (-1.0), "--", color="#555555", lw=1.0, label=r"$\propto \zeta_0^{-1}$")
        ax2.set_xticks(zvals)
        ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
        cz.no_minor_labels(ax2, "x")
        ax2.set_yticks([0.5, 1.0, 2.0, 4.0, 8.0])
        ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
        cz.no_minor_labels(ax2, "y")
        ax2.set_xlim(2.1, 12.0)
        ax2.set_ylim(max(0.3, min(zerrs) * 0.65), max(zerrs) * 1.45)
        ax2.set_xlabel(r"Relaxation ratio $\zeta_0 = \zeta / \Omega_{\mathrm{eff}}$")
        ax2.set_ylabel("Area-wtd median shear error (%)")
        ax2.set_title("Kerr\u2013Schild Disk Relaxation", fontsize=8.8)
        ax2.legend(loc="upper right", ncol=1, fontsize=7.5, frameon=False)

        for outp in (PAPER_FIG_DIR / "fig_kh_turb_2d.pdf",
                     PAPER_FIG_DIR / "fig_kh_turb_2d.png",
                     ART_DIR / "fig_kh_turb_2d.png"):
            fig.savefig(outp, dpi=220)
        plt.close(fig)

    print(f"Saved solver convergence, 2D KH roll-up, & weak-scaling figures to {PAPER_FIG_DIR} and {ART_DIR}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["cpu", "gpu1", "scale8", "plot", "all"], default="all")
    args = ap.parse_args()
    results = load_results()
    if args.stage in ("cpu", "all"):
        run_stage_cpu(results)
    if args.stage in ("gpu1", "all"):
        run_stage_gpu1(results)
    if args.stage in ("scale8", "all"):
        run_stage_scale8(results)
    if args.stage in ("plot", "all"):
        run_stage_plot(results)
    print("VISCOUS SOLVER BENCHMARK STAGE COMPLETE:", args.stage, flush=True)


if __name__ == "__main__":
    main()
