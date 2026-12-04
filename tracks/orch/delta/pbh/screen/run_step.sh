#!/usr/bin/env bash
# Run a script of this directory with the Python of pytorch-conda/2.8 (numpy 2.2.6, scipy, torch 2.8, numba 0.61):
#   run_step.sh <script.py> [args...]
# The harness's .venv has neither torch nor numba; nothing is installed into it. Core dumps off (a crashed
# Python on this file system writes 800 MB). NUMBA_NUM_THREADS / torch threads follow NRPIC_CORES or nproc.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PY=${SCREEN_PYTHON:-/sw/rh9.4/user/python/conda-env/pytorch-2.8-cu128/bin/python}
ulimit -c 0
export NUMBA_NUM_THREADS=${NUMBA_NUM_THREADS:-${NRPIC_CORES:-$(nproc)}}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-$NUMBA_NUM_THREADS} MKL_NUM_THREADS=${MKL_NUM_THREADS:-$NUMBA_NUM_THREADS}
export NUMBA_CACHE_DIR=${NUMBA_CACHE_DIR:-/tmp/numba-$USER} PYTHONWARNINGS=ignore MPLBACKEND=Agg
script=$1; shift
exec "$PY" "$here/$script" "$@"
