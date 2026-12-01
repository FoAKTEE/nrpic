#!/usr/bin/env bash
# Runs the entries of a list file (`<name> <exe key> <athinput> [athena args...]`, paths relative to the worktree
# root) on the processors, all entries at once (one core each), each in OUT/<name>/. A line whose deck is
# `-r` continues a restart file instead: `<name> <exe key> -r <absolute path, or relative to OUT> [athena args...]`.
# Executables by key (read-only): mf = core's branch executable core_multi-field (under test), nt = the tensor
# candidate core_noise-tensor (bytes with the options absent). 
# OUT/status.txt: name, exit status, seconds. Adapted from ../../../usr/scripts/run_list.sh (helper tensor/check,
# Track E, 2026-12-01); copied for mf_check with its own executable keys.
#
#   scripts/run_list.sh <list> [<out>]      (<out> defaults to $NRPIC_RUN_DIR)
#   MAXJ=<n> scripts/run_list.sh ...         at most n entries at a time (default: all at once)
set -uo pipefail
LIST=$1
OUT=${2:-${NRPIC_RUN_DIR:-}}
declare -A EXE=(
  [mf]=/data/haiyangw/nrpic/scratch/core/exe/core_multi-field/athena_cpu
  [nt]=/data/haiyangw/nrpic/scratch/core/exe/core_noise-tensor/athena_cpu
)
if [[ $OUT != /* || ! -d $OUT ]]; then
  echo "run_list.sh: output directory '$OUT' is not an existing absolute path" >&2
  exit 2
fi
ROOT=$(pwd)
export OMP_NUM_THREADS=1
: > "$OUT/status.txt"
sha256sum "${EXE[mf]}" "${EXE[nt]}" > "$OUT/executables.sha256"
cp "$ROOT/$LIST" "$OUT/run.list"
MAXJ=${MAXJ:-1000}
pids=()
while read -r name key deck rest; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  while (( $(jobs -rp | wc -l) >= MAXJ )); do wait -n; done
  exe=${EXE[$key]:-}
  if [[ -z $exe ]]; then echo "$name: unknown executable key $key" >> "$OUT/status.txt"; continue; fi
  mkdir -p "$OUT/$name"
  (
    cd "$OUT/$name" || exit 1
    s0=$(date +%s.%N)
    if [[ $deck == -r ]]; then
      set -- $rest
      rst=$1; shift
      [[ $rst == /* ]] || rst=$OUT/$rst
      # shellcheck disable=SC2068
      "$exe" -r "$rst" $@ -d . > athena.log 2>&1
    else
      cp "$ROOT/$deck" .
      # shellcheck disable=SC2086
      "$exe" -i "$ROOT/$deck" $rest -d . > athena.log 2>&1
    fi
    rc=$?
    s1=$(date +%s.%N)
    echo "$name exe=$key rc=$rc seconds=$(awk -v a="$s0" -v b="$s1" 'BEGIN{printf "%.1f", b - a}')" >> "$OUT/status.txt"
    exit $rc
  ) &
  pids+=($!)
done < "$LIST"
wait
cat "$OUT/status.txt"
if grep -qv ' rc=0 ' "$OUT/status.txt"; then exit 1; fi
exit 0
