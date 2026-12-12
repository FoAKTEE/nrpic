#!/usr/bin/env python3
"""Yes/no of one benchmark run from its outputs (bench/README.md, section 3; bench/JOURNAL.md entry 1).

    python3 decide.py RUNDIR[,RUNDIR...] [--tlim T] [--box 92] [--rlo 0.3] [--json OUT]

RUNDIRs are the segments of one run in order. Reads <base>.user.hst (alpha-min, alpha-max, rho-max,
rho-mean) and the axis slices tab/*.z4cx|z4cy|z4cz.*.tab.

COLLAPSE   a trapped coordinate sphere on the axes: on one of the six half-axes, at least two neighbouring
           cells with Theta+ < 0 and Theta- < 0, in two consecutive axis slices. In spherical symmetry, on
           the axis s with a tangential direction b: R = |s| sqrt(gamma_bb), dl = sqrt(gamma_ss) ds,
           (R/2) Theta+- = +- dR/dl - R K_bb/gamma_bb, K_bb/gamma_bb = At_bb/gt_bb + (Khat + 2 Theta)/3.
DISPERSAL  nothing trapped; the lapse ratio alpha-min/alpha-max has passed its minimum and is above 0.9; and
           the largest density over the mean has passed its maximum and fell over the last 2 time units.
UNDECIDED  neither ("at_tlim" when the outputs reach tlim).
The apparent-horizon finder is not used.
"""
import argparse
import glob
import json
import math
import os
import re
import sys

import numpy as np


def read_hst(path):
    names = None
    with open(path) as f:
        for line in f:
            if line.startswith("#") and "[1]=" in line:
                names = [w.split("=", 1)[1] for w in line[1:].split()]
                break
    rows = []
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            p = line.split()
            if len(p) != len(names):
                continue                       # a line being written
            try:
                rows.append([float(v) for v in p])
            except ValueError:
                continue
    a = np.array(rows) if rows else np.zeros((0, len(names)))
    return names, a


def history(runs):
    cols = None
    for r in runs:
        fs = [f for f in sorted(glob.glob(os.path.join(r, "*.user.hst"))) if ".z4c." not in os.path.basename(f)]
        if not fs:
            continue
        names, a = read_hst(fs[0])
        if not len(a):
            continue
        if cols is None:
            cols = {n: a[:, i] for i, n in enumerate(names)}
        else:
            keep = a[:, 0] > cols["time"][-1]
            for i, n in enumerate(names):
                cols[n] = np.concatenate([cols[n], a[keep, i]])
    return cols


AX = {"z4cx": ("x1v", "xx", "yy"), "z4cy": ("x2v", "yy", "zz"), "z4cz": ("x3v", "zz", "xx")}


def read_tab(f):
    with open(f) as fh:
        head = fh.readline()
        names = fh.readline().lstrip("#").split()
        rows = []
        for line in fh:
            p = line.split()
            if len(p) == len(names):
                try:
                    rows.append([float(v) for v in p])
                except ValueError:
                    pass
    m = re.search(r"time=\s*([0-9.eE+-]+)", head)
    if not m or not rows:
        return None, None
    a = np.array(rows)
    return float(m.group(1)), {n: a[:, i] for i, n in enumerate(names)}


def expansions(col, axis, rlo, rhi):
    """Per half-axis: radius s, R, Theta+ R/2, Theta- R/2 for rlo < s < rhi."""
    cname, ss, tt = AX[axis]
    out = []
    for sign in (1.0, -1.0):
        s = col[cname] * sign
        sel = s > 0
        o = np.argsort(s[sel])
        s = s[sel][o]
        g = {k: col["z4c_" + k][sel][o] for k in ("chi", "g" + ss, "g" + tt, "A" + tt, "Khat", "Theta")}
        chi = np.maximum(g["chi"], 1e-300)
        R = s * np.sqrt(g["g" + tt] / chi)
        dRdl = np.gradient(R, s) / np.sqrt(g["g" + ss] / chi)
        kbb = g["A" + tt] / g["g" + tt] + (g["Khat"] + 2.0 * g["Theta"]) / 3.0
        tp = dRdl - R * kbb
        tm = -dRdl - R * kbb
        ok = (s > rlo) & (s < rhi) & np.isfinite(tp) & np.isfinite(tm)
        out.append(dict(half=("+" if sign > 0 else "-") + axis[-1], s=s[ok], R=R[ok], tp=tp[ok], tm=tm[ok]))
    return out


def axis_slices(runs, rlo, rhi):
    """time -> list of half-axis records, for the times present on every axis."""
    by = {}
    for r in runs:
        for axis in AX:
            for f in sorted(glob.glob(os.path.join(r, "tab", "*.%s.*.tab" % axis))):
                t, col = read_tab(f)
                if t is None:
                    continue
                by.setdefault(round(t, 6), {})[axis] = col
    out = []
    for t in sorted(by):
        if len(by[t]) < len(AX):
            continue
        recs = []
        for axis, col in by[t].items():
            recs += expansions(col, axis, rlo, rhi)
        out.append((t, recs))
    return out


def trapped(recs):
    """(n, half, s, R, min Theta+ R/2): the longest run of neighbouring trapped cells over the half-axes."""
    best = (0, None, None, None, None)
    for h in recs:
        tr = (h["tp"] < 0) & (h["tm"] < 0)
        n, i0, bestn, besti = 0, 0, 0, 0
        for i, v in enumerate(tr):
            if v:
                if n == 0:
                    i0 = i
                n += 1
                if n > bestn:
                    bestn, besti = n, i0
            else:
                n = 0
        if bestn > best[0]:
            seg = slice(besti, besti + bestn)
            k = besti + int(np.argmin(h["tp"][seg]))
            best = (bestn, h["half"], float(h["s"][k]), float(h["R"][k]), float(h["tp"][k]))
    return best


def decide(runs, tlim=None, box=92.0, rlo=0.3, force_at=None):
    rhi = 0.45 * box
    out = dict(runs=runs, decision="undecided")
    u = history(runs)
    if u is None or len(u["time"]) < 3:
        out["reason"] = "no history yet"
        return out
    t = u["time"]
    ratio = u["alpha-min"] / u["alpha-max"]
    dens = u["rho-max"] / u["rho-mean"]
    if not (np.all(np.isfinite(ratio)) and np.all(np.isfinite(dens))):
        out.update(decision="failed", reason="history not finite")
        return out
    i = int(np.argmin(ratio))
    j = int(np.argmax(dens))
    out.update(t_now=float(t[-1]), lapse_ratio_min=float(ratio[i]), lapse_ratio_min_time=float(t[i]),
               lapse_ratio_now=float(ratio[-1]), dens_max=float(dens[j]), dens_max_time=float(t[j]),
               dens_now=float(dens[-1]), alpha_max_now=float(u["alpha-max"][-1]))
    sl = axis_slices(runs, rlo, rhi)
    out["axis_slices"] = len(sl)
    first, prev, prof = None, None, []
    for (ts, recs) in sl:
        n, half, s, R, tpmin = trapped(recs)
        allmin = min((float(np.min(h["tp"])) for h in recs if len(h["tp"])), default=float("nan"))
        prof.append((ts, allmin))
        if n >= 2 and prev is not None and prev[0] >= 2 and first is None:
            first = dict(t=prev[1], t_confirmed=ts, half=prev[2], s=prev[3], R=prev[4], ThetaR2=prev[5],
                         cells=prev[0])
        prev = (n, ts, half, s, R, tpmin)
    if prof:
        k = int(np.argmin([p[1] for p in prof]))
        out.update(axis_ThetaR2_min=prof[k][1], axis_ThetaR2_min_time=prof[k][0], axis_ThetaR2_now=prof[-1][1])
    if first is not None:
        out.update(decision="collapse", trapped=first, t_decision=first["t_confirmed"])
        return out
    if force_at is not None and t[-1] >= force_at:          # plumbing tests only (bench_run.sh, BENCH_FORCE_AT)
        out.update(decision="dispersal", t_decision=float(t[-1]), reason="forced by --force-at (test)")
        return out
    # dispersal
    tn = t[-1]
    back = np.interp(tn - 2.0, t, dens) if tn - 2.0 > t[0] else np.inf
    if (tn > t[i] + 1.0 and ratio[-1] > 0.9 and tn > t[j] + 1.0 and dens[-1] < back and dens[-1] < dens[j]):
        out.update(decision="dispersal", t_decision=float(tn))
        return out
    if tlim is not None and tn >= tlim - 1e-6 * max(1.0, tlim):
        out["reason"] = "at_tlim"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs")
    ap.add_argument("--tlim", type=float)
    ap.add_argument("--box", type=float, default=92.0)
    ap.add_argument("--rlo", type=float, default=0.3)
    ap.add_argument("--json")
    ap.add_argument("--force-at", type=float, help="test of the plumbing: DISPERSAL once t >= this")
    a = ap.parse_args()
    res = decide([r for r in a.runs.split(",") if r], a.tlim, a.box, a.rlo, a.force_at)
    s = json.dumps(res, default=float)
    if a.json:
        tmp = a.json + ".tmp"
        open(tmp, "w").write(s + "\n")
        os.replace(tmp, a.json)
    print(s)


if __name__ == "__main__":
    main()
