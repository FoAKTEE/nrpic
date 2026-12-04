#!/usr/bin/env python3
"""Reader of a clump-alone run (batch 76; predictions P76-3a and P76-3 in JOURNAL).

From the particle snapshots `<base>.part.NNNNN.bin` (docs/FORMATS.md: 8 bytes NRPSNAP1, float64
time, int64 N, int64 cycle, N records of 7 float64 x^i, u_i, m; then tags, species, proper time)
it computes the Lagrangian radii r10, r50, r90: coordinate radii about the mass-weighted centre
that enclose 10, 50, 90 per cent of the summed particle rest mass. From `<base>.nrpic.hst` the
particle count and the central lapse (alpha_probe, column 13); from `<base>.z4c.user.hst` the
whole-mesh H-norm2 (column 4). The relaxation reading (P76-3): least-squares slope of
r10(t)/r10(t0) over [t_fit0, t_end] and t_relax = 0.1 / |slope|; with fewer than 5 snapshots in the
window it is not computed. Writes <out>/clump_read.json and <out>/fig_clump.png (.pdf).

Usage: read_clump.py <run dir with the outputs> <out dir> [--base clump] [--t-fit0 200]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle  # noqa: E402


def read_snap(path):
    with open(path, "rb") as f:
        magic = f.read(8)
        if magic != b"NRPSNAP1":
            raise ValueError(f"{path}: magic {magic!r}")
        t = np.frombuffer(f.read(8), "<f8")[0]
        n, cyc = np.frombuffer(f.read(16), "<i8")
        rec = np.frombuffer(f.read(int(n) * 56), "<f8").reshape(int(n), 7)
    return float(t), int(cyc), rec


def lagrangian(rec, fracs=(0.1, 0.5, 0.9)):
    x, m = rec[:, 0:3], rec[:, 6]
    c = (x * m[:, None]).sum(0) / m.sum()
    r = np.sqrt(((x - c) ** 2).sum(1))
    o = np.argsort(r)
    cm = np.cumsum(m[o]) / m.sum()
    return c, [float(np.interp(f, cm, r[o])) for f in fracs], r[o], cm


def read_hst(path):
    rows = [ln.split() for ln in open(path) if ln.strip() and not ln.startswith("#")]
    return np.array(rows, float) if rows else np.zeros((0, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("out")
    ap.add_argument("--base", default="clump")
    ap.add_argument("--t-fit0", type=float, default=200.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    snaps = sorted(glob.glob(os.path.join(a.run, f"{a.base}.part.*.bin")))
    ts, rad, cen, prof0 = [], [], [], None
    for s in snaps:
        t, _, rec = read_snap(s)
        c, rr, r_sorted, cm = lagrangian(rec)
        ts.append(t); rad.append(rr); cen.append(c.tolist())
        if prof0 is None:
            prof0 = (r_sorted, cm, int(rec.shape[0]), float(rec[:, 6].sum()))
    ts, rad = np.array(ts), np.array(rad)
    nh = read_hst(os.path.join(a.run, f"{a.base}.nrpic.hst"))
    zh = read_hst(os.path.join(a.run, f"{a.base}.z4c.user.hst"))
    res = {"run": os.path.abspath(a.run), "snapshots": len(snaps),
           "t": ts.tolist(), "r10_r50_r90": rad.tolist(), "centre": cen}
    if prof0:
        res["N0"], res["sum_m0"] = prof0[2], prof0[3]
    if nh.shape[0]:
        res["np_first_last"] = [int(nh[0, 2]), int(nh[-1, 2])]
        res["alpha_probe_first_last_min_max"] = [float(nh[0, 12]), float(nh[-1, 12]),
                                                 float(nh[:, 12].min()), float(nh[:, 12].max())]
        res["t_hst_last"] = float(nh[-1, 0])
        res["finite"] = bool(np.all(np.isfinite(nh)))
    if zh.shape[0]:
        res["Hnorm2_first_last_max"] = [float(zh[0, 3]), float(zh[-1, 3]), float(zh[:, 3].max())]
    k = ts >= a.t_fit0
    if k.sum() >= 5:
        y = rad[k, 0] / rad[0, 0]
        A = np.vstack([ts[k], np.ones(k.sum())]).T
        coef, resid, *_ = np.linalg.lstsq(A, y, rcond=None)
        dof = max(k.sum() - 2, 1)
        s2 = float(resid[0]) / dof if resid.size else float(np.var(y - A @ coef))
        cov = s2 * np.linalg.inv(A.T @ A)
        slope, sig = float(coef[0]), float(np.sqrt(cov[0, 0]))
        res["r10_slope_per_M"], res["r10_slope_sigma"] = slope, sig
        res["t_relax_r10"] = 0.1 / abs(slope) if abs(slope) > 2 * sig else None
        res["t_relax_r10_lower_bound"] = 0.1 / (abs(slope) + 2 * sig)
    json.dump(res, open(os.path.join(a.out, "clump_read.json"), "w"), indent=1)

    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))
    if prof0:
        ax[0].plot(prof0[0], prof0[1], lw=1.2, label=f"t = {ts[0]:g}, N = {prof0[2]}")
        for f in (0.1, 0.5, 0.9):
            ax[0].axhline(f, lw=0.5, ls=":", color="0.5")
    ax[0].set_xlabel("coordinate radius about centre [M]")
    ax[0].set_ylabel("enclosed rest-mass fraction")
    ax[0].legend(fontsize=7)
    for j, lab in enumerate(("r10", "r50", "r90")):
        ax[1].plot(ts, rad[:, j] / rad[0, j], "o-", ms=2.5, lw=0.8, label=lab)
    ax[1].set_xlabel("t [M]"); ax[1].set_ylabel("r(t) / r(t0)"); ax[1].legend(fontsize=7)
    if zh.shape[0]:
        ax[2].semilogy(zh[:, 0], zh[:, 3], lw=1.0, label="H-norm2")
    if nh.shape[0]:
        ax2 = ax[2].twinx()
        ax2.plot(nh[:, 0], nh[:, 12], color="C3", lw=1.0, label="central lapse")
        ax2.set_ylabel("alpha_probe")
    ax[2].set_xlabel("t [M]"); ax[2].set_ylabel("H-norm2"); ax[2].legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_clump.{ext}"), dpi=150)
    print(json.dumps({k2: v for k2, v in res.items() if k2 not in ("t", "r10_r50_r90", "centre")}, indent=1))


if __name__ == "__main__":
    main()
