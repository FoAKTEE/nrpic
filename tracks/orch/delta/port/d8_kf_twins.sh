#!/usr/bin/env bash
# Port test D8, kick_family list: the processor twins of core's card check (kf_runs.py, unchanged)
# with Delta's release processor build. Run from the repository root under nrpic-run:
#   bash tracks/orch/delta/port/d8_kf_twins.sh '$NRPIC_RUN_DIR' [cores]
set -euo pipefail
out=${1:?outdir}; cores=${2:-12}
export KF_EXE=$PWD/.work/build_cpu_v13/src/athena
cases=()
for m in pi flow time; do for s in P M Pu Pd Mu Md; do cases+=("B_${m}_${s}"); done; done
python3 tracks/core/analysis/kick_family/kf_runs.py "$out" --cores "$cores" "${cases[@]}" N_P N_M
