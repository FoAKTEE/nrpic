#!/usr/bin/env python3
"""Suite 1: 8x NVIDIA B200 Throughput Scaling (Strong, Weak, Particle-Count 1e5..2e6)
and 1-GPU vs 8-GPU MPI Parity Campaign.

Generates .athinput decks and Slurm sbatch script on gb211, and harvests metrics into:
  - campaigns/data/suite1_gpu_scaling.json
  - campaigns/data/suite1_gpu_scaling.csv
  - campaigns/data/suite1_mpi_parity.json
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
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
    parse_athena_log,
    parse_nrpic_hst,
    parse_z4c_hst,
    read_nrpsnap,
    write_json_and_csv,
)

SUITE_DIR = RUNS_ROOT / "suite1_scaling"


def solver_mode_blocks(mode: str, extra_opts: dict | None = None) -> tuple[str, str, str]:
    """Return (<z4c_extra>, <maxwell_block>, <particles_extra>) for each solver mode."""
    extra_opts = extra_opts or {}
    z4c_extra = extra_opts.get("z4c_extra", "")
    maxwell_block = ""
    if mode == "wu_most_std":
        part_extra = """pusher               = midpoint
interp               = hermite
deposit_shape        = cic
nfilter              = 2
filter_compensate    = true
source_stage_lagrangian = false"""
    elif mode == "var_nrpic":
        # Variational adjoint B-spline ITD (R = P^T) + stage-consistent coupling
        part_extra = extra_opts.get(
            "var_nrpic_particles",
            """pusher               = midpoint
interp               = bspline_itd_pcs
variational_itd      = true
picard_glrk          = true
picard_sweeps        = 2
deposit_shape        = pcs
nfilter              = 0
filter_compensate    = false
source_stage_lagrangian = true""",
        )
    elif mode == "var_sidm":
        part_extra = extra_opts.get(
            "var_sidm_particles",
            """pusher               = midpoint
interp               = bspline_itd_pcs
variational_itd      = true
deposit_shape        = pcs
nfilter              = 0
filter_compensate    = false
source_stage_lagrangian = true
collisions           = true
coll_mode            = ap_aw
coll_sigma           = 100.0
coll_cell_factor     = 2
coll_weights         = nanbu
coll_energy          = particle
coll_budget          = true""",
        )
    elif mode == "var_emv_dec":
        maxwell_block = """
<maxwell>
couple           = true
evolve           = true
dec_staggered    = true
dec_project_init = true
fd_order         = 4
diss             = 0.05
clean_e          = false
clean_b          = false
use_lie_shift    = true
sommerfeld       = true
dt_lightspeed    = true
hist_dcycle      = 10
"""
        part_extra = extra_opts.get(
            "var_emv_particles",
            """pusher               = midpoint
emv                  = true
emv_pusher           = gl4
emv_interp           = bspline_itd_pcs
interp               = bspline_itd_pcs
variational_itd      = true
emv_deposit          = esirkepov
emv_deposit_current  = true
emv_stage_deposit    = true
emv_stage_esirkepov  = true
emv_tetrad           = true
q_over_m             = 0.30
deposit_shape        = pcs
nfilter              = 0
source_stage_lagrangian = true""",
        )
    else:
        raise ValueError(f"Unknown solver mode: {mode}")
    return z4c_extra, maxwell_block, part_extra


def render_scaling_deck(cfg: dict, var_overrides: dict | None = None) -> str:
    name = cfg["name"]
    nx1, nx2, nx3 = cfg["nx_root"]
    mb1, mb2, mb3 = cfg.get("mb_nx", (32, 32, 32))
    L = cfg.get("domain_half", 128.0)
    smr_levels = cfg.get("smr_levels", 3)
    nlim = cfg.get("nlim", 50)
    ic_stem = cfg["ic_stem"]
    nrp_path = IC_CACHE / "scaling" / f"{ic_stem}.nrp"
    tab_path = IC_CACHE / "scaling" / f"{ic_stem}.tab"
    snap_dt = cfg.get("snap_dt", -1.0)
    traj_dcycle = cfg.get("traj_dcycle", 0)
    traj_ntrack = cfg.get("traj_ntrack", 0)

    z4c_extra, maxwell_block, part_extra = solver_mode_blocks(cfg["mode"], var_overrides)

    smr_txt = ""
    if smr_levels >= 2:
        smr_txt += """
<refined_region1>
level = 1
x1min = -64.0
x1max = 64.0
x2min = -64.0
x2max = 64.0
x3min = -64.0
x3max = 64.0
"""
    if smr_levels >= 3:
        smr_txt += """
<refined_region2>
level = 2
x1min = -32.0
x1max = 32.0
x2min = -32.0
x2max = 32.0
x3min = -32.0
x3max = 32.0
"""

    ref_mode = "static" if smr_levels >= 2 else "none"
    num_levels_line = f"num_levels = {smr_levels}" if smr_levels >= 2 else ""

    return f"""<comment>
problem = Suite 1 8-GPU scaling & MPI parity ({name})

<job>
basename = {name}
rng_seed = 20261202

<mesh>
nghost = 4
nx1    = {nx1}
x1min  = {-L}
x1max  = {L}
ix1_bc = outflow
ox1_bc = outflow
nx2    = {nx2}
x2min  = {-L}
x2max  = {L}
ix2_bc = outflow
ox2_bc = outflow
nx3    = {nx3}
x3min  = {-L}
x3max  = {L}
ix3_bc = outflow
ox3_bc = outflow

<meshblock>
nx1 = {mb1}
nx2 = {mb2}
nx3 = {mb3}

<mesh_refinement>
refinement       = {ref_mode}
{num_levels_line}
max_nmb_per_rank = 2048
{smr_txt}
<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = {nlim}
tlim       = 1000.0
ndiag      = 10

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
{z4c_extra}
{maxwell_block}
<particles>
particle_type     = nrpic
metric            = mesh
tolerance         = 1.0e-9
max_iterations    = 50
deposit           = true
deposit_adaptive  = false
deposit_min_level = 0
deposit_max_level = 31
source_density    = true
alpha_exc         = 0.1
hist_dcycle       = 1
cstat_dcycle      = 5
traj_dcycle       = {traj_dcycle}
traj_ntrack       = {traj_ntrack}
snap_dt           = {snap_dt}
particle_file     = {nrp_path}
{part_extra}

<problem>
pgen_name  = nrpic_cf
ncomp      = 1
comp0_type = table
comp0_file = {tab_path}
lapse      = table

<output1>
file_type = hst
dt        = 0.1
"""


def build_suite1_configs(include_var_modes: bool = True) -> list[dict]:
    cfgs: list[dict] = []
    modes = ["wu_most_std"]
    if include_var_modes:
        modes.extend(["var_nrpic", "var_sidm", "var_emv_dec"])

    # 1A. Strong scaling at N_p = 1,000,000 across N_GPU in {1, 2, 4, 8}
    for mode in ("wu_most_std", "var_nrpic") if include_var_modes else ("wu_most_std",):
        for ngpu in (1, 2, 4, 8):
            cfgs.append({
                "name": f"strong_{mode}_N1000000_G{ngpu}",
                "kind": "strong_scaling",
                "mode": mode,
                "ngpu": ngpu,
                "np": 1_000_000,
                "ic_stem": "st_yc0819_mc_N1000000_s1",
                "nx_root": (128, 128, 128),
                "mb_nx": (32, 32, 32),
                "smr_levels": 3,
                "nlim": 40,
                "traj_dcycle": 10 if ngpu in (1, 8) else 0,
                "traj_ntrack": 64 if ngpu in (1, 8) else 0,
                "snap_dt": 100.0 if ngpu in (1, 8) else -1.0,
            })

    # 1B. Weak scaling (250k particles/GPU & proportional root MeshBlocks, uniform/SMR)
    weak_specs = [
        (1, 250_000, (64, 64, 64), (16, 16, 16), "st_yc0819_mc_N250000_s1"),
        (2, 500_000, (128, 64, 64), (16, 16, 16), "st_yc0819_mc_N500000_s1"),
        (4, 1_000_000, (128, 128, 64), (16, 16, 16), "st_yc0819_mc_N1000000_s1"),
        (8, 2_000_000, (128, 128, 128), (16, 16, 16), "st_yc0819_mc_N2000000_s1"),
    ]
    for mode in ("wu_most_std", "var_nrpic") if include_var_modes else ("wu_most_std",):
        for ngpu, np_cnt, nx_r, mb_r, stem in weak_specs:
            cfgs.append({
                "name": f"weak_{mode}_N{np_cnt}_G{ngpu}",
                "kind": "weak_scaling",
                "mode": mode,
                "ngpu": ngpu,
                "np": np_cnt,
                "ic_stem": stem,
                "nx_root": nx_r,
                "mb_nx": mb_r,
                "smr_levels": 1,
                "nlim": 40,
            })

    # 1C. Particle-count scaling on 8 B200 GPUs: N_p in {1e5, 2.5e5, 5e5, 1e6, 2e6}
    for mode in modes:
        for np_cnt in (100_000, 250_000, 500_000, 1_000_000, 2_000_000):
            # Avoid duplicating exact strong_mode_N1000000_G8 run
            if np_cnt == 1_000_000 and mode in ("wu_most_std", "var_nrpic"):
                continue
            cfgs.append({
                "name": f"pscale_{mode}_N{np_cnt}_G8",
                "kind": "particle_scaling",
                "mode": mode,
                "ngpu": 8,
                "np": np_cnt,
                "ic_stem": f"st_yc0819_mc_N{np_cnt}_s1",
                "nx_root": (128, 128, 128),
                "mb_nx": (32, 32, 32),
                "smr_levels": 3,
                "nlim": 40,
            })

    # 1D. Dedicated 1-GPU vs 8-GPU MPI parity run at N_p = 100,000 (fast snapshot + traj check)
    for mode in ("wu_most_std", "var_nrpic") if include_var_modes else ("wu_most_std",):
        for ngpu in (1, 8):
            cfgs.append({
                "name": f"parity_{mode}_N100000_G{ngpu}",
                "kind": "mpi_parity",
                "mode": mode,
                "ngpu": ngpu,
                "np": 100_000,
                "ic_stem": "st_yc0819_mc_N100000_s1",
                "nx_root": (64, 64, 64),
                "mb_nx": (16, 16, 16),
                "smr_levels": 2,
                "nlim": 25,
                "traj_dcycle": 1,
                "traj_ntrack": 100,
                "snap_dt": 0.5,
            })

    return cfgs


def generate_suite1(include_var_modes: bool = True, var_overrides_json: Path | None = None) -> Path:
    SUITE_DIR.mkdir(parents=True, exist_ok=True)
    SBATCH_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    var_overrides = {}
    if var_overrides_json and var_overrides_json.exists():
        var_overrides = json.loads(var_overrides_json.read_text())

    cfgs = build_suite1_configs(include_var_modes=include_var_modes)
    cmds = []
    for c in cfgs:
        rdir = SUITE_DIR / c["name"]
        rdir.mkdir(parents=True, exist_ok=True)
        ath = rdir / f"{c['name']}.athinput"
        ath.write_text(render_scaling_deck(c, var_overrides))
        (rdir / "config.json").write_text(json.dumps(c, indent=2))
        cmds.append(
            f'if [[ ! -f "{rdir}/.done" ]]; then\n'
            f'  echo "=== [$(date -Is)] Running {c["name"]} (ngpu={c["ngpu"]}, np={c["np"]}) ==="\n'
            f'  "{MPIRUN_B200}" {c["ngpu"]} "{rdir}" "{EXE_B200}" -i "{ath}" && touch "{rdir}/.done"\n'
            f'fi'
        )

    tag = "full" if include_var_modes else "baseline"
    sbatch_path = SBATCH_DIR / f"suite1_scaling_{tag}.sbatch"
    log_path = SUITE_DIR / f"slurm_suite1_{tag}_%j.log"
    sbatch_path.write_text(
        f"""#!/usr/bin/env bash
#SBATCH --job-name=var_s1_{tag}
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=02:00:00
#SBATCH --output={log_path}
#SBATCH --error={log_path}

set -euo pipefail
echo "=== Suite 1 ({tag}) started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="
nvidia-smi -L

{chr(10).join(cmds)}

echo "=== Suite 1 ({tag}) ALL RUNS COMPLETED ==="
"""
    )
    (MANIFESTS_DIR / f"suite1_{tag}_manifest.json").write_text(json.dumps(cfgs, indent=2))
    print(f"Generated {len(cfgs)} Suite 1 configs -> {sbatch_path}")
    return sbatch_path


def compare_mpi_parity_pair(dir1: Path, dir8: Path, base1: str, base8: str) -> dict:
    """Compare 1-GPU and 8-GPU outputs (.nrpic.hst, .z4c.user.hst, .traj.bin, .part.*.bin)."""
    h1 = parse_nrpic_hst(dir1 / f"{base1}.nrpic.hst")
    h8 = parse_nrpic_hst(dir8 / f"{base8}.nrpic.hst")
    res: dict = {"base1": base1, "base8": base8, "valid": False}
    if not h1 or not h8:
        return res
    n = min(len(h1["time"]), len(h8["time"]))
    if n == 0:
        return res

    res["valid"] = True
    res["n_common_steps"] = int(n)
    res["max_time_diff"] = float(np.max(np.abs(h1["time"][:n] - h8["time"][:n])))
    for key in ("sum_m", "sum_mW", "int_E", "alpha_probe", "alpha_min"):
        if key in h1 and key in h8:
            denom = np.maximum(np.abs(h1[key][:n]), 1.0e-30)
            res[f"max_rel_diff_{key}"] = float(np.max(np.abs(h1[key][:n] - h8[key][:n]) / denom))

    # Deposit conservation identity defect on 8 ranks: |int_E - sum_mW| / sum_mW
    if "int_E" in h8 and "sum_mW" in h8:
        res["g8_conservation_identity_rel_defect"] = float(
            np.max(np.abs(h8["int_E"] - h8["sum_mW"]) / np.maximum(np.abs(h8["sum_mW"]), 1.0e-30))
        )

    # Trajectory comparison
    t1_p = dir1 / f"{base1}.traj.bin"
    t8_p = dir8 / f"{base8}.traj.bin"
    if t1_p.exists() and t8_p.exists():
        a1 = np.frombuffer(t1_p.read_bytes(), dtype="<f8").reshape(-1, 8)
        a8 = np.frombuffer(t8_p.read_bytes(), dtype="<f8").reshape(-1, 8)
        m = min(len(a1), len(a8))
        if m > 0:
            res["max_traj_pos_diff"] = float(np.max(np.abs(a1[:m, 2:5] - a8[:m, 2:5])))
            res["max_traj_mom_diff"] = float(np.max(np.abs(a1[:m, 5:8] - a8[:m, 5:8])))

    # Snapshot comparison (last common snapshot)
    snaps1 = sorted(dir1.glob(f"{base1}.part.*.bin"))
    snaps8 = sorted(dir8.glob(f"{base8}.part.*.bin"))
    if snaps1 and snaps8:
        s1 = read_nrpsnap(snaps1[-1])
        s8 = read_nrpsnap(snaps8[-1])
        if s1["N"] == s8["N"] and np.array_equal(s1["tags"], s8["tags"]):
            res["snap_time"] = s1["time"]
            res["max_snap_pos_diff"] = float(np.max(np.abs(s1["x"] - s8["x"])))
            res["max_snap_mom_diff"] = float(np.max(np.abs(s1["u"] - s8["u"])))
    return res


def harvest_suite1() -> None:
    cfgs = build_suite1_configs(include_var_modes=True)
    rows: list[dict] = []
    by_name: dict[str, dict] = {}

    for c in cfgs:
        rdir = SUITE_DIR / c["name"]
        if not rdir.exists():
            continue
        log_info = parse_athena_log(rdir / "stdout.log")
        hst = parse_nrpic_hst(rdir / f"{c['name']}.nrpic.hst")
        nmb = int(hst["nmb"][-1]) if "nmb" in hst and len(hst["nmb"]) > 0 else None
        cycles = log_info.get("cycles_completed") or (int(hst["cycle"][-1]) if "cycle" in hst and len(hst["cycle"]) > 0 else 0)
        cpu_s = log_info.get("cpu_time_used_s") or log_info.get("wall_s")
        step_s = (cpu_s / cycles) if (cpu_s and cycles and cycles > 0) else None
        part_per_s = (c["np"] * cycles / cpu_s) if (cpu_s and cycles and cycles > 0) else None

        rec = {
            "name": c["name"],
            "kind": c["kind"],
            "mode": c["mode"],
            "ngpu": c["ngpu"],
            "n_ranks": c["ngpu"],
            "np": c["np"],
            "n_particles": c["np"],
            "nmb": nmb,
            "cycles": cycles,
            "completed": log_info["completed"],
            "evolution_s": cpu_s,
            "total_wall_s": log_info.get("wall_s"),
            "step_wall_s": step_s,
            "zone_cycles_per_s": log_info.get("zone_cycles_per_s"),
            "particle_steps_per_s": part_per_s,
            "peak_gpu_mem_mib": log_info.get("peak_gpu_mem_mib"),
            "mean_gpu_util_pct": log_info.get("mean_gpu_util_pct"),
        }
        rows.append(rec)
        by_name[c["name"]] = rec

    # Compute dimensionless strong/weak speedups & efficiencies
    for r in rows:
        if r["kind"] == "strong_scaling":
            base = by_name.get(f"strong_{r['mode']}_N1000000_G1")
            if base and base.get("step_wall_s") and r.get("step_wall_s"):
                sp = base["step_wall_s"] / r["step_wall_s"]
                r["speedup"] = sp
                r["parallel_efficiency"] = sp / r["ngpu"]
            elif r["ngpu"] == 1 and r.get("step_wall_s"):
                r["speedup"] = 1.0
                r["parallel_efficiency"] = 1.0
        elif r["kind"] == "weak_scaling":
            base = by_name.get(f"weak_{r['mode']}_N250000_G1")
            if base and base.get("step_wall_s") and r.get("step_wall_s"):
                eff = base["step_wall_s"] / r["step_wall_s"]
                r["weak_efficiency"] = eff
                r["scaled_speedup"] = eff * r["ngpu"]

    # Also cross-link strong G8 run into particle_scaling summary for convenience
    for mode in ("wu_most_std", "var_nrpic"):
        st8 = by_name.get(f"strong_{mode}_N1000000_G8")
        if st8:
            dup = dict(st8)
            dup["kind"] = "particle_scaling_link"
            rows.append(dup)

    ref_ps = by_name.get("pscale_wu_most_std_N100000_G8")
    ref_rate = ref_ps.get("particle_steps_per_s") if ref_ps else None
    if ref_rate and ref_rate > 0:
        for r in rows:
            if r.get("particle_steps_per_s"):
                r["rel_particle_throughput"] = r["particle_steps_per_s"] / ref_rate

    parity_checks = {}
    for mode in ("wu_most_std", "var_nrpic"):
        for stem, np_cnt in (("parity", 100_000), ("strong", 1_000_000)):
            b1 = f"{stem}_{mode}_N{np_cnt}_G1"
            b8 = f"{stem}_{mode}_N{np_cnt}_G8"
            if (SUITE_DIR / b1).exists() and (SUITE_DIR / b8).exists():
                parity_checks[f"{stem}_{mode}_N{np_cnt}"] = compare_mpi_parity_pair(
                    SUITE_DIR / b1, SUITE_DIR / b8, b1, b8
                )

    payload = {
        "suite": "suite1_gpu_scaling",
        "n_runs_harvested": len(rows),
        "runs": rows,
        "mpi_parity": parity_checks,
    }
    write_json_and_csv(
        DATA_DIR / "suite1_gpu_scaling.json",
        DATA_DIR / "suite1_gpu_scaling.csv",
        payload,
        rows,
    )
    (DATA_DIR / "suite1_mpi_parity.json").write_text(json.dumps(parity_checks, indent=2))
    print(f"Harvested {len(rows)} Suite 1 runs -> {DATA_DIR / 'suite1_gpu_scaling.json'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["generate", "harvest"])
    ap.add_argument("--baseline-only", action="store_true")
    ap.add_argument("--var-overrides", type=Path, default=None)
    args = ap.parse_args()

    if args.action == "generate":
        generate_suite1(include_var_modes=not args.baseline_only, var_overrides_json=args.var_overrides)
    else:
        harvest_suite1()


if __name__ == "__main__":
    main()
