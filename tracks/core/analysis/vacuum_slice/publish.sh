#!/bin/bash
# Publishes the executables of branch core/vacuum-slice for scouting runs (decision 0013):
# copies the card and processor executables built from <commit> to
# /data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice/ with COMMIT, SHA256SUMS, READY,
# the card list and the example decks with their mode files and table.  The three records
# (COMMIT, SHA256SUMS, READY) are also copied into tracks/core/analysis/vacuum_slice/.
#   publish.sh <commit of the source> <card exe> <processor exe> <READY text file | ->
# Run from the worktree.  The source under athenak/ must be the same at <commit> and HEAD.
# Files are replaced by rename; nothing that exists is deleted.
set -euo pipefail
C=$(git rev-parse --verify "$1^{commit}")
G=$2; P=$3; R=$4
if ! git diff --quiet "$C" HEAD -- athenak/; then
  echo "publish.sh: athenak/ differs between $C and HEAD" >&2
  exit 1
fi
A=tracks/core/analysis/vacuum_slice
D=/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice
mkdir -p "$D/examples"
put() {  # put <source> <published path>
  local src=$1 dst=$2
  if [ -f "$dst" ] && [ "$(sha256sum < "$src")" = "$(sha256sum < "$dst")" ]; then
    echo "unchanged: $dst"
  else
    cp "$src" "$dst.new"
    mv -f "$dst.new" "$dst"
    echo "copied: $dst"
  fi
}
put "$G" "$D/athena_gpu"
put "$P" "$D/athena_cpu"
put "$A/card.list" "$D/card.list"
for f in usr_stochastic_solved.athinput usr_stochastic_modes.txt usr_stochastic_tensor_modes.txt; do
  put "problems/scalar/$f" "$D/examples/$f"
done
for f in f6_largeNG_n32.athinput usr_stochastic_tensor_solved.athinput; do
  put "$A/decks/$f" "$D/examples/$f"
done
for f in table_largeNG_h.txt modes_largeNG_n225.txt modes_largeNG_n961.txt; do
  put "$A/inputs/$f" "$D/examples/$f"
done
{
  echo "$C"
  echo "branch core/vacuum-slice (origin/core/nrpic dba5596db + main 9451d6dc6); source of athenak/ at this commit (git show $C:athenak/...)"
} > "$D/COMMIT.new"
mv -f "$D/COMMIT.new" "$D/COMMIT"
( cd "$D" && sha256sum athena_gpu athena_cpu card.list examples/* > SHA256SUMS.new && mv -f SHA256SUMS.new SHA256SUMS )
if [ "$R" != "-" ]; then cp "$R" "$D/READY.new"; mv -f "$D/READY.new" "$D/READY"; fi
cp "$D/COMMIT" "$A/COMMIT"
cp "$D/SHA256SUMS" "$A/SHA256SUMS"
[ -f "$D/READY" ] && cp "$D/READY" "$A/READY"
ls -la "$D" "$D/examples"
cat "$D/COMMIT"
