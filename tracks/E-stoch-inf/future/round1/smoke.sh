#!/bin/bash
# Parser and start-up check of the round-1 decks on the release processor build core-v0.10 (32^3, 2 cycles).
set -e
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
D=tracks/E-stoch-inf/future/round1/inputs
O="$NRPIC_RUN_DIR"
M="mesh/nx1=32 mesh/nx2=32 mesh/nx3=32 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 scalar_field/noise_nmax2=64 time/nlim=2"
for c in sr128_s usr128_s; do
  mkdir -p "$O/$c"; ( cd "$O/$c" && $EXE -i "$OLDPWD/$D/$c.athinput" $M > athena.log 2>&1 ); echo "$c rc=$?"; tail -3 "$O/$c/athena.log"
done
mkdir -p "$O/usr_seed"; ( cd "$O/usr_seed" && $EXE -i "$OLDPWD/$D/usr128_s.athinput" $M job/rng_seed=20261116 > athena.log 2>&1 ); echo "usr_seed rc=$?"
mkdir -p "$O/usr_half"; ( cd "$O/usr_half" && $EXE -i "$OLDPWD/$D/usr128_s.athinput" $M scalar_field/noise_mode_scale=0.5 > athena.log 2>&1 ); echo "usr_half rc=$?"
