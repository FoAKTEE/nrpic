#!/usr/bin/env python3
"""DL3 reader (threshold_ball JOURNAL entry 23): where the Hamiltonian violation between r = 13 and r = 32 comes from.

For each member NAME=RUNDIR the x-line outputs tab/ball.con.NNNNN.tab are read (con_H on the x axis, leaf cells of
every MeshBlock the line crosses). At every output the rms of con_H over 13 < |x| < 32 (both sides, cells weighted
equally after sorting by x and removing repeated x) is formed, and also over 32 < |x| < 64 where the member has it.
Prints the rms at the outputs nearest --times (default 20 and 30) and the ratio of the first member to each other;
writes DIR/dl_line_rms.json and DIR/fig_dl_line_rms.{pdf,png} (rms against t; |con_H| against x at the two times).

    dl_line_rms.py --out DIR [--times 20 30] B-F=RUNDIR DL=RUNDIR
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyse as an  # noqa: E402


def line(f):
    t, c = an.read_tab(f)
    x, h = c["x1v"], c["con_H"]
    o = np.argsort(x, kind="stable")
    x, h = x[o], h[o]
    keep = np.concatenate([[True], np.diff(x) > 1e-12])
    return t, x[keep], h[keep]


def rms(x, h, lo, hi):
    m = (np.abs(x) > lo) & (np.abs(x) < hi)
    return float(np.sqrt(np.mean(h[m] ** 2))) if m.any() else float("nan"), int(m.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--times", type=float, nargs="+", default=[20.0, 30.0])
    ap.add_argument("members", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    for spec in a.members:
        name, rd = spec.split("=", 1)
        ser = []
        for f in sorted(glob.glob(os.path.join(rd, "tab", "ball.con.*.tab"))):
            t, x, h = line(f)
            r1, n1 = rms(x, h, 13.0, 32.0)
            r2, n2 = rms(x, h, 32.0, 64.0)
            ser.append(dict(t=t, file=os.path.basename(f), rms_13_32=r1, n_13_32=n1, rms_32_64=r2, n_32_64=n2))
        res[name] = dict(run=rd, series=ser)
        print("%s: %d line outputs, t = %.3f .. %.3f" % (name, len(ser), ser[0]["t"], ser[-1]["t"]))
    names = list(res)
    at = {}
    for T in a.times:
        row = {}
        for n in names:
            s = min(res[n]["series"], key=lambda q: abs(q["t"] - T))
            row[n] = s
        at[T] = row
        txt = "  t ~ %.2f: " % T + "; ".join("%s rms(13-32) %.4e at t = %.3f (%d cells)" % (
            n, row[n]["rms_13_32"], row[n]["t"], row[n]["n_13_32"]) for n in names)
        print(txt)
        for n in names[1:]:
            print("    ratio %s / %s = %.3f" % (names[0], n, row[names[0]]["rms_13_32"] / row[n]["rms_13_32"]))
    json.dump(dict(times=a.times, members=res, at={str(k): v for k, v in at.items()}),
              open(os.path.join(a.out, "dl_line_rms.json"), "w"), indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(HERE, "..", "..", "note", "scripts"))
    import figstyle as fs
    fs.use_style()
    cols = [fs.PAL["blue"], fs.PAL["red"], "k", "0.5"]
    fig, ax = plt.subplots(1, 1 + len(a.times), figsize=(fs.FULL_WIDTH, 2.6))
    for i, n in enumerate(names):
        s = res[n]["series"]
        ax[0].semilogy([q["t"] for q in s], [q["rms_13_32"] for q in s], color=cols[i], label=n + " 13-32")
        if any(np.isfinite(q["rms_32_64"]) for q in s):
            ax[0].semilogy([q["t"] for q in s], [q["rms_32_64"] for q in s], color=cols[i], ls="--",
                           label=n + " 32-64")
    for T in a.times:
        ax[0].axvline(T, color="0.6", lw=0.6)
    ax[0].set_xlabel("t / M")
    ax[0].set_ylabel("rms of con_H on the x line")
    ax[0].legend(fontsize=6, frameon=False)
    for j, T in enumerate(a.times):
        for i, n in enumerate(names):
            s = at[T][n]
            t, x, h = line(os.path.join(res[n]["run"], "tab", s["file"]))
            pos = x > 0
            ax[j + 1].semilogy(x[pos], np.abs(h[pos]) + 1e-30, color=cols[i], lw=0.8, label="%s t=%.2f" % (n, t))
        ax[j + 1].axvspan(13, 32, color="0.9", zorder=0)
        ax[j + 1].set_xlabel("x / M")
        ax[j + 1].set_ylabel("|con_H|")
        ax[j + 1].legend(fontsize=6, frameon=False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(a.out, "fig_dl_line_rms." + ext), dpi=200)


if __name__ == "__main__":
    main()
