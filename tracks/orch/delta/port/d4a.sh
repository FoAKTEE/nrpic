#!/usr/bin/env bash
# Port test D4(a) on Delta: python/tests (test_kerr, test_initial_data, test_figstyle_copy). The Kerr
# reference trajectories (problems/kerr/ref/*.npz, ignored by git, regenerable) are made first into
# the run directory and copied beside the tracked initial_conditions.json (make_reference.py's
# default --outdir would rewrite that tracked file). From the repository root under nrpic-run:
#   bash tracks/orch/delta/port/d4a.sh '$NRPIC_RUN_DIR' [workers]
set -euo pipefail
out=${1:?outdir}; w=${2:-16}
python3 problems/kerr/make_reference.py --workers "$w" --outdir "$out/ref"
ls -l "$out/ref"
cp -v "$out"/ref/*.npz problems/kerr/ref/
python3 -m pytest -q python/tests 2>&1 | tee "$out/pytest.txt"
