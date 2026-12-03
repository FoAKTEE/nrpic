"""Processor runs of the second round of the item kick-order2 (entries 14 to 16 of
tracks/core/JOURNAL-kick-order2.md): the cases the first round left untested, the runs that
separate truncation of the differences from the products at the Nyquist plane, and the
processor side of the card check with its two rounding realisations.

    python3 k2b_runs.py <out directory> [--cores N] case [case ...]

Every case is the tensor deck of k2_runs.py (Track E's inflection deck, 32^3, nmax2 = 64,
scalar kicks off unless said) with overrides; "k2" cases use the deck with
noise_kick_consistent = true, "plain" cases the deck without it. Executables: NEW = the
processor build of the merged branch (K2_EXE overrides), V12 = release core-v0.12.
A case "RSB" continues the restart file usr.00001.rst of RSA (t = 0.5; RSA must have run;
its directory given by --rsa, default <out>/RSA; the first try passed it in the
environment, which nrpic-run does not hand on: run core-20261202-091208-e4c60a3 failed).
"""
import argparse
import concurrent.futures
import glob
import hashlib
import json
import os
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
INP = os.path.join(HERE, "inputs")
NEW = os.environ.get("K2_EXE", os.path.join(REPO, ".work", "build_cpu_k2b", "src", "athena"))
V12 = "/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena"
DECK = {"plain": os.path.join(INP, "usr_tensor.athinput"),
        "k2": os.path.join(INP, "usr_tensor_k2.athinput")}

BASE = ["mesh/nx1=32", "mesh/nx2=32", "mesh/nx3=32", "meshblock/nx1=32", "meshblock/nx2=32",
        "meshblock/nx3=32", "scalar_field/noise_nmax2=64",
        "scalar_field/noise_mode_file=" + os.path.join(INP, "modes_usr_n64.txt"),
        "scalar_field/noise_tensor_mode_file=" + os.path.join(INP, "modes_tensor_usr_n64.txt"),
        "scalar_field/dump_dt=0.5", "scalar_field/dump_magnitudes=true",
        "scalar_field/noise_mode_scale=0.0", "time/tlim=6.6"]
M64 = ["mesh/nx1=64", "mesh/nx2=64", "mesh/nx3=64", "meshblock/nx1=64", "meshblock/nx2=64",
       "meshblock/nx3=64"]
N48 = ["scalar_field/noise_nmax2=48",
       "scalar_field/noise_mode_file=" + os.path.join(INP, "modes_usr_n48.txt"),
       "scalar_field/noise_tensor_mode_file=" + os.path.join(INP, "modes_tensor_usr_n48.txt")]
MB16 = ["meshblock/nx1=16", "meshblock/nx2=16", "meshblock/nx3=16"]
BOTH = ["scalar_field/noise_mode_scale=1.0"]
SCAL = ["scalar_field/noise_tensor=false", "scalar_field/dump_dt=0.02",
        "scalar_field/dump_noise=true", "scalar_field/dump_magnitudes=false", "time/tlim=1.26"]
PAIR = ["scalar_field/dump_dt=0.1", "time/tlim=1.26"]
UP, DN = "time/cfl_number=0.25000000000025", "time/cfl_number=0.24999999999975"

# name: (deck, executable, overrides)
CASES = {
    # (3) truncation against the products at the Nyquist plane; also (2) 64 cells
    "R64N": ("plain", NEW, M64 + ["time/tlim=3.1"]),
    "R64C": ("k2", NEW, M64 + ["time/tlim=3.1"]),
    "R32T": ("plain", NEW, N48 + ["time/tlim=3.6"]),
    "R32TC": ("k2", NEW, N48 + ["time/tlim=3.6"]),
    # (2) several MeshBlocks against one, both sectors, with and without the option
    "MB1": ("k2", NEW, BOTH + ["scalar_field/dump_dt=0.25", "time/tlim=1.03"]),
    "MB8": ("k2", NEW, BOTH + MB16 + ["scalar_field/dump_dt=0.25", "time/tlim=1.03"]),
    "MB1N": ("plain", NEW, BOTH + ["scalar_field/dump_dt=0.25", "time/tlim=1.03"]),
    "MB8N": ("plain", NEW, BOTH + MB16 + ["scalar_field/dump_dt=0.25", "time/tlim=1.03"]),
    # (2) restart with the option: RSA writes restart files at t = 0.5 and 1.0
    "RSA": ("k2", NEW, BOTH + ["scalar_field/dump_dt=0.25", "time/tlim=1.03",
                               "output1/dt=0.5"]),
    # (2) lattice mode functions of the tensor sector, with and without the option
    "CL": ("k2", NEW, ["scalar_field/noise_tensor_mode_eq=lattice", "time/tlim=2.1"]),
    "NL": ("plain", NEW, ["scalar_field/noise_tensor_mode_eq=lattice", "time/tlim=2.1"]),
    # (2) noise_level = 1, scalar pair with the option (judged as Q5 by k2_scalar.py)
    "S1P": ("k2", NEW, SCAL + ["scalar_field/noise_level=1", "scalar_field/noise_mode_scale=1.0"]),
    "S1M": ("k2", NEW, SCAL + ["scalar_field/noise_level=1",
                               "scalar_field/noise_mode_scale=-1.0"]),
    # (2) both sectors at once, a pair of signs, with and without the option; (4) the
    # processor side of the card check and its two rounding realisations
    "BP": ("k2", NEW, PAIR + ["scalar_field/noise_mode_scale=1.0"]),
    "BM": ("k2", NEW, PAIR + ["scalar_field/noise_mode_scale=-1.0",
                              "scalar_field/noise_tensor_scale=-1.0"]),
    "BNP": ("plain", NEW, PAIR + ["scalar_field/noise_mode_scale=1.0"]),
    "BNM": ("plain", NEW, PAIR + ["scalar_field/noise_mode_scale=-1.0",
                                  "scalar_field/noise_tensor_scale=-1.0"]),
    "BPu": ("k2", NEW, PAIR + ["scalar_field/noise_mode_scale=1.0", UP]),
    "BPd": ("k2", NEW, PAIR + ["scalar_field/noise_mode_scale=1.0", DN]),
    "BMu": ("k2", NEW, PAIR + ["scalar_field/noise_mode_scale=-1.0",
                               "scalar_field/noise_tensor_scale=-1.0", UP]),
    "BMd": ("k2", NEW, PAIR + ["scalar_field/noise_mode_scale=-1.0",
                               "scalar_field/noise_tensor_scale=-1.0", DN]),
    # neutrality on a scalar-field deck (the regression items hold none): BNP's deck and
    # overrides with the release executable core-v0.12
    "BNPv12": ("plain", V12, PAIR + ["scalar_field/noise_mode_scale=1.0"]),
    "C64": ("k2", NEW, M64 + ["time/tlim=1.55"]),
    "C64u": ("k2", NEW, M64 + ["time/tlim=1.55", UP]),
    "C64d": ("k2", NEW, M64 + ["time/tlim=1.55", DN]),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def args_of(name):
    deck, exe, over = CASES[name]
    keys = {a.split("=")[0] for a in over}
    base = [a for a in BASE if a.split("=")[0] not in keys]
    return deck, exe, base + over


RSA_DIR = ""


def run(name, out):
    rundir = os.path.join(out, name)
    os.makedirs(rundir, exist_ok=True)
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    if name == "RSB":
        # the restart file of RSA written at t = 0.5 (the first of output1)
        rsa = RSA_DIR or os.path.join(out, "RSA")
        rst = sorted(glob.glob(os.path.join(rsa, "*.00001.rst")))
        if not rst:
            rst = sorted(glob.glob(os.path.join(rsa, "rst", "*.00001.rst")))
        exe = os.path.abspath(NEW)
        cmd = [exe, "-r", rst[0], "-d", rundir]
        argl = cmd[1:]
    else:
        deck, exe, argl = args_of(name)
        exe = os.path.abspath(exe)
        cmd = [exe, "-i", DECK[deck]] + argl + ["-d", rundir]
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        proc = subprocess.run(cmd, cwd=rundir, stdout=log, stderr=subprocess.STDOUT, env=env)
    return dict(name=name, exit=proc.returncode, wall_s=round(time.time() - t0, 1),
                exe=exe, exe_sha256=sha256(exe), args=argl)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--cores", type=int, default=0)
    ap.add_argument("--rsa", default="", help="directory of RSA for the case RSB")
    a = ap.parse_args()
    global RSA_DIR
    RSA_DIR = a.rsa
    os.makedirs(a.out, exist_ok=True)
    nw = a.cores or len(a.cases)
    with concurrent.futures.ThreadPoolExecutor(max_workers=nw) as ex:
        res = list(ex.map(lambda n: run(n, a.out), a.cases))
    path = os.path.join(a.out, "runs.json")
    old = json.load(open(path)) if os.path.exists(path) else []
    with open(path, "w") as fp:
        json.dump(old + res, fp, indent=1)
    for r in res:
        print(r["name"], "exit", r["exit"], "wall", r["wall_s"], "s")
    if any(r["exit"] != 0 for r in res):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
