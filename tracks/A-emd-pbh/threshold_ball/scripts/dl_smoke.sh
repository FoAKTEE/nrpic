#!/usr/bin/env bash
# Entry 23 of threshold_ball (domain leg DL of condition (a), decision 0056 item 3): processor smoke test of the deck
# nest64f_L32_fr (outer faces at 64, one more coarse level) before it is queued. Release core-v0.10 serial processor
# build, bracket member d0.42 with the overrides of the card entry, 3 cycles, one core.
# Checks: the deck parses, the mesh has 400 leaf MeshBlocks, the first steps are finite, dt equals mesh B's (same
# finest cell), and the t = 0 constraint along the x line equals that of RT2a-B (A-20261128-164121-9ce7b8a, faces at
# 32, card build) inside |x| < 32 up to round-off between builds.
#   dl_smoke.sh <outdir>
set -uo pipefail
OUT=$1
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
D=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261121-202812-cae4436/dc0p42
TAB=$D/expball_tophat_HRb0p7_dc0p42_R10p65_R20p95_rm4p25.tab
REF=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-164121-9ce7b8a
HERE=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1
mkdir -p "$OUT/DL"
"$EXE" -i "$HERE/../decks/nest64f_L32_fr.athinput" -d "$OUT/DL" problem/comp0_file=$TAB \
  particles/particle_file=$D/nestB/expball_tophat_HRb0p7_dc0p42_R10p65_R20p95_rm4p25_nestB_track.nrp \
  particles/traj_ntrack=1319 time/tlim=51.0 time/nlim=3 fastflow/hmean_tol_0=1e30 fastflow/diagnostics=true \
  fastflow/find_every=8 fastflow/start_time_0=21.75 > "$OUT/DL/athena.log" 2>&1
rc=$?
grep -i -E "MeshBlocks|cycle=|warn|error|not found|guard|Terminat|unused" "$OUT/DL/athena.log" | tail -n 12
python3 - "$OUT/DL/tab/ball.con.00000.tab" "$REF/tab/ball.con.00000.tab" <<'PY'
import sys, numpy as np
def load(p):
    hdr=[l for l in open(p) if l.startswith('#')][-1].lstrip('#').split()
    a=np.loadtxt(p, comments='#')
    return hdr, a
h1,a=load(sys.argv[1]); h2,b=load(sys.argv[2])
xa=a[:,h1.index('x1v')]; xb=b[:,h2.index('x1v')]
print('x range new', xa.min(), xa.max(), 'ref', xb.min(), xb.max())
for name in ('con_H','con_M','con_Mx'):
    fa=dict(zip(np.round(xa,9), a[:,h1.index(name)])); fb=dict(zip(np.round(xb,9), b[:,h2.index(name)]))
    common=sorted(set(fa)&set(fb))
    d=np.array([abs(fa[x]-fb[x]) for x in common]); r=np.array([abs(fb[x]) for x in common])
    out=[abs(fa[x]) for x in fa if abs(x)>32]
    print(name, 'common points', len(common), 'max|diff|', d.max(), 'max|ref|', r.max(), 'max|new| at |x|>32', max(out) if out else None)
PY
exit $rc
