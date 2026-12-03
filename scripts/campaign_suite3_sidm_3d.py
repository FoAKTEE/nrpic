#!/usr/bin/env python3
"""Suite 3: 3D Randomized-IC Relativistic SIDM Gravothermal Collapse Campaign
across cross section sigma_sc/m in {0, 10, 40, 100, 300, 1500} M (+ velocity-dependent cutoff),
calibrating Binary Monte Carlo (coll_weights=nanbu, coll_energy=particle) against the
GPU-native Asymptotic-Preserving Max-Entropy Juttner Anderson-Witting operator (coll_mode=ap_aw).

Harvests:
  - campaigns/data/suite3_sidm_3d.json & .csv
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
    deduplicate_by_time,
    parse_athena_log,
    parse_horizon_summary,
    parse_nrpic_hst,
    parse_numeric_table,
    read_nrpsnap,
    write_json_and_csv,
)

SUITE_DIR = RUNS_ROOT / "suite3_sidm_3d"
SIDM_IC_DIR = IC_CACHE / "sidm_3d"


def render_sidm_deck(cfg: dict) -> str:
    name = cfg["name"]
    ic_stem = cfg["ic_stem"]
    meta = json.loads((SIDM_IC_DIR / f"{ic_stem}.json").read_text())
    nrp_path = SIDM_IC_DIR / f"{ic_stem}.nrp"
    prob = meta["athenak_problem"]

    prob_lines = [
        f"pgen_name  = {prob['pgen_name']}",
        f"ncomp      = {prob['ncomp']}",
        "comp0_type = table",
        f"comp0_file = {prob['comp0_file']}",
    ]
    for k in range(1, prob["ncomp"]):
        prob_lines.append(f"comp{k}_type  = {prob[f'comp{k}_type']}")
        prob_lines.append(f"comp{k}_mass  = {prob[f'comp{k}_mass']:.12f}")
        prob_lines.append(f"comp{k}_sigma = {prob[f'comp{k}_sigma']:.12f}")
        prob_lines.append(f"comp{k}_x1    = {prob[f'comp{k}_x1']:.12f}")
        prob_lines.append(f"comp{k}_x2    = {prob[f'comp{k}_x2']:.12f}")
        prob_lines.append(f"comp{k}_x3    = {prob[f'comp{k}_x3']:.12f}")
        if f"comp{k}_p1" in prob:
            prob_lines.append(f"comp{k}_p1    = {prob[f'comp{k}_p1']:.15e}")
            prob_lines.append(f"comp{k}_p2    = {prob[f'comp{k}_p2']:.15e}")
            prob_lines.append(f"comp{k}_p3    = {prob[f'comp{k}_p3']:.15e}")
    prob_lines.append(f"lapse      = {prob['lapse']}")
    prob_txt = "\n".join(prob_lines)

    sigma_m = float(cfg["sigma_m"])
    coll_op = cfg["coll_op"]
    cell_fac = 2 if cfg["np"] >= 1_000_000 else 4

    if sigma_m <= 0.0 or coll_op == "none":
        coll_txt = "collisions = false"
    else:
        sig_model = cfg.get("sigma_model", "constant")
        sig_w = cfg.get("sigma_w", 1.0)
        coll_txt = f"""collisions              = true
coll_mode               = {coll_op}
coll_sigma              = {sigma_m}
coll_sigma_model        = {sig_model}
coll_sigma_w            = {sig_w}
coll_weights            = nanbu
coll_energy             = particle
coll_budget             = true
coll_pmax               = 0.1
coll_cell_factor        = {cell_fac}
coll_hist_dcycle        = 2
coll_ap_conserve_number = true
coll_ap_h_theorem       = true"""

    return f"""<comment>
problem = Suite 3 3D Randomized-IC Relativistic SIDM Collapse ({name})

<job>
basename = {name}
rng_seed = {cfg['seed']}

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
num_levels          = 7
max_nmb_per_rank    = 896
ncycle_check        = 8
refinement_interval = 16

<amr_criterion0>
method = user

<z4c_amr>
method            = lohner
lohner_refine     = 0.35
lohner_derefine   = 0.04
lohner_eps        = 0.01
radius_0_rad      = 12.0
radius_0_reflevel = 4

<refined_region1>
level = 4
x1min = -12.0
x1max = 12.0
x2min = -12.0
x2max = 12.0
x3min = -12.0
x3max = 12.0

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.30
nlim       = -1
tlim       = {cfg.get('tlim', 120.0)}
ndiag      = 50

<z4c>
subcell_limit        = true
lapse_oplog          = 2.0
lapse_harmonicf      = 1.0
lapse_harmonic       = 0.0
lapse_advect         = 1.0
shift_Gamma          = 0.75
shift_eta            = 2.0
shift_advect         = 1.0
diss                 = 0.5
chi_div_floor        = 1.0e-5
damp_kappa1          = 0.02
damp_kappa2          = 0.0
nrad_wave_extraction = 2
extraction_radius_0  = 30.0
extraction_radius_1  = 50.0
extraction_nlev      = 8
waveform_dt          = 0.5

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
initial_radius_0        = 0.9
flow_iterations_0       = 600
flow_alpha_beta_const_0 = 0.5
hmean_tol_0             = 100.0
mass_tol_0              = 1.0e-5
start_time_0            = 10.0
stop_time_0             = 10000.0
diagnostics             = true
verbose                 = false

<particles>
particle_type           = nrpic
pusher                  = midpoint
metric                  = mesh
interp                  = bspline_itd_pcs
variational_itd         = true
picard_glrk             = true
picard_sweeps           = 2
deposit                 = true
deposit_shape           = pcs
deposit_adaptive        = false
deposit_min_level       = 4
deposit_max_level       = 31
nfilter                 = 0
filter_compensate       = false
source_density          = true
source_stage_lagrangian = true
tolerance               = 1.0e-8
max_iterations          = 50
alpha_exc               = 0.08
hist_dcycle             = 4
cstat_dcycle            = 16
snap_dt                 = 25.0
particle_file           = {nrp_path}
{coll_txt}

<problem>
{prob_txt}

<output1>
file_type = hst
dt        = 0.5
"""


def build_suite3_configs() -> list[dict]:
    cfgs: list[dict] = []

    # 3A. Primary Knudsen sweep at N_p = 200,000 (seed 20261202) across both AP-AW and Binary MC
    sweep_specs = [
        ("sidm0_s0", 0.0, ["none"]),
        ("sidm1_s10", 10.0, ["ap_aw", "binary"]),
        ("sidm2_s40", 40.0, ["ap_aw", "binary"]),
        ("sidm3_s100", 100.0, ["ap_aw", "binary"]),
        ("sidm4_s300", 300.0, ["ap_aw", "binary"]),
        ("sidm5_s1500", 1500.0, ["ap_aw"]),  # stiff Euler limit (unstiff AP-AW)
    ]
    for label, sig, ops in sweep_specs:
        for op in ops:
            cfgs.append({
                "name": f"{label}_{op}_triax_N200000_sd20261202",
                "sigma_m": sig,
                "coll_op": op,
                "ic_mode": "triax",
                "ic_stem": "sidm3d_yc0780_triax_N200000_s20261202",
                "seed": 20261202,
                "np": 200_000,
                "ngpu": 8,
                "tlim": 110.0,
            })

    # 3B. Multi-seed 3D ensemble (seeds 20261203, 20261204) at transitional & optimum sigma/m in {40, 100}
    for sig_lbl, sig in (("sidm2_s40", 40.0), ("sidm3_s100", 100.0)):
        for sd in (20261203, 20261204):
            cfgs.append({
                "name": f"{sig_lbl}_ap_aw_triax_N200000_sd{sd}",
                "sigma_m": sig,
                "coll_op": "ap_aw",
                "ic_mode": "triax",
                "ic_stem": f"sidm3d_yc0780_triax_N200000_s{sd}",
                "seed": sd,
                "np": 200_000,
                "ngpu": 8,
                "tlim": 110.0,
            })

    # 3C. Velocity-dependent dark matter self-interaction (SIDM-3v: cutoff sigma0=150M, w=0.35c)
    cfgs.append({
        "name": "sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202",
        "sigma_m": 150.0,
        "sigma_model": "cutoff",
        "sigma_w": 0.35,
        "coll_op": "binary",
        "ic_mode": "triax",
        "ic_stem": "sidm3d_yc0780_triax_N200000_s20261202",
        "seed": 20261202,
        "np": 200_000,
        "ngpu": 8,
        "tlim": 110.0,
    })

    # 3D. Flagship 1,000,000-particle 8-GPU runs across collisionless, gravothermal optimum, and Euler limits + Kerr spin
    for label, sig, op, ic_mode in (
        ("sidm0_s0", 0.0, "none", "triax"),
        ("sidm3_s100", 100.0, "ap_aw", "triax"),
        ("sidm3_s100_mc", 100.0, "binary", "triax"),
        ("sidm5_s1500", 1500.0, "ap_aw", "triax"),
        ("sidm3_s100_rot", 100.0, "ap_aw", "rot"),
    ):
        cfgs.append({
            "name": f"{label}_{ic_mode}_N1000000_sd20261202",
            "sigma_m": sig,
            "coll_op": op,
            "ic_mode": ic_mode,
            "ic_stem": f"sidm3d_yc0780_{ic_mode}_N1000000_s20261202",
            "seed": 20261202,
            "np": 1_000_000,
            "ngpu": 8,
            "tlim": 110.0,
        })

    return cfgs


def generate_suite3() -> Path:
    SUITE_DIR.mkdir(parents=True, exist_ok=True)
    SBATCH_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    cfgs = build_suite3_configs()
    cmds: list[str] = []
    for c in cfgs:
        rdir = SUITE_DIR / c["name"]
        rdir.mkdir(parents=True, exist_ok=True)
        ath = rdir / f"{c['name']}.athinput"
        ath.write_text(render_sidm_deck(c))
        (rdir / "config.json").write_text(json.dumps(c, indent=2))
        cmds.append(
            f'if [[ ! -f "{rdir}/.done" ]]; then\n'
            f'  echo "=== [$(date -Is)] Running {c["name"]} (sigma/m={c["sigma_m"]}, op={c["coll_op"]}, np={c["np"]}) ==="\n'
            f'  "{MPIRUN_B200}" 8 "{rdir}" "{EXE_B200}" -i "{ath}" && touch "{rdir}/.done"\n'
            f'fi'
        )

    sbatch_path = SBATCH_DIR / "suite3_sidm_3d.sbatch"
    log_path = SUITE_DIR / "slurm_suite3_%j.log"
    sbatch_path.write_text(
        f"""#!/usr/bin/env bash
#SBATCH --job-name=var_s3_sidm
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
echo "=== Suite 3 3D Randomized-IC SIDM Collapse started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="

{chr(10).join(cmds)}

echo "=== Suite 3 ALL RUNS COMPLETED ==="
"""
    )
    (MANIFESTS_DIR / "suite3_sidm_3d_manifest.json").write_text(json.dumps(cfgs, indent=2))
    print(f"Generated {len(cfgs)} Suite 3 configs -> {sbatch_path}")
    return sbatch_path


def harvest_suite3() -> None:
    cfgs = build_suite3_configs()
    rows: list[dict] = []
    time_series: dict[str, dict] = {}

    for c in cfgs:
        rdir = SUITE_DIR / c["name"]
        if not rdir.exists():
            continue
        log_info = parse_athena_log(rdir / "stdout.log")
        hst = parse_nrpic_hst(rdir / f"{c['name']}.nrpic.hst")
        ah0 = parse_horizon_summary(rdir, c["name"], 0)

        rec: dict = {
            "name": c["name"],
            "sigma_m": c["sigma_m"],
            "knudsen_c_approx": (100.0 / c["sigma_m"]) if c["sigma_m"] > 0 else float("inf"),
            "coll_op": c["coll_op"],
            "sigma_model": c.get("sigma_model", "constant"),
            "ic_mode": c["ic_mode"],
            "seed": c["seed"],
            "np": c["np"],
            "completed": log_info["completed"],
            "exit_code": log_info.get("exit_code"),
            "throat_blowup_explicit_mc": (log_info.get("exit_code") == 3),
            "wall_s": log_info.get("wall_s"),
        }

        ts: dict = {}
        if hst:
            rec["t_end"] = float(hst["time"][-1])
            rec["alpha_c_init"] = float(hst["alpha_probe"][0])
            rec["alpha_c_min"] = float(np.min(hst["alpha_probe"]))
            rec["alpha_c_end"] = float(hst["alpha_probe"][-1])
            rec["alpha_min_end"] = float(hst["alpha_min"][-1])
            rec["E_c_ratio_max"] = float(np.max(hst["E_probe"]) / max(hst["E_probe"][0], 1.0e-30))
            rec["M0_excised_end"] = float(hst["mass_excised"][-1])
            # Also record total particle count & mass excised if final guard line had higher excision
            raw_Cols, raw_hst = parse_numeric_table(rdir / f"{c['name']}.nrpic.hst")
            if raw_hst.size > 0 and raw_hst.shape[1] > 17 and np.isfinite(raw_hst[-1, 17]):
                rec["M0_excised_guard_end"] = float(max(rec["M0_excised_end"], raw_hst[-1, 17]))
            else:
                rec["M0_excised_guard_end"] = rec["M0_excised_end"]

            stride = max(1, len(hst["time"]) // 250)
            ts["time"] = hst["time"][::stride].tolist()
            ts["alpha_c"] = hst["alpha_probe"][::stride].tolist()
            ts["alpha_min"] = hst["alpha_min"][::stride].tolist()
            ts["E_c"] = hst["E_probe"][::stride].tolist()

        # Parse collision history (.coll.hst): entropy production H-theorem & 4-momentum conservation
        coll_p = rdir / f"{c['name']}.coll.hst"
        if coll_p.exists():
            ccols, carr = parse_numeric_table(coll_p)
            if carr.size > 0:
                carr = deduplicate_by_time(carr, time_col=0)
                carr = carr[np.all(np.isfinite(carr), axis=1)]
                if carr.size > 0:
                    # Exclude clamped n_sub >= 1000 throat-abort cycle when reporting pre-abort physical conservation
                    pre_abort = carr[carr[:, 10] < 999] if carr.shape[1] > 10 else carr
                    if pre_abort.size == 0:
                        pre_abort = carr
                    rec["total_collisions"] = float(np.sum(pre_abort[:, 6])) if pre_abort.shape[1] > 6 else 0.0
                    rec["max_dx_over_mfp"] = float(np.max(pre_abort[:, 14])) if pre_abort.shape[1] > 14 else 0.0
                    # Pre-horizon / pre-excision conservation (n_excised == 0 -> all N_p active)
                    pre_exc = pre_abort[pre_abort[:, 2] >= 0.999 * pre_abort[0, 2]] if pre_abort.shape[1] > 2 else pre_abort
                    if pre_exc.size == 0:
                        pre_exc = pre_abort
                    if pre_abort.shape[1] >= 25:
                        rec["max_pair_abs_dE_pre_ah"] = float(np.max(pre_exc[:, 23]))
                        rec["max_pair_abs_dP_pre_ah"] = float(np.max(pre_exc[:, 24]))
                        rec["max_pair_abs_dE"] = float(np.max(pre_abort[:, 23]))
                        rec["max_pair_abs_dP"] = float(np.max(pre_abort[:, 24]))
                    if pre_abort.shape[1] >= 33:
                        rec["max_canonical_abs_dH_pre_ah"] = float(np.max(np.abs(pre_exc[:, 32])))
                        rec["max_canonical_abs_dH"] = float(np.max(np.abs(pre_abort[:, 32])))
                    # AP Max-Entropy AW extra 5 columns at the end: n_ap_cells, sum_dS, min_dS, max_rel_dE, max_rel_dP
                    if pre_abort.shape[1] >= 41:
                        dS_step = pre_abort[:, -4]
                        min_dS_step = pre_abort[:, -3]
                        rel_dE_step = pre_abort[:, -2]
                        rel_dP_step = pre_abort[:, -1]
                        rec["cum_entropy_dS"] = float(np.sum(dS_step))
                        rec["min_cell_dS"] = float(np.min(min_dS_step))
                        rec["h_theorem_violations"] = int(np.sum(min_dS_step < -1.0e-13))
                        rec["ap_max_rel_dE"] = float(np.max(rel_dE_step))
                        rec["ap_max_rel_dP"] = float(np.max(rel_dP_step))
                        c_stride = max(1, len(pre_abort) // 250)
                        ts["coll_time"] = pre_abort[::c_stride, 0].tolist()
                        ts["cum_dS"] = np.cumsum(dS_step)[::c_stride].tolist()
                        ts["min_dS"] = min_dS_step[::c_stride].tolist()

        # Parse particle snapshots for 3D triaxial sphericalization (b/a, c/a), quantiles r10..r90, and anisotropy
        snaps = sorted(rdir.glob(f"{c['name']}.part.*.bin"))
        if snaps:
            snap_metrics = [compute_snapshot_morphometrics(read_nrpsnap(sp)) for sp in snaps]
            snap_metrics = [m for m in snap_metrics if m]
            if snap_metrics:
                rec["r10_init"] = snap_metrics[0]["r10"]
                rec["r10_min"] = min(m["r10"] for m in snap_metrics)
                rec["r50_init"] = snap_metrics[0]["r50"]
                rec["r50_end"] = snap_metrics[-1]["r50"]
                rec["b_over_a_init"] = snap_metrics[0]["b_over_a_r50"]
                rec["b_over_a_end"] = snap_metrics[-1]["b_over_a_r50"]
                rec["c_over_a_init"] = snap_metrics[0]["c_over_a_r50"]
                rec["c_over_a_end"] = snap_metrics[-1]["c_over_a_r50"]
                rec["beta_anis_end"] = snap_metrics[-1]["beta_anis_r90"]
                ts["snap_time"] = [m["time"] for m in snap_metrics]
                ts["r10"] = [m["r10"] for m in snap_metrics]
                ts["r50"] = [m["r50"] for m in snap_metrics]
                ts["r90"] = [m["r90"] for m in snap_metrics]
                ts["rho_core_r10"] = [m["rho_core_r10"] for m in snap_metrics]
                ts["b_over_a"] = [m["b_over_a_r50"] for m in snap_metrics]
                ts["c_over_a"] = [m["c_over_a_r50"] for m in snap_metrics]
                ts["beta_anis"] = [m["beta_anis_r90"] for m in snap_metrics]

        if ah0 and "time" in ah0 and len(ah0["time"]) > 0:
            rec["ah_formed"] = True
            rec["t_bh"] = float(ah0["time"][0])
            if "M_irr" in ah0:
                rec["M_irr_final"] = float(ah0["M_irr"][-1])
            if "M_chr" in ah0:
                rec["M_chr_final"] = float(ah0["M_chr"][-1])
            if "S" in ah0:
                rec["S_ah_final"] = float(ah0["S"][-1])
            if "chi" in ah0:
                rec["chi_ah_final"] = float(ah0["chi"][-1])
                rec["a_star_final"] = float(ah0["chi"][-1])
                ts["ah_time"] = ah0["time"].tolist()
                ts["ah_M_chr"] = ah0["M_chr"].tolist()
                ts["ah_M_irr"] = ah0["M_irr"].tolist()
                ts["ah_a_star"] = ah0["chi"].tolist()
        else:
            rec["ah_formed"] = False
            rec["t_bh"] = None
            rec["M_irr_final"] = None
            rec["M_chr_final"] = None
            rec["S_ah_final"] = None
            rec["chi_ah_final"] = None
            rec["a_star_final"] = None

        if ts:
            time_series[c["name"]] = ts
        rows.append(rec)

    write_json_and_csv(
        DATA_DIR / "suite3_sidm_3d.json",
        DATA_DIR / "suite3_sidm_3d.csv",
        {"suite": "suite3_sidm_3d", "runs": rows, "time_series": time_series},
        rows,
    )
    print(f"Harvested {len(rows)} Suite 3 SIDM-3D runs -> {DATA_DIR / 'suite3_sidm_3d.json'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["generate", "harvest"])
    args = ap.parse_args()
    if args.action == "generate":
        generate_suite3()
    else:
        harvest_suite3()


if __name__ == "__main__":
    main()
