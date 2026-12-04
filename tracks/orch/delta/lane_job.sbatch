#!/bin/bash
# Holder job of one lane (interactive or batch), submitted by tracks/orch/delta/keeper.sh with every
# option on the sbatch command line. On card nodes it starts one step with one task per node running
# tracks/orch/delta/node_worker.sh (all cards of the node, --overlap so that benchmark steps can still
# be started with `srun --jobid=<id> --overlap`); then it holds the allocation until the time limit.
# A file NO_WORKERS in the queue directory makes it hold without workers.
#SBATCH --output=/work/hdd/bfvt/hwang57/nrpic/scratch/orch/alloc/%x-%j.out
REPO=/work/hdd/bfvt/hwang57/nrpic
QUEUE=${QUEUE:-$REPO/scratch/orch/queue}
W=$REPO/tracks/orch/delta/node_worker.sh
echo "lane_job $SLURM_JOB_ID ($SLURM_JOB_PARTITION) nodes=$SLURM_JOB_NODELIST gpus/node=${SLURM_GPUS_ON_NODE:-0} start $(date -Is)"
if (( ${SLURM_GPUS_ON_NODE:-0} > 0 )) && [[ -x $W && ! -e $QUEUE/NO_WORKERS ]]; then
  srun --overlap -N "$SLURM_JOB_NUM_NODES" --ntasks-per-node=1 --gpus-per-node="$SLURM_GPUS_ON_NODE" \
       --gpu-bind=none -c $(( SLURM_CPUS_ON_NODE - 4 )) --mem=0 "$W" &
  echo "workers started (step pid $!)"
fi
end=$(squeue -h -j "$SLURM_JOB_ID" -o %e | head -1)
sleep $(( $(date -d "$end" +%s) - $(date +%s) ))
