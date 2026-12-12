#!/usr/bin/env bash
# Test b, second part (tracks/core/JOURNAL-delta-gauge.md entry 4).
#
#   t_b2.sh <outdir> <lane job id> <base exe> <new exe> <data dir> <t_b.sh output dir>
#
# 1. Deck A of decks.sh again, with particles/deposit_fine_shape = false on every rank count (with true,
#    nrpic_mpi.cpp stops on more than one rank: not ported) and memory per step for the MeshBlock arrays of
#    max_nmb_per_rank = 256 that every rank allocates (one rank: 3.2 GB in t_b.sh; eight ranks were killed
#    for memory at 8 GB): np1 8 GB, np2 16 GB, np8 40 GB. Sets a_base (np1, np8) and a_new (np1, np2, np8).
# 2. cmp_bytes.py a_base/np1 a_new/np1 (one rank, this variant of A); cmp_fields.py as in t_b.sh.
# 3. analyse_b.py (absolute differences) on the G sets of the t_b.sh run and on the A sets of this run.
# Exit 0 if every run ended with 0.
set -uo pipefail
ulimit -c 0
out=${1:?}; LANE=${2:?}; base=${3:?}; new=${4:?}; DATA=${5:?}; tb=${6:?}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); WT=$(cd "$S/../../../../.." && pwd)
D0=$out; mkdir -p "$out"; PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
source "$S/decks.sh"
make_decks "$out"
read -ra P <<< "$(pool)"; echo "pool ${P[*]}"
c1=${P[0]}; c2="${P[1]},${P[2]}"; c8=$(IFS=,; echo "${P[*]:3:8}")
X=(particles/deposit_fine_shape=false)
fail=0
MEMG=8  run "$out/a_base/np1" "$base" 1 "$c1" A "${X[@]}" &
MEMG=40 run "$out/a_base/np8" "$base" 8 "$c8" A "${X[@]}" &
wait
MEMG=8  run "$out/a_new/np1" "$new" 1 "$c1" A "${X[@]}" &
MEMG=16 run "$out/a_new/np2" "$new" 2 "$c2" A "${X[@]}" &
wait
MEMG=40 run "$out/a_new/np8" "$new" 8 "$c8" A "${X[@]}"
for d in "$out"/a_*/np*; do grep -q "run_case exit 0" "$d/athena.log" || { echo "FAILED RUN $d"; fail=1; }; done
{
  echo "== a np1: base against new (bytes)"
  "$PY" "$S/cmp_bytes.py" "$out/a_base/np1" "$out/a_new/np1"
  for s in a_base a_new; do
    for np in 2 8; do
      [[ -d $out/$s/np$np ]] || continue
      echo "== $s: np$np against np1"
      "$PY" "$S/cmp_fields.py" "$out/$s/np1" "$out/$s/np$np" --json "$out/b_${s}_$np.json"
    done
  done
} > "$out/b2.txt" 2>&1
cat "$out/b2.txt"
"$PY" "$S/analyse_b.py" "$tb" "$out/abs_g.json" g_base g_new g_ctl > "$out/abs_g.txt" 2>&1 || fail=1
"$PY" "$S/analyse_b.py" "$out" "$out/abs_a.json" a_base a_new > "$out/abs_a.txt" 2>&1 || fail=1
cat "$out/abs_g.txt" "$out/abs_a.txt"
exit $fail
