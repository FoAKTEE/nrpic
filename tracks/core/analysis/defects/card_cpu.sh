#!/bin/bash
# Processor twin of the card check of core/defects: every line of card.list with the processor
# executable, and for the rounding-sensitive clause K3 two more realisations with the step
# changed by 1e-12 either way (names <case>_p, <case>_m).
#   card_cpu.sh <outdir> <processor exe> <card.list>
set -u
O=$1; EXE=$2; LIST=$3
run() { local name=$1 deck=$2; shift 2; local d="$O/$name"; mkdir -p "$d"
  ( cd "$d" && OMP_NUM_THREADS=1 "$EXE" -i "$deck" "$@" > athena.log 2>&1; echo "$name rc=$?" >> "$O/rc.txt" ) & }
: > "$O/rc.txt"
while read -r name deck args; do
  case "$name" in ''|\#*) continue ;; esac
  # shellcheck disable=SC2086
  run "$name" "$deck" $args
  if [ "$name" = k3_wave ]; then
    run ${name}_p "$deck" $args time/cfl_number=0.25000000000025
    run ${name}_m "$deck" $args time/cfl_number=0.24999999999975
  elif [ "$name" = k3_mf ]; then
    run ${name}_p "$deck" $args time/cfl_number=0.05000000000005
    run ${name}_m "$deck" $args time/cfl_number=0.04999999999995
  fi
  [ "$(jobs -r | wc -l)" -ge 5 ] && wait -n
done < "$LIST"
wait
sort "$O/rc.txt"
