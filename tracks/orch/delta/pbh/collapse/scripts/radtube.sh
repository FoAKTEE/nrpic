#!/bin/bash
# Tests C1 and C2 of collapse/JOURNAL.md: the stock dyn_grmhd shock tube and the radiation-limit
# tube at four tracer densities, on the processor build of release core-v0.13 (no source change).
#   radtube.sh OUT        (registered: nrpic-run submit ... -- bash <this> '$NRPIC_RUN_DIR')
# No srun or sbatch inside. One core per run, at most five at once.
set -u
OUT=$1
REPO=/work/hdd/bfvt/hwang57/nrpic
HERE=$(cd "$(dirname "$0")/.." && pwd)
EXE=$REPO/.work/build_cpu_v13/src/athena
mkdir -p "$OUT"
sha256sum "$EXE" > "$OUT/exe.sha256"
( mkdir -p "$OUT/sod" && cd "$OUT/sod" && "$EXE" -i "$REPO/athenak/inputs/dyn_grmhd/sod.athinput" \
    > log.txt 2>&1; echo "sod exit $?" > exit.txt ) &
for s in 1e0 1e-4 1e-8 1e-12; do
  ( mkdir -p "$OUT/s$s" && cd "$OUT/s$s" && "$EXE" -i "$HERE/decks/radtube.athinput" \
      problem/dl=$s problem/dr=$s > log.txt 2>&1; echo "s$s exit $?" > exit.txt ) &
done
wait
cat "$OUT"/*/exit.txt
python3 "$HERE/scripts/radtube_check.py" "$OUT" | tee "$OUT/check.txt"
