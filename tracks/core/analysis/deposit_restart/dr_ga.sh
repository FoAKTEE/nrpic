#!/usr/bin/env bash
# Package deposit-restart, predictions GA, L1, L2: Track A's reproducer of the guard stop
# of RT2a-A (run A-20261128-081045-1e001cd; its ga_repro.sh) on the new serial processor
# build, from the restart file of t = 48.0 (cycle 3072) for at most 24 cycles, with the
# removal record switched on (a parameter added on the restart, core-v0.9):
#   GA1  no new option: the lapse excision as in core-v0.9 (L1: recorded lapse of the
#        particles it removes at cycle 3074), a particle without a finite Lorentz factor
#        is removed and counted (GA), the guard tests the sources
#   L2   the same with particles/interp_lapse_bound=true
#   dr_ga.sh <outdir>
set -uo pipefail
OUT=$1
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../.." && pwd)
EXN=${EXN:-$ROOT/.work/build_cpu_dr/src/athena}
RST=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-081045-1e001cd/rst/ball.00015.rst
export OMP_NUM_THREADS=1
sha256sum "$EXN" "$RST" "$RST.prt" > "$OUT/inputs.sha256"
run() {
  local name=$1; shift
  local D=$OUT/$name; mkdir -p "$D"
  echo "== $name $(date +%T) extra: $*"
  (cd "$D" && "$EXN" -r "$RST" -d "$D" time/tlim=48.5 time/nlim=3096 \
      particles/removal_record=true "$@" > "$D/athena.log" 2>&1)
  echo "$name exit $? $(date +%T)"
  grep -h "the run stops\|reason:\|first such cell\|particles:\|of the excised" \
      "$D"/ball.guard.txt 2>/dev/null
  grep -h "without a finite Lorentz" "$D/athena.log" | cut -c1-400 | head -5
}
run GA1 > "$OUT/GA1.log" 2>&1 &
p1=$!
run L2 particles/interp_lapse_bound=true > "$OUT/L2.log" 2>&1 &
p2=$!
wait $p1 $p2
cat "$OUT/GA1.log" "$OUT/L2.log"
exit 0
