#!/usr/bin/env bash
# kick2/check: run the entries of a list `<name> <REL|K2> <deck> [overrides]` (deck relative to the worktree root),
# one core each, at most MAXJ at a time, each in OUT/<name>/; then, if the list holds TOp, the restart test:
# TOpR continues TOp from its restart file at t = 1.03 to the same tlim. OUT/status.txt: name, rc, seconds.
#   scripts/run_list.sh <list> <out>
set -uo pipefail
LIST=$1; OUT=$2
declare -A EXE=( [REL]=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/athena_cpu
                 [K2]=/data/haiyangw/nrpic/scratch/core/exe/core_kick-order2/athena_cpu )
ROOT=$(pwd)
export OMP_NUM_THREADS=1
mkdir -p "$OUT"; : > "$OUT/status.txt"
sha256sum "${EXE[REL]}" "${EXE[K2]}" > "$OUT/executables.sha256"
cp "$ROOT/$LIST" "$OUT/run.list"
MAXJ=${MAXJ:-6}
while read -r name ek deck rest; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  while (( $(jobs -rp | wc -l) >= MAXJ )); do wait -n; done
  mkdir -p "$OUT/$name"
  ( cd "$OUT/$name" || exit 1
    s0=$(date +%s.%N); "${EXE[$ek]}" -i "$ROOT/$deck" $rest > athena.log 2>&1; rc=$?; s1=$(date +%s.%N)
    echo "$name rc=$rc seconds=$(echo "$s1 - $s0" | bc)" >> "$OUT/status.txt" ) &
done < "$ROOT/$LIST"
wait
if [[ -d $OUT/TOp/rst ]]; then
  rf=$(ls "$OUT"/TOp/rst/*.rst | head -1)
  mkdir -p "$OUT/TOpR"
  ( cd "$OUT/TOpR" && s0=$(date +%s.%N) && "${EXE[K2]}" -r "$rf" > athena.log 2>&1; rc=$?; s1=$(date +%s.%N)
    echo "TOpR rc=$rc seconds=$(echo "$s1 - $s0" | bc) from=$(basename "$rf")" >> "$OUT/status.txt" )
fi
cat "$OUT/status.txt"
grep -q "rc=[1-9]" "$OUT/status.txt" && exit 1
exit 0
