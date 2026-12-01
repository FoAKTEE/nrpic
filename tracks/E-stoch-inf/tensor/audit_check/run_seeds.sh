#!/bin/bash
# Realisation scatter of the early USR one-point widths (rows 4, 5 of AUDIT.md section 3): the USR deck
# of repro/scope at 64^3 with n <= 16 (as M64U), to t = 2.35, dumps at the times of USF256's dumps 6-9
# (dump_dt of the deck), three seeds: U0 the deck's seed 20261115 (the noise is keyed per wave vector,
# coord/INTERFACES/scalar_field.md, so U0 repeats USF256's draws of the |n| <= 16 modes), U1, U2 others.
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
DECK=$WT/tracks/E-stoch-inf/repro/scope/inputs/usr_paper.athinput
MODES=$WT/tracks/E-stoch-inf/usr/inputs/modes_usr_n256.txt
COMMON="mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 meshblock/nx3=64
 scalar_field/noise_nmax2=256 scalar_field/noise_mode_file=$MODES time/tlim=2.36
 scalar_field/dump_magnitudes=false scalar_field/dump_constraints=false output1/dt=100.0"
export OMP_NUM_THREADS=1
sha256sum "$EXE" "$DECK" "$MODES" > "$OUT/inputs.sha256"
run() {  # case seed
  mkdir -p "$OUT/$1"
  ( cd "$OUT/$1" && "$EXE" -i "$DECK" $COMMON job/rng_seed=$2 > athena.out 2>&1
    echo "$1 exit $?" >> "$OUT/exits.txt" ) &
}
run U0 20261115
run U1 777001
run U2 777002
wait
cat "$OUT/exits.txt"
