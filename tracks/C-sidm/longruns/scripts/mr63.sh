#!/usr/bin/env bash
# Batch 63 (JOURNAL 2026-12-02, predictions OF60S3 and MR): processor readings of G3A-60-s3 (q0135, run
# C-20261202-062548-73b597c, 0.60 on mesh A, seed 3, collapsed: t_c 221.31 M, t_H 230.0 M).
#  (F) the horizon finder offline at cc.00034.rst (330.000 M = t_H + 100) on the grid of decision 0059
#      item 1 (ntheta 33, lmax 32) and with core's oversampled quadrature (ntheta 65, lmax 32), plus
#      case a (the deck's in-run finder as it ran): offline_grid.sh, threaded core-v0.10 processor build,
#      one thread per case.
#  (S) the offline ADM mass in shells from mesh dumps at 0 M and 330 M (adm_dump.sh, adm_shell.py).
#  (R) core's record of the mass on coordinate spheres (branch core/tracks-acf, serial processor build
#      scratch/core/exe/core_tracks-acf/athena_cpu, `<z4c> adm_mass_*`, decision 0073 item 3): one cycle
#      from each restart file at 0, 200, 220, 230, 240, 260, 330 M with spheres at r = 5, 10, 25, 50,
#      100, 200 (24 points in theta, the default 8-point stencil); the record is written at the end of
#      the one step (t + M/32). Two cases at a time.
# Six cores in all (3 + 1 + 2).
#   mr63.sh OUTDIR
set -euo pipefail
OUT=$1
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
RUN=/data/haiyangw/nrpic/scratch/C-sidm/C-20261202-062548-73b597c
ACF=/data/haiyangw/nrpic/scratch/core/exe/core_tracks-acf/athena_cpu
echo "mr63 start $(date -u); acf exe $(sha256sum "$ACF" | cut -c1-12)"
OMP_NUM_THREADS=1 OFF_PAR=3 bash "$H/offline_grid.sh" "$OUT/F330" "$RUN" cc.00034.rst 330 32 "32 32n65" > "$OUT/log_F330.txt" 2>&1 &
OMP_NUM_THREADS=1 bash "$H/adm_dump.sh" "$OUT/adm" "$RUN" 32 cc.00000.rst:0 cc.00034.rst:330 > "$OUT/log_adm.txt" 2>&1 &
rec() {  # rec RST TIME
  local rst=$1 t=$2 d="$OUT/rec/t$2" n
  n=$(( t * 32 + 1 ))
  mkdir -p "$d"
  ( cd "$d" && "$ACF" -r "$RUN/rst/$rst" -d "$d" time/nlim=$n time/tlim=$((t + 1)) output2/dt=1e9 \
      fastflow/find_every=100000000 z4c/adm_mass_nrad=6 z4c/adm_mass_radius_0=5 z4c/adm_mass_radius_1=10 \
      z4c/adm_mass_radius_2=25 z4c/adm_mass_radius_3=50 z4c/adm_mass_radius_4=100 z4c/adm_mass_radius_5=200 \
      z4c/adm_mass_ntheta=24 > athena.log 2>&1; echo "rec t$t rc=$?" )
}
(
  i=0
  for c in cc.00000.rst:0 cc.00020.rst:200 cc.00023.rst:220 cc.00024.rst:230 cc.00025.rst:240 cc.00027.rst:260 cc.00034.rst:330; do
    rec "${c%%:*}" "${c##*:}" &
    i=$((i + 1))
    if (( i % 2 == 0 )); then wait; fi
  done
  wait
) > "$OUT/log_rec.txt" 2>&1 &
wait
for f in "$OUT"/log_*.txt; do echo "=== $f"; cat "$f"; done
for d in "$OUT"/rec/t*; do echo "== $d"; grep -E "added on restart|adm_mass|Terminating" "$d/athena.log" | head -4 || true; tail -2 "$d"/*.adm_mass.txt 2>/dev/null | cut -c1-300 || echo "no record"; done
echo "mr63 end $(date -u)"
