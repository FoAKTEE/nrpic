#!/usr/bin/env bash
# Runs the entries of a list (`<name> <deck> [athena overrides...]`, deck relative to the worktree root) with the
# processor executable of release core-v0.11, one core each, at most MAXJ at a time, each in OUT/<name>/.
# OUT/status.txt: name, exit status, seconds. Verifier G2T (Track E), 2026-12-01.
#   scripts/run_list.sh <list> [<out>]      (<out> defaults to $NRPIC_RUN_DIR)
set -uo pipefail
LIST=$1
OUT=${2:-${NRPIC_RUN_DIR:-}}
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v11/athena_cpu
if [[ $OUT != /* || ! -d $OUT ]]; then echo "run_list.sh: no output directory '$OUT'" >&2; exit 2; fi
ROOT=$(pwd)
export OMP_NUM_THREADS=1
: > "$OUT/status.txt"
sha256sum "$EXE" > "$OUT/executable.sha256"
cp "$ROOT/$LIST" "$OUT/run.list"
MAXJ=${MAXJ:-6}
while read -r name deck rest; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  while (( $(jobs -rp | wc -l) >= MAXJ )); do wait -n; done
  mkdir -p "$OUT/$name"
  (
    cd "$OUT/$name" || exit 1
    s0=$(date +%s.%N)
    "$EXE" -i "$ROOT/$deck" $rest > athena.log 2>&1
    rc=$?
    s1=$(date +%s.%N)
    echo "$name rc=$rc seconds=$(echo "$s1 - $s0" | bc)" >> "$OUT/status.txt"
  ) &
done < "$ROOT/$LIST"
wait
cat "$OUT/status.txt"
grep -q "rc=[1-9]" "$OUT/status.txt" && exit 1
exit 0
