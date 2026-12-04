#!/usr/bin/env bash
# Card workers of one Slurm job on Delta: one worker per visible card, each taking tasks from the
# shared file queue until the job's end. Started by tracks/orch/delta/node_job.sbatch (batch,
# preempt and interactive holder jobs alike), or by hand inside an allocation:
#
#   node_worker.sh                 (inside a job; cards from CUDA_VISIBLE_DEVICES or nvidia-smi)
#
# Queue (ignored by git):  $QUEUE/{pending,running,done,failed,logs}/ ,  QUEUE default
#   /work/hdd/bfvt/hwang57/nrpic/scratch/orch/queue
# A task is a bash file in pending/ (enqueued with tracks/orch/delta/enqueue.sh). Headers read:
#   # walltime_s: N     the task is taken only if the job has N + 300 s left (default 3300)
#   # cards: 1          only single-card tasks exist so far
#   # gpu: a100|h200|any the card kind the task needs (default any); the worker exports GPU_KIND
# Tasks are taken in the sorted order of their names (prefix a priority: 10-..., 50-...). The
# task runs with cwd = $PROD (the production worktree, default <repo>/wt/prod), environment
# CARD (the card index), CUDA_VISIBLE_DEVICES=$CARD, TASK (its name), SLURM job id in TASK_JOB.
# It is MOVED, never edited: pending -> running/<job>.<host>.<card>__<name> -> done/ or failed/.
# On SIGTERM (preemption, time limit) the running task gets TERM (athena writes a restart file
# and exits 143) and goes back to pending/ with ".rN" appended (N = requeue count, at most 3).
# Files STOP_ALL or STOP_<jobid> in $QUEUE make the workers finish their task and exit.
set -uo pipefail
REPO=${REPO:-/work/hdd/bfvt/hwang57/nrpic}
QUEUE=${QUEUE:-$REPO/scratch/orch/queue}
PROD=${PROD:-$REPO/wt/prod}
JOB=${SLURM_JOB_ID:-nojob}
HOST=$(hostname -s)
mkdir -p "$QUEUE"/{pending,running,done,failed,logs}

job_end() {  # epoch seconds of the job's end (squeue), or now + 1 h outside a job
  local e; e=$(squeue -h -j "$JOB" -o %e 2>/dev/null | head -1)
  if [[ -n $e && $e != N/A ]]; then date -d "$e" +%s; else echo $(( $(date +%s) + 3600 )); fi
}

worker() {  # <card>
  local card=$1 child= cur= end; end=$(job_end)
  local wlog=$QUEUE/logs/worker.$JOB.$HOST.$card.log
  requeue() {
    [[ -n $child ]] && kill -TERM -- "-$child" 2>/dev/null
    [[ -n $child ]] && wait "$child" 2>/dev/null
    if [[ -n $cur && -f $QUEUE/running/$cur ]]; then
      local base=${cur#*__} n=0
      [[ $base =~ \.r([0-9]+)$ ]] && n=${BASH_REMATCH[1]} && base=${base%.r*}
      if (( n < 3 )); then mv "$QUEUE/running/$cur" "$QUEUE/pending/$base.r$((n + 1))"
      else mv "$QUEUE/running/$cur" "$QUEUE/failed/$cur.requeued-too-often"; fi
    fi
    echo "$(date -Is) card $card: TERM, task ${cur:-none} requeued" >> "$wlog"; exit 143
  }
  trap requeue TERM INT
  echo "$(date -Is) card $card: worker of job $JOB on $(hostname -s), end $(date -d @"$end" -Is)" >> "$wlog"
  while :; do
    [[ -e $QUEUE/STOP_ALL || -e $QUEUE/STOP_$JOB ]] && { echo "$(date -Is) card $card: STOP" >> "$wlog"; return 0; }
    local left=$(( end - $(date +%s) )) f= w k
    for t in $(ls "$QUEUE/pending" 2>/dev/null | sort); do
      w=$(sed -n 's/^# walltime_s: *\([0-9]*\).*/\1/p' "$QUEUE/pending/$t" 2>/dev/null | head -1)
      (( ${w:-3300} + 300 < left )) || continue
      k=$(sed -n 's/^# gpu: *\([a-z0-9]*\).*/\1/p' "$QUEUE/pending/$t" 2>/dev/null | head -1)
      [[ -z $k || $k == any || $k == "$GPU_KIND" ]] || continue
      if mv "$QUEUE/pending/$t" "$QUEUE/running/$JOB.$HOST.$card"__"$t" 2>/dev/null; then f=$t; break; fi
    done
    if [[ -z $f ]]; then sleep 60; continue; fi
    cur=$JOB.$HOST.$card"__"$f
    echo "$(date -Is) card $card: start $f" >> "$wlog"
    ( cd "$PROD" && CARD=$card CUDA_VISIBLE_DEVICES=$card GPU_KIND=$GPU_KIND TASK=$f TASK_JOB=$JOB \
        exec setsid bash "$QUEUE/running/$cur" ) \
      > "$QUEUE/logs/$f.$JOB.$HOST.$card.log" 2>&1 &
    child=$!; wait "$child"; local rc=$?; child=
    if (( rc == 0 )); then mv "$QUEUE/running/$cur" "$QUEUE/done/$cur"
    else mv "$QUEUE/running/$cur" "$QUEUE/failed/$cur.rc$rc"; fi
    echo "$(date -Is) card $card: end $f rc=$rc" >> "$wlog"
    cur=
  done
}

if [[ -n ${CUDA_VISIBLE_DEVICES:-} ]]; then IFS=, read -ra cards <<< "$CUDA_VISIBLE_DEVICES"
else mapfile -t cards < <(nvidia-smi --query-gpu=index --format=csv,noheader 2>/dev/null); fi
(( ${#cards[@]} > 0 )) || { echo "node_worker: no card on $(hostname -s)"; exit 0; }
case $(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1) in
  *H200*) GPU_KIND=h200 ;; *A100*) GPU_KIND=a100 ;; *) GPU_KIND=other ;; esac
export GPU_KIND
pids=()
for c in "${cards[@]}"; do worker "$c" & pids+=($!); done
trap 'kill -TERM "${pids[@]}" 2>/dev/null; wait' TERM INT
wait
