#!/bin/bash
# future/delta entry 4 (batch 78): smoke test of one changed P1 deck line after the band rule (decision 0090 item 2):
# member tKp000 of p1_192_two_a.list (192^3, two draws, consistent kick k, s = +1, seed 20262000) on the release
# processor build core-v0.13 for 2 cycles; prints rc, the option lines, the t = 0 dump's names and size.
set -u
cd "$(git rev-parse --show-toplevel)"
O="$NRPIC_RUN_DIR"
EXE=/data/haiyangw/nrpic/.work/build_cpu_v13/src/athena
python3 tracks/E-stoch-inf/future/delta/gen_lists.py "$O/lists" --root "$(pwd)" > "$O/gen_lists.out"
LINE=$(grep '^tKp000 ' "$O/lists/p1_192_two_a.list")
DECK=$(echo "$LINE" | awk '{print $2}')
ARGS=$(echo "$LINE" | cut -d' ' -f3-)
echo "line: $LINE" > "$O/member_line.txt"
mkdir -p "$O/tKp000"
( cd "$O/tKp000" && OMP_NUM_THREADS=1 /usr/bin/time -v $EXE -i "$OLDPWD/$DECK" $ARGS time/nlim=2 scalar_field/noise_kick_consistent_report=1 > athena.log 2> time.log ); echo "tKp000 rc=$?"
grep -i -m4 "consistent\|draws\|nx1\|192" "$O/tKp000/athena.log"
tail -4 "$O/tKp000/athena.log"
grep -E "Maximum resident|Elapsed" "$O/tKp000/time.log"
python3 -c "
import sys, os; sys.path.insert(0, 'tracks/E-stoch-inf/ladder/scripts'); import ladder_lib as L
p = os.path.join(os.environ['NRPIC_RUN_DIR'], 'tKp000', 'usr.sf.00000.dump')
h = L.read_header(p); print('names', h['names']); print('nx', h['nx'], 'size', os.path.getsize(p))"
