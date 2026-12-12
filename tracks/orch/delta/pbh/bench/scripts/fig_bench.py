#!/usr/bin/env python3
"""The figure of one benchmark (bench/README.md section 6): lapse ratio, largest density over the mean and the
smallest (R/2) Theta+ of the coordinate spheres on the axes, against t, for the runs either side of the bracket.

    python3 fig_bench.py OUT.png --state STATE_DIR [--all]
    python3 fig_bench.py OUT.png --runs LABEL=DIR[,DIR...] ... [--title T]

With --state: the two runs that bound the bracket (largest dispersal, smallest collapse), or every decided run
with --all; their segments are read from the chains (segments.txt). Writes OUT.png and OUT.txt (the curves'
landmarks).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402


def curves(runs, box=92.0):
    u = decide.history(runs)
    sl = decide.axis_slices(runs, 0.3, 0.45 * box)
    th = np.array([(t, min(float(np.min(h["tp"])) for h in recs if len(h["tp"]))) for t, recs in sl]) \
        if sl else np.zeros((0, 2))
    return u, th


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--state")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--runs", nargs="*", default=[])
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    sets = []
    title = a.title
    if a.state:
        s = json.load(open(os.path.join(a.state, "state.json")))
        done = [r for r in s["runs"].values() if r["status"] == "done"]
        D = [r for r in done if r["decision"] == "dispersal"]
        C = [r for r in done if r["decision"] == "collapse"]
        pick = done if a.all else ([max(D, key=lambda r: r["amp"])] if D else []) + \
            ([min(C, key=lambda r: r["amp"])] if C else [])
        for r in sorted(pick, key=lambda r: r["amp"]):
            segs = open(os.path.join(r["chain"], "segments.txt")).read().split()
            sets.append(("%s %g: %s" % (r["label"], r["amp"], r["decision"]), segs))
        lo = max([r["amp"] for r in D], default=None)
        hi = min([r["amp"] for r in C], default=None)
        title = title or "%s (%s): bracket [%s, %s]" % (s["config"]["bench"], s["config"]["profile"], lo, hi)
    for spec in a.runs:
        lab, dirs = spec.split("=", 1)
        sets.append((lab, dirs.split(",")))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    lines = [title]
    for n, (lab, runs) in enumerate(sets):
        u, th = curves(runs)
        c = "C%d" % n
        if u is not None:
            t = u["time"]
            ratio = u["alpha-min"] / u["alpha-max"]
            dens = u["rho-max"] / u["rho-mean"]
            ax[0].semilogy(t, ratio, c, label=lab)
            ax[1].semilogy(t, dens, c, label=lab)
            i, j = int(np.argmin(ratio)), int(np.argmax(dens))
            lines.append("%s: t_end %.2f; lapse ratio min %.4g at %.2f, end %.4g; density/mean max %.4g at %.2f, end %.4g"
                         % (lab, t[-1], ratio[i], t[i], ratio[-1], dens[j], t[j], dens[-1]))
        if len(th):
            ax[2].plot(th[:, 0], th[:, 1], c, label=lab)
            k = int(np.argmin(th[:, 1]))
            neg = th[th[:, 1] < 0]
            lines.append("   smallest Theta+ R/2 on the axes %.4g at t = %.2f; first negative slice %s"
                         % (th[k, 1], th[k, 0], ("%.2f" % neg[0, 0]) if len(neg) else "none"))
    ax[0].axhline(0.9, color="k", ls=":", lw=0.8)
    ax[0].set_title("lapse: minimum over maximum")
    ax[1].set_title("energy density: maximum over mean")
    ax[2].axhline(0.0, color="k", ls=":", lw=0.8)
    ax[2].set_title(r"smallest $\Theta_+R/2$ of the coordinate spheres on the axes")
    for x in ax:
        x.set_xlabel("t (code time; conformal time minus 1/H_i)")
        x.grid(alpha=0.3)
        if x.get_legend_handles_labels()[0]:
            x.legend(fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=110)
    open(os.path.splitext(a.out)[0] + ".txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
