#!/bin/bash
# Run a list of processor members of F11 (future/f11), MAXJ at a time, each in OUT/<label>.
#   run_list.sh LIST OUT      LIST lines: label deck [overrides ...]   ('#' comments)
# Executable: release core-v0.12 processor build (CLAUDE.md); one core per member.
set -u
LIST=$1; OUT=$2; MAXJ=${MAXJ:-3}
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
F11=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/f11
export OMP_NUM_THREADS=1
pids=()
while read -r label deck rest; do
  [[ -z "${label:-}" || "$label" == \#* ]] && continue
  mkdir -p "$OUT/$label"
  ( cd "$OUT/$label" && /usr/bin/time -v "$EXE" -i "$F11/inputs/$deck" $rest > athena.log 2> time.log; echo "exit $?" > EXIT ) &
  pids+=($!)
  while (( $(jobs -rp | wc -l) >= MAXJ )); do sleep 5; done
done < "$LIST"
wait
for d in "$OUT"/*/; do echo "$(basename $d): $(cat $d/EXIT 2>/dev/null)"; done
