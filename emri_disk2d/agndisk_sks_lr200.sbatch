#!/usr/bin/env bash
#SBATCH --job-name=emri_sks_lr
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=24:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/slurm_agndisk_sks_lr200_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/slurm_agndisk_sks_lr200_%j.log

set -euo pipefail
echo "=== agndisk_sks_lr200 (8-GPU M/16 64^2 SKS-2017 200 orbits) started on $(hostname -s) job=${SLURM_JOB_ID:-none} ==="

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
run_case_1gpu 0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S01_Q200_a010_r10_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S01_Q200_a010_r10_M16/input.athinput" & pids+=("$!")
run_case_1gpu 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S02_Q200_a003_r10_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S02_Q200_a003_r10_M16/input.athinput" & pids+=("$!")
run_case_1gpu 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S03_Q1000_a010_r10_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S03_Q1000_a010_r10_M16/input.athinput" & pids+=("$!")
run_case_1gpu 3 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S04_Q1000_a003_r10_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S04_Q1000_a003_r10_M16/input.athinput" & pids+=("$!")
run_case_1gpu 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S05_Q200_a010_r20_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S05_Q200_a010_r20_M16/input.athinput" & pids+=("$!")
run_case_1gpu 5 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S06_Q200_a003_r20_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S06_Q200_a003_r20_M16/input.athinput" & pids+=("$!")
run_case_1gpu 6 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S07_Q1000_a010_r20_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S07_Q1000_a010_r20_M16/input.athinput" & pids+=("$!")
run_case_1gpu 7 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S08_Q1000_a003_r20_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/S08_Q1000_a003_r20_M16/input.athinput" & pids+=("$!")
fail=0
for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done
if [[ "${fail}" -ne 0 ]]; then echo "One or more agndisk_sks_lr200 runs exited non-zero" >&2; exit 1; fi
echo "=== agndisk_sks_lr200 segment finished cleanly ==="
