#!/usr/bin/env bash
# D9a repeated with the launch form of journal entry 5 (rotated card list, tracks/orch/delta/
# gpu_bind_srun.sh), on 1, 2, 4 and 8 cards of one node (an A100x8 or H200x8 node; 4 on A100x4):
#
#   d9a_rot.sh <jobid> <outdir> [max ranks = 8] [mpi exe] [single-card exe]
#
# Deck tracks/orch/delta/decks/z4c_bench_out.athinput (128^3, 64 MeshBlocks, history + z4c dumps).
# <outdir>/RESULT: cmp of every output file of mpiN against mpi1, and mpi1 against the card build
# without MPI; count of GTL device-mismatch lines. Removes nothing.
set -uo pipefail
jid=${1:?jobid}; out=$(mkdir -p "${2:?outdir}" && cd "$2" && pwd); max=${3:-8}
home=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
deck=$home/tracks/orch/delta/decks/z4c_bench_out.athinput
mpi=${4:-$home/.work/build_gpu_mpi_v13/src/athena}; ser=${5:-$home/.work/build_gpu_v13/src/athena}
{ echo "# d9a_rot $(date -Is) job $jid commit $(git -C "$home" rev-parse --short HEAD)"
  sha256sum "$mpi" "$ser" "$deck"; } > "$out/RESULT"
run() {  # <label> <ranks> <exe>
  local label=$1 n=$2 exe=$3 d=$out/$1 t0 rc; mkdir -p "$d"; t0=$(date +%s.%N)
  ( cd "$d" && timeout 600 srun --jobid="$jid" --overlap -N1 -n "$n" --gpus="$n" --gpu-bind=none -c 4 --mem=$((n * 30))g \
      --export=ALL,MPICH_GPU_SUPPORT_ENABLED=1,OMP_NUM_THREADS=1 \
      "$home/tracks/orch/delta/gpu_bind_srun.sh" "$exe" -i "$deck" < /dev/null > athena.log 2>&1 ); rc=$?
  printf "%s ranks=%s exit=%s wall_s=%.1f gtl_mismatch_lines=%s\n" "$label" "$n" "$rc" \
    "$(echo "$(date +%s.%N) - $t0" | bc)" "$(grep -c 'not using the same device' "$d/athena.log")" >> "$out/RESULT"
}
run nompi1 1 "$ser"
for n in 1 2 4 8; do (( n <= max )) && run "mpi$n" "$n" "$mpi"; done
cmpset() {  # <reference label> <label>
  local ref=$out/$1 new=$out/$2 n=0 bad=0 f
  while IFS= read -r f; do
    n=$((n+1)); cmp -s "$ref/$f" "$new/$f" || { bad=$((bad+1)); echo "$2 vs $1 DIFFERS $f"; }
  done < <(cd "$ref" && find . -type f ! -name 'athena.log' | sort)
  echo "$2 vs $1: $n files, $bad differ"
}
{ for n in 2 4 8; do (( n <= max )) && cmpset mpi1 "mpi$n"; done; cmpset nompi1 mpi1; } >> "$out/RESULT"
tail -n 12 "$out/RESULT"
