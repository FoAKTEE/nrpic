#!/bin/bash
# Track E F4 box S, 32^3, cfl 0.05 (deck copied from track/E-stoch-inf future/f4/inputs, made by its
# make_deck.py), to t = 3, with the executable of branch core/kick-order2 on core-v0.12
# (scratch/core/exe/core_kick-order2b/athena_cpu): option noise_kick_consistent absent (OFF) and on (ON).
#   run_f4.sh <outdir> <case>...      cases: OFF ON
set -u
O=$1; shift
P=tracks/core/analysis/f4_residual
IN=$(pwd)/$P/inputs
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_kick-order2b/athena_cpu
sha256sum "$EXE" > "$O/exe.sha256"
COMMON=(time/tlim=3.0 scalar_field/table_file="$IN/table_w0p02.txt" scalar_field/noise_mode_file="$IN/modes_S_w0p02_n64.txt")
# a fresh start refuses a key on the command line that the deck does not hold: the option goes into a copy
DECKON=$O/S32_w02_c05_consistent.athinput
sed "s|^noise_mode_scale = 1.0|noise_mode_scale = 1.0\nnoise_kick_consistent = true\nnoise_kick_consistent_report = 3|" "$IN/S32_w02_c05.athinput" > "$DECKON"
grep -q "^noise_kick_consistent = true" "$DECKON" || { echo "option not inserted"; exit 2; }
for c in "$@"; do
  d="$O/$c"; mkdir -p "$d"
  case $c in
    OFF) deck=$IN/S32_w02_c05.athinput ;;
    ON)  deck=$DECKON ;;
    *) echo "unknown case $c"; exit 2 ;;
  esac
  ( cd "$d" && OMP_NUM_THREADS=1 "$EXE" -i "$deck" "${COMMON[@]}" > athena.log 2>&1 )
  echo "$c rc=$?" | tee -a "$O/rc.txt"
done
