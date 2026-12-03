#!/usr/bin/env bash
#SBATCH --job-name=var_s2_wm3c
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=8
#SBATCH --mem=256G
#SBATCH --gres=gpu:2
#SBATCH --time=00:40:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most/slurm_suite2_wm3c_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most/slurm_suite2_wm3c_%j.log

set -euo pipefail
S2="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite2_wu_most"
EXE="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena"
MPIRUN="/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh"

for idx_nm in "0:wm3_prolate_N500000_wu_most_std" "1:wm3_prolate_N500000_var_nrpic"; do
  gid="${idx_nm%%:*}"
  nm="${idx_nm#*:}"
  d="$S2/$nm"
  ath="$d/$nm.athinput"
  rm -f "$d/.done" "$d/stdout.log" "$d/gpumem.csv" "$d/"*.hst "$d/"*.txt "$d/"*.bin 2>/dev/null || true
  sed -i 's/^max_nmb_per_rank    = .*/max_nmb_per_rank    = 1350/' "$ath"
  (
    echo "[GPU $gid] Starting $nm (max_nmb_per_rank=1350, curv_dt=0.25)"
    SINGLE_GPU_ID="$gid" "$MPIRUN" 1 "$d" "$EXE" -i "$ath" && touch "$d/.done" || echo "[WARN] $nm exited non-zero"
  ) &
done
wait
echo "=== WM-3 1-GPU curv runs COMPLETED ==="
