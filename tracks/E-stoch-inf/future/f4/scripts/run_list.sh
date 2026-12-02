#!/usr/bin/env bash
# Runs the entries of a list file (`<name> <exe key> <athinput> [athena args...]`, paths relative to the worktree
# root) on the processors, each in OUT/<name>/, at most MAXJ at a time (one thread each). Executable key (read-only):
# v12 = release core-v0.12 processor build, omp = its threaded build (CLAUDE.md; THREADS=n threads per entry). OUT/status.txt: name, exit status, seconds.
# Adapted from ../../mf_check/scripts/run_list.sh (Track E) with the release executable only.
#
#   scripts/run_list.sh <list> [<out>]      (<out> defaults to $NRPIC_RUN_DIR)
#   MAXJ=<n> scripts/run_list.sh ...         at most n entries at a time (default 4)
set -uo pipefail
LIST=$1
OUT=${2:-${NRPIC_RUN_DIR:-}}
declare -A EXE=(
  [v12]=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
  [omp]=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/athena_cpu_omp
  [def]=/data/haiyangw/nrpic/scratch/core/exe/core_defects/athena_cpu
)
if [[ $OUT != /* || ! -d $OUT ]]; then
  echo "run_list.sh: output directory '$OUT' is not an existing absolute path" >&2
  exit 2
fi
ROOT=$(pwd)
export OMP_NUM_THREADS=${THREADS:-1}
: > "$OUT/status.txt"
sha256sum "${EXE[v12]}" "${EXE[omp]}" "${EXE[def]}" > "$OUT/executables.sha256"
cp "$ROOT/$LIST" "$OUT/run.list"
MAXJ=${MAXJ:-4}
while read -r name key deck rest; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  while (( $(jobs -rp | wc -l) >= MAXJ )); do wait -n; done
  exe=${EXE[$key]:-}
  if [[ -z $exe ]]; then echo "$name: unknown executable key $key" >> "$OUT/status.txt"; continue; fi
  mkdir -p "$OUT/$name"
  (
    cd "$OUT/$name" || exit 1
    s0=$(date +%s.%N)
    cp "$ROOT/$deck" .
    # shellcheck disable=SC2086
    "$exe" -i "$ROOT/$deck" $rest -d . > athena.log 2>&1
    rc=$?
    s1=$(date +%s.%N)
    echo "$name exe=$key rc=$rc seconds=$(awk -v a="$s0" -v b="$s1" 'BEGIN{printf "%.1f", b - a}')" >> "$OUT/status.txt"
    exit $rc
  ) &
done < "$LIST"
wait
cat "$OUT/status.txt"
if grep -qv ' rc=0 ' "$OUT/status.txt"; then exit 1; fi
exit 0
