#!/usr/bin/env bash
#SBATCH --job-name=emri_w1_1k
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=24:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/slurm_prod1000_wave1_nu01_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/slurm_prod1000_wave1_nu01_%j.log

set -euo pipefail
echo "=== prod1000_wave1_nu01 (8x1-GPU M/16 1000-Orbit Constant-Mdot Feeding) started on $(hostname -s) job=${SLURM_JOB_ID} ==="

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
  if grep -qE "Terminating on time limit|Terminating because simulation time reached tlim" "${rdir}/stdout.log" 2>/dev/null; then
    touch "${rdir}/.done"
  fi
}

pids=()
run_case_1gpu 0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_q0_nu01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_q0_nu01_M16/W1_q0_nu01_M16.athinput" & pids+=("$!")
run_case_1gpu 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q50_nu01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q50_nu01_M16/W1_Q50_nu01_M16.athinput" & pids+=("$!")
run_case_1gpu 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q100_nu01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q100_nu01_M16/W1_Q100_nu01_M16.athinput" & pids+=("$!")
run_case_1gpu 3 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q1000_nu01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q1000_nu01_M16/W1_Q1000_nu01_M16.athinput" & pids+=("$!")
run_case_1gpu 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q1e4_nu01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q1e4_nu01_M16/W1_Q1e4_nu01_M16.athinput" & pids+=("$!")
run_case_1gpu 5 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q100_nu01_sink_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q100_nu01_sink_M16/W1_Q100_nu01_sink_M16.athinput" & pids+=("$!")
run_case_1gpu 6 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q50_nu01_sink_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q50_nu01_sink_M16/W1_Q50_nu01_sink_M16.athinput" & pids+=("$!")
run_case_1gpu 7 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q100_alpha01_ss_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/prod1000_wave1_nu01/W1_Q100_alpha01_ss_M16/W1_Q100_alpha01_ss_M16.athinput" & pids+=("$!")
fail=0
for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done
if [[ "${fail}" -ne 0 ]]; then echo "One or more runs exited non-zero" >&2; exit 1; fi
echo "=== prod1000_wave1_nu01 segment finished cleanly ==="
