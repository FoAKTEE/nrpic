#!/bin/bash
# repro/seeds (JOURNAL entry 1): the USR deck of repro/scope at 64^3 with |n| <= 16, to t = 2.36,
# one seed per case, release core-v0.12 serial build, one core per case, PAR cases at a time
# (a pool: a new case starts when one ends).
#   MODE orig: the deck and command line of the ten seeds of repro/gaps (U3-U9, its
#              scripts/run_seeds.sh), byte for byte: full dumps and two restart files per case.
#   MODE lean: inputs/usr_lean.athinput (dump_vars = phi Pi K, no restart output), the same
#              command line without output1/dt (the block is gone).
# LIST: lines "<case> <seed>"; '#' starts a comment.
# Usage (inside nrpic-run): run_seeds.sh MODE LIST [PAR]
set -u
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
MODE=${1:?mode orig|lean}
LIST=${2:?list file}
PAR=${3:-6}
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
MODES=$WT/tracks/E-stoch-inf/usr/inputs/modes_usr_n256.txt
COMMON="mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 meshblock/nx3=64
 scalar_field/noise_nmax2=256 scalar_field/noise_mode_file=$MODES time/tlim=2.36
 scalar_field/dump_magnitudes=false scalar_field/dump_constraints=false"
case "$MODE" in
  orig) DECK=$WT/tracks/E-stoch-inf/repro/scope/inputs/usr_paper.athinput
        COMMON="$COMMON output1/dt=100.0" ;;
  lean) DECK=$WT/tracks/E-stoch-inf/repro/seeds/inputs/usr_lean.athinput ;;
  *) echo "mode orig|lean" >&2; exit 2 ;;
esac
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum "$EXE" "$DECK" "$MODES" "$LIST" > "$OUT/inputs.sha256"
echo "mode $MODE par $PAR" > "$OUT/mode.txt"
one() {  # case seed
  mkdir -p "$OUT/$1"
  ( cd "$OUT/$1" && "$EXE" -i "$DECK" $COMMON job/rng_seed=$2 > athena.out 2>&1
    echo "$1 seed $2 exit $? $(date -u +%FT%TZ)" >> "$OUT/exits.txt" )
}
export -f one
export OUT EXE DECK COMMON
grep -v '^\s*#' "$LIST" | awk 'NF >= 2 {print $1, $2}' | \
  xargs -P "$PAR" -n 2 bash -c 'one "$0" "$1"'
sort "$OUT/exits.txt"
du -sb "$OUT" | awk '{print "bytes", $1}' > "$OUT/disk.txt"
cat "$OUT/disk.txt"
