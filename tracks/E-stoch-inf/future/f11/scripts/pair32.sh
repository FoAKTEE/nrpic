#!/bin/bash
# Paired comparison (paired.py) of the three 32^3 members with R3v2 (JOURNAL entry 8).
#   pair32.sh OUT READ_P32L READ_P32a READ_P32b R3V2
set -e
OUT=$1; F=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f11; S=/data/haiyangw/nrpic/scratch/E-stoch-inf
python3 $F/scripts/paired.py "$OUT" --lattice $S/$2/P32L.npz --reference $S/$5/R3v2_P32L.npz --label pair_P32L
python3 $F/scripts/paired.py "$OUT" --lattice $S/$3/P32a.npz --reference $S/$5/R3v2_P32a.npz --label pair_P32a
python3 $F/scripts/paired.py "$OUT" --lattice $S/$4/P32b.npz --reference $S/$5/R3v2_P32b.npz --label pair_P32b
