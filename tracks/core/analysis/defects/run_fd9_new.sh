#!/bin/bash
# The lead's FD-9 (analysis/flat_defect/run_fd9.sh: Track E's decks, homogeneous, nlim 800) with one
# executable, in two streams (two cores); and J0: the flat deck of Track E with the kicks on and a
# table whose node values alternate by one unit in the last place (a slope of +-eps V0/h between
# the nodes, the size of the old defect made part of the data): the run blows up as core-v0.12
# did on the flat table and must stop with status 3.
#   run_fd9_new.sh <outdir> <tag> <exe> [<old exe for J0>]
set -u
O=$1; TAG=$2; EXE=$3; OLD=${4:-}
E=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf
IN=$(pwd)/tracks/core/analysis/flat_defect/inputs
sha256sum "$EXE" > "$O/exe_${TAG}.sha256"
run() {
  local exe=$1 name=$2 deck=$3; shift 3
  local d="$O/$name"; mkdir -p "$d"
  sha256sum "$deck" >> "$O/decks.sha256"
  ( cd "$d" && OMP_NUM_THREADS=1 "$exe" -i "$deck" "$@" > athena.log 2>&1 )
  echo "$name rc=$?" | tee -a "$O/rc.txt"
}
H=(scalar_field/noise_mode_scale=0.0 time/nlim=800)
python3 - "$IN/flat_table.txt" "$O/jitter_table.txt" <<'PYEOF'
import math, sys
rows = [l.split() for l in open(sys.argv[1]) if not l.startswith("#") and len(l.split()) == 3]
with open(sys.argv[2], "w") as f:
    f.write("# flat table of Track E with node values alternating by one unit in the last place\n")
    for n, (x, v, d) in enumerate(rows):
        v = float(v)
        if n % 2:
            v = math.nextafter(v, math.inf)
        f.write("%s %.17e %s\n" % (x, v, d))
PYEOF
( run "$EXE" ${TAG}_f4R "$E/future/f4/inputs/R32b_w02_c05.athinput" "${H[@]}" ) &
( J=(time/tlim=1.0 scalar_field/noise_mode_file="$IN/modes_flat_s0.1_n64.txt" scalar_field/table_file="$O/jitter_table.txt")
  run "$EXE" ${TAG}_J0 "$IN/f8l32_s0.1.athinput" "${J[@]}"
  [ -n "$OLD" ] && run "$OLD" old_J0 "$IN/f8l32_s0.1.athinput" "${J[@]}"
  run "$EXE" ${TAG}_usr32 "$E/future/plan/inputs/f9_usr32.athinput" "${H[@]}" time/tlim=10.4375
  run "$EXE" ${TAG}_sr32  "$E/future/plan/inputs/f9_sr32.athinput"  "${H[@]}" time/tlim=10.0
  run "$EXE" ${TAG}_f11   "$E/future/f11/inputs/pa_s1.athinput" "${H[@]}" ) &
wait
sort "$O/rc.txt"
