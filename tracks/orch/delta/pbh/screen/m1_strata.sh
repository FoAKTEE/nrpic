#!/usr/bin/env bash
# M1 P_max = 1e-2: bulk screen (every record), strata table with members, the members' full s.
#   m1_strata.sh OUT [NW]
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); out=$1; nw=${2:-32}
source "$here/screen_args_m1_p1e-2.sh"
bulk=$(dirname "$SCREEN_OUT")/m1_p1e-2_proxy64_32_bulk
# shellcheck disable=SC2086
"$here/screen_cpu.sh" "$bulk" "$nw" $M1_SETUP --proxy 64,32 --seed0 21000000000000 --nseed 1048576 --chunk 32768 --batch 4 | tail -4
"$here/run_step.sh" screen.py merge "$SCREEN_OUT" > "$out/merge_main.json"
"$here/run_step.sh" screen.py strata "$SCREEN_OUT" --edges "${EDGES:-2.5,3.0,3.5,4.0,4.5,5.0,5.5,6.0,6.5,7.0}" --members "${MEMBERS:-32}" \
  --bulk "$bulk" --out "$out/strata_m1_p1e-2.json" || exit 1
# shellcheck disable=SC2086
NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "$here/run_step.sh" proxy_test.py "$out" $M1_SETUP --proxies 64,32 \
  --strata "$out/strata_m1_p1e-2.json" --procs "$nw"
