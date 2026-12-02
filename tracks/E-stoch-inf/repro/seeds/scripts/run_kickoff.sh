#!/bin/bash
# repro/seeds JOURNAL entry 5 (lead, batch 70): seed U3 of the lean deck with the kicks off (decision 0079 item 4).
# The command line of run_seeds.sh lean plus the three kick keys of the deck set to false. One core.
# Usage (inside nrpic-run): run_kickoff.sh
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
MODES=$WT/tracks/E-stoch-inf/usr/inputs/modes_usr_n256.txt
DECK=$WT/tracks/E-stoch-inf/repro/seeds/inputs/usr_lean.athinput
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum "$EXE" "$DECK" "$MODES" > "$OUT/inputs.sha256"
mkdir -p "$OUT/U3off"
cd "$OUT/U3off" && "$EXE" -i "$DECK" mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 \
  meshblock/nx3=64 scalar_field/noise_nmax2=256 scalar_field/noise_mode_file=$MODES time/tlim=2.36 \
  scalar_field/dump_magnitudes=false scalar_field/dump_constraints=false \
  scalar_field/noise_kick_pi=false scalar_field/noise_kick_k=false scalar_field/noise_kick_a=false \
  job/rng_seed=777003 > athena.out 2>&1
rc=$?
echo "U3off seed 777003 exit $rc $(date -u +%FT%TZ)" > "$OUT/exits.txt"
du -sb "$OUT" | awk '{print "bytes", $1}' > "$OUT/disk.txt"
exit $rc
