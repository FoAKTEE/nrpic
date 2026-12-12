#!/usr/bin/env bash
# Test a of tracks/core/JOURNAL-delta-gauge.md: the bytes on one rank.
#
#   t_a.sh <outdir> <lane job id> <base exe> <new exe> <data dir>
#
# Decks G and A of decks.sh (both run lapse_kdriver = 1), each with the processor MPI executable of the
# source before (base) and after (new) the reduction, one rank each (srun -n 1, Cray MPICH), then
# cmp_bytes.py base new. Exit 0 if no file is in the class "other" in either deck.
set -uo pipefail
ulimit -c 0
out=${1:?}; LANE=${2:?}; base=${3:?}; new=${4:?}; DATA=${5:?}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); WT=$(cd "$S/../../../../.." && pwd)
D0=$out; mkdir -p "$out"; PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
source "$S/decks.sh"
make_decks "$out"
read -ra P <<< "$(pool)"; echo "pool ${P[*]}"
fail=0
for deck in G A; do
  run "$out/$deck/base" "$base" 1 "${P[0]}" $deck || fail=1 &
  run "$out/$deck/new"  "$new"  1 "${P[1]}" $deck || fail=1 &
  wait
done
for d in "$out"/*/base "$out"/*/new; do grep -q "run_case exit 0" "$d/athena.log" || { echo "FAILED RUN $d"; fail=1; }; done
: > "$out/a.txt"
for deck in G A; do
  echo "== $deck: base $(tail -1 "$out/$deck/base/athena.log"), new $(tail -1 "$out/$deck/new/athena.log")" >> "$out/a.txt"
  "$PY" "$S/cmp_bytes.py" "$out/$deck/base" "$out/$deck/new" >> "$out/a.txt" 2>&1 || fail=1
done
cat "$out/a.txt"
exit $fail
