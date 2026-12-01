#!/bin/bash
# Test B1 of step (4): the C64S set-up of run_tests.sh with <z4c> use_z4c = false (BSSN: Theta
# frozen at zero), from a copy of repro/scope's deck with that one line added (a fresh start
# refuses a command-line parameter its deck does not hold). Output: $NRPIC_RUN_DIR/B1/sr.sf.con.hst
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
DECK=$WT/tracks/E-stoch-inf/tensor/audit_check/decks/sr_paper_bssn.athinput
MODES=$WT/tracks/E-stoch-inf/ladder/inputs/modes_n64.txt
export OMP_NUM_THREADS=1
sha256sum "$EXE" "$DECK" "$MODES" > "$OUT/inputs.sha256"
mkdir -p "$OUT/B1"
cd "$OUT/B1" && "$EXE" -i "$DECK" mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 \
  meshblock/nx2=64 meshblock/nx3=64 scalar_field/noise_nmax2=64 scalar_field/noise_mode_file=$MODES \
  time/tlim=2.2 scalar_field/dump_dt=100.0 output1/dt=100.0 > athena.out 2>&1
echo "B1 exit $?" | tee "$OUT/exits.txt"
