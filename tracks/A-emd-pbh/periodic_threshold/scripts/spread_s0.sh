#!/usr/bin/env bash
# Processor stage S0 of the spread test (decision 0073 item 2: CUBIC cloud only; predictions S0a'-S0d, periodic_threshold
# JOURNAL 2026-12-02 04:25 PST). Rewritten in batch 63 from the batch-62 version (cic, option as argument, never run).
#   spread_s0.sh <outdir> <athena_cpu of core_tracks-acf> <P2p data dir>
# Five one-cycle runs (finder off), in parallel, one thread each; P0cic on inputs/peak_leak.athinput, the four pcs
# members on inputs/peak_leak_pcs.athinput (deposit_shape = pcs, deposit_cap_spread = uniform; shape on the command line):
#   P0cic  P0's data, deck as is (cic, uniform spread): the build's reference against P0L (v0.6), S0d, and the timing base
#   P0U    P0's data, deposit_shape = pcs, deposit_cap_spread = uniform   (card control P0C at t = 0)
#   P0S    P0's data, deposit_shape = pcs, deposit_cap_spread = shape     (card member P0S at t = 0)
#   P2pU   P2p's data, pcs, uniform
#   P2pS   P2p's data, pcs, shape
# then deposit_t0.py on the five t = 0 tabs of tmunu_E (and P0L's v0.6 tab for S0d).
set -uo pipefail
OUT=$1; EXE=$2; P2P=$3
mkdir -p "$OUT"
HERE=$(cd "$(dirname "$0")" && pwd)
DECK=$HERE/../inputs/peak_leak.athinput
# the key deposit_cap_spread must be in the deck on a fresh start (first attempt A-20261202-122611-49d79c6 stopped there)
DECKP=$HERE/../inputs/peak_leak_pcs.athinput
P0=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3
P0L=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261121-131600-02b5d41/P0L
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false
common=(time/nlim=1 fastflow/start_time_0=1000.0 particles/traj_ntrack=317 particles/traj_dcycle=1)
declare -A DATA=([P0cic]=$P0 [P0U]=$P0 [P0S]=$P0 [P2pU]=$P2P [P2pS]=$P2P)
declare -A OPTS=([P0cic]="" [P0U]="" [P0S]="particles/deposit_cap_spread=shape"
                 [P2pU]="" [P2pS]="particles/deposit_cap_spread=shape")
declare -A DK=([P0cic]=$DECK [P0U]=$DECKP [P0S]=$DECKP [P2pU]=$DECKP [P2pS]=$DECKP)
pids=()
for m in P0cic P0U P0S P2pU P2pS; do
  D=${DATA[$m]}
  mkdir -p "$OUT/$m"
  # shellcheck disable=SC2086
  ( /usr/bin/time -v "$EXE" -i "${DK[$m]}" -d "$OUT/$m" problem/id_file="$D/fields.bin" \
      particles/particle_file="$D/particles_track.nrp" "${common[@]}" ${OPTS[$m]} \
      > "$OUT/$m/athena.log" 2> "$OUT/$m/time.log"; echo $? > "$OUT/$m/exit_code" ) &
  pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
rc=0
for m in P0cic P0U P0S P2pU P2pS; do
  e=$(cat "$OUT/$m/exit_code"); echo "== $m exit $e"; [[ $e == 0 ]] || rc=1
  grep -i -E "guard|error|warn|note|Terminat|spread|deposit_shape" "$OUT/$m/athena.log" | tail -n 6
  grep -E "Elapsed|Maximum resident" "$OUT/$m/time.log"
done
runs=(--run "P0L_v06_cic=$P0L")
for m in P0cic P0U P0S P2pU P2pS; do runs+=(--run "$m=$OUT/$m"); done
python "$HERE/deposit_t0.py" "${runs[@]}" --out "$OUT/deposit_t0" \
    --title "Deposit at t = 0 on core/tracks-acf: cic uniform, pcs uniform (U), pcs shape (S)" || rc=$?
exit $rc
