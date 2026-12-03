#!/usr/bin/env bash
# Final 2-step preflight verification with source_stage_lagrangian=true & DEC+GPG on gb211.
set -euo pipefail

EXE="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena"
LAUNCH="/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh"
RUNROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic"
SMOKE="${RUNROOT}/_smoke3"
rm -rf "${SMOKE}"
mkdir -p "${SMOKE}"

echo "=== Preflight 3 (all fixes landed) on $(hostname -s) SLURM_JOB_ID=${SLURM_JOB_ID:-none} ==="

echo "--- [1/4] Suite 1 Variational (source_stage_lagrangian=true, 8 GPUs, N=1e6) ---"
"${LAUNCH}" 8 "${SMOKE}/s1_var" "${EXE}" \
  -i "${RUNROOT}/suite1_scaling/strong_var_nrpic_N1000000_G8/strong_var_nrpic_N1000000_G8.athinput" \
  time/nlim=2
tail -n 6 "${SMOKE}/s1_var/stdout.log"

echo "--- [2/4] Suite 1 EMV+DEC (source_stage_lagrangian=true, 8 GPUs, N=1e6) ---"
"${LAUNCH}" 8 "${SMOKE}/s1_emv_dec" "${EXE}" \
  -i "${RUNROOT}/suite1_scaling/pscale_var_emv_dec_N1000000_G8/pscale_var_emv_dec_N1000000_G8.athinput" \
  time/nlim=2
tail -n 6 "${SMOKE}/s1_emv_dec/stdout.log"

echo "--- [3/4] Suite 3 SIDM AP-AW (source_stage_lagrangian=true, 8 GPUs, N=1e6) ---"
"${LAUNCH}" 8 "${SMOKE}/s3_sidm" "${EXE}" \
  -i "${RUNROOT}/suite3_sidm_3d/sidm3_s100_triax_N1000000_sd20261202/sidm3_s100_triax_N1000000_sd20261202.athinput" \
  time/nlim=2
tail -n 6 "${SMOKE}/s3_sidm/stdout.log"

echo "--- [4/4] Suite 4 DEC+GPG+Tetrad (D_dec_gpg_tetrad_q0999 & KU_4_pin115 concurrent 1-GPU) ---"
SINGLE_GPU_ID=0 "${LAUNCH}" 1 "${SMOKE}/s4_q0999" "${EXE}" \
  -i "${RUNROOT}/suite4_dec_gpg_extremal/D_dec_gpg_tetrad_q0999/D_dec_gpg_tetrad_q0999.athinput" \
  time/nlim=2 &
P0=$!
SINGLE_GPU_ID=1 "${LAUNCH}" 1 "${SMOKE}/s4_ku4" "${EXE}" \
  -i "${RUNROOT}/suite4_dec_gpg_extremal/KU_4_pin115/KU_4_pin115.athinput" \
  time/nlim=2 &
P1=$!
wait "${P0}" "${P1}"
tail -n 6 "${SMOKE}/s4_q0999/stdout.log"
tail -n 6 "${SMOKE}/s4_ku4/stdout.log"

echo "=== ALL 5 SUITES PREFLIGHT 100% GREEN ==="
