#!/usr/bin/env bash
# Disk reading of scratch/C-sidm (batch 56; decisions 0063 item 5, 0064 item 7): sizes of every run
# directory and of its rst/ subdirectory (restart files), at low I/O and CPU priority; then
# disk_join.py joins them with the run manifests (status, gate, kind, purpose). Deletes nothing.
#   disk_list.sh OUTDIR
set -euo pipefail
OUT=$1
S=/data/haiyangw/nrpic/scratch/C-sidm
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
WT=$(cd "$H/../../.." && pwd)
echo "disk_list start $(date -u)"
df -B1G /data | tail -1 > "$OUT/df.txt"
: > "$OUT/du_runs.tsv"
for d in "$S"/*/; do
  n=$(basename "$d")
  sz=$(ionice -c3 nice du -s --block-size=1M "$d" 2>/dev/null | cut -f1)
  if [[ -d "$d/rst" ]]; then
    rs=$(ionice -c3 nice du -s --block-size=1M "$d/rst" 2>/dev/null | cut -f1)
    rn=$(find "$d/rst" -maxdepth 1 -name '*.rst' | wc -l)
  else rs=0; rn=0; fi
  printf '%s\t%s\t%s\t%s\n' "$n" "$sz" "$rs" "$rn" >> "$OUT/du_runs.tsv"
done
sort -t$'\t' -k2,2nr "$OUT/du_runs.tsv" -o "$OUT/du_runs.tsv"
"${PYTHON:-$WT/.venv/bin/python}" -I "$H/disk_join.py" --du "$OUT/du_runs.tsv" --runs "$WT/tracks/C-sidm/runs" --out "$OUT"
echo "disk_list end $(date -u)"
