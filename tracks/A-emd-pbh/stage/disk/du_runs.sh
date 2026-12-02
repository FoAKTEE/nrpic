#!/usr/bin/env bash
# Batch 56 (decisions 0063 item 5, 0064 item 7): sizes of Track A's run directories under scratch/A-emd-pbh, read at low
# priority (ionice -c3 nice du), largest first, and the restart files of each run (count and size). Read-only.
#   du_runs.sh <outdir>
set -uo pipefail
OUT=$1
S=/data/haiyangw/nrpic/scratch/A-emd-pbh
cd "$S" || exit 1
for d in */; do
  d=${d%/}
  [ "$d" = tmp ] && continue
  sz=$(ionice -c3 nice -n 19 du -s --block-size=1M "$d" 2>/dev/null | cut -f1)
  nr=$(find "$d" -name '*.rst' -type f 2>/dev/null | wc -l)
  rs=$(find "$d" -name '*.rst' -type f -printf '%s\n' 2>/dev/null | awk '{s+=$1} END {printf "%d", s/1048576}')
  printf '%s\t%s\t%s\t%s\n' "$sz" "$d" "$nr" "$rs"
done | sort -rn > "$OUT/du_runs.tsv"
awk -F'\t' '{t+=$1; r+=$4} END {printf "total %.1f GB in %d dirs; restart files %.1f GB\n", t/1024, NR, r/1024}' "$OUT/du_runs.tsv"
head -n 40 "$OUT/du_runs.tsv"
