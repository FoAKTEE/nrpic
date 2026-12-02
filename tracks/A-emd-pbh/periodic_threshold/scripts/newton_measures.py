#!/usr/bin/env python3
"""Every Newtonian control of Track A in both crossing measures (batch 62; RISKS 70; decision 0061 item 7).

    newton_measures.py --out DIR

Reads the JSON files of the lead's crossing reader crossing_check.py (registered runs A-20261202-053908-7d13e37: N2, NB;
A-20261202-105640-a3215a1: N-P0, N-q128, NP, NM; A-20261202-105929-b9e7a1b: N-z128, N-z) and states for each control
the first-crossing bracket in t/t_H of (a) the minimum forward neighbour separation and (b) the minimum of
J = det(dx/dq), with an interpolated value: linear in t/t_H for the separation, linear in sign(J)|J|^(1/3) for J (J of
a cell that closes on three axes at once goes as the cube of the separations). For the spherical peak (P0's peak,
mu = 0.3) the lateness is stated against the continuum central collapse 3.716 t_H (CHECK.md 2.5), and the controls are
placed by particle spacing h_p and Fourier mesh spacing h_m (box 20, or 40 for NB). Writes newton_measures.json and
fig_newton_measures.{pdf,png}.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle as fs  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/A-emd-pbh"
T_CONT = 3.716
# label: (json, spherical?, particle spacing, mesh spacing, source run)
RUNS = {
    "N-P0": ("A-20261202-105640-a3215a1/NP0_check.json", True, 20 / 64, 20 / 128, "A-20261201-125233-f505653"),
    "NB": ("A-20261202-053908-7d13e37/NB_check.json", True, 40 / 128, 40 / 256, "A-20261201-172403-ac06e1b"),
    "NP": ("A-20261202-105640-a3215a1/NP_check.json", True, 20 / 128, 20 / 128, "A-20261202-054520-4963fc5"),
    "N2": ("A-20261202-053908-7d13e37/N2_check.json", True, 20 / 128, 20 / 256, "A-20261201-182112-b4bcbab"),
    "NM": ("A-20261202-105640-a3215a1/NM_check.json", True, 20 / 64, 20 / 256, "A-20261202-055650-2153618"),
    "N-z128": ("A-20261202-105929-b9e7a1b/Nz128_check.json", False, 20 / 64, 20 / 128, "A-20261125-160633-e38d321"),
    "N-z": ("A-20261202-105929-b9e7a1b/Nz_check.json", False, 20 / 64, 20 / 64, "A-20261125-160633-e38d321"),
    "N-q128": ("A-20261202-105640-a3215a1/Nq128_check.json", False, 20 / 64, 20 / 128, "A-20261201-124942-504bda2"),
    # batch 62, the Newtonian twins of the root-capped GR source
    "N64": ("A-20261202-111003-bda1e6d/N64_check.json", True, 20 / 64, 20 / 64, "A-20261202-110311-b59d53d"),
}


def first_zero(tt, vv, transform=None):
    for i in range(1, len(vv)):
        if vv[i] <= 0 < vv[i - 1]:
            a, b = vv[i - 1], vv[i]
            if transform is not None:
                a, b = transform(a), transform(b)
            return [tt[i - 1], tt[i]], tt[i - 1] + (tt[i] - tt[i - 1]) * a / (a - b)
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--np64", default="", help="reader JSON of NP64 (path under scratch/A-emd-pbh), if it has run")
    a = ap.parse_args()
    if a.np64:
        RUNS["NP64"] = (a.np64, True, 20 / 128, 20 / 64, "A-20261202-110312-33d57a0")
    os.makedirs(a.out, exist_ok=True)
    res = {}
    curves = {}
    for lab, (path, sph, hp, hm, src) in RUNS.items():
        d = json.load(open(os.path.join(SCR, path)))
        rows = d["rows"]
        tt = np.array([r["t_over_tH"] for r in rows])
        sep = np.array([min(r["min_sep"].values()) for r in rows])
        jj = np.array([r["min_J"] for r in rows])
        bs, ts = first_zero(tt, sep)
        bj, tj = first_zero(tt, jj, transform=lambda v: np.sign(v) * abs(v) ** (1.0 / 3.0))
        e = dict(source_run=src, reader_json=path, spherical=sph, h_particles=hp, h_mesh=hm,
                 sep_bracket=bs, sep_interp=ts, J_bracket=bj, J_interp=tj,
                 J_snapshots_before_sep=int(round((bs[1] - bj[1]) / max(1e-9, bs[1] - bs[0]))) if bs and bj else None)
        if sph:
            e["lateness_sep_pct"] = [100 * (x / T_CONT - 1) for x in bs]
            e["lateness_sep_interp_pct"] = 100 * (ts / T_CONT - 1)
            e["lateness_J_pct"] = [100 * (x / T_CONT - 1) for x in bj]
            e["lateness_J_interp_pct"] = 100 * (tj / T_CONT - 1)
        res[lab] = e
        curves[lab] = (tt, jj, sep)
        print(f"{lab:7s} hp={hp:.4f} hm={hm:.4f} sep ({bs[0]:.3f}, {bs[1]:.3f}] ~{ts:.3f}   J ({bj[0]:.3f}, {bj[1]:.3f}] "
              f"~{tj:.3f}" + (f"   lateness J {e['lateness_J_interp_pct']:+.1f}% [{e['lateness_J_pct'][0]:+.1f}, "
                               f"{e['lateness_J_pct'][1]:+.1f}]  sep {e['lateness_sep_interp_pct']:+.1f}%" if sph else ""))
    json.dump(dict(t_continuum_central=T_CONT, runs=res), open(os.path.join(a.out, "newton_measures.json"), "w"), indent=1)

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.8), constrained_layout=True)
    sph = [k for k, v in RUNS.items() if v[1]]
    cols = dict(zip(sph, fs.series_colors(len(sph))))
    for lab in sph:
        tt, jj, _ = curves[lab]
        y = np.sign(jj) * np.abs(jj) ** (1.0 / 3.0)
        hp, hm = RUNS[lab][2], RUNS[lab][3]
        ax1.plot(tt, y, "o-", ms=2.5, lw=1.2, color=cols[lab], label=f"{lab}: $h_p$={hp:.3f}, $h_m$={hm:.3f}")
    ax1.axhline(0, color="0.5", lw=0.7)
    ax1.axvline(T_CONT, color="0.3", ls="--", lw=0.8)
    ax1.text(T_CONT + 0.03, 0.42, "continuum\ncentral collapse", fontsize=7, color="0.3")
    ax1.set_xlim(2.0, 6.6)
    ax1.set_ylim(-0.5, 0.5)
    ax1.set_xlabel(r"$t/t_H$")
    ax1.set_ylabel(r"min $\mathrm{sign}(J)\,|J|^{1/3}$")
    ax1.set_title("(a) spherical peak: first inversion of $J$", fontsize=9)
    ax1.legend(fontsize=6.5, frameon=False, loc="lower left")
    for lab in sph:
        e = res[lab]
        ratio = e["h_mesh"] / e["h_particles"]
        x = e["h_mesh"] * (1.04 if lab == "NB" else 1.0)
        lo, hi = e["lateness_J_pct"]
        ax2.errorbar([x], [e["lateness_J_interp_pct"]], yerr=[[e["lateness_J_interp_pct"] - lo], [hi - e["lateness_J_interp_pct"]]],
                     fmt="o" if e["h_particles"] > 0.2 else "s", color=cols[lab], ms=5, capsize=2)
        dy = {"N-P0": 8, "NB": -2, "NP": -12, "N64": 6, "NP64": -10}.get(lab, -3)
        ax2.annotate(f"{lab} ($h_m/h_p$={ratio:.2g})", (x, e["lateness_J_interp_pct"]), textcoords="offset points",
                     xytext=(-95 if lab in ("N-P0", "NB", "NP", "N64", "NP64") else 6, dy), fontsize=7)
    ax2.axhline(0, color="0.5", lw=0.7)
    ax2.set_xscale("log", base=2)
    ax2.set_xticks([20 / 256, 20 / 128, 20 / 64])
    ax2.set_xticklabels(["0.078", "0.156", "0.3125"])
    ax2.set_xlim(0.06, 0.42)
    ax2.set_xlabel(r"mesh spacing $h_m$ (circles $h_p$=0.3125, squares 0.156)")
    ax2.set_ylabel(r"lateness of first $J\leq 0$ against 3.716 $t_H$ (%)")
    ax2.set_title("(b) lateness by mesh and particle spacing", fontsize=9)
    fs.save(fig, os.path.join(a.out, "fig_newton_measures"))


if __name__ == "__main__":
    main()
