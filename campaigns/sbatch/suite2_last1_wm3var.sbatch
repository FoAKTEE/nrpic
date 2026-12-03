#!/usr/bin/env bash
#SBATCH --job-name=var_s2_wm3v
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=256G
#SBATCH --gres=gpu:1
#SBATCH --time=02:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most/slurm_suite2_wm3v_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most/slurm_suite2_wm3v_%j.log

set -euo pipefail
D="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most/wm3_prolate_N500000_var_nrpic"
EXE="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena"
MPIRUN="/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh"

rm -f "$D/.done" "$D/stdout.log" "$D/gpumem.csv" "$D/"*.hst "$D/"*.txt "$D/"*.bin 2>/dev/null || true
echo "=== Starting final Suite 2 run 40/40: wm3_prolate_N500000_var_nrpic on $(hostname -s) job=${SLURM_JOB_ID} ==="
SINGLE_GPU_ID=0 "$MPIRUN" 1 "$D" "$EXE" -i "$D/wm3_prolate_N500000_var_nrpic.athinput" && touch "$D/.done"
echo "=== Final Suite 2 run 40/40 COMPLETED ==="
