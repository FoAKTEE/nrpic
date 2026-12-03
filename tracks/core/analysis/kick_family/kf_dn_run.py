#!/usr/bin/env python3
"""Run the entries of a list of kf_dn_list.py, one core each, at most --cores at a time,
each in OUT/<member>/<name>/ (after Track E's kick2/dn_pairs/scripts/run_list.sh).

    python3 kf_dn_run.py <list> <out> [--cores N] [--eoff DIR]

Executable: KF_EXE, default .work/build_cpu_kf/src/athena.  --eoff: the run directory of
Track E's members without the option (fp<i>, fm<i>); a link to each is put beside the
members of every option so that the reader finds the four members of a seed in one place.
OUT/status.txt: name, exit status, seconds.
"""
import argparse
import concurrent.futures
import hashlib
import os
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
EXE = os.environ.get("KF_EXE", os.path.join(REPO, ".work", "build_cpu_kf", "src", "athena"))


def run(entry, out):
    name, deck, rest = entry
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as log:
        rc = subprocess.run([EXE, "-i", os.path.join(REPO, deck)] + rest, cwd=d, stdout=log,
                            stderr=subprocess.STDOUT,
                            env=dict(os.environ, OMP_NUM_THREADS="1")).returncode
    return name, rc, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list")
    ap.add_argument("out")
    ap.add_argument("--cores", type=int, default=4)
    ap.add_argument("--eoff", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    entries = []
    for line in open(a.list):
        w = line.split()
        if not w or w[0].startswith("#"):
            continue
        entries.append((w[0], w[1], w[2:]))
    with open(os.path.join(a.out, "executable.sha256"), "w") as fp:
        fp.write(hashlib.sha256(open(EXE, "rb").read()).hexdigest() + "  " + EXE + "\n")
    bad = 0
    with open(os.path.join(a.out, "status.txt"), "a") as st:
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
            for name, rc, sec in ex.map(lambda e: run(e, a.out), entries):
                st.write("%s rc=%d seconds=%.1f\n" % (name, rc, sec))
                st.flush()
                print(name, "rc", rc, "seconds %.1f" % sec, flush=True)
                bad += rc != 0
    if a.eoff:
        for name, _, _ in entries:
            mem, nm = name.split("/")
            if mem == "absent":
                continue
            link = os.path.join(a.out, mem, "f" + nm[1:])
            if not os.path.lexists(link):
                os.symlink(os.path.join(a.eoff, "f" + nm[1:]), link)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
