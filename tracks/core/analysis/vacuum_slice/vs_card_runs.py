#!/usr/bin/env python3
"""Processor twins and yardsticks of the card check of core/vacuum-slice (card.list; test
T7 of JOURNAL-vacuum-slice.md).

    vs_card_runs.py OUT --exe ATHENA_CPU --off ATHENA_CPU_OFF [--list card.list] [--cores N]

For every case C_<name> of the list: P_<name> (the processor build), Pu_<name> and
Pd_<name> (the step changed by 1e-12 either way: time/cfl_number times 1 +- 1e-12) and
Poff_<name> (the processor build that differs by -ffp-contract=off alone).  Each runs in
OUT/<member>/ with the deck and arguments of the list; OUT/runs.json lists them.
"""
import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def cases(lst):
    out = []
    for line in open(lst):
        if line.startswith("#") or not line.strip():
            continue
        tok = line.split()
        out.append((tok[0], tok[1], tok[2:]))
    return out


def cfl_of(deck):
    for line in open(deck):
        m = re.match(r"\s*cfl_number\s*=\s*(\S+)", line)
        if m:
            return float(m.group(1))
    raise RuntimeError("no cfl_number in " + deck)


def run(member, exe, deck, args, out):
    d = os.path.join(out, member)
    os.makedirs(d, exist_ok=True)
    cmd = [exe, "-i", deck] + list(args)
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as log:
        rc = subprocess.call(cmd, cwd=d, stdout=log, stderr=subprocess.STDOUT,
                             env=dict(os.environ, OMP_NUM_THREADS="1"))
    return dict(member=member, cmd=cmd, exit=rc, wall=time.time() - t0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--exe", required=True)
    ap.add_argument("--off", required=True)
    ap.add_argument("--list", default=os.path.join(HERE, "card.list"))
    ap.add_argument("--cores", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jobs = []
    for name, deck, args in cases(a.list):
        base = name[2:] if name.startswith("C_") else name
        cfl = cfl_of(deck)
        jobs.append(("P_" + base, a.exe, deck, args))
        jobs.append(("Pu_" + base, a.exe, deck, args + ["time/cfl_number=%.17g" % (cfl*(1.0 + 1e-12))]))
        jobs.append(("Pd_" + base, a.exe, deck, args + ["time/cfl_number=%.17g" % (cfl*(1.0 - 1e-12))]))
        jobs.append(("Poff_" + base, a.off, deck, args))
    res = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
        for r in ex.map(lambda j: run(j[0], j[1], j[2], j[3], a.out), jobs):
            print(f"{r['member']}: exit {r['exit']}, {r['wall']:.0f} s", flush=True)
            res.append(r)
    with open(os.path.join(a.out, "runs.json"), "w") as fp:
        json.dump(dict(exe=a.exe, off=a.off, list=a.list, members=res), fp, indent=1)
    sys.exit(0 if all(r["exit"] == 0 for r in res) else 1)


if __name__ == "__main__":
    main()
