#!/usr/bin/env bash
#SBATCH --job-name=var_s2_fin8
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=00:45:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most/slurm_suite2_fin8_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most/slurm_suite2_fin8_%j.log

set -euo pipefail
S2="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most"
EXE="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena"
MPIRUN="/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh"

RUNS=(
  wm1_kerr_kerr_schild_midpoint
  wm1_kerr_kerr_schild_boris
  wm1_kerr_kerr_schild_gl4
  wm1_kerr_lattice_midpoint
  wm1_kerr_lattice_boris
  wm1_kerr_lattice_gl4
  wm3_prolate_N500000_wu_most_std
  wm3_prolate_N500000_var_nrpic
)

for gid in "${!RUNS[@]}"; do
  nm="${RUNS[$gid]}"
  d="$S2/$nm"
  ath="$d/$nm.athinput"
  rm -f "$d/.done" "$d/stdout.log" "$d/gpumem.csv" "$d/"*.hst "$d/"*.txt "$d/"*.bin 2>/dev/null || true
  (
    echo "[GPU $gid] Starting $nm"
    SINGLE_GPU_ID="$gid" "$MPIRUN" 1 "$d" "$EXE" -i "$ath" && touch "$d/.done" || echo "[WARN] $nm exited non-zero"
  ) &
done
wait
echo "=== Suite 2 Final 8 Single-GPU Runs COMPLETED ==="
