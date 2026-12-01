#!/usr/bin/env bash
# Package deposit-restart, prediction R3: the lead's test RS (analysis/restart_s1l/
# rs_run.sh, pair a9) with the new processor build. From Track A's S1L restart file
# rst/peak.00001.rst (t = 50.004, cycle 5386; run A-20261123-025907-97bab8d, box deck, CIC,
# deposit_adaptive): A = four cycles straight with restart files every 0.02 in t (the
# first at cycle 5388, now with the block NRPDEP01), B = continued from that file to
# cycle 5390. dr_s1l_compare.py compares B with A and A with the lead's a9/A (core-v0.9).
#   dr_s1l.sh <outdir>
set -uo pipefail
OUT=$1
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../.." && pwd)
EXN=${EXN:-$ROOT/.work/build_cpu_dr/src/athena}
S1L=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261123-025907-97bab8d
RST=$S1L/rst/peak.00001.rst
DATA=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-emd-pbh-20261115-155802-9a6596f/S_mu0.3
export OMP_NUM_THREADS=1
sha256sum "$EXN" "$RST" "$RST.prt" > "$OUT/inputs.sha256"
COMMON="problem/id_file=$DATA/fields.bin particles/particle_file=$DATA/particles.nrp"
A=$OUT/new/A; B=$OUT/new/B
mkdir -p "$A" "$B"
echo "== A $(date +%T)"
# shellcheck disable=SC2086
(cd "$A" && "$EXN" -r "$RST" -d "$A" $COMMON time/nlim=5390 output7/dt=0.02 \
    > "$A/athena.log" 2>&1)
echo "A exit $? $(date +%T)"
R=$(ls "$A"/rst/peak.*.rst 2>/dev/null | sort | head -1)
echo "restart files: $(ls "$A"/rst | tr '\n' ' ')"
echo "B from $R"
# shellcheck disable=SC2086
(cd "$B" && "$EXN" -r "$R" -d "$B" $COMMON time/nlim=5390 > "$B/athena.log" 2>&1)
echo "B exit $? $(date +%T)"
grep -h "level caps\|deposit block" "$B/athena.log"
exit 0
