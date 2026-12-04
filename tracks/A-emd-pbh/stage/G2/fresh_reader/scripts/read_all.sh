#!/bin/bash
# Fresh reader (batch 76): run jreader.py on the four GR members and the seven Newtonian controls.
# Usage (registered): read_all.sh OUTDIR   (4 readers at a time; OMP/BLAS threads 1)
set -u
OUT="$1"
S=/data/haiyangw/nrpic/scratch/A-emd-pbh
HERE="$(cd "$(dirname "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R="python $HERE/jreader.py run"
jobs_list=(
 "P0L|$R --name P0L --box 20 --dirs $S/A-20261122-235305-4ea0aa5 --hst $S/A-20261122-235305-4ea0aa5/peak.nrpic.hst --out $OUT/P0L.json"
 "P2p|$R --name P2p --box 20 --dirs $S/A-20261202-125122-f42448f --hst $S/A-20261202-125122-f42448f/peak.nrpic.hst --out $OUT/P2p.json"
 "P0C|$R --name P0C --box 20 --dirs $S/A-20261202-220619-cbbdd1b/P0C $S/A-20261203-181313-c67390c/P0C_cont --hst $S/A-20261202-220619-cbbdd1b/P0C/peak.nrpic.hst $S/A-20261203-181313-c67390c/P0C_cont/peak.nrpic.hst --out $OUT/P0C.json"
 "P0S|$R --name P0S --box 20 --dirs $S/A-20261202-220619-cbbdd1b/P0S $S/A-20261204-012854-2a002f8/P0S_cont --hst $S/A-20261202-220619-cbbdd1b/P0S/peak.nrpic.hst $S/A-20261204-012854-2a002f8/P0S_cont/peak.nrpic.hst --out $OUT/P0S.json"
 "N-P0|$R --name N-P0 --box 20 --tmin 4.0 --tmax 7.45 --dirs $S/A-20261201-125233-f505653/N-P0 --out $OUT/N-P0.json"
 "NB|$R --name NB --box 40 --tmin 4.0 --tmax 7.45 --dirs $S/A-20261201-172403-ac06e1b/NB --out $OUT/NB.json"
 "NP|$R --name NP --box 20 --tmin 4.0 --tmax 7.45 --dirs $S/A-20261202-054520-4963fc5/NP --out $OUT/NP.json"
 "N2|$R --name N2 --box 20 --tmin 4.0 --tmax 7.45 --dirs $S/A-20261201-182112-b4bcbab/N2 --out $OUT/N2.json"
 "NM|$R --name NM --box 20 --tmin 3.0 --tmax 7.45 --dirs $S/A-20261202-055650-2153618/NM --out $OUT/NM.json"
 "N64|$R --name N64 --box 20 --tmin 4.0 --tmax 8.5 --dirs $S/A-20261202-110311-b59d53d/N64 --out $OUT/N64.json"
 "NP64|$R --name NP64 --box 20 --tmin 4.0 --tmax 8.5 --dirs $S/A-20261202-110312-33d57a0/NP64 --out $OUT/NP64.json"
)
pids=()
for j in "${jobs_list[@]}"; do
  name="${j%%|*}"; cmd="${j#*|}"
  while [ "$(jobs -rp | wc -l)" -ge 4 ]; do wait -n; done
  $cmd > "$OUT/$name.log" 2>&1 &
done
wait
grep -l Traceback "$OUT"/*.log && exit 1
exit 0
