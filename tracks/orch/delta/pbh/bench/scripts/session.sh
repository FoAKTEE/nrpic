#!/usr/bin/env bash
# One registered session of a bisection worker on one card (bench/README.md section 4): takes runs from the
# shared state one after another and runs a segment of each (bench_run.sh) in <rundir>/<label>.s<segment>,
# until the state has nothing for it or the lane has less than MIN_LEFT_S (default 1200 s) left for a new run.
# A run of its own still in flight (a task requeued at the end of a lane) is always resumed first.
#
#   session.sh <rundir> <state dir> <athena executable>
#
# Environment: TASK (queue task name; the worker id is its name without ".rN"), TASK_JOB, CARD.
# One registration per session instead of one per run: a registration costs about two minutes of the card.
set -uo pipefail
ulimit -c 0
run=${1:?rundir}; state=${2:?state}; exe=${3:?exe}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
W=${TASK:-manual-$$}
mkdir -p "$run"
log() { echo "$(date -Is) $*" | tee -a "$run/session.log"; }
left() {
  local e
  e=$(squeue -h -j "${TASK_JOB:-0}" -o %e 2>/dev/null | head -1)
  if [[ -n $e && $e != N/A ]]; then echo $(( $(date -d "$e" +%s) - $(date +%s) )); else echo 99999; fi
}
termed=0
trap 'termed=1' TERM INT
n=0
while (( ! termed )); do
  try=0
  while :; do
    peek=$("$PY" "$S/bench_state.py" assign "$state" --worker "$W" --peek) || exit 2
    act=$("$PY" -c "import json,sys; print(json.loads(sys.argv[1])['action'])" "$peek")
    tr=$("$PY" -c "import json,sys; print(json.loads(sys.argv[1]).get('transient', False))" "$peek")
    [[ $act != none ]] && break
    log "nothing now: $peek"
    if [[ $tr == True ]] && (( try < 3 && $(left) > ${MIN_LEFT_S:-1200} )); then try=$((try + 1)); sleep 120; continue; fi
    log "session ends after $n segment(s)"; exit 0
  done
  if [[ $act == new ]] && (( $(left) < ${MIN_LEFT_S:-1200} )); then
    log "less than ${MIN_LEFT_S:-1200} s left in the lane: no new run; session ends after $n segment(s)"; exit 0
  fi
  asg=$("$PY" "$S/bench_state.py" assign "$state" --worker "$W") || exit 2
  log "assigned: $asg"
  read -r act label seg < <("$PY" -c "import json,sys; a=json.loads(sys.argv[1]); print(a['action'], a.get('label','-'), a.get('segment','-'))" "$asg")
  [[ $act == run || $act == resume ]] || { log "nothing to do"; exit 0; }
  bash "$S/bench_run.sh" "$run/$label.s$seg" "$state" "$label" "$exe" &
  child=$!
  while :; do wait "$child"; rc=$?; (( rc > 128 )) && kill -0 "$child" 2>/dev/null && continue; break; done
  n=$((n + 1))
  log "segment $label.s$seg ended rc=$rc"
  (( termed )) && { log "SIGTERM: session ends"; exit 0; }
  # a segment cut by the wall limit leaves its run in flight under this worker: do not start another
  st=$("$PY" -c "import json; print(json.load(open('$state/state.json'))['runs']['$label']['status'])")
  [[ $st == inflight ]] && { log "run $label still in flight (cut): session ends"; exit 0; }
done
