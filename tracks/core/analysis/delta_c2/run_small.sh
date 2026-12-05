#!/usr/bin/env bash
# Two small checks of source item C2 (journal entry 2).
#
#   run_small.sh <outdir> <release exe> <new exe> <log of case a1 of run_unit.sh>
#
# P-f6mesh: AthenaK's mesh-only mode (-m 1) on the proposed F6 deck as it stands, and with its
#   static blocks renamed <refined_region1..4>.
# P-pamr: the release executable with the ladder of <particles_amr> and no <particles> block,
#   on the deck of the unit test; its "NRPIC refine" lines against the criterion's lines of a1.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); rel=$2; new=$3; a1log=$4
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
ulimit -c 0
res=$out/RESULT
{ echo "run_small $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD)"
  echo "rel $rel $(sha256sum < "$rel" | cut -c1-16)"; echo "new $new $(sha256sum < "$new" | cut -c1-16)"; } > "$res"
f6=$wt/tracks/orch/delta/pbh/collapse/decks/f6_peak.athinput
mkdir -p "$out/f6"; cd "$out/f6"
cp "$f6" f6_as_is.athinput
sed 's/^<refinement\([1-4]\)>/<refined_region\1>/' "$f6" > f6_renamed.athinput
for d in f6_as_is f6_renamed; do
  "$new" -i $d.athinput -m 1 > $d.log 2>&1; echo "--- $d: exit $? ($(grep -c '^<refined_region' $d.athinput) blocks named refined_region)" >> "$res"
  grep -E "Total number of MeshBlocks|Physical level|Number of physical" $d.log >> "$res"
done
mkdir -p "$out/pamr"; cd "$out"
python3 "$here/make_id.py" "$out/unit_dip.bin" --kind flat --n 48 --box 0.0 6.0 --dip 0.5 0.5 0.45 3.3 2.6 >> "$res"
{ grep -v "^lapse_ratio_\|^hysteresis\|^max_level\|^verbose" "$here/decks/unit_dip.athinput"
  printf '\n<particles_amr>\nlapse_ratio_1 = 0.9\nlapse_ratio_2 = 0.75\nlapse_ratio_3 = 0.6\nhysteresis    = 0.1\nverbose       = true\n'; } > "$out/pamr.athinput"
"$here/run_case.sh" "$out/pamr" "$rel" "$out/pamr.athinput" problem/id_file="$out/unit_dip.bin" z4c_amr/method=trivial
echo "--- pamr: exit $?, $(grep -c '^NRPIC refine:' "$out/pamr/athena.log") lines NRPIC refine, $(grep -ci 'particle' "$out/pamr/athena.log") lines naming particles" >> "$res"
python3 "$here/cmp_pamr.py" "$out/pamr/athena.log" "$a1log" >> "$res" 2>&1
cat "$res"
grep -q "PAMR COMPARE: HOLDS" "$res"
