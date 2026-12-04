#!/usr/bin/env bash
# Where can a card job start soonest on Delta? Node states, pending depth and the projected start
# of typical requests per GPU partition, from `sbatch --test-only` (free: nothing is queued or
# charged). Re-run whenever turnaround changes; the answer is a snapshot. A100 and H200 only: our
# runs are FP64 and the A40 is not used (the user's ruling of 2026-12-04).
#
#   queue_probe.sh [outfile]      (default: print only)
#
# Login node; seconds. Writes nothing but [outfile]. Removes nothing.
set -uo pipefail
GPU_ACCT=${GPU_ACCT:-bfvt-delta-gpu}
CPU_ACCT=${CPU_ACCT:-bbgx-delta-cpu}
out=${1:-/dev/null}
{
echo "# queue_probe $(date -Is) on $(hostname -s)"
echo "## node states (idle / mix / alloc / resv+other) and pending jobs"
printf "%-24s %5s %5s %5s %6s %8s\n" partition idle mix alloc other pending
for p in gpuA100x4-interactive gpuA100x4 gpuA100x4-preempt gpuH200x8-interactive gpuH200x8 \
         gpuA100x8-interactive gpuA100x8 cpu-interactive cpu; do
  read -r i m a o < <(sinfo -h -p "$p" -o "%T %D" | awk '
      $1~/^idle/{i+=$2} $1~/^mix/{m+=$2} $1~/^alloc/{a+=$2}
      $1!~/^(idle|mix|alloc)/{o+=$2} END{print i+0, m+0, a+0, o+0}')
  pd=$(squeue -h -p "$p" -t PD | wc -l)
  printf "%-24s %5s %5s %5s %6s %8s\n" "$p" "$i" "$m" "$a" "$o" "$pd"
done
echo "## projected start of a request now (sbatch --test-only)"
printf "%-24s %-18s %-10s %s\n" partition request time projected_start
probe() {  # <partition> <label> <time> <sbatch args...>
  local p=$1 label=$2 t=$3; shift 3
  local r; r=$(sbatch --test-only -p "$p" -t "$t" "$@" --wrap=true 2>&1)
  local s; s=$(sed -n 's/.* to start at \([^ ]*\) .*/\1/p' <<<"$r")
  printf "%-24s %-18s %-10s %s\n" "$p" "$label" "$t" "${s:-REFUSED: $(tail -n1 <<<"$r")}"
}
g() { echo -A "$GPU_ACCT" -N 1 --gpus-per-node="$1" --ntasks-per-node="$1" --cpus-per-task="$2" --mem="$3"; }
probe gpuA100x4-interactive "1 A100"   01:00:00 $(g 1 16 60g)
probe gpuA100x4-interactive "4 A100"   01:00:00 $(g 4 16 240g)
probe gpuH200x8-interactive "1 H200"   01:00:00 $(g 1 12 240g)
probe gpuH200x8-interactive "4 H200"   01:00:00 $(g 4 12 960g)
probe gpuA100x4             "1 A100"   48:00:00 $(g 1 16 60g)
probe gpuA100x4             "4 A100"   48:00:00 $(g 4 16 240g)
probe gpuH200x8             "1 H200"   48:00:00 $(g 1 12 240g)
probe gpuH200x8             "8 H200"   48:00:00 $(g 8 12 1900g)
probe gpuA100x8             "8 A100"   48:00:00 $(g 8 16 1900g)
probe cpu-interactive       "16 cores" 01:00:00 -A "$CPU_ACCT" -N 1 -n 1 -c 16 --mem=32g
probe cpu                   "16 cores" 04:00:00 -A "$CPU_ACCT" -N 1 -n 1 -c 16 --mem=32g
} | tee "$out"
