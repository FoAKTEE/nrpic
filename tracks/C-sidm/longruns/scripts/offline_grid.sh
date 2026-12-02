#!/usr/bin/env bash
# Offline horizon search on ONE restart file of a G3 run, over the finder's angular grid
# (batch 46; JOURNAL 2026-12-01; ruling 0057 item 3: a horizon mass states the finder's angular
# grid and is repeated once offline on a finer grid). Generalises offline_finder.sh (batch 45) to
# any mesh and restart file. Each case continues the restart file for one cycle with the processor
# build and the finder searching that cycle; no restart file is written.
#
#   offline_grid.sh OUTDIR RUNDIR RSTFILE TIME CYCLES_PER_M [GRIDS]
#
# RSTFILE the name under RUNDIR/rst (e.g. cc.00031.rst), TIME its time in M (integer; read from the
# binary header), CYCLES_PER_M the cycles per M of the finest level (32 on mesh A, 64 on B, 16 on
# C). GRIDS a space-separated list of lmax values (default "4 8 12 16 20 24"), each run with
# ntheta = lmax + 1 as in batch 45. Cases: "a" the deck's finder as it ran (in-run grid, no scan),
# and "g<lmax>" with the start scan of batch 45 (24 round spheres, 0.1 to 4 M; the found flag of the
# restart file cleared so the scan runs) and trapped_tol_0 = 0.05 (reported, column 16; the area
# mass is that of the surface the flow ends on, whether it passes or not).
# Environment (batch 46, added after run C-20261201-123803-2294019): OFF_EXTRA, parameters added to
# every case (e.g. "fastflow/flow_iterations_0=2000", or the whole finder block for a restart file
# of a deck without one); OFF_NOA=1 skips case a.
set -euo pipefail
OUT=$1; RUN=$2; RST=$3; T=$4; CPM=$5; GRIDS=${6:-"4 8 12 16 20 24"}
EXE=${OFF_EXE:-/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3} OMP_PROC_BIND=false
# OFF_SCAN (batch 56): replaces the scan parameters of the g<lmax> cases (e.g. a finer scan).
SCAN=${OFF_SCAN:-"fastflow/ah_found_a0_0=false fastflow/start_scan_0=24 fastflow/start_scan_rmin_0=0.1 fastflow/start_scan_rmax_0=4.0 fastflow/verbose=true"}
CASES=()
[[ ${OFF_NOA:-0} == 1 ]] || CASES+=("a")
# shellcheck disable=SC2206
BASE=(${OFF_EXTRA:-})
for l in $GRIDS; do CASES+=("g$l"); done
n=$(( T * CPM + 1 ))
echo "offline_grid: extra ${OFF_EXTRA:-none}; exe $EXE ($(sha256sum "$EXE" | cut -c1-12)); $RUN/rst/$RST at t = $T, nlim $n"
run_case() {
  local name=$1 extra=()
  if [[ $name == g* ]]; then
    # batch 63 (core's outbox 20261202T101635Z: the quadrature is set by ntheta, not lmax): a token
    # "<lmax>n<ntheta>" in GRIDS (e.g. 32n65) sets ntheta apart from lmax; "<lmax>" keeps lmax + 1.
    local l=${name#g} nt
    if [[ $l == *n* ]]; then nt=${l#*n}; l=${l%%n*}; else nt=$(( l + 1 )); fi
    # shellcheck disable=SC2206
    extra=($SCAN fastflow/trapped_tol_0=0.05 fastflow/ntheta=$nt fastflow/lmax=$l)
  fi
  mkdir -p "$OUT/$name"
  ( cd "$OUT/$name" && "$EXE" -r "$RUN/rst/$RST" -d "$OUT/$name" time/nlim=$n time/tlim=$((T + 1)) \
      output2/dt=1e9 fastflow/find_every=1 "${BASE[@]}" "${extra[@]}" > athena.log 2>&1; echo "$name rc=$?" )
}
# two cases at a time, three threads each (six cores)
# OFF_PAR (batch 56): cases at a time (default 2)
i=0
for c in "${CASES[@]}"; do
  run_case "$c" &
  i=$((i + 1))
  if (( i % ${OFF_PAR:-2} == 0 )); then wait; fi
done
wait
for c in "${CASES[@]}"; do
  echo "== $c"; grep -E "added on restart|cycle=|Terminating" "$OUT/$c/athena.log" | head -6 || true
  tail -1 "$OUT/$c/cc.horizon_status_0.txt" 2>/dev/null | cut -c1-200 || echo "no status file"
done
