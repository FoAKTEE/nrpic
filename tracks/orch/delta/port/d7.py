#!/usr/bin/env python3
"""Port test D7 on Delta: core's MPI smoke test (tracks/core/analysis/release/mpi_smoke_v08.py,
unchanged) with anta's mpirun replaced by tracks/orch/delta/port/mpirun_srun.sh and card-aware MPI
off, on particles made here exactly as anta's (make_lattice.py --n 16 --ppc 1 --L 4 --noise-x 0.05
--noise-u 0.05 --seed 7; sha256 3758db0f... on anta).

    python3 tracks/orch/delta/port/d7.py --jobid <processor lane> --out DIR
"""
import argparse
import hashlib
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--jobid", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--serial", default=os.path.join(REPO, ".work/build_cpu_v13/src/athena"))
ap.add_argument("--mpi", default=os.path.join(REPO, ".work/build_cpu_mpi_v13/src/athena"))
a = ap.parse_args()
out = os.path.abspath(a.out)
os.environ["D7_JOBID"] = a.jobid
os.environ["MPICH_GPU_SUPPORT_ENABLED"] = "0"
ic = os.path.join(out, "ic")
os.makedirs(ic, exist_ok=True)
subprocess.run([sys.executable, "make_lattice.py", "--n", "16", "--ppc", "1", "--L", "4", "--noise-x", "0.05",
                "--noise-u", "0.05", "--seed", "7", "--out", ic], cwd=os.path.join(REPO, "cosmo", "ic"), check=True)
p = os.path.join(ic, "particles.nrp")
print("particles sha256", hashlib.sha256(open(p, "rb").read()).hexdigest())
sys.path.insert(0, os.path.join(REPO, "tracks", "core", "analysis", "release"))
import mpi_smoke_v08 as m  # noqa: E402
m.MPIRUN = os.path.join(REPO, "tracks", "orch", "delta", "port", "mpirun_srun.sh")
sys.argv = ["mpi_smoke_v08", "--serial", a.serial, "--mpi", a.mpi, "--particles", p, "--out", out]
sys.exit(m.main())
