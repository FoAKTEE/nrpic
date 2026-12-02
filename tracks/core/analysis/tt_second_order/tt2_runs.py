"""Processor runs of JOURNAL-tt-second-order.md, entry 2: sign pairs of the two stochastic
decks with the scalar sector alone, release executable core-v0.12.

    python3 tt2_runs.py <out directory> [--cores N] [--exe PATH] case ...

Cases: <deck><cells><sign>[2], deck SR (problems/scalar/sr_stochastic.athinput), US
(usr_stochastic.athinput, the inflection deck) or UT (usr_stochastic_tensor.athinput: the
tensor sources on, `noise_tensor_scale` flipped with the scalar scale), cells 32 or 64,
sign P or M
(noise_mode_scale = +1, -1), a trailing 2 for the amplitude control (scale +2, -2).  The
deck of a case is the release deck with the lean dump (`dump_vars`, which a fresh start
takes only from the deck) written into <scalar_field>; it is saved in the run directory.
Dumps every five steps of the 32-cell mesh (dump_dt = 0.2454), so that the 32- and
64-cell members dump at the same times.
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
EXE = "/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena"
DECKS = {"SR": ("sr_stochastic.athinput", "sr_stochastic_modes.txt"),
         "US": ("usr_stochastic.athinput", "usr_stochastic_modes.txt"),
         # both sectors: the tensor sources on, both scales flipped together
         "UT": ("usr_stochastic_tensor.athinput", "usr_stochastic_modes.txt",
                "usr_stochastic_tensor_modes.txt")}
TLIM = {("SR", 32): 6.0, ("US", 32): 10.4, ("SR", 64): 2.96, ("US", 64): 2.96,
        ("UT", 32): 6.0}
DUMP_VARS = "phi Pi chi K gxx gxy gxz gyy gyz gzz Axx Axy Axz Ayy Ayz Azz"


def parse(name):
    deck, cells, sign = name[:2], int(name[2:4]), name[4]
    scale = (1.0 if sign == "P" else -1.0)*(2.0 if name.endswith("2") else 1.0)
    return deck, cells, scale


def case_args(name):
    """The command-line overrides of a case."""
    deck, cells, scale = parse(name)
    extra = []
    if len(DECKS[deck]) == 3:
        extra = ["scalar_field/noise_tensor_mode_file="
                 + os.path.join(ROOT, "problems", "scalar", DECKS[deck][2]),
                 f"scalar_field/noise_tensor_scale={scale}"]
    return extra + [f"mesh/nx{d}={cells}" for d in (1, 2, 3)] \
        + [f"meshblock/nx{d}={cells}" for d in (1, 2, 3)] \
        + ["scalar_field/noise_mode_file=" + os.path.join(ROOT, "problems", "scalar",
                                                           DECKS[deck][1]),
           f"scalar_field/noise_mode_scale={scale}", "scalar_field/dump_dt=0.2454",
           "scalar_field/hist_dcycle=10", "scalar_field/con_dcycle=10",
           f"time/tlim={TLIM[(deck, cells)]}"]


def run(name, out, exe, extra=()):
    deck, cells, scale = parse(name)
    rundir = os.path.join(out, name)
    os.makedirs(rundir, exist_ok=True)
    src = os.path.join(ROOT, "problems", "scalar", DECKS[deck][0])
    text = open(src).read()
    key = "dump_noise       = false"
    if key not in text:
        raise RuntimeError("deck changed: " + src)
    text = text.replace(key, key + "\ndump_vars        = " + DUMP_VARS, 1)
    dpath = os.path.join(rundir, name + ".athinput")
    with open(dpath, "w") as fp:
        fp.write(text)
    args = case_args(name) + list(extra)
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        proc = subprocess.run([exe, "-i", dpath] + args + ["-d", rundir], cwd=rundir,
                              stdout=log, stderr=subprocess.STDOUT, env=env)
    return dict(name=name, exit=proc.returncode, wall_s=round(time.time() - t0, 1),
                deck=src, args=args, cells=cells, scale=scale)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--cores", type=int, default=2)
    ap.add_argument("--exe", default=EXE)
    ap.add_argument("--seed", type=int, default=None, help="job/rng_seed of every case "
                    "(absent: the seed of the deck)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
        extra = [] if a.seed is None else [f"job/rng_seed={a.seed}"]
        res = list(ex.map(lambda n: run(n, a.out, a.exe, extra), a.cases))
    with open(os.path.join(a.out, "runs.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for r in res:
        print(r["name"], "exit", r["exit"], "wall", r["wall_s"], "s")
    if any(r["exit"] != 0 for r in res):
        sys.exit(1)


if __name__ == "__main__":
    main()
