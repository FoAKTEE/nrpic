#!/bin/bash
# Run a list of processor members of future/sigw_prep, MAXJ at a time, each in OUT/<label>, one core each.
#   run_list.sh LIST OUT      LIST lines: label exe_key deck [overrides ...]   ('#' comments)
# exe_key: v12 = release core-v0.12 processor build (CLAUDE.md), defects = scratch/core/exe/core_defects/athena_cpu
# (the repaired table potential, decision 0075 item 5; a scouting build). Returns 0 whatever the members do: a
# member's status is its EXIT file.
set -u
LIST=$1; OUT=$2; MAXJ=${MAXJ:-4}
declare -A EXES=( [v12]=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
                  [defects]=/data/haiyangw/nrpic/scratch/core/exe/core_defects/athena_cpu )
PKG=/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/future/sigw_prep
export OMP_NUM_THREADS=1
while read -r label key deck rest; do
  [[ -z "${label:-}" || "$label" == \#* ]] && continue
  mkdir -p "$OUT/$label"
  sha256sum "${EXES[$key]}" > "$OUT/$label/EXE.sha256"
  ( cd "$OUT/$label" && /usr/bin/time -v "${EXES[$key]}" -i "$PKG/inputs/$deck" $rest > athena.log 2> time.log; echo "exit $?" > EXIT ) &
  while (( $(jobs -rp | wc -l) >= MAXJ )); do sleep 5; done
done < "$LIST"
wait
for d in "$OUT"/*/; do echo "$(basename $d): $(cat $d/EXIT 2>/dev/null)"; done
exit 0
