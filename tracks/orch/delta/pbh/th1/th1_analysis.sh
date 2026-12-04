#!/bin/bash
# All comparisons, tables and figures of TH-1 from the registered member runs listed in runs.list:
#   th1_analysis.sh OUT [label ...]
# runs.list: label | deck (relative to the repository) | overrides | member directories (globs, relative to scratch/orch)
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
R=/work/hdd/bfvt/hwang57/nrpic
PY=${TH1_PY:-$R/.venv/bin/python3}
OUT=$1; shift; mkdir -p "$OUT"; ONLY=" $* "
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
fail=0
while IFS='|' read -r label deck ov globs; do
  label=$(echo $label); [[ -z $label || $label == \#* ]] && continue
  [[ $ONLY != "  " && $ONLY != *" $label "* ]] && continue
  deck=$(echo $deck); mem=""
  for g in $globs; do for d in $R/scratch/orch/$g; do [[ -e $d/th1_modes.npz ]] && mem="$mem $d"; done; done
  if [[ -z $mem ]]; then echo "== $label: no members yet"; continue; fi
  ovx=""; for o in $ov; do ovx="$ovx ${o//@R@/$R}"; done
  "$PY" "$HERE/th1_compare.py" "$OUT" "$label" "$R/$deck" $ovx -- $mem || fail=1
done < "$HERE/runs.list"
"$PY" "$HERE/th1_summary.py" "$OUT"/cmp_*.npz > "$OUT/summary.txt" 2>&1 || fail=1
for f in "$OUT"/cmp_*.npz; do
  l=$(basename "$f" .npz); l=${l#cmp_}
  "$PY" "$HERE/th1_fig.py" fig1 "$OUT/fig1_$l.png" "$f" "$l" || fail=1
  "$PY" "$HERE/th1_fig.py" fields "$OUT/fields_$l.png" "$f" "$l" || fail=1
done
for fam in m1c32 m1c128 m0c32; do
  items=""; for f in "$OUT"/cmp_${fam}_sc*.npz; do [[ -e $f ]] || continue; l=$(basename "$f" .npz); items="$items ${l#cmp_}=$f"; done
  [[ -n $items ]] && { "$PY" "$HERE/th1_fig.py" sweep "$OUT/sweep_$fam.png" $items || fail=1; }
done
exit $fail
