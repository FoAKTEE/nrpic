#!/usr/bin/env bash
# A screen on processors: NW single-thread workers of screen.py (worker i/NW), then merge.
#   screen_cpu.sh OUT NW <screen.py run arguments without --out, --worker, --device>
# Resumable: finished chunks are skipped. No srun inside.
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); out=$1; nw=$2; shift 2
mkdir -p "$out"; pids=()
for ((i = 0; i < nw; i++)); do
  NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "$here/run_step.sh" screen.py run "$@" --out "$out" --device cpu --threads 1 \
    --worker "$i/$nw" > "$out/worker_$i.log" 2>&1 &
  pids+=($!)
done
rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
tail -n 1 "$out"/worker_*.log | grep worker
"$here/run_step.sh" screen.py merge "$out" | head -40
exit $rc
