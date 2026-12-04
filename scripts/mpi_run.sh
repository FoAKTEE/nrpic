#!/usr/bin/env bash
# Run AthenaK on several MPI ranks: with mpirun (Open MPI, as on anta) or with srun (Cray
# MPICH, as on NCSA Delta, which has no mpirun).
#
#   scripts/mpi_run.sh <rundir> <athinput | file.rst> [extra athena args...]
#
# - As scripts/gpu_run.sh: <athinput> is passed as -i, a file ending in .rst as -r; athena
#   runs with its working directory set to <rundir> and with -d <rundir>; stdout+stderr go
#   to <rundir>/athena.<timestamp>.log (symlink athena.log -> latest) with the header and
#   the footer of scripts/_athena_job.sh (exit status; the card memory in the footer is the
#   peak of the busiest card). Paths of particle files and tables in the extra arguments
#   must be absolute (tracks/core/interfaces/mpi.md section 7).
# - The line that starts the ranks is
#     <mpirun> --bind-to none -np NP [MPIRUN_EXTRA] [gpu_bind.sh] <exe> -i <input> -d <rundir> ...
#   or
#     srun [allocation options] -n NP -c CPUS [GPU_REQUEST] [SRUN_EXTRA] <exe> -i <input> -d <rundir> ...
#   With mpirun, NP=2 and nothing else set it is the line of the MPI smoke test of the
#   releases (tracks/core/analysis/release/mpi_smoke_v08.py) and writes the same bytes.
#
# Modes:
#   default  blocking; returns the status of the launcher. Where it is called: inside a
#            Slurm job that holds NP tasks, or (mpirun) on a machine whose processors are
#            not scheduled (anta). With srun outside a job the step opens its own
#            allocation: the allocation options below are added.
#   BATCH=1  non-blocking sbatch of this script: the job asks for NP tasks of CPUS cores
#            and, for a card run, the cards; the executable is first copied into <rundir>.
#
# Environment:
#   ATHENA_EXE     the MPI executable (required: an MPI build has no fixed place)
#   NP             number of ranks (default 2); the mesh must have at least NP MeshBlocks
#   MPI_LAUNCH     mpirun | srun (default: mpirun if the program MPIRUN exists, else srun)
#   MPIRUN         the mpirun program (default: mpirun on PATH)
#   MPIRUN_EXTRA   further mpirun options, split at blanks (e.g. "--map-by :OVERSUBSCRIBE
#                  -x CUDA_VISIBLE_DEVICES" in a job whose tasks are fewer than NP)
#   SRUN_EXTRA     further options of the srun step, split at blanks (e.g.
#                  "--gpu-bind=verbose,per_task:1 --cpu-bind=cores")
#   CPUS           cores per rank (default 1)
#   GPUS_PER_RANK  0 (default): a processor build. 1: a card build, one card per rank.
#                  Under mpirun each rank starts through tracks/core/analysis/mpi/gpu_bind.sh
#                  (rank r sees the r-th card of the job). Under srun the step asks
#                  GPU_REQUEST and MPICH_GPU_SUPPORT_ENABLED=1 is exported (Cray MPICH
#                  passes device buffers only with it; without it a segmentation fault).
#                  For a processor run under srun MPICH_GPU_SUPPORT_ENABLED=0 is exported
#                  (a build without the card-aware library stops at start-up when it is 1).
#   GPU_REQUEST    the card request of a card run (default --gpus-per-task=1 under srun,
#                  --gres=gpu:NP for the job of BATCH=1 under mpirun; "none": no option)
#   allocation options (BATCH=1, or srun outside a job): TIME (default 00:30:00), JOB_NAME
#                  (default athena-mpi), and for a card run PARTITION (default preempt) and
#                  SLURM_EXTRA, for a processor run CPU_PARTITION (default cpu) and
#                  CPU_SLURM_EXTRA (account, memory, ...: scripts/README.md, "Options of the
#                  batch system")
# The marker of the shared card queue (NRPIC_QUEUE_*) is removed at the top, as in the other
# scripts that submit (decision 0037 item 4).
set -euo pipefail
for _v in $(compgen -e | grep -E '^NRPIC_QUEUE_' || true); do unset "$_v"; done; unset _v

if [[ $# -lt 2 ]]; then
  awk 'NR>1 && /^#/ {sub(/^# ?/, ""); print; next} NR>1 {exit}' "$0"
  exit 1
fi

# a job submitted with BATCH=1 runs a spooled copy of this file: the submission passes
# the location of the scripts along (NRPIC_SCRIPTS, as scripts/gpu_batch.sh)
SCRIPTS=${NRPIC_SCRIPTS:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
REPO=$(dirname "$SCRIPTS")
EXE=${ATHENA_EXE:?set ATHENA_EXE to an MPI build of AthenaK}
NP=${NP:-2}
CPUS=${CPUS:-1}
TIME=${TIME:-00:30:00}
JOB_NAME=${JOB_NAME:-athena-mpi}
MPIRUN=${MPIRUN:-mpirun}
GPUS_PER_RANK=${GPUS_PER_RANK:-0}
[[ $NP =~ ^[1-9][0-9]*$ ]] || { echo "ERROR: NP='$NP' must be a whole number of at least 1" >&2; exit 1; }
[[ $GPUS_PER_RANK == 0 || $GPUS_PER_RANK == 1 ]] || {
  echo "ERROR: GPUS_PER_RANK='$GPUS_PER_RANK' must be 0 (processor build) or 1 (one card per rank)" >&2; exit 1; }
launch=${MPI_LAUNCH:-}
if [[ -z $launch ]]; then
  if command -v "$MPIRUN" >/dev/null 2>&1; then launch=mpirun; else launch=srun; fi
fi
[[ $launch == mpirun || $launch == srun ]] || {
  echo "ERROR: MPI_LAUNCH='$launch' must be mpirun or srun" >&2; exit 1; }
if [[ $launch == mpirun ]] && ! command -v "$MPIRUN" >/dev/null 2>&1; then
  echo "ERROR: MPI_LAUNCH=mpirun but no program '$MPIRUN' (set MPIRUN, or MPI_LAUNCH=srun)" >&2; exit 1
fi

mkdir -p "$1"
rundir=$(cd "$1" && pwd)
input=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
shift 2
[[ -f $input ]] || { echo "ERROR: no such file: $input" >&2; exit 1; }
[[ -x $EXE ]]   || { echo "ERROR: executable not found: $EXE" >&2; exit 1; }
EXE=$(cd "$(dirname "$EXE")" && pwd)/$(basename "$EXE")

# options of an allocation: a card job and a processor job have their own partition and
# (on Delta) their own account
if [[ $GPUS_PER_RANK == 1 ]]; then
  partition=${PARTITION:-preempt}
  # shellcheck disable=SC2206
  alloc_extra=( ${SLURM_EXTRA:-} )
  if [[ $launch == srun ]]; then gpu_request=${GPU_REQUEST:---gpus-per-task=1}
  else gpu_request=${GPU_REQUEST:---gres=gpu:$NP}; fi
  if [[ $gpu_request == none ]]; then gpu_request=(); else
    # shellcheck disable=SC2206
    gpu_request=( $gpu_request )
  fi
else
  partition=${CPU_PARTITION:-cpu}
  # shellcheck disable=SC2206
  alloc_extra=( ${CPU_SLURM_EXTRA:-} )
  gpu_request=()
fi
# shellcheck disable=SC2206
mpirun_extra=( ${MPIRUN_EXTRA:-} )
# shellcheck disable=SC2206
srun_extra=( ${SRUN_EXTRA:-} )

ts=$(date +%Y%m%d-%H%M%S)
if [[ $input == *.rst ]]; then
  inflag=-r
else
  inflag=-i
  if [[ $(dirname "$input") != "$rundir" ]]; then
    cp "$input" "$rundir/$(basename "$input")"
  fi
fi
athargs=("$inflag" "$input" -d "$rundir" "$@")

if [[ ${BATCH:-0} == 1 ]]; then
  snap=$rundir/athena.$ts.exe
  cp "$EXE" "$snap"
  jid=$(sbatch --parsable -p "$partition" -n "$NP" -c "$CPUS" "${gpu_request[@]}" -t "$TIME" \
          -J "$JOB_NAME" -o "$rundir/slurm-%j.out" "${alloc_extra[@]}" \
          --export=ALL,BATCH=0,ATHENA_EXE="$snap",NRPIC_SCRIPTS="$SCRIPTS",MPI_LAUNCH="$launch" \
          "$SCRIPTS/mpi_run.sh" "$rundir" "$input" "$@")
  echo "submitted job $jid  (log: $rundir/athena.log once it runs)"
  exit 0
fi

log=$rundir/athena.$ts.log
ln -sfn "athena.$ts.log" "$rundir/athena.log"
if [[ $launch == mpirun ]]; then
  cmd=("$MPIRUN" --bind-to none -np "$NP" "${mpirun_extra[@]}")
  if [[ $GPUS_PER_RANK == 1 ]]; then
    bind=$REPO/tracks/core/analysis/mpi/gpu_bind.sh
    [[ -x $bind ]] || { echo "ERROR: not found or not executable: $bind" >&2; exit 1; }
    cmd+=("$bind")
  fi
else
  # Cray MPICH: device buffers in MPI calls only with the card-aware library switched on
  export MPICH_GPU_SUPPORT_ENABLED=$GPUS_PER_RANK
  cmd=(srun)
  if [[ -z ${SLURM_JOB_ID:-} ]]; then      # no job yet: the step opens the allocation
    cmd+=(-p "$partition" -t "$TIME" -J "$JOB_NAME" "${alloc_extra[@]}")
  fi
  cmd+=(-n "$NP" -c "$CPUS")
  if [[ $GPUS_PER_RANK == 1 ]]; then cmd+=("${gpu_request[@]}"); fi
  cmd+=("${srun_extra[@]}")
fi

set +e
"$SCRIPTS/_athena_job.sh" "$rundir" "$log" "${cmd[@]}" "$EXE" "${athargs[@]}"
rc=$?
set -e
echo "----- tail of $log"
tail -n 12 "$log"
exit $rc
