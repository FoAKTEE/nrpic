#!/usr/bin/env bash
# Test D9a of HANDOFF-DELTA.md section 6 (with P-D9a of tracks/orch/delta/JOURNAL.md entry 3): the
# vacuum puncture tracks/orch/delta/decks/z4c_bench_out.athinput with the card MPI build on 1, 2
# and 4 cards of one node, and the card build without MPI on one card, compared file by file.
#
#   d9a.sh <jobid of an allocation with 4 cards on one node> <outdir>
#
# Runs as srun steps (--overlap) inside that allocation, one after the other. Each run writes into
# <outdir>/<label>/ with athena.log; MPICH_GPU_SUPPORT_ENABLED=1 for the MPI build. Writes
# <outdir>/RESULT (cmp of every output file against mpi1, then against the build without MPI).
# Removes nothing.
set -uo pipefail
jid=${1:?jobid}; out=$(mkdir -p "${2:?outdir}" && cd "$2" && pwd)
home=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
deck=$home/tracks/orch/delta/decks/z4c_bench_out.athinput
mpi=$home/.work/build_gpu_mpi_v13/src/athena
ser=$home/.work/build_gpu_v13/src/athena
{
  echo "# d9a $(date -Is) job $jid commit $(git -C "$home" rev-parse --short HEAD)"
  sha256sum "$mpi" "$ser" "$deck"
  echo "# ldd of the MPI build (gtl):"; ldd "$mpi" | grep -E "gtl|mpi" | sed 's/^/#   /'
} > "$out/RESULT"
run() {  # <label> <ntasks> <exe> <extra env>
  local label=$1 n=$2 exe=$3 envs=$4 d=$out/$1 t0 t1
  mkdir -p "$d"; t0=$(date +%s.%N)
  srun --jobid="$jid" --overlap -N1 -n"$n" --gpus-per-task=1 --cpus-per-task=4 --mem=100g \
       --gpu-bind=verbose,per_task:1 \
       /usr/bin/env $envs bash -c "cd '$d' && exec '$exe' -i '$deck'" > "$d/athena.log" 2>&1
  local rc=$?; t1=$(date +%s.%N)
  printf "%s ntasks=%s exit=%s wall_s=%.1f\n" "$label" "$n" "$rc" "$(echo "$t1 - $t0" | bc)" >> "$out/RESULT"
}
run nompi1 1 "$ser" "OMP_NUM_THREADS=1"
run mpi1   1 "$mpi" "MPICH_GPU_SUPPORT_ENABLED=1 OMP_NUM_THREADS=1"
run mpi2   2 "$mpi" "MPICH_GPU_SUPPORT_ENABLED=1 OMP_NUM_THREADS=1"
run mpi4   4 "$mpi" "MPICH_GPU_SUPPORT_ENABLED=1 OMP_NUM_THREADS=1"
cmpset() {  # <reference label> <label>
  local ref=$out/$1 new=$out/$2 n=0 bad=0 f
  while IFS= read -r f; do
    n=$((n+1))
    if cmp -s "$ref/$f" "$new/$f"; then echo "$2 vs $1 identical $f"
    else bad=$((bad+1)); echo "$2 vs $1 DIFFERS   $f"; fi
  done < <(cd "$ref" && find . -type f ! -name 'athena.log' | sort)
  echo "$2 vs $1: $n files, $bad differ"
}
{ cmpset mpi1 mpi2; cmpset mpi1 mpi4; cmpset nompi1 mpi1; } >> "$out/RESULT"
tail -n 8 "$out/RESULT"
