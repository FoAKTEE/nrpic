#!/bin/bash
# Byte regression of the defects branch against release core-v0.12 on processors: the 75 items of
# analysis/release/regress_v04.py and the decks of problems/scalar (decks_bytes.py).
#   run_regress.sh <outdir> <new exe> <base exe> <cores>
set -u
O=$1; NEW=$2; OLD=$3; NC=$4
P=tracks/core/analysis
python3 $P/release/regress_v04.py --base "$OLD" --new "$NEW" --out "$O/regress" --cores "$NC" > "$O/regress.log" 2>&1
echo "regress_v04 rc=$?" | tee "$O/rc.txt"
tail -4 "$O/regress.log"
python3 $P/defects/decks_bytes.py --base "$OLD" --new "$NEW" --out "$O/decks" --cores "$NC" > "$O/decks.log" 2>&1
echo "decks_bytes rc=$?" | tee -a "$O/rc.txt"
tail -30 "$O/decks.log"
