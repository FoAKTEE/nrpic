#!/usr/bin/env bash
# Processor test of the bench scripts (bench/JOURNAL.md entry 2, prediction P-T3), with the serial processor
# executable and the 32^3 deck bench_test_cpu.athinput (no physics is read from it).
#
#   test_plumbing.sh <outdir>
#
# (a) a run that reaches tlim undecided, is extended once and is recorded UNDECIDED;
# (b) a run stopped while running by a decision (forced at t >= 2 by BENCH_FORCE_AT) and recorded;
# (c) a run cut by the wall limit (WALL_S = 240), then resumed by the same worker from its restart file and
#     decided (forced) in its second segment;
# (d) a session (session.sh) that takes two runs (forced at t >= 1) and ends when max_runs is spent;
# then the bisection states.
set -uo pipefail
ulimit -c 0
out=${1:?outdir}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
exe=/work/hdd/bfvt/hwang57/nrpic/scratch/orch/bench/bin/athena_cpu
deck=$(cd "$S/../decks" && pwd)/bench_test_cpu.athinput
mkdir -p "$out"
cfg() {  # <bench> <tlim> <tlim_ext>
  cat > "$out/config_$1.json" <<EOF
{"bench": "$1", "profile": "G", "deck": "$deck", "file_n": 32, "tlim": $2, "tlim_ext": $3, "eps": 0.1,
 "box": 92.0, "rm": 10.0, "extra": [], "target": 0.01, "grid": 0.0001, "initial": [0.8, 0.7, 0.9],
 "spacing": 0.1, "max_runs": 3, "max_ahead": 2, "stale_s": 1800, "chains": "$out/chains_$1"}
EOF
  "$PY" "$S/bench_state.py" init "$out/state_$1" --config "$out/config_$1.json"
}
lab() { "$PY" -c "import json,sys; print(json.loads(sys.argv[1])['label'])" "$1"; }
fail=0
echo "== (a) tlim, one extension, undecided"
cfg TA 0.5 1.0
a=$("$PY" "$S/bench_state.py" assign "$out/state_TA" --worker wA); echo "$a"
WALL_S=900 bash "$S/bench_run.sh" "$out/a1" "$out/state_TA" "$(lab "$a")" "$exe" || fail=1
echo "== (b) decided while running"
cfg TB 30.0 40.0
b=$("$PY" "$S/bench_state.py" assign "$out/state_TB" --worker wB); echo "$b"
BENCH_FORCE_AT=2.0 WALL_S=900 bash "$S/bench_run.sh" "$out/b1" "$out/state_TB" "$(lab "$b")" "$exe" || fail=1
echo "== (c) cut by the wall limit, resumed by the requeued task (worker wC.r1)"
c=$("$PY" "$S/bench_state.py" assign "$out/state_TB" --worker wC); echo "$c"
WALL_S=240 bash "$S/bench_run.sh" "$out/c1" "$out/state_TB" "$(lab "$c")" "$exe" || fail=1
c2=$("$PY" "$S/bench_state.py" assign "$out/state_TB" --worker wC.r1); echo "$c2"
t_cut=$(grep -h '^time=' "$out/c1/athena.log" | tail -1 | sed 's/time=\([^ ]*\).*/\1/')
BENCH_FORCE_AT=$("$PY" -c "print(float('$t_cut') + 1.0)") WALL_S=900 bash "$S/bench_run.sh" "$out/c2" "$out/state_TB" "$(lab "$c2")" "$exe" || fail=1
echo "== (d) a session (session.sh) takes runs until max_runs is spent"
cfg TC 5.0 6.0
TASK=wE BENCH_FORCE_AT=1.0 WALL_S=900 bash "$S/session.sh" "$out/d" "$out/state_TC" "$exe" || fail=1
"$PY" "$S/bench_state.py" status "$out/state_TC"
echo "== state"
"$PY" "$S/bench_state.py" status "$out/state_TA"
"$PY" "$S/bench_state.py" status "$out/state_TB"
"$PY" "$S/bench_state.py" assign "$out/state_TB" --worker wD --peek
for d in a1 b1 c1 c2; do echo "-- $d"; tail -4 "$out/$d/bench_run.log"; ls "$out/$d" | tr '\n' ' '; echo; done
ls -la "$out"/chains_*/*/ | head -40
exit $fail
