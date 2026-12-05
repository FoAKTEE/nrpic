#!/usr/bin/env bash
#SBATCH --job-name=emri_sink_st
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=8
#SBATCH --mem=256G
#SBATCH --gres=gpu:4
#SBATCH --time=16:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/slurm_sink_study_Q1e3_Q1e4_r10_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/slurm_sink_study_Q1e3_Q1e4_r10_%j.log

set -euo pipefail
echo "=== sink_study_Q1e3_Q1e4_r10 (4-GPU vacant lanes 0,1,4,5; 12 sink convergence runs, 150 orbits) started on $(hostname -s) job=${SLURM_JOB_ID:-none} ==="

run_case_1gpu() {
  local gid="$1"
  local rdir="$2"
  local inp="$3"
  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi
  local latest_rst
  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)
  if [[ -n "${latest_rst}" ]]; then
    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"
    SINGLE_GPU_ID="${gid}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 1 "${rdir}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -r "${latest_rst}" -t 14:00:00
  else
    echo "[GPU ${gid}] Starting ${rdir} fresh"
    SINGLE_GPU_ID="${gid}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 1 "${rdir}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -i "${inp}" -t 14:00:00
  fi
  if grep -qE "Terminating on time limit|Terminating because simulation time reached tlim" "${rdir}/stdout.log" 2>/dev/null; then
    touch "${rdir}/.done"
    echo "[GPU ${gid}] Completed ${rdir}"
  fi
}

run_lane_0() {
  run_case_1gpu 0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK01_Q1000_r05_g05_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK01_Q1000_r05_g05_M16/SK01_Q1000_r05_g05_M16.athinput"
  run_case_1gpu 0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK05_Q1000_r025_g5_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK05_Q1000_r025_g5_M16/SK05_Q1000_r025_g5_M16.athinput"
  run_case_1gpu 0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK09_Q1000_nosink_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK09_Q1000_nosink_M16/SK09_Q1000_nosink_M16.athinput"
}

run_lane_1() {
  run_case_1gpu 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK02_Q1000_r05_g5_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK02_Q1000_r05_g5_M16/SK02_Q1000_r05_g5_M16.athinput"
  run_case_1gpu 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK06_Q1000_r025_g20_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK06_Q1000_r025_g20_M32/SK06_Q1000_r025_g20_M32.athinput"
  run_case_1gpu 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK11_Q1e4_r05_g5_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK11_Q1e4_r05_g5_M32/SK11_Q1e4_r05_g5_M32.athinput"
}

run_lane_4() {
  run_case_1gpu 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK03_Q1000_r05_g20_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK03_Q1000_r05_g20_M16/SK03_Q1000_r05_g20_M16.athinput"
  run_case_1gpu 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK07_Q1e4_r05_g05_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK07_Q1e4_r05_g05_M16/SK07_Q1e4_r05_g05_M16.athinput"
  run_case_1gpu 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK10_Q1e4_nosink_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK10_Q1e4_nosink_M16/SK10_Q1e4_nosink_M16.athinput"
}

run_lane_5() {
  run_case_1gpu 5 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK04_Q1e4_r05_g5_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK04_Q1e4_r05_g5_M16/SK04_Q1e4_r05_g5_M16.athinput"
  run_case_1gpu 5 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK08_Q1e4_r05_g20_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK08_Q1e4_r05_g20_M16/SK08_Q1e4_r05_g20_M16.athinput"
  run_case_1gpu 5 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK12_Q1e4_r025_g5_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_study_Q1e3_Q1e4_r10/SK12_Q1e4_r025_g5_M32/SK12_Q1e4_r025_g5_M32.athinput"
}

pids=()
run_lane_0 & pids+=("$!")
run_lane_1 & pids+=("$!")
run_lane_4 & pids+=("$!")
run_lane_5 & pids+=("$!")
fail=0
for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done
if [[ "${fail}" -ne 0 ]]; then echo "One or more sink study runs exited non-zero" >&2; exit 1; fi
echo "=== sink_study_Q1e3_Q1e4_r10 segment finished cleanly ==="
