#!/usr/bin/env bash
# Restart test (c1) of source item C2 on the unit deck (frozen lapse, one rank).
#
#   run_rst_unit.sh <outdir> <exe>
#
# full: case a1 of run_unit.sh with a restart file every cycle, 12 cycles.  r5: restart from the
# file of cycle 5 (between the regrids of cycles 4 and 6).  r6: restart from the file of cycle 6
# (written before the regrid of its cycle: the restarted run performs it first).  The criterion's
# lines of every cycle the restarted runs share with the full run must be the same text.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
{ echo "run_rst_unit $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16)"; } > "$res"
python3 "$here/make_id.py" "$out/unit_dip.bin" --kind flat --n 48 --box 0.0 6.0 --dip 0.5 0.5 0.45 3.3 2.6 >> "$res"
{ cat "$here/decks/unit_dip.athinput"
  printf '\n<output2>\nfile_type = rst\ndcycle    = 1\n\n<output3>\nfile_type = tab\nvariable  = z4c\ndcycle    = 12\nslice_x2  = 3.3\nslice_x3  = 2.6\n'; } > "$out/unit_rst.athinput"
"$here/run_case.sh" "$out/full" "$exe" "$out/unit_rst.athinput" problem/id_file="$out/unit_dip.bin"
echo "--- full: exit $?" >> "$res"
ok=1
for n in 5 6; do
  rst=$(printf '%s/full/rst/unit.%05d.rst' "$out" $n)
  ls -l "$rst" "$rst.amr" >> "$res" 2>&1
  RST=$rst "$here/run_case.sh" "$out/r$n" "$exe" unused
  echo "--- r$n: exit $?" >> "$res"
  python3 "$here/cmp_lines.py" "$out/full/athena.log" "$out/r$n/athena.log" >> "$res" || ok=0
  for f in $(cd "$out/full" && ls tab 2>/dev/null | tail -1); do
    if cmp -s "$out/full/tab/$f" "$out/r$n/tab/$f"; then echo "tab/$f of full and r$n: identical bytes" >> "$res"
    else echo "tab/$f of full and r$n: differ (see cmp_lines for the lapse; other fields to rounding on a refined mesh, cosmo_amr.md 4.2)" >> "$res"; fi
  done
done
if [[ $ok -eq 1 ]]; then echo "VERDICT: HOLDS" >> "$res"; else echo "VERDICT: FAILS" >> "$res"; fi
cat "$res"
[[ $ok -eq 1 ]]
