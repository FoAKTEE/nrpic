#!/usr/bin/env bash
# Mesh dumps of the ADM variables from restart files, then the offline mass in shells (batch 46;
# the route of core's outbox 20261129T091500Z: continue a restart one cycle with a dump output added
# on the command line, core-v0.9 and later; read with python/nrpic/athena_bin.py).
#   adm_dump.sh OUTDIR RUNDIR CYCLES_PER_M RST:TIME [RST:TIME ...]
# Each case continues RUNDIR/rst/RST for one cycle with output9 = bin, variable adm, double precision,
# every cycle, the finder off (num_horizons stays as the restart has it; find_every large), and no
# restart output; then longruns/scripts/adm_shell.py reads every dump of the first cycle written.
set -euo pipefail
OUT=$1; RUN=$2; CPM=$3; shift 3
EXE=${OFF_EXE:-/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3} OMP_PROC_BIND=false
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
WT=$(cd "$HERE/../../../.." && pwd)
echo "adm_dump: exe $EXE ($(sha256sum "$EXE" | cut -c1-12))"
args=()
for c in "$@"; do
  rst=${c%%:*}; t=${c##*:}
  n=$(( t * CPM + 1 ))
  d="$OUT/t$t"
  mkdir -p "$d"
  ( cd "$d" && "$EXE" -r "$RUN/rst/$rst" -d "$d" time/nlim=$n time/tlim=$((t + 1)) output2/dt=1e9 \
      fastflow/find_every=100000000 output9/file_type=bin output9/variable=adm output9/dcycle=1 \
      output9/double_precision=true > athena.log 2>&1; echo "t$t rc=$?" )
  f=$(find "$d" -name "*.bin" | sort | head -n 1)
  [[ -n $f ]] && args+=(--dump "t$t=$f")
done
"${PYTHON:-$WT/.venv/bin/python}" -I "$HERE/adm_shell.py" --out "$OUT" --selftest "${args[@]}" --radii 25 50 100 200
