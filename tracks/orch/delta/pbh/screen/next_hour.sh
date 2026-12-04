#!/usr/bin/env bash
# One registered processor step: (1) the rest of the M1 screen (to 800 chunks), (2) its strata with members and
# full s, (3) the histogram test on the M1 bulk screen, (4) the M0 strata from the screens that exist.
#   next_hour.sh OUT [NW]
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); out=$1; nw=${2:-32}
repo=$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")
source "$here/screen_args_m1_p1e-2.sh"
# shellcheck disable=SC2086
"$here/screen_cpu.sh" "$SCREEN_OUT" "$nw" $SCREEN_ARGS --batch 4 --stop-after "${STOP_AFTER:-2100}" | grep -c worker
mkdir -p "$out/m1" "$out/m0"
"$here/m1_strata.sh" "$out/m1" "$nw" | tail -24
NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 "$here/run_step.sh" test1e6.py "$(dirname "$SCREEN_OUT")/m1_p1e-2_proxy64_32_bulk" "$out/m1" --brute 100000 --procs "$nw"
echo "test of the M1 histogram: exit $?"
source "$here/screen_args_m0.sh"
"$here/run_step.sh" screen.py merge "$SCREEN_OUT" > "$out/m0/merge_main.json"
for tail in max min; do
  "$here/run_step.sh" screen.py strata "$SCREEN_OUT" --edges 3.0,3.5,4.0,4.5,5.0,5.5,6.0,6.5 --members 32 --tail $tail \
    --bulk "$repo/scratch/orch/orch-20261204-150155-5a4275b" --out "$out/m0/strata_m0_usr32_$tail.json"
done
