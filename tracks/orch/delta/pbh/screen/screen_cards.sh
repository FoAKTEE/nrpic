#!/usr/bin/env bash
# A screen on the cards visible to this process: one worker of screen.py per card (worker i/NCARD), then merge.
#   screen_cards.sh OUT <screen.py run arguments without --out, --worker, --device>
# Cards: those of CUDA_VISIBLE_DEVICES, else all of nvidia-smi. Each worker sees ONE card (fastdraws needs
# that). Resumable: finished chunks are skipped; with STOP_AFTER (seconds) no new chunk is started after it.
# SCREEN_WORKER=i/n overrides the worker (several one-card tasks of the card queue); SCREEN_REVERSE=1 takes the
# chunks from the far end (processor workers start at the near end).
# No srun or sbatch inside (safe under nrpic-run and inside a batch job).
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); out=$1; shift
mkdir -p "$out"
if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then IFS=, read -ra cards <<< "$CUDA_VISIBLE_DEVICES"
else mapfile -t cards < <(nvidia-smi --query-gpu=index --format=csv,noheader); fi
nc=${#cards[@]}; (( nc > 0 )) || { echo "no card visible" >&2; exit 2; }
nvidia-smi --query-gpu=index,name,memory.used --format=csv,noheader
pids=()
for ((i = 0; i < nc; i++)); do
  CUDA_VISIBLE_DEVICES=${cards[$i]} NUMBA_NUM_THREADS=2 "$here/run_step.sh" screen.py run "$@" --out "$out" --device cuda \
    --batch "${SCREEN_BATCH:-16384}" --worker "${SCREEN_WORKER:-$i/$nc}" ${SCREEN_REVERSE:+--reverse} ${STOP_AFTER:+--stop-after "$STOP_AFTER"} > "$out/card_${cards[$i]}_$(hostname -s)_$$.log" 2>&1 &
  pids+=($!)
done
rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
tail -q -n 1 "$out"/card_*_"$(hostname -s)"_$$.log
"$here/run_step.sh" screen.py merge "$out" | grep -v '^  \|^ "meta\|^ }' | head -30
exit $rc
