#!/bin/bash
# future/delta: write the Delta lists for this clone (anta paths), count them, check that every deck and the mode file
# exist, and start the P4 deck at 32^3 for 2 cycles on the release processor build (dump names).
set -u
cd "$(git rev-parse --show-toplevel)"
O="$NRPIC_RUN_DIR"
python3 tracks/E-stoch-inf/future/delta/gen_lists.py "$O/lists" --root "$(pwd)"
python3 - <<'PY'
import os, json
o = os.environ['NRPIC_RUN_DIR'] + '/lists'
bad = 0; n = 0
for f in sorted(os.listdir(o)):
    if not f.endswith('.list'):
        continue
    for line in open(os.path.join(o, f)):
        if line.startswith('#') or not line.strip():
            continue
        n += 1
        w = line.split()
        if not os.path.exists(w[1]): bad += 1
        mf = [x.split('=', 1)[1] for x in w if x.startswith('scalar_field/noise_mode_file=')][0]
        if not os.path.exists(mf): bad += 1
print('lines', n, 'missing paths', bad)
PY
EXE=/data/haiyangw/nrpic/.work/build_cpu_v13/src/athena
M="mesh/nx1=32 mesh/nx2=32 mesh/nx3=32 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 scalar_field/noise_nmax2=64 time/nlim=2"
mkdir -p "$O/p4smoke"; ( cd "$O/p4smoke" && OMP_NUM_THREADS=1 $EXE -i "$OLDPWD/tracks/E-stoch-inf/future/delta/inputs/p4_base.athinput" $M > athena.log 2>&1 ); echo "p4smoke rc=$?"
tail -3 "$O/p4smoke/athena.log"
python3 -c "
import sys, os; sys.path.insert(0, 'tracks/E-stoch-inf/ladder/scripts'); import ladder_lib as L
print('p4 names', L.read_header(os.path.join(os.environ['NRPIC_RUN_DIR'], 'p4smoke', 'usr.sf.00000.dump'))['names'])"
