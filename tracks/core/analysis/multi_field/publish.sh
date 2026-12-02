#!/bin/bash
# Publishes the executables of branch core/multi-field for scouting runs (decision 0013):
# copies the card and processor executables built from <commit> to
# /data/haiyangw/nrpic/scratch/core/exe/core_multi-field/ with COMMIT, SHA256SUMS, READY
# and the example decks and mode files (those of the card check included).
#   publish.sh <commit of the source> <card exe> <processor exe> <READY text file> <dir of the card mode files>
# Run from the worktree. The source under athenak/ must be the same at <commit> and HEAD.
set -euo pipefail
C=$(git rev-parse --verify "$1^{commit}")
G=$2; P=$3; R=$4; M=$5
if ! git diff --quiet "$C" HEAD -- athenak/; then
  echo "publish.sh: athenak/ differs between $C and HEAD" >&2
  exit 1
fi
if ! git diff --quiet HEAD -- athenak/ problems/scalar/; then
  echo "publish.sh: uncommitted changes under athenak/ or problems/scalar/" >&2
  exit 1
fi
D=/data/haiyangw/nrpic/scratch/core/exe/core_multi-field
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
for f in mf_desitter.athinput mf_desitter_modes.txt mf_desitter_mix_modes.txt \
         mf_spectator.athinput mf_spectator_modes.txt mf_double_quadratic.athinput \
         mf_double_quadratic_modes.txt mf_double_quadratic_tensor_modes.txt \
         mf_wave.athinput sr_stochastic.athinput sr_stochastic_modes.txt \
         mf_desitter3.athinput mf_desitter3_modes.txt mf_desitter4.athinput \
         mf_desitter4_modes.txt mf_triple_quadratic.athinput \
         mf_triple_quadratic_modes.txt; do
  put "problems/scalar/$f" "$D/examples/$f"
done
for f in mf_dq_modes_n256.txt mf_dq_tmodes_n256.txt; do
  put "$M/$f" "$D/examples/$f"
done
# the two-field deck with a lean dump (the twelve variables the reading of Q needs)
T=$(mktemp -p /data/haiyangw/nrpic/scratch/core/tmp)
python3 - "$T" <<'PY'
import sys
lines = open("problems/scalar/mf_double_quadratic.athinput").read().split("\n")
i = lines.index("<scalar_field>")      # the block line, not its mention in the header
lines.insert(i + 1, "dump_vars        = phi, Pi, phi2, Pi2, chi, K, gxx, gxy, gxz, gyy, gyz, gzz"
             "   # lean dump: these variables only")
open(sys.argv[1], "w").write("\n".join(lines))
PY
put "$T" "$D/examples/mf_double_quadratic_lean.athinput"
{
  echo "$C"
  echo "branch core/multi-field; source of athenak/ at this commit (git show $C:athenak/...)"
} > "$D/COMMIT.new"
mv -f "$D/COMMIT.new" "$D/COMMIT"
( cd "$D" && sha256sum athena_gpu athena_cpu examples/* > SHA256SUMS.new && mv -f SHA256SUMS.new SHA256SUMS )
if [ "$R" != "-" ]; then cp "$R" "$D/READY.new"; mv -f "$D/READY.new" "$D/READY"; fi

ls -la "$D" "$D/examples"
cat "$D/COMMIT"
