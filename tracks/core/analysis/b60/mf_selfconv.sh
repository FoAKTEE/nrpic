#!/usr/bin/env bash
# Batch 60, Track E's request 2 of mf_check (CHECK.md 2b row M1''): the one-field path (deck SP1)
# and the two-field path with the spectator's quantum mode off (deck SPq, noise_mode_scale_2 = 0),
# each at Courant 0.25, 0.125, 0.0625, with dumps at the same times in all six runs (dump_dt =
# 10 steps at 0.25 less 1e-6, so the dump falls at cycle 10k, 20k, 40k), to t = 3.5.
# Release core-v0.12 processor build (scratch/core/exe/core_nrpic_v12/athena_cpu, the source of
# the branch executable core_multi-field that E's runs used). Decks and mode files are read in
# place from Track E's worktree (read-only).
#   mf_selfconv.sh <outdir>      (MAXJ=3 runs at a time, one core each)
set -uo pipefail
OUT=$1
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/athena_cpu
IN=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/mf_check/inputs
export OMP_NUM_THREADS=1
DDT=0.4908728   # 10 x 4.908739e-02 - 1e-6
sha256sum "$EXE" "$IN/SP1.athinput" "$IN/SP1_modes.txt" "$IN/SPq.athinput" "$IN/SP_modes.txt" > "$OUT/inputs.sha256"
MAXJ=${MAXJ:-3}
: > "$OUT/status.txt"
run() {   # name deck modefile cfl [extra]
  local name=$1 deck=$2 modes=$3 cfl=$4; shift 4
  mkdir -p "$OUT/$name"
  ( cd "$OUT/$name" || exit 1
    s0=$(date +%s)
    "$EXE" -i "$deck" scalar_field/noise_mode_file="$modes" time/cfl_number="$cfl" time/tlim=3.5 \
      scalar_field/dump_dt=$DDT "$@" > athena.log 2>&1
    rc=$?
    echo "$name $rc $(( $(date +%s) - s0 ))" >> "$OUT/status.txt" )
}
for c in 0.0625 0.125 0.25; do
  tag=${c#0.}
  while (( $(jobs -rp | wc -l) >= MAXJ )); do wait -n; done
  run "SP1_$tag" "$IN/SP1.athinput" "$IN/SP1_modes.txt" "$c" &
  while (( $(jobs -rp | wc -l) >= MAXJ )); do wait -n; done
  run "SPoff_$tag" "$IN/SPq.athinput" "$IN/SP_modes.txt" "$c" scalar_field/noise_mode_scale_2=0.0 &
done
wait
cat "$OUT/status.txt"
