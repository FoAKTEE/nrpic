#!/usr/bin/env python3
"""Further runs of JOURNAL-noise-draws.md entry 4 (T6 restart, the second-order kick option,
several fields), release decks of problems/scalar at 32 cells, processors.

    nd_extra.py <out> --exe ATHENA [--cores N] CASE ...

CASE:
  R:<ens>          sr_stochastic (lean dump) with a restart output every 0.5: one run to
                   t = 1 (<out>/R_<ens>/straight) and one continued with -r from its
                   restart file of t = 0.5 (<out>/R_<ens>/cut)
  K2:<ens>:<v>     usr_stochastic_consistent to t = 1.26 with noise_kick_consistent = <v>
                   (true, false, time, ...)
  MF:<ens>         mf_double_quadratic to t = 1
<ens>: absent, pair, independent, equal.  Writes <out>/runs.json.
"""
import argparse
import concurrent.futures
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PROB = os.path.join(ROOT, "problems", "scalar")
LEAN = "phi Pi chi K gxx gxy gxz gyy gyz gzz Axx Axy Axz Ayy Ayz Azz"
KEY = "dump_noise       = false"


def deck_text(src, ens, lean=False, rst=None, repl=()):
    text = open(os.path.join(PROB, src)).read()
    if KEY not in text:
        raise RuntimeError("deck changed: " + src)
    add = "\ncon_signed       = true"
    if lean:
        add += "\ndump_vars        = " + LEAN
    if ens != "absent":
        add += "\nnoise_draws      = " + ens
    text = text.replace(KEY, KEY + add, 1)
    for a, b in repl:
        if a not in text:
            raise RuntimeError("deck changed: " + src + ": " + a)
        text = text.replace(a, b, 1)
    if rst is not None:
        text += f"\n<output1>\nfile_type  = rst\ndt         = {rst}\n"
    return text


def athena(exe, rundir, argv):
    env = dict(os.environ, OMP_NUM_THREADS="1")
    t0 = time.time()
    with open(os.path.join(rundir, "athena.log"), "a") as log:
        rc = subprocess.run([exe] + argv + ["-d", rundir], cwd=rundir, stdout=log,
                            stderr=subprocess.STDOUT, env=env).returncode
    return rc, round(time.time() - t0, 1)


def files_args(src):
    """absolute names of the mode files a deck names relatively"""
    out = []
    for line in open(os.path.join(PROB, src)):
        for k in ("noise_mode_file", "noise_tensor_mode_file"):
            if line.split("=")[0].strip() == k:
                out.append(f"scalar_field/{k}=" + os.path.join(PROB,
                                                               line.split("=")[1].split()[0]))
    return out


def one(case, out, exe):
    p = case.split(":")
    kind, ens = p[0], p[1]
    res = []
    if kind == "R":
        src = "sr_stochastic.athinput"
        common = files_args(src) + ["scalar_field/dump_dt=0.2454", "scalar_field/hist_dcycle=10",
                                    "scalar_field/con_dcycle=10"]
        # the uninterrupted run to t = 1 with restart files every 0.5, then a second run
        # in its own directory continued from the first run's restart file of t = 0.5 (a
        # run cut at tlim = 0.5 would shorten its last step and is not comparable)
        sdir = os.path.join(out, f"R_{ens}", "straight")
        os.makedirs(sdir, exist_ok=True)
        dpath = os.path.join(sdir, "deck.athinput")
        open(dpath, "w").write(deck_text(src, ens, lean=True, rst=0.5))
        rc, wall = athena(exe, sdir, ["-i", dpath] + common + ["time/tlim=1.0"])
        res.append(dict(case=case, kind=kind, ensemble=ens, sub="straight", dir=sdir,
                        exit=rc, wall_s=wall))
        cdir = os.path.join(out, f"R_{ens}", "cut")
        os.makedirs(cdir, exist_ok=True)
        rsts = sorted(glob.glob(os.path.join(sdir, "rst", "*.rst")))
        if rc == 0 and len(rsts) >= 2:
            rc, wall = athena(exe, cdir, ["-r", rsts[1], "time/tlim=1.0"])
        else:
            rc, wall = 99, 0.0
        res.append(dict(case=case, kind=kind, ensemble=ens, sub="cut", dir=cdir, exit=rc,
                        wall_s=wall, restart_file=rsts[1] if len(rsts) >= 2 else None))
    elif kind == "K2":
        v = p[2]
        src = "usr_stochastic_consistent.athinput"
        rundir = os.path.join(out, f"K2_{ens}_{v}")
        os.makedirs(rundir, exist_ok=True)
        dpath = os.path.join(rundir, "deck.athinput")
        open(dpath, "w").write(deck_text(src, ens, repl=[("noise_kick_consistent   = true",
                                                          "noise_kick_consistent   = " + v)]))
        rc, wall = athena(exe, rundir, ["-i", dpath] + files_args(src) + ["time/tlim=1.26"])
        res.append(dict(case=case, kind=kind, ensemble=ens, sub=v, dir=rundir, exit=rc,
                        wall_s=wall))
    elif kind == "MF":
        src = "mf_double_quadratic.athinput"
        rundir = os.path.join(out, f"MF_{ens}")
        os.makedirs(rundir, exist_ok=True)
        dpath = os.path.join(rundir, "deck.athinput")
        open(dpath, "w").write(deck_text(src, ens))
        rc, wall = athena(exe, rundir, ["-i", dpath] + files_args(src) + ["time/tlim=1.0"])
        res.append(dict(case=case, kind=kind, ensemble=ens, sub="", dir=rundir, exit=rc,
                        wall_s=wall))
    else:
        raise ValueError(case)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--exe", required=True)
    ap.add_argument("--cores", type=int, default=5)
    a = ap.parse_args()
    exe = os.path.abspath(a.exe)
    res = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
        for r in ex.map(lambda c: one(c, a.out, exe), a.cases):
            res += r
    with open(os.path.join(a.out, "runs.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for r in res:
        print(r["case"], r["sub"], "exit", r["exit"], "wall", r["wall_s"])
    sys.exit(1 if any(r["exit"] != 0 for r in res) else 0)


if __name__ == "__main__":
    main()
