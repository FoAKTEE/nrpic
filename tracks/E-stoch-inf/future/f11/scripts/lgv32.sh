#!/bin/bash
# The paired Langevin reference R3 (langevin_box.py) for the three 32^3 members P32L, P32a, P32b (JOURNAL entries 6, 8).
set -e
OUT=$1
F=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f11
python3 $F/scripts/langevin_box.py "$OUT" --deck $F/inputs/pa_s1.athinput --nmesh 32 --nmax2 64 --modefile $F/inputs/modes_pa_s1_n64.txt --scale 1e-3 --label R3v2_P32L
python3 $F/scripts/langevin_box.py "$OUT" --deck $F/inputs/pa_s1.athinput --nmesh 32 --nmax2 64 --modefile $F/inputs/modes_pa_s1_n64.txt --label R3v2_P32a
python3 $F/scripts/langevin_box.py "$OUT" --deck $F/inputs/pa_s01.athinput --nmesh 32 --nmax2 64 --modefile $F/inputs/modes_pa_s01_n64.txt --label R3v2_P32b
