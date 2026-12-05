#!/usr/bin/env bash
# Run several short AthenaK runs one after another inside one Slurm job on one card.
#
#   scripts/gpu_batch.sh <listfile>
#
# Each non-empty line of <listfile> that does not start with '#':
#   <rundir> <athinput | file.rst> [extra athena args...]
# The runs go through scripts/gpu_run.sh, which runs directly when it is already inside
# a job that sees a GPU. A failed run does not stop the following ones; the status of
# each is appended to <listfile>.status.
#
# Environment: ATHENA_EXE, TIME (default 00:45:00), JOB_NAME (default batch), PARTITION
#   (default preempt), and, as in scripts/gpu_run.sh and scripts/submit_chain.sh:
#   CPUS (cores of the job, default 1), GPU_REQUEST (the card request, default
#   --gres=gpu:1; "none": no card option), SLURM_EXTRA (further sbatch options, split at
#   blanks: account, memory, ...; scripts/README.md, "Options of the batch system").
#   sbatch hands the caller's environment to the job, so a run that has to open a step of
#   its own (no card visible in the job) asks with the same CPUS, GPU_REQUEST and SLURM_EXTRA.
# With CPUS, GPU_REQUEST and SLURM_EXTRA unset the sbatch argument list is that of release
# core-v0.13 (which read none of the three here: -c 1 and --gres=gpu:1 were fixed).
# The marker of the shared card queue (NRPIC_QUEUE_DISPATCH, and every other variable
# NRPIC_QUEUE_*) is removed from this script's environment at the top, at submission and
# again inside the job, so that the job (sbatch exports the environment it is given) and
# the runs in it never carry it (decision 0037 item 4).
set -euo pipefail
for _v in $(compgen -e | grep -E '^NRPIC_QUEUE_' || true); do unset "$_v"; done; unset _v
# inside the job this file runs from the Slurm spool directory: the submission passes
# the location of the scripts along
SCRIPTS=${NRPIC_SCRIPTS:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
list=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
[[ -f $list ]] || { echo "ERROR: no such file: $list" >&2; exit 1; }
if [[ -z ${SLURM_JOB_ID:-} ]]; then
  EXE=${ATHENA_EXE:?set ATHENA_EXE}
  snap=$list.exe
  cp "$EXE" "$snap"
  # the card request and the further options: words split at blanks
  gpu_request=${GPU_REQUEST:---gres=gpu:1}
  if [[ $gpu_request == none ]]; then gpu_request=(); else
    # shellcheck disable=SC2206
    gpu_request=( $gpu_request )
  fi
  # shellcheck disable=SC2206
  slurm_extra=( ${SLURM_EXTRA:-} )
  jid=$(sbatch --parsable -p "${PARTITION:-preempt}" "${gpu_request[@]}" -c "${CPUS:-1}" \
          -t "${TIME:-00:45:00}" -J "${JOB_NAME:-batch}" -o "$list.slurm-%j.out" \
          "${slurm_extra[@]}" \
          --export=ALL,ATHENA_EXE="$snap",NRPIC_SCRIPTS="$SCRIPTS" "$0" "$list")
  echo "submitted job $jid for $(grep -cv '^\s*\(#\|$\)' "$list") runs"
  exit 0
fi
cd "$(dirname "$SCRIPTS")"
while read -r line; do
  [[ -z $line || $line == \#* ]] && continue
  # shellcheck disable=SC2086
  set -- $line
  if "$SCRIPTS/gpu_run.sh" "$@" > "$list.last.log" 2>&1; then rc=0; else rc=$?; fi
  echo "$(date +%H:%M:%S) rc=$rc $1" >> "$list.status"
done < "$list"
