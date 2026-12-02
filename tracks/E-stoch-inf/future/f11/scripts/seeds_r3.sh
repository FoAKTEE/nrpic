#!/bin/bash
# R3 (langevin_box.py) on 32^3 boxes of many seeds, sigma = 1 and 0.1, json only; then seed_stats.py (JOURNAL entry 10).
#   seeds_r3.sh OUT FIRST_SEED NSEEDS
set -e
OUT=$1; S0=$2; NS=$3
F=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f11
for ((j = 0; j < NS; j++)); do
  s=$((S0 + j))
  python3 $F/scripts/langevin_box.py "$OUT" --deck $F/inputs/pa_s1.athinput --nmesh 32 --nmax2 64 --modefile $F/inputs/modes_pa_s1_n64.txt --seed $s --label R3s_s1_$s --no-npz
  python3 $F/scripts/langevin_box.py "$OUT" --deck $F/inputs/pa_s01.athinput --nmesh 32 --nmax2 64 --modefile $F/inputs/modes_pa_s01_n64.txt --seed $s --label R3s_s01_$s --no-npz
done
python3 $F/scripts/seed_stats.py "$OUT" --runs "$OUT" --r2 /data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261202-094013-25df2d9/langevin_r2.json
