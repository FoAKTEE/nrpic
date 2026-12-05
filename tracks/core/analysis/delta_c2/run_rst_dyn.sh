#!/usr/bin/env bash
# Restart test (c2) of source item C2 on the dynamic deck, one rank, serial executable.
#
#   run_rst_dyn.sh <outdir> <serial exe>
#
# full: decks/dyn_dip.athinput to t = 0.33 (12 cycles; level 1 at the end of cycle 2, one more
# block at cycle 3, level 2 at the end of cycle 8) with a restart file every 0.1 of time
# (cycles 2, 6, 11).  r1: restart from the file of cycle 2, written before the regrid of that
# cycle.  r2: restart from the file of cycle 6, inside a stretch without a regrid.
# Clause: at every later check the MeshBlocks and flags of the uninterrupted run; reported:
# whether the criterion's lines are the same text, and the largest ratio difference if not.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
{ echo "run_rst_dyn $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16)"; } > "$res"
python3 "$here/make_id.py" "$out/dyn_dip.bin" --kind kasner --n 48 --box 0.0 72.0 --dip 0.25 6.0 30.9 38.7 33.6 >> "$res"
"$here/run_case.sh" "$out/full" "$exe" "$here/decks/dyn_dip.athinput" problem/id_file="$out/dyn_dip.bin" \
    time/tlim=0.33 output4/dt=0.1 mesh_refinement/max_nmb_per_rank=400
echo "--- full: exit $?, $(grep -c '^Z4c_AMR lapse_ratio:' "$out/full/athena.log") checks" >> "$res"
grep '^Z4c_AMR lapse_ratio:' "$out/full/athena.log" | awk '{print "   cycle", $4, "t", $6, "blocks", $8, $13, $14}' >> "$res"
ls -l "$out/full/rst" >> "$res"
ok=1
pids=()
for n in 1 2; do
  RST=$(printf '%s/full/rst/dyn.%05d.rst' "$out" $n) "$here/run_case.sh" "$out/r$n" "$exe" unused & pids+=($!)
done
wait "${pids[0]}"; echo "--- r1: exit $?" >> "$res"; wait "${pids[1]}"; echo "--- r2: exit $?" >> "$res"
for n in 1 2; do
  echo "--- r$n against full" >> "$res"
  grep -h "NRPIC: \(no\|refinement counters\)" "$out/r$n/athena.log" | cut -c1-200 >> "$res"
  python3 "$here/cmp_lines.py" "$out/full/athena.log" "$out/r$n/athena.log" >> "$res" || ok=0
  for f in $(cd "$out/full" && ls *.hst tab/*.00001.tab 2>/dev/null); do
    if [[ $f == *.hst ]]; then
      nr=$(grep -vc '^#' "$out/r$n/$f")
      if [[ $nr -gt 0 ]] && cmp -s <(grep -v '^#' "$out/r$n/$f") <(grep -v '^#' "$out/full/$f" | tail -n "$nr"); then echo "$f: the $nr records of r$n are the last records of full, same text" >> "$res"
      else echo "$f: the $nr records of r$n are not the last records of full as text" >> "$res"; fi
    elif cmp -s "$out/full/$f" "$out/r$n/$f"; then echo "$f of full and r$n: identical bytes" >> "$res"
    else echo "$f of full and r$n: differ" >> "$res"; fi
  done
done
if [[ $ok -eq 1 ]]; then echo "VERDICT (criterion lines the same text after restart): HOLDS" >> "$res"; else echo "VERDICT (criterion lines the same text after restart): FAILS" >> "$res"; fi
cat "$res"
[[ $ok -eq 1 ]]
