#!/bin/bash
# Publishes the executables of branch core/noise-tensor for scouting runs (decision 0013):
# copies the card and processor executables built from <commit> to
# /data/haiyangw/nrpic/scratch/core/exe/core_noise-tensor/ with COMMIT, SHA256SUMS, READY
# and the example decks and mode files of the card check.
#   publish.sh <commit of the source> <card exe> <processor exe> <READY text file> <dir of the n1024 mode files>
# Run from the worktree. The source under athenak/ must be the same at <commit> and HEAD.
set -euo pipefail
C=$(git rev-parse --verify "$1^{commit}")
G=$2; P=$3; R=$4; M=$5
if ! git diff --quiet "$C" HEAD -- athenak/; then
  echo "publish.sh: athenak/ differs between $C and HEAD" >&2
  exit 1
fi
D=/data/haiyangw/nrpic/scratch/core/exe/core_noise-tensor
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
for f in sr_stochastic.athinput usr_stochastic.athinput sr_stochastic_tensor.athinput \
         usr_stochastic_tensor.athinput sr_stochastic_modes.txt usr_stochastic_modes.txt \
         sr_stochastic_tensor_modes.txt usr_stochastic_tensor_modes.txt; do
  put "problems/scalar/$f" "$D/examples/$f"
done
for f in sr_modes_n1024.txt sr_tmodes_n1024.txt usr_modes_n1024.txt usr_tmodes_n1024.txt; do
  put "$M/$f" "$D/examples/$f"
done
{
  echo "$C"
  echo "branch core/noise-tensor; source of athenak/ at this commit (git show $C:athenak/...)"
} > "$D/COMMIT.new"
mv -f "$D/COMMIT.new" "$D/COMMIT"
( cd "$D" && sha256sum athena_gpu athena_cpu examples/* > SHA256SUMS.new && mv -f SHA256SUMS.new SHA256SUMS )
if [ "$R" != "-" ]; then cp "$R" "$D/READY.new"; mv -f "$D/READY.new" "$D/READY"; fi

ls -la "$D" "$D/examples"
cat "$D/COMMIT"
