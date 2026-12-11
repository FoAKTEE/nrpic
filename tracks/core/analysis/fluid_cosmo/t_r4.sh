#!/usr/bin/env bash
# P-R4 of tracks/core/JOURNAL-delta-c1.md entry 13: the file path of the fluid with varying data, the
# executable before the review fixes against the one after, 4 steps on one rank each.
#
#   t_r4.sh <outdir> <old exe> <new exe> <f3_wave_n32.nrcosmo2> <f3_wave_n64.nrcosmo2>
#
#   f4   deck decks/f4_wave_smr.athinput with the 32-cell wave cut to 8 cells across (f3_prep.py): the
#        root cells take the file's values, the cells of the static level are interpolated
#   f3f  deck decks/f3_wave.athinput, root (32, 8, 8), with the (64, 16, 16) file: every cell is
#        interpolated at mid-points
# Both decks get binary dumps of the fluid's primitives and of the Z4c variables every cycle. The
# outputs of old and new are compared with cmp_runs.py. Exit 0 if every file is identical.
set -uo pipefail
ulimit -c 0
out=${1:?}; old=${2:?}; new=${3:?}; f32=${4:?}; f64=${5:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$out"; cd "$out"
python3 "$here/f3_prep.py" "$f32" "$out/w32.nrcosmo2" 8 > "$out/prep.txt" || exit 1
dumps=$'\n<output8>\nfile_type = bin\nvariable = mhd_w\ndcycle = 1\n\n<output9>\nfile_type = bin\nvariable = z4c\ndcycle = 1\n'
{ cat "$here/decks/f4_wave_smr.athinput"; printf '%s' "$dumps"; } > "$out/f4.athinput"
{ cat "$here/decks/f3_wave.athinput"; printf '%s' "$dumps"; } > "$out/f3f.athinput"
fail=0
for tag in old new; do
  exe=$old; [[ $tag == new ]] && exe=$new
  "$here/run_case.sh" "$out/f4/$tag" "$exe" "$out/f4.athinput" problem/id_file="$out/w32.nrcosmo2" \
      time/nlim=4 || fail=1
  "$here/run_case.sh" "$out/f3f/$tag" "$exe" "$out/f3f.athinput" problem/id_file="$f64" \
      time/nlim=4 || fail=1
done
: > "$out/r4.txt"
for c in f4 f3f; do
  echo "== $c (old, new: $(tail -1 "$out/$c/old/athena.log"), $(tail -1 "$out/$c/new/athena.log"))" >> "$out/r4.txt"
  python3 "$here/cmp_runs.py" "$out/$c/old" "$out/$c/new" >> "$out/r4.txt" 2>&1 || fail=1
done
cat "$out/r4.txt"
exit $fail
