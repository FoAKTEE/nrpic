#!/usr/bin/env bash
# Package deposit-restart, prediction C1: restart files across the two formats, on the
# small deck. From the restart files of t = 2 of an earlier dr_small.sh run (group R):
#   old_from_new  release core-v0.9 continues from the file of the new build (with the
#                 block NRPDEP01)
#   new_from_old  the new build continues from the file of core-v0.9 (without it)
# Both must give the history of core-v0.9 continued from its own file (R/old_adp/B), byte
# for byte: the old reader does not see the block, the new one falls back without it.
#   dr_cross.sh <outdir> <dr_small.sh output with group R>
set -uo pipefail
OUT=$1; RDIR=$2
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../.." && pwd)
EXN=${EXN:-$ROOT/.work/build_cpu_dr2/src/athena}
EXO=${EXO:-/data/haiyangw/nrpic/.work/build_cpu_v09/src/athena}
export OMP_NUM_THREADS=1
sha256sum "$EXN" "$EXO" "$RDIR"/R/new_adp/A/rst/dar.00001.rst.prt \
    "$RDIR"/R/old_adp/A/rst/dar.00001.rst.prt > "$OUT/inputs.sha256"
mkdir -p "$OUT/old_from_new" "$OUT/new_from_old"
(cd "$OUT/old_from_new" && "$EXO" -r "$RDIR/R/new_adp/A/rst/dar.00001.rst" \
    -d "$OUT/old_from_new" > "$OUT/old_from_new/athena.log" 2>&1; echo "old_from_new exit $?") &
(cd "$OUT/new_from_old" && "$EXN" -r "$RDIR/R/old_adp/A/rst/dar.00001.rst" \
    -d "$OUT/new_from_old" > "$OUT/new_from_old/athena.log" 2>&1; echo "new_from_old exit $?") &
wait
REF=$RDIR/R/old_adp/B/dar.nrpic.hst
for x in old_from_new new_from_old; do
  if cmp -s "$OUT/$x/dar.nrpic.hst" "$REF"; then
    echo "$x: history equals core-v0.9 continued from its own file, byte for byte"
  else
    echo "$x: history DIFFERS from core-v0.9 continued from its own file"
  fi
  grep -h "level caps\|deposit block" "$OUT/$x/athena.log"
done
exit 0
