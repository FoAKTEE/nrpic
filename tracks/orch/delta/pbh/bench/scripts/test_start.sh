#!/usr/bin/env bash
# Start of the benchmark deck on processors (bench/JOURNAL.md entry 2, prediction P-T2): the data files of a
# few cases, two steps of AthenaK each (serial processor executable), the initial Hamiltonian residual
# along the x axis per level, the history at cycle 0, decide.py on the output, host memory and time.
#
#   test_start.sh <outdir> <deck> <label>:<profile>:<amp>:<file n> ... [-- block/key=value ...]
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; deck=$(realpath "${2:?deck}"); shift 2
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
exe=/work/hdd/bfvt/hwang57/nrpic/scratch/orch/bench/bin/athena_cpu
cases=(); extra=()
while (( $# )); do [[ $1 == -- ]] && { shift; extra=("$@"); break; }; cases+=("$1"); shift; done
mkdir -p "$out"
fail=0
for c in "${cases[@]}"; do
  IFS=: read -r lab prof amp n <<< "$c"
  d=$out/$lab; mkdir -p "$d"
  "$PY" "$S/make_bench_data.py" "$d/data.nrcosmo2" --profile "$prof" --amp "$amp" --n "$n" --workers 8 > "$d/data.json" || { fail=1; continue; }
  H=$("$PY" -c "import json; print(repr(json.load(open('$d/data.json'))['hubble']))")
  ( cd "$d" && /usr/bin/time -v -o "$d/time.txt" "$exe" -i "$deck" -d "$d" problem/id_file="$d/data.nrcosmo2" \
      problem/hubble="$H" time/nlim=2 "${extra[@]}" > "$d/athena.log" 2>&1 ) || fail=1
  "$PY" "$S/decide.py" "$d" --json "$d/decision.json" > /dev/null 2> "$d/decide.err" || fail=1
  {
    echo "== $lab ($prof, amp $amp, file $n^3, hubble $H)"
    head -c 600 "$d/data.json"; echo
    grep -h "Total number of MeshBlocks\|zone-cycles/cpu_second\|FATAL\|WARNING\|tracer\|floor" "$d/athena.log" | cut -c1-200 | head -8
    grep -h "Maximum resident\|Elapsed (wall" "$d/time.txt"
    ls "$d/tab" | sed 's/\.[0-9]*\.tab$//' | sort | uniq -c | tr '\n' ' '; echo
    "$PY" - "$d" <<'PY'
import glob, json, math, sys
import numpy as np
d = sys.argv[1]
z = [f for f in glob.glob(d + "/*.z4c.user.hst")]
if z:
    names = None
    for ln in open(z[0]):
        if ln.startswith("#") and "[1]=" in ln:
            names = [w.split("=", 1)[1] for w in ln[1:].split()]
            continue
        if ln.startswith("#"):
            continue
        v = dict(zip(names, map(float, ln.split())))
        print("history t = %.4f: H rms %.4e  M rms %.4e" % (v["time"], math.sqrt(abs(v["H-norm2"]) / v["Volume"]),
              math.sqrt(abs(v["M-norm2"]) / v["Volume"])))
        break
rho_b = json.load(open(d + "/data.json"))["rho_b"]
tabs = sorted(glob.glob(d + "/tab/*.con.00000.tab"))
if tabs:
    names = open(tabs[0]).readlines()[1].lstrip("#").split()
    a = np.loadtxt(tabs[0], ndmin=2)
    col = {n: a[:, i] for i, n in enumerate(names)}
    x, gid, h = col["x1v"], col["gid"], col["con_H"]
    w = np.empty_like(x)
    for g in np.unique(gid):
        s = gid == g
        xs = np.sort(x[s]); w[s] = xs[1] - xs[0]
    for width in sorted(set(np.round(w, 9)), reverse=True):
        s = np.abs(w - width) < 1e-9
        print("x axis, cells of width %.6f (%4d cells, |x| <= %.2f): H rms/(16 pi rho_b) %.3e  max %.3e"
              % (width, s.sum(), np.max(np.abs(x[s])), math.sqrt(np.mean(h[s] ** 2)) / (16 * math.pi * rho_b),
                 np.max(np.abs(h[s])) / (16 * math.pi * rho_b)))
dec = json.load(open(d + "/decision.json"))
print("decide.py:", dec.get("decision"), dec.get("reason"), "slices", dec.get("axis_slices"),
      "ThetaR2 min %.4f" % dec.get("axis_ThetaR2_min", float("nan")), "lapse ratio now %.6f" % dec.get("lapse_ratio_now", float("nan")))
PY
  } 2>&1 | tee -a "$out/test_start.txt"
done
exit $fail
