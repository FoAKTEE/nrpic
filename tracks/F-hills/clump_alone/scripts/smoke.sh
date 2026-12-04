#!/usr/bin/env bash
# Processor smoke test of the clump-alone deck (batch 76, prediction P76-3a in JOURNAL):
# (1) initial data with problems/ic/make_ic.py st (y_c 0.819, 10^4 particles, stratified, seed 1)
#     into $RUN/ic (kept: the card run names these files);
# (2) the deck for 8 cycles on the threaded processor build of release core-v0.13, in $RUN/smoke,
#     with the IC paths on the command line; log in $RUN/smoke/athena.log.
# Usage (registered): nrpic-run submit --launcher local --cores 6 ... -- bash
#   tracks/F-hills/clump_alone/scripts/smoke.sh '$NRPIC_RUN_DIR'
set -euo pipefail
RUN=${1:?run directory}
WT=$(cd "$(dirname "$0")/../../../.." && pwd)
EXE=${CLUMP_EXE:-/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v13/athena_cpu_omp}
DECK=$WT/tracks/F-hills/clump_alone/inputs/clump_alone_m2.athinput
mkdir -p "$RUN/ic" "$RUN/smoke"
python3 "$WT/problems/ic/make_ic.py" st --yc 0.819 --N 10000 --sampler stratified --seed 1 \
  --out "$RUN/ic" > "$RUN/ic/make_ic.log" 2>&1
ls -l "$RUN/ic" >> "$RUN/ic/make_ic.log"
tab=$(ls "$RUN"/ic/*.tab | head -1)
nrp=$(ls "$RUN"/ic/*.nrp | head -1)
echo "table $tab particles $nrp" | tee -a "$RUN/ic/make_ic.log"
sha256sum "$EXE" "$DECK" "$tab" "$nrp" > "$RUN/sha256_inputs.txt"
cd "$RUN/smoke"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-6} OMP_PROC_BIND=false
/usr/bin/time -v "$EXE" -i "$DECK" problem/comp0_file="$tab" particles/particle_file="$nrp" \
  time/nlim=8 > athena.log 2> time.log
echo "exit $?" >> athena.log
grep -i -E "meshblock|number of|cycle=|time=|dt=" athena.log | head -40
