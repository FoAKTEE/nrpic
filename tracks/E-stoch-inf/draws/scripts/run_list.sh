#!/usr/bin/env bash
# draws (copied from kick2/dn_pairs/scripts/run_list.sh, executable changed): run the entries of a list `<name> <deck> [overrides]` (deck relative to the worktree root) with
# core's scouting executable core_noise-draws/athena_cpu (decision 0013), one core each, at most MAXJ at a time,
# each in OUT/<name>/. OUT/status.txt: name, exit status, seconds. Adapted from ../check/scripts/run_list.sh.
#   scripts/run_list.sh <list> <out>
set -uo pipefail
LIST=$1; OUT=$2
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_noise-draws/athena_cpu
ROOT=$(pwd)
export OMP_NUM_THREADS=1
mkdir -p "$OUT"; : > "$OUT/status.txt"
sha256sum "$EXE" > "$OUT/executable.sha256"
cp "$ROOT/$LIST" "$OUT/run.list"
MAXJ=${MAXJ:-6}
while read -r name deck rest; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  while (( $(jobs -rp | wc -l) >= MAXJ )); do wait -n; done
  mkdir -p "$OUT/$name"
  ( cd "$OUT/$name" || exit 1
    s0=$(date +%s.%N); "$EXE" -i "$ROOT/$deck" $rest > athena.log 2>&1; rc=$?; s1=$(date +%s.%N)
    echo "$name rc=$rc seconds=$(echo "$s1 - $s0" | bc)" >> "$OUT/status.txt" ) &
done < "$ROOT/$LIST"
wait
cat "$OUT/status.txt"
grep -q "rc=[1-9]" "$OUT/status.txt" && exit 1
exit 0
