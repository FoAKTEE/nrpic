#!/usr/bin/env python3
"""Reader of the D1 dumps of ga_diag.sh (batch 42, core): where Track A's guard stop
(RT2a-A, t = 48.140625, cycle 3081) starts.

Reads the double-precision bin dumps of z4c, tmunu and con of every cycle 3073..3081 and
writes
  summary.json   per cycle: non-finite counts per variable; maxima of |Theta|, |Khat|,
                 |A_ij|, |Gam^i|, E, |S_i|, |H| and minima of chi and alpha, over the
                 blocks that are non-finite in chi at the stop ("core" region), over the
                 other blocks non-finite in Khat at the stop ("ring") and over the rest;
                 location of each maximum; the blocks of the stop with their bounds
  fig_ga.png/pdf (a) the maxima per cycle in the three regions; (b) a slice y = const
                 through the first cell at the last finite cycle, log10 |Theta|, with
                 the MeshBlock outlines and the blocks non-finite at the stop marked
Usage: ga_read.py --d1 <D1 directory> --out <directory>
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic.athena_bin import read_bin  # noqa: E402

FIRST = (-0.4375, -0.4375, -1.4375)   # first non-finite cell named by the guard


def cell_centres(b):
    x1a, x1b, x2a, x2b, x3a, x3b = b["bounds"]
    n3, n2, n1 = b["data"].shape[1:]
    x1 = x1a + (np.arange(n1) + 0.5)*(x1b - x1a)/n1
    x2 = x2a + (np.arange(n2) + 0.5)*(x2b - x2a)/n2
    x3 = x3a + (np.arange(n3) + 0.5)*(x3b - x3a)/n3
    return x1, x2, x3


def load(d1, kind):
    files = sorted(glob.glob(os.path.join(d1, "bin", f"ball.{kind}.*.bin")))
    return [read_bin(f, assemble=False) for f in files]


def var(dump, name):
    i = dump["variables"].index(name)
    return np.stack([b["data"][i] for b in dump["blocks"]])   # (nblock, n3, n2, n1)


def amax(arr, sel):
    """largest finite |value| over the blocks in sel, with (block, k, j, i)."""
    a = np.abs(arr[sel])
    a = np.where(np.isfinite(a), a, -1.0)
    if a.size == 0 or a.max() < 0:
        return None, None
    idx = np.unravel_index(np.argmax(a), a.shape)
    return float(a[idx]), (int(np.flatnonzero(sel)[idx[0]]),) + tuple(int(v) for v in idx[1:])


def amin(arr, sel):
    a = np.where(np.isfinite(arr[sel]), arr[sel], np.inf)
    if a.size == 0 or not np.isfinite(a.min()):
        return None, None
    idx = np.unravel_index(np.argmin(a), a.shape)
    return float(a[idx]), (int(np.flatnonzero(sel)[idx[0]]),) + tuple(int(v) for v in idx[1:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--d1", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    z4 = load(a.d1, "z4c")
    tm = load(a.d1, "tmunu")
    co = load(a.d1, "con")
    assert len(z4) == len(tm) == len(co) and len(z4) > 1
    last = z4[-1]
    nb = len(last["blocks"])
    blocks = [{"gid": g, "level": int(b["level"]), "bounds": [float(v) for v in b["bounds"]]}
              for g, b in enumerate(last["blocks"])]
    chi_bad = ~np.isfinite(var(last, "z4c_chi")).reshape(nb, -1).all(axis=1)
    khat_bad = ~np.isfinite(var(last, "z4c_Khat")).reshape(nb, -1).all(axis=1)
    tm_bad_last = ~np.isfinite(var(tm[-1], "tmunu_E")).reshape(nb, -1).all(axis=1)
    core = chi_bad
    ring = khat_bad & ~chi_bad
    rest = ~khat_bad
    regions = {"core": core, "ring": ring, "rest": rest}
    out = {"d1": a.d1, "cycles": [], "stop": {}}
    out["stop"]["cycle"] = last["cycle"]
    out["stop"]["time"] = last["time"]
    out["stop"]["blocks_chi_nonfinite"] = [blocks[g] for g in np.flatnonzero(chi_bad)]
    out["stop"]["blocks_khat_nonfinite"] = [int(g) for g in np.flatnonzero(khat_bad)]
    out["stop"]["blocks_tmunu_E_nonfinite"] = [int(g) for g in np.flatnonzero(tm_bad_last)]
    out["stop"]["block31"] = blocks[31]
    series = {r: {} for r in regions}
    qty = ["Theta", "Khat", "A", "Gam", "E", "Si", "H", "chi_min", "alpha_min"]
    for r in regions:
        for q in qty:
            series[r][q] = []
    for dz, dt, dc in zip(z4, tm, co):
        rec = {"cycle": dz["cycle"], "time": dz["time"], "nonfinite": {}}
        for dump in (dz, dt, dc):
            for n in dump["variables"]:
                c = int((~np.isfinite(var(dump, n))).sum())
                if c:
                    rec["nonfinite"][n] = c
        th = var(dz, "z4c_Theta")
        kh = var(dz, "z4c_Khat")
        A = np.max(np.abs(np.stack([var(dz, f"z4c_A{c}") for c in
                                    ("xx", "xy", "xz", "yy", "yz", "zz")])), axis=0)
        G = np.max(np.abs(np.stack([var(dz, f"z4c_Gam{c}") for c in "xyz"])), axis=0)
        E = var(dt, "tmunu_E")
        Si = np.max(np.abs(np.stack([var(dt, f"tmunu_S{c}") for c in "xyz"])), axis=0)
        H = var(dc, "con_H")
        chi = var(dz, "z4c_chi")
        al = var(dz, "z4c_alpha")
        rec["regions"] = {}
        for r, sel in regions.items():
            rr = {}
            for q, arr in (("Theta", th), ("Khat", kh), ("A", A), ("Gam", G), ("E", E),
                           ("Si", Si), ("H", H)):
                v, loc = amax(arr, sel)
                rr[q] = [v, loc]
                series[r][q].append(np.nan if v is None else v)
            for q, arr in (("chi_min", chi), ("alpha_min", al)):
                v, loc = amin(arr, sel)
                rr[q] = [v, loc]
                series[r][q].append(np.nan if v is None else v)
            rec["regions"][r] = rr
        # values at the first cell named by the guard (block 31, interior (4,4,4))
        rec["first_cell"] = {n: float(var(d, n)[31, 4, 4, 4]) for d in (dz, dt)
                             for n in ("z4c_chi", "z4c_alpha", "z4c_Khat", "z4c_Theta",
                                       "z4c_Axx", "tmunu_E", "tmunu_Sz")
                             if n in d["variables"]}
        out["cycles"].append(rec)
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(out, f, indent=1)

    # figure
    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    figstyle.use_style()
    cyc = [r["cycle"] for r in out["cycles"]]
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.2))
    cols = figstyle.series_colors(5)
    for ax, r in zip(axs[:2], ("core", "ring")):
        for c, q in zip(cols, ("Theta", "Khat", "A", "E", "H")):
            ax.semilogy(cyc, series[r][q], "o-", color=c, label={"A": "max |A_ij|",
                        "E": "max E (source)", "H": "max |H|"}.get(q, f"max |{q}|"))
        ax.set_xlabel("cycle")
        ax.set_title(f"{r}: {int(regions[r].sum())} MeshBlocks", fontsize=10)
        ax.axvline(last["cycle"], color="0.6", lw=0.8, ls=":")
    axs[0].legend(fontsize=7, loc="upper left")
    axs[0].set_ylabel("largest finite value in the region")
    # slice y = FIRST[1] at the last finite cycle
    ax = axs[2]
    dz = z4[-2]
    th = var(dz, "z4c_Theta")
    vmin, vmax = None, None
    pieces = []
    for g, b in enumerate(dz["blocks"]):
        x1, x2, x3 = cell_centres(b)
        x1a, x1b, x2a, x2b, x3a, x3b = b["bounds"]
        if not (x2a <= FIRST[1] < x2b):
            continue
        if not (-3.0 <= x1a <= 3.0 and -3.0 <= x3a <= 3.0):
            continue
        j = int(np.argmin(np.abs(x2 - FIRST[1])))
        sl = np.log10(np.abs(th[g, :, j, :]) + 1e-30)
        pieces.append((g, b["bounds"], sl))
    allv = np.concatenate([p[2].ravel() for p in pieces])
    vmin, vmax = np.percentile(allv, 2), allv.max()
    for g, bd, sl in pieces:
        im = ax.imshow(sl, origin="lower", extent=(bd[0], bd[1], bd[4], bd[5]),
                       vmin=vmin, vmax=vmax, cmap="magma", aspect="equal")
        ec = "cyan" if chi_bad[g] else ("lime" if khat_bad[g] else "0.5")
        lw = 1.4 if khat_bad[g] else 0.4
        ax.add_patch(Rectangle((bd[0], bd[4]), bd[1] - bd[0], bd[5] - bd[4],
                               fill=False, ec=ec, lw=lw))
    ax.plot(FIRST[0], FIRST[2], "x", color="white", ms=8)
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_xlabel("x")
    ax.set_ylabel("z")
    ax.set_title(f"log10 |Theta|, y = {FIRST[1]}, cycle {dz['cycle']}\n"
                 "cyan: chi non-finite at the stop; green: Khat only", fontsize=9)
    figstyle.side_colorbar(fig, ax, im, "log10 |Theta|")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_ga"))
    # short print
    print("stop", last["cycle"], last["time"], "chi blocks", int(chi_bad.sum()),
          "Khat blocks", int(khat_bad.sum()), "tmunu E non-finite blocks", int(tm_bad_last.sum()))
    for r in out["cycles"]:
        c = r["regions"]["core"]
        print(r["cycle"], "core Theta %.3e Khat %.3e A %.3e E %.3e H %.3e chi %.3e alpha %.3e" % tuple(
            (c[q][0] if c[q][0] is not None else np.nan) for q in
            ("Theta", "Khat", "A", "E", "H", "chi_min", "alpha_min")),
            "nonfinite", sum(r["nonfinite"].values()))


if __name__ == "__main__":
    main()
