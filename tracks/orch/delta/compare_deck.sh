#!/usr/bin/env bash
# Run one deck with two executables and compare every output file byte for byte.
#
#   compare_deck.sh <outdir> <reference exe> <new exe> <directory of the deck> <deck> [athena args]
#
# The runs start in the deck's directory (so that files the deck names are found) and write
# into <outdir>/ref and <outdir>/new. Writes <outdir>/RESULT; exit 0 only if at least one file
# was written, both runs wrote the same files, and none differs.
set -euo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); ref=$2; new=$3; dir=$4; deck=$5; shift 5
: > "$out/RESULT"
for side in ref new; do
  exe=$ref; [[ $side == new ]] && exe=$new
  mkdir -p "$out/$side"
  ( cd "$dir" && "$exe" -i "$deck" -d "$out/$side" "$@" ) > "$out/$side.log" 2>&1 \
    || echo "$side: exit status $?" >> "$out/RESULT"
done
n=0; bad=0
while IFS= read -r f; do
  n=$((n+1))
  if cmp -s "$out/ref/$f" "$out/new/$f"; then echo "identical $f"; else bad=$((bad+1)); echo "DIFFERS   $f"; fi
done < <(cd "$out/ref" && find . -type f | sort) >> "$out/RESULT"
m=$(cd "$out/new" && find . -type f | wc -l)
echo "$deck: $n files of the reference executable, $m of the new one, $bad differ" >> "$out/RESULT"
if [[ $bad -eq 0 && $n -gt 0 && $n -eq $m ]] && ! grep -q "exit status" "$out/RESULT"; then
  echo "VERDICT: HOLDS" >> "$out/RESULT"; cat "$out/RESULT"; exit 0
fi
echo "VERDICT: FAILS" >> "$out/RESULT"; cat "$out/RESULT"; exit 1
