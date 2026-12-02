#!/bin/bash
# One member of F11 read on uniform-field slices, its paired Langevin reference R3v2 and the cell-by-cell
# comparison (JOURNAL entry 9).
#   analyse_member.sh OUT MEMBER_DIR LABEL DECK NMESH NMAX2 MODEFILE SEED
set -e
OUT=$1; M=$2; LAB=$3; DECK=$4; NM=$5; NQ=$6; MF=$7; SEED=$8
F=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f11
python3 $F/scripts/read_run.py "$OUT" --member "$M" --scenario paperA --deck "$DECK" --base pa --tstar 1,2,3,4 --label "$LAB"
python3 $F/scripts/langevin_box.py "$OUT" --deck "$DECK" --nmesh "$NM" --nmax2 "$NQ" --modefile "$MF" --seed "$SEED" --label "R3v2_$LAB"
python3 $F/scripts/paired.py "$OUT" --lattice "$OUT/$LAB.npz" --reference "$OUT/R3v2_$LAB.npz" --label "pair_$LAB"
