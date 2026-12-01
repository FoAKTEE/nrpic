#!/usr/bin/env bash
# Batch 49 (decision 0061 item 7; predictions periodic_threshold JOURNAL 2026-12-01 09:27 PST): processor smoke test
# of the card member P2p and the t = 0 deposit of the box deck on release core-v0.10:
#   P0v10: P0's data (P0L's member) with inputs/peak_leak.athinput, one cycle, v0.10 processor build;
#   P2p:   the data of P2p (twice the particles per direction, res_id.sh), same deck, one cycle.
# The t = 0 tab of tmunu_E along x of each is compared with P0L's (v0.6, A-20261122-235305-4ea0aa5) by
# deposit_t0.py.   smoke_p2p.sh <outdir> <P2p data dir>
set -uo pipefail
OUT=$1; P2P=$2
mkdir -p "$OUT"
HERE=$(cd "$(dirname "$0")" && pwd)
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp
DECK=$HERE/../inputs/peak_leak.athinput
P0=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OMP_PROC_BIND=false
common=(time/nlim=1 fastflow/start_time_0=1000.0 particles/traj_ntrack=317 particles/traj_dcycle=1)
rc=0
for m in P0v10 P2p; do
  if [[ $m == P0v10 ]]; then D=$P0; else D=$P2P; fi
  mkdir -p "$OUT/$m"
  /usr/bin/time -v "$EXE" -i "$DECK" -d "$OUT/$m" problem/id_file="$D/fields.bin" \
      particles/particle_file="$D/particles_track.nrp" "${common[@]}" > "$OUT/$m/athena.log" 2> "$OUT/$m/time.log" || rc=$?
  echo "== $m exit $rc"; grep -i -E "cycle=|guard|error|warn|Terminat|deposit" "$OUT/$m/athena.log" | tail -n 8
  grep -E "Elapsed|Maximum resident" "$OUT/$m/time.log"
done
python "$HERE/deposit_t0.py" --run "P0L_v06=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261122-235305-4ea0aa5" \
    --run "P0_v10=$OUT/P0v10" --run "P2p_v10=$OUT/P2p" --out "$OUT/deposit_t0" || rc=$?
exit $rc
