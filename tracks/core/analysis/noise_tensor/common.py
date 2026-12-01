"""Helpers of the test drivers of the tensor stochastic sources (branch
core/noise-tensor; tracks/core/JOURNAL-noise-tensor.md): paths, running the executable,
figure style."""
import concurrent.futures
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
PROB = os.path.join(REPO, "problems", "scalar")
EXE_NEW = os.path.join(REPO, ".work", "build_cpu_nt", "src", "athena")
EXE_V10 = "/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena"

import numpy as np                        # noqa: E402
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_inflation as inf     # noqa: E402
from nrpic import sf_tensor as st         # noqa: E402

SEED = 20261115
DECK = {"sr": os.path.join(PROB, "sr_stochastic_tensor.athinput"),
        "usr": os.path.join(PROB, "usr_stochastic_tensor.athinput")}


def run_case(exe, rundir, inp, args):
    """One execution of the code in rundir; returns the wall time in seconds."""
    os.makedirs(rundir, exist_ok=True)
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        flag = "-r" if inp.endswith(".rst") else "-i"
        proc = subprocess.run([exe, flag, inp] + list(args) + ["-d", rundir], cwd=rundir,
                              stdout=log, stderr=subprocess.STDOUT, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"{rundir}: exit status {proc.returncode}")
    return round(time.time() - t0, 2)


def run_many(cases, workers=5):
    """cases: list of (exe, rundir, input, args); runs them in parallel on `workers`
    cores and returns the wall times in the order of the list."""
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(run_case, *c) for c in cases]
        return [f.result() for f in futs]


def mesh_args(n, b=None):
    b = b or n
    return [f"mesh/nx1={n}", f"mesh/nx2={n}", f"mesh/nx3={n}",
            f"meshblock/nx1={b}", f"meshblock/nx2={b}", f"meshblock/nx3={b}"]


def file_args(case="sr"):
    """absolute paths of the two mode files of a deck (the decks name them relatively)"""
    return [f"scalar_field/noise_mode_file={PROB}/{case}_stochastic_modes.txt",
            f"scalar_field/noise_tensor_mode_file={PROB}/{case}_stochastic_tensor_modes.txt"]


def dump_json(obj, fname):
    def conv(o):
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, complex):
            return [o.real, o.imag]
        raise TypeError(type(o))
    with open(fname, "w") as fp:
        json.dump(obj, fp, indent=1, default=conv)


def style():
    """Figure style of the repository (python/nrpic/figstyle.py)."""
    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle
    figstyle.use_style()
    return figstyle


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()
