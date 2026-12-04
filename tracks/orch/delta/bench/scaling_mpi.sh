#!/usr/bin/env bash
# Weak and strong scaling of the card MPI build on the cards of ONE allocation (the user's rule of
# 2026-12-04: bench weak scaling before production). Called on a login node with the job id of an
# allocation; every case is one srun step with tracks/orch/delta/gpu_bind_srun.sh (journal entry 5):
#
#   scaling_mpi.sh <jobid> <casefile> <outdir> [exe]
#
# casefile lines: <name> <ranks> <deck relative to the repository> [athena args...]
# ranks above CARDS_PER_NODE (default 4) are spread over several nodes of the allocation.
# <outdir>/scaling.csv: name,ranks,exit,nmb,cycles,wall_s,zone_cycles_per_s,gpu_name
# Not a registered run (srun cannot run inside a local run of nrpic-run): its directory gets a
# hand-written record, said so in the journal.
set -uo pipefail
job=${1:?jobid}; cases=${2:?casefile}; out=${3:?outdir}
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)
exe=${4:-$repo/.work/build_gpu_mpi_v13/src/athena}
mkdir -p "$out"; out=$(cd "$out" && pwd)
[[ -f $out/scaling.csv ]] || echo "name,ranks,exit,nmb,cycles,wall_s,zone_cycles_per_s,gpu_name" > "$out/scaling.csv"
while read -r name np deck args; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  d=$out/$name; mkdir -p "$d"
  cpn=${CARDS_PER_NODE:-4}   # 4 on A100x4 nodes, 8 on A100x8 and H200x8 nodes
  nn=$(( (np + cpn - 1) / cpn )); ppn=$(( np < cpn ? np : cpn ))
  t0=$(date +%s.%N)
  # shellcheck disable=SC2086
  ( cd "$d" && ulimit -c 0 && timeout 600 srun --jobid="$job" --overlap -N "$nn" -n "$np" --ntasks-per-node="$ppn" \
      --gpus-per-node="$ppn" --gpu-bind=none -c 8 --mem=$((ppn * ${MEM_PER_CARD_G:-40}))g --export=ALL,MPICH_GPU_SUPPORT_ENABLED=1 \
      "$repo/tracks/orch/delta/gpu_bind_srun.sh" "$exe" -i "$repo/$deck" $args < /dev/null > athena.log 2>&1 ); rc=$?
  t1=$(date +%s.%N)
  zc=$(sed -n 's/^zone-cycles\/cpu_second = //p' "$d/athena.log" | tail -1)
  cyc=$(sed -n 's/^time=.* cycle=\([0-9]*\)$/\1/p' "$d/athena.log" | tail -1)
  nmb=$(sed -n 's/^Total number of MeshBlocks = //p' "$d/athena.log" | head -1)
  gname=$(srun --jobid="$job" --overlap -N1 -n1 --gpus=1 nvidia-smi --query-gpu=name --format=csv,noheader < /dev/null 2>/dev/null | head -1)
  echo "$name,$np,$rc,${nmb:-},${cyc:-},$(echo "$t1 - $t0" | bc),${zc:-},$gname" | tee -a "$out/scaling.csv"
done < "$cases"
