#!/bin/bash
# Gap G-B (JOURNAL entry 1): the audit check's S4 and B4 (C64S set-up of repro/scope's SR deck at
# 64^3, |n|^2 <= 64, noise_mode_scale = (2 pi)^(3/4)) rerun with dumps every 0.25 (constraints and
# their magnitudes in the dumps), to t = 2.2, release core-v0.12 serial, one core each.
# S4d: Z4c (repro/scope deck); B4d: BSSN (tensor/audit_check deck copy with use_z4c = false).
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
DZ=$WT/tracks/E-stoch-inf/repro/scope/inputs/sr_paper.athinput
DB=$WT/tracks/E-stoch-inf/tensor/audit_check/decks/sr_paper_bssn.athinput
MODES=$WT/tracks/E-stoch-inf/ladder/inputs/modes_n64.txt
COMMON="mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 meshblock/nx3=64
 scalar_field/noise_nmax2=64 scalar_field/noise_mode_file=$MODES time/tlim=2.2
 scalar_field/dump_dt=0.25 output1/dt=100.0"
export OMP_NUM_THREADS=1
sha256sum "$EXE" "$DZ" "$DB" "$MODES" > "$OUT/inputs.sha256"
run() {  # case deck scale
  mkdir -p "$OUT/$1"
  ( cd "$OUT/$1" && "$EXE" -i "$2" $COMMON scalar_field/noise_mode_scale=$3 > athena.out 2>&1
    echo "$1 exit $?" >> "$OUT/exits.txt" ) &
}
run S4d "$DZ" 3.9685778240728022
run B4d "$DB" 3.9685778240728022
wait
cat "$OUT/exits.txt"
