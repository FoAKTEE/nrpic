#!/usr/bin/env python3
"""Port test D9(c), second half, on Delta: core's test T3 (tracks/core/analysis/mpi/mpi_tests.py
--case t3_cluster, unchanged: Shapiro-Teukolsky cluster, 4000 particles, Z4c on eight MeshBlocks
meeting at the centre, 40 cycles) on 1, 2 and 4 CARDS with the card MPI build, anta's mpirun replaced
by tracks/orch/delta/port/mpirun_srun_gpu.sh (steps of the GPU job given by --jobid). anta ran T3 on
processors (core-20261119-154814-ca46836, JOURNAL-mpi.md entries 8 and 9).
    python3 tracks/orch/delta/port/d9c_cluster.py --jobid <GPU job> --out DIR
"""
import argparse
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--jobid", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--exe", default=os.path.join(REPO, ".work/build_gpu_mpi_v13/src/athena"))
ap.add_argument("--case", default="t3_cluster")
ap.add_argument("--node", default="", help="pin every run to this node of the job")
a = ap.parse_args()
os.environ["D9_JOBID"] = a.jobid
os.environ["D9_NODE"] = a.node
sys.path.insert(0, os.path.join(REPO, "tracks", "core", "analysis", "mpi"))
import mpi_tests as m  # noqa: E402
m.MPIRUN = os.path.join(REPO, "tracks", "orch", "delta", "port", "mpirun_srun_gpu.sh")
sys.argv = ["mpi_tests", "--case", a.case, "--ranks", "1", "2", "4", "--exe", a.exe,
            "--out", os.path.abspath(a.out), "--max-cores", "4"]
sys.exit(m.main())
