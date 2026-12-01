#!/usr/bin/env python3
"""Reader of the C2 job on the Oppenheimer-Snyder collapse (queue entry q0114, list
c2_os.list of run core-20261128-184444-353f6cf; prediction C2-OS in tracks/core/JOURNAL.md,
entry of 2026-11-28T18:47Z).

For each line directory (n16, n26, n41, l7, eta1, and l9 when present) it reads
os.horizon_summary_0.txt (columns 1:iter 2:time 3:mass ...; M_ADM = 1) and takes
  t_first   time of the first found horizon,
  m_first   its mass,
  m_last    mass of the last found horizon at t <= 25,
  m_med     median of the found masses over 18 <= t <= 25 (less sensitive to the
            scatter of single searches, about 1e-4),
then judges C2a (N leg contracts), C2b (l7 at least twice as far from 1 as n26), C2c (gauge
change no larger than the mesh change) on m_last and t_first as predicted, and reports the
same on m_med. Writes summary.json and fig_c2_os.png/pdf.
Usage: c2_read.py --run <card run directory> --out <directory>
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))

LINES = ("n16", "n26", "n41", "l7", "eta1", "l9")


def read_summary(path):
    rows = []
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            v = line.split()
            try:
                t, m = float(v[1]), float(v[2])
            except (ValueError, IndexError):
                continue
            rows.append((t, m))
    a = np.array(rows) if rows else np.zeros((0, 2))
    return a[np.isfinite(a[:, 1])] if len(a) else a, a


def stats(found):
    if len(found) == 0:
        return None
    t, m = found[:, 0], found[:, 1]
    sel = (t >= 18.0) & (t <= 25.0 + 1e-9)
    last = found[t <= 25.0 + 1e-9]
    return {"t_first": float(t[0]), "m_first": float(m[0]),
            "m_last": float(last[-1, 1]) if len(last) else None,
            "t_last": float(last[-1, 0]) if len(last) else None,
            "m_med": float(np.median(m[sel])) if sel.any() else None,
            "n_found": int(len(found))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res, curves = {}, {}
    for ln in LINES:
        p = os.path.join(a.run, ln, "os.horizon_summary_0.txt")
        if not os.path.exists(p):
            continue
        found, _ = read_summary(p)
        res[ln] = stats(found)
        curves[ln] = found
    out = {"run": a.run, "lines": res, "judge": {}}

    def g(ln, k):
        return None if res.get(ln) is None else res[ln].get(k)

    for k in ("m_last", "t_first", "m_med"):
        x16, x26, x41 = g("n16", k), g("n26", k), g("n41", k)
        if None not in (x16, x26, x41):
            d1, d2 = abs(x16 - x26), abs(x26 - x41)
            out["judge"][f"C2a_{k}"] = {"d_n16_n26": d1, "d_n26_n41": d2, "holds": d2 < d1}
    for k in ("m_last", "m_med"):
        x7, x26 = g("l7", k), g("n26", k)
        if None not in (x7, x26):
            out["judge"][f"C2b_{k}"] = {"err_l7": abs(x7 - 1.0), "err_n26": abs(x26 - 1.0),
                                       "holds": abs(x7 - 1.0) > 2.0*abs(x26 - 1.0)}
        xe = g("eta1", k)
        if None not in (xe, x7, x26):
            out["judge"][f"C2c_{k}"] = {"d_gauge": abs(xe - x26), "d_mesh": abs(x7 - x26),
                                       "holds": abs(xe - x26) <= abs(x7 - x26)}
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(out, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2))
    cols = figstyle.series_colors(len(LINES))
    for c, ln in zip(cols, LINES):
        if ln not in curves or len(curves[ln]) == 0:
            continue
        t, m = curves[ln][:, 0], curves[ln][:, 1]
        axs[0].plot(t, m - 1.0, ".-", color=c, ms=3, lw=0.8, label=ln)
    axs[0].axhline(0.0, color="0.6", lw=0.8, ls=":")
    axs[0].set_xlabel("t / M")
    axs[0].set_ylabel("M_AH / M - 1")
    axs[0].legend(fontsize=8)
    labels, vals = [], []
    for k, v in out["judge"].items():
        for kk, vv in v.items():
            if kk != "holds":
                labels.append(f"{k}\n{kk}")
                vals.append(max(vv, 1e-12))
    if vals:
        axs[1].barh(range(len(vals)), vals, color=cols[1])
        axs[1].set_yticks(range(len(vals)))
        axs[1].set_yticklabels(labels, fontsize=6)
        axs[1].set_xscale("log")
        axs[1].set_xlabel("difference or error")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_c2_os"))
    print(json.dumps(out["lines"], indent=1))
    print(json.dumps(out["judge"], indent=1))


if __name__ == "__main__":
    main()
