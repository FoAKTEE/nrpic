#!/usr/bin/env bash
#SBATCH --job-name=emv_axisym_id
#SBATCH --partition=highmem
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:10:00
#SBATCH --output=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_axisym_id_%j.log
#SBATCH --error=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_axisym_id_%j.log

set -euo pipefail
PY="/home/schmidt/ssci-haiyangw/venvs/viz/bin/python3"
REPO="/home/schmidt/ssci-haiyangw/nrpic"
"${PY}" -u "${REPO}/extremal_bh_study/scripts/solve_axisym_id.py" \
  --out-dir "${REPO}/extremal_bh_study/data"
ls -lh "${REPO}/extremal_bh_study/data/"*.dat
