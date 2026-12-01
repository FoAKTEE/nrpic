#!/bin/bash
# Step (4), direct test: the C64S set-up at P1's apparent amplitude, noise_mode_scale = (2 pi)^(3/4)
# = 3.9685778, in Z4c (S4, repro/scope's deck) and BSSN (B4, deck copy with use_z4c = false), and the
# BSSN background residual (B0, scale 0). To t = 2.2, records only, release core-v0.10, one core each.
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
DZ=$WT/tracks/E-stoch-inf/repro/scope/inputs/sr_paper.athinput
DB=$WT/tracks/E-stoch-inf/tensor/audit_check/decks/sr_paper_bssn.athinput
MODES=$WT/tracks/E-stoch-inf/ladder/inputs/modes_n64.txt
COMMON="mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 meshblock/nx3=64
 scalar_field/noise_nmax2=64 scalar_field/noise_mode_file=$MODES time/tlim=2.2
 scalar_field/dump_dt=100.0 output1/dt=100.0"
export OMP_NUM_THREADS=1
sha256sum "$EXE" "$DZ" "$DB" "$MODES" > "$OUT/inputs.sha256"
run() {  # case deck scale
  mkdir -p "$OUT/$1"
  ( cd "$OUT/$1" && "$EXE" -i "$2" $COMMON scalar_field/noise_mode_scale=$3 > athena.out 2>&1
    echo "$1 exit $?" >> "$OUT/exits.txt" ) &
}
run S4 "$DZ" 3.9685778240728022
run B4 "$DB" 3.9685778240728022
run B0 "$DB" 0.0
wait
cat "$OUT/exits.txt"
