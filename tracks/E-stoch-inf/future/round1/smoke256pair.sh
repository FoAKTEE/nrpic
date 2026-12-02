#!/bin/bash
# Parser and start-up check of usr256_pair.athinput (dump_vars with Axx..Azz) on the release processor build
# core-v0.12 at 32^3, 2 cycles, both signs; prints the names of the t = 0 lean dump and the odd/even split of phi.
set -e
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
D=tracks/E-stoch-inf/future/round1/inputs
O="$NRPIC_RUN_DIR"
M="mesh/nx1=32 mesh/nx2=32 mesh/nx3=32 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 scalar_field/noise_nmax2=64 time/nlim=2"
for v in p m; do
  X="scalar_field/noise_mode_scale=1.0"; [ "$v" = m ] && X="scalar_field/noise_mode_scale=-1.0"
  mkdir -p "$O/usr256$v"; ( cd "$O/usr256$v" && OMP_NUM_THREADS=1 $EXE -i "$OLDPWD/$D/usr256_pair.athinput" $M $X > athena.log 2>&1 ); echo "usr256$v rc=$?"
  tail -2 "$O/usr256$v/athena.log"; ls "$O/usr256$v"
done
python3 -c "
import sys, os; sys.path.insert(0, 'tracks/E-stoch-inf/ladder/scripts'); import ladder_lib as L
o = os.environ['NRPIC_RUN_DIR']
hp = L.read_header(os.path.join(o, 'usr256p', 'usr.sf.00000.dump')); print('names', hp['names'])
"
