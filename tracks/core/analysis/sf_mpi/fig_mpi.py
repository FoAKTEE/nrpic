#!/usr/bin/env python3
"""Figures of the tests of the scalar field on several MPI ranks, from the output
directories of t_mpi.py (summary.json and the dumps of the cases).

    fig_mpi.py OUT [--bytes DIR] [--more DIR] [--yard DIR] [--timing DIR]

Each directory is the output of one registered run of t_mpi.py; a figure is made for every
directory given.  Exact zeros are drawn at the floor of the axis with open symbols.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, HERE)
from nrpic import figstyle as fs   # noqa: E402
import matplotlib.pyplot as plt    # noqa: E402
import t_mpi as T                  # noqa: E402

FLOOR = 1e-18


def floor_plot(ax, x, y, color, label, marker="o"):
    """values on a logarithmic axis; zeros at the floor with open symbols"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    nz = y > 0
    ax.plot(x[nz], y[nz], ls="none", marker=marker, color=color, label=label)
    ax.plot(x[~nz], np.full((~nz).sum(), FLOOR), ls="none", marker=marker, mfc="none", color=color)


def fig_bytes(d, out):
    s = json.load(open(os.path.join(d, "summary.json")))["bytes"]
    bases = sorted(s["numbers"])
    fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.3))
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.30, top=0.93, wspace=0.28)
    x = np.arange(len(bases))
    # left: fields after 50 steps, 4 ranks against the legacy one-rank run; and the number of
    # files that differ between N ranks and one rank with box_sums = ordered
    fin = [s["numbers"][b]["final_max_rel_diff_fields"] for b in bases]
    sl = [s["numbers"][b]["slice_max_abs_diff_fields"] for b in bases]
    floor_plot(axs[0], x - 0.12, fin, fs.PAL["red"], "after 50 steps (over rms)")
    floor_plot(axs[0], x + 0.12, sl, fs.PAL["blue"], "initial slice (absolute)", marker="s")
    ndiff = []
    for b in bases:
        n = 0
        for k, v in s["checks"].items():
            if k.startswith(b + ":") and "box_sums = ordered" in k and not v:
                n += 1
        ndiff.append(n)
    for xi, n in zip(x, ndiff):
        axs[0].text(xi, 3e-18, "=" if n == 0 else "%d!" % n, ha="center", va="bottom", fontsize=8)
    axs[0].set_yscale("log")
    axs[0].set_ylim(FLOOR/3, 1e-6)
    axs[0].axhline(FLOOR, **fs.MASK_LINE)
    axs[0].set_xticks(x)
    axs[0].set_xticklabels([b.replace("L", " L") for b in bases], rotation=60, ha="right", fontsize=7)
    axs[0].set_ylabel("4 ranks $-$ one rank (legacy sums), largest field difference")
    axs[0].legend(loc="upper left", fontsize=7)
    # right: history columns
    for h, col, mk, dx in ((".sf.hst", fs.PAL["blue"], "o", -0.12), (".sf.con.hst", fs.PAL["green"], "s", 0.12)):
        y = []
        for b in bases:
            r = s["numbers"][b].get("hist_legacy_vs_4_ranks" + h, {})
            y.append(r.get("max_rel", np.nan))
        floor_plot(axs[1], x + dx, np.nan_to_num(y, nan=0.0), col, h[1:], marker=mk)
    axs[1].set_yscale("log")
    axs[1].set_ylim(FLOOR/3, 10.0)
    axs[1].axhline(FLOOR, **fs.MASK_LINE)
    axs[1].axhline(1e-12, **fs.GUIDE)
    axs[1].set_xticks(x)
    axs[1].set_xticklabels([b.replace("L", " L") for b in bases], rotation=60, ha="right", fontsize=7)
    axs[1].set_ylabel("history columns, largest relative difference")
    axs[1].legend(loc="upper left", fontsize=7)
    return fs.save(fig, os.path.join(out, "fig_bytes"))


def fig_map(d, out, base="sr32L1"):
    """mid-plane of phi - <phi> after 50 steps on 4 ranks, its difference to one rank with
    box_sums = ordered and to the legacy one-rank run; MeshBlock faces dotted"""
    def last(tag):
        c = sorted(glob.glob(os.path.join(d, "%s_%s" % (base, tag), "*.dump")))
        return T.read_dump(c[-1])[0] if c else None
    a, o, l = last("m4"), last("m1o"), last("s1l")
    if a is None or o is None or l is None:
        return []
    n = a["phi"].shape[0]
    k = n//2
    fig, axs = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.9))
    fig.subplots_adjust(left=0.06, right=0.95, bottom=0.14, top=0.90, wspace=0.42)
    sc = np.std(a["phi"])
    panels = [((a["phi"][k] - a["phi"].mean())/sc, r"$(\phi-\langle\phi\rangle)/\mathrm{rms}$, 4 ranks", "RdBu_r"),
              ((a["phi"][k] - o["phi"][k])/sc, "4 ranks $-$ one rank (ordered sums)", "RdBu_r"),
              ((a["phi"][k] - l["phi"][k])/sc, "4 ranks $-$ one rank (legacy sums)", "RdBu_r")]
    for ax, (img, title, cm) in zip(axs, panels):
        v = np.max(np.abs(img))
        im = ax.imshow(img, origin="lower", cmap=cm, vmin=-v if v > 0 else -1, vmax=v if v > 0 else 1,
                       extent=(0, n, 0, n))
        for e in range(16, n, 16):
            ax.axhline(e, color="k", lw=0.5, ls=":")
            ax.axvline(e, color="k", lw=0.5, ls=":")
        ax.set_title(title + ("\n(max %.1e)" % v), fontsize=8)
        ax.set_xlabel("cell $i$")
        fs.side_colorbar(fig, ax, im, "")
    axs[0].set_ylabel("cell $j$")
    return fs.save(fig, os.path.join(out, "fig_map_" + base))


def fig_yard(d, out):
    s = json.load(open(os.path.join(d, "summary.json")))["yard"]
    bases = sorted(s["numbers"])
    fig, axs = plt.subplots(1, len(bases), figsize=(fs.FULL_WIDTH, 3.0), squeeze=False)
    fig.subplots_adjust(left=0.08, right=0.985, bottom=0.2, top=0.9, wspace=0.3)
    for ax, b in zip(axs[0], bases):
        rows = [r for r in s["numbers"][b]["rows"] if r[0].endswith("00002.dump")]
        x = np.arange(len(rows))
        floor_plot(ax, x - 0.2, [r[3] for r in rows], fs.PAL["blue"], "Y1: step $(1+10^{-12})$", marker="s")
        floor_plot(ax, x, [r[4] for r in rows], fs.PAL["green"], "Y2: no contraction", marker="^")
        floor_plot(ax, x + 0.2, [r[2] for r in rows], fs.PAL["red"], "D: 4 ranks")
        ax.set_yscale("log")
        ax.set_ylim(FLOOR/3, 1e-4)
        ax.axhline(FLOOR, **fs.MASK_LINE)
        ax.set_xticks(x)
        ax.set_xticklabels([r[1] for r in rows], rotation=60, ha="right", fontsize=7)
        ax.set_title(b.replace("L", " L") + ", after 50 steps", fontsize=8)
    axs[0][0].set_ylabel("difference to the legacy one-rank run / rms")
    axs[0][0].legend(loc="upper left", fontsize=6)
    return fs.save(fig, os.path.join(out, "fig_yard"))


def fig_draws(d, out):
    s = json.load(open(os.path.join(d, "summary.json")))["draws"]["numbers"]
    fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 2.9), sharey=True)
    fig.subplots_adjust(left=0.1, right=0.985, bottom=0.17, top=0.9, wspace=0.08)
    for ax, draws in zip(axs, ("pair", "independent")):
        a1 = np.array(s[draws + "_m1_signed_M_all"])
        a4 = np.array(s[draws + "_m4_signed_M_all"])
        for c, (col, lab) in enumerate(zip((fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"]), "xyz")):
            ax.plot(a1[:, 0], a1[:, 1 + c], color=col, label=r"$\langle M_%s\rangle$, one rank" % lab)
            ax.plot(a4[::5, 0], a4[::5, 1 + c], ls="none", marker="o", mfc="none", color=col,
                    label="4 ranks" if c == 0 else None)
        ax.set_title("noise_draws = " + draws, fontsize=8)
        ax.set_xlabel("$t$")
        ax.axhline(0.0, **fs.MASK_LINE)
    axs[0].set_ylabel("signed box mean of the momentum constraint")
    axs[0].legend(loc="best", fontsize=6)
    return fs.save(fig, os.path.join(out, "fig_draws"))


def fig_pair(d, out):
    def lastphi(name):
        c = sorted(glob.glob(os.path.join(d, name, "*.dump")))
        return T.read_dump(c[-1])[0]["phi"] if c else None
    p1, m1, p4, m4 = (lastphi("pair_%s_%s" % (a, b)) for b in ("m1", "m4") for a in ("p", "m"))
    if p1 is None or p4 is None:
        return []
    o1, o4 = 0.5*(p1 - m1), 0.5*(p4 - m4)
    n = o1.shape[0]
    k = n//2
    fig, axs = plt.subplots(1, 2, figsize=(fs.COLUMN_WIDTH*1.5, 2.9))
    fig.subplots_adjust(left=0.1, right=0.9, bottom=0.15, top=0.88, wspace=0.5)
    for ax, img, title in ((axs[0], o4[k]/np.std(o4), "odd part of $\\phi$ / rms, 4 ranks"),
                           (axs[1], (o4[k] - o1[k])/np.std(o4), "4 ranks $-$ one rank")):
        v = np.max(np.abs(img))
        im = ax.imshow(img, origin="lower", cmap="RdBu_r", vmin=-v if v > 0 else -1, vmax=v if v > 0 else 1,
                       extent=(0, n, 0, n))
        for e in range(16, n, 16):
            ax.axhline(e, color="k", lw=0.5, ls=":")
            ax.axvline(e, color="k", lw=0.5, ls=":")
        ax.set_title(title + ("\n(max %.1e)" % v), fontsize=8)
        fs.side_colorbar(fig, ax, im, "")
    return fs.save(fig, os.path.join(out, "fig_pair"))


def fig_timing(d, out):
    s = json.load(open(os.path.join(d, "summary.json")))["timing"]
    nr = [1, 2, 4, 6, 8]
    sec = [s["numbers"][str(n)]["seconds"] for n in nr]
    pinned = [s["numbers"][str(n)]["pinned"] for n in nr]
    fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 2.9))
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.17, top=0.93, wspace=0.28)
    ok = [not p for p in pinned]
    axs[0].plot(np.array(nr)[ok], np.array(sec)[ok], marker="o", color=fs.PAL["blue"], label="one core per rank")
    if any(pinned):
        axs[0].plot(np.array(nr)[pinned], np.array(sec)[pinned], ls="none", marker="o", mfc="none",
                    color=fs.PAL["blue"], label="8 ranks on 6 cores")
    axs[0].plot(nr, sec[0]/np.array(nr), **fs.GUIDE)
    axs[0].set_xscale("log", base=2)
    axs[0].set_yscale("log")
    axs[0].set_xlabel("MPI ranks")
    axs[0].set_ylabel("wall time of the run [s]")
    axs[0].legend(loc="best", fontsize=7)
    sp = sec[0]/np.array(sec)
    axs[1].plot(np.array(nr)[ok], sp[ok], marker="o", color=fs.PAL["red"])
    if any(pinned):
        axs[1].plot(np.array(nr)[pinned], sp[pinned], ls="none", marker="o", mfc="none", color=fs.PAL["red"])
    axs[1].plot(nr, nr, **fs.GUIDE)
    axs[1].set_xlabel("MPI ranks")
    axs[1].set_ylabel("speed-up against one rank")
    return fs.save(fig, os.path.join(out, "fig_timing"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--bytes", default="")
    ap.add_argument("--more", default="")
    ap.add_argument("--yard", default="")
    ap.add_argument("--timing", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fs.use_style()
    figs = []
    import traceback

    def add(fn, *args):
        try:
            figs.extend(fn(*args))
        except Exception:
            traceback.print_exc()

    if a.bytes:
        add(fig_bytes, a.bytes, a.out)
        for base in ("sr64L1", "usr64L0"):
            add(fig_map, a.bytes, a.out, base)
    if a.more:
        add(fig_draws, a.more, a.out)
        add(fig_pair, a.more, a.out)
    if a.yard:
        add(fig_yard, a.yard, a.out)
    if a.timing:
        add(fig_timing, a.timing, a.out)
    # one sheet with every figure, for the inspection
    pngs = [f for f in figs if f.endswith(".png")]
    for n0 in range(0, len(pngs), 4):
        part = pngs[n0:n0 + 4]
        imgs = [plt.imread(f) for f in part]
        hs = [im.shape[0]/im.shape[1] for im in imgs]
        fig = plt.figure(figsize=(10.0, 10.0*sum(hs)))
        y = 1.0
        for im, h, f in zip(imgs, hs, part):
            ax = fig.add_axes([0.0, y - h/sum(hs), 1.0, h/sum(hs)])
            ax.imshow(im)
            ax.axis("off")
            y -= h/sum(hs)
        sheet = os.path.join(a.out, "sheet_%d.png" % (n0//4))
        fig.savefig(sheet, dpi=160)
        figs.append(sheet)
    json.dump(dict(figures=figs), open(os.path.join(a.out, "figures.json"), "w"), indent=1)
    for f in figs:
        print(f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
