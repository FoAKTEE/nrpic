#!/usr/bin/env python3
"""Pixel reading of the 68 per cent band of P1's one-point figures (paper B = arXiv:2512.14649,
figure files of its source, rendered by pdftoppm into the run directory; nothing of them committed).

For each requested panel of a stacked contour figure: find the axes frame (long dark lines), the
major ticks on the left axis (inward dark segments), map pixel rows to values with the tick labels
given on the command line, and measure the half-width of the darkest band at a column a few pixels
inside the right axis. Prints the readings; writes bands.json and a figure of the measured columns.
The result is a reading of a published figure: approximate (line widths, antialiasing).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
SRC = "/data/haiyangw/nrpic/kb-data/raw/arxiv/2512.14649/v2/src"


def render(pdf, out, dpi):
    base = os.path.join(out, os.path.splitext(os.path.basename(pdf))[0])
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", pdf, base], check=True)
    import matplotlib.image as mpimg
    return mpimg.imread(base + ".png")[..., :3]


def dark(img, thr=0.25):
    return img.max(axis=2) < thr


def frames(img):
    """Axes rectangles: rows/columns with long runs of dark pixels."""
    d = dark(img)
    H, W = d.shape
    colsum = d.sum(axis=0)
    xs = np.where(colsum > 0.5 * H * 0.8)[0]
    # left and right frame columns: first and last clusters
    xl, xr = xs.min(), xs.max()
    rowsum = d[:, xl + 5:xr - 5].sum(axis=1)
    ys = np.where(rowsum > 0.9 * (xr - xl - 10))[0]
    # cluster rows
    groups = np.split(ys, np.where(np.diff(ys) > 3)[0] + 1)
    yb = [int(g.mean()) for g in groups]
    return int(xl), int(xr), yb


def ticks(img, xl, y0, y1):
    """Rows of the outward ticks left of the left axis between frame rows y0 < y1."""
    d = dark(img)
    rows, lens = [], []
    for y in range(y0 + 3, y1 - 2):
        run = 0
        x = xl - 1
        while x > xl - 80 and d[y, x]:
            run += 1
            x -= 1
        if run >= 4:
            rows.append(y)
            lens.append(run)
    rows, lens = np.array(rows), np.array(lens)
    if rows.size == 0:
        return rows, lens
    groups = np.split(np.arange(rows.size), np.where(np.diff(rows) > 2)[0] + 1)
    r = np.array([rows[g].mean() for g in groups])
    ln = np.array([lens[g].max() for g in groups])
    return r, ln


def xticks(img, xl, xr, ybot):
    """Columns of the inward ticks above the bottom frame row ybot (the N = 0 tick lies on the
    left frame line; the group on the right frame line is dropped)."""
    d = dark(img)
    cols = np.where(d[ybot - 16:ybot - 6, xl:xr + 1].sum(axis=0) >= 5)[0] + xl
    groups = np.split(cols, np.where(np.diff(cols) > 2)[0] + 1)
    c = [g.mean() for g in groups if g.size]
    return np.array([x for x in c if abs(x - xr) > 6])


def band_edges(img, x, y0, y1, yc, which):
    """Rows of the band edges in column x around row yc: '68' darkest shade, '100' any non-white."""
    col = img[y0 + 4:y1 - 3, x, :]
    ic = int(round(yc)) - (y0 + 4)
    if which == "68":
        ref = col[ic]
        inside = np.sqrt(((col - ref) ** 2).sum(axis=1)) < 0.06
    else:
        inside = np.sqrt(((col - 1.0) ** 2).sum(axis=1)) > 0.03
    lo = ic
    while lo > 0 and inside[lo - 1]:
        lo -= 1
    hi = ic
    while hi < inside.size - 1 and inside[hi + 1]:
        hi += 1
    return lo + y0 + 4 - 0.5, hi + y0 + 4 + 0.5, col[ic].tolist()


SR = "256quad_back__Contrastfields.pdf"
USR = "256usr_back__Contrastfields.pdf"
XT = {SR: list(range(0, 8)), USR: [0, 2, 4, 6, 8]}
JOBS = [
    # file, panel (0 = top), y tick values bottom to top, scale, label, [(N or None = end, band)]
    (SR, 0, [-6, -4, -2, 0, 2, 4, 6], 1e-6, "SR dphi/phi_b", [(None, "68"), (None, "100")]),
    (SR, 1, [-4, -2, 0, 2, 4, 6], 1e-4, "SR dPi/Pi_b", [(1.0, "68"), (2.0, "68"), (3.0, "68"),
                                                        (3.5, "68")]),
    (SR, 2, [-6, -4, -2, 0, 2, 4, 6], 1e-6, "SR dK/K_b", [(None, "68")]),
    (SR, 3, [-6, -4, -2, 0, 2, 4, 6], 1e-4, "SR R^NR", [(None, "68"), (None, "100")]),
    (USR, 0, [-1.2, -0.8, -0.4, 0, 0.4, 0.8, 1.2], 1e-4, "USR dphi/phi_b",
     [(1.73, "68"), (1.97, "68"), (2.0, "68"), (2.21, "68"), (2.3, "68")]),
    (USR, 1, [-3, -2, -1, 0, 1, 2, 3, 4], 1e-1, "USR dPi/Pi_b", [(None, "68")]),
    (USR, 2, [-4, -3, -2, -1, 0, 1, 2, 3, 4], 1e-6, "USR dK/K_b",
     [(1.49, "68"), (1.55, "68"), (1.73, "68"), (1.8, "68")]),
    (USR, 3, [-2.4, -1.6, -0.8, 0, 0.8, 1.6, 2.4], 1e1, "USR R^NR", [(None, "68"), (None, "100")]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--dpi", type=int, default=400)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    res = {}
    imgs = {}
    for fn, k, tv, scale, lab, reads in JOBS:
        if fn not in imgs:
            imgs[fn] = render(os.path.join(SRC, fn), args.out, args.dpi)
        img = imgs[fn]
        xl, xr, yb = frames(img)
        xt = xticks(img, xl, xr, yb[-1])
        out = {"frame": [xl, xr], "rows": yb, "xticks": xt.tolist(), "reads": []}
        if len(xt) != len(XT[fn]):
            out["note"] = "x ticks %d, expected %d" % (len(xt), len(XT[fn]))
            print(lab, out["note"])
            res[lab] = out
            continue
        ax = np.polyfit(np.array(XT[fn], float), xt, 1)
        y0, y1 = yb[k], yb[k + 1]
        r, ln = ticks(img, xl, y0, y1)
        if len(r) != len(tv):
            out["note"] = "y ticks %d, expected %d" % (len(r), len(tv))
            print(lab, out["note"])
            res[lab] = out
            continue
        rows = np.sort(r)[::-1]
        A = np.polyfit(rows, np.array(tv, float), 1)
        yzero = np.polyval(np.polyfit(np.array(tv, float), rows, 1), 0.0)
        for N, which in reads:
            x = xr - 10 if N is None else int(round(np.polyval(ax, N)))
            lo, hi, rgb = band_edges(img, x, y0, y1, yzero, which)
            top, bot = np.polyval(A, lo) * scale, np.polyval(A, hi) * scale
            Nx = (x - ax[1]) / ax[0]
            d = {"N": float(Nx), "band": which, "top": float(top), "bottom": float(bot),
                 "half_width": float(0.5 * (top - bot)), "rgb_centre": rgb}
            out["reads"].append(d)
            print("%-16s N=%5.2f %3s band [%.4g, %.4g] half-width %.4g" %
                  (lab, Nx, which, bot, top, d["half_width"]))
        res[lab] = out
    with open(os.path.join(args.out, "bands.json"), "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
