#!/bin/bash
# A 48-hour job that holds one A100 node (4 cards, 64 cores) for the work queue of the Delta port and
# the PBH program. At start it runs tracks/orch/delta/node_worker.sh FROM THE REPOSITORY (not the
# spooled copy), so the worker can be improved while the job waits in the queue. If the worker is
# missing or fails at once, the job keeps the node with sleep, and steps can still be started from a
# login node with `srun --jobid=<id> --overlap`.
#
#   sbatch [--partition=...] tracks/orch/delta/node_job.sbatch
#SBATCH --account=bfvt-delta-gpu
#SBATCH --partition=gpuA100x4
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=16
#SBATCH --mem=240g
#SBATCH --time=48:00:00
#SBATCH --job-name=nrpic-node
#SBATCH --output=/work/hdd/bfvt/hwang57/nrpic/scratch/orch/alloc/%x-%j.out
REPO=/work/hdd/bfvt/hwang57/nrpic
W=$REPO/tracks/orch/delta/node_worker.sh
echo "node_job $SLURM_JOB_ID on $(hostname -s) start $(date -Is) gpus=${SLURM_GPUS_ON_NODE:-?}"
if [[ -x $W ]]; then
  "$W"; echo "node_worker exited with $? at $(date -Is)"
else
  echo "no executable $W: holding the node"
fi
# hold the node until the time limit (steps may still be started with srun --overlap)
sleep $(( 48*3600 ))
