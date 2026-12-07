#!/usr/bin/env bash
#SBATCH --job-name=emri_ecc01
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=8
#SBATCH --mem=256G
#SBATCH --gres=gpu:4
#SBATCH --time=24:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/slurm_agndisk_sks_ecc01_lr200_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/slurm_agndisk_sks_ecc01_lr200_%j.log

set -euo pipefail
echo "=== agndisk_sks_ecc01_lr200 (4-GPU standalone; p=10M e=0.1 M/16 200 T_phi) started on $(hostname -s) job=${SLURM_JOB_ID:-none} ==="
if [[ ! -x "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01" ]] || ! grep -qa "Eccentric Kerr geodesic: p=" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01"; then
  echo "ERROR: /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01 is missing or lacks eccentric Kerr geodesic support" >&2
  exit 1
fi

run_case_1gpu() {
  local gid="$1"
  local rdir="$2"
  local inp="$3"
  if [[ -f "${rdir}/.done" ]]; then echo "[GPU ${gid}] Already done: ${rdir}"; return 0; fi
  local latest_rst
  latest_rst=$(ls -1 "${rdir}/rst/"*.rst 2>/dev/null | sort | tail -n 1 || true)
  if [[ -n "${latest_rst}" ]]; then
    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst}"
    SINGLE_GPU_ID="${gid}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 1 "${rdir}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01" -r "${latest_rst}" -t 23:30:00
  else
    echo "[GPU ${gid}] Starting ${rdir} fresh"
    SINGLE_GPU_ID="${gid}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 1 "${rdir}" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01" -i "${inp}" -t 23:30:00
  fi
  if grep -q "Terminating on time limit" "${rdir}/stdout.log" 2>/dev/null && grep -q "Eccentric Kerr geodesic: p=" "${rdir}/stdout.log" 2>/dev/null; then
    touch "${rdir}/.done"
    echo "[GPU ${gid}] Completed ${rdir}"
  fi
}

pids=()
run_case_1gpu 0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E01_Q200_a010_p10_e01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E01_Q200_a010_p10_e01_M16/input.athinput" & pids+=("$!")
run_case_1gpu 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E02_Q200_a003_p10_e01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E02_Q200_a003_p10_e01_M16/input.athinput" & pids+=("$!")
run_case_1gpu 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E03_Q1000_a010_p10_e01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E03_Q1000_a010_p10_e01_M16/input.athinput" & pids+=("$!")
run_case_1gpu 3 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E04_Q1000_a003_p10_e01_M16" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200/E04_Q1000_a003_p10_e01_M16/input.athinput" & pids+=("$!")
fail=0
for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done
if [[ "${fail}" -ne 0 ]]; then echo "One or more eccentric runs exited non-zero" >&2; exit 1; fi
echo "=== agndisk_sks_ecc01_lr200 (4-GPU standalone; p=10M e=0.1 M/16 200 T_phi) segment finished cleanly ==="
