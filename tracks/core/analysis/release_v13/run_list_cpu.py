#!/usr/bin/env python3
"""Run the lines of card lists on a processor executable, with the labels the card ran
(decision 0083 item 3: the processor members of the card lists whose parts failed, run with
a second processor build of the candidate, contraction off).

    python3 run_list_cpu.py <out> --exe EXE --cores N LIST[:label,label,...] [LIST ...]

Each line of a list is "<label> <deck> [key=value ...]", as scripts/gpu_batch.sh reads it;
the run of a line goes to <out>/<label> with the command
    EXE -i <deck> <key=value ...> -d <out>/<label>
started in <out>/<label> with OMP_NUM_THREADS=1 (as k2b_runs.py, kf_runs.py and
nd_card_runs.py ran the processor twins). A label suffix after ':' restricts a list to
those labels. Longest runs first. Writes <out>/runs.json (label, list, deck and its sha256,
arguments, executable and its sha256, exit status, wall time) and prints one line per run.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import subprocess
import time


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def lines(spec):
    path, _, only = spec.partition(":")
    keep = set(only.split(",")) if only else None
    out = []
    for ln in open(path):
        if ln.startswith("#") or not ln.strip():
            continue
        p = ln.split()
        if keep is None or p[0] in keep:
            out.append(dict(label=p[0], deck=p[1], args=p[2:], list=os.path.abspath(path)))
    return out


def run(job, out, exe):
    d = os.path.join(out, job["label"])
    os.makedirs(d, exist_ok=False)
    cmd = [exe, "-i", job["deck"]] + job["args"] + ["-d", d]
    env = dict(os.environ, OMP_NUM_THREADS="1")
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as log:
        rc = subprocess.run(cmd, cwd=d, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    return dict(job, exit=rc, wall_s=round(time.time() - t0, 1), cmd=cmd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("lists", nargs="+")
    ap.add_argument("--exe", required=True)
    ap.add_argument("--cores", type=int, default=1)
    ap.add_argument("--first", default="", help="labels to start first (the long ones)")
    a = ap.parse_args()
    exe = os.path.abspath(a.exe)
    jobs = [j for s in a.lists for j in lines(s)]
    labels = [j["label"] for j in jobs]
    if len(set(labels)) != len(labels):
        raise SystemExit("duplicate labels: %s" % labels)
    first = a.first.split(",") if a.first else []
    jobs.sort(key=lambda j: (j["label"] not in first, labels.index(j["label"])))
    for j in jobs:
        j["deck_sha256"] = sha256(j["deck"])
    exe_sha = sha256(exe)
    print("exe %s sha256 %s; %d runs on %d cores" % (exe, exe_sha, len(jobs), a.cores), flush=True)
    res = []
    with concurrent.futures.ThreadPoolExecutor(a.cores) as ex:
        futs = [ex.submit(run, j, a.out, exe) for j in jobs]
        for f in concurrent.futures.as_completed(futs):
            r = f.result()
            r.update(exe=exe, exe_sha256=exe_sha)
            res.append(r)
            print("%s exit %d wall %.1f s" % (r["label"], r["exit"], r["wall_s"]), flush=True)
    res.sort(key=lambda r: labels.index(r["label"]))
    json.dump(res, open(os.path.join(a.out, "runs.json"), "w"), indent=1)
    bad = [r["label"] for r in res if r["exit"] != 0]
    print("failed:", bad if bad else "none")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
