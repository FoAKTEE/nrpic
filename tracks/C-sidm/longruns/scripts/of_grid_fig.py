#!/usr/bin/env python3
"""Figure and numbers of one offline_grid.sh run (batch 71, prediction OF56N8: JOURNAL
2026-12-02T23:07Z). For each case directory under CASES (a, g<lmax>, g<lmax>n<ntheta>): the last row of
its finder status file (found, reason, iterations, area mass sqrt(A / 16 pi) from column 6, column 16
= rms(H) times area mass when the case sets trapped_tol). Beside it the in-run found searches of RUN
(status file of the chain). Writes OUT/of_grid.json and OUT/fig_of_grid.png.

    python3 of_grid_fig.py --cases DIR --run RUNDIR --time T --out OUTDIR
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "python")))


def rows(path):
    out = []
    with open(path) as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            num, _, why = ln.partition("#")
            v = num.split()
            out.append(dict(t=float(v[1]), found=int(v[2]), reason=int(v[3]), iters=int(v[4]),
                            area=float(v[5]), mass=math.sqrt(float(v[5]) / (16 * math.pi)),
                            col16=float(v[15]) if len(v) > 15 else None, why=why.strip()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--time", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cases = {}
    for c in sorted(os.listdir(a.cases)):
        p = os.path.join(a.cases, c, "cc.horizon_status_0.txt")
        if os.path.isfile(p):
            r = rows(p)
            if r:
                cases[c] = r[-1]
    inrun = [r for r in rows(os.path.join(a.run, "cc.horizon_status_0.txt")) if r["found"]]
    at = [r for r in inrun if abs(r["t"] - a.time) < 1e-6]
    out = dict(time=a.time, inrun_at_time=at[0] if at else None, cases=cases)
    if at:
        for c, r in cases.items():
            r["minus_inrun"] = r["mass"] - at[0]["mass"]
    json.dump(out, open(os.path.join(a.out, "of_grid.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6))
    ax[0].plot([r["t"] for r in inrun], [r["mass"] for r in inrun], color="0.3", lw=1.0,
               label="in-run (ntheta 33, lmax 32)")
    cols = fs.series_colors(max(3, len(cases)))
    for (c, r), col in zip(cases.items(), cols):
        mk = "s" if r["found"] else "x"
        ax[0].plot([r["t"]], [r["mass"]], mk, color=col, ms=8, mew=1.5,
                   label=f"{c}: {r['mass']:.6f} (reason {r['reason']})")
    ax[0].set_xlim(a.time - 60, a.time + 60)
    ax[0].set_xlabel("t / M")
    ax[0].set_ylabel("area mass sqrt(A/16 pi) / M")
    ax[0].set_title("(a) offline cases at t = %g M; x: not found" % a.time)
    ax[0].legend(loc="lower right", fontsize=7)
    names = [c for c in cases if cases[c]["col16"] is not None]
    ax[1].bar(range(len(names)), [cases[c]["col16"] for c in names],
              color=[cols[list(cases).index(c)] for c in names])
    ax[1].axhline(0.05, **fs.GUIDE)
    ax[1].set_xticks(range(len(names)))
    ax[1].set_xticklabels(names)
    ax[1].set_ylabel("rms(H) x area mass (column 16)")
    ax[1].set_title("(b) trapped test; dashed: trapped_tol 0.05")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_of_grid.png"), dpi=150)
    print("wrote", os.path.join(a.out, "fig_of_grid.png"))


if __name__ == "__main__":
    main()
