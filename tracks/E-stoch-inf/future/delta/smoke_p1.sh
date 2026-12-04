#!/bin/bash
# future/delta entry 1: parse and start of inputs/p1_base.athinput with noise_draws x noise_kick_consistent on the
# release processor build core-v0.13 at 32^3, 2 cycles; prints rc, the names of the t = 0 dump, the option's log lines
# and the bytes-equal relations between the t = 0 dumps.
set -u
EXE=/data/haiyangw/nrpic/.work/build_cpu_v13/src/athena
D=tracks/E-stoch-inf/future/delta/inputs
O="$NRPIC_RUN_DIR"
M="mesh/nx1=32 mesh/nx2=32 mesh/nx3=32 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 scalar_field/noise_nmax2=64 time/nlim=2 scalar_field/noise_kick_consistent_report=1"
for d in pair independent; do
  for k in k time pi; do
    n="${d:0:1}${k}p"
    mkdir -p "$O/$n"
    ( cd "$O/$n" && OMP_NUM_THREADS=1 $EXE -i "$OLDPWD/$D/p1_base.athinput" $M scalar_field/noise_draws=$d scalar_field/noise_kick_consistent=$k scalar_field/noise_mode_scale=1.0 > athena.log 2>&1 ); echo "$n rc=$?"
  done
done
n=ikm; mkdir -p "$O/$n"
( cd "$O/$n" && OMP_NUM_THREADS=1 $EXE -i "$OLDPWD/$D/p1_base.athinput" $M scalar_field/noise_draws=independent scalar_field/noise_kick_consistent=k scalar_field/noise_mode_scale=-1.0 > athena.log 2>&1 ); echo "$n rc=$?"
for n in pkp ptimep ppip ikp itimep ipip ikm; do echo "== $n"; grep -i -m3 "consistent\|draws" "$O/$n/athena.log"; tail -1 "$O/$n/athena.log"; done
python3 - <<'PY'
import os, sys, hashlib
sys.path.insert(0, 'tracks/E-stoch-inf/ladder/scripts'); import ladder_lib as L
o = os.environ['NRPIC_RUN_DIR']
def h(n):
    p = os.path.join(o, n, 'usr.sf.00000.dump')
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] if os.path.exists(p) else None
names = ['pkp', 'ptimep', 'ppip', 'ikp', 'itimep', 'ipip', 'ikm']
for n in names:
    p = os.path.join(o, n, 'usr.sf.00000.dump')
    if os.path.exists(p):
        print(n, h(n), L.read_header(p)['names'])
    else:
        print(n, 'NO DUMP')
print('pair k=time=pi at t=0:', h('pkp') == h('ptimep') == h('ppip'))
print('indep k=time=pi at t=0:', h('ikp') == h('itimep') == h('ipip'))
print('pair != indep at t=0:', h('pkp') != h('ikp'))
PY
