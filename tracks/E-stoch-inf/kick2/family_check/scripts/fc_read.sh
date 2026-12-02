#!/usr/bin/env bash
# kick2/family_check: the registered reading of Delta a_zeta per member (fc_dn.py), the term sizes of the dense
# pair (fc_terms.py) and the figures (fc_fig.py). Usage: fc_read.sh <out> <test run dir> [<level-2 run dir>]
#   members: absent and k of Track E's dn_pairs set (E-20261202-124925-ab2a243, seeds 0-3); pi of core's runs
#   core-20261202-145049-17903c3 (seeds 0, 1) and -145428-82d4173 (2, 3); flow and time of -145049-17903c3 (0, 1)
#   and of this package's E-20261202-163121-0369441 (2); test (h) and (d) of <test run dir>; (L) of <level-2 run dir>.
set -euo pipefail
OUT=$1; T=$2; L=${3:-}
HERE=$(cd "$(dirname "$0")" && pwd)
E=/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261202-124925-ab2a243
CA=/data/haiyangw/nrpic/scratch/core/core-20261202-145049-17903c3
CB=/data/haiyangw/nrpic/scratch/core/core-20261202-145428-82d4173
S2=/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261202-163121-0369441
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=()
R=()
for i in 0 1 2 3; do
  s=$(printf %03d $i)
  P+=(--pair "s$i/absent=$E/fp$s,$E/fm$s" --pair "s$i/k=$E/op$s,$E/om$s")
  if [ $i -le 1 ]; then P+=(--pair "s$i/pi=$CA/pi/op$s,$CA/pi/om$s"); else P+=(--pair "s$i/pi=$CB/pi/op$s,$CB/pi/om$s"); fi
  for m in flow time; do
    if [ $i -le 1 ]; then P+=(--pair "s$i/$m=$CA/$m/op$s,$CA/$m/om$s"); elif [ $i -eq 2 ]; then P+=(--pair "s$i/$m=$S2/$m/op$s,$S2/$m/om$s"); fi
  done
  R+=(--ref "s$i:s$i/absent")
done
P+=(--pair "h/absent=$T/h/absent/fp000,$T/h/absent/fm000")
for m in k pi flow time; do P+=(--pair "h/$m=$T/h/$m/op000,$T/h/$m/om000"); done
R+=(--ref "h:h/absent")
if [ -n "$L" ]; then
  P+=(--pair "L/L0m=$L/L/L0m/fp000,$L/L/L0m/fm000" --pair "L/L2=$L/L/L2/fp000,$L/L/L2/fm000")
  P+=(--pair "Ls/absent=$E/fp000,$E/fm000" --pair "Ls/L0m=$L/L/L0m/fp000,$L/L/L0m/fm000")
  R+=(--ref "L:L/L0m" --ref "Ls:Ls/absent")
fi
python3 "$HERE/fc_dn.py" "$OUT" "${P[@]}" "${R[@]}" --dump 4 --procs "${PROCS:-4}"
python3 "$HERE/fc_terms.py" "$OUT" --plus "$T/d/absent/fp000" --minus "$T/d/absent/fm000"
python3 "$HERE/fc_fig.py" "$OUT" --dn "$OUT/fc_dn.json"
