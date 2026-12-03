#!/usr/bin/env bash
#SBATCH --job-name=var_s1_full
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=02:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/slurm_suite1_full_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/slurm_suite1_full_%j.log

set -euo pipefail
echo "=== Suite 1 (full) started on $(hostname -s) job=${SLURM_JOB_ID} ==="
nvidia-smi -L

if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G1/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_wu_most_std_N1000000_G1 (ngpu=1, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G1" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G1/strong_wu_most_std_N1000000_G1.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G1/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G2/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_wu_most_std_N1000000_G2 (ngpu=2, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G2" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G2/strong_wu_most_std_N1000000_G2.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G2/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G4/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_wu_most_std_N1000000_G4 (ngpu=4, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G4" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G4/strong_wu_most_std_N1000000_G4.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G4/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_wu_most_std_N1000000_G8 (ngpu=8, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G8/strong_wu_most_std_N1000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_wu_most_std_N1000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G1/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_var_nrpic_N1000000_G1 (ngpu=1, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G1" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G1/strong_var_nrpic_N1000000_G1.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G1/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G2/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_var_nrpic_N1000000_G2 (ngpu=2, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G2" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G2/strong_var_nrpic_N1000000_G2.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G2/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G4/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_var_nrpic_N1000000_G4 (ngpu=4, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G4" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G4/strong_var_nrpic_N1000000_G4.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G4/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running strong_var_nrpic_N1000000_G8 (ngpu=8, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G8/strong_var_nrpic_N1000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/strong_var_nrpic_N1000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N250000_G1/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_wu_most_std_N250000_G1 (ngpu=1, np=250000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N250000_G1" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N250000_G1/weak_wu_most_std_N250000_G1.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N250000_G1/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N500000_G2/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_wu_most_std_N500000_G2 (ngpu=2, np=500000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N500000_G2" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N500000_G2/weak_wu_most_std_N500000_G2.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N500000_G2/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N1000000_G4/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_wu_most_std_N1000000_G4 (ngpu=4, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N1000000_G4" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N1000000_G4/weak_wu_most_std_N1000000_G4.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N1000000_G4/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N2000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_wu_most_std_N2000000_G8 (ngpu=8, np=2000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N2000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N2000000_G8/weak_wu_most_std_N2000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_wu_most_std_N2000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N250000_G1/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_var_nrpic_N250000_G1 (ngpu=1, np=250000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N250000_G1" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N250000_G1/weak_var_nrpic_N250000_G1.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N250000_G1/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N500000_G2/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_var_nrpic_N500000_G2 (ngpu=2, np=500000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 2 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N500000_G2" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N500000_G2/weak_var_nrpic_N500000_G2.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N500000_G2/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N1000000_G4/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_var_nrpic_N1000000_G4 (ngpu=4, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 4 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N1000000_G4" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N1000000_G4/weak_var_nrpic_N1000000_G4.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N1000000_G4/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N2000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running weak_var_nrpic_N2000000_G8 (ngpu=8, np=2000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N2000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N2000000_G8/weak_var_nrpic_N2000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/weak_var_nrpic_N2000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N100000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_wu_most_std_N100000_G8 (ngpu=8, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N100000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N100000_G8/pscale_wu_most_std_N100000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N100000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N250000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_wu_most_std_N250000_G8 (ngpu=8, np=250000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N250000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N250000_G8/pscale_wu_most_std_N250000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N250000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N500000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_wu_most_std_N500000_G8 (ngpu=8, np=500000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N500000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N500000_G8/pscale_wu_most_std_N500000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N500000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N2000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_wu_most_std_N2000000_G8 (ngpu=8, np=2000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N2000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N2000000_G8/pscale_wu_most_std_N2000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_wu_most_std_N2000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N100000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_nrpic_N100000_G8 (ngpu=8, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N100000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N100000_G8/pscale_var_nrpic_N100000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N100000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N250000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_nrpic_N250000_G8 (ngpu=8, np=250000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N250000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N250000_G8/pscale_var_nrpic_N250000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N250000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N500000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_nrpic_N500000_G8 (ngpu=8, np=500000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N500000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N500000_G8/pscale_var_nrpic_N500000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N500000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N2000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_nrpic_N2000000_G8 (ngpu=8, np=2000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N2000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N2000000_G8/pscale_var_nrpic_N2000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_nrpic_N2000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N100000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_sidm_N100000_G8 (ngpu=8, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N100000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N100000_G8/pscale_var_sidm_N100000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N100000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N250000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_sidm_N250000_G8 (ngpu=8, np=250000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N250000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N250000_G8/pscale_var_sidm_N250000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N250000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N500000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_sidm_N500000_G8 (ngpu=8, np=500000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N500000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N500000_G8/pscale_var_sidm_N500000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N500000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N1000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_sidm_N1000000_G8 (ngpu=8, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N1000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N1000000_G8/pscale_var_sidm_N1000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N1000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N2000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_sidm_N2000000_G8 (ngpu=8, np=2000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N2000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N2000000_G8/pscale_var_sidm_N2000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_sidm_N2000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N100000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_emv_dec_N100000_G8 (ngpu=8, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N100000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N100000_G8/pscale_var_emv_dec_N100000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N100000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N250000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_emv_dec_N250000_G8 (ngpu=8, np=250000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N250000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N250000_G8/pscale_var_emv_dec_N250000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N250000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N500000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_emv_dec_N500000_G8 (ngpu=8, np=500000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N500000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N500000_G8/pscale_var_emv_dec_N500000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N500000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N1000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_emv_dec_N1000000_G8 (ngpu=8, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N1000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N1000000_G8/pscale_var_emv_dec_N1000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N1000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N2000000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running pscale_var_emv_dec_N2000000_G8 (ngpu=8, np=2000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N2000000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N2000000_G8/pscale_var_emv_dec_N2000000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/pscale_var_emv_dec_N2000000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G1/.done" ]]; then
  echo "=== [$(date -Is)] Running parity_wu_most_std_N100000_G1 (ngpu=1, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G1" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G1/parity_wu_most_std_N100000_G1.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G1/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running parity_wu_most_std_N100000_G8 (ngpu=8, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G8/parity_wu_most_std_N100000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_wu_most_std_N100000_G8/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G1/.done" ]]; then
  echo "=== [$(date -Is)] Running parity_var_nrpic_N100000_G1 (ngpu=1, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 1 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G1" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G1/parity_var_nrpic_N100000_G1.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G1/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G8/.done" ]]; then
  echo "=== [$(date -Is)] Running parity_var_nrpic_N100000_G8 (ngpu=8, np=100000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G8" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G8/parity_var_nrpic_N100000_G8.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite1_scaling/parity_var_nrpic_N100000_G8/.done"
fi

echo "=== Suite 1 (full) ALL RUNS COMPLETED ==="
