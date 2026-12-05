#!/usr/bin/env bash
# Batch 60, Track C's question 4 (outbox 20261202T061631Z): the mean expansion of a round
# coordinate sphere moved between lmax 16 and 32 on C's cluster slice (mesh A, G3A-60 at
# 340 M) while its area did not. In C's runs ntheta = lmax + 1 always. Reading of
# z4c/fastflow.cpp: the integrals (area, mean expansion) are quadrature sums over the
# Gauss-Legendre grid of ntheta x 2 ntheta points (GaussLegendreGrid(pmbp, ntheta, 1.0));
# lmax only sets the spectral shape, which is a00 alone for a round sphere. So the start scan
# (round spheres) should depend on ntheta only. Three scan cases on C's restart file
# (read-only), the same executable and settings as C's scan run C-20261202-055316-dc12714:
#   q33l16  ntheta 33, lmax 16   (against C's g32 = ntheta 33, lmax 32: identical rows?)
#   q65l32  ntheta 65, lmax 32   (is ntheta 33 converged?)
#   q17l16  ntheta 17, lmax 16   (C's g16 again, as a control of the set-up)
#   fq_scan.sh OUTDIR
set -euo pipefail
OUT=$1
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp
RUN=/data/haiyangw/nrpic/scratch/C-sidm/C-20261128-155317-6cf328f
RST=cc.00040.rst
n=$(( 340 * 32 + 1 ))
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OMP_PROC_BIND=false
SCAN="fastflow/ah_found_a0_0=false fastflow/start_scan_0=48 fastflow/start_scan_rmin_0=1.1 fastflow/start_scan_rmax_0=1.8 fastflow/verbose=true fastflow/flow_iterations_0=2 fastflow/polish_iterations_0=0 fastflow/trapped_tol_0=0.05"
sha256sum "$EXE" "$RUN/rst/$RST" > "$OUT/inputs.sha256"
run_case() {
  local name=$1 nth=$2 lm=$3
  mkdir -p "$OUT/$name"
  ( cd "$OUT/$name" && "$EXE" -r "$RUN/rst/$RST" -d "$OUT/$name" time/nlim=$n time/tlim=341 \
      output2/dt=1e9 fastflow/find_every=1 $SCAN fastflow/ntheta=$nth fastflow/lmax=$lm \
      > athena.log 2>&1; echo "$name rc=$?" )
}
run_case q33l16 33 16 &
run_case q65l32 65 32 &
wait
run_case q17l16 17 16
for c in q33l16 q65l32 q17l16; do
  grep -c "^scan" "$OUT/$c/cc.horizon_verbose_0.txt" || true
done
