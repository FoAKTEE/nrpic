#!/usr/bin/env bash
# Port test D5 on Delta: the Python twins of core's candidate tests (cand_tests.sh CT5a-c, which
# hard-codes anta paths) and the agreement of the C++ random numbers with the Python twin. Run from
# the repository root under nrpic-run:   bash tracks/orch/delta/port/d5.sh '$NRPIC_RUN_DIR'
# The table twin compiles hermite_forms.cpp with -march=znver3 (Delta's AMD EPYC 7763; anta's
# icelake-server flags would use AVX-512 that Zen 3 lacks). Exit status: number of failed steps.
set -uo pipefail
out=${1:?outdir}; repo=$(pwd); fails=0
step() { local name=$1; shift; echo "== $name: $*"; if "$@"; then echo "== $name: exit 0"; else echo "== $name: FAILED ($?)"; fails=$((fails + 1)); fi; }
step CT5a python3 tracks/core/analysis/kick_order2/t_unit.py "$out/ct5_sf_kick2"
step CT5b python3 -c "import sys; sys.path.insert(0, 'tracks/core/analysis/defects'); import t_twin as t; t.FLAGS = ['-O2', '-march=znver3']; sys.argv = ['t_twin', sys.argv[1]]; sys.exit(t.main())" "$out/ct5_table_twin"
step CT5c python3 tracks/core/analysis/noise_draws/draw_stats.py "$out/ct5_draw_stats"
mkdir -p "$out/rng" && cd "$out/rng" || exit 99
step RNG-keys python3 "$repo/tracks/core/analysis/rng/make_keys.py" keys.bin
step RNG-cpu "$repo/.work/build_cpu_v13/src/athena" -i "$repo/problems/tests/rng_test.athinput" -d cpu "problem/key_file=$PWD/keys.bin"
# rng_test writes its table to the working directory (deck: table_file = rng_table.bin), not to -d
step RNG-agree python3 "$repo/tracks/core/analysis/rng/run_agreement.py" --keys keys.bin rng_table.bin
echo "D5: $fails failed step(s)"; exit "$fails"
