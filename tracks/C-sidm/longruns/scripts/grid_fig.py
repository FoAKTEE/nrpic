#!/usr/bin/env python3
"""Area mass of the finder's last surface against its angular grid, from the offline runs of
batches 45 and 46 (JOURNAL 2026-12-01; ruling 0057 item 3). Reads the last row of
cc.horizon_status_0.txt in every case directory g<lmax> (and the batch-45 names d340, e340,
f340 = lmax 8, 12, 16; b340 = lmax 4 with the scan) of the given runs.

    python3 grid_fig.py --out DIR --set LABEL=RUNDIR[,RUNDIR...] [--set ...] [--mass M]

Writes DIR/grid.json (per set: lmax, area mass, found, reason, column 16) and DIR/fig_grid.png:
(a) area mass against lmax, found searches filled, reason 6 (flow not converged) as crosses;
(b) the step to the next grid. --mass draws the outer-shell ADM mass as a line.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
B45 = {"b340": 4, "d340": 8, "e340": 12, "f340": 16}


def last_row(path):
    row = None
    with open(path) as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            row = ln.split("#")[0].split()
    return row


def read_set(dirs):
    pts = {}
    for d in dirs:
        for c in sorted(glob.glob(os.path.join(d, "*", "cc.horizon_status_0.txt"))):
            name = os.path.basename(os.path.dirname(c))
            m = re.fullmatch(r"g(\d+)", name)
            if m:
                lmax = int(m.group(1))
            elif name in B45:
                lmax = B45[name]
            else:
                continue
            r = last_row(c)
            if r is None:
                continue
            pts[lmax] = {"lmax": lmax, "t": float(r[1]), "found": int(r[2]), "reason": int(r[3]),
                         "iterations": int(r[4]), "area_mass": float(r[6]), "mean_radius": float(r[7]),
                         "col16": float(r[15]) if len(r) > 15 else None, "dir": os.path.dirname(c)}
    return [pts[k] for k in sorted(pts)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--mass", type=float, default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sets = {}
    for s in a.set:
        lab, dirs = s.split("=", 1)
        sets[lab] = read_set(dirs.split(","))
        print(lab, [(p["lmax"], round(p["area_mass"], 5), p["found"], p["reason"]) for p in sets[lab]])
    with open(os.path.join(a.out, "grid.json"), "w") as f:
        json.dump({"sets": sets, "mass": a.mass}, f, indent=1)
    sys.path.insert(0, os.path.join(WT, "python"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        from nrpic import figstyle
        if hasattr(figstyle, "apply"):
            figstyle.apply()
    except Exception:
        pass
    cols = ["#1f4e9c", "#c0392b", "#d4a017", "#2e7d32"]
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6))
    for k, (lab, pts) in enumerate(sets.items()):
        col = cols[k % len(cols)]
        L = [p["lmax"] for p in pts]
        m = [p["area_mass"] for p in pts]
        ax[0].plot(L, m, "-", color=col, lw=1, label=lab)
        for p in pts:
            mk = "x" if p["reason"] == 6 else "o"
            ax[0].plot(p["lmax"], p["area_mass"], mk, color=col, mfc=col if p["found"] else "none", ms=6)
        if len(pts) > 1:
            ax[1].semilogy(L[1:], [abs(m[i + 1] - m[i]) for i in range(len(m) - 1)], "o-", color=col, label=lab)
    if a.mass is not None:
        ax[0].axhline(a.mass, color="k", lw=0.7, ls="--", label=f"ADM mass in shells ({a.mass:g})")
    ax[1].axhline(2e-3, color="k", lw=0.7, ls=":", label="2e-3 (SCOPE_G3 0b)")
    ax[0].set_xlabel("finder lmax (ntheta = lmax + 1)")
    ax[0].set_ylabel("area mass / M_ADM of the table")
    ax[0].set_title("(a) filled: found; open: not trapped to 0.05; x: flow not converged", fontsize=8)
    ax[1].set_xlabel("finer lmax of the pair")
    ax[1].set_ylabel("|m(lmax) - m(lmax - 4)|")
    ax[1].set_title("(b) step to the next grid", fontsize=8)
    for x in ax:
        x.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_grid.png"), dpi=150)
    print("wrote", os.path.join(a.out, "fig_grid.png"))


if __name__ == "__main__":
    main()
