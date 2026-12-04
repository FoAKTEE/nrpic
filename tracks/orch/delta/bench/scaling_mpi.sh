#!/usr/bin/env bash
# Weak and strong scaling of the card MPI build on the cards of ONE allocation (the user's rule of
# 2026-12-04: bench weak scaling before production). Called on a login node with the job id of an
# allocation; every case is one srun step with tracks/orch/delta/gpu_bind_srun.sh (journal entry 5):
#
#   scaling_mpi.sh <jobid> <casefile> <outdir> [exe]
#
# casefile lines: <name> <ranks> <deck relative to the repository> [athena args...]
# ranks above CARDS_PER_NODE (default 4) are spread over several nodes of the allocation.
# <outdir>/scaling.csv: name,ranks,exit,nmb,cycles,wall_s,zone_cycles_per_s,gpu_name,peak_MiB
# peak_MiB: largest rise of used memory on any card of the case's nodes over its run (every card of
# those nodes sampled each 0.5 s into <case>/gpumem.csv, minus each card's first sample); MEMLOG=0 skips.
# NODES=host[,host]: run every case (and its memory sampler) on these nodes of the allocation; without it
# Slurm picks, and the sampler may land on another node than the case (journal entry 26). Check the
# cards are free first: lanes are shared with the queue workers and the agents' runs.
# Not a registered run (srun cannot run inside a local run of nrpic-run): its directory gets a
# hand-written record, said so in the journal.
set -uo pipefail
job=${1:?jobid}; cases=${2:?casefile}; out=${3:?outdir}
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)
exe=${4:-$repo/.work/build_gpu_mpi_v13/src/athena}
mkdir -p "$out"; out=$(cd "$out" && pwd)
[[ -f $out/scaling.csv ]] || echo "name,ranks,exit,nmb,cycles,wall_s,zone_cycles_per_s,gpu_name,peak_MiB" > "$out/scaling.csv"
while read -r name np deck args; do
  [[ -z ${name:-} || $name == \#* ]] && continue
  d=$out/$name; mkdir -p "$d"
  cpn=${CARDS_PER_NODE:-4}   # 4 on A100x4 nodes, 8 on A100x8 and H200x8 nodes
  nn=$(( (np + cpn - 1) / cpn )); ppn=$(( np < cpn ? np : cpn ))
  w=(); [[ -n ${NODES:-} ]] && w=(-w "$(tr , '\n' <<< "$NODES" | head -n "$nn" | paste -sd,)")
  mon=
  if [[ ${MEMLOG:-1} == 1 ]]; then
    srun --jobid="$job" --overlap "${w[@]}" -N "$nn" --ntasks-per-node=1 --gpus-per-node="$cpn" --gpu-bind=none -c 1 --mem=1g \
      bash -c 'h=$(hostname -s); nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits -lms 500 | sed -u "s/^/$h,/"' \
      < /dev/null > "$d/gpumem.csv" 2>/dev/null &
    mon=$!; sleep 3
  fi
  t0=$(date +%s.%N)
  # shellcheck disable=SC2086
  ( cd "$d" && ulimit -c 0 && timeout 600 srun --jobid="$job" --overlap --kill-on-bad-exit=1 "${w[@]}" -N "$nn" -n "$np" --ntasks-per-node="$ppn" \
      --gpus-per-node="$ppn" --gpu-bind=none -c 8 --mem=$((ppn * ${MEM_PER_CARD_G:-40}))g --export=ALL,MPICH_GPU_SUPPORT_ENABLED=1 \
      "$repo/tracks/orch/delta/gpu_bind_srun.sh" "$exe" -i "$repo/$deck" $args < /dev/null > athena.log 2>&1 ); rc=$?
  t1=$(date +%s.%N)
  [[ -n $mon ]] && { sleep 1; kill "$mon" 2>/dev/null; wait "$mon" 2>/dev/null; }
  peak=$(awk -F', *' 'NF >= 3 && $3 ~ /^[0-9]+$/ {k = $1 "," $2; if (!(k in b)) b[k] = $3; r = $3 - b[k]; if (r > m) m = r}
                       END {print m + 0}' "$d/gpumem.csv" 2>/dev/null)
  zc=$(sed -n 's/^zone-cycles\/cpu_second = //p' "$d/athena.log" | tail -1)
  cyc=$(sed -n 's/^time=.* cycle=\([0-9]*\)$/\1/p' "$d/athena.log" | tail -1)
  nmb=$(sed -n 's/^Total number of MeshBlocks = //p' "$d/athena.log" | head -1)
  gname=$(srun --jobid="$job" --overlap -N1 -n1 --gpus=1 nvidia-smi --query-gpu=name --format=csv,noheader < /dev/null 2>/dev/null | head -1)
  echo "$name,$np,$rc,${nmb:-},${cyc:-},$(echo "$t1 - $t0" | bc),${zc:-},$gname,${peak:-}" | tee -a "$out/scaling.csv"
done < "$cases"
