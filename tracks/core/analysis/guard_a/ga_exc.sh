#!/usr/bin/env bash
# Batch 42, core: setting test D4 for Track A's guard stop (RT2a-A). Continues A's restart
# file at t = 44.0 (rst/ball.00014.rst, before the first horizon find at 45.75) on the
# threaded processor build of core-v0.9 with horizon excision of the particles
# (<particles> ah_exc_factor = 1.0: particles inside the smallest coordinate radius of the
# found horizon are removed) to tlim 49.0, and prints where it stops, if it stops.
#   ga_exc.sh <outdir> [threads]
set -uo pipefail
OUT=$1
THR=${2:-2}
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v09/athena_cpu_omp
RST=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-081045-1e001cd/rst/ball.00014.rst
ROOT=/data/haiyangw/nrpic/wt/core
sha256sum "$EXE" "$RST" > "$OUT/inputs.sha256"
D=$OUT/D4; mkdir -p "$D"
echo "== D4 $(date +%T)"
ATHENA_EXE=$EXE THREADS=$THR "$ROOT/scripts/cpu_run.sh" "$D" "$RST" time/tlim=49.0 particles/ah_exc_factor=1.0
echo "exit $? $(date +%T)"
grep -h "the run stops\|first such cell\|MeshBlocks\|particles:" "$D"/ball.guard.txt 2>/dev/null
grep -E "cycle=[0-9]+ time=" "$D"/athena.log | tail -1
exit 0
