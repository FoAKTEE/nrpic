#!/usr/bin/env bash
# A card task of the phase B bisections (bench/README.md section 4): if the shared state has work for it,
# registers one session (harness/bin/nrpic-run, kind scouting, gate G0) that runs segments of bisection runs
# one after another (session.sh); with nothing to do it ends at once and registers nothing.
#
#   worker.sh <state dir> <athena executable> [purpose prefix]
#
# Run by the card queue (tracks/orch/delta/enqueue.sh) from the production worktree with CARD, TASK and
# TASK_JOB set.
set -uo pipefail
ulimit -c 0
state=${1:?state}; exe=${2:?exe}; pre=${3:-}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=/work/hdd/bfvt/hwang57/nrpic
PY=$REPO/.venv/bin/python3
W=${TASK:-manual-$$}
peek=$("$PY" "$S/bench_state.py" assign "$state" --worker "$W" --peek) || exit 2
echo "$(date -Is) $W peek: $peek"
act=$("$PY" -c "import json,sys; print(json.loads(sys.argv[1])['action'])" "$peek")
tr=$("$PY" -c "import json,sys; print(json.loads(sys.argv[1]).get('transient', False))" "$peek")
[[ $act == none && $tr != True ]] && { echo "nothing to do"; exit 0; }
bench=$("$PY" -c "import json; print(json.load(open('$state/state.json'))['config']['bench'])")
cd "${PROD:-$REPO/wt/prod}" 2>/dev/null || cd "$REPO/wt/prod"
exec harness/bin/nrpic-run submit --kind scouting --gate G0 --cores 1 \
  --purpose "${pre}phase B benchmark $bench (bench/JOURNAL.md): a bisection worker session on one card; each run (amplitude from bench_state.py) in <label>.s<segment>, yes/no by a trapped coordinate sphere on the axes or by the lapse and density (decide.py)" \
  -- /usr/bin/env CUDA_VISIBLE_DEVICES="${CARD:-0}" TASK="$W" TASK_JOB="${TASK_JOB:-}" bash "$S/session.sh" '$NRPIC_RUN_DIR' "$state" "$exe"
