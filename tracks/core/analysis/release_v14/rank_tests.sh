#!/usr/bin/env bash
# R4 of the release of core-v0.14 (batch 75): the rank tests of tracks/core/interfaces/sf_mpi.md section 6 with the
# merged builds, at 32 cells (eight MeshBlocks of 16^3): 2, 4, 8 ranks against one rank with box_sums = ordered
# (slow-roll and inflection decks, noise levels 0 and 1, slice and 50 steps), restart N -> M, sign pair, two draws,
# sectors, stops; then the byte group with the branch's MPI build and a file-by-file comparison merged vs branch.
# The 64-cell cases of the byte group (80 min on 6 cores in the branch's run core-20261203-231011-a506b19) are not
# repeated here: the merged tree's athenak/src is the branch's (69166a4d) and the merged MPI build is compared
# byte for byte with the branch's MPI build below.
#   rank_tests.sh OUT [CORES]
set -u
O=$1
C=${2:-4}
W=$(cd "$(dirname "$0")/../../../.." && pwd)
N=/data/haiyangw/nrpic
CAND=$W/.work/build_cpu_v14rc/src/athena
MPI=$W/.work/build_cpu_mpi_v14rc/src/athena
BRANCH_MPI=$N/scratch/core/exe/core_sf-mpi/athena_cpu_mpi
export OMP_NUM_THREADS=1
mkdir -p "$O"
: > "$O/rc.txt"
sha256sum "$CAND" "$MPI" "$BRANCH_MPI" > "$O/exe_sha256.txt"
cd "$W" || exit 1
python3 tracks/core/analysis/sf_mpi/t_mpi.py "$O/r4_ranks" --serial "$CAND" --mpi "$MPI" --groups bytes,restart,pair,draws,sectors,stops --cells 32 --cores "$C" > "$O/r4_ranks.txt" 2>&1
echo "r4_ranks rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/sf_mpi/t_mpi.py "$O/r4_branch_mpi" --serial "$CAND" --mpi "$BRANCH_MPI" --groups bytes --cells 32 --cores "$C" > "$O/r4_branch_mpi.txt" 2>&1
echo "r4_branch_mpi rc=$?" >> "$O/rc.txt"
python3 - "$O/r4_ranks" "$O/r4_branch_mpi" > "$O/r4_branch_vs_merged.txt" 2>&1 <<'PYEOF'
import os, sys, filecmp
a, b = sys.argv[1], sys.argv[2]
same = diff = 0
for d in sorted(os.listdir(b)):
    pa, pb = os.path.join(a, d), os.path.join(b, d)
    if not (os.path.isdir(pa) and os.path.isdir(pb)) or d.endswith("_s1l"):
        continue          # the serial runs are the same executable in both; compare the MPI runs
    for f in sorted(os.listdir(pb)):
        if f.endswith(".log") or f in ("DONE", "deck.athinput") or not os.path.isfile(os.path.join(pb, f)):
            continue
        if not os.path.isfile(os.path.join(pa, f)):
            diff += 1
            print("missing in merged:", d, f)
        elif filecmp.cmp(os.path.join(pa, f), os.path.join(pb, f), shallow=False):
            same += 1
        else:
            diff += 1
            print("differs:", d, f)
print("merged MPI build against the branch's MPI build: %d files identical, %d differ" % (same, diff))
sys.exit(1 if diff or not same else 0)
PYEOF
echo "r4_branch_vs_merged rc=$?" >> "$O/rc.txt"
cat "$O/rc.txt"
