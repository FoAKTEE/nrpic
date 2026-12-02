#!/usr/bin/env python3
"""Generate .athinput decks and Slurm GPU submission scripts for all campaigns:
  Campaign A:  Spherical extremal charge ladder (A0..A8)
  Campaign R:  Resolution, particle-count, and slicing-gauge invariance (R1, R3, R4, G1 + A4)
  Campaign B1: Kehle-Unger two-shell dynamical charging across the Coulomb barrier
  Campaign B2: Globally overcharged (|Q|/M > 1) kinetic charge-shedding vs dispersal
  Campaign C:  3D rotating Kerr-Newman & charged prolate quadrupole collapse
"""

from __future__ import annotations

import argparse
from pathlib import Path

REPO = Path("/home/schmidt/ssci-haiyangw/nrpic")
STUDY_DIR = REPO / "extremal_bh_study"
DATA_DIR = STUDY_DIR / "data"
SCRATCH_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv")
EXE = SCRATCH_ROOT / "build_emv_gpu_b200" / "src" / "athena"
RUN_BASE = SCRATCH_ROOT / "runs" / "extremal_bh_prod"
LOG_DIR = REPO / ".cache_slurm_logs"


def render_deck(cfg: dict) -> str:
    name = cfg["name"]
    nx_root = cfg.get("nx_root", 64)
    num_levels = cfg.get("num_levels", 7)
    max_nmb = cfg.get("max_nmb_per_rank", 1536)
    tlim = cfg.get("tlim", 42.0)
    z4c_diss = cfg.get("z4c_diss", 0.4)
    lapse_oplog = cfg.get("lapse_oplog", 2.0)
    lapse_harm = cfg.get("lapse_harmonic", 0.0)
    lapse_hf = cfg.get("lapse_harmonicf", 1.0)
    wb_mp = "true" if cfg.get("well_balanced_mp", False) else "false"
    freeze_a = cfg.get("freeze_alpha", 0.005)
    freeze_c = cfg.get("freeze_chi", 0.0)
    alpha_exc = cfg.get("alpha_exc", 0.0)
    ff_enabled = cfg.get("fastflow", True)
    ff_lmax = cfg.get("ff_lmax", 8)
    ff_r0 = cfg.get("ff_r0", 1.0)
    ff_cab = cfg.get("ff_cab", 0.20)
    ff_t0 = cfg.get("ff_t0", 8.0)
    r1_box = cfg.get("r1_box", 2.0)
    r2_box = cfg.get("r2_box", 1.0)
    use_weyl = cfg.get("weyl", False)
    slice_b2 = cfg.get("slice_2d", False)
    nlat = cfg.get("nlat", 44)
    dt_hst = cfg.get("dt_hst", 0.25)

    # Static nested inner boxes anchoring central levels; Lohner AMR adapts dynamically
    regions = []
    if num_levels >= 6:
        regions.append(f"""<refined_region1>
level = 5
x1min = {-r1_box}
x1max = {r1_box}
x2min = {-r1_box}
x2max = {r1_box}
x3min = {-r1_box}
x3max = {r1_box}""")
    if num_levels >= 7:
        regions.append(f"""<refined_region2>
level = 6
x1min = {-r2_box}
x1max = {r2_box}
x2min = {-r2_box}
x2max = {r2_box}
x3min = {-r2_box}
x3max = {r2_box}""")
    if num_levels >= 8:
        regions.append("""<refined_region3>
level = 7
x1min = -0.5
x1max = 0.5
x2min = -0.5
x2max = 0.5
x3min = -0.5
x3max = 0.5""")
    regions_txt = "\n\n".join(regions)

    weyl_txt = ""
    if use_weyl:
        weyl_txt = """
nrad_wave_extraction = 2
extraction_nlev      = 12
extraction_radius_0  = 20.0
extraction_radius_1  = 35.0
waveform_dt          = 0.25"""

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
flow_iterations_0       = 1200
flow_alpha_beta_const_0 = {ff_cab}
hmean_tol_0             = 500.0
mass_tol_0              = 1.0e-5
start_time_0            = {ff_t0}
stop_time_0             = 1000.0
diagnostics             = true
verbose                 = false
"""

    init_mode = cfg["init_mode"]
    if init_mode == "single_cloud":
        extra_prob = ""
        if "q_over_m_outer" in cfg:
            extra_prob += f"q_over_m_outer = {cfg['q_over_m_outer']}\n"
            extra_prob += f"r_trans        = {cfg.get('r_trans', 1.4)}\n"
            extra_prob += f"w_trans        = {cfg.get('w_trans', 0.8)}\n"
        prob_txt = f"""<problem>
pgen_name     = emv_extremal
init_mode     = single_cloud
lapse_init    = {cfg.get('lapse_init', 'precollapse')}
M0            = {cfg.get('M0', 1.0)}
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
lapse_init      = precollapse
M1              = {cfg.get('M1', 0.6)}
R1              = {cfg.get('R1', 2.0)}
q_over_m_1      = {cfg.get('q_over_m_1', 0.0)}
p_in_1          = {cfg.get('p_in_1', 0.20)}
vel_rscale_1    = {cfg.get('vel_rscale_1', 0.5)}
u_tang_1        = {cfg.get('u_tang_1', 0.0)}
nlat1           = {cfg.get('nlat1', 36)}
M2              = {cfg.get('M2', 0.4)}
R2_in           = {cfg.get('R2_in', 4.5)}
R2_out          = {cfg.get('R2_out', 7.5)}
q_over_m_2      = {cfg.get('q_over_m_2', 2.25)}
p_in_2          = {cfg.get('p_in_2', 0.4)}
shell_uniform_v = true
u_tang_2        = {cfg.get('u_tang_2', 0.0)}
nlat2           = {cfg.get('nlat2', 44)}
sphere_radii    = 0.15,0.25,0.35,0.5,0.75,1.0,1.5,2.5,4.0,6.0,9.0,16.0
sphere_ntheta   = 24
user_hist       = true"""
    elif init_mode == "axisym_table":
        prob_txt = f"""<problem>
pgen_name     = emv_extremal
init_mode     = axisym_table
lapse_init    = precollapse
table_file    = {cfg['table_file']}
nlat          = {nlat}
sphere_radii  = 0.15,0.25,0.35,0.5,0.75,1.0,1.5,2.0,3.0,5.0,8.0,16.0
sphere_ntheta = 24
user_hist     = true"""
    else:
        raise ValueError(init_mode)

    slice_txt = ""
    if slice_b2:
        slice_txt = """
<output2>
file_type = bin
variable  = adm
dt        = 5.0
slice_x3  = 0.001

<output3>
file_type = bin
variable  = maxwell
dt        = 5.0
slice_x3  = 0.001

<output4>
file_type = bin
variable  = tmunu
dt        = 5.0
slice_x3  = 0.001
"""

    return f"""<comment>
problem = Extremal BH EMV campaign run {name}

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
refinement          = adaptive
num_levels          = {num_levels}
max_nmb_per_rank    = {max_nmb}
ncycle_check        = 16
refinement_interval = 16

<amr_criterion0>
method = user

<z4c_amr>
method          = lohner
lohner_refine   = 0.20
lohner_derefine = 0.02
lohner_eps      = 0.02
radius_0_rad      = {cfg.get('radius_0_rad', 3.5)}
radius_0_reflevel = 4

{regions_txt}

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = {tlim}
ndiag      = 100

<z4c>
lapse_oplog     = {lapse_oplog}
lapse_harmonicf = {lapse_hf}
lapse_harmonic  = {lapse_harm}
lapse_advect    = 1.0
shift_Gamma     = 0.75
shift_eta       = 2.0
shift_advect    = 1.0
diss            = {z4c_diss}
chi_div_floor   = 1.0e-5
excise_chi      = 0.01
damp_kappa1     = 0.02
damp_kappa2     = 0.0{weyl_txt}

<maxwell>
couple           = true
evolve           = true
fd_order         = 4
diss             = 0.15
clean_e          = true
clean_b          = true
kappa_e          = 1.0
kappa_b          = 1.0
ch_speed         = 1.0
use_lie_shift    = true
sommerfeld       = true
sommerfeld_power = 2.0
dt_lightspeed    = true
excise_chi       = 0.01
hist_dcycle      = 100
{ff_txt}
<particles>
particle_type        = nrpic
pusher               = midpoint
emv                  = true
emv_pusher           = gl4
emv_interp           = hermite
interp               = hermite
emv_deposit          = esirkepov
emv_deposit_current  = true
emv_stage_deposit    = true
emv_well_balanced_mp = {wb_mp}
emv_tol              = 1.0e-11
emv_maxit            = 40
emv_max_subcycles    = 8
emv_freeze_alpha     = {freeze_a}
emv_freeze_chi       = {freeze_c}
metric               = mesh
tolerance            = 1.0e-11
max_iterations       = 80
deposit              = true
deposit_shape        = pcs
deposit_comp_c       = 0.16666666666666666
deposit_adaptive     = false
deposit_min_level    = 3
deposit_max_level    = 31
nfilter              = 2
filter_compensate    = false
source_density       = true
alpha_exc            = {alpha_exc}
hist_dcycle          = 100

{prob_txt}

<output1>
file_type      = hst
dt             = {dt_hst}
user_hist_only = true
{slice_txt}"""


def write_run(cfg: dict, group: str) -> Path:
    rdir = RUN_BASE / cfg["name"]
    rdir.mkdir(parents=True, exist_ok=True)
    ath = rdir / f"{cfg['name']}.athinput"
    ath.write_text(render_deck(cfg))

    sbatch_p = rdir / f"run_{cfg['name']}.sbatch"
    wall = cfg.get("wall", "00:45:00")
    sbatch_p.write_text(f"""#!/usr/bin/env bash
#SBATCH --job-name=emv_{cfg['name']}
#SBATCH --partition=b200
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=24G
#SBATCH --time={wall}
#SBATCH --gres=gpu:1
#SBATCH --output={LOG_DIR}/prod_{cfg['name']}_%j.log
#SBATCH --error={LOG_DIR}/prod_{cfg['name']}_%j.log

set -euo pipefail
CUDA_HOME="/apps/software/extern/cuda/12.8.1"
if [[ ! -x "${{CUDA_HOME}}/bin/nvcc" ]]; then
  CUDA_HOME="/usr/local/cuda-12.8"
fi
GCC_DIR="/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354"
export LD_LIBRARY_PATH="${{CUDA_HOME}}/lib64:${{GCC_DIR}}/lib64:${{LD_LIBRARY_PATH:-}}"

cd "{rdir}"
echo "=== Start {cfg['name']} ({group}) on $(hostname -s) job=${{SLURM_JOB_ID}} ==="
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
"{EXE}" -i "{ath}" -d "{rdir}" 2>&1 | tee "{rdir}/stdout.log"
echo "=== Completed {cfg['name']} ==="
""")
    return sbatch_p


def get_configs(mode: str, b1_p_grid: list[float] | None = None) -> list[tuple[str, dict]]:
    out: list[tuple[str, dict]] = []

    if mode in ("all", "A"):
        for nm, qom, pin, nl, nlat, tlim, wb, ff in (
            ("A0_q000", 0.00, 0.25, 7, 44, 34.0, False, True),
            ("A1_q050", 0.50, 0.25, 7, 44, 35.0, False, True),
            ("A2_q075", 0.75, 0.25, 7, 44, 36.0, False, True),
            ("A3_q090", 0.90, 0.25, 7, 44, 38.0, False, True),
            ("A4_q095", 0.95, 0.25, 7, 48, 42.0, False, True),
            ("A5_q098", 0.98, 0.25, 7, 48, 44.0, False, True),
            ("A6_q0995", 0.995, 0.25, 8, 48, 48.0, False, True),
            ("A7_q100_mp", 1.00, 0.00, 7, 44, 38.0, True, False),
            ("A8_q100_boost", 1.00, 0.35, 8, 48, 46.0, False, True),
        ):
            ff_r0 = 1.4 if qom <= 0.50 else (1.0 if qom <= 0.90 else 0.6)
            ff_cab = 0.20 if qom <= 0.90 else 0.10
            ff_t0 = 6.0 if qom <= 0.90 else 10.0
            a_exc = 0.08 if qom == 0.0 else 0.0
            frz_a = 0.05 if qom == 0.0 else (0.06 if qom <= 0.75 else (0.03 if qom <= 0.90 else 0.005))
            out.append(("A", {
                "name": nm,
                "init_mode": "single_cloud",
                "q_over_m": qom,
                "p_in": pin,
                "nx_root": 64,
                "num_levels": nl,
                "nlat": nlat,
                "tlim": tlim,
                "alpha_exc": a_exc,
                "freeze_alpha": frz_a,
                "freeze_chi": 0.0,
                "well_balanced_mp": wb,
                "fastflow": ff,
                "ff_r0": ff_r0,
                "ff_cab": ff_cab,
                "ff_t0": ff_t0,
                "r2_box": 1.0,
                "max_nmb_per_rank": 1536 if nl == 8 else 1024,
                "wall": "01:00:00" if nl == 8 else "00:30:00",
            }))

    if mode in ("all", "R"):
        out.append(("R", {
            "name": "R1_coarse",
            "init_mode": "single_cloud",
            "q_over_m": 0.95,
            "p_in": 0.25,
            "nx_root": 32,
            "num_levels": 7,
            "nlat": 32,
            "tlim": 42.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
            "r2_box": 1.0,
            "max_nmb_per_rank": 1024,
            "wall": "00:20:00",
        }))
        out.append(("R", {
            "name": "R3_fine",
            "init_mode": "single_cloud",
            "q_over_m": 0.95,
            "p_in": 0.25,
            "nx_root": 96,
            "num_levels": 7,
            "nlat": 64,
            "tlim": 42.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
            "r1_box": 1.33,
            "r2_box": 0.66,
            "max_nmb_per_rank": 1536,
            "wall": "01:00:00",
        }))
        out.append(("R", {
            "name": "R4_np_high",
            "init_mode": "single_cloud",
            "q_over_m": 0.95,
            "p_in": 0.25,
            "nx_root": 64,
            "num_levels": 7,
            "nlat": 68,
            "tlim": 42.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
            "r2_box": 1.0,
            "max_nmb_per_rank": 1024,
            "wall": "00:30:00",
        }))
        out.append(("R", {
            "name": "G1_mixed_slicing",
            "init_mode": "single_cloud",
            "q_over_m": 0.95,
            "p_in": 0.25,
            "nx_root": 64,
            "num_levels": 7,
            "nlat": 48,
            "tlim": 42.0,
            "ff_r0": 0.6,
            "ff_cab": 0.10,
            "ff_t0": 10.0,
            "r2_box": 1.0,
            "max_nmb_per_rank": 1024,
            "lapse_oplog": 1.0,
            "lapse_harmonic": 1.0,
            "wall": "00:30:00",
        }))

    if mode == "cal_b1":
        for pin2 in (0.15, 0.35, 0.55, 0.80):
            tag = f"B1_cal_p{int(round(pin2 * 100)):03d}"
            out.append(("B1_cal", {
                "name": tag,
                "init_mode": "two_shell_ku",
                "M1": 0.6, "R1": 2.0, "q_over_m_1": 0.0, "p_in_1": 0.20,
                "M2": 0.4, "R2_in": 4.5, "R2_out": 7.5, "q_over_m_2": 2.25,
                "p_in_2": pin2, "radius_0_rad": 3.5, "tlim": 42.0,
                "alpha_exc": 0.08, "freeze_alpha": 0.05, "freeze_chi": 0.0,
                "ff_r0": 1.4, "ff_cab": 0.20, "ff_t0": 6.0, "r2_box": 1.0,
                "max_nmb_per_rank": 1536, "wall": "00:22:00",
            }))

    if mode in ("all", "B1"):
        p_grid = b1_p_grid or [0.00, 1.15, 1.60]
        for idx, pin2 in enumerate(p_grid):
            tag = f"B1_{idx+1}_p{int(round(pin2 * 100)):03d}"
            out.append(("B1", {
                "name": tag,
                "init_mode": "two_shell_ku",
                "M1": 0.6, "R1": 2.0, "q_over_m_1": 0.0, "p_in_1": 0.20,
                "M2": 0.4, "R2_in": 4.5, "R2_out": 7.5, "q_over_m_2": 2.25,
                "p_in_2": pin2, "radius_0_rad": 3.5, "tlim": 42.0,
                "alpha_exc": 0.08, "freeze_alpha": 0.05, "freeze_chi": 0.0,
                "ff_r0": 1.4, "ff_cab": 0.20, "ff_t0": 6.0, "r2_box": 1.0,
                "max_nmb_per_rank": 1536, "wall": "00:22:00",
            }))

    if mode in ("cal_b2", "all", "B2"):
        # Calibrated stratified core-halo overcharged runs + uniform dispersal (Job 2419231)
        b2_specs = [
            ("B2_q103_shed", 0.70, 2.10, 2.15, 0.75, 0.25, True),
            ("B2_q110_shed", 0.70, 2.65, 2.15, 0.75, 0.25, True),
            ("B2_q120_shed", 0.70, 2.35, 1.85, 0.70, 0.25, True),
            ("B2_q140_disp", 1.40, 1.40, 2.15, 0.75, 0.20, False),
        ]
        for nm, qi, qo, rt, wt, pin, sl in b2_specs:
            cfg = {
                "name": nm,
                "init_mode": "single_cloud",
                "R_cloud": 4.0,
                "radius_0_rad": 4.0,
                "q_over_m": qi,
                "p_in": pin,
                "vel_rscale": 1.0,
                "tlim": 40.0,
                "alpha_exc": 0.0,
                "freeze_alpha": 0.08,
                "freeze_chi": 0.020,
                "fastflow": True,
                "ff_r0": 1.0,
                "ff_cab": 0.20,
                "ff_t0": 6.0,
                "r2_box": 1.0,
                "slice_2d": sl,
                "max_nmb_per_rank": 1024,
                "wall": "00:22:00",
            }
            if qo != qi:
                cfg["q_over_m_outer"] = qo
                cfg["r_trans"] = rt
                cfg["w_trans"] = wt
            out.append(("B2", cfg))

    if mode in ("all", "C"):
        for nm, tname, nl, lmax, tlim, r0, cab, ft0, r2b, r0rad, mnmb, wl in (
            ("C1_kn_mod", "C1_kn_mod.dat", 7, 8, 42.0, 1.4, 0.20, 6.0, 1.0, 3.5, 1024, "00:30:00"),
            ("C2_kn_near_ext", "C2_kn_near_ext.dat", 8, 8, 45.0, 0.6, 0.10, 10.0, 1.0, 3.5, 1536, "00:48:00"),
            ("C3_prolate", "C3_prolate.dat", 7, 10, 42.0, 1.0, 0.20, 6.0, 1.0, 4.5, 1536, "00:28:00"),
        ):
            out.append(("C", {
                "name": nm,
                "init_mode": "axisym_table",
                "table_file": str(DATA_DIR / tname),
                "num_levels": nl,
                "nlat": 48 if nl == 8 else 44,
                "tlim": tlim,
                "ff_lmax": lmax,
                "ff_r0": r0,
                "ff_cab": cab,
                "ff_t0": ft0,
                "r2_box": r2b,
                "weyl": True,
                "radius_0_rad": r0rad,
                "alpha_exc": 0.0,
                "freeze_alpha": 0.005 if nm == "C2_kn_near_ext" else (0.05 if nm == "C3_prolate" else 0.03),
                "freeze_chi": 0.015 if nm == "C3_prolate" else 0.0,
                "max_nmb_per_rank": mnmb,
                "wall": wl,
            }))

    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="all",
                    choices=["all", "A", "R", "B1", "B2", "C", "cal_b1", "cal_b2"])
    ap.add_argument("--b1-p-grid", default="",
                    help="Comma-separated p_in_2 list for B1 production")
    args = ap.parse_args()

    p_grid = [float(x) for x in args.b1_p_grid.split(",") if x.strip()] if args.b1_p_grid else None
    cfgs = get_configs(args.mode, p_grid)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    RUN_BASE.mkdir(parents=True, exist_ok=True)

    manifest = RUN_BASE / f"submit_{args.mode}.sh"
    lines = ["#!/usr/bin/env bash", "set -euo pipefail"]
    for grp, cfg in cfgs:
        sb = write_run(cfg, grp)
        lines.append(f'echo -n "{cfg["name"]}: "; sbatch "{sb}"')
        print(f"[{grp:6s}] wrote {sb}")
    manifest.write_text("\n".join(lines) + "\n")
    print(f"Manifest written: {manifest} ({len(cfgs)} runs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
