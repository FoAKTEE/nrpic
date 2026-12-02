#!/bin/bash
# Gap G-C (JOURNAL entry 1): the USR deck of repro/scope at 64^3 with |n| <= 16 (as M64U and the audit
# check's U0-U2, E-20261201-152621-a6d5ea6), to t = 2.36, dumps 0-9 (the deck's dump_dt), one seed
# per case, release core-v0.12 serial, two cases at a time (one core each).
# Usage (inside nrpic-run): run_seeds.sh U3:777003 U4:777004 ...
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
DECK=$WT/tracks/E-stoch-inf/repro/scope/inputs/usr_paper.athinput
MODES=$WT/tracks/E-stoch-inf/usr/inputs/modes_usr_n256.txt
COMMON="mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 meshblock/nx3=64
 scalar_field/noise_nmax2=256 scalar_field/noise_mode_file=$MODES time/tlim=2.36
 scalar_field/dump_magnitudes=false scalar_field/dump_constraints=false output1/dt=100.0"
export OMP_NUM_THREADS=1
sha256sum "$EXE" "$DECK" "$MODES" > "$OUT/inputs.sha256"
one() {  # case seed
  mkdir -p "$OUT/$1"
  ( cd "$OUT/$1" && "$EXE" -i "$DECK" $COMMON job/rng_seed=$2 > athena.out 2>&1
    echo "$1 seed $2 exit $?" >> "$OUT/exits.txt" )
}
PAR=${SEED_PAR:-2}
n=0
for cs in "$@"; do
  one "${cs%%:*}" "${cs##*:}" &
  n=$((n + 1))
  if [ $((n % PAR)) -eq 0 ]; then wait; fi
done
wait
cat "$OUT/exits.txt"
