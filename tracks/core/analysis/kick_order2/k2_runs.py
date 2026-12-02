"""Processor runs of entry 2 of JOURNAL-kick-order2.md: variants of the tensor-only member
U32TO of Track E's run E-20261201-211309-cf82fa8 (inflection deck, 32^3, noise_nmax2 = 64,
scalar kicks off), executed in parallel with the release executable.

    python3 k2_runs.py <out directory> [case ...]

Cases: K0M (noise_tensor_scale = -1), K1P and K1M (damp_kappa1 = 1, scale +1 and -1),
NK (noise_kick_tensor = false), N16 (noise_nmax2 = 16), K0P (the member itself, for a
byte comparison with Track E's dumps), SP and SM (scalar sector alone, noise_mode_scale =
+1 and -1, a dump with the kick fields at every cycle, to t = 1.26).
"""
import concurrent.futures
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = "/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v11/athena_cpu"
# executable of branch core/kick-order2 (the option noise_kick_consistent); the cases
# whose name starts with C, SK or N0 use it
EXE_NEW = os.environ.get("K2_EXE", os.path.join(HERE, "..", "..", "..", "..", ".work",
                                                "build_cpu_nt", "src", "athena"))
DECK = os.path.join(HERE, "inputs", "usr_tensor.athinput")
DECK_K2 = os.path.join(HERE, "inputs", "usr_tensor_k2.athinput")   # with the option
BASE = ["mesh/nx1=32", "mesh/nx2=32", "mesh/nx3=32", "meshblock/nx1=32", "meshblock/nx2=32",
        "meshblock/nx3=32", "scalar_field/noise_nmax2=64",
        "scalar_field/noise_mode_file=" + os.path.join(HERE, "inputs", "modes_usr_n64.txt"),
        "scalar_field/noise_tensor_mode_file="
        + os.path.join(HERE, "inputs", "modes_tensor_usr_n64.txt"),
        "scalar_field/dump_dt=0.5", "scalar_field/dump_magnitudes=true",
        "scalar_field/noise_mode_scale=0.0", "time/tlim=6.6"]
CASES = {
    "K0P": [],
    "K0M": ["scalar_field/noise_tensor_scale=-1.0"],
    "K1P": ["z4c/damp_kappa1=1.0"],
    "K1M": ["z4c/damp_kappa1=1.0", "scalar_field/noise_tensor_scale=-1.0"],
    "NK": ["scalar_field/noise_kick_tensor=false"],
    # scalar sector alone, a dump with the kick fields at every cycle (prediction P5');
    # dump_dt below the step: the deck has no dump_dcycle to override (first try,
    # run core-20261202-061837-d1bf596, stopped on that)
    "SP": ["scalar_field/noise_tensor=false", "scalar_field/noise_mode_scale=1.0",
           "scalar_field/dump_dt=0.02",
           "scalar_field/dump_noise=true", "scalar_field/dump_magnitudes=false",
           "time/tlim=1.26"],
    "SM": ["scalar_field/noise_tensor=false", "scalar_field/noise_mode_scale=-1.0",
           "scalar_field/dump_dt=0.02",
           "scalar_field/dump_noise=true", "scalar_field/dump_magnitudes=false",
           "time/tlim=1.26"],
    # new executable: N0P the member itself without the option (byte comparison with
    # Track E's dumps); CKP, CKM tensor only with the option; SKP, SKM the scalar pair
    # with the option
    "N0P": [],
    "CKP": [],
    "CKM": ["scalar_field/noise_tensor_scale=-1.0"],
    "SKP": ["scalar_field/noise_tensor=false", "scalar_field/noise_mode_scale=1.0",
            "scalar_field/dump_dt=0.02",
            "scalar_field/dump_noise=true", "scalar_field/dump_magnitudes=false",
            "time/tlim=1.26"],
    "SKM": ["scalar_field/noise_tensor=false", "scalar_field/noise_mode_scale=-1.0",
            "scalar_field/dump_dt=0.02",
            "scalar_field/dump_noise=true", "scalar_field/dump_magnitudes=false",
            "time/tlim=1.26"],
    # step test of what the option leaves: tensor only with the option, dumps every
    # 0.09, at the deck's Courant number and at half of it
    "CD1": ["scalar_field/dump_dt=0.09", "time/tlim=0.62"],
    "CD2": ["scalar_field/dump_dt=0.09", "time/tlim=0.62", "time/cfl_number=0.125"],
    # tensor only, modes |n| <= 4, with the option (the lattice part of what it leaves)
    "C16": ["scalar_field/noise_nmax2=16",
            "scalar_field/noise_mode_file=" + os.path.join(HERE, "inputs", "modes_usr_n16.txt"),
            "scalar_field/noise_tensor_mode_file="
            + os.path.join(HERE, "inputs", "modes_tensor_usr_n16.txt")],
    # one cycle with the report of the correction's sizes in the log (five stages)
    "CR1": ["scalar_field/noise_kick_consistent_report=5", "time/nlim=1",
            "scalar_field/dump_dt=0.02"],
    "N16": ["scalar_field/noise_nmax2=16",
            "scalar_field/noise_mode_file=" + os.path.join(HERE, "inputs", "modes_usr_n16.txt"),
            "scalar_field/noise_tensor_mode_file="
            + os.path.join(HERE, "inputs", "modes_tensor_usr_n16.txt")],
}


def run(name, out):
    rundir = os.path.join(out, name)
    os.makedirs(rundir, exist_ok=True)
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        # an override of the case replaces the one of the base list
        keys = {a.split("=")[0] for a in CASES[name]}
        base = [a for a in BASE if a.split("=")[0] not in keys]
        new = name.startswith(("C", "SK", "N0"))
        exe = os.path.abspath(EXE_NEW) if new else EXE
        deck = DECK_K2 if name.startswith(("C", "SK")) else DECK
        proc = subprocess.run([exe, "-i", deck] + base + CASES[name] + ["-d", rundir],
                              cwd=rundir, stdout=log, stderr=subprocess.STDOUT, env=env)
    return name, proc.returncode, round(time.time() - t0, 1)


def main():
    out = sys.argv[1]
    names = sys.argv[2:] or ["K0M", "K1P", "K1M", "NK", "N16"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(names)) as ex:
        res = list(ex.map(lambda n: run(n, out), names))
    with open(os.path.join(out, "runs.json"), "w") as fp:
        json.dump([dict(name=n, exit=rc, wall_s=w, args=BASE + CASES[n]) for n, rc, w in res],
                  fp, indent=1)
    for n, rc, w in res:
        print(n, "exit", rc, "wall", w, "s")
    if any(rc != 0 for _, rc, _ in res):
        sys.exit(1)


if __name__ == "__main__":
    main()
