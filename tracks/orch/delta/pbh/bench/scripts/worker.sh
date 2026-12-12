#!/usr/bin/env bash
# A card task of the phase B bisection (bench/README.md section 4): asks the shared state for a run, then
# runs one segment of it as a registered run (harness/bin/nrpic-run, kind scouting, gate G0).
#
#   worker.sh <state dir> <athena executable> [purpose prefix]
#
# Run by the card queue (tracks/orch/delta/enqueue.sh) from the production worktree with CARD, TASK and
# TASK_JOB set. With nothing to do (bracket at its target, runs in flight closing it, or max_runs spent) it
# ends at once with status 0 and registers nothing.
set -uo pipefail
ulimit -c 0
state=${1:?state}; exe=${2:?exe}; pre=${3:-}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=/work/hdd/bfvt/hwang57/nrpic
PY=$REPO/.venv/bin/python3
W=${TASK:-manual-$$}
peek=$("$PY" "$S/bisect.py" assign "$state" --worker "$W" --peek) || exit 2
echo "$(date -Is) $W peek: $peek"
act=$("$PY" -c "import json,sys; print(json.loads(sys.argv[1])['action'])" "$peek")
[[ $act == none ]] && { echo "nothing to do"; exit 0; }
asg=$("$PY" "$S/bisect.py" assign "$state" --worker "$W") || exit 2
echo "$(date -Is) $W assigned: $asg"
read -r act label amp seg bench < <("$PY" -c "import json,sys; a=json.loads(sys.argv[1]); print(a['action'], a.get('label','-'), a.get('amp','-'), a.get('segment','-'), a.get('bench','-'))" "$asg")
[[ $act == run || $act == resume ]] || { echo "nothing to do"; exit 0; }
cd "${PROD:-$REPO/wt/prod}" 2>/dev/null || cd "$REPO/wt/prod"
exec harness/bin/nrpic-run submit --kind scouting --gate G0 --cores 1 \
  --purpose "${pre}phase B benchmark $bench (bench/JOURNAL.md), bisection run $label at amplitude $amp, segment $seg: yes/no by a trapped coordinate sphere on the axes or by the lapse and density (decide.py)" \
  -- /usr/bin/env CUDA_VISIBLE_DEVICES="${CARD:-0}" TASK_JOB="${TASK_JOB:-}" bash "$S/bench_run.sh" '$NRPIC_RUN_DIR' "$state" "$label" "$exe"
