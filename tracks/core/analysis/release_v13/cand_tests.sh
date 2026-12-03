#!/usr/bin/env bash
# Candidate tests of core-v0.13 (release session of batch 72; predictions CT1 to CT5 in JOURNAL.md).
# The candidate is the tip of core/noise-draws (9dfa9eadd; athenak/src tree 08f070fa, the source of
# scratch/core/exe/core_noise-draws/), held for ruling; nothing here merges or publishes.
#   cand_tests.sh OUT
# Scripts of core/nrpic (this worktree) for CT1 to CT4; the Python twins of CT5 are the candidate's
# own (scratch clone scratch/core/tmp/trial_v013 at 9dfa9eadd, with its python/nrpic).
set -u
O=$1
W=$(cd "$(dirname "$0")/../../../.." && pwd)
N=/data/haiyangw/nrpic
T=$N/scratch/core/tmp/trial_v013
CAND=$N/scratch/core/exe/core_noise-draws/athena_cpu
MPI=$T/.work/build_cpu_mpi_v13rc/src/athena
OMP=$T/.work/build_cpu_omp_v13rc/src/athena
V12=$N/.work/build_cpu_v12/src/athena
export OMP_NUM_THREADS=1
mkdir -p "$O"
: > "$O/rc.txt"
sha256sum "$CAND" "$MPI" "$OMP" "$V12" > "$O/exe_sha256.txt"
cd "$W" || exit 1
python3 tracks/core/analysis/noise_tensor/t_regress.py "$O/ct1_sf_regress" --base "$V12" --new "$CAND" --workers 2 > "$O/ct1.txt" 2>&1
echo "ct1 rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/restart_finder/restart_test.py --exe "$CAND" --ref-exe "$V12" --out "$O/ct2_restart" > "$O/ct2.txt" 2>&1
echo "ct2 rc=$?" >> "$O/rc.txt"
python3 tracks/core/analysis/release/mpi_smoke_v08.py --serial "$CAND" --mpi "$MPI" --particles $N/scratch/core/tmp/rf_card/particles.nrp --out "$O/ct3_mpi" > "$O/ct3.txt" 2>&1
echo "ct3 rc=$?" >> "$O/rc.txt"
python3 scripts/tests/test_keep_rst.py --out "$O/ct4_keep_rst" --base 7a8da8c8a > "$O/ct4_keep_rst.txt" 2>&1
echo "ct4a rc=$?" >> "$O/rc.txt"
python3 scripts/tests/test_submit_chain.py --out "$O/ct4_chain" > "$O/ct4_chain.txt" 2>&1
echo "ct4b rc=$?" >> "$O/rc.txt"
python3 "$T/tracks/core/analysis/kick_order2/t_unit.py" "$O/ct5_sf_kick2" > "$O/ct5a.txt" 2>&1
echo "ct5a rc=$?" >> "$O/rc.txt"
mkdir -p "$O/ct5_table_twin"
python3 "$T/tracks/core/analysis/defects/t_twin.py" "$O/ct5_table_twin" > "$O/ct5b.txt" 2>&1
echo "ct5b rc=$?" >> "$O/rc.txt"
python3 "$T/tracks/core/analysis/noise_draws/draw_stats.py" "$O/ct5_draw_stats" > "$O/ct5c.txt" 2>&1
echo "ct5c rc=$?" >> "$O/rc.txt"
cat "$O/rc.txt"
