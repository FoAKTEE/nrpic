#!/usr/bin/env bash
# Card tasks of source item C1 for the Delta card queue (tracks/orch/delta/enqueue.sh), prefix 12-.
#
#   enqueue_card.sh f6     the F6 runs, 256^3 files: three segments each, above and below threshold,
#                          then the same from the 64^3 files (the request's original clause)
#   enqueue_card.sh ext    the run above threshold continued from t = 60 to t = 90 (after the F6 runs)
#   enqueue_card.sh f1     F1 on a card: the draft's 32^3 run, and the 8^3 deck of the processor runs
#                          for the comparison of decision 0083 (enqueue after the yardsticks exist)
#
# Every task is a registered run. An F6 segment runs AthenaK for at most 42 minutes of a one-hour
# lane and leaves a restart file for the next (f6_run.sh); segments that find the chain finished end
# at once. Chains: scratch/orch/core-c1/f6/<case>/.
set -euo pipefail
what=${1:?f6, f1 or ext}
REPO=/work/hdd/bfvt/hwang57/nrpic
W=$REPO/wt/core-c1
A=$W/tracks/core/analysis/fluid_cosmo
EXE=$W/.work/build_gpu_c1/src/athena
ENQ=$REPO/tracks/orch/delta/enqueue.sh
D256=$REPO/scratch/orch/orch-20261204-182109-cd31c7e
run='harness/bin/nrpic-run submit --kind scouting --gate G0 --cores 1'
if [[ $what == f6 ]]; then
  for spec in a256:above:n256 b256:below:n256 y64:above:n64 z64:below:n64; do
    IFS=: read -r tag side file <<< "$spec"
    chain=$REPO/scratch/orch/core-c1/f6/${side}_${file}
    for s in 1 2 3; do
      # order in the queue: the first segments of the four chains, the F1 tasks, then the later segments
      "$ENQ" --gpu a100 --raw "12-c1-$((s == 1 ? 1 : s + 1))-f6-$tag-s$s" 3000 "$run --purpose 'C1 test F6 on a card (core-c1 journal entry 6, P-F6): spherical peak q = 1, $side threshold (1.2 or 0.8 delta_c), file $file, root 64^3 with four static levels (288 MeshBlocks), segment $s of the chain ${side}_${file}' -- /usr/bin/env CUDA_VISIBLE_DEVICES=\$CARD $A/f6_run.sh '\$NRPIC_RUN_DIR' $EXE $A/decks/f6_peak_c1.athinput $chain 00:42:00 problem/id_file=$D256/f6_q1_${side}_${file}.nrcosmo2 job/basename=f6_${side}_${file}"
    done
  done
elif [[ $what == f1 ]]; then
  deck=$W/problems/cosmo/flrw_radiation.athinput
  "$ENQ" --gpu a100 --raw 12-c1-2-f1-card8 1200 "$run --purpose 'C1 test F1, card part for decision 0083 (core-c1 journal): the 8^3 deck of the processor run c1 (H_0 dt = 1/128, a = 1 to 100) on a card' -- /usr/bin/env CUDA_VISIBLE_DEVICES=\$CARD scripts/_athena_job.sh '\$NRPIC_RUN_DIR' '\$NRPIC_RUN_DIR/athena.log' $EXE -i $deck mesh/nx1=8 mesh/nx2=8 mesh/nx3=8 meshblock/nx1=8 meshblock/nx2=8 meshblock/nx3=8 time/cfl_number=0.0625"
  "$ENQ" --gpu a100 --raw 12-c1-2-f1-card32 2400 "$run --purpose 'C1 test F1 as the draft has it, on a card (core-c1 journal entry 2, P-F1a to f): homogeneous radiation 32^3, Courant 0.25, a = 1 to 100' -- /usr/bin/env CUDA_VISIBLE_DEVICES=\$CARD scripts/_athena_job.sh '\$NRPIC_RUN_DIR' '\$NRPIC_RUN_DIR/athena.log' $EXE -i $deck"
elif [[ $what == ext ]]; then
  # the run above threshold (256^3 file) continued from its restart file at t = 60 to t = 90, with the
  # finder started at radius 8 (journal entry 12, P-F6e); its own chain, seeded with that restart file
  src=$REPO/scratch/orch/core-c1/f6/above_n256
  chain=$REPO/scratch/orch/core-c1/f6/above_n256_ext
  mkdir -p "$chain"
  rst=$(ls "$src"/*.rst | sort | tail -1)
  [[ -e $chain/$(basename "$rst") ]] || ln "$rst" "$chain/$(basename "$rst")"
  "$ENQ" --gpu a100 --raw 12-c1-5-f6-a256-ext 660 "$run --purpose 'C1 test F6, continuation (core-c1 journal entry 12, P-F6e): the run above threshold from the 256^3 file, from its restart file at t = 60 to t = 90, horizon finder started at radius 8' -- /usr/bin/env CUDA_VISIBLE_DEVICES=\$CARD $A/f6_run.sh '\$NRPIC_RUN_DIR' $EXE $A/decks/f6_peak_c1.athinput $chain 00:08:00 time/tlim=90.0 fastflow/initial_radius_0=8.0"
else
  echo "f6, f1 or ext" >&2; exit 2
fi
