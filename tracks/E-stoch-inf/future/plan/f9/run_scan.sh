#!/usr/bin/env bash
# F9 step-order scan (Track E package future/plan, JOURNAL entry 1).
# Runs every member of the scan with the release processor build core-v0.10 (serial
# executable), up to $PAR members at a time, one thread each, into $OUT/<member>/.
#   usage: run_scan.sh OUTDIR [PAR]
# Members: <group>_s<sharpness>_c<j>, cfl = 0.25/2^j (j = 0..3), nlim = 64*2^j, dumps at
# nlim/2 and nlim (t = pi/2, pi). Groups: sr (kicks on, s = 5, 20, 80, 320), off (sr deck,
# kicks off, s = 5), usr (inflection deck, kicks on, s = 5).
set -euo pipefail
OUT=${1:?outdir}
PAR=${2:-4}
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PKG=$(dirname "$HERE")
EXE=${ATHENA_EXE:-/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena}
[[ -x $EXE ]] || { echo "no executable $EXE" >&2; exit 1; }
mkdir -p "$OUT"
list=$OUT/members.txt
: > "$list"
for j in 0 1 2 3; do
  cfl=$(python3 -c "print(0.25/2**$j)")
  nl=$((64 * 2**j)); dc=$((nl / 2))
  for s in 5 20 80 320; do
    echo "sr_s${s}_c${j} $PKG/inputs/f9_sr32.athinput time/cfl_number=$cfl time/nlim=$nl scalar_field/dump_dcycle=$dc scalar_field/noise_sharpness=$s" >> "$list"
  done
  echo "off_s5_c${j} $PKG/inputs/f9_sr32.athinput time/cfl_number=$cfl time/nlim=$nl scalar_field/dump_dcycle=$dc scalar_field/noise_sharpness=5 scalar_field/noise_kick_pi=false scalar_field/noise_kick_k=false scalar_field/noise_kick_a=false" >> "$list"
  echo "usr_s5_c${j} $PKG/inputs/f9_usr32.athinput time/cfl_number=$cfl time/nlim=$nl scalar_field/dump_dcycle=$dc scalar_field/noise_sharpness=5" >> "$list"
done
run_one() {
  local name=$1 deck=$2; shift 2
  local d=$OUT/$name
  mkdir -p "$d"
  local t0; t0=$(date +%s.%N)
  OMP_NUM_THREADS=1 "$EXE" -i "$deck" -d "$d" "$@" > "$d/athena.log" 2>&1
  local rc=$?
  local t1; t1=$(date +%s.%N)
  echo "$name rc=$rc wall=$(python3 -c "print(round($t1-$t0,2))")" >> "$OUT/done.txt"
  return $rc
}
export -f run_one
export OUT EXE
: > "$OUT/done.txt"
# longest members first
sort -t_ -k3 -r "$list" | xargs -P "$PAR" -L 1 bash -c 'run_one "$@"' _
echo "scan finished: $(wc -l < "$OUT/done.txt") members"
grep -v "rc=0" "$OUT/done.txt" && exit 1 || exit 0
