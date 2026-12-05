#!/usr/bin/env python3
"""Processor members of the vacuum-slice tests (JOURNAL-vacuum-slice.md): Track E's F6
deck of the large-NG model (inputs/sigw_largeNG_f6_n32.athinput, its table and mode file)
with changes named per member.

    vs_runs.py <out> --exe ATHENA [--mpi ATHENA_MPI] [--cores N] MEMBER ...

MEMBER = label:key=value,key=value,...   keys:
    n      cells per side (default 32)          mb     cells per MeshBlock (default n)
    band   noise_nmax2 (default 225)            window slice_window true|false (default true)
    scale  noise_mode_scale (default 1)         tlim   end time (default 3.2)
    ddt    dump_dt (default 100: one dump)      sigma  noise_sigma (default: the deck's)
    np     MPI ranks (default 1; > 1 uses --mpi and box_sums = ordered)
    set    further block/key=value of the deck, separated by ';' (the key must exist)
    add    lines added to <scalar_field>, separated by ';'
    padd   lines added to <problem>, separated by ';'
    vars   dump_vars (default: the deck's 16 plus H Mx My Mz)
    modes  mode file of inputs/ (default modes_largeNG_n225.txt; 64 cells: .._n961.txt)
    deck   another deck (path from the repository root) instead of the F6 deck: then only
           tlim, set, add and padd act, and `copy` names the files of the deck's
           directory it needs, separated by ';'
Each member runs in <out>/<label>/ with a copy of the deck (deck.athinput) and of its two
input files; <out>/runs.json lists members, commands, wall times and exit codes.
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, "inputs")
DECK = "sigw_largeNG_f6_n32.athinput"
MPIRUN = "/home/emost/codes/openmpi/bin/mpirun"
VARS = "phi Pi chi K gxx gxy gxz gyy gyz gzz Axx Axy Axz Ayy Ayz Azz H Mx My Mz"


def set_key(text, block, key, value):
    """Replace `key = ...` inside <block>; the key must exist."""
    m = re.search(r"<%s>(.*?)(?=\n<|\Z)" % re.escape(block), text, re.S)
    if m is None:
        raise RuntimeError("no block " + block)
    body = m.group(1)
    new, n = re.subn(r"(?m)^(%s\s*=\s*).*$" % re.escape(key),
                     lambda mm: mm.group(1) + value, body)
    if n != 1:
        raise RuntimeError(f"key {block}/{key} found {n} times")
    return text[:m.start(1)] + new + text[m.end(1):]


def add_lines(text, block, lines):
    m = re.search(r"<%s>\n" % re.escape(block), text)
    return text[:m.end()] + "".join(ln.strip() + "\n" for ln in lines) + text[m.end():]


def member(spec, out, exe, mpi):
    label, _, rest = spec.partition(":")
    kv = dict(x.split("=", 1) for x in rest.split(",") if x)
    if "deck" in kv:
        return other_deck(label, spec, kv, out, exe)
    n = int(kv.get("n", 32))
    mb = int(kv.get("mb", n))
    nproc = int(kv.get("np", 1))
    text = open(os.path.join(INP, DECK)).read()
    for d in (1, 2, 3):
        text = set_key(text, "mesh", f"nx{d}", str(n))
        text = set_key(text, "meshblock", f"nx{d}", str(mb))
    text = set_key(text, "scalar_field", "noise_nmax2", kv.get("band", "225"))
    text = set_key(text, "problem", "slice_window", kv.get("window", "true"))
    text = set_key(text, "scalar_field", "noise_mode_scale", kv.get("scale", "1.0"))
    text = set_key(text, "time", "tlim", kv.get("tlim", "3.2"))
    text = set_key(text, "scalar_field", "dump_dt", kv.get("ddt", "100.0"))
    text = set_key(text, "scalar_field", "dump_vars", kv.get("vars", VARS))
    text = set_key(text, "scalar_field", "table_file", "table_largeNG_h.txt")
    modes = kv.get("modes", "modes_largeNG_n225.txt")
    text = set_key(text, "scalar_field", "noise_mode_file", modes)
    if "sigma" in kv:
        text = set_key(text, "scalar_field", "noise_sigma", kv["sigma"])
    for s in [x for x in kv.get("set", "").split(";") if x]:
        bk, v = s.split("=", 1)
        b, k = bk.split("/")
        text = set_key(text, b, k, v)
    extra = [x for x in kv.get("add", "").split(";") if x]
    if nproc > 1:
        extra.append("box_sums = ordered")
    if extra:
        text = add_lines(text, "scalar_field", extra)
    pextra = [x for x in kv.get("padd", "").split(";") if x]
    if pextra:
        text = add_lines(text, "problem", pextra)
    rundir = os.path.join(out, label)
    os.makedirs(rundir, exist_ok=True)
    for f in ("table_largeNG_h.txt", modes):
        shutil.copy(os.path.join(INP, f), rundir)
    with open(os.path.join(rundir, "deck.athinput"), "w") as fp:
        fp.write(text)
    cmd = [exe, "-i", "deck.athinput"]
    if nproc > 1:
        cmd = [MPIRUN, "--bind-to", "none", "--oversubscribe", "-np", str(nproc), mpi,
               "-i", "deck.athinput"]
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        rc = subprocess.call(cmd, cwd=rundir, stdout=log, stderr=subprocess.STDOUT, env=env)
    return dict(label=label, spec=spec, cmd=cmd, rundir=rundir, exit=rc, cores=nproc,
                wall=time.time() - t0)


def other_deck(label, spec, kv, out, exe):
    root = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
    src = os.path.join(root, kv["deck"])
    text = open(src).read()
    if "tlim" in kv:
        text = set_key(text, "time", "tlim", kv["tlim"])
    for s in [x for x in kv.get("set", "").split(";") if x]:
        bk, v = s.split("=", 1)
        b, k = bk.split("/")
        text = set_key(text, b, k, v)
    extra = [x for x in kv.get("add", "").split(";") if x]
    if extra:
        text = add_lines(text, "scalar_field", extra)
    pextra = [x for x in kv.get("padd", "").split(";") if x]
    if pextra:
        text = add_lines(text, "problem", pextra)
    rundir = os.path.join(out, label)
    os.makedirs(rundir, exist_ok=True)
    for f in [x for x in kv.get("copy", "").split(";") if x]:
        shutil.copy(os.path.join(os.path.dirname(src), f), rundir)
    with open(os.path.join(rundir, "deck.athinput"), "w") as fp:
        fp.write(text)
    cmd = [exe, "-i", "deck.athinput"]
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        rc = subprocess.call(cmd, cwd=rundir, stdout=log, stderr=subprocess.STDOUT, env=env)
    return dict(label=label, spec=spec, cmd=cmd, rundir=rundir, exit=rc, cores=1,
                wall=time.time() - t0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--exe", required=True)
    ap.add_argument("--mpi", default="")
    ap.add_argument("--cores", type=int, default=4)
    ap.add_argument("members", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    # members on several ranks first and alone; the others share the cores
    multi = [m for m in a.members if "np=" in m and int(re.search(r"np=(\d+)", m).group(1)) > 1]
    single = [m for m in a.members if m not in multi]
    res = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.cores)) as ex:
        used = sum(int(re.search(r"np=(\d+)", m).group(1)) for m in multi)
        futs = [ex.submit(member, m, a.out, a.exe, a.mpi) for m in multi]
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.cores - used))
        futs += [pool.submit(member, m, a.out, a.exe, a.mpi) for m in single]
        for f in futs:
            r = f.result()
            print(f"{r['label']}: exit {r['exit']}, {r['wall']:.0f} s", flush=True)
            res.append(r)
    with open(os.path.join(a.out, "runs.json"), "w") as fp:
        json.dump(dict(exe=a.exe, mpi=a.mpi, members=res), fp, indent=1)
    sys.exit(0 if all(r["exit"] == 0 for r in res) else 1)


if __name__ == "__main__":
    main()
