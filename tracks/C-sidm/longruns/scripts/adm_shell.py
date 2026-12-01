#!/usr/bin/env python3
"""Offline ADM mass of an AthenaK slice from a mesh dump of the ADM variables (batch 46; the route
core described in tracks/core/outbox/20261129T091500Z__to-C-sidm__adm-mass-on-spheres-on-the-source-list.md;
ruling 0056 item 4, SCOPE_G3 0b S9). Analysis of AthenaK output only.

    python3 adm_shell.py --out DIR --dump LABEL=FILE [--dump LABEL=FILE ...] [--radii 25 50 100 200]
                         [--width 0.25]

FILE a `bin` dump with `output<n>/variable = adm` (adm_gxx .. adm_gzz, adm_psi4; double precision),
read with python/nrpic/athena_bin.py. AthenaK stores leaf MeshBlocks only, so the cells of all
blocks tile the domain once. Two estimators per radius R, each averaged over a shell with the
weight w(r) = cos^2(pi (r - R) / (2 a R)) / (a R) on |r - R| < a R (integral of w dr = 1, a = width):

  M_ADM(R) = (1/16 pi) sum_cells w(r) (d_j g_ij - d_i g_jj) n^i dV          (flat-index ADM flux;
             the shell turns the surface integral into a volume sum: int dV w F.n = int dr w oint F.n dA)
  M_psi(R) = sum_cells w(r) / (4 pi r^2) * 2 r (psi - 1) dV,  psi = psi4^(1/4)   (monopole of the
             conformal factor; equals M exactly for psi = 1 + M/2r)

Derivatives: second-order centred differences inside each block (numpy.gradient, second-order
one-sided at block edges). Both carry O(M^2/R) and gauge terms at finite R in an evolved slice;
agreement over R is the check. Both are divided by the discrete shell norm sum w/(4 pi r^2) dV
(1 for a perfect quadrature), and M_inf = 2 M(R_last) - M(R_last / 2) removes the 1/R term when the
last two radii differ by a factor 2. Self-test (--selftest): psi = 1 + M/2r, g_ij = psi^4 delta_ij on
a synthetic tiling must give M_psi = M and M_ADM = M (1 + M/2R)^3 (the flat-index flux of this metric
at radius R) within 1e-3 at R >= 50. Writes DIR/adm_shell.json and
DIR/fig_adm_shell.png. Numbers only; verdicts in the journal.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "python"))

G = ["adm_gxx", "adm_gxy", "adm_gxz", "adm_gyy", "adm_gyz", "adm_gzz"]
IDX = {(0, 0): 0, (0, 1): 1, (0, 2): 2, (1, 1): 3, (1, 2): 4, (2, 2): 5}


def gidx(i, j):
    return IDX[(min(i, j), max(i, j))]


def weight(r, R, a):
    x = (r - R) / (a * R)
    w = np.where(np.abs(x) < 1.0, np.cos(0.5 * math.pi * x) ** 2 / (a * R), 0.0)
    return w


def block_terms(bounds, g, psi4, radii, a):
    """g: (6, n3, n2, n1) metric components; returns per-radius (adm flux sum, psi sum, volume)."""
    x1min, x1max, x2min, x2max, x3min, x3max = bounds
    n3, n2, n1 = psi4.shape
    dx = [(x1max - x1min) / n1, (x2max - x2min) / n2, (x3max - x3min) / n3]
    x = x1min + (np.arange(n1) + 0.5) * dx[0]
    y = x2min + (np.arange(n2) + 0.5) * dx[1]
    z = x3min + (np.arange(n3) + 0.5) * dx[2]
    Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
    r = np.sqrt(X * X + Y * Y + Z * Z)
    rmax = max(radii) * (1 + a)
    rmin = min(radii) * (1 - a)
    if r.max() < rmin or r.min() > rmax:
        return None
    dV = dx[0] * dx[1] * dx[2]
    # d/dx^k of each component: axis order (k, j, i) -> x is axis 2, y axis 1, z axis 0
    ax = {0: 2, 1: 1, 2: 0}
    dg = np.empty((6, 3) + psi4.shape)
    for c in range(6):
        for k in range(3):
            dg[c, k] = np.gradient(g[c], dx[k], axis=ax[k], edge_order=2) if psi4.shape[ax[k]] > 2 else 0.0
    n = [X / np.maximum(r, 1e-30), Y / np.maximum(r, 1e-30), Z / np.maximum(r, 1e-30)]
    F = np.zeros(psi4.shape)
    for i in range(3):
        Fi = np.zeros(psi4.shape)
        for j in range(3):
            Fi += dg[gidx(i, j), j] - dg[gidx(j, j), i]
        F += Fi * n[i]
    psi = np.abs(psi4) ** 0.25
    out = []
    for R in radii:
        w = weight(r, R, a)
        sadm = float(np.sum(w * F) * dV)
        spsi = float(np.sum(w / (4 * math.pi * r * r) * 2 * r * (psi - 1.0)) * dV)
        sw = float(np.sum(w / (4 * math.pi * r * r)) * dV)   # = 1 for a full tiling of the shell
        out.append((sadm, spsi, sw))
    return out


def shell_masses(blocks, radii, a):
    acc = np.zeros((len(radii), 3))
    nb = 0
    for b in blocks:
        res = block_terms(b["bounds"], b["g"], b["psi4"], radii, a)
        if res is None:
            continue
        nb += 1
        acc += np.array(res)
    sw = acc[:, 2]
    madm = acc[:, 0] / (16 * math.pi) / sw
    mpsi = acc[:, 1] / sw
    return madm, mpsi, sw, nb


def m_inf(radii, m):
    if len(radii) >= 2 and abs(radii[-1] - 2 * radii[-2]) < 1e-9:
        return float(2 * m[-1] - m[-2])
    return None


def blocks_from_dump(path):
    from nrpic.athena_bin import read_bin
    d = read_bin(path, assemble=False)
    names = d["variables"]
    ig = [names.index(v) for v in G]
    ip = names.index("adm_psi4")
    out = []
    for b in d["blocks"]:
        data = b["data"].astype(np.float64)
        out.append({"bounds": b["bounds"], "g": data[ig], "psi4": data[ip], "level": b["level"]})
    return d, out


def synthetic(M, L=512.0, nroot=64, nb=16):
    """Uniform root mesh of nroot^3 cells in blocks of nb^3 plus two nested refined cubes."""
    blocks = []

    def add_level(lo, hi, ncell):
        h = (hi - lo) / ncell
        nblk = ncell // nb
        for kb in range(nblk):
            for jb in range(nblk):
                for ib in range(nblk):
                    b = (lo + ib * nb * h, lo + (ib + 1) * nb * h, lo + jb * nb * h, lo + (jb + 1) * nb * h,
                         lo + kb * nb * h, lo + (kb + 1) * nb * h)
                    yield b, h

    for b, h in add_level(-L, L, nroot):
        n1 = nb
        x = b[0] + (np.arange(n1) + 0.5) * h
        y = b[2] + (np.arange(n1) + 0.5) * h
        z = b[4] + (np.arange(n1) + 0.5) * h
        Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
        r = np.sqrt(X * X + Y * Y + Z * Z)
        psi = 1.0 + M / (2.0 * np.maximum(r, 1e-3))
        p4 = psi ** 4
        g = np.zeros((6,) + p4.shape)
        g[0] = g[3] = g[5] = p4
        blocks.append({"bounds": b, "g": g, "psi4": p4, "level": 0})
    return blocks


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dump", action="append", default=[], help="LABEL=FILE")
    ap.add_argument("--radii", type=float, nargs="+", default=[25.0, 50.0, 100.0, 200.0])
    ap.add_argument("--width", type=float, default=0.25)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {"radii": a.radii, "width": a.width, "cases": {}}
    if a.selftest:
        bl = synthetic(1.0, L=512.0, nroot=128, nb=16)
        madm, mpsi, sw, nb = shell_masses(bl, a.radii, a.width)
        exact = [(1 + 0.5 / R) ** 3 for R in a.radii]
        res["cases"]["selftest_M1"] = {"M_adm": madm.tolist(), "M_psi": mpsi.tolist(), "shell_norm": sw.tolist(),
                                       "blocks": nb, "time": 0.0, "M_adm_exact": exact,
                                       "M_adm_inf": m_inf(a.radii, madm), "M_psi_inf": m_inf(a.radii, mpsi)}
        print("  exact flux M(1+M/2R)^3:", np.round(exact, 5))
        print("selftest M=1 (uniform 8 M cells): M_adm", np.round(madm, 5), "M_psi", np.round(mpsi, 5),
              "norm", np.round(sw, 4))
    for item in a.dump:
        lab, path = item.split("=", 1)
        d, bl = blocks_from_dump(path)
        madm, mpsi, sw, nb = shell_masses(bl, a.radii, a.width)
        res["cases"][lab] = {"file": path, "time": float(d["time"]), "cycle": int(d["cycle"]),
                             "M_adm": madm.tolist(), "M_psi": mpsi.tolist(), "shell_norm": sw.tolist(),
                             "blocks": nb, "M_adm_inf": m_inf(a.radii, madm), "M_psi_inf": m_inf(a.radii, mpsi)}
        print(f"{lab} t = {float(d['time']):.4f}: M_adm", np.round(madm, 5), "M_psi", np.round(mpsi, 5),
              "norm", np.round(sw, 4))
    with open(os.path.join(a.out, "adm_shell.json"), "w") as f:
        json.dump(res, f, indent=1)
    try:
        sys.path.insert(0, os.path.join(WT, "python"))
        from nrpic import figstyle  # noqa: F401
        figstyle.apply() if hasattr(figstyle, "apply") else None
    except Exception:
        pass
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5.0, 3.6))
    for k, (lab, c) in enumerate(res["cases"].items()):
        col = ["#1f4e9c", "#c0392b", "#d4a017", "#555555"][k % 4]
        ax.plot(a.radii, c["M_adm"], "o-", color=col, label=f"{lab}: ADM flux")
        ax.plot(a.radii, c["M_psi"], "s--", color=col, mfc="none", label=f"{lab}: monopole of psi")
    ax.axhline(1.0, color="k", lw=0.6)
    ax.set_xscale("log")
    ax.set_xlabel("shell radius R [M]")
    ax.set_ylabel("mass in the shell [M_ADM of the table]")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_adm_shell.png"), dpi=150)
    print("wrote", os.path.join(a.out, "adm_shell.json"))


if __name__ == "__main__":
    main()
