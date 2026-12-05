#!/usr/bin/env bash
#SBATCH --job-name=emri_sink_hr
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=24:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/slurm_sink_hr1000_r025_mb64_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/slurm_sink_hr1000_r025_mb64_%j.log

set -euo pipefail
echo "=== sink_hr1000_r025_mb64 (8-GPU M/32 64^2 r_s=0.25r_H 1000 orbits) started on $(hostname -s) job=${SLURM_JOB_ID:-none} ==="

run_case_1gpu() {
  local gid="$1"
  local rdir="$2"
  local inp="$3"
  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi
  local latest_rst
  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)
  if [[ -n "${latest_rst}" ]]; then
    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"
    SINGLE_GPU_ID="${gid}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 1 "${rdir}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -r "${latest_rst}" -t 23:30:00
  else
    echo "[GPU ${gid}] Starting ${rdir} fresh"
    SINGLE_GPU_ID="${gid}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 1 "${rdir}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -i "${inp}" -t 23:30:00
  fi
  if grep -q "Terminating on time limit" "${rdir}/stdout.log" 2>/dev/null; then
    touch "${rdir}/.done"
    echo "[GPU ${gid}] Completed ${rdir}"
  fi
}

pids=()
run_case_1gpu 0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR01_Q1000_r025_g01_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR01_Q1000_r025_g01_M32/HR01_Q1000_r025_g01_M32.athinput" & pids+=("$!")
run_case_1gpu 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR02_Q1000_r025_g05_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR02_Q1000_r025_g05_M32/HR02_Q1000_r025_g05_M32.athinput" & pids+=("$!")
run_case_1gpu 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR03_Q1000_r025_g1_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR03_Q1000_r025_g1_M32/HR03_Q1000_r025_g1_M32.athinput" & pids+=("$!")
run_case_1gpu 5 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR04_Q1000_r025_g5_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR04_Q1000_r025_g5_M32/HR04_Q1000_r025_g5_M32.athinput" & pids+=("$!")
run_case_1gpu 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR05_Q1e4_r025_g01_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR05_Q1e4_r025_g01_M32/HR05_Q1e4_r025_g01_M32.athinput" & pids+=("$!")
run_case_1gpu 6 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR06_Q1e4_r025_g05_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR06_Q1e4_r025_g05_M32/HR06_Q1e4_r025_g05_M32.athinput" & pids+=("$!")
run_case_1gpu 3 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR07_Q1e4_r025_g1_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR07_Q1e4_r025_g1_M32/HR07_Q1e4_r025_g1_M32.athinput" & pids+=("$!")
run_case_1gpu 7 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR08_Q1e4_r025_g5_M32" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64/HR08_Q1e4_r025_g5_M32/HR08_Q1e4_r025_g5_M32.athinput" & pids+=("$!")
fail=0
for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done
if [[ "${fail}" -ne 0 ]]; then echo "One or more high-res sink runs exited non-zero" >&2; exit 1; fi
echo "=== sink_hr1000_r025_mb64 (8-GPU M/32 64^2 r_s=0.25r_H 1000 orbits) segment finished cleanly ==="
