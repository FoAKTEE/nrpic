#!/usr/bin/env bash
# Batch 42, core: setting test D5 for Track A's guard stop (RT2a-A). As D4 (ga_exc.sh) but
# from the restart file at t = 48.0 (rst/ball.00015.rst), with the horizon finder searching
# every cycle (fastflow/find_every = 1, the file holds 8) so that the excision of the
# particles inside the found horizon (particles/ah_exc_factor = 1.0) acts from the first
# cycle after the restart; tlim 49.0.
#   ga_exc48.sh <outdir> [threads]
set -uo pipefail
OUT=$1
THR=${2:-3}
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v09/athena_cpu_omp
RST=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-081045-1e001cd/rst/ball.00015.rst
ROOT=/data/haiyangw/nrpic/wt/core
sha256sum "$EXE" "$RST" > "$OUT/inputs.sha256"
D=$OUT/D5; mkdir -p "$D"
echo "== D5 $(date +%T)"
ATHENA_EXE=$EXE THREADS=$THR "$ROOT/scripts/cpu_run.sh" "$D" "$RST" time/tlim=49.0 \
    particles/ah_exc_factor=1.0 fastflow/find_every=1
echo "exit $? $(date +%T)"
grep -h "the run stops\|first such cell\|MeshBlocks\|particles:" "$D"/ball.guard.txt 2>/dev/null
grep -E "cycle=[0-9]+ time=" "$D"/athena.log | tail -1
exit 0
