#!/bin/bash
# F8 candidate (b) at 32^3 on the release processor build core-v0.12 (JOURNAL entry 5): T01, the
# mu = 1 well with a constant tilt V'/V0 = 3.376e-7 Mpl^-1 (drift v = 0.3 x per e-fold, Peclet 0.3),
# background on the slow-roll attractor of the tilt (y* = v/3 = 0.1, Pi_b = -6.73e-8 code units),
# sigma = 0.1, s = 5, nmax2 = 64, table V - V0 with v_offset; 1 core, to t = 5.
set -u
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
D=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f8/inputs/tilt
O="$NRPIC_RUN_DIR"
sha256sum "$EXE" > "$O/executable.sha256"
mkdir -p "$O/T01"
t0=$(date +%s)
( cd "$O/T01" && OMP_NUM_THREADS=1 "$EXE" -i "$D/f8t32_s0.1.athinput" > athena.log 2>&1 )
echo "T01 rc=$? wall=$(( $(date +%s) - t0 ))s"
tail -3 "$O/T01/athena.log"
