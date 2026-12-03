#!/usr/bin/env bash
#SBATCH --job-name=emri2d_scale
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=00:45:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/slurm_scale_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/slurm_scale_%j.log

set -euo pipefail
echo "=== Stage 5A EMRI-2D Scaling Suite started on $(hostname -s) job=${SLURM_JOB_ID} ==="
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g1/.done" ]]; then echo "[g=1] Running /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g1"; SINGLE_GPU_ID=0 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g1" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g1/S_Q100_g1.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g1/.done"; fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g2/.done" ]]; then echo "[g=2] Running /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g2"; "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g2" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g2/S_Q100_g2.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g2/.done"; fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g4/.done" ]]; then echo "[g=4] Running /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g4"; "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g4" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g4/S_Q100_g4.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g4/.done"; fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g8/.done" ]]; then echo "[g=8] Running /weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g8"; "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g8/S_Q100_g8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/scaling_8gpu/S_Q100_g8/.done"; fi
echo "=== Stage 5A Scaling Suite COMPLETED ==="
