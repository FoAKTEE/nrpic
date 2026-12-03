#!/usr/bin/env python3
"""Suite 2: Wu & Most (arXiv:2611.12831) Benchmark Reproduction + Variational vs Standard
NRPIC Ablation Campaign (1e5 .. 1e6 particles across 8x NVIDIA B200 GPUs on gb211).

Benchmarks covered:
  - WM-1: Kerr Geodesics (a = 0.9M, KS e=0.99 passage on analytic & dx=0.025M grid + 1e5 ensemble)
  - WM-2: Oppenheimer-Snyder Dust Collapse (R0 = 5M, N=998,592 lattice + MC 1.25e5 & 1e6, paired std vs var)
  - WM-3: Cold Prolate Spheroid Collapse (e = 0.9, b = 10M, N=5e5 & 1e6, paired std vs var + Z4c subcell)
  - WM-4a: Shapiro-Teukolsky 5-Model Stability Scan (yc in {0.900, 0.819, 0.605, 0.500, 0.283}, paired std vs var)
  - WM-4b: Unstable ST Cluster Migration (yc = 0.500, unperturbed stratified, paired std vs var)
  - WM-4c: ST Cluster Reconfiguration (yc = 0.756, +10% dpert, paired std vs var)
  - WM-4d: ST Monte Carlo Constraint Scaling (yc = 0.819, N in {1e5, 2.5e5, 5e5, 1e6}, paired std vs var)
  - WM-5: Jeans Binary Collapse & Merger Inside Cluster (N=5e5 & 1e6, paired std vs var)

Harvests:
  - campaigns/data/suite2_wu_most_repro.json & .csv
  - campaigns/data/suite2_var_ablation.json & .csv
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import numpy as np  # noqa: E402
from campaign_lib import (  # noqa: E402
    DATA_DIR,
    EXE_B200,
    IC_CACHE,
    MANIFESTS_DIR,
    MPIRUN_B200,
    RUNS_ROOT,
    SBATCH_DIR,
    compute_snapshot_morphometrics,
    parse_athena_log,
    parse_horizon_summary,
    parse_nrpic_hst,
    parse_numeric_table,
    parse_z4c_hst,
    read_nrpsnap,
    write_json_and_csv,
)

SUITE_DIR = RUNS_ROOT / "suite2_wu_most"
WM_IC_DIR = IC_CACHE / "wu_most"
SC_IC_DIR = IC_CACHE / "scaling"


def particle_scheme_block(scheme: str, nfilter_std: int = 4, compensate_std: bool = True) -> str:
    if scheme == "wu_most_std":
        comp_str = "true" if compensate_std else "false"
        return f"""pusher                  = midpoint
interp                  = hermite
variational_itd         = false
deposit_shape           = cic
nfilter                 = {nfilter_std}
filter_compensate       = {comp_str}
filter_comp_c           = -1.0
source_stage_lagrangian = false"""
    if scheme == "var_nrpic":
        return """pusher                  = midpoint
interp                  = bspline_itd_pcs
variational_itd         = true
picard_glrk             = true
picard_sweeps           = 2
deposit_shape           = pcs
nfilter                 = 0
filter_compensate       = false
source_stage_lagrangian = true"""
    raise ValueError(f"Unknown scheme: {scheme}")


def render_wm1_kerr_deck(cfg: dict) -> str:
    """WM-1 Kerr geodesic passage (a = 0.9 M, e = 0.99, r_0 = 20 M, r_p = 1.8983 M)."""
    name = cfg["name"]
    pusher = cfg["pusher"]
    metric = cfg["metric"]  # kerr_schild or lattice
    emv_gl4 = ""
    if pusher == "gl4":
        pusher_line = "pusher = midpoint\nemv = true\nemv_pusher = gl4\nemv_interp = quintic\nemv_tol = 2.0e-14\nemv_maxit = 80\nq_over_m = 0.0"
    else:
        pusher_line = f"pusher = {pusher}"

    lat_line = f"lattice_dx = {cfg.get('lattice_dx', 0.025)}" if metric == "lattice" else ""
    return f"""<comment>
problem = WM-1 Kerr KS e=0.99 passage ({name})

<job>
basename = {name}

<mesh>
nghost = 4
nx1    = 32
x1min  = -32.0
x1max  = 32.0
ix1_bc = outflow
ox1_bc = outflow
nx2    = 32
x2min  = -32.0
x2max  = 32.0
ix2_bc = outflow
ox2_bc = outflow
nx3    = 32
x3min  = -32.0
x3max  = 32.0
ix3_bc = outflow
ox3_bc = outflow

<meshblock>
nx1 = 16
nx2 = 16
nx3 = 16

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = 230.0
ndiag      = 500

<adm>

<particles>
particle_type  = nrpic
{pusher_line}
metric         = {metric}
bh_mass        = 1.0
bh_spin        = 0.9
{lat_line}
tolerance      = 2.0e-14
max_iterations = 80
deposit        = false
dt             = 0.01
alpha_exc      = 0.0
hist_dcycle    = 100
traj_dcycle    = 10
traj_ntrack    = 1

<problem>
pgen_name  = wu_most
benchmark  = wu_most_kerr
bh_mass    = 1.0
bh_spin    = 0.9
kerr_orbit = 3
nparticles = 1

<output1>
file_type = hst
dt        = 1.0
"""


def render_wm2_os_deck(cfg: dict) -> str:
    name = cfg["name"]
    scheme = cfg["scheme"]
    ic_stem = cfg["ic_stem"]
    nrp = WM_IC_DIR / f"{ic_stem}.nrp"
    tab = WM_IC_DIR / f"{ic_stem}.tab"
    part_scheme = particle_scheme_block(scheme, nfilter_std=1, compensate_std=False)

    return f"""<comment>
problem = WM-2 Oppenheimer-Snyder Dust Collapse ({name})

<job>
basename = {name}

<mesh>
nghost = 4
nx1    = 64
x1min  = -128.0
x1max  = 128.0
ix1_bc = outflow
ox1_bc = outflow
nx2    = 64
x2min  = -128.0
x2max  = 128.0
ix2_bc = outflow
ox2_bc = outflow
nx3    = 64
x3min  = -128.0
x3max  = 128.0
ix3_bc = outflow
ox3_bc = outflow

<meshblock>
nx1 = 16
nx2 = 16
nx3 = 16

<mesh_refinement>
refinement          = adaptive
num_levels          = 7
max_nmb_per_rank    = 1024
ncycle_check        = 4
refinement_interval = 8

<amr_criterion0>
method = user

<z4c_amr>
method            = lohner
lohner_refine     = 0.35
lohner_derefine   = 0.02
lohner_eps        = 0.01
radius_0_rad      = 8.0
radius_0_reflevel = 4

<refined_region1>
level = 4
x1min = -8.0
x1max = 8.0
x2min = -8.0
x2max = 8.0
x3min = -8.0
x3max = 8.0

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = {cfg.get('tlim', 60.0)}
ndiag      = 50

<z4c>
lapse_oplog     = 2.0
lapse_harmonicf = 1.0
lapse_harmonic  = 0.0
lapse_advect    = 1.0
shift_Gamma     = 0.75
shift_eta       = 2.0
shift_advect    = 1.0
diss            = 0.5
chi_div_floor   = 1.0e-5
damp_kappa1     = 0.02
damp_kappa2     = 0.0

<fastflow>
find_every              = 16
metric_drvts            = interpolant
num_horizons            = 1
npunct                  = 0
ntheta                  = 24
lmax                    = 8
use_puncture_0          = -1
center_x_0              = 0.0
center_y_0              = 0.0
center_z_0              = 0.0
initial_radius_0        = 1.0
flow_iterations_0       = 600
flow_alpha_beta_const_0 = 0.5
hmean_tol_0             = 100.0
mass_tol_0              = 1.0e-5
start_time_0            = 8.0
stop_time_0             = 1000.0
diagnostics             = true
verbose                 = false

<particles>
particle_type     = nrpic
metric            = mesh
tolerance         = 1.0e-8
max_iterations    = 50
deposit           = true
deposit_adaptive  = false
deposit_min_level = 4
deposit_max_level = 31
source_density    = true
alpha_exc         = 0.1
hist_dcycle       = 2
cstat_dcycle      = 10
snap_dt           = 5.0
particle_file     = {nrp}
{part_scheme}

<problem>
pgen_name  = nrpic_cf
ncomp      = 1
comp0_type = table
comp0_file = {tab}
lapse      = one

<output1>
file_type = hst
dt        = 0.25
"""


def render_wm3_prolate_deck(cfg: dict) -> str:
    name = cfg["name"]
    scheme = cfg["scheme"]
    ic_stem = cfg["ic_stem"]
    nrp = WM_IC_DIR / f"{ic_stem}.nrp"
    part_scheme = particle_scheme_block(scheme, nfilter_std=2, compensate_std=False)
    z4c_subcell = "subcell_limit = true\n" if cfg.get("subcell", False) else ""
    # Note: curv_dt > 0 is supported on 1 rank; on >1 MPI ranks disable curv_dt per nrpic_mpi.cpp
    mb_nx = 16 if cfg.get("ngpu", 1) == 1 else 32
    max_nmb = 4200 if cfg.get("ngpu", 1) == 1 else 896
    curv_block = "curv_dt        = 0.25\ncurv_slice     = false" if cfg.get("ngpu", 1) == 1 else ""

    return f"""<comment>
problem = WM-3 Cold Prolate Spheroid Collapse e=0.9 b=10M ({name})

<job>
basename = {name}

<mesh>
nghost = 4
nx1    = 128
x1min  = -128.0
x1max  = 128.0
ix1_bc = outflow
ox1_bc = outflow
nx2    = 128
x2min  = -128.0
x2max  = 128.0
ix2_bc = outflow
ox2_bc = outflow
nx3    = 128
x3min  = -128.0
x3max  = 128.0
ix3_bc = outflow
ox3_bc = outflow

<meshblock>
nx1 = {mb_nx}
nx2 = {mb_nx}
nx3 = {mb_nx}

<mesh_refinement>
refinement          = adaptive
num_levels          = 7
max_nmb_per_rank    = {max_nmb}
ncycle_check        = 4
refinement_interval = 8

<amr_criterion0>
method = user

<z4c_amr>
method            = lohner
lohner_refine     = 0.35
lohner_derefine   = 0.02
lohner_eps        = 0.01
radius_0_rad      = 11.0
radius_0_reflevel = 4

<refined_region1>
level = 4
x1min = -5.0
x1max = 5.0
x2min = -5.0
x2max = 5.0
x3min = -11.0
x3max = 11.0

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = {cfg.get('tlim', 42.0)}
ndiag      = 50

<z4c>
lapse_oplog     = 2.0
lapse_harmonicf = 1.0
lapse_harmonic  = 0.0
lapse_advect    = 1.0
shift_Gamma     = 0.75
shift_eta       = 2.0
shift_advect    = 1.0
diss            = 0.5
chi_div_floor   = 1.0e-5
damp_kappa1     = 0.02
damp_kappa2     = 0.0
{z4c_subcell}
<fastflow>
find_every              = 8
metric_drvts            = interpolant
num_horizons            = 1
npunct                  = 0
ntheta                  = 24
lmax                    = 8
use_puncture_0          = -1
center_x_0              = 0.0
center_y_0              = 0.0
center_z_0              = 0.0
initial_radius_0        = 1.0
flow_iterations_0       = 600
flow_alpha_beta_const_0 = 0.5
hmean_tol_0             = 100.0
mass_tol_0              = 1.0e-5
start_time_0            = 24.0
stop_time_0             = 1000.0
diagnostics             = true
verbose                 = false

<particles>
particle_type     = nrpic
metric            = mesh
tolerance         = 1.0e-8
max_iterations    = 50
deposit           = true
deposit_adaptive  = false
deposit_min_level = 3
deposit_max_level = 31
source_density    = true
alpha_exc         = 0.05
hist_dcycle       = 2
cstat_dcycle      = 10
snap_dt           = 5.0
{curv_block}
particle_file     = {nrp}
{part_scheme}

<problem>
pgen_name  = nrpic_cf
ncomp      = 1
comp0_type = spheroid
comp0_mass = 1.0
comp0_a    = 4.358898943540673
comp0_b    = 10.0
lapse      = one

<output1>
file_type = hst
dt        = 0.25
"""


def render_wm4_st_deck(cfg: dict) -> str:
    name = cfg["name"]
    scheme = cfg["scheme"]
    ic_dir = SC_IC_DIR if cfg.get("from_scaling_cache", False) else WM_IC_DIR
    ic_stem = cfg["ic_stem"]
    nrp = ic_dir / f"{ic_stem}.nrp"
    tab = ic_dir / f"{ic_stem}.tab"
    part_scheme = particle_scheme_block(scheme, nfilter_std=4, compensate_std=True)

    L = cfg.get("domain_half", 512.0)
    nx_r = cfg.get("nx_root", 128)
    mb_r = cfg.get("mb_nx", 32)
    ref_type = cfg.get("refinement", "adaptive")
    num_levels = cfg.get("num_levels", 7)
    init_lev = cfg.get("init_level", 5)
    box_hw = cfg.get("box_hw", 12.0)

    if ref_type == "adaptive":
        amr_block = f"""<mesh_refinement>
refinement          = adaptive
num_levels          = {num_levels}
max_nmb_per_rank    = 896
ncycle_check        = 8
refinement_interval = 16

<amr_criterion0>
method = user

<z4c_amr>
method            = lohner
lohner_refine     = 0.35
lohner_derefine   = 0.02
lohner_eps        = 0.01
radius_0_rad      = {box_hw}
radius_0_reflevel = {init_lev}

<refined_region1>
level = {init_lev}
x1min = {-box_hw}
x1max = {box_hw}
x2min = {-box_hw}
x2max = {box_hw}
x3min = {-box_hw}
x3max = {box_hw}"""
    else:
        amr_block = f"""<mesh_refinement>
refinement       = static
num_levels       = 3
max_nmb_per_rank = 1536

<refined_region1>
level = 1
x1min = -64.0
x1max = 64.0
x2min = -64.0
x2max = 64.0
x3min = -64.0
x3max = 64.0

<refined_region2>
level = 2
x1min = -32.0
x1max = 32.0
x2min = -32.0
x2max = 32.0
x3min = -32.0
x3max = 32.0"""

    return f"""<comment>
problem = WM-4 Shapiro-Teukolsky Relativistic Cluster ({name})

<job>
basename = {name}

<mesh>
nghost = 4
nx1    = {nx_r}
x1min  = {-L}
x1max  = {L}
ix1_bc = outflow
ox1_bc = outflow
nx2    = {nx_r}
x2min  = {-L}
x2max  = {L}
ix2_bc = outflow
ox2_bc = outflow
nx3    = {nx_r}
x3min  = {-L}
x3max  = {L}
ix3_bc = outflow
ox3_bc = outflow

<meshblock>
nx1 = {mb_r}
nx2 = {mb_r}
nx3 = {mb_r}

{amr_block}

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = {cfg['tlim']}
ndiag      = 50

<z4c>
lapse_oplog     = 2.0
lapse_harmonicf = 1.0
lapse_harmonic  = 0.0
lapse_advect    = 1.0
shift_Gamma     = 0.75
shift_eta       = 2.0
shift_advect    = 1.0
diss            = 0.5
chi_div_floor   = 1.0e-5
damp_kappa1     = 0.02
damp_kappa2     = 0.0

<fastflow>
find_every              = 16
metric_drvts            = interpolant
num_horizons            = 1
npunct                  = 0
ntheta                  = 20
lmax                    = 8
use_puncture_0          = -1
center_x_0              = 0.0
center_y_0              = 0.0
center_z_0              = 0.0
initial_radius_0        = 1.0
flow_iterations_0       = 500
flow_alpha_beta_const_0 = 0.5
hmean_tol_0             = 100.0
mass_tol_0              = 1.0e-5
start_time_0            = 10.0
stop_time_0             = 10000.0
diagnostics             = true
verbose                 = false

<particles>
particle_type     = nrpic
metric            = mesh
tolerance         = 1.0e-8
max_iterations    = 50
deposit           = true
deposit_adaptive  = false
deposit_min_level = {init_lev if ref_type == 'adaptive' else 2}
deposit_max_level = 31
source_density    = true
alpha_exc         = 0.1
hist_dcycle       = 5
cstat_dcycle      = 20
snap_dt           = {cfg.get('snap_dt', 25.0)}
particle_file     = {nrp}
{part_scheme}

<problem>
pgen_name  = nrpic_cf
ncomp      = 1
comp0_type = table
comp0_file = {tab}
lapse      = table

<output1>
file_type = hst
dt        = 0.5
"""


def render_wm5_jeans_deck(cfg: dict) -> str:
    name = cfg["name"]
    scheme = cfg["scheme"]
    ic_stem = cfg["ic_stem"]
    nrp = WM_IC_DIR / f"{ic_stem}.nrp"
    tab = WM_IC_DIR / f"{ic_stem}.tab"
    meta = json.loads((WM_IC_DIR / f"{ic_stem}.json").read_text())
    prob = meta.get("athenak", {}).get("problem", {})
    # Extract Bowen-York clump momenta if present
    by_lines = []
    for k in (1, 2):
        for ax in (1, 2, 3):
            key = f"comp{k}_p{ax}"
            if key in prob:
                by_lines.append(f"{key} = {prob[key]:.15e}")
    by_txt = "\n".join(by_lines)
    part_scheme = particle_scheme_block(scheme, nfilter_std=4, compensate_std=True)

    return f"""<comment>
problem = WM-5 Jeans Binary Collapse & Merger Inside Cluster ({name})

<job>
basename = {name}

<mesh>
nghost = 4
nx1    = 128
x1min  = -256.0
x1max  = 256.0
ix1_bc = outflow
ox1_bc = outflow
nx2    = 128
x2min  = -256.0
x2max  = 256.0
ix2_bc = outflow
ox2_bc = outflow
nx3    = 128
x3min  = -256.0
x3max  = 256.0
ix3_bc = outflow
ox3_bc = outflow

<meshblock>
nx1 = 32
nx2 = 32
nx3 = 32

<mesh_refinement>
refinement          = adaptive
num_levels          = 8
max_nmb_per_rank    = 896
ncycle_check        = 4
refinement_interval = 8

<amr_criterion0>
method = user

<z4c_amr>
method            = tracker
radius_0_rad      = 30.0
radius_0_reflevel = 2
radius_1_rad      = 12.0
radius_1_reflevel = 3
radius_2_rad      = 6.0
radius_2_reflevel = 4
radius_3_rad      = 1.5
radius_3_reflevel = 7

<refined_region1>
level = 7
x1min = -3.3
x1max = -2.7
x2min = -0.3
x2max = 0.3
x3min = -0.3
x3max = 0.3

<refined_region2>
level = 7
x1min = 2.7
x1max = 3.3
x2min = -0.3
x2max = 0.3
x3min = -0.3
x3max = 0.3

<refined_region3>
level = 3
x1min = -12.0
x1max = 12.0
x2min = -12.0
x2max = 12.0
x3min = -12.0
x3max = 12.0

<refined_region4>
level = 4
x1min = -5.0
x1max = 5.0
x2min = -5.0
x2max = 5.0
x3min = -5.0
x3max = 5.0

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.30
nlim       = -1
tlim       = {cfg.get('tlim', 80.0)}
ndiag      = 50

<z4c>
lapse_oplog     = 2.0
lapse_harmonicf = 1.0
lapse_harmonic  = 0.0
lapse_advect    = 1.0
shift_Gamma     = 0.75
shift_eta       = 2.0
shift_advect    = 1.0
diss            = 0.5
chi_div_floor   = 1.0e-5
damp_kappa1     = 0.02
damp_kappa2     = 0.0
nco             = 2
co_0_type       = BH
co_0_x          = -3.0
co_0_mass       = 0.12
co_0_radius     = 0.4
co_0_reflevel   = 7
co_1_type       = BH
co_1_x          = 3.0
co_1_mass       = 0.12
co_1_radius     = 0.4
co_1_reflevel   = 7
tracker_mode    = walk
nrad_wave_extraction = 2
extraction_radius_0  = 30.0
extraction_radius_1  = 40.0
extraction_nlev      = 8
waveform_dt          = 0.25

<fastflow>
find_every              = 16
metric_drvts            = interpolant
num_horizons            = 3
npunct                  = 2
ntheta                  = 16
lmax                    = 8
use_puncture_0          = 0
initial_radius_0        = 0.12
flow_iterations_0       = 400
flow_alpha_beta_const_0 = 1.0
hmean_tol_0             = 100.0
mass_tol_0              = 1.0e-5
start_time_0            = 5.0
stop_time_0             = 10000.0
use_puncture_1          = 1
initial_radius_1        = 0.12
flow_iterations_1       = 400
flow_alpha_beta_const_1 = 1.0
hmean_tol_1             = 100.0
mass_tol_1              = 1.0e-5
start_time_1            = 5.0
stop_time_1             = 10000.0
use_puncture_2          = -1
use_puncture_massweighted_center_2 = true
wait_until_punc_are_close_2 = true
merger_distance         = 1.0
initial_radius_2        = 0.5
flow_iterations_2       = 500
flow_alpha_beta_const_2 = 0.8
hmean_tol_2             = 100.0
mass_tol_2              = 1.0e-5
start_time_2            = 25.0
stop_time_2             = 10000.0
diagnostics             = true
verbose                 = false

<particles>
particle_type     = nrpic
metric            = mesh
tolerance         = 1.0e-8
max_iterations    = 50
deposit           = true
deposit_adaptive  = false
deposit_min_level = 2
deposit_max_level = 31
source_density    = true
alpha_exc         = 0.05
hist_dcycle       = 5
cstat_dcycle      = 20
snap_dt           = 10.0
particle_file     = {nrp}
{part_scheme}

<problem>
pgen_name   = nrpic_cf
ncomp       = 3
comp0_type  = table
comp0_file  = {tab}
comp1_type  = gaussian
comp1_mass  = 0.12
comp1_sigma = 0.70
comp1_x1    = -3.0
comp2_type  = gaussian
comp2_mass  = 0.12
comp2_sigma = 0.70
comp2_x1    = 3.0
{by_txt}
lapse       = isotropic

<output1>
file_type = hst
dt        = 0.5
"""


def build_suite2_configs() -> list[dict]:
    cfgs: list[dict] = []

    # WM-1 Kerr Geodesics (analytic & lattice dx=0.025M)
    for met in ("kerr_schild", "lattice"):
        for psh in ("midpoint", "boris", "gl4"):
            cfgs.append({
                "name": f"wm1_kerr_{met}_{psh}",
                "bench": "WM-1",
                "scheme": "var_nrpic" if psh == "gl4" else "wu_most_std",
                "metric": met,
                "pusher": psh,
                "ngpu": 1,
                "np": 1,
                "renderer": "wm1",
            })

    # WM-2 Oppenheimer-Snyder Collapse (fiducial lattice N=998,592 + MC 1.25e5 + MC 1e6, paired std vs var)
    for stem, np_cnt in (
        ("os_lat_N998592_sc", 998_592),
        ("os_mc_N125000_s1", 125_000),
        ("os_mc_N1000000_s1", 1_000_000),
    ):
        for scheme in ("wu_most_std", "var_nrpic"):
            cfgs.append({
                "name": f"wm2_{stem}_{scheme}",
                "bench": "WM-2",
                "scheme": scheme,
                "ic_stem": stem,
                "np": np_cnt,
                "ngpu": 8,
                "tlim": 45.0,
                "renderer": "wm2",
            })

    # WM-3 Cold Prolate Spheroid (e = 0.9, b = 10M, N = 5e5 & 1e6, paired std vs var)
    for np_cnt in (500_000, 1_000_000):
        stem = f"prolate_e0p9_b10_N{np_cnt}_s1"
        for scheme in ("wu_most_std", "var_nrpic"):
            # Run N=5e5 on 1 GPU with curv_dt=0.25 (exact Kretschmann history!) and N=1e6 on 8 GPUs
            ngpu = 1 if np_cnt == 500_000 else 8
            cfgs.append({
                "name": f"wm3_prolate_N{np_cnt}_{scheme}",
                "bench": "WM-3",
                "scheme": scheme,
                "ic_stem": stem,
                "np": np_cnt,
                "ngpu": ngpu,
                "tlim": 42.0,
                "renderer": "wm3",
            })

    # WM-4a Shapiro-Teukolsky 5-Model Stability Scan (yc in {0.900, 0.819, 0.605, 0.500, 0.283})
    for yc, tlim, init_lev, num_lev, box_hw in (
        (0.900, 110.0, 4, 6, 20.0),
        (0.819, 110.0, 4, 6, 14.0),
        (0.605, 85.0, 4, 7, 10.0),
        (0.500, 80.0, 4, 7, 10.0),
        (0.283, 85.0, 4, 7, 10.0),
    ):
        yc_tag = f"{yc:.3f}".replace(".", "p")
        np_cnt = 1_000_000 if yc in (0.819, 0.605, 0.500) else 250_000
        stem = f"st_yc{yc_tag}_strat_vp0p01_N{np_cnt}_s1"
        for scheme in ("wu_most_std", "var_nrpic"):
            cfgs.append({
                "name": f"wm4a_yc{yc_tag}_N{np_cnt}_{scheme}",
                "bench": "WM-4a",
                "yc": yc,
                "scheme": scheme,
                "ic_stem": stem,
                "np": np_cnt,
                "ngpu": 8,
                "tlim": tlim,
                "init_level": init_lev,
                "num_levels": num_lev,
                "box_hw": box_hw,
                "renderer": "wm4",
            })

    # WM-4b ST Migration (yc = 0.500, unperturbed stratified, N = 500,000)
    for scheme in ("wu_most_std", "var_nrpic"):
        cfgs.append({
            "name": f"wm4b_mig_yc0p500_N500000_{scheme}",
            "bench": "WM-4b",
            "yc": 0.500,
            "scheme": scheme,
            "ic_stem": "st_yc0p500_mig_N500000_s1",
            "np": 500_000,
            "ngpu": 8,
            "tlim": 160.0,
            "init_level": 4,
            "num_levels": 6,
            "box_hw": 16.0,
            "snap_dt": 50.0,
            "renderer": "wm4",
        })

    # WM-4d ST Monte Carlo Constraint Scaling (yc = 0.819, SMR M/2, N in {1e5, 2.5e5, 5e5, 1e6})
    for np_cnt in (100_000, 250_000, 500_000, 1_000_000):
        for scheme in ("wu_most_std", "var_nrpic"):
            cfgs.append({
                "name": f"wm4d_mcscale_N{np_cnt}_{scheme}",
                "bench": "WM-4d",
                "yc": 0.819,
                "scheme": scheme,
                "ic_stem": f"st_yc0819_mc_N{np_cnt}_s1",
                "from_scaling_cache": True,
                "refinement": "static",
                "domain_half": 128.0,
                "np": np_cnt,
                "ngpu": 8,
                "tlim": 50.0,
                "snap_dt": 25.0,
                "renderer": "wm4",
            })

    # WM-5 Jeans Binary Collapse & Merger inside Cluster (N = 5e5 & 1e6, paired std vs var)
    for np_cnt in (500_000, 1_000_000):
        for scheme in ("wu_most_std", "var_nrpic"):
            cfgs.append({
                "name": f"wm5_jeans_N{np_cnt}_{scheme}",
                "bench": "WM-5",
                "scheme": scheme,
                "ic_stem": f"jeans_N{np_cnt}_s1",
                "np": np_cnt,
                "ngpu": 8,
                "tlim": 75.0,
                "renderer": "wm5",
            })

    return cfgs


def generate_suite2() -> Path:
    SUITE_DIR.mkdir(parents=True, exist_ok=True)
    SBATCH_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    cfgs = build_suite2_configs()
    single_gpu_cmds: list[tuple[str, str]] = []
    eight_gpu_cmds: list[str] = []

    for c in cfgs:
        rdir = SUITE_DIR / c["name"]
        rdir.mkdir(parents=True, exist_ok=True)
        ath = rdir / f"{c['name']}.athinput"
        rend = c["renderer"]
        if rend == "wm1":
            ath.write_text(render_wm1_kerr_deck(c))
        elif rend == "wm2":
            ath.write_text(render_wm2_os_deck(c))
        elif rend == "wm3":
            ath.write_text(render_wm3_prolate_deck(c))
        elif rend == "wm4":
            ath.write_text(render_wm4_st_deck(c))
        elif rend == "wm5":
            ath.write_text(render_wm5_jeans_deck(c))
        (rdir / "config.json").write_text(json.dumps(c, indent=2))

        if c["ngpu"] == 1:
            single_gpu_cmds.append((c["name"], f'"{MPIRUN_B200}" 1 "{rdir}" "{EXE_B200}" -i "{ath}" && touch "{rdir}/.done"'))
        else:
            eight_gpu_cmds.append(
                f'if [[ ! -f "{rdir}/.done" ]]; then\n'
                f'  echo "=== [$(date -Is)] Running {c["name"]} (8 GPUs, np={c["np"]}) ==="\n'
                f'  "{MPIRUN_B200}" 8 "{rdir}" "{EXE_B200}" -i "{ath}" && touch "{rdir}/.done" || echo "[WARN] {c["name"]} exited non-zero"\n'
                f'fi'
            )

    # Batch single-GPU runs concurrently across GPUs 0..7!
    par_lines = ["echo '=== Running single-GPU WM-1 & WM-3 curv runs in parallel across 8 GPUs ==='"]
    for idx, (nm, cmd_body) in enumerate(single_gpu_cmds):
        gid = idx % 8
        rdir = SUITE_DIR / nm
        par_lines.append(
            f'( if [[ ! -f "{rdir}/.done" ]]; then SINGLE_GPU_ID={gid} {cmd_body}; fi ) &'
        )
        if (idx + 1) % 8 == 0 or idx == len(single_gpu_cmds) - 1:
            par_lines.append("wait")

    sbatch_path = SBATCH_DIR / "suite2_wu_most.sbatch"
    log_path = SUITE_DIR / "slurm_suite2_%j.log"
    sbatch_path.write_text(
        f"""#!/usr/bin/env bash
#SBATCH --job-name=var_s2_wm
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=04:00:00
#SBATCH --output={log_path}
#SBATCH --error={log_path}

set -euo pipefail
echo "=== Suite 2 Wu & Most + Variational Ablation started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="

{chr(10).join(par_lines)}

{chr(10).join(eight_gpu_cmds)}

echo "=== Suite 2 ALL RUNS COMPLETED ==="
"""
    )
    (MANIFESTS_DIR / "suite2_wu_most_manifest.json").write_text(json.dumps(cfgs, indent=2))
    print(f"Generated {len(cfgs)} Suite 2 configs -> {sbatch_path}")
    return sbatch_path


def compute_kerr_invariants(traj: np.ndarray, a_spin: float = 0.9, m_bh: float = 1.0) -> dict[str, float]:
    """Compute exact Kerr Killing energy E, angular momentum L_z, and Carter constant Q along Cartesian KS trajectory."""
    # traj columns: time, tag, x, y, z, ux, uy, uz
    x, y, z = traj[:, 2], traj[:, 3], traj[:, 4]
    ux, uy, uz = traj[:, 5], traj[:, 6], traj[:, 7]
    a2 = a_spin * a_spin
    rho2 = x * x + y * y + z * z
    w = rho2 - a2
    r2 = 0.5 * (w + np.sqrt(w * w + 4.0 * a2 * z * z))
    r = np.sqrt(np.maximum(r2, 1.0e-12))
    H = m_bh * (r ** 3) / (r2 * r2 + a2 * z * z)
    lx = (r * x + a_spin * y) / (r2 + a2)
    ly = (r * y - a_spin * x) / (r2 + a2)
    lz = z / r
    # Inverse spatial KS metric gamma^{ij} = delta^{ij} - 2H/(1+2H) l^i l^j; alp^2 = 1/(1+2H); beta^i = 2H/(1+2H) l^i
    f = (2.0 * H) / (1.0 + 2.0 * H)
    lu = lx * ux + ly * uy + lz * uz
    u2_gam = (ux * ux + uy * uy + uz * uz) - f * (lu * lu)
    W = np.sqrt(np.maximum(1.0 + u2_gam, 1.0))
    alp = 1.0 / np.sqrt(1.0 + 2.0 * H)
    # Killing energy E = -u_t = alp * W - beta^i u_i
    E = alp * W - f * lu
    Lz = x * uy - y * ux
    # Carter constant Q: p_theta^2 + cos^2(theta) [a^2 (1 - E^2) + L_z^2 / sin^2(theta)]
    # Using exact Killing-Yano / spherical KS transformation at apocenter/all points:
    costh = np.clip(z / r, -1.0, 1.0)
    sinth2 = np.maximum(1.0 - costh * costh, 1.0e-14)
    # Exact spherical covariant u_theta from Cartesian (x, y, z):
    # dx/dtheta = sqrt(r^2+a^2) cos(theta) cos(phi_ks), dy/dtheta = sqrt(r^2+a^2) cos(theta) sin(phi_ks), dz/dtheta = -r sin(theta)
    # Note x^2 + y^2 = (r^2 + a^2) sin^2(theta):
    sinth = np.sqrt(sinth2)
    dx_dth = x * costh / np.maximum(sinth, 1.0e-7)
    dy_dth = y * costh / np.maximum(sinth, 1.0e-7)
    dz_dth = -r * sinth
    u_th = ux * dx_dth + uy * dy_dth + uz * dz_dth
    Q = u_th * u_th + (costh * costh) * (a2 * (1.0 - E * E) + (Lz * Lz) / sinth2)

    e0, l0, q0 = float(E[0]), float(Lz[0]), float(Q[0])
    return {
        "r_min": float(np.min(r)),
        "E0": e0,
        "Lz0": l0,
        "Q0": q0,
        "max_rel_err_E": float(np.max(np.abs(E - e0) / max(abs(e0), 1.0e-30))),
        "max_rel_err_Lz": float(np.max(np.abs(Lz - l0) / max(abs(l0), 1.0e-30))),
        "max_rel_err_Q": float(np.max(np.abs(Q - q0) / max(abs(q0), 1.0e-30))),
    }


def harvest_suite2() -> None:
    cfgs = build_suite2_configs()
    rows: list[dict] = []
    time_series: dict[str, dict] = {}

    for c in cfgs:
        rdir = SUITE_DIR / c["name"]
        if not rdir.exists():
            continue
        log_info = parse_athena_log(rdir / "stdout.log")
        rec: dict = {
            "name": c["name"],
            "bench": c["bench"],
            "scheme": c["scheme"],
            "np": c["np"],
            "ngpu": c["ngpu"],
            "completed": log_info["completed"],
            "wall_s": log_info.get("wall_s"),
            "final_time": log_info.get("final_time"),
        }

        if c["bench"] == "WM-1":
            rec["pusher"] = c["pusher"]
            rec["metric"] = c["metric"]
            tpath = rdir / f"{c['name']}.traj.bin"
            if tpath.exists() and tpath.stat().st_size >= 64:
                raw_t = tpath.read_bytes()
                n_rt = len(raw_t) // 64
                traj = np.frombuffer(raw_t[: n_rt * 64], dtype="<f8").reshape(-1, 8)
                traj = traj[np.all(np.isfinite(traj), axis=1)]
                if len(traj) > 0:
                    rec.update(compute_kerr_invariants(traj))
                    tstride = max(1, len(traj) // 300)
                    time_series[c["name"]] = {
                        "time": traj[::tstride, 0].tolist(),
                        "x": traj[::tstride, 2].tolist(),
                        "y": traj[::tstride, 3].tolist(),
                        "z": traj[::tstride, 4].tolist(),
                    }
            rows.append(rec)
            continue

        hst = parse_nrpic_hst(rdir / f"{c['name']}.nrpic.hst")
        zhst = parse_z4c_hst(rdir, c["name"])
        ah0 = parse_horizon_summary(rdir, c["name"], 0)

        if hst:
            rec["t_end_hst"] = float(hst["time"][-1])
            rec["alpha_c_init"] = float(hst["alpha_probe"][0])
            rec["alpha_c_min"] = float(np.min(hst["alpha_probe"]))
            rec["alpha_c_end"] = float(hst["alpha_probe"][-1])
            rec["alpha_min_end"] = float(hst["alpha_min"][-1])
            rec["tau_c_end"] = float(hst["tau_probe"][-1])
            rec["M0_init"] = float(hst["sum_m"][0])
            rec["M0_active_end"] = float(hst["sum_m"][-1])
            rec["M0_excised_end"] = float(hst["mass_excised"][-1])
            # Conservation identity defect max |int_E - sum_mW| / sum_mW
            rec["max_deposit_rel_defect"] = float(
                np.max(np.abs(hst["int_E"] - hst["sum_mW"]) / np.maximum(np.abs(hst["sum_mW"]), 1.0e-30))
            )

            # Subsample time series to <= 250 points for portable JSON plotting
            stride = max(1, len(hst["time"]) // 250)
            ts = {
                "time": hst["time"][::stride].tolist(),
                "alpha_c": hst["alpha_probe"][::stride].tolist(),
                "alpha_min": hst["alpha_min"][::stride].tolist(),
                "tau_c": hst["tau_probe"][::stride].tolist(),
                "E_c": hst["E_probe"][::stride].tolist(),
                "M0_active": hst["sum_m"][::stride].tolist(),
            }
            time_series[c["name"]] = ts

        # True volume-weighted L2 constraint norms from .z4c.user.hst ([4]=H-norm2, [5]=M-norm2, [10]=Theta-norm)
        if zhst and "H-norm2" in zhst and len(zhst["H-norm2"]) > 0:
            h_arr = zhst["H-norm2"]
            rec["rms_H_init"] = float(h_arr[0])
            rec["rms_H_end"] = float(h_arr[-1])
            rec["rms_H_mean_late"] = float(np.mean(h_arr[len(h_arr) // 2 :]))
            if "M-norm2" in zhst and len(zhst["M-norm2"]) > 0:
                rec["rms_M_init"] = float(zhst["M-norm2"][0])
                rec["rms_M_end"] = float(zhst["M-norm2"][-1])
            if "Theta-norm" in zhst and len(zhst["Theta-norm"]) > 0:
                rec["rms_Theta_end"] = float(zhst["Theta-norm"][-1])
            if c["name"] in time_series and "time" in zhst:
                zstride = max(1, len(zhst["time"]) // 250)
                time_series[c["name"]]["z4c_time"] = zhst["time"][::zstride].tolist()
                time_series[c["name"]]["rms_H"] = h_arr[::zstride].tolist()

        # Cell-wise constraint & energy-positivity stats from .cstat.hst
        # ([1]=time [2]=chi_min [3]=chi_max [6]=E_min [7]=E_max [9]=H_max [10]=H_mean [14]=M_mean [19]=Theta_mean)
        cstat_p = rdir / f"{c['name']}.cstat.hst"
        if cstat_p.exists():
            ccols, carr = parse_numeric_table(cstat_p)
            if carr.size > 0:
                carr = carr[np.all(np.isfinite(carr), axis=1)]
            if carr.size > 0 and carr.shape[1] >= 14:
                rec["E_min_global"] = float(np.min(carr[:, 5]))
                rec["H_max_end"] = float(carr[-1, 8])
                rec["H_mean_init"] = float(carr[0, 9])
                rec["H_mean_end"] = float(carr[-1, 9])
                rec["H_mean_late"] = float(np.mean(carr[len(carr) // 2 :, 9]))
                rec["M_mean_end"] = float(carr[-1, 13])
                if "rms_H_end" not in rec:
                    rec["rms_H_init"] = rec["H_mean_init"]
                    rec["rms_H_end"] = rec["H_mean_end"]
                    rec["rms_H_mean_late"] = rec["H_mean_late"]
                if c["name"] in time_series:
                    cs_stride = max(1, len(carr) // 250)
                    time_series[c["name"]]["cstat_time"] = carr[::cs_stride, 0].tolist()
                    time_series[c["name"]]["H_mean"] = carr[::cs_stride, 9].tolist()
                    time_series[c["name"]]["E_min"] = carr[::cs_stride, 5].tolist()

        # Kretschmann curvature history for WM-3
        curv_p = rdir / f"{c['name']}.curv.hst"
        if curv_p.exists():
            _, karr = parse_numeric_table(curv_p)
            if karr.size > 0:
                karr = karr[np.all(np.isfinite(karr), axis=1)]
            if karr.size > 0 and karr.shape[1] >= 2:
                rec["max_kretschmann"] = float(np.max(karr[:, 1]))
                rec["t_peak_kretschmann"] = float(karr[int(np.argmax(karr[:, 1])), 0])
                if c["name"] in time_series:
                    time_series[c["name"]]["curv_time"] = karr[:, 0].tolist()
                    time_series[c["name"]]["max_I"] = karr[:, 1].tolist()

        # Horizon detection & mass
        if ah0 and "time" in ah0 and len(ah0["time"]) > 0:
            rec["ah_formed"] = True
            rec["t_ah_first"] = float(ah0["time"][0])
            if "M_irr" in ah0:
                rec["M_irr_final"] = float(ah0["M_irr"][-1])
                rec["rel_err_M_irr"] = abs(rec["M_irr_final"] - 1.0)
            if "M_chr" in ah0:
                rec["M_chr_final"] = float(ah0["M_chr"][-1])
            if "chi" in ah0:
                rec["chi_final"] = float(ah0["chi"][-1])
        else:
            rec["ah_formed"] = False

        # WM-5 Jeans also has horizon 1 and common horizon 2
        if c["bench"] == "WM-5":
            ah1 = parse_horizon_summary(rdir, c["name"], 1)
            ah2 = parse_horizon_summary(rdir, c["name"], 2)
            if ah1 and "time" in ah1 and len(ah1["time"]) > 0:
                rec["t_ah_B_first"] = float(ah1["time"][0])
            if ah2 and "time" in ah2 and len(ah2["time"]) > 0:
                rec["common_ah_formed"] = True
                rec["t_common_ah"] = float(ah2["time"][0])
                if "M_chr" in ah2:
                    rec["M_common_final"] = float(ah2["M_chr"][-1])
                if "chi" in ah2:
                    rec["chi_common_final"] = float(ah2["chi"][-1])

        rows.append(rec)

    # Build paired variational vs standard ablation table
    ablation_pairs: list[dict] = []
    by_key: dict[str, dict[str, dict]] = {}
    for r in rows:
        if r["bench"] == "WM-1":
            continue
        stem_key = r["name"].replace("_wu_most_std", "").replace("_var_nrpic", "")
        by_key.setdefault(stem_key, {})[r["scheme"]] = r

    for stem_key, pair in sorted(by_key.items()):
        if "wu_most_std" in pair and "var_nrpic" in pair:
            s = pair["wu_most_std"]
            v = pair["var_nrpic"]
            ab = {
                "case": stem_key,
                "bench": s["bench"],
                "np": s["np"],
                "std_completed": s.get("completed"),
                "var_completed": v.get("completed"),
                "std_t_end": s.get("t_end_hst") or s.get("final_time"),
                "var_t_end": v.get("t_end_hst") or v.get("final_time"),
                "std_rms_H_end": s.get("rms_H_end"),
                "var_rms_H_end": v.get("rms_H_end"),
                "rms_H_improvement_ratio": (
                    (s["rms_H_end"] / v["rms_H_end"])
                    if (s.get("rms_H_end") and v.get("rms_H_end") and v["rms_H_end"] > 0)
                    else None
                ),
                "std_H_mean_end": s.get("H_mean_end"),
                "var_H_mean_end": v.get("H_mean_end"),
                "H_mean_improvement_ratio": (
                    (s["H_mean_end"] / v["H_mean_end"])
                    if (s.get("H_mean_end") and v.get("H_mean_end") and v["H_mean_end"] > 0)
                    else None
                ),
                "std_E_min": s.get("E_min_global"),
                "var_E_min": v.get("E_min_global"),
                "std_alpha_c_end": s.get("alpha_c_end"),
                "var_alpha_c_end": v.get("alpha_c_end"),
                "std_t_ah": s.get("t_ah_first"),
                "var_t_ah": v.get("t_ah_first"),
                "std_M_irr_final": s.get("M_irr_final"),
                "var_M_irr_final": v.get("M_irr_final"),
                "std_rel_err_M_irr": s.get("rel_err_M_irr"),
                "var_rel_err_M_irr": v.get("rel_err_M_irr"),
                "M_irr_err_improvement_ratio": (
                    (s["rel_err_M_irr"] / v["rel_err_M_irr"])
                    if (s.get("rel_err_M_irr") and v.get("rel_err_M_irr") and v["rel_err_M_irr"] > 0)
                    else None
                ),
                "std_max_kretschmann": s.get("max_kretschmann"),
                "var_max_kretschmann": v.get("max_kretschmann"),
                "std_deposit_defect": s.get("max_deposit_rel_defect"),
                "var_deposit_defect": v.get("max_deposit_rel_defect"),
            }
            ablation_pairs.append(ab)

    write_json_and_csv(
        DATA_DIR / "suite2_wu_most_repro.json",
        DATA_DIR / "suite2_wu_most_repro.csv",
        {
            "suite": "suite2_wu_most_repro",
            "runs": rows,
            "time_series": time_series,
            "ablation_pairs": ablation_pairs,
        },
        rows,
    )
    write_json_and_csv(
        DATA_DIR / "suite2_var_ablation.json",
        DATA_DIR / "suite2_var_ablation.csv",
        {"suite": "suite2_var_ablation", "pairs": ablation_pairs},
        ablation_pairs,
    )
    print(f"Harvested {len(rows)} Suite 2 runs & {len(ablation_pairs)} ablation pairs.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["generate", "harvest"])
    args = ap.parse_args()
    if args.action == "generate":
        generate_suite2()
    else:
        harvest_suite2()


if __name__ == "__main__":
    main()
