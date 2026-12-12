#!/usr/bin/env bash
# Test b, third part (tracks/core/JOURNAL-delta-gauge.md entry 5).
#
#   t_b3.sh <outdir> <lane job id> <base exe> <new exe> <data dir>
#
# The binary dumps of t_b.sh were single precision (AthenaK's default, `size of variable=4`), so they
# resolve differences only to the float's rounding. Here every binary dump has double_precision = true
# (written into the decks: AthenaK refuses a command-line parameter that the deck does not have).
# 1. Deck G: sets g_new (new, 1, 2, 8 ranks) and g_ctl (new, lapse_kdriver = 0, 1, 2, 8 ranks).
# 2. Deck A with particles/deposit_fine_shape = false and particles/region_dcycle = 0 on every rank count
#    (nrpic_mpi.cpp stops on more than one rank with either: not ported) and memory per step for the
#    MeshBlock arrays of max_nmb_per_rank = 256 that every rank allocates (one rank: 3.2 GB; eight ranks
#    were killed at 8 GB in t_b.sh): np1 8 GB, np2 16 GB, np8 40 GB. Sets a_base (1, 8) and a_new (1, 2, 8).
# 3. cmp_bytes.py a_base/np1 a_new/np1; cmp_fields.py as in t_b.sh; analyse_b.py on all sets.
# Exit 0 if every run ended with 0.
set -uo pipefail
ulimit -c 0
out=${1:?}; LANE=${2:?}; base=${3:?}; new=${4:?}; DATA=${5:?}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); WT=$(cd "$S/../../../../.." && pwd)
D0=$out; mkdir -p "$out"; PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
source "$S/decks.sh"
make_decks "$out"
sed -i 's/^file_type = bin$/file_type = bin\ndouble_precision = true/' "$out/g.athinput" "$out/a.athinput"
read -ra P <<< "$(pool)"; echo "pool ${P[*]}"
c1=${P[0]}; c2="${P[1]},${P[2]}"; c8=$(IFS=,; echo "${P[*]:3:8}")
X=(particles/deposit_fine_shape=false particles/region_dcycle=0)
set3() {  # <set> <exe> <deck> [key=value ...]
  local s=$1 exe=$2 deck=$3; shift 3
  run "$out/$s/np1" "$exe" 1 "$c1" "$deck" "$@" &
  run "$out/$s/np2" "$exe" 2 "$c2" "$deck" "$@" &
  run "$out/$s/np8" "$exe" 8 "$c8" "$deck" "$@" &
  wait
}
set3 g_new "$new" G
set3 g_ctl "$new" G z4c/lapse_kdriver=0.0
MEMG=8  run "$out/a_base/np1" "$base" 1 "$c1" A "${X[@]}" &
MEMG=40 run "$out/a_base/np8" "$base" 8 "$c8" A "${X[@]}" &
wait
MEMG=8  run "$out/a_new/np1" "$new" 1 "$c1" A "${X[@]}" &
MEMG=16 run "$out/a_new/np2" "$new" 2 "$c2" A "${X[@]}" &
wait
MEMG=40 run "$out/a_new/np8" "$new" 8 "$c8" A "${X[@]}"
fail=0
for d in "$out"/*/np*; do grep -q "run_case exit 0" "$d/athena.log" || { echo "FAILED RUN $d"; fail=1; }; done
{
  echo "== a np1: base against new (bytes)"
  "$PY" "$S/cmp_bytes.py" "$out/a_base/np1" "$out/a_new/np1"
  for s in g_new g_ctl a_base a_new; do
    for np in 2 8; do
      [[ -d $out/$s/np$np ]] || continue
      echo "== $s: np$np against np1"
      "$PY" "$S/cmp_fields.py" "$out/$s/np1" "$out/$s/np$np" --json "$out/b_${s}_$np.json"
    done
  done
} > "$out/b3.txt" 2>&1
grep -v "tab/" "$out/b3.txt"
"$PY" "$S/analyse_b.py" "$out" "$out/abs.json" g_new g_ctl a_base a_new > "$out/abs.txt" 2>&1 || fail=1
cat "$out/abs.txt"
exit $fail
