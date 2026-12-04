#!/usr/bin/env bash
# One run of a deck with a release build, in OUT (its mode file given with an absolute path):
#   run_deck.sh OUT EXE DECK MODEFILE [athena args...]
# Used for the shell factor at the end time (the `.modes` record of the last dump). No srun or sbatch inside.
set -euo pipefail
out=$1; exe=$2; deck=$3; modes=$4; shift 4
mkdir -p "$out"; cd "$out"; ulimit -c 0
OMP_NUM_THREADS=1 "$exe" -i "$deck" "scalar_field/noise_mode_file=$modes" "$@" > athena.log 2>&1
rc=$?
tail -8 athena.log
last=$(ls usr.sf.*.modes | sort | tail -1)
echo "last record: $last"; head -3 "$last"; sha256sum "$last"
exit $rc
