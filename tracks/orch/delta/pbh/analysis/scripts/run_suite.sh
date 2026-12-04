#!/bin/bash
# The phase-A suite as one run: pytest (every case cached under OUT/cases), the numbers the journal quotes,
# and one figure per module made from the same cached numbers.
#   scripts/run_suite.sh OUT        (registered: nrpic-run submit ... -- bash <this> '$NRPIC_RUN_DIR')
# Exit status 0 when the suite RAN and the figures exist; the tests' own status is in OUT/pytest.exit and
# OUT/pytest.log (some clauses are on record as failing, JOURNAL.md).
set -u
OUT=$1
HERE=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$OUT/cases" "$OUT/fig"
export PBH_CASE_CACHE="$OUT/cases" OMP_NUM_THREADS=${OMP_NUM_THREADS:-16} MPLBACKEND=Agg
cd "$HERE"
python -m pytest -q -p no:cacheprovider --junitxml="$OUT/junit.xml" tests > "$OUT/pytest.log" 2>&1
echo $? > "$OUT/pytest.exit"
tail -n 25 "$OUT/pytest.log"
python scripts/show_numbers.py "$OUT/cases" > "$OUT/numbers.txt" 2>&1 || exit 3
python scripts/show_alloc.py "$OUT/cases" > "$OUT/alloc.txt" 2>&1 || exit 5
python scripts/make_figures.py "$OUT/fig" || exit 4
ls "$OUT/fig"
