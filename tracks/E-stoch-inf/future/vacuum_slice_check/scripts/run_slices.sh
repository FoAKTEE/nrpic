#!/bin/bash
# Check 2 of future/vacuum_slice_check: one cycle of Track E's large-NG F6 deck (core's example copy
# f6_largeNG_n32.athinput) with core's published processor build of branch core/vacuum-slice, at 32
# and 64 cells, slice_constraints = none | solved, noise_draws = pair | independent. Cycle-0 dumps
# (phi Pi chi K gt_ij At_ij and the code's own H Mx My Mz) are read by check_solve.py.
#   run_slices.sh <outdir>      (four runs at a time; serial executable)
set -u
OUT=${1:?outdir}
EXD=/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice
EXE=$EXD/athena_cpu
EX=$EXD/examples
DECK=$EX/f6_largeNG_n32.athinput
mkdir -p "$OUT"
sha256sum "$EXE" "$DECK" "$EX/table_largeNG_h.txt" "$EX/modes_largeNG_n225.txt" "$EX/modes_largeNG_n961.txt" > "$OUT/inputs.sha256"
run() {   # N slice draws
  local N=$1 SC=$2 DR=$3
  local d="$OUT/N${N}_${SC}_${DR}"
  mkdir -p "$d"
  local extra=(scalar_field/table_file=$EX/table_largeNG_h.txt)
  if [ "$N" = 32 ]; then
    extra+=(scalar_field/noise_mode_file=$EX/modes_largeNG_n225.txt)
  else
    extra+=(mesh/nx1=64 mesh/nx2=64 mesh/nx3=64 meshblock/nx1=64 meshblock/nx2=64 meshblock/nx3=64
            scalar_field/noise_nmax2=961 scalar_field/noise_sigma=38.564783022224624
            scalar_field/noise_mode_file=$EX/modes_largeNG_n961.txt)
  fi
  ( cd "$d" && "$EXE" -i "$DECK" -d "$d" time/nlim=1 output1/dt=1e9 \
      problem/slice_constraints=$SC scalar_field/noise_draws=$DR "${extra[@]}" > athena.log 2>&1; echo $? > EXIT )
}
for N in 32 64; do
  for SC in none solved; do
    for DR in pair independent; do
      run $N $SC $DR &
    done
  done
  wait
done
grep -H . "$OUT"/*/EXIT
