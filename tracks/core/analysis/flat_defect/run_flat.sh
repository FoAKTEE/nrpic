#!/bin/bash
# Flat-potential defect of core-v0.12 (Track E F8; core batch 64, journal FD-0 to FD-9).
# 32^3 free-field control deck of Track E (inputs/f8l32_s0.1.athinput, copied from
# track/E-stoch-inf 6599a23b), one core per case, to t = 1.0 (51 cycles).
#
#   run_flat.sh <outdir> <tag> <exe> <case>...
#
# cases (noise_mode_scale = 0: homogeneous box, no kicks, unless named K*):
#   Z0  the reproducer as given (E's D3)
#   Z1  zero table (V - V0 = 0, dV = 0) with v_offset = V0
#   Z2  every 10th node (spacing x 10)
#   Z3  step halved (cfl_number 0.005)
#   Z4  Pi0 x 100
#   K0  kicks on (E's L01 to t = 1), run under gdb: backtrace at the fault
#   K1  kicks on, zero table with v_offset = V0
set -u
O=$1; TAG=$2; EXE=$3; shift 3
P=tracks/core/analysis/flat_defect
IN=$(pwd)/$P/inputs
mkdir -p "$O/tables"
python3 -I "$P/make_tables.py" "$IN/flat_table.txt" "$O/tables" > "$O/tables/make_tables.log"
V0=$(awk '{print $2}' "$O/tables/make_tables.log")
DECK=$IN/f8l32_s0.1.athinput
# a fresh start refuses a key on the command line that the deck does not hold: v_offset goes into a copy
DECKV=$O/tables/f8l32_s0.1_voffset.athinput
sed "s|^potential        = table|potential        = table\nv_offset         = $V0|" "$DECK" > "$DECKV"
grep -q "^v_offset" "$DECKV" || { echo "v_offset not inserted"; exit 2; }
COMMON=(time/tlim=1.0 scalar_field/noise_mode_file="$IN/modes_flat_s0.1_n64.txt")
sha256sum "$EXE" > "$O/exe_${TAG}.sha256"
run() {
  local name=$1; shift
  local d="$O/${TAG}_$name"
  mkdir -p "$d"
  ( cd "$d" && OMP_NUM_THREADS=1 "$@" > athena.log 2>&1 )
  echo "${TAG}_$name rc=$?" | tee -a "$O/rc.txt"
}
for c in "$@"; do
  case $c in
    Z0) run Z0 "$EXE" -i "$DECK" "${COMMON[@]}" scalar_field/table_file="$IN/flat_table.txt" \
          scalar_field/noise_mode_scale=0.0 ;;
    Z1) run Z1 "$EXE" -i "$DECKV" "${COMMON[@]}" scalar_field/table_file="$O/tables/zero_table.txt" \
          scalar_field/noise_mode_scale=0.0 ;;
    Z2) run Z2 "$EXE" -i "$DECK" "${COMMON[@]}" scalar_field/table_file="$O/tables/coarse_table.txt" \
          scalar_field/noise_mode_scale=0.0 ;;
    Z3) run Z3 "$EXE" -i "$DECK" "${COMMON[@]}" scalar_field/table_file="$IN/flat_table.txt" \
          scalar_field/noise_mode_scale=0.0 time/cfl_number=0.005 ;;
    Z4) run Z4 "$EXE" -i "$DECK" "${COMMON[@]}" scalar_field/table_file="$IN/flat_table.txt" \
          scalar_field/noise_mode_scale=0.0 problem/pi0=-6.73449687617281379e-08 ;;
    K0) run K0 gdb -q -batch -ex run -ex bt -ex "frame 0" -ex "info locals" --args \
          "$EXE" -i "$DECK" "${COMMON[@]}" scalar_field/table_file="$IN/flat_table.txt" ;;
    K1) run K1 "$EXE" -i "$DECKV" "${COMMON[@]}" scalar_field/table_file="$O/tables/zero_table.txt" ;;
    *) echo "unknown case $c"; exit 2 ;;
  esac
done
