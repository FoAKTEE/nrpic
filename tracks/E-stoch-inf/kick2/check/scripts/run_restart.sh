#!/bin/bash
# kick2/check B7': continue member TOp (option on) from its restart file at t = 1.03 (usr.00001.rst) with the
# published core_kick-order2 athena_cpu, and compare every dump, .modes and .tmodes written after the restart
# with those of the straight run, byte for byte.   usage: run_restart.sh RUNS32_DIR OUTDIR
set -e
R=$1; OUT=$2
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_kick-order2/athena_cpu
export OMP_NUM_THREADS=1
sha256sum "$EXE" > "$OUT/executable.sha256"
mkdir -p "$OUT/TOpR1" && cd "$OUT/TOpR1"
"$EXE" -r "$R/TOp/rst/usr.00001.rst" > athena.log 2>&1
n=0; same=0; : > ../compare.txt
for f in usr.sf.*.dump usr.sf.*.modes usr.sf.*.tmodes; do
  n=$((n+1))
  if cmp -s "$f" "$R/TOp/$f"; then same=$((same+1)); echo "identical $f" >> ../compare.txt; else echo "DIFFERS $f" >> ../compare.txt; fi
done
echo "files after the restart: $n, identical to the straight run: $same" | tee -a ../compare.txt
