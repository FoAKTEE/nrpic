#!/usr/bin/env bash
# Batch 62 (decision 0072 item 7; predictions S0a-S0d, periodic_threshold JOURNAL 2026-12-02 03:04 PST): processor test of
# core's continuous spread of capped clouds before any card member. NOT RUN before core publishes the executables
# (scratch/core/exe/core_tracks-acf/READY); the option's name and value are arguments because core fixes them.
#   spread_s0.sh <outdir> <athena_cpu of core_tracks-acf> <P2p data dir> '<option key=value, e.g. particles/deposit_cap_spread=shape>'
# Four one-cycle runs of inputs/peak_leak.athinput (finder off): P0 and P2p data, option off and on; then deposit_t0.py on
# the four t = 0 tabs of tmunu_E (S0a jumps at the root faces, S0c E at the peak). S0b (the E integral, option on against
# off, 1e-10) is read from each run's history files; which column holds it is to be checked when the runs exist.
set -uo pipefail
OUT=$1; EXE=$2; P2P=$3; OPT=$4
mkdir -p "$OUT"
HERE=$(cd "$(dirname "$0")" && pwd)
DECK=$HERE/../inputs/peak_leak.athinput
P0=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OMP_PROC_BIND=false
common=(time/nlim=1 fastflow/start_time_0=1000.0 particles/traj_ntrack=317 particles/traj_dcycle=1)
rc=0
for m in P0off P0on P2poff P2pon; do
  case $m in P0*) D=$P0 ;; *) D=$P2P ;; esac
  extra=(); [[ $m == *on ]] && extra=("$OPT")
  mkdir -p "$OUT/$m"
  /usr/bin/time -v "$EXE" -i "$DECK" -d "$OUT/$m" problem/id_file="$D/fields.bin" \
      particles/particle_file="$D/particles_track.nrp" "${common[@]}" "${extra[@]}" \
      > "$OUT/$m/athena.log" 2> "$OUT/$m/time.log" || rc=$?
  echo "== $m exit $rc"; grep -i -E "cycle=|guard|error|warn|Terminat|deposit|spread" "$OUT/$m/athena.log" | tail -n 8
done
python "$HERE/deposit_t0.py" --run "P0_off=$OUT/P0off" --run "P0_on=$OUT/P0on" --run "P2p_off=$OUT/P2poff" \
    --run "P2p_on=$OUT/P2pon" --out "$OUT/deposit_t0" || rc=$?
exit $rc
