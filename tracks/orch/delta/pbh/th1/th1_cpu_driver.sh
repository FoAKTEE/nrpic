#!/bin/bash
# Runs the processor batches of TH-1 one after the other on the shared processor lane, each as one
# registered run of at most 8 members on 8 cores; waits for a lane with enough time left before each.
# Login node: only srun and waiting.  th1_cpu_driver.sh BATCH [BATCH ...]   (names below)
R=/work/hdd/bfvt/hwang57/nrpic
TH=$R/wt/pbh-th1/tracks/orch/delta/pbh/th1
IN=$R/tracks/orch/delta/pbh/m1/inputs
OV32="mesh/nx1=32 mesh/nx2=32 mesh/nx3=32 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 scalar_field/noise_nmax2=64 scalar_field/dump_dt=0.2386993423114 scalar_field/table_file=$IN/p1e-3/table_caseI_p1e-3.txt scalar_field/noise_mode_file=$IN/p1e-3/modes_caseI_p1e-3_n1024.txt"
M1DECK=$IN/pbh_caseI_p1e-3_n128.athinput
M0DECK=$R/problems/scalar/usr_stochastic_draws.athinput
M0OV="scalar_field/dump_dt=0.35 scalar_field/noise_mode_file=$R/problems/scalar/usr_stochastic_modes.txt"
sc() { local s=$1; shift; local m=""; for x in "$@"; do m="$m $x:sc${s}_s$x:scalar_field/noise_mode_scale=$s"; done; echo "$m"; }
S4="20270001 20270002 20270003 20270004"
wait_lane() { # minutes needed
  while true; do
    source $R/scratch/orch/alloc/current.env
    if [[ -n ${LANE_cpuint:-} ]]; then
      left=$(squeue -j $LANE_cpuint -h -o %L 2>/dev/null); st=$(squeue -j $LANE_cpuint -h -o %T 2>/dev/null)
      if [[ $st == RUNNING && $left == *:* ]]; then
        mins=${left%%:*}; [[ $left == *:*:* ]] && mins=60
        (( 10#$mins >= $1 )) && return 0
      fi
    fi
    sleep 30
  done
}
run() { # minutes purpose deck members overrides
  local need=$1 purpose=$2 deck=$3 members=$4; shift 4
  wait_lane $need
  echo "$(date +%T) start: $purpose (lane $LANE_cpuint, $left left)"
  srun --jobid=$LANE_cpuint --overlap -N1 -n1 -c 8 --mem=24g bash -c "cd $R && harness/bin/nrpic-run submit --kind scouting --gate G0 --cores 8 --purpose '$purpose' -- $TH/th1_ens.sh '\$NRPIC_RUN_DIR' 8 $deck '$members' $*" < /dev/null 2>&1 | grep -E "registered|exit=|ensemble done|finished|rror" | cut -c1-160
}
for b in "$@"; do case $b in
  b32b) run 24 "TH-1 run B32 part 2 (P-TH1-8, journal entry 5): 8 plain NR members of M1 P_max=1e-3 at 32 cells, seeds 20270005-12" $M1DECK "$(seq -s' ' 20270005 20270012)" $OV32 ;;
  c32a) run 24 "TH-1 run C32 part 1 (P-TH1-9, journal entry 5): M1 P_max=1e-3 deck at 32 cells, noise_mode_scale 3.162 and 10, seeds 20270001-4" $M1DECK "$(sc 3.162 $S4)$(sc 10 $S4)" $OV32 ;;
  c32b) run 24 "TH-1 run C32 part 2 (P-TH1-9, journal entry 5): M1 P_max=1e-3 deck at 32 cells, noise_mode_scale 0.01 and 0.3, seeds 20270001-4" $M1DECK "$(sc 0.01 $S4)$(sc 0.3 $S4)" $OV32 ;;
  m0) run 20 "TH-1 run M0-32 (P-TH1-9 M0 part, journal entry 5): usr_stochastic_draws at 32 cells, noise_mode_scale 0.01 and 1, seeds 20270001-4" $M0DECK "$(sc 0.01 $S4)$(sc 1 $S4)" $M0OV ;;
  m0b) run 34 "TH-1 run M0-32 part 2 (journal entry 5): usr_stochastic_draws at 32 cells, noise_mode_scale 0.01 seeds 20270005-8 and 0.1 seeds 20270001-4" $M0DECK "$(sc 0.01 20270005 20270006 20270007 20270008)$(sc 0.1 $S4)" $M0OV ;;
esac; done
echo "$(date +%T) driver done"
