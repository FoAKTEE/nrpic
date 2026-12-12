#!/usr/bin/env bash
# Processor test of the production path of a card task (bench/JOURNAL.md entry 6, P-T5): worker.sh with a
# fresh test state on the 32^3 deck and the serial executable; worker.sh registers one session through
# harness/bin/nrpic-run from wt/prod, as a card task does. Not a registered run itself (the session is).
#
#   test_worker.sh <outdir>
set -uo pipefail
ulimit -c 0
out=${1:?outdir}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
exe=/work/hdd/bfvt/hwang57/nrpic/scratch/orch/bench/bin/athena_cpu
deck=$(cd "$S/../decks" && pwd)/bench_test_cpu.athinput
mkdir -p "$out"
cat > "$out/config_TW.json" <<CFG
{"bench": "TW", "profile": "G", "deck": "$deck", "file_n": 32, "tlim": 0.5, "tlim_ext": 1.0, "eps": 0.1,
 "box": 92.0, "rm": 10.0, "extra": [], "target": 0.01, "grid": 0.0001, "initial": [0.8],
 "spacing": 0.1, "max_runs": 1, "max_ahead": 2, "stale_s": 1800, "chains": "$out/chains_TW"}
CFG
"$PY" "$S/bench_state.py" init "$out/state_TW" --config "$out/config_TW.json"
TASK=11-bench-test-w01-TW TASK_JOB=${LANE:-} CARD=0 bash "$S/worker.sh" "$out/state_TW" "$exe" "TEST of the card-task path (not a benchmark): "
echo "worker.sh exit $?"
"$PY" "$S/bench_state.py" status "$out/state_TW"
TASK=11-bench-test-w02-TW bash "$S/worker.sh" "$out/state_TW" "$exe"
echo "second worker (nothing to do) exit $?"
