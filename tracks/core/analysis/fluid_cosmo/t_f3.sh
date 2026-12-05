#!/usr/bin/env bash
# Test F3 of source item C1 on processors: a plane wave of zeta = 1e-3 through horizon re-entry.
#
#   t_f3.sh <outdir> <athena executable> <f3_wave_n32.nrcosmo2> <f3_wave_n64.nrcosmo2> <transfer_mu0.txt> [tlim]
#
# Serial runs, all at once (deck decks/f3_wave.athinput; the files cut to 8 cells across the wave):
#   n32    32 cells per wavelength, H_0 dt = 0.039
#   n64    64 cells per wavelength, the same step
#   n32h   32 cells, half the step
# and runs of zero steps for the constraints of the initial slice:
#   z32g3, z64g3   the two files with nghost = 3 (fourth-order differences)
#   z32f, z32fg3   the 64-cell file (64, 16, 16) read onto the (32, 8, 8) mesh: every cell
#                  interpolated from a file mesh twice as fine (nghost 4 and 3)
# then f3_analyse.py on n32, n64, n32h.
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; exe=${2:?exe}; f32=${3:?}; f64=${4:?}; table=${5:?}; tlim=${6:-119.0}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
deck=$here/decks/f3_wave.athinput
mkdir -p "$out"; cd "$out"
python3 "$here/f3_prep.py" "$f32" "$out/w32.nrcosmo2" 8 | tee "$out/prep.txt" || exit 1
python3 "$here/f3_prep.py" "$f64" "$out/w64.nrcosmo2" 8 | tee -a "$out/prep.txt" || exit 1
m64="mesh/nx1=64 mesh/x2max=15.707963267948966 mesh/x3max=15.707963267948966"
run() { local name=$1; shift; "$here/run_case.sh" "$out/$name" "$exe" "$deck" job/basename="$name" "$@"; }
pids=()
run n32  time/tlim="$tlim" problem/id_file="$out/w32.nrcosmo2" & pids+=($!)
run n64  time/tlim="$tlim" problem/id_file="$out/w64.nrcosmo2" $m64 time/cfl_number=0.02 & pids+=($!)
run n32h time/tlim="$tlim" problem/id_file="$out/w32.nrcosmo2" time/cfl_number=0.005 & pids+=($!)
fail=0
run z32g3  time/nlim=0 mesh/nghost=3 problem/id_file="$out/w32.nrcosmo2" || fail=1
run z64g3  time/nlim=0 mesh/nghost=3 problem/id_file="$out/w64.nrcosmo2" $m64 time/cfl_number=0.02 || fail=1
run z32f   time/nlim=0 problem/id_file="$f64" || fail=1
run z32fg3 time/nlim=0 mesh/nghost=3 problem/id_file="$f64" || fail=1
for p in "${pids[@]}"; do wait "$p" || fail=1; done
{
  echo "constraints of the initial slice: sqrt(norm2/Volume) of the history file, cycle 0"
  for c in n32 n64 z32g3 z64g3 z32f z32fg3; do
    python3 - "$out/$c" "$c" <<'PY'
import glob, sys, math
sys.path.insert(0, sys.argv[0] and ".")
f = glob.glob(sys.argv[1] + "/*.z4c*.hst")[0]
names = None
for ln in open(f):
    if ln.startswith("#"):
        if "[1]=" in ln: names = [w.split("=", 1)[1] for w in ln[1:].split()]
        continue
    v = dict(zip(names, map(float, ln.split()))); break
print("%-7s H %.6e  M %.6e  (Mx %.3e)" % (sys.argv[2], math.sqrt(abs(v["H-norm2"])/v["Volume"]),
      math.sqrt(abs(v["M-norm2"])/v["Volume"]), math.sqrt(abs(v["Mx-norm2"])/v["Volume"])))
PY
  done
  for c in n32 n64 n32h; do echo "$c: $(grep -h "zone-cycles/cpu_second\|cpu time used" "$out/$c/athena.log" | tr '\n' ' ') $(tail -1 "$out/$c/athena.log")"; done
} 2>&1 | tee "$out/f3_runs.txt"
python3 "$here/f3_analyse.py" "$out" "$table" n32="$out/n32" n64="$out/n64" n32h="$out/n32h" | tee "$out/f3.txt" || fail=1
exit $fail
