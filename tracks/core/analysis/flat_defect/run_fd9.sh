#!/bin/bash
# FD-9: how much the contraction of the potential's derivative moves the homogeneous evolution of Track E's decks
# (read-only from wt/E-stoch-inf at track/E-stoch-inf 6599a23b): the same deck with noise_mode_scale = 0 (a
# homogeneous box: no slice perturbation, no kicks) on the release processor build and on the release source built
# with -ffp-contract=off; the reader compares Pi_b and <Pi> of the two builds.
#   run_fd9.sh <outdir> <tag> <exe>
set -u
O=$1; TAG=$2; EXE=$3
E=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf
sha256sum "$EXE" > "$O/exe_${TAG}.sha256"
run() {
  local name=$1 deck=$2; shift 2
  local d="$O/${TAG}_$name"; mkdir -p "$d"
  sha256sum "$deck" >> "$O/decks.sha256"
  ( cd "$d" && OMP_NUM_THREADS=1 "$EXE" -i "$deck" scalar_field/noise_mode_scale=0.0 time/nlim=800 "$@" > athena.log 2>&1 )
  echo "${TAG}_$name rc=$?" | tee -a "$O/rc.txt"
}
run usr32 "$E/future/plan/inputs/f9_usr32.athinput" time/tlim=10.4375
run sr32  "$E/future/plan/inputs/f9_sr32.athinput"  time/tlim=10.0
run f11   "$E/future/f11/inputs/pa_s1.athinput"
run f4R   "$E/future/f4/inputs/R32b_w02_c05.athinput"
