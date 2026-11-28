#!/usr/bin/env python3
"""Predictions GA, L1, L2 of JOURNAL-deposit-restart.md: reads the runs of dr_ga.sh
(Track A's RT2a-A from t = 48 on the new build, GA1 without and L2 with
particles/interp_lapse_bound) and writes summary.json and fig_ga.png/pdf.

    dr_ga_read.py --run <dr_ga.sh output> --out <directory>

Removal record <basename>.removed.bin: 8 bytes "NRPREM01", int64 20, records of 20
doubles (0 time, 1 tag, 3 reason, 4-6 x^i, 7-9 u_i, 10 m, 12 lapse at the particle, 16 W;
particles/nrpic_accretion.cpp). History: 2 cycle, 3 np, 16 smallest lapse on the mesh,
17 n_excised, 31 E_max.
Figure. Left: the lapse recorded at the particles that the lapse excision removed
(reason 2), per cycle, against the smallest lapse on the mesh of that cycle. Middle:
particles removed since the restart. Right: smallest lapse on the mesh and largest
energy density.
"""
import argparse
import json
import os
import re
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))


def removed(path):
    if not os.path.exists(path):
        return np.zeros((0, 20))
    with open(path, "rb") as f:
        if f.read(8) != b"NRPREM01":
            sys.exit("bad magic in " + path)
        nf = struct.unpack("<q", f.read(8))[0]
        d = np.fromfile(f, dtype="<f8")
    return d[:(len(d)//nf)*nf].reshape(-1, nf)


def history(path):
    out = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                v = line.split()
                out.append([int(v[1]), float(v[0]), int(v[2]), float(v[15]), int(v[16]),
                            float(v[30])])
    return np.array(out)


def lines(path, words=None, n=40):
    out = []
    if os.path.exists(path):
        with open(path, errors="replace") as f:
            for ln in f:
                if words is None or any(w in ln for w in words):
                    out.append(ln.strip()[:500])
    return out[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    data = {}
    for name in ("GA1", "L2", "GA3"):
        d = os.path.join(a.run, name)
        if not os.path.isdir(d):
            data[name] = (np.zeros((0, 6)), np.zeros((0, 20)))
            continue
        rec = {}
        h = history(os.path.join(d, "ball.nrpic.hst"))
        r = removed(os.path.join(d, "ball.removed.bin"))
        data[name] = (h, r)
        log = os.path.join(d, "athena.log")
        par = lines(log, ["alpha_exc", "interp "])
        rec["exit_line"] = lines(os.path.join(a.run, "run.log"), [name + " exit"])
        rec["guard"] = lines(os.path.join(d, "ball.guard.txt"))[:12]
        rec["badmetric_txt"] = lines(os.path.join(d, "ball.badmetric.txt"))
        rec["log_badmetric"] = lines(log, ["finite Lorentz"], 6)
        rec["log_params"] = par[:6]
        if len(h):
            rec["history"] = [dict(cycle=int(x[0]), time=x[1], np=int(x[2]), alpha_min=x[3],
                                   n_excised=int(x[4]), E_max=x[5]) for x in h]
        rec["removed_records"] = int(len(r))
        per = {}
        if len(r):
            # cycle of a record from its time (records carry the time of the step start)
            times = np.unique(r[:, 0])
            for t in times:
                m = r[:, 0] == t
                e = {}
                for reason in np.unique(r[m, 3]):
                    mm = m & (r[:, 3] == reason)
                    al = r[mm, 12]
                    fin = np.isfinite(al)
                    e[str(int(reason))] = {
                        "n": int(mm.sum()), "lapse_min": float(np.min(al[fin])) if
                        fin.any() else None, "lapse_max": float(np.max(al[fin])) if
                        fin.any() else None, "lapse_median": float(np.median(al[fin])) if
                        fin.any() else None, "lapse_negative": int((al[fin] < 0).sum()),
                        "lapse_nonfinite": int((~fin).sum()),
                        "r_max": float(np.max(np.linalg.norm(r[mm, 4:7], axis=1)))}
                per["%.9f" % t] = e
        rec["removed_by_time_and_reason"] = per
        res[name] = rec
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(res, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    PAL = figstyle.PAL
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.6))
    col = {"GA1": PAL["red"], "L2": PAL["blue"], "GA3": PAL["orange"]}
    lab = {"GA1": "cubic spline (as core-v0.9)", "L2": "interp_lapse_bound",
           "GA3": "cubic spline, badmetric_max = -1"}
    ax = axs[0]
    for name in ("GA1", "L2", "GA3"):
        h, r = data[name]
        if len(r) == 0:
            continue
        m = (r[:, 3] == 2) & np.isfinite(r[:, 12])
        # time of a record -> cycle through the history (row of cycle n is at t^{n})
        if len(h) and m.any():
            cyc = np.interp(r[m, 0], h[:, 1], h[:, 0]) + 1.0
            ax.plot(cyc + (0.12 if name == "L2" else -0.12), r[m, 12], ".", ms=2,
                    color=col[name], alpha=0.3, rasterized=True,
                    label="at removed particles, " + lab[name])
    h = data["GA1"][0] if len(data["GA1"][0]) else data["GA3"][0]
    if len(h):
        ax.plot(h[:, 0], h[:, 3], "-", color="k", lw=1.0, label="smallest on the mesh")
    ax.axhline(0.1, color="0.6", lw=0.8, ls="--")
    ax.axhline(0.0, color="0.6", lw=0.8, ls=":")
    ax.set_xlabel("cycle")
    ax.set_ylabel("lapse")
    ax.legend(fontsize=7)
    ax = axs[1]
    for name in ("GA1", "L2", "GA3"):
        h = data[name][0]
        if len(h):
            ax.plot(h[:, 0], h[:, 4] - h[0, 4], "o-", ms=3, color=col[name],
                    label=lab[name])
    ax.set_xlabel("cycle")
    ax.set_ylabel("particles removed since the first row")
    ax.legend(fontsize=7)
    ax = axs[2]
    ax2 = ax.twinx()
    for name in ("GA1", "L2", "GA3"):
        h = data[name][0]
        if len(h):
            ax.plot(h[:, 0], h[:, 3], "-", color=col[name], label=lab[name])
            fin = np.isfinite(h[:, 5]) & (h[:, 5] > 0)
            ax2.semilogy(h[fin, 0], h[fin, 5], "--", color=col[name])
    ax.set_xlabel("cycle")
    ax.set_ylabel("smallest lapse on the mesh (solid)")
    ax2.set_ylabel(r"$E_{\max}$ (dashed)")
    ax.legend(fontsize=7, loc="lower left")
    fig.subplots_adjust(left=0.06, right=0.94, bottom=0.14, top=0.96, wspace=0.28)
    figstyle.save(fig, os.path.join(a.out, "fig_ga"))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "history"}
                      for k, v in res.items()}, indent=1))


if __name__ == "__main__":
    main()
