#!/bin/bash
# F8 feasibility runs at 32^3 on the release processor executable core-v0.12 (JOURNAL entry 3):
#   W01  flat quantum well mu = 1, sigma = 0.1  (inputs/f8w32_s0.1.athinput)
#   L01  free-field control (flat table),  sigma = 0.1  (inputs/f8l32_s0.1.athinput)
#   W1   flat quantum well mu = 1, sigma = 1    (inputs/f8w32_s1.athinput)
# One core each, one after the other. Output: $NRPIC_RUN_DIR/<case>/ (dumps of phi, Pi, chi, K, H
# every 0.25 time units, 21 dumps of 1.3 MB each per case; histories).
set -u
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
D=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f8/inputs
O="$NRPIC_RUN_DIR"
sha256sum "$EXE" > "$O/executable.sha256"
for c in W01:f8w32_s0.1 L01:f8l32_s0.1 W1:f8w32_s1; do
  name=${c%%:*}; deck=${c#*:}
  mkdir -p "$O/$name"
  t0=$(date +%s)
  ( cd "$O/$name" && OMP_NUM_THREADS=1 "$EXE" -i "$D/$deck.athinput" > athena.log 2>&1 )
  rc=$?
  t1=$(date +%s)
  echo "$name rc=$rc wall=$((t1 - t0))s"
  tail -3 "$O/$name/athena.log"
done
