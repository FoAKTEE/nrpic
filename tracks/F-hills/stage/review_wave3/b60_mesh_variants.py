#!/usr/bin/env python3
"""Batch 60, prediction P60-0e (tracks/F-hills/JOURNAL.md): bin_m24 needs 4248 MeshBlocks at t = 0
(athena -m, run F-20261202-092437-2f2e1f5) against at most about 3000 slots on one card; which
meshes of the pair alone DO fit one card?

Tree model g2mesh/scripts/tree3.py (exact against athena -m at t = 0; within -7.5 to +7.8 per cent
of the segment-end counts of the m/16 chains, run F-20261202-092257-718e8f9) along the MEASURED
m/16 track (R16n + B + B2) to 80 M, and a sweep of separation 2.5-8 M x 12 orientations about the
track's centre of mass every 20 M. Variants change only <mesh> nx (root cells), the domain,
num_levels and <problem> puncture_radius of bin_m12; members at m/(m h_finest).
Output (--out): b60_mesh_variants.json, fig_b60_mesh_variants.{png,pdf}.
"""
import argparse
import copy
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/nr_first/scripts"))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/g2mesh/scripts"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import b11_cards as bc  # noqa: E402
import tree3  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

BASE = os.path.join(WT, "tracks/F-hills/binary_conv/inputs/bin_m12.athinput")
SLOTS_MAX = 3000          # 78787-78789 MiB at 3000 slots of 81920 (segment logs, F-20261202-092257-718e8f9)
MODEL_TOL = 0.08          # model against segment-end counts of the m/16 chains

# name: (root cells, half width of the domain, num_levels, puncture_radius in member masses)
VARIANTS = {
    "m12 (bin_m12)": (48, 128.0, 10, 1.8),
    "m16 (bin_m16)": (32, 128.0, 11, 1.8),
    "m24 (bin_m24)": (48, 128.0, 11, 1.8),
    "m24 root96 L10": (96, 128.0, 10, 1.8),
    "m24 r1.2": (48, 128.0, 11, 1.2),
    "m24 r0.9": (48, 128.0, 11, 0.9),
    "m20 root80 L10": (80, 128.0, 10, 1.8),
    "m20 root80 L10 r1.2": (80, 128.0, 10, 1.2),
    "m20 root40 L11 b8": None,          # placeholder, skipped (block 8 not used by this track)
    "m18 root48 L11 +-170.7": (48, 512.0 / 3.0, 11, 1.8),
    "m21.3 root64 L10 +-96": (64, 96.0, 10, 1.8),
    # MeshBlocks of 32^3: memory per slot taken as ((32 + 8) / (16 + 8))^3 = 4.63 slots of 16^3
    # (nghost 4; JUDGEMENT, not measured on a card)
    "m16 root64 L10 b32": (64, 128.0, 10, 1.8, 32),
    "m24 root96 L10 b32": (96, 128.0, 10, 1.8, 32),
    "m24 root96 L10 b32 r1.2": (96, 128.0, 10, 1.2, 32),
}


def make_inp(base, nx, half, nlev, rpunc, block=16):
    inp = copy.deepcopy(base)
    for a in ("1", "2", "3"):
        inp["meshblock"][f"nx{a}"] = str(block)
    for a in ("1", "2", "3"):
        inp["mesh"][f"nx{a}"] = str(nx)
        inp["mesh"][f"x{a}min"] = str(-half)
        inp["mesh"][f"x{a}max"] = str(half)
    inp["mesh_refinement"]["num_levels"] = str(nlev)
    inp["problem"]["puncture_radius"] = str(rpunc)
    return inp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--dt", type=float, default=2.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    base = tree3.read_athinput(BASE)
    m = float(base["problem"]["comp0_mass"])
    tr = bc.trackers("B")
    ts = np.arange(0.0, 80.0 + 1e-9, a.dt)
    X = np.stack([np.stack([np.interp(ts, tr[n]["t"], tr[n]["x"][:, c]) for c in range(3)], 1)
                  for n in (0, 1)], 1)
    seps = np.arange(2.5, 8.01, 0.5)
    angs = np.deg2rad(np.arange(0, 180, 15))
    res = {}
    for name, v in VARIANTS.items():
        if v is None:
            continue
        nx, half, nlev, rp = v[:4]
        block = v[4] if len(v) > 4 else 16
        T = tree3.Tree(make_inp(base, nx, half, nlev, rp, block))
        wslot = ((block + 8) / 24.0) ** 3
        hfin = T.h(T.lmax)
        start = tree3.total(T.build(X[0], start=True))
        ser = np.array([tree3.total(T.build(X[k])) for k in range(len(ts))])
        smax = 0
        for k in range(0, len(ts), max(1, int(round(20.0 / a.dt)))):
            cm = 0.5 * (X[k, 0] + X[k, 1])
            for s in seps:
                for th in angs:
                    d = 0.5 * s * np.array([np.cos(th), np.sin(th), 0.0])
                    smax = max(smax, tree3.total(T.build(np.array([cm + d, cm - d]))))
        worst = max(start, int(ser.max()), smax)
        fits = worst * wslot * (1 + MODEL_TOL) <= SLOTS_MAX
        res[name] = dict(nx=nx, half=half, num_levels=nlev, puncture_radius=rp,
                         m_over_h=m / hfin, h_finest=hfin, start=int(start),
                         track_max=int(ser.max()), track_mean=float(ser.mean()),
                         sweep_max=int(smax), worst=int(worst), block=block,
                         slots16_equiv=float(worst * wslot), fits_with_model_margin=bool(fits),
                         series=ser.tolist())
        print(f"{name:26s} b{block} m/h {m / hfin:5.1f} start {start:5d} track max {ser.max():5d} "
              f"mean {ser.mean():7.1f} sweep max {smax:5d} slots16 {worst * wslot:6.0f} -> {'FITS' if fits else 'does not fit'}"
              f" (worst x {1 + MODEL_TOL:.2f} vs {SLOTS_MAX})")
    with open(os.path.join(a.out, "b60_mesh_variants.json"), "w") as f:
        json.dump(dict(t=ts.tolist(), slots_max=SLOTS_MAX, model_tol=MODEL_TOL, variants=res), f,
                  indent=1)
    fs.apply() if hasattr(fs, "apply") else None
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.2))
    for i, (name, r) in enumerate(res.items()):
        ax[0].plot(ts, r["series"], lw=1.1, label=f"{name} (m/{r['m_over_h']:.1f})",
                   color=f"C{i % 10}", ls="-" if i < 10 else "--")
    ax[0].axhline(SLOTS_MAX, color="k", ls=":", lw=0.8)
    ax[0].axhline(SLOTS_MAX / (1 + MODEL_TOL), color="0.4", ls="--", lw=0.6)
    ax[0].set_xlabel("t on the measured m/16 track [deck units]")
    ax[0].set_ylabel("MeshBlocks (tree model)")
    ax[0].set_title("(a) along the m/16 track, 0-80 M")
    ax[0].legend(fontsize=6.5, ncol=2)
    names = list(res)
    y = np.arange(len(names))
    ax[1].barh(y, [res[n]["slots16_equiv"] for n in names],
               color=["C2" if res[n]["fits_with_model_margin"] else "C3" for n in names])
    ax[1].axvline(SLOTS_MAX, color="k", ls=":", lw=0.8)
    ax[1].axvline(SLOTS_MAX / (1 + MODEL_TOL), color="0.4", ls="--", lw=0.6)
    ax[1].set_yticks(y)
    ax[1].set_yticklabels([f"{n}  m/{res[n]['m_over_h']:.1f}" for n in names], fontsize=7)
    ax[1].set_xlabel("worst MeshBlocks (start, track, sweep) in 16^3-slot equivalents")
    ax[1].set_title("(b) green fits one card with the model margin")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_b60_mesh_variants.{ext}"), dpi=150)


if __name__ == "__main__":
    main()
