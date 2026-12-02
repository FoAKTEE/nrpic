#!/bin/bash
# Items A and B of the source item "defects" (JOURNAL-defects.md, entries 1 and 2): processor
# cases with the new and the old executable, one core each, at most five at a time.
#   run_a.sh <outdir> <new exe> <old exe (release core-v0.12)> <acf exe (core_tracks-acf)>
# Flat decks of Track E (analysis/flat_defect/inputs, 32^3, to t = 1):
#   Z0 the reproducer (noise_mode_scale = 0), Z1 zero table with v_offset = V0,
#   K0 kicks on, K1 kicks on with the zero table, N0 noise_mode_scale = 1e12
# Table wave deck (problems/scalar/kg_wave.athinput, quartic table of analysis/scalar/test1_wave.py):
#   W  homogeneous oscillator phi0 = 1, pi0 = 0.3 to t = 10 (table and closed form),
#   P0 the same table with problem/phi0 = nan (the index)
# Two fields, field 2 a table (problems/scalar/mf_wave.athinput, case "tab" of
# analysis/multi_field/mf_runs.py):  M
# Item B: problems/tests/deposit_cap_spread.athinput with cic + shape (must stop) and as it is.
set -u
O=$1; NEW=$2; OLD=$3; ACF=$4
R=$(pwd)
P=$R/tracks/core/analysis
IN=$P/flat_defect/inputs
mkdir -p "$O/tables"
PY=$(command -v python3)
"$PY" -I "$P/flat_defect/make_tables.py" "$IN/flat_table.txt" "$O/tables" > "$O/tables/make_tables.log"
V0=$(awk '{print $2}' "$O/tables/make_tables.log")
DECK=$IN/f8l32_s0.1.athinput
DECKV=$O/tables/f8l32_s0.1_voffset.athinput
sed "s|^potential        = table|potential        = table\nv_offset         = $V0|" "$DECK" > "$DECKV"
grep -q "^v_offset" "$DECKV" || { echo "v_offset not inserted"; exit 2; }
"$PY" - "$O/tables" <<'PYEOF'
import sys
out = sys.argv[1]
with open(out + "/quartic_table.txt", "w") as f:      # V = phi^2/2 + 3 phi^4/4
    f.write("# phi V dV/dphi: quartic, mass 1, lambda 3\n")
    for i in range(2001):
        x = -2.0 + 0.002*i
        f.write("%.17e %.17e %.17e\n" % (x, 0.5*x*x + 0.75*x**4, x + 3.0*x**3))
with open(out + "/table_m3.txt", "w") as f:           # V = 9 phi^2/2
    f.write("# phi V dV/dphi of V = 9 phi^2/2\n")
    for i in range(401):
        x = -2.0 + 0.01*i
        f.write("%.17e %.17e %.17e\n" % (x, 4.5*x*x, 9.0*x))
PYEOF
for e in "$NEW" "$OLD" "$ACF"; do sha256sum "$e"; done > "$O/exe.sha256"
FL=(time/tlim=1.0 scalar_field/noise_mode_file="$IN/modes_flat_s0.1_n64.txt")
TF=scalar_field/table_file="$IN/flat_table.txt"
TZ=scalar_field/table_file="$O/tables/zero_table.txt"
M8=(mesh/nx1=8 mesh/nx2=8 mesh/nx3=8 meshblock/nx1=8 meshblock/nx2=8 meshblock/nx3=8)
KG=$R/problems/scalar/kg_wave.athinput
W=("${M8[@]}" problem/amp=0.0 problem/phi0=1.0 problem/pi0=0.3 time/cfl_number=0.25 time/tlim=10.0 scalar_field/dump_dt=-1.0)
WT=(scalar_field/potential=table scalar_field/table_file="$O/tables/quartic_table.txt")
WQ=(scalar_field/potential=quartic scalar_field/mass=1.0 scalar_field/lambda=3.0)
KG2=$R/problems/scalar/mf_wave.athinput
MF=("${M8[@]}" time/tlim=2.0 time/cfl_number=0.05 scalar_field/dump_dt=2.0 scalar_field/hist_dcycle=1 problem/amp=0.0 problem/amp_2=0.0 problem/phi0=1.0 problem/phi0_2=0.5 scalar_field/potential_2=table scalar_field/table_file_2="$O/tables/table_m3.txt")
CS=$R/problems/tests/deposit_cap_spread.athinput
# the particle file of the tracks-acf tests (analysis/tracks_acf/acf_tests.py, blob of 40000)
BLOB=particles/particle_file=/data/haiyangw/nrpic/scratch/core/core-20261202-112116-314c2c7/blob.nrp
run() {   # name exe deck args...
  local name=$1 exe=$2 deck=$3; shift 3
  local d="$O/$name"; mkdir -p "$d"
  ( cd "$d" && OMP_NUM_THREADS=1 "$exe" -i "$deck" "$@" > athena.log 2>&1; echo "$name rc=$?" >> "$O/rc.txt" ) &
}
: > "$O/rc.txt"
run new_Z0 "$NEW" "$DECK"  "${FL[@]}" "$TF" scalar_field/noise_mode_scale=0.0
run new_Z1 "$NEW" "$DECKV" "${FL[@]}" "$TZ" scalar_field/noise_mode_scale=0.0
run new_K0 "$NEW" "$DECK"  "${FL[@]}" "$TF"
run new_K1 "$NEW" "$DECKV" "${FL[@]}" "$TZ"
run old_Z0 "$OLD" "$DECK"  "${FL[@]}" "$TF" scalar_field/noise_mode_scale=0.0
wait
run new_N0 "$NEW" "$DECK"  "${FL[@]}" "$TF" scalar_field/noise_mode_scale=1.0e12
run old_N0 "$OLD" "$DECK"  "${FL[@]}" "$TF" scalar_field/noise_mode_scale=1.0e12
run old_K0 "$OLD" "$DECK"  "${FL[@]}" "$TF"
run new_P0 "$NEW" "$KG" "${W[@]}" "${WT[@]}" problem/phi0=nan
run old_P0 "$OLD" "$KG" "${W[@]}" "${WT[@]}" problem/phi0=nan
wait
run new_Wtab "$NEW" "$KG" "${W[@]}" "${WT[@]}"
run old_Wtab "$OLD" "$KG" "${W[@]}" "${WT[@]}"
run new_Wq "$NEW" "$KG" "${W[@]}" "${WQ[@]}"
run old_Wq "$OLD" "$KG" "${W[@]}" "${WQ[@]}"
wait
run new_M "$NEW" "$KG2" "${MF[@]}"
run old_M "$OLD" "$KG2" "${MF[@]}"
run new_Bcic "$NEW" "$CS" "$BLOB" particles/deposit_shape=cic time/nlim=2
run new_Bpcs "$NEW" "$CS" "$BLOB" time/nlim=4
run acf_Bpcs "$ACF" "$CS" "$BLOB" time/nlim=4
wait
sort "$O/rc.txt" > "$O/rc.sorted.txt"
cat "$O/rc.sorted.txt"
