#!/usr/bin/env bash
# Test F1 of source item C1 on processors: the homogeneous radiation universe from a = 1 to 100.
#
#   t_f1.sh <outdir> <athena executable> <cases> [<mesh cells per side, default 8>]
#
# cases (comma list), each a serial run of problems/cosmo/flrw_radiation.athinput on one MeshBlock,
# all at once:
#   c1   H_0 dt = 1/128 (the step of the draft's 32^3 mesh at Courant 0.25)
#   c2   H_0 dt = 1/256
#   y1   H_0 dt = (1/128)(1 + 1e-12): the second step realisation of decision 0083
# The solution is homogeneous, so the number of cells does not enter it; 8^3 cells cost 64 times
# less than the draft's 32^3 (which runs on a card). With c1 and c2 present the analysis
# f1_analyse.py is run on them.
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; exe=${2:?exe}; cases=${3:?cases}; n=${4:-8}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd "$here/../../../.." && pwd)
deck=$repo/problems/cosmo/flrw_radiation.athinput
mkdir -p "$out"; cd "$out"
cfl() { python3 -c "import sys; n=int(sys.argv[1]); print(repr({'c1': n/128.0, 'c2': n/256.0, 'y1': (n/128.0)*(1.0+1e-12)}[sys.argv[2]]))" "$n" "$1"; }
pids=()
for c in ${cases//,/ }; do
  "$here/run_case.sh" "$out/$c" "$exe" "$deck" mesh/nx1=$n mesh/nx2=$n mesh/nx3=$n meshblock/nx1=$n \
      meshblock/nx2=$n meshblock/nx3=$n time/cfl_number="$(cfl "$c")" & pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
for c in ${cases//,/ }; do
  echo "$c: $(grep -h "zone-cycles/cpu_second\|cpu time used" "$out/$c/athena.log" | tr '\n' ' ') $(tail -1 "$out/$c/athena.log")"
  tail -1 "$out/$c"/*.user.hst | cut -c1-140
done | tee "$out/f1_runs.txt"
if [[ -d $out/c1 && -d $out/c2 ]]; then
  python3 "$here/f1_analyse.py" "$out" "$out/c1" "$out/c2" | tee "$out/f1.txt" || fail=1
fi
exit $fail
