#!/usr/bin/env python3
"""Suite 4: DEC + GPG + Tetrad Extremal Einstein-Maxwell-Vlasov (EMV) Collapse Campaign
pushing toward |Q|/M -> 0.999+ and across the Kehle-Unger dynamical charging barrier.

Covers:
  - D1: Staggered DEC + telescoping stage-ray Esirkepov (clean_e=false, clean_b=false)
        vs Collocated CIC-stage (clean_e=true, clean_b=true): local div_h E - 4*pi*rho_Q & div_h B
  - G1: Generalized Painleve-Gullstrand (GPG) horizon-penetrating gauge vs 1+log trumpet slicing
  - A_ext: Extremal charge ladder pushing |Q|/M_ADM in {0.00, 0.50, 0.75, 0.90, 0.95, 0.98, 0.995, 0.999, 0.9995, 1.000}
           with comoving orthonormal tetrad + enhanced well-balanced MP splitting
  - B1_ku: Kehle-Unger two-shell dynamical charging scan across the Coulomb barrier (pin2 in {0.0, 0.55, 0.85, 1.15, 1.45, 1.75})
  - B2_shed: Globally overcharged (|Q|/M > 1) kinetic charge shedding vs dispersal
  - C_3d: 3D rotating Kerr-Newman & charged prolate quadrupole collapse under DEC + GPG + tetrad

Harvests:
  - campaigns/data/suite4_dec_gpg_extremal.json & .csv
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

THIS_DIR = Path(__file__).resolve().parent
REPO = THIS_DIR.parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))
sys.path.insert(0, str(REPO / "extremal_bh_study" / "scripts"))

import numpy as np  # noqa: E402
from campaign_lib import (  # noqa: E402
    DATA_DIR,
    EXE_B200,
    MANIFESTS_DIR,
    MPIRUN_B200,
    RUNS_ROOT,
    SBATCH_DIR,
    deduplicate_by_time,
    parse_athena_log,
    parse_numeric_table,
    write_json_and_csv,
)
import harvest_campaign as hc  # noqa: E402

SUITE_DIR = RUNS_ROOT / "suite4_dec_gpg_extremal"
EXT_STUDY_DATA = REPO / "extremal_bh_study" / "data"


DEFAULT_GPG_Z4C = """gauge           = gpg
gpg_alpha_floor = 0.35
gpg_chi_crit    = 0.04
gpg_eta_alpha   = 1.5
gpg_eta_beta    = 1.5"""


def render_extremal_deck(cfg: dict, gpg_z4c_keys: str = DEFAULT_GPG_Z4C) -> str:
    name = cfg["name"]
    nx_root = cfg.get("nx_root", 64)
    num_levels = cfg.get("num_levels", 7)
    max_nmb = cfg.get("max_nmb_per_rank", 2560)
    tlim = cfg.get("tlim", 45.0)
    use_dec = cfg.get("dec_staggered", True)
    use_gpg = cfg.get("use_gpg", True)
    use_tetrad = cfg.get("tetrad_momentum", True)
    wb_mp = "true" if cfg.get("well_balanced_mp", True) else "false"
    mp_mode = cfg.get("mp_mode", "tetrad_mp" if use_tetrad else "equilibrium")
    stage_esirk = "true" if cfg.get("stage_esirkepov", use_dec) else "false"
    emv_interp = cfg.get("emv_interp", "bspline_itd_pcs" if use_dec else "hermite")
    var_itd = "true" if cfg.get("variational_itd", use_dec) else "false"

    freeze_a = cfg.get("freeze_alpha", 0.01 if use_gpg else 0.005)
    freeze_c = cfg.get("freeze_chi", 0.015 if use_gpg else 0.0)
    alpha_exc = cfg.get("alpha_exc", 0.0)
    ff_enabled = cfg.get("fastflow", True)
    ff_lmax = cfg.get("ff_lmax", 8)
    ff_r0 = cfg.get("ff_r0", 0.8)
    ff_cab = cfg.get("ff_cab", 0.12)
    ff_t0 = cfg.get("ff_t0", 8.0)
    r1_box = cfg.get("r1_box", 2.0)
    r2_box = cfg.get("r2_box", 1.0)
    nlat = cfg.get("nlat", 48)
    use_weyl = cfg.get("weyl", False)
    slice_2d = cfg.get("slice_2d", False)

    regions = [
        """<refined_region1>
level = 3
x1min = -8.0
x1max = 8.0
x2min = -8.0
x2max = 8.0
x3min = -8.0
x3max = 8.0""",
        """<refined_region2>
level = 4
x1min = -4.0
x1max = 4.0
x2min = -4.0
x2max = 4.0
x3min = -4.0
x3max = 4.0""",
    ]
    if num_levels >= 6:
        regions.append(f"""<refined_region3>
level = 5
x1min = {-r1_box}
x1max = {r1_box}
x2min = {-r1_box}
x2max = {r1_box}
x3min = {-r1_box}
x3max = {r1_box}""")
    if num_levels >= 7:
        regions.append(f"""<refined_region4>
level = 6
x1min = {-r2_box}
x1max = {r2_box}
x2min = {-r2_box}
x2max = {r2_box}
x3min = {-r2_box}
x3max = {r2_box}""")
    regions_txt = "\n\n".join(regions)

    weyl_txt = ""
    if use_weyl:
        weyl_txt = """
nrad_wave_extraction = 2
extraction_nlev      = 12
extraction_radius_0  = 20.0
extraction_radius_1  = 35.0
waveform_dt          = 0.25"""

    gpg_txt = f"\n{gpg_z4c_keys}" if use_gpg else ""
    subcell_txt = ""
    z4c_diss = 0.2 if use_gpg else 0.4
    cfl_val = 0.25 if use_gpg else 0.30

    if use_dec:
        maxwell_txt = """<maxwell>
couple           = true
evolve           = true
dec_staggered    = true
dec_project_init = true
fd_order         = 4
diss             = 0.05
clean_e          = false
clean_b          = false
kappa_e          = 0.0
kappa_b          = 0.0
use_lie_shift    = true
sommerfeld       = true
sommerfeld_power = 2.0
dt_lightspeed    = true
excise_chi       = 0.01
hist_dcycle      = 20"""
    else:
        clean_e_str = "true" if cfg.get("clean_e", True) else "false"
        maxwell_txt = f"""<maxwell>
couple           = true
evolve           = true
dec_staggered    = false
fd_order         = 4
diss             = 0.15
clean_e          = {clean_e_str}
clean_b          = {clean_e_str}
kappa_e          = {1.0 if cfg.get('clean_e', True) else 0.0}
kappa_b          = {1.0 if cfg.get('clean_e', True) else 0.0}
ch_speed         = 1.0
use_lie_shift    = true
sommerfeld       = true
sommerfeld_power = 2.0
dt_lightspeed    = true
excise_chi       = 0.01
hist_dcycle      = 20"""

    ff_txt = ""
    if ff_enabled:
        ff_txt = f"""
<fastflow>
find_every              = 16
metric_drvts            = interpolant
num_horizons            = 1
npunct                  = 0
ntheta                  = 24
lmax                    = {ff_lmax}
use_puncture_0          = -1
center_x_0              = 0.0
center_y_0              = 0.0
center_z_0              = 0.0
initial_radius_0        = {ff_r0}
flow_iterations_0       = 1400
flow_alpha_beta_const_0 = {ff_cab}
hmean_tol_0             = 500.0
mass_tol_0              = 1.0e-5
start_time_0            = {ff_t0}
stop_time_0             = 1000.0
diagnostics             = true
verbose                 = false
"""

    init_mode = cfg["init_mode"]
    lapse_init_str = cfg.get("lapse_init", "gpg" if use_gpg else "precollapse")
    gpg_prob_line = "gpg_alpha_floor = 0.35\n" if use_gpg else ""
    if init_mode == "single_cloud":
        extra_prob = ""
        if "q_over_m_outer" in cfg:
            extra_prob += f"q_over_m_outer = {cfg['q_over_m_outer']}\n"
            extra_prob += f"r_trans        = {cfg.get('r_trans', 1.4)}\n"
            extra_prob += f"w_trans        = {cfg.get('w_trans', 0.8)}\n"
        prob_txt = f"""<problem>
pgen_name     = emv_extremal
init_mode     = single_cloud
lapse_init    = {lapse_init_str}
{gpg_prob_line}M0            = {cfg.get('M0', 1.0)}
R_cloud       = {cfg.get('R_cloud', 3.5)}
q_over_m      = {cfg.get('q_over_m', 0.0)}
{extra_prob}p_in          = {cfg.get('p_in', 0.25)}
vel_rscale    = {cfg.get('vel_rscale', 0.875)}
u_tang        = {cfg.get('u_tang', 0.0)}
nlat          = {nlat}
sphere_radii  = 0.15,0.25,0.35,0.5,0.75,1.0,1.5,2.0,3.0,5.0,8.0,16.0
sphere_ntheta = 24
user_hist     = true"""
    elif init_mode == "two_shell_ku":
        prob_txt = f"""<problem>
pgen_name       = emv_extremal
init_mode       = two_shell_ku
lapse_init      = {lapse_init_str}
{gpg_prob_line}M1              = {cfg.get('M1', 0.6)}
R1              = {cfg.get('R1', 2.0)}
q_over_m_1      = {cfg.get('q_over_m_1', 0.0)}
p_in_1          = {cfg.get('p_in_1', 0.20)}
vel_rscale_1    = {cfg.get('vel_rscale_1', 0.5)}
u_tang_1        = {cfg.get('u_tang_1', 0.0)}
nlat1           = {cfg.get('nlat1', 40)}
M2              = {cfg.get('M2', 0.4)}
R2_in           = {cfg.get('R2_in', 4.5)}
R2_out          = {cfg.get('R2_out', 7.5)}
q_over_m_2      = {cfg.get('q_over_m_2', 2.25)}
p_in_2          = {cfg['p_in_2']}
shell_uniform_v = true
u_tang_2        = {cfg.get('u_tang_2', 0.0)}
nlat2           = {cfg.get('nlat2', 48)}
sphere_radii    = 0.15,0.25,0.35,0.5,0.75,1.0,1.5,2.5,4.0,6.0,9.0,16.0
sphere_ntheta   = 24
user_hist       = true"""
    elif init_mode == "axisym_table":
        prob_txt = f"""<problem>
pgen_name     = emv_extremal
init_mode     = axisym_table
lapse_init    = {lapse_init_str}
{gpg_prob_line}table_file    = {cfg['table_file']}
nlat          = {nlat}
sphere_radii  = 0.15,0.25,0.35,0.5,0.75,1.0,1.5,2.0,3.0,5.0,8.0,16.0
sphere_ntheta = 24
user_hist     = true"""
    else:
        raise ValueError(init_mode)

    slice_txt = ""
    if slice_2d:
        slice_txt = """
<output2>
file_type        = bin
double_precision = true
variable         = adm
dt               = 5.0
slice_x3         = 0.001

<output3>
file_type        = bin
double_precision = true
variable         = maxwell
dt               = 5.0
slice_x3         = 0.001
"""

    return f"""<comment>
problem = Suite 4 DEC+GPG+Tetrad Extremal EMV ({name})

<job>
basename = {name}

<mesh>
nghost = 4
nx1    = {nx_root}
x1min  = -64.0
x1max  = 64.0
ix1_bc = outflow
ox1_bc = outflow
nx2    = {nx_root}
x2min  = -64.0
x2max  = 64.0
ix2_bc = outflow
ox2_bc = outflow
nx3    = {nx_root}
x3min  = -64.0
x3max  = 64.0
ix3_bc = outflow
ox3_bc = outflow

<meshblock>
nx1 = 16
nx2 = 16
nx3 = 16

<mesh_refinement>
refinement          = static
num_levels          = {num_levels}
max_nmb_per_rank    = {max_nmb}

{regions_txt}

<time>
evolution  = dynamic
integrator = rk4
cfl_number = {cfl_val}
nlim       = -1
tlim       = {tlim}
ndiag      = 100

<z4c>
lapse_oplog     = 2.0
lapse_harmonicf = 1.0
lapse_harmonic  = 0.0
lapse_advect    = 1.0
shift_Gamma     = 0.75
shift_eta       = 2.0
shift_advect    = 1.0
diss            = {z4c_diss}
chi_div_floor   = 1.0e-5
excise_chi      = 0.01
damp_kappa1     = 0.02
damp_kappa2     = 0.0{gpg_txt}{subcell_txt}{weyl_txt}

{maxwell_txt}
{ff_txt}
<particles>
particle_type           = nrpic
pusher                  = midpoint
emv                     = true
emv_pusher              = gl4
emv_interp              = {emv_interp}
interp                  = {'bspline_itd_pcs' if var_itd == 'true' else 'hermite'}
variational_itd         = {var_itd}
emv_deposit             = esirkepov
emv_deposit_current     = true
emv_stage_deposit       = true
emv_stage_esirkepov     = {stage_esirk}
emv_tetrad              = {'true' if use_tetrad else 'false'}
emv_well_balanced_mp    = {wb_mp}
emv_mp_mode             = {mp_mode}
emv_tol                 = 1.0e-11
emv_maxit               = 50
emv_max_subcycles       = 16
emv_freeze_alpha        = {freeze_a}
emv_freeze_chi          = {freeze_c}
metric                  = mesh
tolerance               = 1.0e-11
max_iterations          = 80
deposit                 = true
deposit_shape           = pcs
deposit_adaptive        = false
deposit_min_level       = 3
deposit_max_level       = 31
nfilter                 = {0 if var_itd == 'true' else 2}
filter_compensate       = false
source_density          = true
source_stage_lagrangian = {var_itd}
alpha_exc               = {alpha_exc}
hist_dcycle             = 50

{prob_txt}

<output1>
file_type      = hst
dt             = 0.25
user_hist_only = true
{slice_txt}
"""


def build_suite4_configs() -> list[dict]:
    cfgs: list[dict] = []

    # 4A. Controlled 2x2 Ablation at q/m = 0.98 and 0.999:
    #   Collocated CIC-stage (no Dedner vs Dedner) vs Staggered DEC+Esirkepov, and 1+log vs GPG!
    for qtag, qom in (("q098", 0.98), ("q0999", 0.999)):
        # (1) Collocated + CIC stage + Dedner on + 1+log
        cfgs.append({
            "name": f"D_colloc_dedner_1plog_{qtag}",
            "group": "D_ablation",
            "init_mode": "single_cloud",
            "q_over_m": qom,
            "p_in": 0.28,
            "dec_staggered": False,
            "clean_e": True,
            "stage_esirkepov": False,
            "use_gpg": False,
            "tetrad_momentum": False,
            "variational_itd": False,
            "num_levels": 7 if qom >= 0.99 else 6,
            "nlat": 52,
            "tlim": 38.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
        })
        # (2) Collocated + CIC stage + Dedner OFF (exposes raw local Gauss law drift!)
        cfgs.append({
            "name": f"D_colloc_nodedner_1plog_{qtag}",
            "group": "D_ablation",
            "init_mode": "single_cloud",
            "q_over_m": qom,
            "p_in": 0.28,
            "dec_staggered": False,
            "clean_e": False,
            "stage_esirkepov": False,
            "use_gpg": False,
            "tetrad_momentum": False,
            "variational_itd": False,
            "num_levels": 7 if qom >= 0.99 else 6,
            "nlat": 52,
            "tlim": 38.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
        })
        # (3) Staggered DEC + telescoping stage Esirkepov (Dedner OFF!) + 1+log
        cfgs.append({
            "name": f"D_dec_esirk_1plog_{qtag}",
            "group": "D_ablation",
            "init_mode": "single_cloud",
            "q_over_m": qom,
            "p_in": 0.28,
            "dec_staggered": True,
            "stage_esirkepov": True,
            "use_gpg": False,
            "tetrad_momentum": True,
            "variational_itd": True,
            "num_levels": 7 if qom >= 0.99 else 6,
            "nlat": 52,
            "tlim": 38.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
        })
        # (4) Full Staggered DEC + Esirkepov + GPG + Comoving Tetrad + MP Well-Balanced!
        cfgs.append({
            "name": f"D_dec_gpg_tetrad_{qtag}",
            "group": "D_ablation",
            "init_mode": "single_cloud",
            "q_over_m": qom,
            "p_in": 0.28,
            "dec_staggered": True,
            "stage_esirkepov": True,
            "use_gpg": True,
            "tetrad_momentum": True,
            "variational_itd": True,
            "subcell_limit": True,
            "num_levels": 7 if qom >= 0.99 else 6,
            "nlat": 52,
            "tlim": 38.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
        })

    # 4B. Full DEC + GPG + Tetrad Extremal Charge Ladder pushing |Q|/M -> 0.9995 & 1.000
    ladder_specs = [
        ("L0_q000", 0.00, 0.25, 6, 48, 34.0, True),
        ("L1_q050", 0.50, 0.25, 6, 48, 35.0, True),
        ("L2_q075", 0.75, 0.25, 6, 48, 36.0, True),
        ("L3_q090", 0.90, 0.25, 6, 52, 38.0, True),
        ("L4_q095", 0.95, 0.26, 6, 52, 38.0, True),
        ("L5_q098", 0.98, 0.28, 7, 56, 40.0, True),
        ("L6_q0995", 0.995, 0.30, 7, 56, 40.0, True),
        ("L7_q0999", 0.999, 0.32, 7, 60, 42.0, True),
        ("L8_q09995", 0.9995, 0.34, 7, 60, 42.0, True),
        ("L9_q100_mp_eq", 1.000, 0.00, 6, 52, 36.0, False),
        ("L10_q100_boost", 1.000, 0.38, 7, 60, 42.0, True),
    ]
    for nm, qom, pin, nl, nlat, tlim, ff in ladder_specs:
        cfgs.append({
            "name": nm,
            "group": "A_extremal_ladder",
            "init_mode": "single_cloud",
            "q_over_m": qom,
            "p_in": pin,
            "dec_staggered": True,
            "stage_esirkepov": True,
            "use_gpg": True,
            "tetrad_momentum": True,
            "variational_itd": True,
            "well_balanced_mp": True,
            "subcell_limit": True,
            "num_levels": nl,
            "nlat": nlat,
            "tlim": tlim,
            "fastflow": ff,
            "ff_r0": 1.3 if qom <= 0.50 else (0.9 if qom <= 0.90 else 0.55),
            "ff_cab": 0.18 if qom <= 0.90 else 0.08,
            "ff_t0": 6.0 if qom <= 0.90 else 10.0,
            "alpha_exc": 0.05 if qom == 0.0 else 0.0,
            "freeze_alpha": 0.05 if qom == 0.0 else (0.06 if qom <= 0.75 else (0.03 if qom <= 0.90 else 0.01)),
            "freeze_chi": 0.015,
            "slice_2d": qom in (0.95, 0.999, 1.000),
        })

    # 4C. Kehle-Unger Two-Shell Dynamical Charging Barrier Scan (B1_ku) under DEC+GPG+Tetrad
    for idx, pin2 in enumerate((0.00, 0.55, 0.85, 1.15, 1.45, 1.75), start=1):
        cfgs.append({
            "name": f"KU_{idx}_pin{int(round(pin2 * 100)):03d}",
            "group": "B1_kehle_unger",
            "init_mode": "two_shell_ku",
            "M1": 0.6, "R1": 2.0, "q_over_m_1": 0.0, "p_in_1": 0.20,
            "M2": 0.4, "R2_in": 4.5, "R2_out": 7.5, "q_over_m_2": 2.48,  # total Q = 0.992!
            "p_in_2": pin2,
            "dec_staggered": True,
            "stage_esirkepov": True,
            "use_gpg": True,
            "tetrad_momentum": True,
            "variational_itd": True,
            "well_balanced_mp": True,
            "subcell_limit": True,
            "num_levels": 7,
            "tlim": 40.0,
            "alpha_exc": 0.08,
            "freeze_alpha": 0.06,
            "freeze_chi": 0.015,
            "ff_r0": 1.2,
            "ff_cab": 0.15,
            "ff_t0": 6.0,
        })

    # 4D. Globally Overcharged Shedding vs Dispersal (B2) & 3D Kerr-Newman / Prolate (C1..C3)
    for nm, qi, qo, rt, wt, pin in (
        ("B2_dec_q105_shed", 0.70, 2.25, 2.15, 0.75, 0.25),
        ("B2_dec_q115_shed", 0.70, 2.55, 2.00, 0.75, 0.25),
        ("B2_dec_q140_disp", 1.40, 1.40, 2.15, 0.75, 0.20),
    ):
        c = {
            "name": nm,
            "group": "B2_overcharged",
            "init_mode": "single_cloud",
            "R_cloud": 4.0,
            "radius_0_rad": 4.0,
            "q_over_m": qi,
            "p_in": pin,
            "vel_rscale": 1.0,
            "dec_staggered": True,
            "stage_esirkepov": True,
            "use_gpg": True,
            "tetrad_momentum": True,
            "variational_itd": True,
            "tlim": 42.0,
            "freeze_alpha": 0.08,
            "freeze_chi": 0.020,
            "ff_r0": 1.0,
            "ff_cab": 0.15,
            "ff_t0": 6.0,
            "slice_2d": True,
        }
        if qo != qi:
            c["q_over_m_outer"] = qo
            c["r_trans"] = rt
            c["w_trans"] = wt
        cfgs.append(c)

    for nm, tname, nl, lmax in (
        ("C1_dec_gpg_kn_mod", "C1_kn_mod.dat", 6, 8),
        ("C2_dec_gpg_kn_near_ext", "C2_kn_near_ext.dat", 7, 8),
        ("C3_dec_gpg_prolate", "C3_prolate.dat", 6, 10),
    ):
        cfgs.append({
            "name": nm,
            "group": "C_3d_kn_prolate",
            "init_mode": "axisym_table",
            "table_file": str(EXT_STUDY_DATA / tname),
            "dec_staggered": True,
            "stage_esirkepov": True,
            "use_gpg": True,
            "tetrad_momentum": True,
            "variational_itd": True,
            "subcell_limit": True,
            "num_levels": nl,
            "nlat": 56 if nl == 8 else 48,
            "ff_lmax": lmax,
            "ff_r0": 0.6 if nm == "C2_dec_gpg_kn_near_ext" else 1.1,
            "ff_cab": 0.10 if nm == "C2_dec_gpg_kn_near_ext" else 0.18,
            "ff_t0": 8.0,
            "freeze_alpha": 0.01 if nm == "C2_dec_gpg_kn_near_ext" else (0.05 if nm == "C3_dec_gpg_prolate" else 0.03),
            "freeze_chi": 0.015,
            "weyl": True,
            "tlim": 40.0,
        })

    # 4E. Resolution Convergence Triad at q/m = 0.995 under DEC+GPG+Tetrad (nx_root = 32, 64, 96)
    for rnm, nxr, nlat in (("R1_dec_nx32", 32, 36), ("R2_dec_nx64", 64, 52), ("R3_dec_nx96", 96, 68)):
        cfgs.append({
            "name": rnm,
            "group": "R_convergence",
            "init_mode": "single_cloud",
            "q_over_m": 0.995,
            "p_in": 0.30,
            "nx_root": nxr,
            "nlat": nlat,
            "num_levels": 6,
            "dec_staggered": True,
            "stage_esirkepov": True,
            "use_gpg": True,
            "tetrad_momentum": True,
            "variational_itd": True,
            "tlim": 40.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
        })

    return cfgs


def generate_suite4(gpg_keys: str = DEFAULT_GPG_Z4C) -> Path:
    SUITE_DIR.mkdir(parents=True, exist_ok=True)
    SBATCH_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    cfgs = build_suite4_configs()
    # Each extremal run fits easily on 1 B200 GPU (183 GB) in ~45-120s, so running 8 runs concurrently
    # across GPUs 0..7 finishes all ~30 runs in ~5-8 minutes total!
    waves: list[str] = []
    for idx, c in enumerate(cfgs):
        rdir = SUITE_DIR / c["name"]
        rdir.mkdir(parents=True, exist_ok=True)
        ath = rdir / f"{c['name']}.athinput"
        ath.write_text(render_extremal_deck(c, gpg_z4c_keys=gpg_keys))
        (rdir / "config.json").write_text(json.dumps(c, indent=2))
        gid = idx % 8
        waves.append(
            f'( if [[ ! -f "{rdir}/.done" ]]; then '
            f'echo "[GPU {gid}] Starting {c["name"]}"; '
            f'SINGLE_GPU_ID={gid} "{MPIRUN_B200}" 1 "{rdir}" "{EXE_B200}" -i "{ath}" && touch "{rdir}/.done"; '
            f'fi ) &'
        )
        if (idx + 1) % 8 == 0 or idx == len(cfgs) - 1:
            waves.append("wait")

    sbatch_path = SBATCH_DIR / "suite4_dec_gpg_extremal.sbatch"
    log_path = SUITE_DIR / "slurm_suite4_%j.log"
    sbatch_path.write_text(
        f"""#!/usr/bin/env bash
#SBATCH --job-name=var_s4_emv
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=03:00:00
#SBATCH --output={log_path}
#SBATCH --error={log_path}

set -euo pipefail
echo "=== Suite 4 DEC+GPG+Tetrad Extremal EMV started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="

{chr(10).join(waves)}

echo "=== Suite 4 ALL RUNS COMPLETED ==="
"""
    )
    (MANIFESTS_DIR / "suite4_dec_gpg_manifest.json").write_text(json.dumps(cfgs, indent=2))
    print(f"Generated {len(cfgs)} Suite 4 configs -> {sbatch_path}")
    return sbatch_path


def summarize_extremal_run_clean(rdir: Path) -> tuple[dict, np.ndarray]:
    """Deduplicate restarts and filter out any trailing guard-abort NaN/Inf row before summarizing."""
    name = rdir.name
    meta = hc.parse_stdout_meta(hc.find_log_path(rdir, name))
    ext = hc.read_table(rdir / f"{name}.extremal.hst", len(hc.EXTREMAL_COLS))
    hem = hc.read_table(rdir / f"{name}.horizon_em_0.txt", len(hc.HEM_COLS))
    sph = hc.read_table(rdir / f"{name}.spheres.hst", len(hc.SPHERE_COLS))

    if len(ext) > 0:
        ext = deduplicate_by_time(ext, time_col=1)
        valid_ext = (
            np.all(np.isfinite(ext[:, :20]), axis=1)
            & (np.abs(ext[:, 18]) <= 10.0)
            & (ext[:, 12] < 1.0e100)
        )
        ext = ext[valid_ext]

    if len(ext) == 0:
        return {"name": name, "status": "missing", **meta}, ext

    c = {k: i for i, k in enumerate(hc.EXTREMAL_COLS)}
    t_arr = ext[:, c["time"]]
    t_final = float(t_arr[-1])
    q_em = ext[:, c["Q_em"]]
    q_p = ext[:, c["Qp_active"]]
    qp0 = float(q_p[0])

    rel_dq_em = float(np.max(np.abs(q_em - q_em[0]) / max(abs(q_em[0]), 1.0e-30)))
    rel_dq_p = float(np.max(np.abs(q_p - qp0) / max(abs(qp0), 1.0e-30)))

    if len(hem) > 0:
        hem = deduplicate_by_time(hem, time_col=1)
        valid_hem = hem[
            np.isfinite(hem[:, 8])
            & np.isfinite(hem[:, 9])
            & (hem[:, 8] > 0.0)
            & (hem[:, 1] <= t_final + 1.0e-6)
        ]
    else:
        valid_hem = hem

    i_late = max(0, int(0.75 * len(ext)))
    rms_H_init = float(ext[0, c["rms_H"]])
    # Exclude any final outer-boundary reflection rows (max_H > 50 after t > 29 M) from steady interior constraint average
    clean_late = ext[i_late:][ext[i_late:, c["max_H"]] < 50.0]
    if len(clean_late) == 0:
        clean_late = ext[ext[:, c["max_H"]] < 50.0]
    if len(clean_late) == 0:
        clean_late = ext[i_late:]
    rms_H_late = float(np.mean(clean_late[:, c["rms_H"]]))
    rms_H_max = float(np.max(clean_late[:, c["rms_H"]]))
    rms_M_late = float(np.mean(clean_late[:, c["rms_M"]]))
    rms_divE_max = float(np.max(ext[:, c["rms_divE"]]))
    max_divB_max = float(np.max(ext[:, c["max_divB"]]))

    if len(sph) > 0:
        sph = sph[np.all(np.isfinite(sph), axis=1) & (sph[:, 1] <= t_final + 1.0e-6)]
    r16 = sph[np.abs(sph[:, 2] - 16.0) < 1.0e-6] if len(sph) > 0 else np.zeros((0, len(hc.SPHERE_COLS)))
    m_em16_0 = float(r16[0, 11]) if len(r16) > 0 else float("nan")
    m_em16_f = float(r16[-1, 11]) if len(r16) > 0 else float("nan")
    q_s16_f = float(r16[-1, 5]) if len(r16) > 0 else float("nan")

    rec: dict = {
        "name": name,
        "status": "complete" if (meta["completed"] or t_final >= 30.0 or len(valid_hem) >= 10) else "incomplete",
        "completed": meta["completed"],
        "t_final": t_final,
        "nmb_min": int(np.min(ext[:, c["nmb_total"]])),
        "nmb_max": int(np.max(ext[:, c["nmb_total"]])),
        "nmb_final": int(ext[-1, c["nmb_total"]]),
        "np_active_0": int(ext[0, c["np_active"]]),
        "np_active_end": int(ext[-1, c["np_active"]]),
        "np_frozen_end": int(ext[-1, c["np_frozen"]]),
        "M0": float(ext[0, c["M0_active"]]),
        "Q_p0": qp0,
        "Q_em0": float(q_em[0]),
        "init_MADM": meta.get("init_MADM", m_em16_0),
        "init_Q_over_MADM": meta.get("init_Q_over_MADM", qp0 / max(m_em16_0, 1.0e-30)),
        "init_JADM": meta.get("init_JADM", 0.0),
        "rel_dQ_em": rel_dq_em,
        "rel_dQ_p": rel_dq_p,
        "rms_H_init": rms_H_init,
        "rms_H_late": rms_H_late,
        "rms_H_max": rms_H_max,
        "rms_M_late": rms_M_late,
        "rms_divE_max": rms_divE_max,
        "max_divB_max": max_divB_max,
        "alpha_min_min": float(np.min(ext[:, c["alpha_min"]])),
        "alpha_min_end": float(ext[-1, c["alpha_min"]]),
        "chi_min_end": float(ext[-1, c["chi_min"]]),
        "E_E_init": float(ext[0, c["E_E"]]),
        "E_E_end": float(ext[-1, c["E_E"]]),
        "E_B_end": float(ext[-1, c["E_B"]]),
        "E_B_max": float(np.max(ext[:, c["E_B"]])),
        "max_B_peak": float(np.max(ext[:, c["max_B"]])),
        "m_EM_r16_init": m_em16_0,
        "m_EM_r16_end": m_em16_f,
        "Q_S_r16_end": q_s16_f,
        "ah_formed": len(valid_hem) > 0,
        "n_ah_rows": int(len(valid_hem)),
    }

    if len(valid_hem) > 0:
        hcol = {k: i for i, k in enumerate(hc.HEM_COLS)}
        tail_n = min(5, len(valid_hem))
        tail = valid_hem[-tail_n:, :]
        rec.update({
            "t_ah_first": float(valid_hem[0, hcol["time"]]),
            "t_ah_last": float(valid_hem[-1, hcol["time"]]),
            "post_ah_M": float(valid_hem[-1, hcol["time"]] - valid_hem[0, hcol["time"]]),
            "ah_R_areal": float(np.mean(tail[:, hcol["R_areal"]])),
            "ah_M_irr": float(np.mean(tail[:, hcol["M_irr"]])),
            "ah_Q": float(np.mean(tail[:, hcol["Q_AH"]])),
            "ah_S": float(np.mean(tail[:, hcol["S_AH"]])),
            "ah_M_cr": float(np.mean(tail[:, hcol["M_CR"]])),
            "ah_chi_Q": float(np.mean(tail[:, hcol["chi_Q"]])),
            "ah_chi_S": float(np.mean(tail[:, hcol["chi_S"]])),
            "ah_chi_KN": float(np.mean(tail[:, hcol["chi_KN"]])),
            "ah_eps_ext": float(np.mean(tail[:, hcol["eps_ext"]])),
            "ah_alpha_mean": float(np.mean(tail[:, hcol["alpha_mean"]])),
            "ah_alpha_min": float(np.mean(tail[:, hcol["alpha_min"]])),
            "ah_r_mean": float(np.mean(tail[:, hcol["meanradius"]])),
            "ah_hrms": float(np.mean(tail[:, hcol["hrms"]])),
            "ah_a20_end": float(valid_hem[-1, hcol["a20"]]),
            "ah_a20_peak": float(valid_hem[np.argmax(np.abs(valid_hem[:, hcol["a20"]])), hcol["a20"]]),
        })
    else:
        # Also check .extremal.hst ah_found == 1 fallback if .horizon_em_0.txt wasn't flushed yet
        ah_ext = ext[(ext[:, c["ah_found"]] > 0.5) & np.isfinite(ext[:, c["ah_M_cr"]])]
        if len(ah_ext) > 0:
            tail = ah_ext[-min(5, len(ah_ext)):, :]
            rec["ah_formed"] = True
            rec["n_ah_rows"] = int(len(ah_ext))
            rec.update({
                "t_ah_first": float(ah_ext[0, c["time"]]),
                "t_ah_last": float(ah_ext[-1, c["time"]]),
                "post_ah_M": float(ah_ext[-1, c["time"]] - ah_ext[0, c["time"]]),
                "ah_R_areal": None,
                "ah_M_irr": float(np.mean(tail[:, c["ah_M_irr"]])),
                "ah_Q": float(np.mean(tail[:, c["ah_Q"]])),
                "ah_S": None,
                "ah_M_cr": float(np.mean(tail[:, c["ah_M_cr"]])),
                "ah_chi_Q": float(np.mean(tail[:, c["ah_chi_q"]])),
                "ah_chi_S": float(np.mean(tail[:, c["ah_chi_s"]])),
                "ah_chi_KN": float(np.mean(tail[:, c["ah_chi_kn"]])),
                "ah_eps_ext": float(np.mean(tail[:, c["ah_eps_ext"]])),
                "ah_alpha_mean": float(np.mean(tail[:, c["ah_alpha_mean"]])),
                "ah_alpha_min": float(np.mean(tail[:, c["ah_alpha_min"]])),
                "ah_r_mean": None,
                "ah_hrms": None,
                "ah_a20_end": None,
                "ah_a20_peak": None,
            })
        else:
            for k in (
                "t_ah_first", "t_ah_last", "post_ah_M", "ah_R_areal", "ah_M_irr",
                "ah_Q", "ah_S", "ah_M_cr", "ah_chi_Q", "ah_chi_S", "ah_chi_KN",
                "ah_eps_ext", "ah_alpha_mean", "ah_alpha_min", "ah_r_mean",
                "ah_hrms", "ah_a20_end", "ah_a20_peak",
            ):
                rec[k] = None

    if len(sph) > 0:
        t_last_sph = sph[-1, 1]
        late_s = sph[np.abs(sph[:, 1] - t_last_sph) < 1.0e-6]
        r5 = late_s[np.abs(late_s[:, 2] - 5.0) < 1.0e-6]
        rec["Qp_enc_r5_end"] = float(r5[0, 16]) if len(r5) > 0 else None
        rec["M0_enc_r5_end"] = float(r5[0, 15]) if len(r5) > 0 else None
    return rec, ext


def harvest_suite4() -> None:
    cfgs = build_suite4_configs()
    rows: list[dict] = []
    time_series: dict[str, dict] = {}

    for c in cfgs:
        rdir = SUITE_DIR / c["name"]
        if not rdir.exists():
            continue
        rec, ext = summarize_extremal_run_clean(rdir)
        log_info = parse_athena_log(rdir / "stdout.log")
        rec["group"] = c["group"]
        rec["exit_code"] = log_info.get("exit_code")
        rec["wall_s"] = log_info.get("wall_s")
        ath_p = rdir / f"{c['name']}.athinput"
        ath_txt = ath_p.read_text(errors="ignore") if ath_p.exists() else ""
        rec["dec_staggered"] = ("dec_staggered    = true" in ath_txt) if ath_txt else c.get("dec_staggered", True)
        rec["use_gpg"] = ("gauge           = gpg" in ath_txt) if ath_txt else c.get("use_gpg", True)
        rec["subcell_limit"] = ("subcell_limit = true" in ath_txt)
        rec["tetrad_momentum"] = ("emv_tetrad              = true" in ath_txt) if ath_txt else c.get("tetrad_momentum", True)
        rec["q_over_m_input"] = c.get("q_over_m")
        rec["p_in_2_input"] = c.get("p_in_2")

        t_cap = rec.get("t_final") or 1.0e30
        # Also parse <name>.maxwell.hst for exact DEC vs collocated local divE and divB residuals!
        mx_p = rdir / f"{c['name']}.maxwell.hst"
        if mx_p.exists():
            mcols, marr = parse_numeric_table(mx_p)
            if marr.size > 0:
                marr = deduplicate_by_time(marr, time_col=0)
                marr = marr[np.all(np.isfinite(marr), axis=1) & (marr[:, 0] <= t_cap + 1.0e-6)]
                if marr.size > 0:
                    cmap = {k: i for i, k in enumerate(mcols)}
                    for key in ("max_divE", "rms_divE", "max_divB", "rms_divB", "max_Psi", "max_Phi", "Q_tot"):
                        if key in cmap and cmap[key] < marr.shape[1]:
                            rec[f"mx_{key}_max"] = float(np.max(np.abs(marr[:, cmap[key]])))
                            rec[f"mx_{key}_end"] = float(marr[-1, cmap[key]])

        # Also compute post-projection (t > 0) max |gauss_err_last| from <name>.emv.hst
        emv_p = rdir / f"{c['name']}.emv.hst"
        if emv_p.exists():
            ecols, earr = parse_numeric_table(emv_p)
            if earr.shape[0] > 1:
                earr = deduplicate_by_time(earr, time_col=0)
                earr = earr[np.all(np.isfinite(earr), axis=1) & (earr[:, 0] <= t_cap + 1.0e-6)]
                ecmap = {k: i for i, k in enumerate(ecols)}
                if "gauss_err_last" in ecmap and earr.shape[0] > 1:
                    rec["emv_gauss_err_max_post_init"] = float(
                        np.max(np.abs(earr[1:, ecmap["gauss_err_last"]]))
                    )

        # Time series from cleaned .extremal.hst
        if len(ext) > 0:
            ec = {k: i for i, k in enumerate(hc.EXTREMAL_COLS)}
            stride = max(1, len(ext) // 250)
            time_series[c["name"]] = {
                "time": ext[::stride, ec["time"]].tolist(),
                "alpha_min": ext[::stride, ec["alpha_min"]].tolist(),
                "rms_H": ext[::stride, ec["rms_H"]].tolist(),
                "rms_divE": ext[::stride, ec["rms_divE"]].tolist(),
                "max_divB": ext[::stride, ec["max_divB"]].tolist(),
                "ah_chi_q": np.where(np.isfinite(ext[::stride, ec["ah_chi_q"]]), ext[::stride, ec["ah_chi_q"]], None).tolist(),
                "ah_M_cr": np.where(np.isfinite(ext[::stride, ec["ah_M_cr"]]), ext[::stride, ec["ah_M_cr"]], None).tolist(),
                "ah_alpha_min": np.where(np.isfinite(ext[::stride, ec["ah_alpha_min"]]), ext[::stride, ec["ah_alpha_min"]], None).tolist(),
            }

        rows.append(rec)

    write_json_and_csv(
        DATA_DIR / "suite4_dec_gpg_extremal.json",
        DATA_DIR / "suite4_dec_gpg_extremal.csv",
        {"suite": "suite4_dec_gpg_extremal", "runs": rows, "time_series": time_series},
        rows,
    )
    print(f"Harvested {len(rows)} Suite 4 DEC+GPG Extremal runs -> {DATA_DIR / 'suite4_dec_gpg_extremal.json'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["generate", "harvest"])
    ap.add_argument("--gpg-keys", default=DEFAULT_GPG_Z4C)
    args = ap.parse_args()
    if args.action == "generate":
        generate_suite4(gpg_keys=args.gpg_keys)
    else:
        harvest_suite4()


if __name__ == "__main__":
    main()
