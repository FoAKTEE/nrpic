#!/usr/bin/env bash
# One segment of one benchmark run (bench/README.md section 4), restartable across the hourly lanes.
#
#   bench_run.sh <rundir> <state dir> <label> <athena executable>
#
# The run's chain directory (from the bisection state) carries what passes between segments: the data file
# and its record (data.json), the restart files of cut segments, segments.txt, `extended`, and final.json
# once the run is decided. A segment:
#   1. makes the data on the first segment (make_bench_data.py, on the node's processors);
#   2. starts AthenaK from the deck, or from the newest restart file of the chain;
#   3. every 30 s applies decide.py to all segments of the run; on COLLAPSE or DISPERSAL it writes
#      final.json, kills AthenaK (SIGKILL: no restart file is needed) and records the outcome in the state;
#   4. if AthenaK reaches tlim undecided: once, continues to tlim_ext; then records UNDECIDED;
#   5. if the wall limit (the lane's end less 4 minutes) or SIGTERM cuts it: links the restart file into the
#      chain and ends with status 0; the next segment (the requeued task, or a worker that takes the run
#      over) continues from there.
# Environment: TASK_JOB (the Slurm job of the queue worker, for its end time); WALL_S (seconds for AthenaK,
# default from the job's end, else 3000); PY (python with numpy).
set -uo pipefail
ulimit -c 0
run=${1:?rundir}; state=${2:?state}; label=${3:?label}; exe=${4:?exe}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PY=${PY:-/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3}
mkdir -p "$run"
log() { echo "$(date -Is) $*" | tee -a "$run/bench_run.log"; }
get() { "$PY" -c "import json,sys; s=json.load(open('$state/state.json')); c=s['config']; r=s['runs']['$label']; print(eval(sys.argv[1]))" "$1"; }
chain=$(get "r['chain']"); amp=$(get "r['amp']"); prof=$(get "c['profile']"); deck=$(get "c['deck']")
fn=$(get "c['file_n']"); tlim=$(get "c['tlim']"); tlim_ext=$(get "c['tlim_ext']"); eps=$(get "c['eps']")
box=$(get "c['box']"); rm=$(get "c['rm']"); extra=$(get "' '.join(c['extra'])")
mkdir -p "$chain"
[[ -e $chain/final.json ]] && { log "run $label already decided: $(cat "$chain/final.json" | head -c 200)"; exit 0; }
# one segment at a time per chain (sign of life every minute; a lock without one for 5 minutes is taken over)
if ! mkdir "$chain/lock" 2>/dev/null; then
  age=$(( $(date +%s) - $(stat -c %Y "$chain/lock/beat" 2>/dev/null || stat -c %Y "$chain/lock" 2>/dev/null || date +%s) ))
  (( age < 300 )) && { log "another segment holds $chain (sign of life $age s ago): nothing to do"; exit 0; }
  log "lock of $chain without a sign of life for $age s: taken over"
fi
touch "$chain/lock/beat"
( while sleep 60; do touch "$chain/lock/beat" 2>/dev/null || exit 0
    "$PY" "$S/bench_state.py" beat "$state" --label "$label" >/dev/null 2>&1; done ) &
beat=$!
apid=; mon=; killed=0; termed=0
cleanup() { kill $beat 2>/dev/null; [[ -n $mon ]] && kill "$mon" 2>/dev/null; rm -f "$chain/lock/beat"; rmdir "$chain/lock" 2>/dev/null; }
trap cleanup EXIT
on_term() { termed=1; [[ -n $apid ]] && kill -TERM "$apid" 2>/dev/null; }
trap on_term TERM INT
echo "$run" >> "$chain/segments.txt"
runs=$(paste -sd, "$chain/segments.txt")
log "run $label amp=$amp profile=$prof segment=$(wc -l < "$chain/segments.txt") chain=$chain"

# 1. data
if [[ ! -e $chain/data.json ]]; then
  log "making the data: n=$fn"
  "$PY" "$S/make_bench_data.py" "$run/data.nrcosmo2" --profile "$prof" --amp "$amp" --n "$fn" --rm "$rm" \
      --box "$box" --eps "$eps" --workers 16 > "$run/data.json.tmp" 2> "$run/data.err" || { log "data FAILED"; cat "$run/data.err"; exit 3; }
  mv "$run/data.json.tmp" "$run/data.json"
  ln -f "$run/data.nrcosmo2" "$chain/data.nrcosmo2" && cp "$run/data.json" "$chain/data.json"
  log "data: $(cat "$run/data.json" | head -c 400)"
fi
hubble=$("$PY" -c "import json; print(repr(json.load(open('$chain/data.json'))['hubble']))")

# wall limit for AthenaK: the lane's end less 4 minutes
if [[ -z ${WALL_S:-} ]]; then
  WALL_S=3000
  if [[ -n ${TASK_JOB:-} ]]; then
    e=$(squeue -h -j "$TASK_JOB" -o %e 2>/dev/null | head -1)
    [[ -n $e && $e != N/A ]] && WALL_S=$(( $(date -d "$e" +%s) - $(date +%s) - 240 ))
  fi
fi

while :; do
  T=$tlim; [[ -e $chain/extended ]] && T=$tlim_ext
  left=$(( WALL_S - SECONDS ))
  (( left < 180 )) && { log "less than 3 minutes of wall time left: segment ends"; exit 0; }
  wall=$(printf '%02d:%02d:%02d' $((left / 3600)) $((left % 3600 / 60)) $((left % 60)))
  last=$(ls "$chain"/*.rst 2>/dev/null | sort | tail -1)
  if [[ -n $last ]]; then args=(-r "$last" time/tlim="$T")
  else args=(-i "$deck" problem/id_file="$chain/data.nrcosmo2" problem/hubble="$hubble" time/tlim="$T" $extra); fi
  log "athena ${args[*]} -t $wall"
  if command -v nvidia-smi >/dev/null && nvidia-smi -L >/dev/null 2>&1; then
    nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu --format=csv,noheader,nounits -lms 2000 \
        >> "$run/athena.gpumem.csv" 2>/dev/null &
    mon=$!
  fi
  ( cd "$run" && exec "$exe" "${args[@]}" -d "$run" -t "$wall" ) >> "$run/athena.log" 2>&1 &
  apid=$!
  dec=undecided
  while kill -0 "$apid" 2>/dev/null; do
    sleep 30
    # AthenaK writes every output at a fresh start, the restart file too (rst/<base>.00000.rst, 2.4 GB on
    # M16); it is never needed (the data file is kept), so it goes once the run has left t = 0
    if [[ -z $last && -e $run/rst/bench.00000.rst ]] && [[ -n $(ls "$run"/tab/*.z4cx.00001.tab 2>/dev/null) ]]; then
      rm -f "$run/rst/bench.00000.rst"
    fi
    "$PY" "$S/decide.py" "$runs" --tlim "$T" --box "$box" --json "$run/decision.json" ${BENCH_FORCE_AT:+--force-at $BENCH_FORCE_AT} > /dev/null 2>> "$run/decide.err"
    dec=$("$PY" -c "import json; print(json.load(open('$run/decision.json'))['decision'])" 2>/dev/null || echo undecided)
    if [[ $dec == collapse || $dec == dispersal ]]; then
      log "decided while running: $dec; AthenaK stopped"
      killed=1; kill -KILL "$apid" 2>/dev/null; break
    fi
  done
  while :; do wait "$apid"; rc=$?; (( rc > 128 )) && kill -0 "$apid" 2>/dev/null && continue; break; done
  [[ -n $mon ]] && { kill "$mon" 2>/dev/null; mon=; }
  "$PY" "$S/decide.py" "$runs" --tlim "$T" --box "$box" --json "$run/decision.json" ${BENCH_FORCE_AT:+--force-at $BENCH_FORCE_AT} > /dev/null 2>> "$run/decide.err"
  dec=$("$PY" -c "import json; print(json.load(open('$run/decision.json'))['decision'])" 2>/dev/null || echo failed)
  reason=$("$PY" -c "import json; print(json.load(open('$run/decision.json')).get('reason',''))" 2>/dev/null)
  newest=$(ls "$run"/rst/*.rst 2>/dev/null | sort | tail -1)
  log "athena ended rc=$rc decision=$dec reason=$reason $(grep -h '^time=.*cycle=' "$run/athena.log" | tail -1)"
  if [[ $dec == collapse || $dec == dispersal ]]; then
    cp "$run/decision.json" "$chain/final.json"
    "$PY" "$S/bench_state.py" record "$state" --label "$label" --decision "$chain/final.json" | tee -a "$run/bench_run.log"
    exit 0
  fi
  [[ -n $newest ]] && ln -f "$newest" "$chain/$(basename "$newest")"
  if (( termed )) || grep -q "Terminating on wall clock limit\|Terminating on signal SIGTERM" "$run/athena.log"; then
    log "segment cut (wall limit or SIGTERM); the next segment continues from $(basename "${newest:-none}")"
    exit 0
  fi
  if [[ $reason == at_tlim ]] && grep -q "Terminating on time limit" "$run/athena.log"; then
    if [[ ! -e $chain/extended ]]; then
      touch "$chain/extended"; log "undecided at tlim = $T: extended once to $tlim_ext"; continue
    fi
    cp "$run/decision.json" "$chain/final.json"
    "$PY" "$S/bench_state.py" record "$state" --label "$label" --decision "$chain/final.json" | tee -a "$run/bench_run.log"
    exit 0
  fi
  log "AthenaK failed (rc=$rc); recorded as failed"
  "$PY" -c "import json; d=json.load(open('$run/decision.json')); d['decision']='failed'; d['rc']=$rc; json.dump(d,open('$chain/final.json','w'))"
  "$PY" "$S/bench_state.py" record "$state" --label "$label" --decision "$chain/final.json" | tee -a "$run/bench_run.log"
  exit 1
done
