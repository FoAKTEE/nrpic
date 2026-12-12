#!/usr/bin/env bash
# Start of the F6 deck on processors (source item C1): the initial slice on five levels, and a few steps.
#
#   t_f6_start.sh <outdir> <athena executable (MPI)> <lane job id> <ranks> <deck> [block/key=value ...] <label>=<NRCOSMO2 file> ...
#   (environment: NLIM, default 2; MEMG, memory of the step in GB, default 32)
#
# Per file, one run of NLIM steps; then, from the history file and the table output of the constraints
# along the x axis at cycle 0: the Hamiltonian rms over the box, and along the axis per cell width
# (level), with the largest absolute value.
set -uo pipefail
ulimit -c 0
out=${1:?}; exe=${2:?}; lane=${3:?}; np=${4:?}; deck=${5:?}; shift 5
# <ranks> may be N:CPULIST (one core per rank, see run_case.sh --cpus)
cpus=(); [[ $np == *:* ]] && { cpus=(--cpus "${np#*:}"); np=${np%%:*}; }
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$out"; cd "$out"
fail=0
# arguments block/key=value are overrides for every run; the others are <label>=<file>
extra=(); cases=()
for a in "$@"; do if [[ ${a%%=*} == */* ]]; then extra+=("$a"); else cases+=("$a"); fi; done
for lf in "${cases[@]}"; do
  lab=${lf%%=*}; file=${lf#*=}
  "$here/run_case.sh" --np "$np" --lane "$lane" "${cpus[@]}" "$out/$lab" "$exe" "$deck" time/nlim="${NLIM:-2}" \
      job/basename="$lab" problem/id_file="$file" "${extra[@]}" || fail=1
  {
    echo "== $lab ($file)"
    grep -h "Total number of MeshBlocks\|zone-cycles/cpu_second\|cpu time used\|FATAL\|Elapsed\|Maximum resident" -A1 \
        "$out/$lab/athena.log" "$out/$lab/time.txt" | grep -v "^--" | cut -c1-160 | head -12
    python3 - "$out/$lab" <<'PY'
import glob, math, sys
import numpy as np
run = sys.argv[1]
f = glob.glob(run + "/*.z4c*.hst")[0]
names = None
for ln in open(f):
    if ln.startswith("#"):
        if "[1]=" in ln: names = [w.split("=", 1)[1] for w in ln[1:].split()]
        continue
    v = dict(zip(names, map(float, ln.split())))
    print("history t = %.4f: H rms %.4e  M rms %.4e" % (v["time"], math.sqrt(abs(v["H-norm2"])/v["Volume"]),
          math.sqrt(abs(v["M-norm2"])/v["Volume"])))
tabs = sorted(glob.glob(run + "/tab/*.con.00000.tab"))
if tabs:
    with open(tabs[0]) as fh:
        fh.readline(); names = fh.readline().replace("#", " ").split()
    a = np.loadtxt(tabs[0], ndmin=2)
    d = {n: a[:, i] for i, n in enumerate(names)}
    x, gid, h = d["x1v"], d["gid"], d["con_H"]
    w = np.empty_like(x)
    for g in np.unique(gid):
        s = gid == g
        xs = np.sort(x[s]); w[s] = xs[1] - xs[0]
    for width in sorted(set(np.round(w, 9)), reverse=True):
        s = np.abs(w - width) < 1e-9
        print("x axis, cells of width %.6f (%4d cells, |x| <= %.2f): H rms %.4e  max %.4e"
              % (width, s.sum(), np.max(np.abs(x[s])), math.sqrt(np.mean(h[s]**2)), np.max(np.abs(h[s]))))
PY
  } 2>&1 | tee -a "$out/f6_start.txt"
done
exit $fail
