#!/usr/bin/env bash
# Run list on cards, one case per card (copy of bench_cards.sh that honours CUDA_VISIBLE_DEVICES,
# for the card workers of node_worker.sh). Origin: single-card efficiency benchmark (port test D10; the user's rule of 2026-12-04: bench efficiency
# and weak scaling before production; MeshBlocks of 32^3 or 64^3). Runs the cases of a case file on
# the cards visible to it, ONE case per card at a time, all cards busy in parallel:
#
#   run_cases.sh <casefile> <outdir> [exe]
#
# casefile lines: <name> <deck relative to the repository> [athena args...]   (# comments)
# Each case runs in <outdir>/<name>/ with CUDA_VISIBLE_DEVICES set to its card, its card memory
# sampled every 0.5 s; <outdir>/bench.csv gets one row per case:
#   name,card,exit,cells,meshblock,nmb,cycles,wall_s,zone_cycles_per_s,peak_MiB,gpu_name
# Safe inside `nrpic-run submit --launcher local` (no srun or sbatch is called).
set -uo pipefail
cases=${1:?casefile}; out=${2:?outdir}; repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
exe=${3:-$repo/.work/build_gpu_v13/src/athena}
mkdir -p "$out"; out=$(cd "$out" && pwd)
# the cards: those of CUDA_VISIBLE_DEVICES when it is set (a card worker of node_worker.sh), else all
if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then IFS=, read -ra cards <<< "$CUDA_VISIBLE_DEVICES"
else mapfile -t cards < <(nvidia-smi --query-gpu=index --format=csv,noheader); fi
ncard=${#cards[@]}; (( ncard > 0 )) || { echo "no card visible" >&2; exit 2; }
echo "name,card,exit,cells,meshblock,nmb,cycles,wall_s,zone_cycles_per_s,peak_MiB,gpu_name" > "$out/bench.csv"
run_case() {  # <card> <name> <deck> [args]
  local card=$1 name=$2 deck=$3; shift 3
  local dk=$deck; [[ $deck == /* ]] || dk=$repo/$deck   # absolute, or relative to the repository
  local d=$out/$name; mkdir -p "$d"
  nvidia-smi -i "$card" --query-gpu=memory.used --format=csv,noheader,nounits -lms 500 > "$d/mem.txt" 2>/dev/null &
  local mon=$! t0; t0=$(date +%s.%N)
  ( cd "$d" && ulimit -c 0 && CUDA_VISIBLE_DEVICES=$card OMP_NUM_THREADS=1 "$exe" -i "$dk" "$@" > athena.log 2>&1 ); local rc=$?
  local t1; t1=$(date +%s.%N); kill "$mon" 2>/dev/null; wait "$mon" 2>/dev/null
  local zc cyc nx mb nmb peak gname
  zc=$(sed -n 's/^zone-cycles\/cpu_second = //p' "$d/athena.log" | tail -1)
  cyc=$(sed -n 's/^time=.* cycle=\([0-9]*\)$/\1/p' "$d/athena.log" | tail -1)
  nmb=$(sed -n 's/^Total number of MeshBlocks = //p' "$d/athena.log" | head -1)
  nx=$(grep -o 'mesh/nx1=[0-9]*' <<<"$*" | cut -d= -f2); mb=$(grep -o 'meshblock/nx1=[0-9]*' <<<"$*" | cut -d= -f2)
  peak=$(sort -n "$d/mem.txt" | tail -1)
  gname=$(nvidia-smi -i "$card" --query-gpu=name --format=csv,noheader)
  echo "$name,$card,$rc,${nx:-deck},${mb:-deck},${nmb:-},${cyc:-},$(echo "$t1 - $t0" | bc),${zc:-},${peak:-},$gname" >> "$out/bench.csv"
}
i=0
while read -r name deck args; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  card=${cards[$((i % ncard))]}
  # shellcheck disable=SC2086
  run_case "$card" "$name" "$deck" $args &
  i=$((i + 1))
  (( i % ncard == 0 )) && wait
done < "$cases"
wait
column -s, -t "$out/bench.csv"
# exit status: the number of cases whose exit status was not 0 (so a registered run fails with them)
exit "$(awk -F, 'NR > 1 && $3 != 0' "$out/bench.csv" | wc -l)"
