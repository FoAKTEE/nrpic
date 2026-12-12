#!/usr/bin/env bash
# One segment of an F6 run (source item C1), restartable across the hourly lanes.
#
#   f6_run.sh <rundir> <exe> <deck> <chain dir> <wall limit hh:mm:ss> [key=value ...]
#
# The chain directory holds what carries from one segment to the next: links to the restart files of
# the finished segments, `segments.txt` (one line per segment), and the marks `finished` (tlim reached)
# or `failed` (AthenaK ended with an error). A segment starts from the newest restart file of the chain,
# or from the deck if there is none; AthenaK stops at the wall limit and writes a restart file. A second
# segment started while one runs (two cards free at once) ends at once with status 0; a lock
# left behind by a killed segment is taken over after five minutes.
# Device memory and the command are recorded by scripts/_athena_job.sh, host memory and wall time by
# GNU time (time.txt).
set -uo pipefail
ulimit -c 0
run=${1:?rundir}; exe=${2:?exe}; deck=${3:?deck}; chain=${4:?chain}; wall=${5:?wall}; shift 5
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd "$here/../../../.." && pwd)
mkdir -p "$run" "$chain"
for m in finished failed; do
  [[ -e $chain/$m ]] && { echo "chain $chain is marked $m: nothing to do" | tee "$run/athena.log"; exit 0; }
done
# The lock carries a sign of life (touched every minute): a lock left by a segment that was killed
# with its lane is taken over after five minutes without one.
if ! mkdir "$chain/lock" 2>/dev/null; then
  age=$(( $(date +%s) - $(stat -c %Y "$chain/lock/beat" 2>/dev/null || stat -c %Y "$chain/lock" 2>/dev/null || date +%s) ))
  if (( age < 300 )); then
    echo "another segment holds $chain (sign of life $age s ago): nothing to do" | tee "$run/athena.log"; exit 0
  fi
  echo "lock of $chain without a sign of life for $age s: taken over" | tee "$run/lock_taken_over.txt"
fi
touch "$chain/lock/beat"
( while sleep 60; do touch "$chain/lock/beat" 2>/dev/null || exit 0; done ) &
beat=$!
trap 'kill $beat 2>/dev/null; rm -f "$chain/lock/beat"; rmdir "$chain/lock" 2>/dev/null' EXIT
[[ $exe == *build_gpu* ]] || export MPICH_GPU_SUPPORT_ENABLED=0
last=$(ls "$chain"/*.rst 2>/dev/null | sort | tail -1)
# (the key=value arguments are passed on a restart too: AthenaK lets the command line change a key)
if [[ -n $last ]]; then args=(-r "$last" "$@"); else args=(-i "$deck" "$@"); fi
t0=$(date +%s)
/usr/bin/time -v -o "$run/time.txt" "$repo/scripts/_athena_job.sh" "$run" "$run/athena.log" "$exe" "${args[@]}" -d "$run" -t "$wall"
rc=$?
t1=$(date +%s)
new=$(ls "$run"/rst/*.rst 2>/dev/null | sort | tail -1)
[[ -n $new ]] && ln -f "$new" "$chain/$(basename "$new")"
state=cut
grep -q "Terminating on time limit" "$run/athena.log" && { state=finished; touch "$chain/finished"; }
[[ $rc -ne 0 ]] && { state=failed; touch "$chain/failed"; }
echo "$(date -Is) run=$run from=${last:-deck} exit=$rc state=$state wall_s=$((t1 - t0)) $(grep -h "^time=.*cycle=" "$run/athena.log" | tail -1) $(grep -h "zone-cycles/cpu_second" "$run/athena.log" | tail -1) newest=$(basename "${new:-none}")" >> "$chain/segments.txt"
tail -1 "$chain/segments.txt"
exit $rc
