#!/bin/bash
# Everything that follows the card members, as registered runs on the processor lane (resumable; run it again
# after every lane hour until it reports nothing to reduce):
#   after_cards.sh            reduce what has finished (M0 and the M1 amplitudes), then measure and draw
# Ensembles live in scratch/orch/ng/<ens>/{members,maps}; numbers and figures in the run directories of the
# measure and figure runs (copy the json and png into ng/results and ng/fig, then LOOK at the figures).
ulimit -c 0
cd /work/hdd/bfvt/hwang57/nrpic
source scratch/orch/alloc/current.env
R=/work/hdd/bfvt/hwang57/nrpic
S=$R/wt/pbh-ng/tracks/orch/delta/pbh/ng/scripts
H=$(git -C wt/pbh-ng rev-parse --short HEAD)
TAGS=${TAGS:-"2e-2 1e-2 5e-3 2e-3 1e-3"}
$S/reduce.sh m0
for t in $TAGS; do $S/reduce.sh m1 $t; done
run() { srun --jobid=$LANE_cpuint --overlap -N1 -n1 -c 1 --mem=16g harness/bin/nrpic-run submit --kind scouting --gate G0 --cores 1 --purpose "$1" -- "${@:2}" < /dev/null; }
OUT=$R/scratch/orch/ng/measure; mkdir -p $OUT
if ls $R/scratch/orch/ng/m0/members/*.npz > /dev/null 2>&1; then
  last=$(ls $R/scratch/orch/$(basename $(ls $R/scratch/orch/ng/m0/members/*.npz | head -1) .npz)/usr.sf.*.modes | tail -1)
  run "pbh-ng measurement of P, B, f_NL, cumulants on the reduced M0 members (journal P-NG-4); code delta/pbh-ng $H" python $S/measure.py $R/scratch/orch/ng/m0 $OUT/m0 --model m0 --linear modes:$last
fi
tags=()
for t in $TAGS; do
  ls $R/scratch/orch/ng/m1_p$t/members/*.npz > /dev/null 2>&1 || continue
  run "pbh-ng measurement of P, B, f_NL, cumulants on the reduced M1 members at P_max = $t (journal P-NG-3); code delta/pbh-ng $H" python $S/measure.py $R/scratch/orch/ng/m1_p$t $OUT/m1_p$t --model m1 --linear m1:$t
  tags+=($t)
done
FIG=$R/scratch/orch/ng/fig; mkdir -p $FIG
[[ -e $OUT/m0.json ]] && run "pbh-ng figure of the M0 ensemble from $OUT/m0; code delta/pbh-ng $H" python $S/fig_nr.py ens $FIG $OUT/m0 m0
for t in "${tags[@]}"; do run "pbh-ng figure of the M1 ensemble at $t; code delta/pbh-ng $H" python $S/fig_nr.py ens $FIG $OUT/m1_p$t m1_p$t; done
asc=$(printf '%s\n' "${tags[@]}" | sort -g | tr '\n' ' ')
(( ${#tags[@]} )) && run "pbh-ng NR side of the left panel of Figure 1 (amplitudes $asc); code delta/pbh-ng $H" python $S/fig_nr.py fig1 $FIG $OUT $asc
