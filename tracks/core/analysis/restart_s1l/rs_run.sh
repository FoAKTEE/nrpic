#!/usr/bin/env bash
# Batch 42, core, item 1b: is a run of Track A's S1L deck continued from a restart file
# in its collapsing state (t = 50) exact on processors?  From S1L's own restart file
# rst/peak.00001.rst (t = 50.004, cycle 5386; run A-20261123-025907-97bab8d) three pairs,
# one core each, in parallel:
#   a6  release core-v0.6 processor build (S1L's card build was core-v0.6), deck as is
#       (deposit_adaptive = true)
#   n6  the same with particles/deposit_adaptive = false in both arms
#   a9  release core-v0.9 processor build, deck as is
# Each pair: A = 4 cycles straight (to cycle 5390) writing restart files every 0.02 in t
# (output7/dt, a parameter S1L's file holds; about every second cycle, first after 5388);
# B = continued with -r from A's restart file of cycle 5388 to cycle 5390.
# rs_compare.py compares the history rows of cycles 5389 and 5390.
#   rs_run.sh <outdir>
set -uo pipefail
OUT=$1
S1L=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261123-025907-97bab8d
RST=$S1L/rst/peak.00001.rst
DATA=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-emd-pbh-20261115-155802-9a6596f/S_mu0.3
EX6=/data/haiyangw/nrpic/.work/build_cpu_v06/src/athena
EX9=/data/haiyangw/nrpic/.work/build_cpu_v09/src/athena
export OMP_NUM_THREADS=1
sha256sum "$EX6" "$EX9" "$RST" "$RST.prt" > "$OUT/inputs.sha256"
COMMON="problem/id_file=$DATA/fields.bin particles/particle_file=$DATA/particles.nrp"
pair() {
  local name=$1 exe=$2; shift 2
  local A=$OUT/$name/A B=$OUT/$name/B
  mkdir -p "$A" "$B"
  echo "== $name A $(date +%T)"
  # shellcheck disable=SC2086
  "$exe" -r "$RST" -d "$A" $COMMON time/nlim=5390 output7/dt=0.02 "$@" \
      > "$A/athena.log" 2>&1
  echo "$name A exit $? $(date +%T)"
  local R
  R=$(ls "$A"/rst/peak.*.rst 2>/dev/null | sort | head -1)
  echo "$name restart files: $(ls "$A"/rst | tr '\n' ' ')"
  # the file of cycle 5388: the first one written by A
  echo "$name B from $R"
  # shellcheck disable=SC2086
  "$exe" -r "$R" -d "$B" $COMMON time/nlim=5390 "$@" > "$B/athena.log" 2>&1
  echo "$name B exit $? $(date +%T)"
}
pair a6 "$EX6" > "$OUT/a6.log" 2>&1 &
p1=$!
pair n6 "$EX6" particles/deposit_adaptive=false > "$OUT/n6.log" 2>&1 &
p2=$!
pair a9 "$EX9" > "$OUT/a9.log" 2>&1 &
p3=$!
wait $p1 $p2 $p3
cat "$OUT"/a6.log "$OUT"/n6.log "$OUT"/a9.log
exit 0
