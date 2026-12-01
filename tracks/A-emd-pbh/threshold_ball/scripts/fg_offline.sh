#!/usr/bin/env bash
# Decision 0057 item 3 for the ball: the horizon mass of RT2a-B (A-20261128-164121-9ce7b8a, mesh B, faces at 32) repeated
# offline from its restart file rst/ball.00014.rst (t = 48; restart-file times read from the headers: 00012 is t = 40, the chain wrote extra files at its two preemptions) on the deck's angular grid (ntheta 16, lmax 8) and on a finer
# one (ntheta 32, lmax 16), same release v0.10 serial processor build, same flow settings, a search every cycle for two
# cycles, both members at once on one core each. Prediction: threshold_ball JOURNAL entry 24.
#   fg_offline.sh <outdir>
set -uo pipefail
OUT=$1
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
RST=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-164121-9ce7b8a/rst/ball.00014.rst
export OMP_NUM_THREADS=1
pids=()
for g in 16:8 32:16; do
  IFS=: read -r nt lm <<< "$g"
  D=$OUT/nt${nt}_l${lm}; mkdir -p "$D"
  ( cd "$D" && "$EXE" -r "$RST" -d "$D" time/tlim=48.02 time/nlim=-1 fastflow/find_every=1 fastflow/start_time_0=0.0 \
      fastflow/ntheta=$nt fastflow/lmax=$lm fastflow/diagnostics=true fastflow/hmean_tol_0=1e30 > athena.log 2>&1 ) &
  pids+=($!)
done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=$?; done
for g in nt16_l8 nt32_l16; do
  echo "== $g"; grep -i -E "ntheta|lmax|Terminat|error" "$OUT/$g/athena.log" | head -5
  grep -v "^#" "$OUT/$g"/ball.horizon_summary_0.txt 2>/dev/null | tail -3 | cut -c1-120
done
exit $rc
