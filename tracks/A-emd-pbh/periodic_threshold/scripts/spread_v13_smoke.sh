#!/usr/bin/env bash
# Batch 74 (decision 0083 item 6): processor smoke test of the cic twin of P0C on release core-v0.13 BEFORE its card
# entry, and a build check of v0.13 against core/tracks-acf on P0C's own deck (predictions periodic_threshold JOURNAL
# 2026-12-03, entry "Predictions before the two entries").
#   spread_v13_smoke.sh <outdir> <athena_cpu of core-v0.13> <S0 run dir on core/tracks-acf (A-20261202-122719-9f59c46)>
# Two one-cycle runs in parallel, one thread each, finder off, the deck and arguments of the card members:
#   K13  peak_leak_pcs.athinput with particles/deposit_shape=cic (deck's uniform spread): the twin P0K's start-up
#   U13  peak_leak_pcs.athinput as is (pcs, uniform): P0C's deck on v0.13, against S0's P0U (tracks-acf)
# then cmp of every tab and of the history files against S0's P0cic (K13) and P0U (U13), and deposit_t0.py.
set -uo pipefail
OUT=$1; EXE=$2; S0=$3
mkdir -p "$OUT"
HERE=$(cd "$(dirname "$0")" && pwd)
DECKP=$HERE/../inputs/peak_leak_pcs.athinput
P0=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false
common=(time/nlim=1 fastflow/start_time_0=1000.0 particles/traj_ntrack=317 particles/traj_dcycle=1)
declare -A OPTS=([K13]="particles/deposit_shape=cic" [U13]="")
pids=()
for m in K13 U13; do
  mkdir -p "$OUT/$m"
  # shellcheck disable=SC2086
  ( /usr/bin/time -v "$EXE" -i "$DECKP" -d "$OUT/$m" problem/id_file="$P0/fields.bin" \
      particles/particle_file="$P0/particles_track.nrp" "${common[@]}" ${OPTS[$m]} \
      > "$OUT/$m/athena.log" 2> "$OUT/$m/time.log"; echo $? > "$OUT/$m/exit_code" ) &
  pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
rc=0
declare -A REF=([K13]=P0cic [U13]=P0U)
for m in K13 U13; do
  e=$(cat "$OUT/$m/exit_code"); echo "== $m exit $e"; [[ $e == 0 ]] || rc=1
  grep -i -E "guard|error|warn|Terminat|spread|deposit_shape" "$OUT/$m/athena.log" | tail -n 8
  grep -E "Elapsed|Maximum resident" "$OUT/$m/time.log"
  r=$S0/${REF[$m]}
  nsame=0; ndiff=0
  for f in "$OUT/$m"/tab/*.tab "$OUT/$m"/*.hst; do
    b=$(basename "$f"); g=$(find "$r" -name "$b" | head -n 1)
    if [[ -z $g ]]; then echo "   no counterpart in ${REF[$m]}: $b"; continue; fi
    if cmp -s <(grep -v '^#' "$f") <(grep -v '^#' "$g"); then nsame=$((nsame+1)); else ndiff=$((ndiff+1)); echo "   DIFFERS: $b"; fi
  done
  echo "   $m against S0 ${REF[$m]} (tracks-acf): $nsame files equal (comment lines skipped), $ndiff differ"
done
python "$HERE/deposit_t0.py" --run "P0cic_acf=$S0/P0cic" --run "K13=$OUT/K13" --run "P0U_acf=$S0/P0U" \
    --run "U13=$OUT/U13" --out "$OUT/deposit_t0" \
    --title "Deposit at t = 0: core-v0.13 (K13 cic, U13 pcs) against core/tracks-acf (S0)" || rc=$?
exit $rc
