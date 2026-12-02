#!/usr/bin/env bash
# Batch 46, core G2 item C2, third job on the Oppenheimer-Snyder collapse (deck
# problems/os/os_amr.athinput), after q0114 (run core-20261129-041101-63301bc) and q0122
# (run core-20261129-104950-05a1a89), read by core-20261201-123725-1e1c64f. Writes a card
# list c2_os3.list, a block-count model of the new mesh and a processor smoke test of every
# line (two cycles each, release core-v0.9 processor build, as for the first two jobs).
#   make_c2c.sh <outdir>
# Lines (all to t = 25 M, same card build .work/build_gpu_v09 as the first two jobs):
#   n41eta1  4N (36137 lattice particles), deck mesh, shift damping eta = 1: does the drift
#            of eta1 (-5.9e-4 per M at N on levels 8 and 9) fall with N, as the deck
#            gauge's drift does (-1.1e-4 at N, -5.3e-5 at 4N)?
#   h7       N, the deck plus a radius rule that keeps every block within r < 1.35 M on
#            level 7 (dx = M/26.4) from the first refinement on: the whole horizon (mean
#            coordinate radius 1.27 M with the deck gauge) on level-7 cells. In n26 and l9
#            the horizon sits across the face of the level-7 cube (|x_i| < 1.21 M) and
#            level 8 of l9 covers only |x_i| < 0.61 M, inside the horizon (block counts of
#            the history column nmb: 456 and 512, reproduced by the model below).
# max_nmb_per_rank 1000 for h7 (model: 624 blocks).
set -euo pipefail
OUT=$1
ROOT=/data/haiyangw/nrpic/wt/core
DECK=$ROOT/problems/os/os_amr.athinput
CPU=/data/haiyangw/nrpic/.work/build_cpu_v09/src/athena
IC1=/data/haiyangw/nrpic/scratch/core/core-20261128-184444-353f6cf/ic
export OMP_NUM_THREADS=1
mkdir -p "$OUT"
COMMON="time/tlim=25.0 particles/deposit_adaptive=false output2/dt=1.0e6"
ic26="particles/particle_file=$IC1/os_nlat26.nrp problem/comp0_file=$IC1/os_nlat26.tab"
ic41="particles/particle_file=$IC1/os_nlat41.nrp problem/comp0_file=$IC1/os_nlat41.tab"
# a fresh start refuses a parameter its input does not hold (core-v0.9), so the radius rule
# goes into a copy of the deck in the set-up's directory
DECK7=$OUT/os_amr_h7.athinput
sed 's/^radius_0_reflevel = 4$/radius_0_reflevel = 4\nradius_1_rad      = 1.35\nradius_1_reflevel = 7/' "$DECK" > "$DECK7"
grep -n "radius_" "$DECK7"
H7="mesh_refinement/max_nmb_per_rank=1000"
LIST=$OUT/c2_os3.list
{
  echo "# C2 on the Oppenheimer-Snyder collapse, third job (batch 46); run directories"
  echo "# are names under the card run's own directory (nrpic-run, launcher batch)."
  echo "n41eta1 $DECK $COMMON $ic41 z4c/shift_eta=1.0"
  echo "h7 $DECK7 $COMMON $ic26 $H7"
} > "$LIST"
# block-count model: 4^3 root blocks over [-155.04, 155.04]^3, a block is refined while its
# nearest point lies within a radius rule (deck: r < 6 to level 4; h7: r < 1.35 to level 7)
# or it holds the centre (the Loehner criterion takes the centre to the finest level)
python3 - "$OUT/blocks_model.txt" <<'EOF'
import itertools, math, sys
L0 = 155.03721050993067
def count(rules, centre_level):
    leaves = {}
    def nearest(x0, x1, y0, y1, z0, z1):
        def c(a, b):
            return 0.0 if a <= 0 <= b else min(abs(a), abs(b))
        return math.sqrt(c(x0, x1)**2 + c(y0, y1)**2 + c(z0, z1)**2)
    def rec(l, x0, y0, z0, w):
        d = nearest(x0, x0 + w, y0, y0 + w, z0, z0 + w)
        t = max([lev for rad, lev in rules if d < rad] + [centre_level if d == 0 else -1])
        if l < t:
            for i, j, k in itertools.product((0, 1), repeat=3):
                rec(l + 1, x0 + i*w/2, y0 + j*w/2, z0 + k*w/2, w/2)
        else:
            leaves[l] = leaves.get(l, 0) + 1
    w0 = 2*L0/4
    for i, j, k in itertools.product(range(4), repeat=3):
        rec(0, -L0 + i*w0, -L0 + j*w0, -L0 + k*w0, w0)
    return leaves
with open(sys.argv[1], "w") as f:
    for name, rules, cl in (("n26 end (centre to level 7)", [(6.0, 4)], 7),
                            ("l9 end (centre to level 8)", [(6.0, 4)], 8),
                            ("h7 (r<1.35 to level 7)", [(6.0, 4), (1.35, 7)], 7),
                            ("h8 (r<1.35 to level 8), next member", [(6.0, 4), (1.35, 8)], 8)):
        lv = count(rules, cl)
        line = f"{name}: {sum(lv.values())} blocks {dict(sorted(lv.items()))}"
        print(line)
        f.write(line + "\n")
EOF
# smoke test: every line two cycles on processors
grep -v '^#' "$LIST" | while read -r dir deck args; do
  name=$(basename "$dir")
  d=$OUT/smoke/$name; mkdir -p "$d"
  set +e
  # shellcheck disable=SC2086
  "$CPU" -i "$deck" -d "$d" $args time/nlim=2 > "$d/athena.log" 2>&1
  rc=$?
  set -e
  echo "smoke $name exit $rc $(grep -E 'cycle=' "$d/athena.log" | tail -1)"
  grep -h "Total number of MeshBlocks\|radius_1" "$d/athena.log" | head -2
done
sha256sum "$DECK7" "$IC1/os_nlat26.nrp" "$IC1/os_nlat26.tab" "$IC1/os_nlat41.nrp" "$IC1/os_nlat41.tab"
exit 0
