#!/usr/bin/env bash
# Start one registered run of the C1 tests on the processor lane (Delta).
#
#   reg_run.sh <cores> <mem GB> <first core or -> '<purpose>' <command and arguments>
#
# Runs `harness/bin/nrpic-run submit --kind scouting --gate G0` from the main checkout inside one step
# of the lane's allocation. The lane binds every overlapping step to the same first cores, where the
# steps of all agents then share them; with a first core the step is bound to <cores> cores from
# there instead (the allocation has the cores 0 to 63 of the node). In the command, @LANE@ becomes
# the lane's job id and @CPUS@ the comma list of the step's cores (for run_case.sh --lane, --cpus).
set -uo pipefail
ulimit -c 0
cores=${1:?}; mem=${2:?}; first=${3:?}; purpose=${4:?}; shift 4
source /work/hdd/bfvt/hwang57/nrpic/scratch/orch/alloc/current.env
[[ -n ${LANE_cpuint:-} ]] || { echo "no processor lane" >&2; exit 3; }
bind=(); list=""
if [[ $first != - ]]; then
  mask=$(python3 -c "import sys; f=int(sys.argv[1]); n=int(sys.argv[2]); print(hex(((1 << n) - 1) << f))" "$first" "$cores")
  list=$(seq -s, "$first" $((first + cores - 1)))
  bind=(--cpu-bind=mask_cpu:"$mask")
fi
cmd=()
for a in "$@"; do a=${a//@LANE@/$LANE_cpuint}; a=${a//@CPUS@/$list}; cmd+=("$a"); done
cd /work/hdd/bfvt/hwang57/nrpic
exec srun --jobid="$LANE_cpuint" --overlap -N1 -n1 -c "$cores" --mem="${mem}"g "${bind[@]}" \
    harness/bin/nrpic-run submit --kind scouting --gate G0 --cores "$cores" --purpose "$purpose" -- "${cmd[@]}" < /dev/null
