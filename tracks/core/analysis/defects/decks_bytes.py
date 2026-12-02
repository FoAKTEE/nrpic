#!/usr/bin/env python3
"""Byte comparison of two executables on the decks of problems/scalar/ (all of them hold a
closed-form potential): every deck for 8 cycles with --base and with --new, every output file
but the log compared.  flrw_dust_field is not run (it needs a particle file; as in
analysis/noise_tensor/t_regress.py).

  decks_bytes.py --base ATHENA --new ATHENA --out DIR [--cores N]
"""
import argparse
import concurrent.futures as cf
import filecmp
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PROB = os.path.join(REPO, "problems", "scalar")
FILE_KEYS = ("noise_mode_file", "noise_tensor_mode_file", "table_file")


def deck_args(deck):
    args, table = [], False
    for line in open(deck):
        if "=" not in line or line.lstrip().startswith("#"):
            continue
        key, val = [x.strip() for x in line.split("#")[0].split("=", 1)]
        if key.startswith("potential") and val == "table":
            table = True
        if key.split("_")[0] in ("noise", "table") and any(key.startswith(k) for k in FILE_KEYS) \
                and val not in ("none", "") and not os.path.isabs(val):
            args.append(f"scalar_field/{key}={PROB}/{val}")
    return args, table


def run(exe, rundir, deck, args):
    os.makedirs(rundir, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        p = subprocess.run([exe, "-i", deck] + args + ["time/nlim=8", "-d", rundir],
                           cwd=rundir, stdout=log, stderr=subprocess.STDOUT, env=env)
    return p.returncode


def files(top):
    out = []
    for root, _, names in os.walk(top):
        for nm in names:
            if nm != "athena.log":
                out.append(os.path.relpath(os.path.join(root, nm), top))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cores", type=int, default=2)
    a = ap.parse_args()
    decks = sorted(glob.glob(os.path.join(PROB, "*.athinput")))
    jobs, meta = [], {}
    for d in decks:
        name = os.path.basename(d)[:-len(".athinput")]
        if name == "flrw_dust_field":
            continue
        args, table = deck_args(d)
        meta[name] = dict(table=table)
        for tag, exe in (("base", a.base), ("new", a.new)):
            jobs.append((name, tag, exe, os.path.join(a.out, name, tag), d, args))
    with cf.ThreadPoolExecutor(a.cores) as ex:
        futs = {ex.submit(run, j[2], j[3], j[4], j[5]): j for j in jobs}
        for f in cf.as_completed(futs):
            j = futs[f]
            meta[j[0]]["rc_" + j[1]] = f.result()
    tot = dict(identical=0, differing=0, only_one=0)
    for name, m in meta.items():
        fa, fb = files(os.path.join(a.out, name, "base")), files(os.path.join(a.out, name, "new"))
        both = [f for f in fa if f in fb]
        same = [f for f in both if filecmp.cmp(os.path.join(a.out, name, "base", f),
                                               os.path.join(a.out, name, "new", f), False)]
        m["identical"] = len(same)
        m["differing"] = [f for f in both if f not in same]
        m["only_one"] = sorted(set(fa) ^ set(fb))
        tot["identical"] += len(same)
        tot["differing"] += len(m["differing"])
        tot["only_one"] += len(m["only_one"])
    ok = tot["differing"] == 0 and tot["only_one"] == 0 and tot["identical"] > 0 and all(
        m.get("rc_base") == 0 and m.get("rc_new") == 0 for m in meta.values())
    json.dump(dict(decks=meta, total=tot, verdict="PASS" if ok else "FAIL"),
              open(os.path.join(a.out, "decks_bytes.json"), "w"), indent=1)
    for name, m in sorted(meta.items()):
        print(name, m)
    print("TOTAL", tot, "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
