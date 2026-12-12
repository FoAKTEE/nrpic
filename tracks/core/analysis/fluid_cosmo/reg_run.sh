#!/usr/bin/env bash
# Start one registered run of the C1 tests on the processor lane (Delta).
#
#   reg_run.sh <cores> <mem GB> <core list or -> '<purpose>' <command and arguments>
#
# Runs `harness/bin/nrpic-run submit --kind scouting --gate G0` from the main checkout inside one step
# of the lane's allocation. The lane gives every overlapping step of n cores the same first n cores,
# where the steps of all agents then share them (two of eight MPI ranks had 40 per cent of a core). With
# a core list (physical numbers, e.g. 80-83; the lane holds 0-7, 16-23, .., 112-119 of the node) the
# step is opened over the whole allocation without binding and the command is confined to the listed
# cores with taskset, <cores> of them. In the command, @LANE@ becomes the lane's job id (for
# run_case.sh --lane).
set -uo pipefail
ulimit -c 0
cores=${1:?}; mem=${2:?}; first=${3:?}; purpose=${4:?}; shift 4
source /work/hdd/bfvt/hwang57/nrpic/scratch/orch/alloc/current.env
[[ -n ${LANE_cpuint:-} ]] || { echo "no processor lane" >&2; exit 3; }
step=(-c "$cores"); pin=()
if [[ $first != - ]]; then step=(-c 64 --cpu-bind=none); pin=(taskset -c "$first"); fi
cmd=()
for a in "$@"; do a=${a//@LANE@/$LANE_cpuint}; cmd+=("$a"); done
cd /work/hdd/bfvt/hwang57/nrpic
exec srun --jobid="$LANE_cpuint" --overlap -N1 -n1 "${step[@]}" --mem="${mem}"g \
    "${pin[@]}" harness/bin/nrpic-run submit --kind scouting --gate G0 --cores "$cores" --purpose "$purpose" -- "${cmd[@]}" < /dev/null
