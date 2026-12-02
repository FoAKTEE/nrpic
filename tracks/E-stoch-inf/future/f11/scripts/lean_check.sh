#!/bin/bash
# The card dump settings (cadence 0.2, lean dump) read and compared cell by cell with P32a's read (cadence 0.1,
# full dump) of the same draws (JOURNAL entry 13).
#   lean_check.sh OUT MEMBER_DIR P32A_NPZ
set -e
OUT=$1; M=$2; REF=$3
F=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f11
python3 $F/scripts/read_run.py "$OUT" --member "$M" --scenario paperA --deck $F/inputs/pa_s1_lean.athinput --base pa --tstar 1,2,3,4 --label P32lean
python3 $F/scripts/cmp_reads.py "$OUT" --a "$OUT/P32lean.npz" --b "$REF" --label cmp_lean_P32a
