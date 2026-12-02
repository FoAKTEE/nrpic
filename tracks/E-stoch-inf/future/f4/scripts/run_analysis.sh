#!/usr/bin/env bash
# Registered reading of the F4.1 processor set (JOURNAL entries 2, 4, 5): f4_read.py over the five 32^3 runs, then
# f4_zeta.py (delta-N map on STOLAS's end surface) over the same runs. Output: $NRPIC_RUN_DIR (or $1).
set -euo pipefail
OUT=${1:-$NRPIC_RUN_DIR}
S=/data/haiyangw/nrpic/scratch/E-stoch-inf
RUNS=$S/E-20261202-092814-8ccf310,$S/E-20261202-092917-e7142a2,$S/E-20261202-092921-c84f9f6,$S/E-20261202-094138-7070f1c,$S/E-20261202-094531-a9f15a6
NAMES=S32_w02_c10,S32_w02_c05,S32_w02_c025,S32_w01_c025,R32_w02_c05
DECKS=S32_w01_c025:S32_w01_c025b
export OMP_NUM_THREADS=1
python3 tracks/E-stoch-inf/future/f4/scripts/f4_read.py --run "$RUNS" --names "$NAMES" --decks "$DECKS" --out "$OUT" > "$OUT/f4_read.log" 2>&1
python3 tracks/E-stoch-inf/future/f4/scripts/f4_zeta.py --run "$RUNS" --names "$NAMES" --decks "$DECKS" --out "$OUT" > "$OUT/f4_zeta.log" 2>&1
cat "$OUT/f4_read.log" "$OUT/f4_zeta.log"
