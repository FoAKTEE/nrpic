#!/usr/bin/env bash
# Keeps the 1-hour interactive lanes filled (user's instruction of 2026-12-04: use the available
# cards, interactive nodes included). Runs on a login node (squeue and sbatch only, every 20 s):
#
#   nohup setsid tracks/orch/delta/keeper.sh > scratch/orch/alloc/keeper.log 2>&1 &
#
# For each lane below: when no job of the lane's name is pending or running, `sbatch --test-only`
# and then sbatch tracks/orch/delta/lane_job.sbatch. Writes scratch/orch/alloc/current.env
# (LANE_<name>=<jobid> of the running job, empty if none) for agents and scripts.
# Stops at KEEP_UNTIL (default 2026-12-05T08:00) or when scratch/orch/alloc/STOP_KEEPER exists;
# jobs already submitted are left to run. Kill: touch the STOP file (never pkill).
REPO=/work/hdd/bfvt/hwang57/nrpic; A=$REPO/scratch/orch/alloc; cd "$REPO" || exit 1
KEEP_UNTIL=${KEEP_UNTIL:-2026-12-05T08:00}
CONF=$REPO/tracks/orch/delta/lanes.conf
declare -A L
read_lanes() {  # lanes.conf, re-read every loop (journal entry 31)
  local name opts; L=()
  while read -r name opts; do [[ -z $name || $name == \#* ]] && continue; L[$name]=$opts; done < "$CONF"
}
read_lanes
echo "$(date -Is) keeper pid $$ until $KEEP_UNTIL lanes: ${!L[*]} (from $CONF)"
while (( $(date +%s) < $(date -d "$KEEP_UNTIL" +%s) )) && [[ ! -e $A/STOP_KEEPER ]]; do
  read_lanes
  env=""
  for lane in "${!L[@]}"; do
    name=nrpic-lane-$lane
    st=$(squeue -h -u "$USER" -n "$name" -o "%i %T" 2>/dev/null)
    if [[ -z $st ]]; then
      t=$(sbatch --test-only ${L[$lane]} -J "$name" "$REPO/tracks/orch/delta/lane_job.sbatch" 2>&1 | tail -1)
      j=$(sbatch --parsable ${L[$lane]} -J "$name" "$REPO/tracks/orch/delta/lane_job.sbatch" 2>&1)
      echo "$(date -Is) $lane: test-only [$t] submitted [$j]" | tee -a "$A/node_jobs.txt"
    fi
    run=$(awk '$2=="RUNNING"{print $1}' <<< "$st" | head -1)
    env+="LANE_$lane=$run"$'\n'
  done
  printf '%s' "$env" > "$A/current.env.tmp" && mv "$A/current.env.tmp" "$A/current.env"
  sleep 20
done
echo "$(date -Is) keeper stops"
