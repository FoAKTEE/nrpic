#!/usr/bin/env bash
# Test b of tracks/core/JOURNAL-delta-gauge.md: independence of the decomposition.
#
#   t_b.sh <outdir> <lane job id> <base exe> <new exe> <data dir>
#
# Deck G (decks.sh) on 1, 2 and 8 ranks with base and with new, and with new and lapse_kdriver = 0 (ctl);
# deck A on 1 and 8 ranks with base, on 1, 2 and 8 ranks with new. Each set's runs are started together
# (1 + 2 + 8 of the 16 processors of the pool). Then cmp_fields.py of every multi-rank run against the
# one-rank run of its set (b.txt, and b_<set>_<np>.json). Exit status: 0 if every run ended with 0.
set -uo pipefail
ulimit -c 0
out=${1:?}; LANE=${2:?}; base=${3:?}; new=${4:?}; DATA=${5:?}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); WT=$(cd "$S/../../../../.." && pwd)
D0=$out; mkdir -p "$out"; PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
source "$S/decks.sh"
make_decks "$out"
read -ra P <<< "$(pool)"; echo "pool ${P[*]}"
c1=${P[0]}; c2="${P[1]},${P[2]}"; c8=$(IFS=,; echo "${P[*]:3:8}")
fail=0
set3() {  # <set> <exe> <deck> [key=value ...]
  local s=$1 exe=$2 deck=$3; shift 3
  run "$out/$s/np1" "$exe" 1 "$c1" "$deck" "$@" || fail=1 &
  run "$out/$s/np2" "$exe" 2 "$c2" "$deck" "$@" || fail=1 &
  run "$out/$s/np8" "$exe" 8 "$c8" "$deck" "$@" || fail=1 &
  wait
}
set3 g_base "$base" G
set3 g_new  "$new"  G
set3 g_ctl  "$new"  G z4c/lapse_kdriver=0.0
run "$out/a_base/np1" "$base" 1 "$c1" A || fail=1 &
run "$out/a_base/np8" "$base" 8 "$c8" A || fail=1 &
wait
set3 a_new "$new" A
for d in "$out"/*/np*; do grep -q "run_case exit 0" "$d/athena.log" || { echo "FAILED RUN $d"; fail=1; }; done
: > "$out/b.txt"
for s in g_base g_new g_ctl a_base a_new; do
  for np in 2 8; do
    [[ -d $out/$s/np$np ]] || continue
    echo "== $s: np$np against np1" >> "$out/b.txt"
    "$PY" "$S/cmp_fields.py" "$out/$s/np1" "$out/$s/np$np" --json "$out/b_${s}_$np.json" >> "$out/b.txt" 2>&1
  done
done
cat "$out/b.txt"
exit $fail
