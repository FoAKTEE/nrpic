#!/usr/bin/env python3
"""Batch 42, prediction F42 of tracks/F-hills/JOURNAL.md: the heavy black hole's two finder
branches of A2 (86.6-133 M) decided by searches on A2's own restart files, with core's
cross-build check first (core outbox 20261128T021500Z item 3: a core-v0.5 restart file read by a
later build is untested).

    b42_finder_branches.py --out DIR [--cases X9,X5,P9@110,T9@110,P9@90,...] [--threads 6]

Every case continues ONE restart file of A2 (F-20261124-210400-902c650, written by the card build
of core-v0.5) for one cycle on processors, in its own directory DIR/<case>/:
  -r <rst> -d DIR/<case> [-i add.athinput] time/nlim=<cycle+1> fastflow/find_every=1
  fastflow/stop_time_0=0 fastflow/stop_time_1=0 output2/dt=1e9 output3/dt=1e9 output4/dt=1e9
  (+ the case's finder settings)
so only finder 2 (the heavy hole, puncture_setup's settings: mass_tol_2 1e-5, flow_iterations_2
400, lmax 8) searches, at that cycle, and no 3D or restart output is written.
  X5  core-v0.5 threaded build, settings unchanged (diagnostics through -i, the tested route)
  X9  core-v0.9 threaded build, settings unchanged
  P9  core-v0.9, polish_iterations_2 = 100 (core-v0.8 polishing)
  T9  core-v0.9, mass_tol_2 = 1e-9, flow_iterations_2 = 4000 (the tight rule)
The suffix @90, @110, @128 picks the restart file nearest that time (read from the files'
headers); X5 and X9 run at 110 M. Results are compared with the in-run summary of finder 2 within
1 M of the file's time: upper branch = rows with hrms < 1e-6, lower = rows with hrms > 1e-4.
Writes DIR/b42_finder_branches.json (updated after every case) and DIR/fig_b42_finder_branches.{pdf,png}.
"""
import argparse
import glob
import json
import os
import struct
import subprocess
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "python"))
from nrpic import figstyle as fs  # noqa: E402

RUN_A2 = "/data/haiyangw/nrpic/scratch/F-hills/F-20261124-210400-902c650"
EXE = {"5": "/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v05/athena_cpu_omp",
       "9": "/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v09/athena_cpu_omp"}
SETTINGS = {"X": [], "P": ["fastflow/polish_iterations_2=100"],
            "T": ["fastflow/mass_tol_2=1e-9", "fastflow/flow_iterations_2=4000"]}
COMMON = ["fastflow/find_every=1", "fastflow/stop_time_0=0", "fastflow/stop_time_1=0",
          "output2/dt=1e9", "output3/dt=1e9", "output4/dt=1e9", "output5/dt=1e9",
          "output6/dt=1e9"]
SUM_COLS = ["iter", "t", "mass", "sx", "sy", "sz", "s", "area", "hrms", "hmean", "rmean", "rmin"]


def header(path):
    """(time, dt, ncycle, nmb) from the header of an AthenaK restart file (outputs/restart.cpp:
    parameter dump ending '<par_end>\\n', then int nmb_total, int root_level, RegionSize (9
    doubles), RegionIndcs x2 (19 ints each), double time, double dt, int ncycle)."""
    with open(path, "rb") as f:
        buf = f.read(4 << 20)
    k = buf.find(b"<par_end>")
    if k < 0:
        raise RuntimeError(f"no <par_end> in the first 4 MB of {path}")
    o = buf.find(b"\n", k) + 1
    nmb, _root = struct.unpack_from("<ii", buf, o)
    o += 8 + 72 + 76 + 76
    t, dt = struct.unpack_from("<dd", buf, o)
    ncyc, = struct.unpack_from("<i", buf, o + 16)
    return {"time": t, "dt": dt, "ncycle": ncyc, "nmb": nmb}


def rst_table():
    rows = []
    for p in sorted(glob.glob(os.path.join(RUN_A2, "rst", "hills.*.rst"))):
        try:
            h = header(p)
        except Exception as e:  # noqa: BLE001
            print(f"header of {p}: {e}", flush=True)
            continue
        h["file"] = p
        rows.append(h)
    return rows


def read_rows(path, ncol):
    rows = []
    with open(path) as f:
        for line in f:
            s = line.split("#", 1)[0].strip()
            if not s:
                continue
            try:
                r = [float(v) for v in s.split()]
            except ValueError:
                continue
            if len(r) >= ncol:
                rows.append(r[:ncol])
    return np.array(rows) if rows else np.zeros((0, ncol))


def summary_window(path, t0, half=1.0):
    a = read_rows(path, len(SUM_COLS))
    m = (a[:, 1] >= t0 - half) & (a[:, 1] <= t0 + half)
    a = a[m]
    up = a[a[:, 8] < 1e-6]
    lo = a[a[:, 8] > 1e-4]
    st = lambda x: None if len(x) == 0 else {  # noqa: E731
        "n": int(len(x)), "median": float(np.median(x)), "min": float(x.min()), "max": float(x.max())}
    return {"rows": a.tolist(), "upper_mass": st(up[:, 2]), "lower_mass": st(lo[:, 2]),
            "upper_hrms": st(up[:, 8]), "lower_hrms": st(lo[:, 8])}


def last_row(path, ncol):
    if not os.path.exists(path):
        return None
    a = read_rows(path, ncol)
    return a[-1].tolist() if len(a) else None


def run_case(name, rst, out, threads):
    kind, build = name[0], name[1]
    d = os.path.join(out, name if "@" not in name else name.replace("@", "_at"))
    os.makedirs(d, exist_ok=True)
    add = os.path.join(d, "add.athinput")
    with open(add, "w") as f:
        f.write("<fastflow>\ndiagnostics = true\n")
    cmd = [EXE[build], "-r", rst["file"], "-d", d, "-i", add,
           f"time/nlim={rst['ncycle'] + 1}"] + COMMON + SETTINGS[kind]
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_PROC_BIND="false")
    t0 = time.time()
    with open(os.path.join(d, "athena.log"), "w") as log:
        rc = subprocess.call(cmd, cwd=d, stdout=log, stderr=subprocess.STDOUT, env=env)
    wall = time.time() - t0
    stat = glob.glob(os.path.join(d, "*.horizon_status_2.txt"))
    summ = glob.glob(os.path.join(d, "*.horizon_summary_2.txt"))
    hst = glob.glob(os.path.join(d, "*.hst"))
    res = {"case": name, "cmd": cmd, "rc": rc, "wall_s": wall, "dir": d,
           "rst": rst, "status_rows": None, "summary_rows": None, "hst_last": {}}
    if stat:
        res["status_rows"] = read_rows(stat[0], 15).tolist()
    if summ:
        res["summary_rows"] = read_rows(summ[0], len(SUM_COLS)).tolist()
    for h in hst:
        res["hst_last"][os.path.basename(h)] = last_row(h, 2)
    try:
        with open(os.path.join(d, "athena.log")) as f:
            res["log_tail"] = f.read()[-3000:]
    except OSError:
        res["log_tail"] = ""
    return res


def nearest(table, t):
    return min(table, key=lambda r: abs(r["time"] - t))


def figure(res, out):
    fs.use_style()
    times = sorted({c["rst"]["time"] for c in res["cases"].values()})
    if not times:
        return
    fig, axes = plt.subplots(1, len(times), figsize=(3.6 * len(times) + 1.2, 3.4), squeeze=False)
    fig.subplots_adjust(left=0.13, right=0.84, bottom=0.16, top=0.88, wspace=0.42)
    mk = {"X5": ("s", fs.PAL.get("red", "C3")), "X9": ("D", fs.PAL.get("orange", "C1")),
          "P9": ("o", fs.PAL.get("blue", "C0")), "T9": ("^", fs.PAL.get("green", "C2"))}
    for ax, t0 in zip(axes[0], times):
        w = res["windows"].get(f"{t0:.4f}")
        if w and w["rows"]:
            a = np.array(w["rows"])
            sc = ax.scatter(a[:, 1], a[:, 2], c=np.log10(np.maximum(a[:, 8], 1e-12)), s=6,
                            cmap="viridis", vmin=-9, vmax=-3, zorder=1)
        for name, c in res["cases"].items():
            if abs(c["rst"]["time"] - t0) > 1e-9 or not c["summary_rows"]:
                continue
            r = c["summary_rows"][-1]
            m, col = mk.get(name.split("@")[0], ("x", "k"))
            ax.plot([r[1]], [r[2]], m, color=col, ms=8, mfc="none", mew=1.6,
                    label=f"{name.split('@')[0]} hrms {r[8]:.1e}", zorder=3)
        ax.ticklabel_format(axis="y", useOffset=False)
        ax.set_xlabel(r"$t\ [M]$")
        ax.set_title(f"restart at {t0:.2f} M", fontsize=9)
        ax.legend(fontsize=6, loc="best")
    axes[0][0].set_ylabel("finder 2 mass (summary col. 3)")
    if "sc" in locals():
        cax = fig.add_axes([0.87, 0.16, 0.018, 0.72])
        cb = fig.colorbar(sc, cax=cax)
        cb.set_label(r"$\log_{10}$ hrms (in-run search)")
    fs.save(fig, os.path.join(out, "fig_b42_finder_branches"))
    plt.close(fig)


def judge(res):
    """F42-1..3 of JOURNAL batch 42 from the stored results."""
    out = {}
    last = {n: (c["summary_rows"][-1] if c["summary_rows"] else None) for n, c in res["cases"].items()}
    st = {n: (c["status_rows"][-1] if c["status_rows"] else None) for n, c in res["cases"].items()}
    if last.get("X5@110") and last.get("X9@110"):
        a, b = last["X5@110"], last["X9@110"]
        out["F42-1"] = {"mass_rel": abs(a[2] - b[2]) / b[2], "hrms_X5": a[8], "hrms_X9": b[8],
                        "area_mass_rel": (abs(st["X5@110"][6] - st["X9@110"][6]) / st["X9@110"][6]
                                          if st.get("X5@110") and st.get("X9@110") else None),
                        "iters": [st["X5@110"][4] if st.get("X5@110") else None,
                                  st["X9@110"][4] if st.get("X9@110") else None]}
    for tag in ("90", "110", "128"):
        p, t = last.get(f"P9@{tag}"), last.get(f"T9@{tag}")
        c = res["cases"].get(f"P9@{tag}") or res["cases"].get(f"T9@{tag}")
        if not c:
            continue
        w = res["windows"].get(f"{c['rst']['time']:.4f}", {})
        up = (w.get("upper_mass") or {}).get("median")
        lo = (w.get("lower_mass") or {})
        d = {"t": c["rst"]["time"], "upper_median": up, "lower": lo}
        if p:
            d.update(P9_mass=p[2], P9_hrms=p[8], P9_minus_upper=(p[2] - up) if up else None)
        if t:
            d.update(T9_mass=t[2], T9_hrms=t[8])
        if p and t:
            d["T9_minus_P9"] = t[2] - p[2]
        out[f"F42-2/3@{tag}"] = d
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--replot", action="store_true",
                    help="redraw the figure and write the judgement from the stored JSON")
    ap.add_argument("--src", default=None,
                    help="with --replot: directory holding b42_finder_branches.json (default --out)")
    ap.add_argument("--cases", default="X9@110,X5@110,P9@110,T9@110,P9@90,T9@90,P9@128,T9@128")
    ap.add_argument("--threads", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    js = os.path.join(a.out, "b42_finder_branches.json")
    if a.replot:
        with open(os.path.join(a.src or a.out, "b42_finder_branches.json")) as f:
            res = json.load(f)
        figure(res, a.out)
        with open(os.path.join(a.out, "b42_judge.json"), "w") as f:
            json.dump(judge(res), f, indent=1)
        print(json.dumps(judge(res), indent=1))
        return 0
    table = rst_table()
    res = {"restart_files": table, "cases": {}, "windows": {}}
    summ = os.path.join(RUN_A2, "hills.horizon_summary_2.txt")
    for name in a.cases.split(","):
        tag, _, tt = name.partition("@")
        rst = nearest([r for r in table if r["time"] < 133.0], float(tt or 110))
        key = f"{rst['time']:.4f}"
        if key not in res["windows"]:
            res["windows"][key] = summary_window(summ, rst["time"])
        print(f"{time.strftime('%H:%M:%S')} case {name}: {rst['file']} t={rst['time']:.4f} "
              f"cycle={rst['ncycle']}", flush=True)
        res["cases"][name] = run_case(name, rst, a.out, a.threads)
        c = res["cases"][name]
        print(f"  rc={c['rc']} wall={c['wall_s']:.0f}s summary={c['summary_rows'][-1] if c['summary_rows'] else None}",
              flush=True)
        with open(js, "w") as f:
            json.dump(res, f, indent=1)
        figure(res, a.out)
    ok = all(c["rc"] == 0 for c in res["cases"].values())
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
