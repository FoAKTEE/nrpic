#!/usr/bin/env python3
"""Processor twins of the card check: every case of card.list with the processor executable
(P_<case>) and with the step changed by 1e-12 either way (Pu_<case>, Pd_<case>).

    nd_card_runs.py <out> --exe ATHENA [--list card.list] [--cores N]
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
UP, DN = "time/cfl_number=0.25000000000025", "time/cfl_number=0.24999999999975"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--exe", required=True)
    ap.add_argument("--list", default=os.path.join(HERE, "card.list"))
    ap.add_argument("--cores", type=int, default=6)
    a = ap.parse_args()
    exe = os.path.abspath(a.exe)
    jobs = []
    for line in open(a.list):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        case = p[0][2:]
        for tag, extra in (("P", []), ("Pu", [UP]), ("Pd", [DN])):
            jobs.append((f"{tag}_{case}", p[1], p[2:] + extra))

    def one(job):
        name, deck, args = job
        rundir = os.path.join(a.out, name)
        os.makedirs(rundir, exist_ok=True)
        t0 = time.time()
        with open(os.path.join(rundir, "athena.log"), "w") as log:
            rc = subprocess.run([exe, "-i", deck] + args + ["-d", rundir], cwd=rundir,
                                stdout=log, stderr=subprocess.STDOUT,
                                env=dict(os.environ, OMP_NUM_THREADS="1")).returncode
        return dict(name=name, deck=deck, args=args, dir=rundir, exit=rc,
                    wall_s=round(time.time() - t0, 1))

    with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
        res = list(ex.map(one, jobs))
    json.dump(res, open(os.path.join(a.out, "runs.json"), "w"), indent=1)
    for r in res:
        print(r["name"], "exit", r["exit"], "wall", r["wall_s"])
    sys.exit(1 if any(r["exit"] for r in res) else 0)


if __name__ == "__main__":
    main()
