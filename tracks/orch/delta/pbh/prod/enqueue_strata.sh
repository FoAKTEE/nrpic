#!/usr/bin/env bash
# Enqueue the members of a screened strata list (tracks/orch/delta/pbh/screen/results/strata_*.list) as card
# tasks of the production worktree wt/prod (Delta journal entry 42). Groups of G members per task (one
# registered run per task, one member directory per seed inside it), highest stratum first:
#
#   enqueue_strata.sh <list> <tag> [G=8] [prio=35]
#
# The task runs from wt/prod with CUDA_VISIBLE_DEVICES=$CARD; each member uses m1/scripts/run_member.sh
# (release card build, card memory sampled, member.json). A failed member does not stop the group; the task
# exits 1 if any failed. The deck path of the list is mapped from the main checkout to wt/prod.
set -euo pipefail
list=${1:?list}; tag=${2:?tag}; G=${3:-8}; prio=${4:-35}
REPO=/work/hdd/bfvt/hwang57/nrpic; PROD=$REPO/wt/prod
RM=$PROD/tracks/orch/delta/pbh/m1/scripts/run_member.sh
mapfile -t lines < <(grep -v '^#' "$list" | awk 'NF' | sort -t_ -k1,1r -s)   # s08 before s00
n=${#lines[@]}; g=0
for ((i = 0; i < n; i += G)); do
  members=(); deck=""; strata=""
  for ((j = i; j < i + G && j < n; j++)); do
    read -r name dk seedarg <<< "${lines[j]}"
    deck=${dk/#$REPO\//$PROD/}; members+=("$name:${seedarg#job/rng_seed=}"); strata+=" ${name%%_*}"
  done
  st=$(tr ' ' '\n' <<< "$strata" | awk 'NF' | sort -u | paste -sd+)
  nm=$(printf '%s-pbhP1-%s-g%02d-%s' "$prio" "$tag" "$g" "$st")
  cmd="harness/bin/nrpic-run submit --kind scouting --gate G0 --cores 1 --purpose 'PBH pilot P1, screened strata members, $tag group $g ($st, ${#members[@]} members; Delta journal entry 42)' -- /usr/bin/env CUDA_VISIBLE_DEVICES=\$CARD bash -c 'ulimit -c 0; rc=0; for m in \"\$@\"; do bash $RM $deck \$0/\${m%%:*} job/rng_seed=\${m##*:} || rc=1; done; exit \$rc' '\$NRPIC_RUN_DIR' ${members[*]}"
  "$REPO/tracks/orch/delta/enqueue.sh" --gpu a100 --raw "$nm" $(( 150 * ${#members[@]} + 120 )) "$cmd"
  g=$((g + 1))
done
echo "$g tasks for $n members"
