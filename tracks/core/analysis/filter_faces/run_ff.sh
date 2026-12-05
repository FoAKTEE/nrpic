#!/bin/bash
# Is the source filter (binomial passes + compensation) conservative at level faces? (Track A's note
# 20261202T123746Z: filtered int_E differs by 9.4e-6 between the two spreads while int_E agrees to 3e-12.)
# Deck problems/tests/deposit_smr.athinput (flat space: bh_mass = 0, so sqrt(gamma) = 1 and the metric weight of
# the integral cannot matter), 10^4 particles of the regression's random.nrp, periodic faces, the filter of Track
# A's decks (nfilter = 2, filter_compensate = true, c = nfilter/4), three cycles, release core-v0.12:
#   U  refinement none (one level)        S  the deck's two static levels (faces at |x| = 5 and 2)
#   run_ff.sh <outdir> <exe>
set -u
O=$1; EXE=$2
DECK=$(pwd)/problems/tests/deposit_smr.athinput
IC=/data/haiyangw/nrpic/scratch/core/regress/ic/random.nrp
sha256sum "$EXE" "$IC" > "$O/inputs.sha256"
COMMON=(time/nlim=3 particles/nfilter=2 particles/filter_compensate=true particles/particle_file="$IC"
        mesh/ix1_bc=periodic mesh/ox1_bc=periodic mesh/ix2_bc=periodic mesh/ox2_bc=periodic
        mesh/ix3_bc=periodic mesh/ox3_bc=periodic)
for c in U S; do
  d="$O/$c"; mkdir -p "$d"
  extra=(); [ "$c" = U ] && extra=(mesh_refinement/refinement=none)
  ( cd "$d" && OMP_NUM_THREADS=1 "$EXE" -i "$DECK" "${COMMON[@]}" "${extra[@]}" > athena.log 2>&1 )
  echo "$c rc=$?" | tee -a "$O/rc.txt"
done
