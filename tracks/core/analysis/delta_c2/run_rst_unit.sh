#!/usr/bin/env bash
# Restart test (c1) of source item C2 on the unit deck (one rank, serial executable).
#
#   run_rst_unit.sh <outdir> <exe>
#
# full: case a1 of run_unit.sh for 8 cycles with a restart file every cycle (regrids at
# cycles 2, 4, 6).  r3: restart from the file of cycle 3 (between the regrids of cycles 2
# and 4).  r4: restart from the file of cycle 4 (written before the regrid of its cycle: the
# restarted run performs it first).  Clause: at every check the restarted runs share with
# the full run, the same MeshBlocks and flags; reported: whether the criterion's lines are
# the same text, and the largest ratio difference if not.  Writes <outdir>/RESULT.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
{ echo "run_rst_unit $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16)"; } > "$res"
python3 "$here/make_id.py" "$out/unit_dip.bin" --kind flat --n 48 --box 0.0 6.0 --dip 0.5 0.5 0.45 3.3 2.6 >> "$res"
{ sed 's/^nlim       = 12/nlim       = 8/; s/^max_nmb_per_rank    = 1400/max_nmb_per_rank    = 1000/' "$here/decks/unit_dip.athinput"
  printf '\n<output2>\nfile_type = rst\ndcycle    = 1\n\n<output3>\nfile_type = tab\nvariable  = z4c\ndcycle    = 8\nslice_x2  = 3.3\nslice_x3  = 2.6\n'; } > "$out/unit_rst.athinput"
grep -n "^nlim\|^max_nmb" "$out/unit_rst.athinput" >> "$res"
"$here/run_case.sh" "$out/full" "$exe" "$out/unit_rst.athinput" problem/id_file="$out/unit_dip.bin"
echo "--- full: exit $?, $(grep -c '^Z4c_AMR lapse_ratio:' "$out/full/athena.log") checks" >> "$res"
ok=1
pids=()
for n in 3 4; do
  rst=$(printf '%s/full/rst/unit.%05d.rst' "$out" $n)
  ls -l "$rst"* >> "$res" 2>&1
  RST=$rst "$here/run_case.sh" "$out/r$n" "$exe" unused & pids+=($!)
done
wait "${pids[0]}"; echo "--- r3: exit $?" >> "$res"; wait "${pids[1]}"; echo "--- r4: exit $?" >> "$res"
for n in 3 4; do
  echo "--- r$n against full" >> "$res"
  python3 "$here/cmp_lines.py" "$out/full/athena.log" "$out/r$n/athena.log" >> "$res" || ok=0
  grep -h "NRPIC: \(no\|refinement counters\)" "$out/r$n/athena.log" | cut -c1-200 >> "$res"
  for f in $(cd "$out/full" && ls *.hst tab/* 2>/dev/null); do
    if [[ $f == *.hst ]]; then
      nr=$(grep -vc '^#' "$out/r$n/$f")
      if [[ $nr -gt 0 ]] && cmp -s <(grep -v '^#' "$out/r$n/$f") <(grep -v '^#' "$out/full/$f" | tail -n "$nr"); then echo "$f: the $nr records of r$n are the last records of full, same text" >> "$res"
      else echo "$f: the $nr records of r$n are not the last records of full as text" >> "$res"; fi
    elif [[ -f $out/r$n/$f ]] && cmp -s "$out/full/$f" "$out/r$n/$f"; then echo "$f of full and r$n: identical bytes" >> "$res"
    elif [[ -f $out/r$n/$f ]]; then echo "$f of full and r$n: differ" >> "$res"; fi
  done
done
if [[ $ok -eq 1 ]]; then echo "VERDICT (criterion lines the same text after restart): HOLDS" >> "$res"; else echo "VERDICT (criterion lines the same text after restart): FAILS" >> "$res"; fi
cat "$res"
[[ $ok -eq 1 ]]
