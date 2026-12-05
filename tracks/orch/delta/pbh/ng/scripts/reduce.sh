#!/bin/bash
# registered reduction of the finished members of one ensemble: reduce.sh m0 | m1 <tag>   [lane var, default LANE_cpuint]
ulimit -c 0
cd /work/hdd/bfvt/hwang57/nrpic
source scratch/orch/alloc/current.env
R=/work/hdd/bfvt/hwang57/nrpic
S=$R/wt/pbh-ng/tracks/orch/delta/pbh/ng/scripts
Q=$R/scratch/orch/queue
H=$(git -C wt/pbh-ng rev-parse --short HEAD)
if [[ $1 == m0 ]]; then
  ens=m0; pat='40-ng-m0-s*'; deck=$R/wt/prod/problems/scalar/usr_stochastic_draws.athinput; nend=15; model=m0
else
  ens=m1_p$2; pat="41-ng-m1-s*-p$2"; deck=$R/tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p$2_n128.athinput; nend=12; model=m1
fi
dirs=()
for f in $Q/done/*__$pat; do
  [[ -e $f ]] || continue
  t=${f##*__}
  id=$(grep -h "^finished orch-.*completed" $Q/logs/$t.*.log 2>/dev/null | tail -1 | awk '{print $2}' | tr -d ':')
  [[ -n $id && ! -e $R/scratch/orch/ng/$ens/members/$id.npz ]] && dirs+=($R/scratch/orch/$id)
done
echo "$ens: ${#dirs[@]} members to reduce"
(( ${#dirs[@]} )) || exit 0
lane=${LANE_OVERRIDE:-$LANE_cpuint}
srun --jobid=$lane --overlap -N1 -n1 -c 16 --mem=60g ${NODE_OPT:-} harness/bin/nrpic-run submit --kind scouting --gate G0 --cores 16 --purpose "pbh-ng reduction of ${#dirs[@]} plain members of ensemble $ens to estimator inputs and zeta maps in scratch/orch/ng/$ens (journal entry 7); code delta/pbh-ng $H" -- python $S/reduce_members.py $R/scratch/orch/ng/$ens --model $model --deck $deck --root $R --n-end $nend --nproc 16 "${dirs[@]}" < /dev/null
