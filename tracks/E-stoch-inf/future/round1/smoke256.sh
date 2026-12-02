#!/bin/bash
# Parser and start-up check of usr256_s.athinput (dump_vars) on the release processor build core-v0.12 (32^3, 2 cycles,
# with a dump at t = 0 so that the lean dump is written and its variable names can be read back).
set -e
EXE=/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena
D=tracks/E-stoch-inf/future/round1/inputs
O="$NRPIC_RUN_DIR"
M="mesh/nx1=32 mesh/nx2=32 mesh/nx3=32 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 scalar_field/noise_nmax2=64 time/nlim=2"
for v in s h; do
  X=""; [ "$v" = h ] && X="scalar_field/noise_mode_scale=0.5"
  mkdir -p "$O/usr256$v"; ( cd "$O/usr256$v" && $EXE -i "$OLDPWD/$D/usr256_s.athinput" $M $X > athena.log 2>&1 ); echo "usr256$v rc=$?"
  tail -2 "$O/usr256$v/athena.log"; ls "$O/usr256$v"
done
python3 -c "
import sys; sys.path.insert(0, 'tracks/E-stoch-inf/ladder/scripts'); import ladder_lib as L, os
p = os.path.join(os.environ['NRPIC_RUN_DIR'], 'usr256s', 'usr.sf.00000.dump'); print(L.read_header(p)['names'])"
