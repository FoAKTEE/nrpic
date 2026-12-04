#!/bin/bash
# Reduce and compare the existing 128^3 M1 card members of the M1 agent (their dumps are read, never
# changed): th1_existing.sh OUT
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
R=/work/hdd/bfvt/hwang57/nrpic
PY=${TH1_PY:-$R/.venv/bin/python3}
IN=$R/tracks/orch/delta/pbh/m1/inputs
OUT=$1; mkdir -p "$OUT"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
fail=0
red() { # src amp seed tag
  local ov="scalar_field/table_file=$IN/p$2/table_caseI_p$2.txt scalar_field/noise_mode_file=$IN/p$2/modes_caseI_p$2_n1024.txt job/rng_seed=$3"
  "$PY" "$HERE/th1_reduce.py" "$1" "$IN/pbh_caseI_p$2_n128.athinput" $ov --out="$OUT/$4" > "$OUT/$4.reduce.log" 2>&1 || { fail=1; tail -3 "$OUT/$4.reduce.log"; }
}
A=$R/scratch/orch/orch-20261204-135738-3535433
B=$R/scratch/orch/orch-20261204-143355-3bf428d
for a in 1e-3 2e-3 5e-3 1e-2; do red $A/p${a}_n128 $a 20261204 p${a}_s20261204 & done
wait
for s in 20261205 20261206 20261207; do red $B/s$s/p1e-2_n128 1e-2 $s p1e-2_s$s & done
wait
for a in 1e-3 2e-3 5e-3 1e-2; do
  m="$OUT/p${a}_s20261204"
  [[ $a == 1e-2 ]] && m="$m $OUT/p1e-2_s20261205 $OUT/p1e-2_s20261206 $OUT/p1e-2_s20261207"
  "$PY" "$HERE/th1_compare.py" "$OUT" m1_p${a}_existing "$IN/pbh_caseI_p${a}_n128.athinput" scalar_field/table_file=$IN/p$a/table_caseI_p$a.txt scalar_field/noise_mode_file=$IN/p$a/modes_caseI_p${a}_n1024.txt -- $m || fail=1
done
exit $fail
