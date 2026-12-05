#!/usr/bin/env bash
# Test F2 of source item C1: the homogeneous radiation universe from an NRCOSMO2 file gives the
# bytes of `id = flrw` (tracks/core/JOURNAL-delta-c1.md, entry 2).
#
#   t_f2.sh <outdir> <athena executable> [<NRCOSMO2 file of the program's writer, 32^3>]
#
# Runs to t = 0.5 (64 steps of rk3 at Courant 0.25; t = 2 was planned and cut for cost) with history files, binary dumps of the fluid
# primitives, of the Z4c variables and of the constraints, and a restart file:
#   flrw      id = flrw
#   mine      id = file, the file of write_flrw_nrcosmo2.py
#   theirs    id = file, the program's file (if given)
# and compares the files of flrw with those of the others (cmp_runs.py). Exit 0 if no data byte differs.
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; exe=${2:?exe}; theirs=${3:-}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd "$here/../../../.." && pwd)
mkdir -p "$out"; cd "$out"
python3 "$here/write_flrw_nrcosmo2.py" "$out/mine.nrcosmo2" 32 1.0 > /dev/null
{ awk -v f="$out/none" '{print} /^<problem>/{print "id_file = " f}' "$repo/problems/cosmo/flrw_radiation.athinput"
  cat <<'DECK'

<output2>
file_type = bin
variable  = mhd_w
dt        = 0.25

<output3>
file_type = bin
variable  = z4c
dt        = 0.25

<output4>
file_type = bin
variable  = con
dt        = 0.25

<output5>
file_type = rst
dt        = 0.5
DECK
} > "$out/f2.athinput"
fail=0
"$here/run_case.sh" "$out/flrw" "$exe" "$out/f2.athinput" time/tlim=0.5 & p1=$!
"$here/run_case.sh" "$out/mine" "$exe" "$out/f2.athinput" time/tlim=0.5 problem/id=file problem/id_file="$out/mine.nrcosmo2" & p2=$!
p3=""
if [[ -n $theirs ]]; then
  "$here/run_case.sh" "$out/theirs" "$exe" "$out/f2.athinput" time/tlim=0.5 problem/id=file problem/id_file="$theirs" & p3=$!
fi
wait $p1 || fail=1; wait $p2 || fail=1; [[ -z $p3 ]] || wait $p3 || fail=1
{
  echo "== files: mine against theirs"
  if [[ -n $theirs ]]; then cmp "$out/mine.nrcosmo2" "$theirs" && echo "the two NRCOSMO2 files are identical"; fi
  echo "== flrw against mine"
  python3 "$here/cmp_runs.py" "$out/flrw" "$out/mine" || fail=1
  if [[ -n $theirs ]]; then
    echo "== flrw against theirs"
    python3 "$here/cmp_runs.py" "$out/flrw" "$out/theirs" || fail=1
  fi
  for d in flrw mine theirs; do [[ -d $out/$d ]] && { echo "$d: $(tail -1 "$out/$d/athena.log"), $(cat "$out/$d"/*.hst | grep -vc "^#") history records"; }; done
} 2>&1 | tee "$out/f2.txt"
[[ ${PIPESTATUS[0]} -eq 0 ]] || true
grep -q "DIFFER\|MISSING" "$out/f2.txt" && fail=1
[[ $fail -eq 0 ]] && echo "F2: every data byte equal" | tee -a "$out/f2.txt"
exit $fail
