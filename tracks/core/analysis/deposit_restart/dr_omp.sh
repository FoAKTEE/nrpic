#!/usr/bin/env bash
# Package deposit-restart, prediction O1: Track A's reproducer of RT2a-A (from its restart
# file of t = 48.0) on the threaded processor build of this branch, three threads, no new
# option, removal record on (as GA1 of dr_ga.sh on the serial build).
#   dr_omp.sh <outdir>
set -uo pipefail
OUT=$1
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../.." && pwd)
EXE=${EXE:-$ROOT/.work/build_omp_dr/src/athena}
RST=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-081045-1e001cd/rst/ball.00015.rst
sha256sum "$EXE" "$RST" "$RST.prt" > "$OUT/inputs.sha256"
D=$OUT/O1; mkdir -p "$D"
echo "== O1 $(date +%T)"
ATHENA_EXE=$EXE THREADS=3 "$ROOT/scripts/cpu_run.sh" "$D" "$RST" time/tlim=48.5 time/nlim=3096 \
    particles/removal_record=true
echo "O1 exit $? $(date +%T)"
grep -h "the run stops\|reason:\|particles:\|of the excised" "$D"/ball.guard.txt 2>/dev/null
grep -h "without a finite Lorentz" "$D"/athena.log | cut -c1-400 | head -3
awk '!/^#/{print $2,$3,$16,$17,$31}' "$D"/ball.nrpic.hst
exit 0
