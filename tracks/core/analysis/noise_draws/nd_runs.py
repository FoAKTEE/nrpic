#!/usr/bin/env python3
"""Runs of the tests of JOURNAL-noise-draws.md entry 4: the 32-cell stochastic decks under
each draw ensemble, for a list of seeds (processors, one core per run).

    nd_runs.py <out> --exe ATHENA --seeds S1,S2,.. [--tlim T] [--cores N] [--cells N]
               [--mb N] [--args k=v,..] CASE ...

CASE = <DECK>:<ensemble>, DECK one of SR, US, UT (tt_second_order/tt2_runs.py: slow roll,
inflection, inflection with tensor sources), ensemble one of absent, pair, independent,
equal.  The deck of a case is the release deck with the lean dump, `con_signed = true`
(seven more columns of .sf.con.hst, no field changes) and, unless absent, the line
`noise_draws = <ensemble>` (a fresh start refuses a key the deck does not hold).  Each run
lands in <out>/<DECK>_<ensemble>/s<seed>/; <out>/runs.json lists them.
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tt_second_order"))
import tt2_runs                                                # noqa: E402


def run(deck, ens, seed, out, exe, tlim, cells, mb, more):
    name = f"{deck}{cells}P"
    rundir = os.path.join(out, f"{deck}_{ens}", f"s{seed}")
    os.makedirs(rundir, exist_ok=True)
    src = os.path.join(tt2_runs.ROOT, "problems", "scalar", tt2_runs.DECKS[deck][0])
    text = open(src).read()
    key = "dump_noise       = false"
    if key not in text:
        raise RuntimeError("deck changed: " + src)
    add = "\ndump_vars        = " + tt2_runs.DUMP_VARS + "\ncon_signed       = true"
    if ens != "absent":
        add += "\nnoise_draws      = " + ens
    text = text.replace(key, key + add, 1)
    dpath = os.path.join(rundir, name + ".athinput")
    with open(dpath, "w") as fp:
        fp.write(text)
    args = [a for a in tt2_runs.case_args(name) if not a.startswith("time/tlim")]
    args += [f"job/rng_seed={seed}", f"time/tlim={tlim}"]
    if mb:
        args += [f"meshblock/nx{d}={mb}" for d in (1, 2, 3)]
    args += list(more)
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        proc = subprocess.run([exe, "-i", dpath] + args + ["-d", rundir], cwd=rundir,
                              stdout=log, stderr=subprocess.STDOUT, env=env)
    return dict(name=name, deck_key=deck, ensemble=ens, seed=seed, dir=rundir,
                exit=proc.returncode, wall_s=round(time.time() - t0, 1), deck=src,
                args=args, cells=cells)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--exe", required=True)
    ap.add_argument("--seeds", required=True)
    ap.add_argument("--tlim", type=float, default=2.0)
    ap.add_argument("--cores", type=int, default=6)
    ap.add_argument("--cells", type=int, default=32)
    ap.add_argument("--mb", type=int, default=0)
    ap.add_argument("--args", default="")
    a = ap.parse_args()
    more = [x for x in a.args.split(",") if x]
    jobs = [(c.split(":")[0], c.split(":")[1], int(s)) for s in a.seeds.split(",")
            for c in a.cases]
    exe = os.path.abspath(a.exe)
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
        res = list(ex.map(lambda j: run(j[0], j[1], j[2], a.out, exe, a.tlim, a.cells, a.mb,
                                        more), jobs))
    with open(os.path.join(a.out, "runs.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for r in res:
        print(r["deck_key"], r["ensemble"], r["seed"], "exit", r["exit"], "wall", r["wall_s"])
    if any(r["exit"] != 0 for r in res):
        sys.exit(1)


if __name__ == "__main__":
    main()
