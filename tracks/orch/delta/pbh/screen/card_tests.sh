#!/usr/bin/env bash
# The card half of tests S1 and S3 on ONE card (CUDA_VISIBLE_DEVICES), about four minutes:
#   card_tests.sh OUT
# S3: seeds per second of the batched route on the card for the M0 deck (32^3; also the cost of an M1 proxy
# seed) and for the full 128^3 / n_max = 32 field; S1: the release CARD build's initial slices against the twin.
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); out=$1
repo=$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")
nvidia-smi --query-gpu=index,name,memory.used --format=csv,noheader
export NUMBA_NUM_THREADS=2
"$here/run_step.sh" timing.py "$out" --deck "$repo/problems/scalar/usr_stochastic_draws.athinput" --device cuda \
  --batches 1024,4096,16384,32768 --nseed 400000 --reference 50 --tag m0; r1=$?
"$here/run_step.sh" timing.py "$out" --synthetic 128,1024 --device cuda --batches 16,64,256 --nseed 2048 --reference 0 --tag i3; r2=$?
"$here/run_step.sh" bitexact.py "$out/s1" --exe-gpu "$repo/.work/build_gpu_v13/src/athena" --device cuda; r3=$?
echo "exit timing m0 $r1, timing i3 $r2, S1 $r3"
exit $(( r1 + r2 + r3 ))
