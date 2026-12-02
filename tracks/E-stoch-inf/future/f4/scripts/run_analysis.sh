#!/usr/bin/env bash
# Registered reading of the F4.1 processor set (JOURNAL entries 2, 4-8): f4_read.py over the 32^3 runs, then
# f4_zeta.py (delta-N map on STOLAS's end surface) over the same runs at their last dump, and over dump 3 of
# S32_w02_c10 (Z3 of entry 4). Output: $NRPIC_RUN_DIR (or $1).
# R32_w02_c05 ran on box S's table (entry 6): read for the record; R32b_* are the box R runs.
set -euo pipefail
OUT=${1:-$NRPIC_RUN_DIR}
S=/data/haiyangw/nrpic/scratch/E-stoch-inf
ALLRUNS=$S/E-20261202-092814-8ccf310,$S/E-20261202-092917-e7142a2,$S/E-20261202-092921-c84f9f6,$S/E-20261202-094138-7070f1c,$S/E-20261202-094531-a9f15a6,$S/E-20261202-104928-a55b75d,$S/E-20261202-104948-88f5d6a,$S/E-20261202-112149-a4a07f1
ALLNAMES=S32_w02_c10,S32_w02_c05,S32_w02_c025,S32_w01_c025,R32_w02_c05,R32b_w02_c05,R32b_w02_c025,S64_w02_c05
# optional: a subset (comma-separated names); the run directories are searched in ALLRUNS
NAMES=${F4_NAMES:-$ALLNAMES}
RUNS=$ALLRUNS
DECKS=S32_w01_c025:S32_w01_c025b
export OMP_NUM_THREADS=1
python3 tracks/E-stoch-inf/future/f4/scripts/f4_read.py --run "$RUNS" --names "$NAMES" --decks "$DECKS" --out "$OUT" > "$OUT/f4_read.log" 2>&1
python3 tracks/E-stoch-inf/future/f4/scripts/f4_zeta.py --run "$RUNS" --names "$NAMES" --decks "$DECKS" --out "$OUT" > "$OUT/f4_zeta.log" 2>&1
if [[ ,$NAMES, == *,S32_w02_c10,* ]]; then
  mkdir -p "$OUT/t3"
  python3 tracks/E-stoch-inf/future/f4/scripts/f4_zeta.py --run "$RUNS" --names S32_w02_c10 --dump-index 3 --out "$OUT/t3" > "$OUT/t3/f4_zeta.log" 2>&1
  cat "$OUT/t3/f4_zeta.log"
fi
cat "$OUT/f4_read.log" "$OUT/f4_zeta.log"
