#!/usr/bin/env python3
"""Analysis of the dynamic test (b) and the restart test (c) of source item C2.

  dyn_analyse.py <outdir of run_dyn.sh> --dip AMP SIGMA X Y Z [--ladder ...] [--hyst H]

Reads the criterion's lines of U (uniform, record only), A (ladder), R (restart of A) and the
Z4c history files of U, A, S.  Prints: the smallest ratio of U against the closed form of
separate slices; when each level first appears in A against when U's ratio crosses the
thresholds; every change of A's mesh (flicker count); the constraint norms of U, A, S at
common times; R against A.  Figure fig_dyn.png in the run directory."""
import argparse
import os
import sys

import numpy as np

from c2lib import centres, lapse_dip, read_log

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--dip", type=float, nargs=5, required=True)
ap.add_argument("--n", type=int, default=48)
ap.add_argument("--box", type=float, nargs=2, default=(0.0, 72.0))
ap.add_argument("--ladder", type=float, nargs="+", default=(0.9, 0.72, 0.70))
ap.add_argument("--hyst", type=float, default=0.05)
ap.add_argument("--adir", default=None, help="directory that holds U and A if not <out>")
a = ap.parse_args()


def hst(path):
    d = np.loadtxt(path, ndmin=2)
    head = [l for l in open(path) if l.startswith("#")][-1]
    names = [w.split("=")[1] for w in head.split() if "=" in w]
    return {n: d[:, i] for i, n in enumerate(names)}


def closed_form(t):
    """separate slices: every root cell keeps alpha/a_local = c, a_local^2 = 1 + 2 c t"""
    x = centres(a.n, a.box)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    c = lapse_dip(X, Y, Z, a.box, a.dip[0], a.dip[1], a.dip[2:5])
    al = c*np.sqrt(1.0 + 2.0*c*t)
    return al.min()/al.mean(), al.mean()


def where(case, name):
    """<out>/<case>/<name>, or the same under --adir"""
    p = os.path.join(a.out, case, name)
    if not os.path.exists(p) and a.adir:
        p = os.path.join(a.adir, case, name)
    return p


logs = {}
for case in ("U", "A", "R"):
    p = where(case, "athena.log")
    if os.path.exists(p):
        logs[case] = read_log(p)
        print(f"{case}: {len(logs[case])} checks, last cycle {max(logs[case])}, "
              f"t = {logs[case][max(logs[case])]['time']:.6f}")

# ---- U against the closed form
if "U" in logs:
    U = logs["U"]
    print("\nU (uniform): smallest ratio against separate slices, c sqrt(1+2ct) per root cell")
    print("    t        ratio(U)     closed form   difference    mean(U)       closed mean")
    worst = 0.0
    tu = np.array([U[c]["time"] for c in sorted(U)])
    ru = np.array([U[c]["min_ratio"] for c in sorted(U)])
    for tt in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        i = int(np.argmin(abs(tu - tt)))
        c = sorted(U)[i]
        rc, mc = closed_form(U[c]["time"])
        worst = max(worst, abs(U[c]["min_ratio"] - rc))
        print(f"  {U[c]['time']:.5f}  {U[c]['min_ratio']:.8f}  {rc:.8f}  {U[c]['min_ratio']-rc:+.3e}"
              f"  {U[c]['mean']:.8f}  {mc:.8f}")
    print(f"  largest |difference| at these times {worst:.3e}")
    for thr in a.ladder[1:]:
        below = np.nonzero(ru < thr)[0]
        tc = tu[below[0]] if len(below) else float("nan")
        print(f"  U's smallest ratio first below {thr}: t = {tc:.5f} (cycle "
              f"{sorted(U)[below[0]] if len(below) else '-'})")

# ---- A: levels, mesh changes, flicker
if "A" in logs:
    A = logs["A"]
    cyc = sorted(A)
    print("\nA (ladder): first check at which a level exists, and every change of the mesh")
    seen = {}
    prev = None
    nchange = nder = nrecreate = 0
    gone, born = {}, {}
    for c in cyc:
        keys = set(A[c]["blocks"])
        for k in keys:
            seen.setdefault(k[0], (c, A[c]["time"]))
        if prev is not None and keys != prev:
            new, old = keys - prev, prev - keys
            nchange += 1
            # a derefinement: finer blocks vanish and their parent appears
            der = [k for k in new if any(o[0] == k[0] + 1 and (o[1] >> 1, o[2] >> 1, o[3] >> 1) == k[1:]
                                         for o in old)]
            nder += len(der)
            for k in new:
                if k in gone:
                    nrecreate += 1
                born[k] = c
            for k in old:
                gone[k] = c
            lv = {}
            for k in keys:
                lv[k[0]] = lv.get(k[0], 0) + 1
            print(f"  cycle {c} t = {A[c]['time']:.5f}: {len(prev)} -> {len(keys)} blocks "
                  f"{dict(sorted(lv.items()))}; +{len(new)} -{len(old)}; parents restored {len(der)}; "
                  f"min ratio {A[c]['min_ratio']:.6f}")
        prev = keys
    for lev in sorted(seen):
        print(f"  level {lev} first seen at the check of cycle {seen[lev][0]}, t = {seen[lev][1]:.5f}")
    nmb = [A[c]["nmb"] for c in cyc]
    mono = all(y >= x for x, y in zip(nmb, nmb[1:]))
    print(f"  mesh changes {nchange}; derefinements (parents restored) {nder}; block locations "
          f"created again after having been removed {nrecreate}; number of blocks never falls: {mono}")
    print(f"  FLICKER: {'none' if nder == 0 and nrecreate == 0 else 'PRESENT'}")
    if "U" in logs:
        print("  smallest ratio, A against U at A's check times (U interpolated):")
        ta = np.array([A[c]["time"] for c in cyc])
        ra = np.array([A[c]["min_ratio"] for c in cyc])
        d = ra - np.interp(ta, tu, ru)
        for tt in (0.2, 0.4, 0.6, 0.8, 1.0):
            i = int(np.argmin(abs(ta - tt)))
            print(f"    t = {ta[i]:.5f}: A {ra[i]:.8f}  A - U {d[i]:+.3e}")

# ---- constraint norms
H = {}
for case in ("U", "A", "S", "R"):
    p = where(case, "dyn.z4c.user.hst")
    if os.path.exists(p):
        H[case] = hst(p)
if H:
    print("\nconstraint norms, sqrt(norm2/Volume) (proper-volume rms), at common times")
    print("    t      " + "".join(f"  H({c})        M({c})      " for c in H if c != "R"))
    for tt in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        row = f"  {tt:5.2f}  "
        for c in H:
            if c == "R":
                continue
            h = H[c]
            i = int(np.argmin(abs(h["time"] - tt)))
            row += f"  {np.sqrt(h['H-norm2'][i]/h['Volume'][i]):.4e}  {np.sqrt(h['M-norm2'][i]/h['Volume'][i]):.4e}"
        print(row)
    if "A" in H and "S" in H:
        ts = H["S"]["time"]
        for name in ("H-norm2", "M-norm2", "C-norm2"):
            fa = np.sqrt(H["A"][name]/H["A"]["Volume"])
            fs = np.sqrt(H["S"][name]/H["S"]["Volume"])
            for lo, hi in ((0.7, 1.01), (0.3, 0.7), (0.05, 0.3)):
                w = (ts >= lo) & (ts < hi)
                if w.any():
                    ratio = np.interp(ts[w], H["A"]["time"], fa)/fs[w]
                    print(f"  rms {name[0]} of A over S for {lo} <= t < {hi}: {ratio.min():.3f} to "
                          f"{ratio.max():.3f} ({w.sum()} records of S)")
    if "A" in H and "U" in H:
        for name in ("H-norm2", "M-norm2"):
            for c in ("A", "S"):
                if c in H:
                    print(f"  rms {name[0]} at the last record: {c} {np.sqrt(H[c][name][-1]/H[c]['Volume'][-1]):.4e}, "
                          f"U {np.sqrt(H['U'][name][-1]/H['U']['Volume'][-1]):.4e}")

# ---- restart
if "R" in logs and "A" in logs:
    R, A = logs["R"], logs["A"]
    common = sorted(set(R) & set(A))
    print(f"\nR (restart of A): {len(R)} checks, cycles {min(R)} to {max(R)}; A has the same cycles: "
          f"{set(R) <= set(A)}")
    same_mesh = all(set(R[c]["blocks"]) == set(A[c]["blocks"]) for c in common)
    same_flag = all(all(R[c]["blocks"][k][1] == A[c]["blocks"][k][1] for k in R[c]["blocks"]
                        if k in A[c]["blocks"]) for c in common)
    same_text = all(R[c]["text"] == A[c]["text"] for c in common)
    dr = max(max(abs(R[c]["blocks"][k][0] - A[c]["blocks"][k][0]) for k in R[c]["blocks"]
                 if k in A[c]["blocks"]) for c in common)
    dt = max(abs(R[c]["time"] - A[c]["time"]) for c in common)
    print(f"  MeshBlocks equal at every check: {same_mesh}; flags equal: {same_flag}; lines the "
          f"same text: {same_text}; largest |ratio difference| {dr:.3e}; largest |time difference| {dt:.3e}")
    if "R" in H:
        ha, hr = H["A"], H["R"]
        i = np.searchsorted(ha["time"], hr["time"][0] - 1e-12)
        n = min(len(hr["time"]), len(ha["time"]) - i)
        for name in ("H-norm2", "M-norm2", "Volume"):
            d = np.max(abs(hr[name][:n] - ha[name][i:i+n])/np.maximum(abs(ha[name][i:i+n]), 1e-300))
            print(f"  history {name}: largest relative difference over {n} records {d:.3e}")

# ---- figure
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    if "U" in logs:
        ax[0, 0].plot(tu, ru, label="U: uniform root mesh", color="C0")
        ts = np.linspace(0, tu.max(), 41)
        ax[0, 0].plot(ts, [closed_form(t)[0] for t in ts], "k--", lw=1, label="separate slices (closed form)")
    if "A" in logs:
        ax[0, 0].plot(ta, ra, label="A: ladder", color="C3", lw=1)
    for i, thr in enumerate(a.ladder):
        ax[0, 0].axhline(thr, color="gray", lw=0.6, ls=":")
        ax[0, 0].text(0.0, thr, f" lapse_ratio_{i+1}", va="bottom", fontsize=7, color="gray")
    ax[0, 0].set_ylim(0.66, 0.78)
    ax[0, 0].set_xlabel("t"); ax[0, 0].set_ylabel("min(alpha)/<alpha> over the mesh"); ax[0, 0].legend(fontsize=8)
    if "A" in logs:
        for lev in range(0, 4):
            ax[0, 1].step(ta, [sum(1 for k in A[c]["blocks"] if k[0] == lev) for c in cyc], where="post", label=f"level {lev}")
        ax[0, 1].set_xlabel("t"); ax[0, 1].set_ylabel("MeshBlocks of A at each check"); ax[0, 1].legend(fontsize=8)
    for c, col in (("U", "C0"), ("A", "C3"), ("S", "C2")):
        if c in H:
            h = H[c]
            ax[1, 0].semilogy(h["time"][1:], np.sqrt(h["H-norm2"][1:]/h["Volume"][1:]), color=col, label=f"{c}")
            ax[1, 1].semilogy(h["time"][1:], np.sqrt(h["M-norm2"][1:]/h["Volume"][1:]), color=col, label=f"{c}")
    ax[1, 0].set_xlabel("t"); ax[1, 0].set_ylabel("rms Hamiltonian constraint"); ax[1, 0].legend(fontsize=8)
    ax[1, 1].set_xlabel("t"); ax[1, 1].set_ylabel("rms momentum constraint"); ax[1, 1].legend(fontsize=8)
    fig.suptitle("C2 dynamic test: lapse dip in an expanding vacuum box (Kasner 0,0,1)")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_dyn.png"), dpi=130)
    print("\nfigure", os.path.join(a.out, "fig_dyn.png"))
except Exception as e:  # the numbers above do not depend on the figure
    print("figure failed:", e)
