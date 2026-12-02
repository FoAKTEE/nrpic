#!/usr/bin/env python3
"""Lead's independent check (batch 56) of the first-crossing brackets of the Newtonian controls N-P0, NB, N2.

    crossing_check.py --run DIR --box L --n N --out FILE.json [--tmin T] [--label X] [--fig FIG.png]

Written without importing a2_crossing.py or a2_invariant.py. The Lagrangian lattice index of every particle is fixed
from its position in snapshot 0 (nearest site of the lattice of spacing h = L/n, shifted by the median offset); for each
later snapshot (time >= tmin) the particles are put back on that lattice and two crossing measures are formed:
  (a) min over the lattice of the forward separation of z-neighbours, (x(q + h e_z) - x(q))_z / h (and x, y alike);
  (b) min over the lattice of J = det of the forward-difference matrix of q -> x (the cell q, q + h e_k).
Periodic separations are unwrapped. Times are the snapshot times (eta of the Newtonian deck, a = (1 + eta/2)^2),
converted to t/t_H = (a/6)^1.5. A shell crossing is (a) <= 0 or (b) <= 0.
"""
import argparse
import glob
import json
import os

import numpy as np


def read_snapshot(path):
    with open(path, "rb") as f:
        f.read(8)
        time = float(np.frombuffer(f.read(8), dtype="<f8")[0])
        n = int(np.frombuffer(f.read(8), dtype="<i8")[0])
        f.read(8)
        rec = np.frombuffer(f.read(56 * n), dtype="<f8").reshape(n, 7)
        tag = np.frombuffer(f.read(4 * n), dtype="<i4")
    return time, rec[:, 0:3].copy(), tag.copy()


def t_over_tH(eta):
    a = (1.0 + eta / 2.0) ** 2
    return (a / 6.0) ** 1.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--box", type=float, required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--tmin", type=float, default=0.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--fig", default="")
    a = ap.parse_args()
    files = sorted(glob.glob(os.path.join(a.run, "*.part.*.bin")))
    L, n = a.box, a.n
    h = L / n
    t0, x0, tag0 = read_snapshot(files[0])
    off = np.array([np.median(np.mod(x0[:, d] + L / 2, h)) for d in range(3)])
    idx = np.rint((x0 + L / 2 - off) / h).astype(np.int64) % n
    lin = idx[:, 0] + n * (idx[:, 1] + n * idx[:, 2])
    assert len(np.unique(lin)) == n ** 3, "lattice not one-to-one"
    site_of_tag = dict()
    order0 = np.argsort(tag0)
    tags_sorted = tag0[order0]
    lin_sorted = lin[order0]
    rows = []
    for fpath in files:
        t, x, tag = read_snapshot(fpath)
        if t < a.tmin - 1e-12:
            continue
        pos = np.searchsorted(tags_sorted, tag)
        assert np.all(tags_sorted[pos] == tag), "tag set changed"
        site = lin_sorted[pos]
        grid = np.empty((n * n * n, 3))
        grid[site] = x
        g = grid.reshape(n, n, n, 3)          # index order [k][j][i] since lin = i + n (j + n k)
        g = np.transpose(g, (2, 1, 0, 3))     # -> [i][j][k]
        q = (np.indices((n, n, n)).transpose(1, 2, 3, 0) * h) - L / 2 + off
        disp = g - q
        disp -= L * np.rint(disp / L)          # unwrap displacements
        cols = []
        mins = {}
        for ax, name in enumerate("xyz"):
            dd = np.roll(disp, -1, axis=ax) - disp
            sep = (h + dd[..., ax]) / h        # forward separation along the axis in units of h
            mins[name] = float(sep.min())
            cols.append((np.eye(3)[ax] * h + dd) / h)
        M = np.stack(cols, axis=-1)            # M[..., comp, k] = d x_comp / d q_k (forward)
        J = np.linalg.det(M)
        imin = np.unravel_index(np.argmin(J), J.shape)
        rows.append(dict(t=t, t_over_tH=t_over_tH(t), min_sep=mins, min_J=float(J.min()),
                         argmin_J_site=[int(v) for v in imin]))
        print(f"{os.path.basename(fpath)} t={t:.3f} t/tH={t_over_tH(t):.4f} min sep x,y,z "
              f"{mins['x']:+.4f} {mins['y']:+.4f} {mins['z']:+.4f} min J {J.min():+.4e} at {imin}", flush=True)
    res = dict(run=os.path.abspath(a.run), box=L, n=n, lattice_offset=off.tolist(), rows=rows)
    for key in ("sep", "J"):
        prev = None
        for r in rows:
            v = min(r["min_sep"].values()) if key == "sep" else r["min_J"]
            if v <= 0:
                res[f"first_{key}_bracket_t_over_tH"] = [prev["t_over_tH"] if prev else None, r["t_over_tH"]]
                res[f"first_{key}_bracket_t"] = [prev["t"] if prev else None, r["t"]]
                break
            prev = r
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))
    if a.fig:
        import sys
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        try:
            import figstyle  # noqa: F401
            figstyle.apply() if hasattr(figstyle, "apply") else None
        except Exception:
            pass
        tt = [r["t_over_tH"] for r in rows]
        fig, ax = plt.subplots(figsize=(5.0, 3.6), constrained_layout=True)
        ax.plot(tt, [r["min_sep"]["z"] for r in rows], "o-", color="#d62728", ms=3, label=r"min forward $\Delta_z/h$")
        ax.plot(tt, [r["min_J"] for r in rows], "s-", color="#1f77b4", ms=3, label=r"min $J=\det(\partial x/\partial q)$")
        ax.axhline(0.0, color="0.4", lw=0.8)
        ax.axvline(3.716, color="0.3", ls="--", lw=0.8, label="continuum central collapse 3.716")
        ax.set_xlabel(r"$t/t_H$ (Newtonian background)")
        ax.set_ylabel("crossing measure")
        ax.set_title(f"{a.label}: lead's independent crossing check", fontsize=10)
        ax.legend(frameon=False, fontsize=8)
        fig.savefig(a.fig, dpi=130)


if __name__ == "__main__":
    main()
