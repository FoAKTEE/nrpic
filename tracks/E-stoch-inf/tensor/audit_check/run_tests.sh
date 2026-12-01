#!/bin/bash
# Six 64^3 processor runs of the C64S deck of repro/scope (P1's Fig. 8 set-up, k_max/dk = 8) to
# t = 2.2 (N about 2.1), records only, release build core-v0.10, one core each, in parallel.
# Z1 base (Z4c, Courant 0.25, s = 1); Z2 s = 1/2; Z3 s = 0; B1 BSSN (use_z4c = false);
# C1 Courant 0.125; L2 noise_level = 2.  Output: $NRPIC_RUN_DIR/<case>/sr.sf.con.hst
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
DECK=$WT/tracks/E-stoch-inf/repro/scope/inputs/sr_paper.athinput
MODES=$WT/tracks/E-stoch-inf/ladder/inputs/modes_n64.txt
COMMON="mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 meshblock/nx3=64
 scalar_field/noise_nmax2=64 scalar_field/noise_mode_file=$MODES time/tlim=2.2
 scalar_field/dump_dt=100.0 output1/dt=100.0"
declare -A EXTRA=(
  [Z1]=""
  [Z2]="scalar_field/noise_mode_scale=0.5"
  [Z3]="scalar_field/noise_mode_scale=0.0"
  [B1]="z4c/use_z4c=false"
  [C1]="time/cfl_number=0.125"
  [L2]="scalar_field/noise_level=2"
)
export OMP_NUM_THREADS=1
sha256sum "$EXE" "$DECK" "$MODES" > "$OUT/inputs.sha256"
pids=()
for c in Z1 Z2 Z3 B1 C1 L2; do
  mkdir -p "$OUT/$c"
  ( cd "$OUT/$c" && "$EXE" -i "$DECK" $COMMON ${EXTRA[$c]} > athena.out 2>&1; echo "$c exit $?" >> "$OUT/exits.txt" ) &
  pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
cat "$OUT/exits.txt"
