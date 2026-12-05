#!/usr/bin/env bash
# Start one registered run of the C2 tests on the processor lane (Delta).
#
#   reg.sh <mem GB> <cpu list> '<purpose>' <command and arguments>
#
# Runs `harness/bin/nrpic-run submit --kind scouting --gate G0` from the main checkout inside one
# step of the lane's allocation, bound to the cores of <cpu list> (comma list of core ids of the
# lane's node, e.g. 96,97,98,99; the lane gives an overlapping step of n cores the first n cores
# of the allocation, where the steps of all agents then share them, and refuses a mask outside
# them: so the step asks for all 64 and is bound by the mask).  In the command,
# @LANE@ becomes the lane's job id and @CPUS@ the cpu list (run_case.sh hands it to the MPI step).
set -uo pipefail
ulimit -c 0
mem=${1:?}; cpus=${2:?}; purpose=${3:?}; shift 3
source /work/hdd/bfvt/hwang57/nrpic/scratch/orch/alloc/current.env
[[ -n ${LANE_cpuint:-} ]] || { echo "no processor lane" >&2; exit 3; }
n=$(tr ',' '\n' <<< "$cpus" | wc -l)
mask=$(python3 -c "import sys; print(hex(sum(1 << int(c) for c in sys.argv[1].split(','))))" "$cpus")
cmd=()
for a in "$@"; do a=${a//@LANE@/$LANE_cpuint}; a=${a//@CPUS@/$cpus}; cmd+=("$a"); done
cd /work/hdd/bfvt/hwang57/nrpic
exec srun --jobid="$LANE_cpuint" --overlap -N1 -n1 -c 64 --mem="${mem}"g --cpu-bind=mask_cpu:"$mask" \
    harness/bin/nrpic-run submit --kind scouting --gate G0 --cores "$n" --purpose "$purpose" -- "${cmd[@]}" < /dev/null
