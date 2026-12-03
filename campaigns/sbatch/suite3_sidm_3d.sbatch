#!/usr/bin/env bash
#SBATCH --job-name=var_s3_sidm
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=04:00:00
#SBATCH --output=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/slurm_suite3_%j.log
#SBATCH --error=/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/slurm_suite3_%j.log

set -euo pipefail
echo "=== Suite 3 3D Randomized-IC SIDM Collapse started on $(hostname -s) job=${SLURM_JOB_ID} ==="

if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_none_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm0_s0_none_triax_N200000_sd20261202 (sigma/m=0.0, op=none, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_none_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_none_triax_N200000_sd20261202/sidm0_s0_none_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_none_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_ap_aw_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm1_s10_ap_aw_triax_N200000_sd20261202 (sigma/m=10.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_ap_aw_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_ap_aw_triax_N200000_sd20261202/sidm1_s10_ap_aw_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_ap_aw_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_binary_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm1_s10_binary_triax_N200000_sd20261202 (sigma/m=10.0, op=binary, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_binary_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_binary_triax_N200000_sd20261202/sidm1_s10_binary_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm1_s10_binary_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm2_s40_ap_aw_triax_N200000_sd20261202 (sigma/m=40.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261202/sidm2_s40_ap_aw_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_binary_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm2_s40_binary_triax_N200000_sd20261202 (sigma/m=40.0, op=binary, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_binary_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_binary_triax_N200000_sd20261202/sidm2_s40_binary_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_binary_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3_s100_ap_aw_triax_N200000_sd20261202 (sigma/m=100.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261202/sidm3_s100_ap_aw_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_binary_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3_s100_binary_triax_N200000_sd20261202 (sigma/m=100.0, op=binary, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_binary_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_binary_triax_N200000_sd20261202/sidm3_s100_binary_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_binary_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_ap_aw_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm4_s300_ap_aw_triax_N200000_sd20261202 (sigma/m=300.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_ap_aw_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_ap_aw_triax_N200000_sd20261202/sidm4_s300_ap_aw_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_ap_aw_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_binary_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm4_s300_binary_triax_N200000_sd20261202 (sigma/m=300.0, op=binary, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_binary_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_binary_triax_N200000_sd20261202/sidm4_s300_binary_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm4_s300_binary_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_ap_aw_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm5_s1500_ap_aw_triax_N200000_sd20261202 (sigma/m=1500.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_ap_aw_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_ap_aw_triax_N200000_sd20261202/sidm5_s1500_ap_aw_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_ap_aw_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261203/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm2_s40_ap_aw_triax_N200000_sd20261203 (sigma/m=40.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261203" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261203/sidm2_s40_ap_aw_triax_N200000_sd20261203.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261203/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261204/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm2_s40_ap_aw_triax_N200000_sd20261204 (sigma/m=40.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261204" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261204/sidm2_s40_ap_aw_triax_N200000_sd20261204.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm2_s40_ap_aw_triax_N200000_sd20261204/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261203/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3_s100_ap_aw_triax_N200000_sd20261203 (sigma/m=100.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261203" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261203/sidm3_s100_ap_aw_triax_N200000_sd20261203.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261203/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261204/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3_s100_ap_aw_triax_N200000_sd20261204 (sigma/m=100.0, op=ap_aw, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261204" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261204/sidm3_s100_ap_aw_triax_N200000_sd20261204.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_ap_aw_triax_N200000_sd20261204/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202 (sigma/m=150.0, op=binary, np=200000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202/sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3v_cutoff150_w0p35_binary_triax_N200000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_triax_N1000000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm0_s0_triax_N1000000_sd20261202 (sigma/m=0.0, op=none, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_triax_N1000000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_triax_N1000000_sd20261202/sidm0_s0_triax_N1000000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm0_s0_triax_N1000000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_triax_N1000000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3_s100_triax_N1000000_sd20261202 (sigma/m=100.0, op=ap_aw, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_triax_N1000000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_triax_N1000000_sd20261202/sidm3_s100_triax_N1000000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_triax_N1000000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_mc_triax_N1000000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3_s100_mc_triax_N1000000_sd20261202 (sigma/m=100.0, op=binary, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_mc_triax_N1000000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_mc_triax_N1000000_sd20261202/sidm3_s100_mc_triax_N1000000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_mc_triax_N1000000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_triax_N1000000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm5_s1500_triax_N1000000_sd20261202 (sigma/m=1500.0, op=ap_aw, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_triax_N1000000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_triax_N1000000_sd20261202/sidm5_s1500_triax_N1000000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm5_s1500_triax_N1000000_sd20261202/.done"
fi
if [[ ! -f "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_rot_rot_N1000000_sd20261202/.done" ]]; then
  echo "=== [$(date -Is)] Running sidm3_s100_rot_rot_N1000000_sd20261202 (sigma/m=100.0, op=ap_aw, np=1000000) ==="
  "/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/scripts/mpirun_b200.sh" 8 "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_rot_rot_N1000000_sd20261202" "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_var_nrpic_b200/src/athena" -i "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_rot_rot_N1000000_sd20261202/sidm3_s100_rot_rot_N1000000_sd20261202.athinput" && touch "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/suite3_sidm_3d/sidm3_s100_rot_rot_N1000000_sd20261202/.done"
fi

echo "=== Suite 3 ALL RUNS COMPLETED ==="
