#!/usr/bin/env bash
# Card test (d) of source item C2: the criterion on one A100 against the processors.
#
#   run_card.sh <outdir> <card exe> <dir of the serial unit run> <dir that holds run A>
#
# d1  unit case a1 (decks/unit_dip.athinput, 12 cycles) on the card, against its prediction
#     and against the lines of the serial processor run of the same case.
# d2  the dynamic run A (decks/dyn_dip.athinput to t = 1, the ladder) on the card, against the
#     lines of the processor run A.
# Clause: the same MeshBlocks and the same flags at every check; ratios within the floors
# stated in the journal (1e-13 for d1, 1e-10 for d2).  Writes <outdir>/RESULT.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2; ser=$3; adir=$4
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
py=python3; $py -c "import numpy" 2>/dev/null || py=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python
{ echo "run_card $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>&1 | head -2
  echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}; serial unit run $ser; run A in $adir"; } > "$res"
ok=1
$py "$here/make_id.py" "$out/unit_dip.bin" --kind flat --n 48 --box 0.0 6.0 --dip 0.5 0.5 0.45 3.3 2.6 >> "$res"
$py "$here/make_id.py" "$out/dyn_dip.bin" --kind kasner --n 48 --box 0.0 72.0 --dip 0.25 6.0 30.9 38.7 33.6 >> "$res"
cmp "$out/dyn_dip.bin" "$adir/dyn_dip.bin" >> "$res" 2>&1 && echo "dyn_dip.bin: the bytes of run A's file" >> "$res"
$py "$here/predict.py" predict "$out/pred_a1.json" --n 48 --nb 8 --box 0.0 6.0 --check 1 --interval 2 --cycles 12 \
    --dip 0.5 0.5 0.45 3.3 2.6 --ladder 0.9 0.75 0.6 --hyst 0.1 --levels 4 > "$out/pred_a1.txt" || ok=0
"$here/run_case.sh" "$out/d1" "$exe" "$here/decks/unit_dip.athinput" problem/id_file="$out/unit_dip.bin" mesh_refinement/max_nmb_per_rank=1000
r1=$?
"$here/run_case.sh" "$out/d2" "$exe" "$here/decks/dyn_dip.athinput" problem/id_file="$out/dyn_dip.bin" mesh_refinement/max_nmb_per_rank=700
r2=$?
echo "exit status: d1 $r1, d2 $r2; $(grep -h Elapsed "$out/d1/time.txt" "$out/d2/time.txt" | tr -s ' \t' ' ' | paste -sd';')" >> "$res"
[[ $r1 -eq 0 && $r2 -eq 0 ]] || ok=0
{ echo "--- d1 against its prediction"; $py "$here/predict.py" compare "$out/pred_a1.json" "$out/d1/athena.log" | grep -v "^cycle .* ok$" | head -30
  echo "--- d1 against the serial processor run of case a1"; $py "$here/cmp_lines.py" "$ser/a1/athena.log" "$out/d1/athena.log" --tol 1e-13 || ok=0
  echo "--- d2 against the processor run A"; $py "$here/cmp_lines.py" "$adir/A/athena.log" "$out/d2/athena.log" --tol 1e-10 || ok=0
  echo "--- d2: history file against A's"; $py - "$adir/A" "$out/d2" <<'PY'
import sys
import numpy as np
def hst(d):
    import glob
    p = glob.glob(d + "/dyn.z4c*.hst")[0]
    x = np.loadtxt(p, ndmin=2)
    return x
a, b = hst(sys.argv[1]), hst(sys.argv[2])
n = min(len(a), len(b))
print(f"records {len(a)} and {len(b)}; largest relative difference per column over the first {n}:",
      " ".join(f"{np.max(np.abs(a[:n, j] - b[:n, j])/np.maximum(np.abs(a[:n, j]), 1e-300)):.1e}" for j in range(a.shape[1])))
PY
} >> "$res" 2>&1
if [[ $ok -eq 1 ]]; then echo "VERDICT: HOLDS" >> "$res"; else echo "VERDICT: FAILS" >> "$res"; fi
cat "$res"
[[ $ok -eq 1 ]]
