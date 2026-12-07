#!/usr/bin/env bash
#SBATCH --job-name=emri_comb8
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=24:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/slurm_combined_8gpu_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200/slurm_combined_8gpu_%j.log

set -euo pipefail
echo "=== Combined 8-GPU EMRI wave (E01..E04 on GPUs 0-3 + S05..S08 on GPUs 4-7) started on $(hostname -s) job=${SLURM_JOB_ID:-none} at $(date -Is) ==="

WT_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d"
MPIRUN_B200="${WT_ROOT}/scripts/mpirun_b200.sh"
TRIM_PY="/home/schmidt/ssci-haiyangw/venvs/viz/bin/python3"
TRIM_SCRIPT="${WT_ROOT}/emri_disk2d/trim_to_latest_rst.py"
ECC_EXE="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01"
CIRC_EXE="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena"

if [[ ! -x "${ECC_EXE}" ]] || ! grep -qa "Eccentric Kerr geodesic: p=" "${ECC_EXE}"; then
  echo "ERROR: ${ECC_EXE} is missing or lacks eccentric Kerr geodesic support" >&2
  exit 1
fi
if [[ ! -x "${CIRC_EXE}" ]]; then
  echo "ERROR: ${CIRC_EXE} is missing or not executable" >&2
  exit 1
fi

run_case_1gpu() {
  local gid="$1"
  local rdir="$2"
  local inp="$3"
  local exe="$4"
  local is_ecc="$5"
  shift 5
  local extra_args=("$@")

  if [[ -f "${rdir}/.done" ]]; then
    echo "[GPU ${gid}] Already done: ${rdir}"
    return 0
  fi

  local latest_rst=""
  if compgen -G "${rdir}/rst/*.rst" > /dev/null; then
    latest_rst=$("${TRIM_PY}" "${TRIM_SCRIPT}" --print-rst-only "${rdir}")
  fi

  if [[ -n "${latest_rst}" ]]; then
    echo "[GPU ${gid}] Resuming ${rdir} from ${latest_rst} (exe=$(basename "${exe}"), extra=${extra_args[*]:-none})"
    SINGLE_GPU_ID="${gid}" "${MPIRUN_B200}" 1 "${rdir}" "${exe}" -r "${latest_rst}" ${extra_args[@]+"${extra_args[@]}"} -t 23:30:00
  else
    echo "[GPU ${gid}] Starting ${rdir} fresh (exe=$(basename "${exe}"), extra=${extra_args[*]:-none})"
    SINGLE_GPU_ID="${gid}" "${MPIRUN_B200}" 1 "${rdir}" "${exe}" -i "${inp}" ${extra_args[@]+"${extra_args[@]}"} -t 23:30:00
  fi

  if grep -q "Terminating on time limit" "${rdir}/stdout.log" 2>/dev/null; then
    if [[ "${is_ecc}" -eq 1 ]]; then
      if grep -q "Eccentric Kerr geodesic: p=" "${rdir}/stdout.log" 2>/dev/null; then
        touch "${rdir}/.done"
        echo "[GPU ${gid}] Completed eccentric run ${rdir}"
      fi
    else
      touch "${rdir}/.done"
      echo "[GPU ${gid}] Completed circular run ${rdir}"
    fi
  fi
}

ECC_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_ecc01_lr200"
CIRC_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200"

pids=()
run_case_1gpu 0 "${ECC_ROOT}/E01_Q200_a010_p10_e01_M16"  "${ECC_ROOT}/E01_Q200_a010_p10_e01_M16/input.athinput"  "${ECC_EXE}"  1 & pids+=("$!")
run_case_1gpu 1 "${ECC_ROOT}/E02_Q200_a003_p10_e01_M16"  "${ECC_ROOT}/E02_Q200_a003_p10_e01_M16/input.athinput"  "${ECC_EXE}"  1 & pids+=("$!")
run_case_1gpu 2 "${ECC_ROOT}/E03_Q1000_a010_p10_e01_M16" "${ECC_ROOT}/E03_Q1000_a010_p10_e01_M16/input.athinput" "${ECC_EXE}"  1 & pids+=("$!")
run_case_1gpu 3 "${ECC_ROOT}/E04_Q1000_a003_p10_e01_M16" "${ECC_ROOT}/E04_Q1000_a003_p10_e01_M16/input.athinput" "${ECC_EXE}"  1 & pids+=("$!")
run_case_1gpu 4 "${CIRC_ROOT}/S05_Q200_a010_r20_M16"     "${CIRC_ROOT}/S05_Q200_a010_r20_M16/input.athinput"     "${CIRC_EXE}" 0 mhd/visc_stress_cap=0.01 & pids+=("$!")
run_case_1gpu 5 "${CIRC_ROOT}/S06_Q200_a003_r20_M16"     "${CIRC_ROOT}/S06_Q200_a003_r20_M16/input.athinput"     "${CIRC_EXE}" 0 & pids+=("$!")
run_case_1gpu 6 "${CIRC_ROOT}/S07_Q1000_a010_r20_M16"    "${CIRC_ROOT}/S07_Q1000_a010_r20_M16/input.athinput"    "${CIRC_EXE}" 0 & pids+=("$!")
run_case_1gpu 7 "${CIRC_ROOT}/S08_Q1000_a003_r20_M16"    "${CIRC_ROOT}/S08_Q1000_a003_r20_M16/input.athinput"    "${CIRC_EXE}" 0 & pids+=("$!")

fail=0
for pid in "${pids[@]}"; do wait "${pid}" || fail=1; done
if [[ "${fail}" -ne 0 ]]; then
  echo "One or more combined 8-GPU runs exited non-zero" >&2
  exit 1
fi
echo "=== Combined 8-GPU EMRI wave finished cleanly at $(date -Is) ==="
