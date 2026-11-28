#!/usr/bin/env bash
# Package deposit-restart, processor tests on small decks (predictions R1, R2, M1, M2, G1 of
# JOURNAL-deposit-restart.md entry 1), one core per arm, at most six arms at a time.
#   R   problems/tests/deposit_adaptive_restart.athinput: A straight to t = 4 (restart
#       files every 2), B continued from A's file of t = 2; four arms: release core-v0.9
#       and the new build, each with the adaptive cap (deck as is) and with a fixed cap
#       (deposit_adaptive=false deposit_max_level=1)
#   M1  problems/tests/deposit_smr.athinput to t = 1 with one particle of u_x = 1e200
#       (new build, core-v0.9) and without that particle (core-v0.9)
#   M2  problems/tests/restart_outputs.athinput (periodic box, Z4c) to t = 0.3 with three
#       such particles: bound 2 (badmetric_max=2) and default bound, new build
#   G1  the same box with one particle of infinite mass: new build and core-v0.9
#   dr_small.sh <outdir> [R] [M1] [M2] [G1]      (no name: all four groups)
set -uo pipefail
OUT=$1; shift
SEL=" ${*:-R M1 M2 G1} "
want() { [[ "$SEL" == *" $1 "* ]]; }
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../.." && pwd)
EXN=${EXN:-$ROOT/.work/build_cpu_dr/src/athena}
EXO=${EXO:-/data/haiyangw/nrpic/.work/build_cpu_v09/src/athena}
PY=${PY:-python3}
export OMP_NUM_THREADS=1
IC=$OUT/ic; mkdir -p "$IC"
"$PY" "$HERE/dr_ic.py" blob --out "$IC/blob.nrp"
RAND=/data/haiyangw/nrpic/scratch/core/regress/ic/random.nrp
"$PY" "$HERE/dr_ic.py" edit --in "$RAND" --out "$IC/rand_bad.nrp" --set 17 ux 1e200
"$PY" "$HERE/dr_ic.py" edit --in "$RAND" --out "$IC/rand_drop.nrp" --drop 17
(cd "$ROOT/cosmo/ic" && "$PY" make_lattice.py --n 16 --ppc 1 --L 4 --noise-x 0.05 \
    --noise-u 0.05 --seed 7 --out "$IC" > "$IC/make_lattice.log" 2>&1)
"$PY" "$HERE/dr_ic.py" edit --in "$IC/particles.nrp" --out "$IC/box_bad3.nrp" \
    --set 5 ux 1e200 --set 2000 uy 1e200 --set 4000 uz 1e200
"$PY" "$HERE/dr_ic.py" edit --in "$IC/particles.nrp" --out "$IC/box_minf.nrp" --set 1234 m inf
sha256sum "$EXN" "$EXO" "$IC"/*.nrp "$RAND" > "$OUT/inputs.sha256"

DAR=$ROOT/problems/tests/deposit_adaptive_restart.athinput
DEP=$ROOT/problems/tests/deposit_smr.athinput
RSO=$ROOT/problems/tests/restart_outputs.athinput

pair() {     # name exe [args]: A straight, B continued from A's second restart file
  local name=$1 exe=$2; shift 2
  local A=$OUT/R/$name/A B=$OUT/R/$name/B
  mkdir -p "$A" "$B"
  (cd "$A" && "$exe" -i "$DAR" -d "$A" particles/particle_file="$IC/blob.nrp" \
      output1/dt=2.0 "$@" > "$A/athena.log" 2>&1)
  local rc=$?
  echo "R $name A exit $rc"
  local R
  R=$(ls "$A"/rst/dar.*.rst | sort | sed -n 2p)
  (cd "$B" && "$exe" -r "$R" -d "$B" > "$B/athena.log" 2>&1)
  rc=$?
  echo "R $name B exit $rc from $(basename "$R")"
}
one() {      # dir exe deck [args]
  local D=$OUT/$1 exe=$2 deck=$3; shift 3
  mkdir -p "$D"
  (cd "$D" && "$exe" -i "$deck" -d "$D" "$@" > "$D/athena.log" 2>&1)
  local rc=$?
  echo "$(basename "$(dirname "$D")")/$(basename "$D") exit $rc"
}
FIX="particles/deposit_adaptive=false particles/deposit_max_level=1"
if want R; then
  pair old_adp "$EXO" &
  pair new_adp "$EXN" &
  # shellcheck disable=SC2086
  pair old_fix "$EXO" $FIX &
  # shellcheck disable=SC2086
  pair new_fix "$EXN" $FIX &
fi
if want M1; then
  one M1/new_bad "$EXN" "$DEP" time/tlim=1.0 particles/particle_file="$IC/rand_bad.nrp" &
  one M1/old_bad "$EXO" "$DEP" time/tlim=1.0 particles/particle_file="$IC/rand_bad.nrp" &
fi
wait
if want M1; then
  one M1/old_drop "$EXO" "$DEP" time/tlim=1.0 particles/particle_file="$IC/rand_drop.nrp" &
fi
if want M2; then
  # a new start refuses a command-line parameter its deck does not hold: a deck with it
  sed 's/^particle_type  = nrpic$/particle_type  = nrpic\nbadmetric_max  = 2/' "$RSO" \
      > "$IC/rso_bound2.athinput"
  grep -q "^badmetric_max  = 2$" "$IC/rso_bound2.athinput" || echo "deck edit failed"
  one M2/bound2 "$EXN" "$IC/rso_bound2.athinput" time/tlim=0.3 \
      particles/particle_file="$IC/box_bad3.nrp" &
  one M2/default "$EXN" "$RSO" time/tlim=0.3 particles/particle_file="$IC/box_bad3.nrp" &
fi
if want G1; then
  one G1/new "$EXN" "$RSO" time/tlim=0.3 particles/particle_file="$IC/box_minf.nrp" &
  one G1/old "$EXO" "$RSO" time/tlim=0.3 particles/particle_file="$IC/box_minf.nrp" &
fi
wait
exit 0
