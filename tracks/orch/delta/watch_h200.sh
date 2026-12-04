#!/usr/bin/env bash
# Runs the H200 benchmarks of journal entry 11 (predictions P-H200a-d) the moment the H200 holder
# job starts, so that its hour (48 charged hours) is used even when nobody is at the terminal:
#   nohup setsid tracks/orch/delta/watch_h200.sh <jobid> > scratch/orch/alloc/watch_h200.log 2>&1 &
# (1) Z4c scaling 1/2/4/8 cards (scaling_mpi.sh, Hopper MPI build); (2) d9a_rot.sh byte identity on
# 1/2/4/8 ranks; (3) card workers on all 8 cards, which take the '# gpu: h200' single-card tasks
# (enqueued beforehand) and then any other task, until the job ends. Stops if the job leaves the queue.
set -uo pipefail
job=${1:?jobid}; REPO=/work/hdd/bfvt/hwang57/nrpic; cd "$REPO" || exit 1
while :; do
  st=$(squeue -h -j "$job" -o %T 2>/dev/null)
  [[ $st == RUNNING ]] && break
  [[ -z $st ]] && { sleep 30; st=$(squeue -h -j "$job" -o %T 2>/dev/null); [[ -z $st ]] && { echo "$(date -Is) job $job gone"; exit 0; }; }
  sleep 30
done
echo "$(date -Is) job $job RUNNING on $(squeue -h -j "$job" -o %N)"
srun --jobid="$job" --overlap -N1 -n1 --gpus=8 nvidia-smi --query-gpu=index,name,memory.total --format=csv,noheader < /dev/null
T=$(date +%Y%m%d-%H%M)
CARDS_PER_NODE=8 MEM_PER_CARD_G=100 tracks/orch/delta/bench/scaling_mpi.sh "$job" tracks/orch/delta/bench/z4c_scaling_h200.cases \
  "scratch/orch/bench-z4c-scaling-h200-$T" "$REPO/.work/build_gpu_mpi_h200_v13/src/athena"
tracks/orch/delta/d9a_rot.sh "$job" "scratch/orch/d9a-rot-h200-$T" 8 \
  "$REPO/.work/build_gpu_mpi_h200_v13/src/athena" "$REPO/.work/build_gpu_h200_v13/src/athena"
echo "$(date -Is) starting workers"
srun --jobid="$job" --overlap -N1 -n1 --gpus=8 --gpu-bind=none -c 12 --mem=0 tracks/orch/delta/node_worker.sh < /dev/null
echo "$(date -Is) workers ended"
