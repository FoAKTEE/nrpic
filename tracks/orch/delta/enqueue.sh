#!/usr/bin/env bash
# Put a task into the card queue of the Delta workers (tracks/orch/delta/node_worker.sh):
#
#   enqueue.sh <name> <walltime_s> -- <command and arguments>
#
# Writes $QUEUE/pending/<name> (refuses a name that exists anywhere in the queue). The command runs
# from the production worktree with CARD and CUDA_VISIBLE_DEVICES set to one card. Name it with a
# priority prefix (10-... before 50-...). The command is stored quoted, exactly as given.
set -euo pipefail
REPO=${REPO:-/work/hdd/bfvt/hwang57/nrpic}
QUEUE=${QUEUE:-$REPO/scratch/orch/queue}
name=${1:?name}; wall=${2:?walltime_s}; shift 2; [[ ${1:-} == -- ]] && shift
[[ $# -gt 0 ]] || { echo "no command" >&2; exit 2; }
[[ $name =~ ^[A-Za-z0-9._-]+$ ]] || { echo "name must be [A-Za-z0-9._-]+" >&2; exit 2; }
mkdir -p "$QUEUE"/{pending,running,done,failed,logs}
if compgen -G "$QUEUE/*/$name" > /dev/null || compgen -G "$QUEUE/*/*__$name*" > /dev/null; then
  echo "a task named $name exists in the queue" >&2; exit 1; fi
tmp=$QUEUE/pending/.$name.tmp
{ echo "#!/usr/bin/env bash"; echo "# walltime_s: $wall"; echo "# cards: 1"
  echo "# enqueued $(date -Is) from $(hostname -s)"; echo "set -euo pipefail"
  printf '%q ' "$@"; echo; } > "$tmp"
mv "$tmp" "$QUEUE/pending/$name"
echo "enqueued $QUEUE/pending/$name"
