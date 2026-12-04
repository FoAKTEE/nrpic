#!/bin/bash
# Seed screen on one gpuA100x4 node, four cards, one worker per card (DESIGN 13.2; JOURNAL entry 7 for the
# sizing). NOT submitted by the screen agent: the orchestrator submits, e.g.
#   sbatch --job-name=orch-pbhscreen-m0 --time=04:00:00 \
#          --export=ALL,SCREEN_ENV=/work/hdd/bfvt/hwang57/nrpic/wt/pbh-screen/tracks/orch/delta/pbh/screen/screen_args_m0_1e10.sh \
#          tracks/orch/delta/pbh/screen/screen_a100.sbatch
# SCREEN_ENV is a file that sets SCREEN_OUT (a directory on /work/hdd, never /tmp) and SCREEN_ARGS (the
# arguments of `screen.py run` without --out, --worker, --device). The job is resumable: a resubmission skips
# the finished chunks, so a job that ends at its time limit loses at most one chunk per card.
#SBATCH --account=bfvt-delta-gpu
#SBATCH --partition=gpuA100x4
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=16
#SBATCH --mem=120g
#SBATCH --time=04:00:00
#SBATCH --job-name=orch-pbhscreen
#SBATCH --output=/work/hdd/bfvt/hwang57/nrpic/scratch/orch/pbh-screen/logs/%x-%j.out
set -uo pipefail
here=/work/hdd/bfvt/hwang57/nrpic/wt/pbh-screen/tracks/orch/delta/pbh/screen
source "${SCREEN_ENV:?SCREEN_ENV}"
echo "job $SLURM_JOB_ID on $(hostname -s), $(date -Is); out $SCREEN_OUT"
# leave ten minutes of the time limit for the last chunks and the merge
limit=$(squeue -j "$SLURM_JOB_ID" -h -o %l | awk -F'[-:]' '{ if (NF == 4) print (($1*24+$2)*60+$3)*60+$4; else if (NF == 3) print ($1*60+$2)*60+$3; else print $1*60+$2 }')
export STOP_AFTER=$(( limit - 600 ))
# shellcheck disable=SC2086
"$here/screen_cards.sh" "$SCREEN_OUT" $SCREEN_ARGS
echo "exit $? $(date -Is)"
