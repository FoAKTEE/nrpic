#!/usr/bin/env bash
#SBATCH --job-name=var_s4_128
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=01:05:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite4_dec_gpg_extremal/slurm_suite4_128_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite4_dec_gpg_extremal/slurm_suite4_128_%j.log

set -euo pipefail
S4="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite4_dec_gpg_extremal"
EXE="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena"
MPIRUN="/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh"

echo "=== Suite 4 [-128,128]^3 GPG completion wave started on $(hostname -s) job=${SLURM_JOB_ID} ==="

patch_128() {
  local nm="$1"
  local frz_c="$2"
  local tlim="$3"
  local d="$S4/$nm"
  local ath="$d/$nm.athinput"
  rm -f "$d/.done" "$d/stdout.log" "$d/gpumem.csv" "$d/"*.hst "$d/"*.txt "$d/"*.bin 2>/dev/null || true
  sed -i \
    -e 's/^nx1    = 64$/nx1    = 128/' \
    -e 's/^nx2    = 64$/nx2    = 128/' \
    -e 's/^nx3    = 64$/nx3    = 128/' \
    -e 's/^x1min  = -64\.0$/x1min  = -128.0/' \
    -e 's/^x1max  = 64\.0$/x1max  = 128.0/' \
    -e 's/^x2min  = -64\.0$/x2min  = -128.0/' \
    -e 's/^x2max  = 64\.0$/x2max  = 128.0/' \
    -e 's/^x3min  = -64\.0$/x3min  = -128.0/' \
    -e 's/^x3max  = 64\.0$/x3max  = 128.0/' \
    -e 's/min = -12\.0/min = -8.0/g' \
    -e 's/max = 12\.0/max = 8.0/g' \
    -e 's/min = -5\.0/min = -4.0/g' \
    -e 's/max = 5\.0/max = 4.0/g' \
    -e '/^subcell_limit/d' \
    -e 's/^gpg_alpha_floor = 0\.5$/gpg_alpha_floor = 0.35/' \
    -e 's/^cfl_number = 0\.30$/cfl_number = 0.25/' \
    -e 's/^diss            = 0\.4$/diss            = 0.2/' \
    -e 's/^emv_freeze_alpha        = .*/emv_freeze_alpha        = 0.002/' \
    -e "s/^emv_freeze_chi          = .*/emv_freeze_chi          = ${frz_c}/" \
    -e "s/^tlim       = .*/tlim       = ${tlim}/" \
    "$ath"
}

patch_128 D_dec_gpg_tetrad_q098   0.0    38.0
patch_128 D_dec_gpg_tetrad_q0999  0.0    38.0
patch_128 L7_q0999                0.0    38.0
patch_128 L8_q09995               0.0    38.0
sed -i 's/^p_in          = .*/p_in          = 0.325/' "$S4/L8_q09995/L8_q09995.athinput"
patch_128 L9_q100_mp_eq           0.0    36.0
patch_128 KU_1_pin000             0.0    38.0
patch_128 KU_4_pin115             0.0    38.0
patch_128 C2_dec_gpg_kn_near_ext  0.0    36.0

RUNS=(
  D_dec_gpg_tetrad_q098
  D_dec_gpg_tetrad_q0999
  L7_q0999
  L8_q09995
  L9_q100_mp_eq
  KU_1_pin000
  KU_4_pin115
  C2_dec_gpg_kn_near_ext
)

for gid in "${!RUNS[@]}"; do
  nm="${RUNS[$gid]}"
  d="$S4/$nm"
  ath="$d/$nm.athinput"
  (
    echo "[GPU $gid] Starting $nm ([-128,128]^3)"
    SINGLE_GPU_ID="$gid" "$MPIRUN" 1 "$d" "$EXE" -i "$ath" && touch "$d/.done"
  ) &
done
wait

echo "=== Suite 4 [-128,128]^3 GPG completion wave FINISHED ==="
