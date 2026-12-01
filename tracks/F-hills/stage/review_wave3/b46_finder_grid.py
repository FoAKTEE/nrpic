#!/usr/bin/env python3
"""Batch 46, decision 0057 item 3: every horizon mass of the passage repeated once offline on a
finer angular grid from a restart file (prediction G46 in tracks/F-hills/JOURNAL.md).

    b46_finder_grid.py --out DIR [--cases A2@110:G,A2@110:F,...] [--threads 6]

The runs searched with the grid that `puncture_setup` sets (`<fastflow> ntheta = 16, lmax = 8`,
athenak/src/pgen/nrpic/nrpic_puncture_setup.hpp l. 167-168), default flow, mass_tol 1e-5, no
polishing (core-v0.5 card build). Each case continues ONE restart file for one cycle on
processors with the threaded build of release core-v0.10, in DIR/<case>/:
  -r <rst> -d DIR/<case> -i add.athinput time/nlim=<cycle+1> fastflow/find_every=1
  fastflow/polish_iterations_<n>=100 (n = 0, 1, 2)  + the grid of the case
  G: ntheta 16, lmax 8 (the runs' grid);  F: ntheta 32, lmax 16 (the finer grid of finder_stop.md s. 2)
All three finders search at that cycle. The outputs the final step writes anyway (driver.cpp
Driver::Finalize) are turned into 2D slices (output2..6 slice_x3 = 0.001, output4 a bin of
z4c_alpha instead of a restart file), so no 3D field and no restart file is written.
Restart files: A2 (F-20261124-210400-902c650, m/16) and C2 (F-20261126-131751-89eaff8, m/12),
written by the card build of core-v0.5; F42 (batch 42) showed core-v0.9 reads them as core-v0.5
does, and core-v0.10 writes the bytes of core-v0.9 for runs without deposit_adaptive.
Writes DIR/b46_finder_grid.json (after every case) and DIR/fig_b46_finder_grid.{pdf,png}.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import b42_finder_branches as fb  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

S = "/data/haiyangw/nrpic/scratch/F-hills"
RUNS = {"A2": f"{S}/F-20261124-210400-902c650", "C2": f"{S}/F-20261126-131751-89eaff8"}
EXE = "/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp"
GRID = {"G": ["fastflow/ntheta=16", "fastflow/lmax=8"], "F": ["fastflow/ntheta=32", "fastflow/lmax=16"]}
# time/tlim: a restart file written at the deck's tlim (200 M) takes no step without it (batch 46:
# the first run, F-20261201-124133-a982379, searched nothing at 200 M for that reason)
COMMON = (["time/tlim=1.0e6", "fastflow/find_every=1"] + [f"fastflow/polish_iterations_{n}=100" for n in (0, 1, 2)]
          + ["output2/dt=1e9", "output3/dt=1e9", "output4/dt=1e9", "output5/dt=1e9", "output6/dt=1e9",
             "output4/file_type=bin", "output4/variable=z4c_alpha", "output4/slice_x3=0.001",
             "output5/slice_x3=0.001", "output6/slice_x3=0.001"])
F42_P9_110 = 1.004278127  # finder 2 at 110.0 M, polished, ntheta 16 lmax 8, core-v0.9 (JOURNAL batch 42)


def rst_table(run):
    rows = []
    for p in sorted(glob.glob(os.path.join(RUNS[run], "rst", "hills.*.rst"))):
        try:
            h = fb.header(p)
        except Exception as e:  # noqa: BLE001
            print(f"header of {p}: {e}", flush=True)
            continue
        h["file"] = p
        rows.append(h)
    return rows


def run_case(name, rst, out, threads):
    run_t, grid = name.split(":")
    d = os.path.join(out, name.replace("@", "_at").replace(":", "_"))
    os.makedirs(d, exist_ok=True)
    add = os.path.join(d, "add.athinput")
    with open(add, "w") as f:
        f.write("<fastflow>\ndiagnostics = true\n")
    cmd = [EXE, "-r", rst["file"], "-d", d, "-i", add, f"time/nlim={rst['ncycle'] + 1}"] + COMMON + GRID[grid]
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_PROC_BIND="false")
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as log:
        rc = subprocess.call(cmd, cwd=d, stdout=log, stderr=subprocess.STDOUT, env=env)
    res = {"case": name, "cmd": cmd, "rc": rc, "wall_s": time.time() - t0, "dir": d, "rst": rst, "finders": {}}
    for n in (0, 1, 2):
        st = glob.glob(os.path.join(d, f"*.horizon_status_{n}.txt"))
        su = glob.glob(os.path.join(d, f"*.horizon_summary_{n}.txt"))
        res["finders"][n] = {"status": fb.read_rows(st[0], 15).tolist() if st else None,
                             "summary": fb.read_rows(su[0], len(fb.SUM_COLS)).tolist() if su else None}
    try:
        with open(os.path.join(d, "athena.log")) as f:
            res["log_tail"] = f.read()[-2500:]
    except OSError:
        res["log_tail"] = ""
    du = sum(os.path.getsize(p) for p in glob.glob(os.path.join(d, "**"), recursive=True) if os.path.isfile(p))
    res["bytes_written"] = du
    return res


def last(c, n, which):
    f = c["finders"]
    rows = (f[n] if n in f else f[str(n)])[which]  # JSON turns the integer keys into strings
    return rows[-1] if rows else None


def compare(res):
    out = {}
    pairs = sorted({k.split(":")[0] for k in res["cases"]})
    for p in pairs:
        g, f = res["cases"].get(p + ":G"), res["cases"].get(p + ":F")
        if not (g and f):
            continue
        out[p] = {}
        for n in (0, 1, 2):
            if last(g, n, "status") is None or last(f, n, "status") is None:
                out[p][n] = None
                continue
            sg, sf = last(g, n, "status"), last(f, n, "status")
            ug, uf = last(g, n, "summary"), last(f, n, "summary")
            if sg is None or sf is None:
                out[p][n] = None
                continue
            mg, mf = sg[6], sf[6]
            out[p][n] = {"found_G": int(sg[2]), "found_F": int(sf[2]), "reason_G": int(sg[3]), "reason_F": int(sf[3]),
                         "area_mass_G": mg, "area_mass_F": mf, "F_minus_G": mf - mg, "rel": (mf - mg) / mg,
                         "hrms_G": ug[8] if ug else None, "hrms_F": uf[8] if uf else None,
                         "summary_mass_G": ug[2] if ug else None, "summary_mass_F": uf[2] if uf else None,
                         "rmean_G": sg[7], "rmean_F": sf[7], "rmin_G": sg[8], "rmin_F": sf[8],
                         "centre_G": sg[12:15], "t": sg[1]}
    return out


def figure(res, out):
    cmp_ = res["compare"]
    fs.use_style()
    fig, ax = plt.subplots(1, 1, figsize=(6.4, 3.4))
    labels, rel = [], []
    for p, d in cmp_.items():
        for n, v in d.items():
            if v is None:
                continue
            labels.append(f"{p} f{n}\nm={v['area_mass_G']:.4f}")
            rel.append(v["rel"])
    x = np.arange(len(rel))
    ax.bar(x, np.array(rel) * 1e4, color=[fs.PAL["blue"] if r >= 0 else fs.PAL["red"] for r in rel])
    ax.axhspan(1.0, 5.0, color="0.85", zorder=0, label="predicted band G46-1/2 (rel. 1e-4 to 5e-4)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=6)
    ax.set_ylabel(r"$(m_{32,16} - m_{16,8})/m_{16,8}$ [$10^{-4}$]")
    ax.axhline(0, color="k", lw=0.6)
    ax.legend(fontsize=6)
    ax.set_title("Area mass on the finer angular grid against the runs' grid (polished, core-v0.10 processors)",
                 fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_b46_finder_grid"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cases", default="A2@110:G,A2@110:F,A2@200:G,A2@200:F,C2@200:G,C2@200:F")
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--replot", action="store_true")
    ap.add_argument("--prior", default=None, help="b46_finder_grid.json of an earlier run whose cases are kept")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jpath = os.path.join(a.out, "b46_finder_grid.json")
    if a.replot:
        res = json.load(open(a.prior or jpath))  # --prior: read another run's results, write here
        res["cases"] = {k: v for k, v in res["cases"].items() if any(last(v, n, "status") for n in (0, 1, 2))}
        res["compare"] = compare(res)
        with open(jpath, "w") as f:
            json.dump(res, f, indent=1)
        figure(res, a.out)
        print(json.dumps(res["compare"], indent=1))
        return
    tables = {r: rst_table(r) for r in RUNS}
    res = {"exe": EXE, "cases": {}, "f42_p9_110": F42_P9_110}
    if a.prior:
        prior = json.load(open(a.prior))
        res["prior"] = a.prior
        res["cases"].update({k: v for k, v in prior["cases"].items() if any(last(v, n, "status") for n in (0, 1, 2))})
    for name in a.cases.split(","):
        run, tt = name.split(":")[0].split("@")
        rst = fb.nearest(tables[run], float(tt))
        print(f"{name}: {rst['file']} t = {rst['time']} cycle {rst['ncycle']}", flush=True)
        res["cases"][name] = run_case(name, rst, a.out, a.threads)
        c = res["cases"][name]
        print(f"  rc {c['rc']}, {c['wall_s']:.0f} s, {c['bytes_written'] / 1e6:.1f} MB written; "
              + "; ".join(f"f{n}: {last(c, n, 'status')[6] if last(c, n, 'status') else None}" for n in (0, 1, 2)),
              flush=True)
        res["compare"] = compare(res)
        with open(jpath, "w") as f:
            json.dump(res, f, indent=1)
    g110 = res["cases"].get("A2@110:G")
    if g110 and last(g110, 2, "status"):
        res["P10_minus_F42_P9_at_110"] = last(g110, 2, "summary")[2] - F42_P9_110  # F42 quoted the summary mass
    with open(jpath, "w") as f:
        json.dump(res, f, indent=1)
    figure(res, a.out)
    print(json.dumps(res["compare"], indent=1))
    print("P10 - P9(F42) at 110 M:", res.get("P10_minus_F42_P9_at_110"))
    sys.exit(0 if all(c["rc"] == 0 for c in res["cases"].values()) else 1)


if __name__ == "__main__":
    main()
