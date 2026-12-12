#!/usr/bin/env bash
# The card tasks of the phase B bisections (bench/README.md section 4), prefix 11-bench-.
#
#   enqueue_bench.sh init <bench>                 write the bisection state of <bench> (refuses an existing one)
#   enqueue_bench.sh enqueue <bench> <n> [<k0>]   n worker tasks 11-bench-<step>-wNN-<bench> (NN from k0, default 1)
#   enqueue_bench.sh status <bench>
#
# Benches (configurations: the function cfg below; predictions in bench/JOURNAL.md):
#   G16   Gaussian zeta, mesh M16, 64^3 files, eps = 0.1 (coordinate r_m), to a bracket of 1e-3 in mu
#   Q16   Escriva q = 1, mesh M16, 256^3 files, eps = 0.1 (areal r_m), to a bracket of 1e-3 in delta_m
# A worker task takes a run from the shared state when it starts (bench_state.py), runs one segment of it as a
# registered run, and ends; with nothing to do it ends at once. Walltime header 1500 s: a task starts only
# with at least 30 minutes left in the lane (node_worker.sh); a run cut by the lane continues in the next.
set -euo pipefail
REPO=/work/hdd/bfvt/hwang57/nrpic
W=$REPO/wt/pbh-bench
B=$W/tracks/orch/delta/pbh/bench
S=$B/scripts
EXE=$REPO/scratch/orch/bench/bin/athena_gpu_a100
ROOT=$REPO/scratch/orch/bench
ENQ=$REPO/tracks/orch/delta/enqueue.sh
PY=$REPO/.venv/bin/python3
cfg() {
  case $1 in
    G16) cat <<EOF
{"bench": "G16", "step": 1, "profile": "G", "deck": "$B/decks/bench_m16.athinput", "file_n": 64,
 "tlim": 100.0, "tlim_ext": 140.0, "eps": 0.1, "box": 92.0, "rm": 10.0, "extra": [],
 "target": 0.001, "grid": 0.0001, "initial": [0.795, 0.775, 0.815], "spacing": 0.02, "max_runs": 14,
 "max_ahead": 2, "stale_s": 1800, "chains": "$ROOT/chains/G16"}
EOF
    ;;
    Q16) cat <<EOF
{"bench": "Q16", "step": 1, "profile": "Q1", "deck": "$B/decks/bench_m16.athinput", "file_n": 256,
 "tlim": 100.0, "tlim_ext": 140.0, "eps": 0.1, "box": 92.0, "rm": 10.0, "extra": [],
 "target": 0.001, "grid": 0.0001, "initial": [0.4975, 0.4775, 0.5175], "spacing": 0.02, "max_runs": 14,
 "max_ahead": 2, "stale_s": 1800, "chains": "$ROOT/chains/Q16"}
EOF
    ;;
    *) echo "unknown bench $1" >&2; exit 2 ;;
  esac
}
what=${1:?init, enqueue or status}; bench=${2:?bench}
case $what in
  init)
    mkdir -p "$ROOT/state"
    cfg "$bench" > "$ROOT/state/$bench.config.json"
    "$PY" "$S/bench_state.py" init "$ROOT/state/$bench" --config "$ROOT/state/$bench.config.json" ;;
  enqueue)
    n=${3:?n}; k0=${4:-1}
    step=$("$PY" -c "import json; print(json.load(open('$ROOT/state/$bench/state.json'))['config']['step'])")
    for ((k = k0; k < k0 + n; k++)); do
      name=$(printf '11-bench-%s-w%02d-%s' "$step" "$k" "$bench")
      "$ENQ" --gpu a100 --raw "$name" 1500 "bash $S/worker.sh $ROOT/state/$bench $EXE"
    done ;;
  status)
    "$PY" "$S/bench_state.py" status "$ROOT/state/$bench" ;;
  *) echo "init, enqueue or status" >&2; exit 2 ;;
esac
