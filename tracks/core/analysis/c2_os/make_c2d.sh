#!/usr/bin/env bash
# Batch 60, core G2 item C2, fourth job on the Oppenheimer-Snyder collapse: the member h7
# again, after q0131 (run core-20261201-134102-a16646b) refused it at the third regrid with
# 1632 MeshBlocks against max_nmb_per_rank = 1000 (the first model, make_c2c.sh, said 624).
#   make_c2d.sh <outdir>
# Writes (1) the corrected block model (blocks_model2.py: AthenaK's 2:1 rule over 26
# neighbours, MeshBlockTree::Refine, and one level per regrid), (2) a processor reproduction
# of the regrids of h7 (core-v0.9 threaded processor build, 4 threads, max_nmb_per_rank 1800,
# nlim 36: past the third and the next two checks; block counts from the column nmb of
# os.nrpic.hst), (3) the card list c2_os4.list: h7 with max_nmb_per_rank = 1800 (about
# 58 GB at 32 to 33 MiB per allowed block of 16^3, JOURNAL-cosmo-amr.md and docs/TESTLOG.md),
# the same deck, particles and card build .work/build_gpu_v09 as n26, l7 and the q0131 lines.
set -euo pipefail
OUT=$1
ROOT=/data/haiyangw/nrpic/wt/core
DECK=$ROOT/problems/os/os_amr.athinput
OMPX=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v09/athena_cpu_omp
IC1=/data/haiyangw/nrpic/scratch/core/core-20261128-184444-353f6cf/ic
mkdir -p "$OUT"
python3 "$ROOT/tracks/core/analysis/c2_os/blocks_model2.py" "$OUT/blocks_model2.json"
COMMON="time/tlim=25.0 particles/deposit_adaptive=false output2/dt=1.0e6"
ic26="particles/particle_file=$IC1/os_nlat26.nrp problem/comp0_file=$IC1/os_nlat26.tab"
DECK7=$OUT/os_amr_h7.athinput
sed 's/^radius_0_reflevel = 4$/radius_0_reflevel = 4\nradius_1_rad      = 1.35\nradius_1_reflevel = 7/' "$DECK" > "$DECK7"
grep -n "radius_" "$DECK7"
H7="mesh_refinement/max_nmb_per_rank=1800"
LIST=$OUT/c2_os4.list
{
  echo "# C2 on the Oppenheimer-Snyder collapse, fourth job (batch 60): h7 with a block limit"
  echo "# for the 1632 MeshBlocks the 2:1 rule gives (blocks_model2.py, processor run P-h7)."
  echo "h7 $DECK7 $COMMON $ic26 $H7"
} > "$LIST"
# processor reproduction of the regrids (P-h7)
d=$OUT/proc_h7; mkdir -p "$d"
export OMP_NUM_THREADS=4 OMP_PROC_BIND=false
set +e
# shellcheck disable=SC2086
"$OMPX" -i "$DECK7" -d "$d" $COMMON $ic26 $H7 time/nlim=36 output3/dt=1.0e6 > "$d/athena.log" 2>&1
rc=$?
set -e
echo "P-h7 exit $rc $(grep -E 'cycle=' "$d/athena.log" | tail -1)"
python3 - "$d/os.nrpic.hst" "$OUT/proc_h7_nmb.json" <<'PY'
import json, re, sys
import numpy as np
f = sys.argv[1]
cols = [l for l in open(f) if l.startswith('#') and '[1]' in l][0]
names = dict((n, int(i) - 1) for i, n in re.findall(r'\[(\d+)\]=(\S+)', cols))
d = np.loadtxt(f, comments='#', ndmin=2)
t, cyc, nmb = d[:, 0], d[:, names['ncycle']], d[:, names['nmb']]
steps = [(float(t[0]), int(cyc[0]), int(nmb[0]))]
for i in range(1, len(nmb)):
    if nmb[i] != nmb[i - 1]:
        steps.append((float(t[i]), int(cyc[i]), int(nmb[i])))
print("nmb changes (time, cycle, nmb):", steps)
json.dump({"changes": steps, "last": [float(t[-1]), int(cyc[-1]), int(nmb[-1])]},
          open(sys.argv[2], "w"), indent=1)
PY
sha256sum "$DECK7" "$IC1/os_nlat26.nrp" "$IC1/os_nlat26.tab" "$OMPX"
exit 0
