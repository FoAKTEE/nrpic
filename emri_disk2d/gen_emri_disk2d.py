#!/usr/bin/env python3
"""
Generate AthenaK 2D equatorial EMRI-disk (.athinput) configurations and Slurm scripts
for CPU sanity checks, 8-GPU B200 scaling/parity benchmarks, the 8-GPU diagnostic suite,
and the 500-orbit production campaign.
"""

import argparse
import json
import math
import os
import subprocess
from pathlib import Path
from kerr_ecc_geodesic import KerrEccGeodesic

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d")
CPU_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_cpu/src/athena")
B200_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena")
ECC_CPU_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_cpu/src/athena.ecc01")
ECC_B200_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01")
MPIRUN_B200 = WT_ROOT / "scripts" / "mpirun_b200.sh"


def orbit_constants(mass_ratio: float, m_tot: float = 1.0, a1: float = 0.0,
                    r_orb: float = 10.0, h_over_r: float = 0.07,
                    ecc: float = 0.0, phi0: float = 0.0, chi0: float = 0.0):
    q = (1.0 / mass_ratio) if (mass_ratio > 0.0) else 0.0
    r_hill = r_orb * ((q / 3.0) ** (1.0 / 3.0)) if q > 0.0 else 0.0
    soft_2 = 0.5 * h_over_r * r_orb
    if ecc > 0.0:
        geo = KerrEccGeodesic(p=r_orb / m_tot, ecc=ecc, a1=a1, m_geo=m_tot,
                              phi0=phi0, chi0=chi0)
        st0 = geo.state_at_time(0.0)
        return {
            "q": q,
            "omega_orb": geo.omega_phi,
            "t_orb": geo.t_phi,
            "t_rad": geo.t_rad,
            "dphi_rad": geo.dphi_rad,
            "omega_rad": geo.omega_rad,
            "omega_prec": geo.omega_prec,
            "r_peri": geo.r_peri,
            "r_apo": geo.r_apo,
            "a_semi": geo.a_semi,
            "geo_E": geo.geo_E,
            "geo_L": geo.geo_L,
            "x_rel_0": st0["x_rel"],
            "y_rel_0": st0["y_rel"],
            "r_hill": r_hill,
            "soft_2": soft_2,
        }
    omega_orb = math.sqrt(m_tot) / (r_orb ** 1.5 + a1 * (m_tot ** 1.5))
    t_orb = 2.0 * math.pi / omega_orb
    return {
        "q": q,
        "omega_orb": omega_orb,
        "t_orb": t_orb,
        "t_rad": t_orb,
        "dphi_rad": 2.0 * math.pi,
        "omega_rad": omega_orb,
        "omega_prec": 0.0,
        "r_peri": r_orb,
        "r_apo": r_orb,
        "a_semi": r_orb,
        "x_rel_0": r_orb * math.cos(phi0),
        "y_rel_0": r_orb * math.sin(phi0),
        "r_hill": r_hill,
        "soft_2": soft_2,
    }


def make_athinput(
    name: str,
    mass_ratio: float,
    tlim: float,
    *,
    m_tot: float = 1.0,
    a1: float = 0.0,
    r_orb: float = 10.0,
    ecc: float = 0.0,
    phi0: float = 0.0,
    chi0: float = 0.0,
    t_ramp_orbits: float = 1.0,
    h_over_r: float = 0.07,
    r_edge: float = 0.0,
    r_cut: float = 2.5,
    n_cut: float = 4.0,
    sigma_slope: float = 0.5,
    visc_alpha: float = 0.0,
    visc_nu0: float = 0.0,
    gr_visc_is: bool = False,
    visc_zeta_fac: float = 5.0,
    visc_zeta_const: float = 0.0,
    visc_stress_cap: float = 0.1,
    visc_r_hor_cut: float = 2.0,
    visc_w_hor_cut: float = 0.8,
    beta_cool: float = 0.1,
    r_damp: float = 96.0,
    r_feed: float = 116.0,
    damp_rate: float = 1.0,
    const_mdot_feed: bool = False,
    sink_2_enable: bool = False,
    sink_2_radius: float = 0.35,
    sink_2_rate: float = 0.5,
    sink_2_mode: int = 0,
    sink_diag_enable: bool = False,
    radprof_enable: bool = False,
    radprof_nbin: int = 160,
    radprof_rmin: float = 2.05,
    radprof_rmax: float = -1.0,
    radprof_stride: int = 20,
    bh1_level: int = 5,
    bh2_level: int = 5,
    r_track1: float = 4.5,
    r_track2: float = -1.0,
    r_track1_l6: float = 3.0,
    r_track2_l6: float = -1.0,
    r_lev1: float = 64.0,
    r_lev2: float = 36.0,
    r_lev3: float = 22.0,
    r_lev4: float = 14.5,
    domain_half: float = 128.0,
    base_nx: int = 128,
    mb_nx: int = 32,
    cfl: float = 0.40,
    hst_dt: float = 2.0,
    bin_dt: float = -1.0,
    adm_dt: float = -1.0,
    rst_dt: float = -1.0,
    ncycle_check: int = 32,
    max_nmb_per_rank: int = 1024,
    ndiag: int = 200,
) -> str:
    cst = orbit_constants(mass_ratio, m_tot=m_tot, a1=a1, r_orb=r_orb,
                          h_over_r=h_over_r, ecc=ecc, phi0=phi0, chi0=chi0)
    q = cst["q"]
    t_orb = cst["t_orb"]
    r_hill = cst["r_hill"]

    if bin_dt < 0.0:
        bin_dt = t_orb
    if adm_dt < 0.0:
        adm_dt = 5.0 * t_orb
    if rst_dt < 0.0:
        rst_dt = 10.0 * t_orb

    r_trk2_eff = r_track2 if r_track2 > 0.0 else max(2.5 * r_hill, 2.5)
    r_trk2_l6_eff = r_track2_l6 if r_track2_l6 > 0.0 else max(1.5 * r_hill, 1.25)

    num_levels = max(8, bh1_level + 2, bh2_level + 2)

    # Initial BH positions at t=0 (eccentric starts at r(chi0), phi_KS=phi0)
    x_rel_0 = cst["x_rel_0"]
    y_rel_0 = cst["y_rel_0"]
    if t_ramp_orbits > 0.0 or q <= 0.0:
        x1_0, y1_0 = 0.0, 0.0
        x2_0, y2_0 = x_rel_0, y_rel_0
    else:
        x1_0, y1_0 = -x_rel_0 * q / (1.0 + q), -y_rel_0 * q / (1.0 + q)
        x2_0, y2_0 = x_rel_0 / (1.0 + q), y_rel_0 / (1.0 + q)

    cap = domain_half - 1.0
    regions = []

    def add_box(cx: float, cy: float, hw: float, lev: int):
        if lev <= 0:
            return
        x1min = max(-cap, cx - hw)
        x1max = min(cap, cx + hw)
        x2min = max(-cap, cy - hw)
        x2max = min(cap, cy + hw)
        idx = len(regions) + 1
        regions.append(
            f"<refined_region{idx}>\n"
            f"level = {lev}\n"
            f"x1min = {x1min:.4f}\n"
            f"x1max = {x1max:.4f}\n"
            f"x2min = {x2min:.4f}\n"
            f"x2max = {x2max:.4f}\n"
            f"x3min = -0.5\n"
            f"x3max = 0.5\n"
        )

    if r_lev1 > 0.0:
        add_box(0.0, 0.0, r_lev1, 1)
    if r_lev2 > 0.0:
        add_box(0.0, 0.0, r_lev2, 2)
    if r_lev3 > 0.0:
        add_box(0.0, 0.0, r_lev3, 3)
    if r_lev4 > 0.0:
        add_box(0.0, 0.0, r_lev4, 4)

    if bh1_level >= 1:
        add_box(x1_0, y1_0, r_track1, min(bh1_level, 5))
    if bh1_level >= 6:
        add_box(x1_0, y1_0, 2.0 * r_track1_l6, 5)
        add_box(x1_0, y1_0, r_track1_l6, 6)

    if q > 0.0:
        if bh2_level >= 1:
            add_box(x2_0, y2_0, r_trk2_eff, min(bh2_level, 5))
        if bh2_level >= 6:
            add_box(x2_0, y2_0, 2.0 * r_trk2_l6_eff, 5)
            add_box(x2_0, y2_0, r_trk2_l6_eff, 6)

    regions_str = "\n".join(regions)
    dx0 = (2.0 * domain_half) / base_nx
    dx_bh1 = dx0 / (2 ** bh1_level)
    dx_bh2 = dx0 / (2 ** bh2_level)

    rst_block = ""
    if rst_dt > 0.0:
        rst_block = (
            f"\n<output4>\n"
            f"file_type = rst\n"
            f"dt        = {rst_dt:.6f}\n"
        )

    adm_block = ""
    if adm_dt > 0.0:
        adm_block = (
            f"\n<output3>\n"
            f"file_type = bin\n"
            f"variable  = adm\n"
            f"id        = adm\n"
            f"dt        = {adm_dt:.6f}\n"
        )

    mhd_visc_block = ""
    prob_visc_alpha = visc_alpha
    prob_visc_nu0 = visc_nu0
    if gr_visc_is:
        mhd_visc_block = (
            f"\nnscalars        = 4\n"
            f"gr_visc_is      = true\n"
            f"visc_nu0        = {visc_nu0:.12g}\n"
            f"visc_alpha      = {visc_alpha:.12g}\n"
            f"visc_h_over_r   = {h_over_r:.6f}\n"
            f"visc_m_tot      = {m_tot:.12g}\n"
            f"visc_r_temp_soft = 1.0\n"
            f"visc_zeta_fac   = {visc_zeta_fac:.6f}\n"
            f"visc_zeta_const = {visc_zeta_const:.12g}\n"
            f"visc_stress_cap = {visc_stress_cap:.6f}\n"
            f"visc_r_hor_cut  = {visc_r_hor_cut:.6f}\n"
            f"visc_w_hor_cut  = {visc_w_hor_cut:.6f}"
        )
        # Ensure legacy flat-2D viscosity in <problem> is disabled when SKS-2017 is active
        prob_visc_alpha = 0.0
        prob_visc_nu0 = 0.0

    ecc_block = ""
    if ecc > 0.0:
        ecc_block = f"\necc           = {ecc:.12g}\nchi0          = {chi0:.12g}"

    return f"""<comment>
problem = 2D EMRI-disk interaction ({name}) Q {mass_ratio} r_orb {r_orb} ecc {ecc} dx1 M/{1.0/dx_bh1:.0f} dx2 M/{1.0/dx_bh2:.0f} mb {mb_nx}^2

<job>
basename = emri_disk

<mesh>
nghost = 4
nx1    = {base_nx}
x1min  = -{domain_half:.1f}
x1max  = {domain_half:.1f}
ix1_bc = outflow
ox1_bc = outflow

nx2    = {base_nx}
x2min  = -{domain_half:.1f}
x2max  = {domain_half:.1f}
ix2_bc = outflow
ox2_bc = outflow

nx3    = 1
x3min  = -0.5
x3max  = 0.5
ix3_bc = periodic
ox3_bc = periodic

<meshblock>
nx1 = {mb_nx}
nx2 = {mb_nx}
nx3 = 1

<mesh_refinement>
refinement          = adaptive
max_nmb_per_rank    = {max_nmb_per_rank}
num_levels          = {num_levels}
ncycle_check        = {ncycle_check}
refinement_interval = {ncycle_check}
prolong_primitives  = false

<amr_criterion0>
method = user

{regions_str}
<time>
evolution  = dynamic
integrator = rk3
cfl_number = {cfl:.4f}
nlim       = -1
tlim       = {tlim:.6f}
ndiag      = {ndiag}

<coord>
a               = {a1:.6f}
excise          = true
dexcise         = 1.0e-6
texcise         = 1.0e-5
excision_scheme = fixed
smooth_excision = false

<mhd>
eos             = ideal
dyn_eos         = ideal
dyn_error       = reset_floor
reconstruct     = ppmx
rsolver         = hlle
dfloor          = 1.0e-7
tfloor          = 1.0e-7
dthreshold      = 1.02
gamma           = 1.6666666666666667
dyn_scratch     = 1
fofc            = true
enforce_maximum = true
gamma_max       = 20.0{mhd_visc_block}

<adm>
dynamic = true

<problem>
pgen_name     = emri_disk_2d
user_srcs     = true
user_hist     = true
mass_ratio    = {mass_ratio:.12g}
m_tot         = {m_tot:.12g}
a1            = {a1:.12g}
r_orb         = {r_orb:.12g}
phi0          = {phi0:.12g}{ecc_block}
t_ramp_orbits = {t_ramp_orbits:.6f}
soft_1        = {1.0e-4 * m_tot:.8e}
soft_2        = {cst['soft_2']:.12g}
r_exc1        = 1.15
r_flux_exc1   = 1.40
h_over_r      = {h_over_r:.6f}
rho_scale     = 1.0
sigma_slope   = {sigma_slope:.6f}
r_edge        = {r_edge:.6f}
w_edge        = 0.8
r_cut         = {r_cut:.6f}
n_cut         = {n_cut:.6f}
r_isco        = 6.0
r_temp_soft   = 1.0
rho_cav       = 1.0e-3
rho_atm       = 1.0e-5
visc_alpha    = {prob_visc_alpha:.12g}
visc_nu0      = {prob_visc_nu0:.12g}
beta_cool       = {beta_cool:.6f}
r_damp          = {r_damp:.6f}
r_feed          = {r_feed:.6f}
r_outer         = {domain_half:.6f}
damp_rate       = {damp_rate:.6f}
const_mdot_feed = {"true" if const_mdot_feed else "false"}
sink_2_enable   = {"true" if sink_2_enable else "false"}
sink_2_radius = {sink_2_radius:.6f}
sink_2_rate   = {sink_2_rate:.6f}
sink_2_mode   = {sink_2_mode}
sink_diag_enable = {"true" if sink_diag_enable else "false"}
radprof_enable   = {"true" if radprof_enable else "false"}
radprof_nbin     = {radprof_nbin}
radprof_rmin     = {radprof_rmin:.6f}
radprof_rmax     = {radprof_rmax:.6f}
radprof_stride   = {radprof_stride}
r_lev1        = {r_lev1:.4f}
r_lev2        = {r_lev2:.4f}
r_lev3        = {r_lev3:.4f}
r_lev4        = {r_lev4:.4f}
bh1_level     = {bh1_level}
bh2_level     = {bh2_level}
r_track1      = {r_track1:.4f}
r_track2      = {r_trk2_eff:.4f}
r_track1_l6   = {r_track1_l6:.4f}
r_track2_l6   = {r_trk2_l6_eff:.4f}
amr_hyst      = 1.25

<output1>
file_type      = hst
user_hist_only = false
dt             = {hst_dt:.6f}
data_format    = %20.15e

<output2>
file_type = bin
variable  = mhd_w
id        = mhd_w
dt        = {bin_dt:.6f}
{adm_block}{rst_block}"""


def write_cpu_checks():
    base = RUN_ROOT / "cpu_checks"
    base.mkdir(parents=True, exist_ok=True)
    # 1. Single-BH equilibrium check (q=0, tlim=5.0 M)
    d0 = base / "C1_single_bh_eq"
    d0.mkdir(parents=True, exist_ok=True)
    (d0 / "input.athinput").write_text(make_athinput(
        "C1_single_bh_eq", 0.0, 5.0, t_ramp_orbits=0.0,
        hst_dt=0.5, bin_dt=2.5, adm_dt=2.5, rst_dt=-1.0,
        ncycle_check=16, ndiag=25
    ))

    # 2. Moving secondary + AMR + 1-vs-4 MPI parity (Q=100, t_ramp=0 so secondary is active at t=0)
    for nr in (1, 4):
        d2 = base / f"C2_Q100_np{nr}"
        d2.mkdir(parents=True, exist_ok=True)
        (d2 / "input.athinput").write_text(make_athinput(
            f"C2_Q100_np{nr}", 100.0, 2.5, t_ramp_orbits=0.0,
            hst_dt=0.5, bin_dt=1.25, adm_dt=1.25, rst_dt=1.25,
            ncycle_check=16, ndiag=25
        ))

    # 3. Restart directory (uses C2_Q100_np4 checkpoint at t=1.25 -> tlim=2.5)
    d3 = base / "C3_Q100_restart"
    d3.mkdir(parents=True, exist_ok=True)
    (d3 / "input.athinput").write_text(make_athinput(
        "C3_Q100_restart", 100.0, 2.5, t_ramp_orbits=0.0,
        hst_dt=0.5, bin_dt=1.25, adm_dt=1.25, rst_dt=1.25,
        ncycle_check=16, ndiag=25
    ))


def write_scaling_suite(tlim_orbits: float = 1.0):
    cst = orbit_constants(100.0)
    tlim = tlim_orbits * cst["t_orb"]
    sdir = RUN_ROOT / "scaling_8gpu"
    sdir.mkdir(parents=True, exist_ok=True)
    gpu_counts = [1, 2, 4, 8]
    runs = []
    for ng in gpu_counts:
        rdir = sdir / f"S_Q100_g{ng}"
        rdir.mkdir(parents=True, exist_ok=True)
        inp = rdir / f"S_Q100_g{ng}.athinput"
        inp.write_text(make_athinput(
            f"S_Q100_g{ng}", 100.0, tlim, t_ramp_orbits=0.0,
            hst_dt=5.0, bin_dt=tlim, adm_dt=tlim, rst_dt=-1.0, ndiag=250
        ))
        runs.append((ng, rdir, inp))

    lines = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri2d_scale",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=8",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=512G",
        "#SBATCH --gres=gpu:8",
        "#SBATCH --time=00:45:00",
        f"#SBATCH --output={sdir}/slurm_scale_%j.log",
        f"#SBATCH --error={sdir}/slurm_scale_%j.log",
        "",
        "set -euo pipefail",
        'echo "=== Stage 5A EMRI-2D Scaling Suite started on $(hostname -s) job=${SLURM_JOB_ID} ==="',
    ]
    for ng, rdir, inp in runs:
        env_prefix = "SINGLE_GPU_ID=0 " if ng == 1 else ""
        lines.append(
            f'if [[ ! -f "{rdir}/.done" ]]; then '
            f'echo "[g={ng}] Running {rdir}"; '
            f'{env_prefix}"{MPIRUN_B200}" {ng} "{rdir}" "{B200_EXE}" -i "{inp}" && touch "{rdir}/.done"; fi'
        )
    lines.append('echo "=== Stage 5A Scaling Suite COMPLETED ==="')
    sbatch_path = WT_ROOT / "emri_disk2d" / "stage5a_scaling.sbatch"
    sbatch_path.write_text("\n".join(lines) + "\n")
    return sbatch_path


def diagnostic_cases(norbits: float):
    cst = orbit_constants(100.0)
    t_orb = cst["t_orb"]
    tlim = norbits * t_orb
    return [
        # (gpu_id, name, Q, bh1_lev, bh2_lev, sink2)
        (0, "D0_single_bh_M16", 0.0, 5, 5, False),
        (1, "D1_Q50_M16", 50.0, 5, 5, False),
        (2, "D2_Q100_M16", 100.0, 5, 5, False),
        (3, "D3_Q1000_M16", 1000.0, 5, 5, False),
        (4, "D4_Q1e5_M16", 1.0e5, 5, 5, False),
        (5, "D5_Q1000_M32", 1000.0, 6, 6, False),
        (6, "D6_Q50_M32", 50.0, 6, 6, False),
        (7, "D7_Q100_sink_M16", 100.0, 5, 5, True),
    ], t_orb, tlim


def write_diagnostic_suite(norbits: float = 20.0, mode: str = "concurrent_1gpu"):
    ddir = RUN_ROOT / "diag_suite"
    ddir.mkdir(parents=True, exist_ok=True)
    cases, t_orb, tlim = diagnostic_cases(norbits)

    lines = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri2d_diag",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=8",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=512G",
        "#SBATCH --gres=gpu:8",
        "#SBATCH --time=02:00:00",
        f"#SBATCH --output={ddir}/slurm_diag_%j.log",
        f"#SBATCH --error={ddir}/slurm_diag_%j.log",
        "",
        "set -euo pipefail",
        f'echo "=== Stage 5B 8-GPU Diagnostic Suite ({norbits} orbits, tlim={tlim:.2f} M) started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="',
    ]

    manifest = {"norbits": norbits, "t_orb": t_orb, "tlim": tlim, "mode": mode, "cases": []}
    if mode == "concurrent_1gpu":
        lines.append("pids=()")
    for gid, name, qval, l1, l2, s2 in cases:
        rdir = ddir / name
        rdir.mkdir(parents=True, exist_ok=True)
        inp = rdir / f"{name}.athinput"
        inp.write_text(make_athinput(
            name, qval, tlim,
            t_ramp_orbits=1.0,
            bh1_level=l1, bh2_level=l2,
            sink_2_enable=s2,
            hst_dt=2.0,
            bin_dt=t_orb,
            adm_dt=5.0 * t_orb,
            rst_dt=10.0 * t_orb,
            ndiag=400,
        ))
        manifest["cases"].append({
            "gpu_id": gid, "name": name, "Q": qval, "bh1_level": l1, "bh2_level": l2,
            "sink_2_enable": s2, "dir": str(rdir), "athinput": str(inp)
        })
        if mode == "concurrent_1gpu":
            lines.append(
                f'( if [[ ! -f "{rdir}/.done" ]]; then echo "[GPU {gid}] Starting {name}"; '
                f'SINGLE_GPU_ID={gid} "{MPIRUN_B200}" 1 "{rdir}" "{B200_EXE}" -i "{inp}" '
                f'&& touch "{rdir}/.done"; fi ) & pids+=("$!")'
            )

    if mode == "concurrent_1gpu":
        lines.append("fail=0")
        lines.append('for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done')
        lines.append('if [[ "${fail}" -ne 0 ]]; then echo "One or more diagnostic runs failed" >&2; exit 1; fi')
    elif mode == "sequential_8gpu":
        for item in manifest["cases"]:
            rdir = item["dir"]
            inp = item["athinput"]
            name = item["name"]
            lines.append(
                f'if [[ ! -f "{rdir}/.done" ]]; then echo "[8-GPU] Starting {name}"; '
                f'"{MPIRUN_B200}" 8 "{rdir}" "{B200_EXE}" -i "{inp}" '
                f'&& touch "{rdir}/.done"; fi'
            )

    lines.append('echo "=== Stage 5B Diagnostic Suite COMPLETED ==="')
    (ddir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    sbatch_path = WT_ROOT / "emri_disk2d" / "stage5b_diag.sbatch"
    sbatch_path.write_text("\n".join(lines) + "\n")
    return sbatch_path


def write_prod_500orb(norbits: float = 500.0):
    """8x1-GPU concurrent 500-orbit M/16 production sweep (viscous alpha0=0.1 const nu, r_cut=2.5M)."""
    pdir = RUN_ROOT / "prod_500orb_visc01_M16"
    pdir.mkdir(parents=True, exist_ok=True)
    cst = orbit_constants(100.0)
    t_orb = cst["t_orb"]
    tlim = norbits * t_orb
    nu0_const = 0.1 * (0.07 ** 2) * math.sqrt(10.0)

    # (gpu_id, name, Q, bh_lev, sink2)
    prod_cases = [
        (0, "P0_single_bh_M16",  0.0,    5, False),
        (1, "P1_Q50_M16",        50.0,   5, False),
        (2, "P2_Q100_M16",       100.0,  5, False),
        (3, "P3_Q1000_M16",      1000.0, 5, False),
        (4, "P4_Q1e5_M16",       1.0e5,  5, False),
        (5, "P5_Q100_sink_M16",  100.0,  5, True),
        (6, "P6_Q50_M32",        50.0,   6, False),
        (7, "P7_Q1000_M32",      1000.0, 6, False),
    ]
    for _, name, qval, lev, s2 in prod_cases:
        rdir = pdir / name
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / f"{name}.athinput").write_text(make_athinput(
            f"{name}_visc01_rcut25", qval, tlim,
            t_ramp_orbits=1.0,
            r_edge=0.0,
            r_cut=2.5,
            n_cut=4.0,
            sigma_slope=0.5,
            visc_alpha=0.0,
            visc_nu0=nu0_const,
            bh1_level=lev, bh2_level=lev,
            sink_2_enable=s2,
            hst_dt=5.0,
            bin_dt=10.0 * t_orb,
            adm_dt=50.0 * t_orb,
            rst_dt=25.0 * t_orb,
            ndiag=1000,
        ))

    lines = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri2d_500orb",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=8",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=512G",
        "#SBATCH --gres=gpu:8",
        "#SBATCH --time=24:00:00",
        f"#SBATCH --output={pdir}/slurm_prod500_%j.log",
        f"#SBATCH --error={pdir}/slurm_prod500_%j.log",
        "",
        "set -euo pipefail",
        f'echo "=== 8x1-GPU 500-Orbit Viscous M/16 Production Sweep (tlim={tlim:.2f} M) on $(hostname -s) job=${{SLURM_JOB_ID}} ==="',
        "",
        "run_case_1gpu() {",
        '  local gid="$1"',
        '  local rdir="$2"',
        '  local inp="$3"',
        '  if [[ -f "${rdir}/.done" ]]; then return 0; fi',
        '  local latest_rst',
        '  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)',
        '  if [[ -n "${latest_rst}" ]]; then',
        '    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"',
        f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -r "${{latest_rst}}" -t 23:30:00',
        '  else',
        '    echo "[GPU ${gid}] Starting ${rdir} fresh"',
        f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -i "${{inp}}" -t 23:30:00',
        '  fi',
        '  if grep -qE "Terminating on time limit|Terminating because simulation time reached tlim" "${rdir}/stdout.log" 2>/dev/null; then',
        '    touch "${rdir}/.done"',
        '  fi',
        "}",
        "",
        "pids=()",
    ]
    for gid, name, _, _, _ in prod_cases:
        rdir = pdir / name
        inp = rdir / f"{name}.athinput"
        lines.append(f'run_case_1gpu {gid} "{rdir}" "{inp}" & pids+=("$!")')

    lines.append("fail=0")
    lines.append('for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done')
    lines.append('if [[ "${fail}" -ne 0 ]]; then echo "One or more 500-orbit runs failed" >&2; exit 1; fi')
    lines.append('echo "=== 500-Orbit Production Sweep Segment Complete ==="')
    sbatch_path = WT_ROOT / "emri_disk2d" / "prod_500orb.sbatch"
    sbatch_path.write_text("\n".join(lines) + "\n")
    return sbatch_path


def write_pilot_200orb(norbits: float = 200.0):
    """8 concurrent 1-GPU (= all 8 B200 GPUs) viscous power-law planet-disk runs
    with constant kinematic viscosity nu0 = 0.1 * h^2 * sqrt(M * r_orb) and
    inner exponential cutoff exp(-(r_cut/r)^4) with r_cut = 2.5 M (horizon to ISCO):
    GPUs 0..5 run 200 orbits at M/4 (4x coarser than M/16);
    GPUs 6..7 run M/8 (50 orbits) and M/16 (25 orbits) resolution convergence checks."""
    pdir = RUN_ROOT / "pilot_8x1gpu_visc01_rcut25_200orb"
    pdir.mkdir(parents=True, exist_ok=True)
    cst0 = orbit_constants(100.0)
    t_orb = cst0["t_orb"]
    nu0_const = 0.1 * (0.07 ** 2) * math.sqrt(10.0)  # alpha(r_orb)=0.1 constant kinematic viscosity

    # (gpu_id, name, Q, orbits, bh_lev, r_levs(1..4), r_track1, sink2, bin_orbits)
    cases = [
        (0, "P0_single_bh_M4",   0.0,   norbits, 3, (64.0, 28.0, -1.0, -1.0), 5.5, False, 10.0),
        (1, "P1_Q50_M4",         50.0,  norbits, 3, (64.0, 28.0, -1.0, -1.0), 5.5, False, 10.0),
        (2, "P2_Q100_M4",        100.0, norbits, 3, (64.0, 28.0, -1.0, -1.0), 5.5, False, 10.0),
        (3, "P3_Q1000_M4",       1000.0, norbits, 3, (64.0, 28.0, -1.0, -1.0), 5.5, False, 10.0),
        (4, "P4_Q1e5_M4",        1.0e5, norbits, 3, (64.0, 28.0, -1.0, -1.0), 5.5, False, 10.0),
        (5, "P5_Q100_sink_M4",   100.0, norbits, 3, (64.0, 28.0, -1.0, -1.0), 5.5, True,  10.0),
        (6, "P6_Q100_M8_50orb",  100.0, 50.0,    4, (64.0, 36.0, 22.0, -1.0), 5.0, False,  5.0),
        (7, "P7_Q100_M16_25orb", 100.0, 25.0,    5, (64.0, 36.0, 22.0, 14.5), 4.5, False,  2.5),
    ]

    lines = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri2d_v01",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=8",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=512G",
        "#SBATCH --gres=gpu:8",
        "#SBATCH --time=02:30:00",
        f"#SBATCH --output={pdir}/slurm_pilot_%j.log",
        f"#SBATCH --error={pdir}/slurm_pilot_%j.log",
        "",
        "set -euo pipefail",
        f'echo "=== 8x1-GPU Viscous (nu0={nu0_const:.6e}, alpha0=0.1, r_cut=2.5M) 200-Orbit Suite started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="',
        "pids=()",
    ]

    manifest = {"t_orb": t_orb, "visc_nu0": nu0_const, "alpha_at_rorb": 0.1, "r_cut": 2.5, "n_cut": 4.0, "cases": []}
    for gid, name, qval, norb, lev, rlevs, rt1, sink2, bin_orb in cases:
        cst = orbit_constants(qval)
        tlim = norb * t_orb
        rdir = pdir / name
        rdir.mkdir(parents=True, exist_ok=True)
        inp = rdir / f"{name}.athinput"
        rt2 = max(3.0 * cst["r_hill"], 4.5) if lev == 3 else max(2.5 * cst["r_hill"], 2.5)
        inp.write_text(make_athinput(
            f"{name}_visc01_rcut25",
            qval,
            tlim,
            t_ramp_orbits=1.0,
            h_over_r=0.07,
            r_edge=0.0,
            r_cut=2.5,        # inner exponential cutoff between horizon (2M) and ISCO (6M)
            n_cut=4.0,
            sigma_slope=0.5,
            visc_alpha=0.0,
            visc_nu0=nu0_const,
            beta_cool=0.1,
            sink_2_enable=sink2,
            bh1_level=lev,
            bh2_level=lev,
            r_lev1=rlevs[0],
            r_lev2=rlevs[1],
            r_lev3=rlevs[2],
            r_lev4=rlevs[3],
            r_track1=rt1,
            r_track2=rt2,
            cfl=0.40,
            hst_dt=5.0 if lev == 3 else 2.5,
            bin_dt=bin_orb * t_orb,
            adm_dt=50.0 * t_orb if norb >= 100 else 10.0 * t_orb,
            rst_dt=50.0 * t_orb if norb >= 100 else 25.0 * t_orb,
            ncycle_check=16 if lev == 3 else 32,
            ndiag=2000 if lev == 3 else 1000,
        ))
        manifest["cases"].append({
            "gpu_id": gid, "name": name, "Q": qval, "norbits": norb,
            "bh_level": lev, "dx_min": 2.0 / (2 ** lev), "r_hill": cst["r_hill"],
            "sink_2_enable": sink2, "dir": str(rdir), "athinput": str(inp)
        })
        lines.append(
            f'( if [[ ! -f "{rdir}/.done" ]]; then echo "[GPU {gid}] Starting {name} ({norb:.0f} orbits, L{lev})"; '
            f'SINGLE_GPU_ID={gid} "{MPIRUN_B200}" 1 "{rdir}" "{B200_EXE}" -i "{inp}" '
            f'&& touch "{rdir}/.done"; fi ) & pids+=("$!")'
        )

    lines.append("fail=0")
    lines.append('for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done')
    lines.append('if [[ "${fail}" -ne 0 ]]; then echo "One or more pilot runs failed" >&2; exit 1; fi')
    lines.append('echo "=== 8x1-GPU Viscous 200-Orbit Suite COMPLETED ==="')
    (pdir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    sbatch_path = WT_ROOT / "emri_disk2d" / "pilot_8x1gpu_visc01_200orb.sbatch"
    sbatch_path.write_text("\n".join(lines) + "\n")
    return sbatch_path


def write_prod_1000orb_waves(norbits: float = 1000.0):
    """Generate two chained 8x1-GPU high-resolution (M/16, L5) 1000-orbit production waves
    with steady-state constant-Mdot outer-boundary mass feeding, frequent restart checkpoints
    (every 25 orbits), and viscosity sweep modeled on Dittmann & Ryan (2024, arXiv:2310.07758).

    Wave 1 (prod1000_wave1_nu01.sbatch):
      Constant-nu (alpha0=0.1 at r_orb, sigma_slope=0.0 => Mdot_0 = 3*pi*nu0*Sigma0 = const)
      across Q = 0, 50, 100, 1000, 1e5, plus Q=50 & Q=100 secondary sinks and direct
      Shakura-Sunyaev alpha=0.1 (sigma_slope=0.5, nu ~ r^{1/2}) comparison at Q=100.

    Wave 2 (prod1000_wave2_visc_sweep.sbatch, chained via --dependency=afterany):
      Viscosity magnitude & prescription sweep (const-nu alpha0=0.03, 0.01 vs
      Shakura-Sunyaev alpha=0.1, 0.03) across Q = 50, 100, 1000.
    """
    cst0 = orbit_constants(100.0)
    t_orb = cst0["t_orb"]
    tlim = norbits * t_orb
    h2_sq = (0.07 ** 2) * math.sqrt(10.0)  # h^2 * sqrt(M * r_orb)

    def build_wave(wave_tag: str, job_name: str, cases_spec: list):
        wdir = RUN_ROOT / wave_tag
        wdir.mkdir(parents=True, exist_ok=True)
        manifest = {"wave": wave_tag, "t_orb": t_orb, "norbits": norbits, "const_mdot_feed": True, "cases": []}

        for gid, name, qval, visc_mode, alpha_eff, sink2 in cases_spec:
            rdir = wdir / name
            rdir.mkdir(parents=True, exist_ok=True)
            cst = orbit_constants(qval)
            if visc_mode == "const_nu":
                visc_nu0 = alpha_eff * h2_sq
                visc_alpha = 0.0
                sigma_slope = 0.0  # Sigma = const => Mdot = 3*pi*nu0*Sigma = const
            elif visc_mode == "const_alpha":
                visc_nu0 = 0.0
                visc_alpha = alpha_eff
                sigma_slope = 0.5  # Sigma ~ r^{-1/2}, nu ~ r^{+1/2} => Mdot = 3*pi*nu*Sigma = const
            else:
                raise ValueError(f"Unknown visc_mode {visc_mode}")

            mdot0 = 3.0 * math.pi * (alpha_eff * h2_sq) * 1.0
            inp = rdir / f"{name}.athinput"
            inp.write_text(make_athinput(
                f"{name}_M16_1000orb",
                qval,
                tlim,
                t_ramp_orbits=1.0,
                h_over_r=0.07,
                r_edge=0.0,
                r_cut=2.5,
                n_cut=4.0,
                sigma_slope=sigma_slope,
                visc_alpha=visc_alpha,
                visc_nu0=visc_nu0,
                beta_cool=0.1,
                r_damp=96.0,
                r_feed=116.0,
                damp_rate=2.0,
                const_mdot_feed=True,
                sink_2_enable=sink2,
                sink_2_radius=0.35,
                sink_2_rate=0.5,
                bh1_level=5,
                bh2_level=5,
                r_lev1=64.0,
                r_lev2=36.0,
                r_lev3=22.0,
                r_lev4=14.5,
                r_track1=4.5,
                r_track2=max(2.5 * cst["r_hill"], 2.5),
                cfl=0.40,
                hst_dt=5.0,
                bin_dt=20.0 * t_orb,
                adm_dt=100.0 * t_orb,
                rst_dt=25.0 * t_orb,
                ncycle_check=32,
                ndiag=2000,
            ))
            manifest["cases"].append({
                "gpu_id": gid, "name": name, "Q": qval, "norbits": norbits,
                "bh_level": 5, "dx_min": 0.0625, "r_hill": cst["r_hill"],
                "visc_mode": visc_mode, "alpha_eff": alpha_eff,
                "visc_nu0": visc_nu0, "visc_alpha": visc_alpha,
                "sigma_slope": sigma_slope, "mdot0_target": mdot0,
                "sink_2_enable": sink2, "dir": str(rdir), "athinput": str(inp),
            })

        (wdir / "manifest.json").write_text(json.dumps(manifest, indent=2))

        lines = [
            "#!/usr/bin/env bash",
            f"#SBATCH --job-name={job_name}",
            "#SBATCH --partition=b200",
            "#SBATCH --reservation=ssci-haiyangw-nov2026",
            "#SBATCH --nodelist=gb211",
            "#SBATCH --nodes=1",
            "#SBATCH --ntasks=8",
            "#SBATCH --cpus-per-task=8",
            "#SBATCH --mem=512G",
            "#SBATCH --gres=gpu:8",
            "#SBATCH --time=24:00:00",
            f"#SBATCH --output={wdir}/slurm_{wave_tag}_%j.log",
            f"#SBATCH --error={wdir}/slurm_{wave_tag}_%j.log",
            "",
            "set -euo pipefail",
            f'echo "=== {wave_tag} (8x1-GPU M/16 1000-Orbit Constant-Mdot Feeding) started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="',
            "",
            "run_case_1gpu() {",
            '  local gid="$1"',
            '  local rdir="$2"',
            '  local inp="$3"',
            '  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi',
            '  local latest_rst',
            '  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)',
            '  if [[ -n "${latest_rst}" ]]; then',
            '    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -r "${{latest_rst}}" -t 23:30:00',
            '  else',
            '    echo "[GPU ${gid}] Starting ${rdir} fresh"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -i "${{inp}}" -t 23:30:00',
            '  fi',
            '  if grep -qE "Terminating on time limit|Terminating because simulation time reached tlim" "${rdir}/stdout.log" 2>/dev/null; then',
            '    touch "${rdir}/.done"',
            '  fi',
            "}",
            "",
            "pids=()",
        ]
        for c in manifest["cases"]:
            lines.append(f'run_case_1gpu {c["gpu_id"]} "{c["dir"]}" "{c["athinput"]}" & pids+=("$!")')
        lines.extend([
            "fail=0",
            'for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done',
            'if [[ "${fail}" -ne 0 ]]; then echo "One or more runs exited non-zero" >&2; exit 1; fi',
            f'echo "=== {wave_tag} segment finished cleanly ==="',
        ])
        sbatch_path = WT_ROOT / "emri_disk2d" / f"{wave_tag}.sbatch"
        sbatch_path.write_text("\n".join(lines) + "\n")
        return sbatch_path

    wave1_cases = [
        (0, "W1_q0_nu01_M16",         0.0,    "const_nu",    0.10, False),
        (1, "W1_Q50_nu01_M16",        50.0,   "const_nu",    0.10, False),
        (2, "W1_Q100_nu01_M16",       100.0,  "const_nu",    0.10, False),
        (3, "W1_Q1000_nu01_M16",      1000.0, "const_nu",    0.10, False),
        (4, "W1_Q1e4_nu01_M16",       1.0e4,  "const_nu",    0.10, False),
        (5, "W1_Q100_nu01_sink_M16",  100.0,  "const_nu",    0.10, True),
        (6, "W1_Q50_nu01_sink_M16",   50.0,   "const_nu",    0.10, True),
        (7, "W1_Q100_alpha01_ss_M16", 100.0,  "const_alpha", 0.10, True),
    ]
    wave2_cases = [
        (0, "W2_Q50_nu003_M16",        50.0,   "const_nu",    0.03, True),
        (1, "W2_Q100_nu003_M16",       100.0,  "const_nu",    0.03, True),
        (2, "W2_Q1000_nu003_M16",      1000.0, "const_nu",    0.03, False),
        (3, "W2_Q100_nu001_M16",       100.0,  "const_nu",    0.01, True),
        (4, "W2_Q1000_nu001_M16",      1000.0, "const_nu",    0.01, False),
        (5, "W2_Q50_alpha01_ss_M16",   50.0,   "const_alpha", 0.10, True),
        (6, "W2_Q1000_alpha01_ss_M16", 1000.0, "const_alpha", 0.10, False),
        (7, "W2_Q100_alpha003_ss_M16", 100.0,  "const_alpha", 0.03, True),
    ]

    p1 = build_wave("prod1000_wave1_nu01", "emri_w1_1k", wave1_cases)
    p2 = build_wave("prod1000_wave2_visc_sweep", "emri_w2_visc", wave2_cases)
    return p1, p2


def write_sep_sweep_m4(norbits: float = 300.0) -> Path:
    """Generate 8x1-GPU M/4 separation sweep (Q=1e3, 1e4; r_orb=15,25,40,60 M)."""
    import json
    import math
    import re

    wave_name = "sep_sweep_Q1e3_Q1e4_M4"
    job_name = "emri_sep_m4"
    out_dir = RUN_ROOT / wave_name
    out_dir.mkdir(parents=True, exist_ok=True)

    h_over_r = 0.07
    alpha_eff = 0.10
    beta_cool = 0.10

    # Separation-dependent domain and AMR geometry preserving dx_min = 0.25 M (M/4)
    # with root spacing dx0 = 4.0 M (2*domain_half/base_nx = 4.0) and bh_level = 4.
    sep_cfg = {
        15.0: dict(
            domain_half=256.0, base_nx=128, r_damp=192.0, r_feed=232.0,
            r_lev=(128.0, 64.0, 28.0, -1.0), r_track1=5.5, r_track2=4.0,
        ),
        25.0: dict(
            domain_half=256.0, base_nx=128, r_damp=192.0, r_feed=232.0,
            r_lev=(160.0, 80.0, 38.0, -1.0), r_track1=5.5, r_track2=4.5,
        ),
        40.0: dict(
            domain_half=512.0, base_nx=256, r_damp=384.0, r_feed=464.0,
            r_lev=(256.0, 112.0, 56.0, -1.0), r_track1=5.5, r_track2=7.0,
        ),
        60.0: dict(
            domain_half=512.0, base_nx=256, r_damp=384.0, r_feed=464.0,
            r_lev=(320.0, 144.0, 76.0, -1.0), r_track1=5.5, r_track2=10.5,
        ),
    }

    specs = [
        (0, "S_Q1000_r15_M4", 1000.0,  15.0),
        (1, "S_Q1000_r25_M4", 1000.0,  25.0),
        (2, "S_Q1000_r40_M4", 1000.0,  40.0),
        (3, "S_Q1000_r60_M4", 1000.0,  60.0),
        (4, "S_Q1e4_r15_M4",  10000.0, 15.0),
        (5, "S_Q1e4_r25_M4",  10000.0, 25.0),
        (6, "S_Q1e4_r40_M4",  10000.0, 40.0),
        (7, "S_Q1e4_r60_M4",  10000.0, 60.0),
    ]

    manifest_cases = []
    run_cmds = []
    for gid, cname, q_val, r_orb in specs:
        cfg = sep_cfg[r_orb]
        omega_orb = r_orb ** (-1.5)
        t_orb = 2.0 * math.pi / omega_orb
        tlim = norbits * t_orb
        visc_nu0 = alpha_eff * (h_over_r ** 2) * math.sqrt(r_orb)
        soft_2 = 0.5 * h_over_r * r_orb
        mdot0_target = 3.0 * math.pi * visc_nu0
        r_hill = r_orb * ((1.0 / (3.0 * q_val)) ** (1.0 / 3.0))

        r_lev1, r_lev2, r_lev3, r_lev4 = cfg["r_lev"]
        domain_half = cfg["domain_half"]
        base_nx = cfg["base_nx"]
        dx0 = (2.0 * domain_half) / base_nx
        bh_level = 4
        dx_min = dx0 / (2 ** bh_level)

        txt = make_athinput(
            f"{cname}_{int(norbits)}orb",
            q_val,
            tlim,
            r_orb=r_orb,
            t_ramp_orbits=1.0,
            h_over_r=h_over_r,
            r_cut=2.5,
            n_cut=4.0,
            sigma_slope=0.0,
            visc_alpha=0.0,
            visc_nu0=visc_nu0,
            beta_cool=beta_cool,
            r_damp=cfg["r_damp"],
            r_feed=cfg["r_feed"],
            damp_rate=2.0,
            const_mdot_feed=True,
            sink_2_enable=False,
            bh1_level=bh_level,
            bh2_level=bh_level,
            r_track1=cfg["r_track1"],
            r_track2=cfg["r_track2"],
            r_track1_l6=-1.0,
            r_track2_l6=-1.0,
            r_lev1=r_lev1,
            r_lev2=r_lev2,
            r_lev3=r_lev3,
            r_lev4=r_lev4,
            domain_half=domain_half,
            base_nx=base_nx,
            mb_nx=32,
            cfl=0.40,
            hst_dt=round(t_orb / 40.0, 2),
            bin_dt=10.0 * t_orb,
            adm_dt=100.0 * t_orb,
            rst_dt=25.0 * t_orb,
            ncycle_check=32,
            max_nmb_per_rank=1024,
            ndiag=2000,
        )
        # Ensure secondary softening scales cleanly with local disk scale height 0.5*(H/r)*r_orb.
        txt, n_sub = re.subn(
            r"(?m)^(soft_2\s*=\s*).*$",
            rf"\g<1>{soft_2:.8g}",
            txt,
        )
        if n_sub != 1:
            raise RuntimeError(f"Expected 1 soft_2 line in athinput for {cname}, got {n_sub}")

        case_dir = out_dir / cname
        case_dir.mkdir(parents=True, exist_ok=True)
        inp_path = case_dir / f"{cname}.athinput"
        inp_path.write_text(txt)

        manifest_cases.append(
            {
                "gpu_id": gid,
                "name": cname,
                "Q": q_val,
                "q": 1.0 / q_val,
                "r_orb": r_orb,
                "omega_orb": omega_orb,
                "t_orb": t_orb,
                "norbits": norbits,
                "tlim": tlim,
                "soft_2": soft_2,
                "bh_level": bh_level,
                "dx0": dx0,
                "dx_min": dx_min,
                "domain_half": domain_half,
                "base_nx": base_nx,
                "r_damp": cfg["r_damp"],
                "r_feed": cfg["r_feed"],
                "r_hill": r_hill,
                "visc_mode": "const_nu",
                "alpha_eff": alpha_eff,
                "visc_nu0": visc_nu0,
                "visc_alpha": 0.0,
                "sigma_slope": 0.0,
                "mdot0_target": mdot0_target,
                "sink_2_enable": False,
                "dir": str(case_dir),
                "athinput": str(inp_path),
            }
        )
        run_cmds.append(
            f'run_case_1gpu {gid} "{case_dir}" "{inp_path}" & pids+=("$!")'
        )

    manifest = {
        "wave": wave_name,
        "resolution": "M/4",
        "norbits": norbits,
        "const_mdot_feed": True,
        "h_over_r": h_over_r,
        "alpha_eff": alpha_eff,
        "beta_cool": beta_cool,
        "cases": manifest_cases,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    sbatch_path = WT_ROOT / "emri_disk2d" / f"{wave_name}.sbatch"
    log_pattern = out_dir / f"slurm_{wave_name}_%j.log"
    sbatch_lines = [
        "#!/usr/bin/env bash",
        f"#SBATCH --job-name={job_name}",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=8",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=512G",
        "#SBATCH --gres=gpu:8",
        "#SBATCH --time=24:00:00",
        f"#SBATCH --output={log_pattern}",
        f"#SBATCH --error={log_pattern}",
        "",
        "set -euo pipefail",
        f'echo "=== {wave_name} (8x1-GPU M/4 Q=1e3,1e4 Separation Sweep r_orb=15..60 M) started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="',
        "",
        "run_case_1gpu() {",
        '  local gid="$1"',
        '  local rdir="$2"',
        '  local inp="$3"',
        '  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi',
        "  local latest_rst",
        '  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)',
        '  if [[ -n "${latest_rst}" ]]; then',
        '    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"',
        f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -r "${{latest_rst}}" -t 23:30:00',
        "  else",
        '    echo "[GPU ${gid}] Starting ${rdir} fresh"',
        f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -i "${{inp}}" -t 23:30:00',
        "  fi",
        '  if grep -qE "Terminating on time limit|Terminating because simulation time reached tlim" "${rdir}/stdout.log" 2>/dev/null; then',
        '    touch "${rdir}/.done"',
        "  fi",
        "}",
        "",
        "pids=()",
        *run_cmds,
        "fail=0",
        'for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done',
        'if [[ "${fail}" -ne 0 ]]; then echo "One or more runs exited non-zero" >&2; exit 1; fi',
        f'echo "=== {wave_name} segment finished cleanly ==="',
    ]
    sbatch_path.write_text("\n".join(sbatch_lines) + "\n")
    sbatch_path.chmod(0o755)
    return sbatch_path


def write_sink_study(norbits: float = 150.0) -> tuple[Path, Path]:
    """Generate 12-run sink parameter convergence study (Q=1e3, 1e4 at r_orb=10 M)
    strictly assigned to vacant B200 GPU lanes (0, 1, 4, 5) with extended Newtonian+GR
    torque diagnostics (sink_diag.hst) and radial angular momentum profiles (radprof.dat)."""
    study_name = "sink_study_Q1e3_Q1e4_r10"
    out_dir = RUN_ROOT / study_name
    out_dir.mkdir(parents=True, exist_ok=True)

    r_orb = 10.0
    h_over_r = 0.07
    alpha_eff = 0.10
    beta_cool = 0.10
    cst0 = orbit_constants(1000.0, r_orb=r_orb, h_over_r=h_over_r)
    t_orb = cst0["t_orb"]
    tlim = norbits * t_orb
    visc_nu0 = alpha_eff * (h_over_r ** 2) * math.sqrt(r_orb)
    mdot0_target = 3.0 * math.pi * visc_nu0

    # (lane_gpu, stage, name, Q, sink_enable, sink_mode, rs_over_rhill, sink_rate, bh2_level)
    # Standard sink (mode=0) convergence study tuning sink radius (r_s/r_H) & rate (gamma_s/Omega_orb)
    specs = [
        # Lane GPU 0 (~8.4 h total)
        (0, 1, "SK01_Q1000_r05_g05_M16",   1000.0,  True,  0, 0.50,  0.5, 5),
        (0, 2, "SK05_Q1000_r025_g5_M16",   1000.0,  True,  0, 0.25,  5.0, 5),
        (0, 3, "SK09_Q1000_nosink_M16",    1000.0,  False, 0, 0.50,  0.0, 5),
        # Lane GPU 1 (~13.8 h total)
        (1, 1, "SK02_Q1000_r05_g5_M16",    1000.0,  True,  0, 0.50,  5.0, 5),
        (1, 2, "SK06_Q1000_r025_g20_M32",  1000.0,  True,  0, 0.25, 20.0, 6),
        (1, 3, "SK11_Q1e4_r05_g5_M32",     10000.0, True,  0, 0.50,  5.0, 6),
        # Lane GPU 4 (~8.4 h total)
        (4, 1, "SK03_Q1000_r05_g20_M16",   1000.0,  True,  0, 0.50, 20.0, 5),
        (4, 2, "SK07_Q1e4_r05_g05_M16",    10000.0, True,  0, 0.50,  0.5, 5),
        (4, 3, "SK10_Q1e4_nosink_M16",     10000.0, False, 0, 0.50,  0.0, 5),
        # Lane GPU 5 (~11.1 h total)
        (5, 1, "SK04_Q1e4_r05_g5_M16",     10000.0, True,  0, 0.50,  5.0, 5),
        (5, 2, "SK08_Q1e4_r05_g20_M16",    10000.0, True,  0, 0.50, 20.0, 5),
        (5, 3, "SK12_Q1e4_r025_g5_M32",    10000.0, True,  0, 0.25,  5.0, 6),
    ]

    lanes: dict[int, list[dict]] = {0: [], 1: [], 4: [], 5: []}
    manifest_cases = []
    for gid, stage, cname, q_val, s_en, s_mode, rs_frac, s_rate, bh2_lev in specs:
        cst = orbit_constants(q_val, r_orb=r_orb, h_over_r=h_over_r)
        r_hill = cst["r_hill"]
        r_sink = rs_frac * r_hill
        dx_bh2 = 2.0 / (2 ** bh2_lev)

        txt = make_athinput(
            f"{cname}_{int(norbits)}orb",
            q_val,
            tlim,
            r_orb=r_orb,
            t_ramp_orbits=1.0,
            h_over_r=h_over_r,
            r_cut=2.5,
            n_cut=4.0,
            sigma_slope=0.0,
            visc_alpha=0.0,
            visc_nu0=visc_nu0,
            beta_cool=beta_cool,
            r_damp=96.0,
            r_feed=116.0,
            damp_rate=2.0,
            const_mdot_feed=True,
            sink_2_enable=s_en,
            sink_2_radius=r_sink,
            sink_2_rate=s_rate,
            sink_2_mode=s_mode,
            sink_diag_enable=True,
            radprof_enable=True,
            radprof_nbin=160,
            radprof_rmin=2.05,
            radprof_rmax=96.0,
            radprof_stride=20,
            bh1_level=5,
            bh2_level=bh2_lev,
            r_lev1=64.0,
            r_lev2=36.0,
            r_lev3=22.0,
            r_lev4=14.5,
            r_track1=4.5,
            r_track2=max(2.5 * r_hill, 2.5),
            r_track1_l6=3.0,
            r_track2_l6=max(1.5 * r_hill, 1.25),
            domain_half=128.0,
            base_nx=128,
            mb_nx=32,
            cfl=0.40,
            hst_dt=5.0,
            bin_dt=15.0 * t_orb,
            adm_dt=75.0 * t_orb,
            rst_dt=25.0 * t_orb,
            ncycle_check=32,
            max_nmb_per_rank=1024,
            ndiag=2000,
        )
        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        inp_path = cdir / f"{cname}.athinput"
        inp_path.write_text(txt)

        entry = {
            "gpu_id": gid,
            "stage": stage,
            "name": cname,
            "Q": q_val,
            "q": 1.0 / q_val,
            "r_orb": r_orb,
            "omega_orb": cst["omega_orb"],
            "t_orb": t_orb,
            "norbits": norbits,
            "tlim": tlim,
            "soft_2": cst["soft_2"],
            "r_hill": r_hill,
            "bh1_level": 5,
            "bh2_level": bh2_lev,
            "dx_bh1": 0.0625,
            "dx_bh2": dx_bh2,
            "visc_mode": "const_nu",
            "alpha_eff": alpha_eff,
            "visc_nu0": visc_nu0,
            "mdot0_target": mdot0_target,
            "sink_2_enable": s_en,
            "sink_2_mode": s_mode,
            "sink_2_mode_label": ("nosink" if not s_en else ("tf" if s_mode == 1 else "std")),
            "rs_over_rhill": rs_frac if s_en else 0.0,
            "sink_2_radius": r_sink if s_en else 0.0,
            "sink_2_rate": s_rate if s_en else 0.0,
            "dir": str(cdir),
            "athinput": str(inp_path),
        }
        manifest_cases.append(entry)
        lanes[gid].append(entry)

    manifest = {
        "wave": study_name,
        "r_orb": r_orb,
        "t_orb": t_orb,
        "norbits": norbits,
        "const_mdot_feed": True,
        "h_over_r": h_over_r,
        "alpha_eff": alpha_eff,
        "beta_cool": beta_cool,
        "vacant_gpu_lanes": [0, 1, 4, 5],
        "cases": manifest_cases,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    def build_runner_body() -> list[str]:
        body = [
            "set -euo pipefail",
            f'echo "=== {study_name} (4-GPU vacant lanes 0,1,4,5; 12 sink convergence runs, {norbits:.0f} orbits) started on $(hostname -s) job=${{SLURM_JOB_ID:-none}} ==="',
            "",
            "run_case_1gpu() {",
            '  local gid="$1"',
            '  local rdir="$2"',
            '  local inp="$3"',
            '  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi',
            "  local latest_rst",
            '  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)',
            '  if [[ -n "${latest_rst}" ]]; then',
            '    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -r "${{latest_rst}}" -t 14:00:00',
            "  else",
            '    echo "[GPU ${gid}] Starting ${rdir} fresh"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -i "${{inp}}" -t 14:00:00',
            "  fi",
            '  if grep -qE "Terminating on time limit|Terminating because simulation time reached tlim" "${rdir}/stdout.log" 2>/dev/null; then',
            '    touch "${rdir}/.done"',
            '    echo "[GPU ${gid}] Completed ${rdir}"',
            "  fi",
            "}",
            "",
        ]
        for gid in (0, 1, 4, 5):
            body.append(f"run_lane_{gid}() {{")
            for c in lanes[gid]:
                body.append(f'  run_case_1gpu {gid} "{c["dir"]}" "{c["athinput"]}"')
            body.append("}")
            body.append("")
        body.extend([
            "pids=()",
            'run_lane_0 & pids+=("$!")',
            'run_lane_1 & pids+=("$!")',
            'run_lane_4 & pids+=("$!")',
            'run_lane_5 & pids+=("$!")',
            "fail=0",
            'for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done',
            'if [[ "${fail}" -ne 0 ]]; then echo "One or more sink study runs exited non-zero" >&2; exit 1; fi',
            f'echo "=== {study_name} segment finished cleanly ==="',
        ])
        return body

    runner_path = WT_ROOT / "emri_disk2d" / "sink_study_vacant4gpu.sh"
    runner_path.write_text("\n".join(["#!/usr/bin/env bash", "", *build_runner_body()]) + "\n")
    runner_path.chmod(0o755)

    sbatch_path = WT_ROOT / "emri_disk2d" / f"{study_name}.sbatch"
    log_pattern = out_dir / f"slurm_{study_name}_%j.log"
    sbatch_hdr = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri_sink_st",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=4",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=256G",
        "#SBATCH --gres=gpu:4",
        "#SBATCH --time=16:00:00",
        f"#SBATCH --output={log_pattern}",
        f"#SBATCH --error={log_pattern}",
        "",
    ]
    sbatch_path.write_text("\n".join([*sbatch_hdr, *build_runner_body()]) + "\n")
    sbatch_path.chmod(0o755)
    return runner_path, sbatch_path


def write_sink_hr1000(norbits: float = 1000.0) -> tuple[Path, Path, Path]:
    """Generate 8-run high-resolution (M/32 at BH2, 64^2 MeshBlocks) 1000-orbit
    standard-sink (mode=0, r_s = 0.25 r_H) convergence study across
    gamma_s / Omega_orb in {0.1, 0.5, 1.0, 5.0} for Q = 1e3 and Q = 1e4."""
    study_name = "sink_hr1000_r025_mb64"
    out_dir = RUN_ROOT / study_name
    out_dir.mkdir(parents=True, exist_ok=True)

    r_orb = 10.0
    h_over_r = 0.07
    alpha_eff = 0.10
    beta_cool = 0.10
    rs_frac = 0.25
    bh1_lev = 5
    bh2_lev = 6
    mb_nx = 64
    cst0 = orbit_constants(1000.0, r_orb=r_orb, h_over_r=h_over_r)
    t_orb = cst0["t_orb"]
    tlim = norbits * t_orb
    visc_nu0 = alpha_eff * (h_over_r ** 2) * math.sqrt(r_orb)
    mdot0_target = 3.0 * math.pi * visc_nu0

    # (gpu_id, batch, name, Q, sink_rate)
    specs = [
        # Batch 1: Q=1e3 immediately on vacant GPUs 0, 1, 4, 5
        (0, 1, "HR01_Q1000_r025_g01_M32", 1000.0,  0.1),
        (1, 1, "HR02_Q1000_r025_g05_M32", 1000.0,  0.5),
        (4, 1, "HR03_Q1000_r025_g1_M32",  1000.0,  1.0),
        (5, 1, "HR04_Q1000_r025_g5_M32",  1000.0,  5.0),
        # Batch 2: Q=1e4 on GPUs 2, 6 once r=40 M finishes; GPUs 3, 7 in chained 8-GPU job
        (2, 2, "HR05_Q1e4_r025_g01_M32",  10000.0, 0.1),
        (6, 2, "HR06_Q1e4_r025_g05_M32",  10000.0, 0.5),
        (3, 3, "HR07_Q1e4_r025_g1_M32",   10000.0, 1.0),
        (7, 3, "HR08_Q1e4_r025_g5_M32",   10000.0, 5.0),
    ]

    manifest_cases = []
    for gid, batch, cname, q_val, s_rate in specs:
        cst = orbit_constants(q_val, r_orb=r_orb, h_over_r=h_over_r)
        r_hill = cst["r_hill"]
        r_sink = rs_frac * r_hill
        dx_bh1 = 2.0 / (2 ** bh1_lev)
        dx_bh2 = 2.0 / (2 ** bh2_lev)

        txt = make_athinput(
            f"{cname}_{int(norbits)}orb",
            q_val,
            tlim,
            r_orb=r_orb,
            t_ramp_orbits=1.0,
            h_over_r=h_over_r,
            r_cut=2.5,
            n_cut=4.0,
            sigma_slope=0.0,
            visc_alpha=0.0,
            visc_nu0=visc_nu0,
            beta_cool=beta_cool,
            r_damp=96.0,
            r_feed=116.0,
            damp_rate=2.0,
            const_mdot_feed=True,
            sink_2_enable=True,
            sink_2_radius=r_sink,
            sink_2_rate=s_rate,
            sink_2_mode=0,
            sink_diag_enable=True,
            radprof_enable=True,
            radprof_nbin=160,
            radprof_rmin=2.05,
            radprof_rmax=96.0,
            radprof_stride=40,
            bh1_level=bh1_lev,
            bh2_level=bh2_lev,
            r_lev1=64.0,
            r_lev2=36.0,
            r_lev3=22.0,
            r_lev4=14.5,
            r_track1=4.5,
            r_track2=max(2.5 * r_hill, 2.5),
            r_track1_l6=3.0,
            r_track2_l6=max(1.5 * r_hill, 1.25),
            domain_half=128.0,
            base_nx=128,
            mb_nx=mb_nx,
            cfl=0.40,
            hst_dt=5.0,
            bin_dt=20.0 * t_orb,
            adm_dt=200.0 * t_orb,
            rst_dt=25.0 * t_orb,
            ncycle_check=32,
            max_nmb_per_rank=1024,
            ndiag=4000,
        )
        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        inp_path = cdir / f"{cname}.athinput"
        inp_path.write_text(txt)

        manifest_cases.append({
            "gpu_id": gid,
            "stage": batch,
            "name": cname,
            "Q": q_val,
            "q": 1.0 / q_val,
            "r_orb": r_orb,
            "omega_orb": cst["omega_orb"],
            "t_orb": t_orb,
            "norbits": norbits,
            "tlim": tlim,
            "soft_2": cst["soft_2"],
            "r_hill": r_hill,
            "mb_nx": mb_nx,
            "bh1_level": bh1_lev,
            "bh2_level": bh2_lev,
            "dx_bh1": dx_bh1,
            "dx_bh2": dx_bh2,
            "visc_mode": "const_nu",
            "alpha_eff": alpha_eff,
            "visc_nu0": visc_nu0,
            "mdot0_target": mdot0_target,
            "sink_2_enable": True,
            "sink_2_mode": 0,
            "sink_2_mode_label": "std",
            "rs_over_rhill": rs_frac,
            "sink_2_radius": r_sink,
            "sink_2_rate": s_rate,
            "dir": str(cdir),
            "athinput": str(inp_path),
        })

    manifest = {
        "wave": study_name,
        "r_orb": r_orb,
        "t_orb": t_orb,
        "norbits": norbits,
        "mb_nx": mb_nx,
        "bh1_level": bh1_lev,
        "bh2_level": bh2_lev,
        "rs_over_rhill": rs_frac,
        "const_mdot_feed": True,
        "h_over_r": h_over_r,
        "alpha_eff": alpha_eff,
        "beta_cool": beta_cool,
        "cases": manifest_cases,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    def build_concurrent_body(selected: list[dict], soft_wall: str, banner: str) -> list[str]:
        body = [
            "set -euo pipefail",
            f'echo "=== {banner} started on $(hostname -s) job=${{SLURM_JOB_ID:-none}} ==="',
            "",
            "run_case_1gpu() {",
            '  local gid="$1"',
            '  local rdir="$2"',
            '  local inp="$3"',
            '  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi',
            "  local latest_rst",
            '  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)',
            '  if [[ -n "${latest_rst}" ]]; then',
            '    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -r "${{latest_rst}}" -t {soft_wall}',
            "  else",
            '    echo "[GPU ${gid}] Starting ${rdir} fresh"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -i "${{inp}}" -t {soft_wall}',
            "  fi",
            '  if grep -q "Terminating on time limit" "${rdir}/stdout.log" 2>/dev/null; then',
            '    touch "${rdir}/.done"',
            '    echo "[GPU ${gid}] Completed ${rdir}"',
            "  fi",
            "}",
            "",
            "pids=()",
        ]
        for c in selected:
            body.append(f'run_case_1gpu {c["gpu_id"]} "{c["dir"]}" "{c["athinput"]}" & pids+=("$!")')
        body.extend([
            "fail=0",
            'for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done',
            'if [[ "${fail}" -ne 0 ]]; then echo "One or more high-res sink runs exited non-zero" >&2; exit 1; fi',
            f'echo "=== {banner} segment finished cleanly ==="',
        ])
        return body

    batch1 = [c for c in manifest_cases if c["stage"] == 1]
    batch2 = [c for c in manifest_cases if c["stage"] == 2]

    runner4 = WT_ROOT / "emri_disk2d" / "sink_hr1000_vacant4gpu.sh"
    runner4.write_text(
        "\n".join([
            "#!/usr/bin/env bash",
            "",
            *build_concurrent_body(
                batch1, "13:30:00",
                f"{study_name} (4-GPU vacant lanes 0,1,4,5; Q=1e3 M/32 64^2 {norbits:.0f} orbits)",
            ),
        ]) + "\n"
    )
    runner4.chmod(0o755)

    runner2 = WT_ROOT / "emri_disk2d" / "sink_hr1000_vacant2gpu.sh"
    runner2.write_text(
        "\n".join([
            "#!/usr/bin/env bash",
            "",
            *build_concurrent_body(
                batch2, "12:30:00",
                f"{study_name} (2-GPU vacant lanes 2,6; Q=1e4 M/32 64^2 {norbits:.0f} orbits)",
            ),
        ]) + "\n"
    )
    runner2.chmod(0o755)

    sbatch_path = WT_ROOT / "emri_disk2d" / f"{study_name}.sbatch"
    log_pattern = out_dir / f"slurm_{study_name}_%j.log"
    sbatch_hdr = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri_sink_hr",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=8",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=512G",
        "#SBATCH --gres=gpu:8",
        "#SBATCH --time=24:00:00",
        f"#SBATCH --output={log_pattern}",
        f"#SBATCH --error={log_pattern}",
        "",
    ]
    sbatch_path.write_text(
        "\n".join([
            *sbatch_hdr,
            *build_concurrent_body(
                manifest_cases, "23:30:00",
                f"{study_name} (8-GPU M/32 64^2 r_s=0.25r_H {norbits:.0f} orbits)",
            ),
        ]) + "\n"
    )
    sbatch_path.chmod(0o755)
    return runner4, runner2, sbatch_path


def write_agndisk_sks_lr200(norbits: float = 200.0):
    """8-GPU low-resolution (M/16, 64^2 MB) 200-orbit AGN-disk EMRI campaign
    using SKS-2017 covariant trace-free Israel-Stewart viscosity + 4D-covariant
    isentropic secondary sink across Q in {200, 1000}, alpha in {0.10, 0.03},
    r_orb in {10 M, 20 M}, gamma_s = 1.0, r_s = 0.25 r_H.
    """
    study_name = "agndisk_sks_lr200"
    out_dir = RUN_ROOT / study_name
    out_dir.mkdir(parents=True, exist_ok=True)

    h_over_r = 0.07
    beta_cool = 0.1
    rs_frac = 0.25
    gamma_s = 1.0
    bh1_lev = 5
    bh2_lev = 5
    mb_nx = 64
    base_nx = 128
    domain_half = 128.0
    dx0 = (2.0 * domain_half) / base_nx
    dx_bh1 = dx0 / (2 ** bh1_lev)
    dx_bh2 = dx0 / (2 ** bh2_lev)

    # (gpu_id, name, Q, alpha_eff, r_orb)
    cases_spec = [
        (0, "S01_Q200_a010_r10_M16",  200.0,  0.10, 10.0),
        (1, "S02_Q200_a003_r10_M16",  200.0,  0.03, 10.0),
        (2, "S03_Q1000_a010_r10_M16", 1000.0, 0.10, 10.0),
        (3, "S04_Q1000_a003_r10_M16", 1000.0, 0.03, 10.0),
        (4, "S05_Q200_a010_r20_M16",  200.0,  0.10, 20.0),
        (5, "S06_Q200_a003_r20_M16",  200.0,  0.03, 20.0),
        (6, "S07_Q1000_a010_r20_M16", 1000.0, 0.10, 20.0),
        (7, "S08_Q1000_a003_r20_M16", 1000.0, 0.03, 20.0),
    ]

    manifest_cases = []
    for gpu_id, cname, q_val, alpha_eff, r_orb in cases_spec:
        cst = orbit_constants(q_val, r_orb=r_orb, h_over_r=h_over_r)
        t_orb = cst["t_orb"]
        r_hill = cst["r_hill"]
        tlim = norbits * t_orb
        visc_nu0 = alpha_eff * (h_over_r ** 2) * math.sqrt(r_orb)
        r_sink = rs_frac * r_hill
        mdot0_target = 3.0 * math.pi * visc_nu0

        if r_orb <= 12.0:
            r_lev1, r_lev2, r_lev3, r_lev4 = 64.0, 36.0, 22.0, 14.5
            radprof_rmax = 80.0
        else:
            r_lev1, r_lev2, r_lev3, r_lev4 = 68.0, 42.0, 26.0, 14.5
            radprof_rmax = 90.0

        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        inp_text = make_athinput(
            cname,
            q_val,
            tlim,
            r_orb=r_orb,
            t_ramp_orbits=1.0,
            h_over_r=h_over_r,
            sigma_slope=0.0,
            visc_alpha=0.0,
            visc_nu0=visc_nu0,
            gr_visc_is=True,
            visc_zeta_fac=5.0,
            visc_stress_cap=0.1,
            visc_r_hor_cut=2.0,
            visc_w_hor_cut=0.8,
            beta_cool=beta_cool,
            const_mdot_feed=True,
            sink_2_enable=True,
            sink_2_radius=r_sink,
            sink_2_rate=gamma_s,
            sink_2_mode=0,
            sink_diag_enable=True,
            radprof_enable=True,
            radprof_nbin=160,
            radprof_rmin=2.05,
            radprof_rmax=radprof_rmax,
            radprof_stride=20,
            bh1_level=bh1_lev,
            bh2_level=bh2_lev,
            r_lev1=r_lev1,
            r_lev2=r_lev2,
            r_lev3=r_lev3,
            r_lev4=r_lev4,
            domain_half=domain_half,
            base_nx=base_nx,
            mb_nx=mb_nx,
            cfl=0.40,
            hst_dt=0.02 * t_orb,
            bin_dt=2.0 * t_orb,
            adm_dt=20.0 * t_orb,
            rst_dt=10.0 * t_orb,
            ncycle_check=32,
            max_nmb_per_rank=1024,
            ndiag=500,
        )
        inp_path = cdir / "input.athinput"
        inp_path.write_text(inp_text)

        manifest_cases.append({
            "gpu_id": gpu_id,
            "name": cname,
            "Q": q_val,
            "q": 1.0 / q_val,
            "r_orb": r_orb,
            "omega_orb": cst["omega_orb"],
            "t_orb": t_orb,
            "norbits": norbits,
            "tlim": tlim,
            "soft_2": cst["soft_2"],
            "r_hill": r_hill,
            "mb_nx": mb_nx,
            "bh1_level": bh1_lev,
            "bh2_level": bh2_lev,
            "dx_bh1": dx_bh1,
            "dx_bh2": dx_bh2,
            "visc_mode": "sks2017_const_nu",
            "alpha_eff": alpha_eff,
            "visc_nu0": visc_nu0,
            "visc_zeta_fac": 5.0,
            "visc_stress_cap": 0.1,
            "mdot0_target": mdot0_target,
            "sink_2_enable": True,
            "sink_2_mode": 0,
            "sink_2_mode_label": "covariant_isentropic",
            "rs_over_rhill": rs_frac,
            "sink_2_radius": r_sink,
            "sink_2_rate": gamma_s,
            "dir": str(cdir),
            "athinput": str(inp_path),
        })

    manifest = {
        "wave": study_name,
        "norbits": norbits,
        "mb_nx": mb_nx,
        "bh1_level": bh1_lev,
        "bh2_level": bh2_lev,
        "rs_over_rhill": rs_frac,
        "gamma_s": gamma_s,
        "const_mdot_feed": True,
        "h_over_r": h_over_r,
        "sigma_slope": 0.0,
        "beta_cool": beta_cool,
        "visc_scheme": "sks2017_trace_free_is",
        "cases": manifest_cases,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    sbatch_path = WT_ROOT / "emri_disk2d" / f"{study_name}.sbatch"
    log_pattern = out_dir / f"slurm_{study_name}_%j.log"
    lines = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri_sks_lr",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=8",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=512G",
        "#SBATCH --gres=gpu:8",
        "#SBATCH --time=24:00:00",
        f"#SBATCH --output={log_pattern}",
        f"#SBATCH --error={log_pattern}",
        "",
        "set -euo pipefail",
        f'echo "=== {study_name} (8-GPU M/16 64^2 SKS-2017 {norbits:.0f} orbits) started on $(hostname -s) job=${{SLURM_JOB_ID:-none}} ==="',
        "",
        "run_case_1gpu() {",
        '  local gid="$1"',
        '  local rdir="$2"',
        '  local inp="$3"',
        '  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi',
        "  local latest_rst",
        '  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)',
        '  if [[ -n "${latest_rst}" ]]; then',
        '    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"',
        f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -r "${{latest_rst}}" -t 23:30:00',
        "  else",
        '    echo "[GPU ${gid}] Starting ${rdir} fresh"',
        f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{B200_EXE}" -i "${{inp}}" -t 23:30:00',
        "  fi",
        '  if grep -q "Terminating on time limit" "${rdir}/stdout.log" 2>/dev/null; then',
        '    touch "${rdir}/.done"',
        '    echo "[GPU ${gid}] Completed ${rdir}"',
        "  fi",
        "}",
        "",
        "pids=()",
    ]
    for c in manifest_cases:
        lines.append(f'run_case_1gpu {c["gpu_id"]} "{c["dir"]}" "{c["athinput"]}" & pids+=("$!")')
    lines.extend([
        "fail=0",
        'for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done',
        'if [[ "${fail}" -ne 0 ]]; then echo "One or more agndisk_sks_lr200 runs exited non-zero" >&2; exit 1; fi',
        f'echo "=== {study_name} segment finished cleanly ==="',
    ])
    sbatch_path.write_text("\n".join(lines) + "\n")
    sbatch_path.chmod(0o755)
    return sbatch_path


def write_agndisk_sks_ecc01_lr200(norbits: float = 200.0, ecc: float = 0.1):
    """4-GPU matched eccentric (e=0.1, p=10 M) low-resolution (M/16, 64^2 MB)
    200-azimuthal-orbit (~126.5 radial-period) AGN-disk EMRI wave on idle GPUs 0-3,
    directly matched to circular S01..S04 (Q in {200, 1000}, alpha in {0.10, 0.03},
    SKS-2017 trace-free viscosity, beta_cool=0.1, Gamma=5/3, covariant sink mode=0).
    """
    study_name = "agndisk_sks_ecc01_lr200"
    out_dir = RUN_ROOT / study_name
    out_dir.mkdir(parents=True, exist_ok=True)

    p_orb = 10.0
    h_over_r = 0.07
    beta_cool = 0.1
    rs_frac = 0.25
    gamma_s = 1.0
    bh1_lev = 5
    bh2_lev = 5
    mb_nx = 64
    base_nx = 128
    domain_half = 128.0
    dx0 = (2.0 * domain_half) / base_nx
    dx_bh1 = dx0 / (2 ** bh1_lev)
    dx_bh2 = dx0 / (2 ** bh2_lev)

    # (gpu_id, name, Q, alpha_eff)
    cases_spec = [
        (0, "E01_Q200_a010_p10_e01_M16",  200.0,  0.10),
        (1, "E02_Q200_a003_p10_e01_M16",  200.0,  0.03),
        (2, "E03_Q1000_a010_p10_e01_M16", 1000.0, 0.10),
        (3, "E04_Q1000_a003_p10_e01_M16", 1000.0, 0.03),
    ]

    manifest_cases = []
    for gpu_id, cname, q_val, alpha_eff in cases_spec:
        cst = orbit_constants(q_val, r_orb=p_orb, h_over_r=h_over_r, ecc=ecc)
        t_phi = cst["t_orb"]
        t_rad = cst["t_rad"]
        r_hill = cst["r_hill"]
        tlim = norbits * t_phi
        visc_nu0 = alpha_eff * (h_over_r ** 2) * math.sqrt(p_orb)
        r_sink = rs_frac * r_hill
        mdot0_target = 3.0 * math.pi * visc_nu0

        cdir = out_dir / cname
        cdir.mkdir(parents=True, exist_ok=True)
        inp_text = make_athinput(
            cname,
            q_val,
            tlim,
            r_orb=p_orb,
            ecc=ecc,
            phi0=0.0,
            chi0=0.0,
            t_ramp_orbits=1.0,
            h_over_r=h_over_r,
            sigma_slope=0.0,
            visc_alpha=0.0,
            visc_nu0=visc_nu0,
            gr_visc_is=True,
            visc_zeta_fac=5.0,
            visc_stress_cap=0.1,
            visc_r_hor_cut=2.0,
            visc_w_hor_cut=0.8,
            beta_cool=beta_cool,
            const_mdot_feed=True,
            sink_2_enable=True,
            sink_2_radius=r_sink,
            sink_2_rate=gamma_s,
            sink_2_mode=0,
            sink_diag_enable=True,
            radprof_enable=True,
            radprof_nbin=160,
            radprof_rmin=2.05,
            radprof_rmax=80.0,
            radprof_stride=20,
            bh1_level=bh1_lev,
            bh2_level=bh2_lev,
            r_lev1=64.0,
            r_lev2=36.0,
            r_lev3=22.0,
            r_lev4=14.5,
            domain_half=domain_half,
            base_nx=base_nx,
            mb_nx=mb_nx,
            cfl=0.40,
            hst_dt=0.02 * t_phi,
            bin_dt=2.0 * t_phi,
            adm_dt=20.0 * t_phi,
            rst_dt=10.0 * t_phi,
            ncycle_check=32,
            max_nmb_per_rank=1024,
            ndiag=500,
        )
        inp_path = cdir / "input.athinput"
        inp_path.write_text(inp_text)

        manifest_cases.append({
            "gpu_id": gpu_id,
            "name": cname,
            "Q": q_val,
            "q": 1.0 / q_val,
            "p_orb": p_orb,
            "ecc": ecc,
            "r_peri": cst["r_peri"],
            "r_apo": cst["r_apo"],
            "a_semi": cst["a_semi"],
            "geo_E": cst["geo_E"],
            "geo_L": cst["geo_L"],
            "omega_phi": cst["omega_orb"],
            "t_phi": t_phi,
            "t_rad": t_rad,
            "dphi_rad": cst["dphi_rad"],
            "omega_prec": cst["omega_prec"],
            "norbits_phi": norbits,
            "norbits_rad": tlim / t_rad,
            "tlim": tlim,
            "soft_2": cst["soft_2"],
            "r_hill": r_hill,
            "mb_nx": mb_nx,
            "bh1_level": bh1_lev,
            "bh2_level": bh2_lev,
            "dx_bh1": dx_bh1,
            "dx_bh2": dx_bh2,
            "visc_mode": "sks2017_const_nu",
            "alpha_eff": alpha_eff,
            "visc_nu0": visc_nu0,
            "visc_zeta_fac": 5.0,
            "visc_stress_cap": 0.1,
            "mdot0_target": mdot0_target,
            "sink_2_enable": True,
            "sink_2_mode": 0,
            "sink_2_mode_label": "covariant_isentropic",
            "rs_over_rhill": rs_frac,
            "sink_2_radius": r_sink,
            "sink_2_rate": gamma_s,
            "dir": str(cdir),
            "athinput": str(inp_path),
        })

    try:
        git_commit = subprocess.check_output(
            ["git", "-C", str(WT_ROOT), "rev-parse", "--short", "HEAD"],
            text=True,
        ).strip()
    except Exception:
        git_commit = "unknown"

    manifest = {
        "wave": study_name,
        "executable": str(ECC_B200_EXE),
        "git_commit": git_commit,
        "p_orb": p_orb,
        "ecc": ecc,
        "norbits_phi": norbits,
        "mb_nx": mb_nx,
        "bh1_level": bh1_lev,
        "bh2_level": bh2_lev,
        "rs_over_rhill": rs_frac,
        "gamma_s": gamma_s,
        "const_mdot_feed": True,
        "h_over_r": h_over_r,
        "sigma_slope": 0.0,
        "beta_cool": beta_cool,
        "visc_scheme": "sks2017_trace_free_is",
        "cases": manifest_cases,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    def build_body(soft_wall: str, banner: str) -> list[str]:
        body = [
            "set -euo pipefail",
            f'echo "=== {banner} started on $(hostname -s) job=${{SLURM_JOB_ID:-none}} ==="',
            f'if [[ ! -x "{ECC_B200_EXE}" ]] || ! grep -qa "Eccentric Kerr geodesic: p=" "{ECC_B200_EXE}"; then',
            f'  echo "ERROR: {ECC_B200_EXE} is missing or lacks eccentric Kerr geodesic support" >&2',
            "  exit 1",
            "fi",
            "",
            "run_case_1gpu() {",
            '  local gid="$1"',
            '  local rdir="$2"',
            '  local inp="$3"',
            '  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi',
            "  local latest_rst",
            '  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)',
            '  if [[ -n "${latest_rst}" ]]; then',
            '    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{ECC_B200_EXE}" -r "${{latest_rst}}" -t "${{SOFT_WALL:-{soft_wall}}}"',
            "  else",
            '    echo "[GPU ${gid}] Starting ${rdir} fresh"',
            f'    SINGLE_GPU_ID="${{gid}}" "{MPIRUN_B200}" 1 "${{rdir}}" "{ECC_B200_EXE}" -i "${{inp}}" -t "${{SOFT_WALL:-{soft_wall}}}"',
            "  fi",
            '  if grep -q "Terminating on time limit" "${rdir}/stdout.log" 2>/dev/null && grep -q "Eccentric Kerr geodesic: p=" "${rdir}/stdout.log" 2>/dev/null; then',
            '    touch "${rdir}/.done"',
            '    echo "[GPU ${gid}] Completed ${rdir}"',
            "  fi",
            "}",
            "",
            "pids=()",
        ]
        for c in manifest_cases:
            body.append(f'run_case_1gpu {c["gpu_id"]} "{c["dir"]}" "{c["athinput"]}" & pids+=("$!")')
        body.extend([
            "fail=0",
            'for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done',
            'if [[ "${fail}" -ne 0 ]]; then echo "One or more eccentric runs exited non-zero" >&2; exit 1; fi',
            f'echo "=== {banner} segment finished cleanly ==="',
        ])
        return body

    runner4 = WT_ROOT / "emri_disk2d" / "agndisk_sks_ecc01_vacant4gpu.sh"
    runner4.write_text(
        "\n".join([
            "#!/usr/bin/env bash",
            "",
            *build_body(
                "11:00:00",
                f"{study_name} (4-GPU vacant lanes 0-3; p=10M e={ecc} M/16 {norbits:.0f} T_phi)",
            ),
        ]) + "\n"
    )
    runner4.chmod(0o755)

    sbatch_path = WT_ROOT / "emri_disk2d" / f"{study_name}.sbatch"
    log_pattern = out_dir / f"slurm_{study_name}_%j.log"
    sbatch_hdr = [
        "#!/usr/bin/env bash",
        "#SBATCH --job-name=emri_ecc01",
        "#SBATCH --partition=b200",
        "#SBATCH --reservation=ssci-haiyangw-nov2026",
        "#SBATCH --nodelist=gb211",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=4",
        "#SBATCH --cpus-per-task=8",
        "#SBATCH --mem=256G",
        "#SBATCH --gres=gpu:4",
        "#SBATCH --time=24:00:00",
        f"#SBATCH --output={log_pattern}",
        f"#SBATCH --error={log_pattern}",
        "",
    ]
    sbatch_path.write_text(
        "\n".join([
            *sbatch_hdr,
            *build_body(
                "23:30:00",
                f"{study_name} (4-GPU standalone; p=10M e={ecc} M/16 {norbits:.0f} T_phi)",
            ),
        ]) + "\n"
    )
    sbatch_path.chmod(0o755)
    return runner4, sbatch_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpu-checks", action="store_true")
    ap.add_argument("--scaling", action="store_true")
    ap.add_argument("--diag", action="store_true")
    ap.add_argument("--prod500", action="store_true")
    ap.add_argument("--prod1000", action="store_true")
    ap.add_argument("--pilot200", action="store_true")
    ap.add_argument("--pilot-orbits", type=float, default=200.0)
    ap.add_argument("--sep-sweep", action="store_true")
    ap.add_argument("--sep-orbits", type=float, default=300.0)
    ap.add_argument("--sink-study", action="store_true")
    ap.add_argument("--sink-orbits", type=float, default=150.0)
    ap.add_argument("--sink-hr1000", action="store_true")
    ap.add_argument("--hr-orbits", type=float, default=1000.0)
    ap.add_argument("--agndisk-lr200", action="store_true")
    ap.add_argument("--lr200-orbits", type=float, default=200.0)
    ap.add_argument("--agndisk-ecc01", action="store_true")
    ap.add_argument("--ecc01-orbits", type=float, default=200.0)
    ap.add_argument("--ecc-val", type=float, default=0.1)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--scale-orbits", type=float, default=1.0)
    ap.add_argument("--diag-orbits", type=float, default=20.0)
    ap.add_argument("--diag-mode", choices=["concurrent_1gpu", "sequential_8gpu"], default="concurrent_1gpu")
    args = ap.parse_args()

    if args.all or args.cpu_checks:
        write_cpu_checks()
    if args.all or args.scaling:
        p = write_scaling_suite(args.scale_orbits)
        print(f"Wrote scaling sbatch: {p}")
    if args.all or args.diag:
        p = write_diagnostic_suite(args.diag_orbits, mode=args.diag_mode)
        print(f"Wrote diagnostic sbatch: {p}")
    if args.all or args.prod500:
        p = write_prod_500orb(500.0)
        print(f"Wrote 500-orbit production sbatch: {p}")
    if args.prod1000:
        p1, p2 = write_prod_1000orb_waves(1000.0)
        print(f"Wrote 1000-orbit Wave 1 & Wave 2 sbatch: {p1} , {p2}")
    if args.pilot200:
        p = write_pilot_200orb(args.pilot_orbits)
        print(f"Wrote 4x2-GPU 200-orbit pilot sbatch: {p}")
    if args.sep_sweep:
        p = write_sep_sweep_m4(args.sep_orbits)
        print(f"Wrote 8x1-GPU M/4 separation sweep sbatch: {p}")
    if args.sink_study:
        r, s = write_sink_study(args.sink_orbits)
        print(f"Wrote 4-GPU sink study launcher: {r} and sbatch: {s}")
    if args.sink_hr1000:
        r4, r2, sb = write_sink_hr1000(args.hr_orbits)
        print(f"Wrote high-res 1000-orbit launchers: {r4} , {r2} , {sb}")
    if args.agndisk_lr200:
        sb = write_agndisk_sks_lr200(args.lr200_orbits)
        print(f"Wrote 8-GPU SKS-2017 low-res 200-orbit sbatch: {sb}")
    if args.agndisk_ecc01:
        r4, sb = write_agndisk_sks_ecc01_lr200(args.ecc01_orbits, ecc=args.ecc_val)
        print(f"Wrote 4-GPU eccentric (e={args.ecc_val}) runner: {r4} and sbatch: {sb}")


if __name__ == "__main__":
    main()
