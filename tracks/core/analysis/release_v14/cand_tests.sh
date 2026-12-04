#!/usr/bin/env bash
# Release tests of core-v0.14 (batch 75; predictions R2 to R4 in tracks/core/JOURNAL.md, batch 75, step 3).
# The candidate is core/nrpic after the merge of core/sf-mpi (1dd5d86ce; athenak/src tree 69166a4d), built in
# this worktree's .work/ (build_cpu_v14rc serial, build_cpu_mpi_v14rc MPI); the reference is release core-v0.13.
#   cand_tests.sh OUT
# R2 scalar-field regression (180 files), restart test, MPI smoke test of the particle module, chain tests,
# Python twins (as tracks/core/analysis/release_v13/cand_tests.sh, now from the merged tree), and R4 the rank
# tests of coord/INTERFACES sf_mpi.md section 6 (t_mpi.py: 2, 4, 8 ranks against one rank with ordered sums).
set -u
O=$1
W=$(cd "$(dirname "$0")/../../../.." && pwd)
N=/data/haiyangw/nrpic
CAND=$W/.work/build_cpu_v14rc/src/athena
MPI=$W/.work/build_cpu_mpi_v14rc/src/athena
V13=$N/.work/build_cpu_v13/src/athena
BRANCH_MPI=$N/scratch/core/exe/core_sf-mpi/athena_cpu_mpi
export OMP_NUM_THREADS=1
mkdir -p "$O"
: > "$O/rc.txt"
sha256sum "$CAND" "$MPI" "$V13" "$BRANCH_MPI" > "$O/exe_sha256.txt"
cd "$W" || exit 1
python3 tracks/core/analysis/noise_tensor/t_regress.py "$O/r2_sf_regress" --base "$V13" --new "$CAND" --workers 2 > "$O/r2_sf_regress.txt" 2>&1
echo "r2_sf_regress rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/restart_finder/restart_test.py --exe "$CAND" --ref-exe "$V13" --out "$O/r3_restart" > "$O/r3_restart.txt" 2>&1
echo "r3_restart rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/release/mpi_smoke_v08.py --serial "$CAND" --mpi "$MPI" --particles $N/scratch/core/tmp/rf_card/particles.nrp --out "$O/r3_mpi_smoke" > "$O/r3_mpi_smoke.txt" 2>&1
echo "r3_mpi_smoke rc=$?" >> "$O/rc.txt"
python3 scripts/tests/test_keep_rst.py --out "$O/r3_keep_rst" --base 7a8da8c8a > "$O/r3_keep_rst.txt" 2>&1
echo "r3_keep_rst rc=$?" >> "$O/rc.txt"
python3 scripts/tests/test_submit_chain.py --out "$O/r3_chain" > "$O/r3_chain.txt" 2>&1
echo "r3_chain rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/kick_order2/t_unit.py "$O/r3_twin_kick2" > "$O/r3_twin_kick2.txt" 2>&1
echo "r3_twin_kick2 rc=$?" >> "$O/rc.txt"
mkdir -p "$O/r3_twin_table"
python3 tracks/core/analysis/defects/t_twin.py "$O/r3_twin_table" > "$O/r3_twin_table.txt" 2>&1
echo "r3_twin_table rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/noise_draws/draw_stats.py "$O/r3_twin_draws" > "$O/r3_twin_draws.txt" 2>&1
echo "r3_twin_draws rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/sf_mpi/t_mpi.py "$O/r4_ranks" --serial "$CAND" --mpi "$MPI" --groups bytes,restart,pair,draws,sectors,stops --cores 6 > "$O/r4_ranks.txt" 2>&1
echo "r4_ranks rc=$?" >> "$O/rc.txt"
# the merged MPI build writes the bytes of the branch's MPI build (same athenak/src tree): one case of the byte group
python3 tracks/core/analysis/sf_mpi/t_mpi.py "$O/r4_branch_mpi" --serial "$CAND" --mpi "$BRANCH_MPI" --groups bytes --cells 32 --cores 6 > "$O/r4_branch_mpi.txt" 2>&1
echo "r4_branch_mpi rc=$?" >> "$O/rc.txt"
python3 - "$O/r4_ranks" "$O/r4_branch_mpi" > "$O/r4_branch_vs_merged.txt" 2>&1 <<'EOF'
import os, sys, filecmp
a, b = sys.argv[1], sys.argv[2]
same = diff = 0
for d in sorted(os.listdir(b)):
    pa, pb = os.path.join(a, d), os.path.join(b, d)
    if not (os.path.isdir(pa) and os.path.isdir(pb)):
        continue
    for f in sorted(os.listdir(pb)):
        if f.endswith(".log") or f in ("DONE", "deck.athinput") or not os.path.isfile(os.path.join(pa, f)):
            continue
        if filecmp.cmp(os.path.join(pa, f), os.path.join(pb, f), shallow=False):
            same += 1
        else:
            diff += 1
            print("differs:", d, f)
print("merged MPI build against the branch's MPI build: %d files identical, %d differ" % (same, diff))
sys.exit(1 if diff or not same else 0)
EOF
echo "r4_branch_vs_merged rc=$?" >> "$O/rc.txt"
cat "$O/rc.txt"
