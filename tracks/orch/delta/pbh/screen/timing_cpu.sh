#!/usr/bin/env bash
# P-S3 on processors: the M0 deck with 1 thread and with NRPIC_CORES threads; the I3-sized synthetic set-up.
#   timing_cpu.sh OUT [cores]
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); out=$1; cores=${2:-16}
repo=$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")
deck=$repo/problems/scalar/usr_stochastic_draws.athinput
NUMBA_NUM_THREADS=1 "$here/run_step.sh" timing.py "$out" --deck "$deck" --device cpu --batches 8,32,128,512 --nseed 4000 --tag m0_1thread
NUMBA_NUM_THREADS=$cores "$here/run_step.sh" timing.py "$out" --deck "$deck" --device cpu --batches 32,128,512,2048 --nseed 40000 --reference 0 --tag m0_${cores}threads
NUMBA_NUM_THREADS=1 "$here/run_step.sh" timing.py "$out" --synthetic 128,1024 --device cpu --batches 1,4 --nseed 16 --reference 4 --tag i3_1thread
NUMBA_NUM_THREADS=$cores "$here/run_step.sh" timing.py "$out" --synthetic 128,1024 --device cpu --batches 4,16 --nseed 64 --reference 0 --tag i3_${cores}threads
