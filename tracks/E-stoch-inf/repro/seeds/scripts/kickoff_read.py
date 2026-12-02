#!/usr/bin/env python3
"""repro/seeds JOURNAL entry 5 (lead, batch 70): the share of the early USR widths that our initial slice carries.

Seed U3 (777003) of the lean deck with the kicks off (run given by --off) against the same seed and deck with the kicks
on (check B of entry 1, run E-20261202-141924-d80f37f). Reader: read_case of seeds60.py (amp_rows half68 of the
contrast, the e-fold from the constraint record), unchanged. Per dump: w_off/w_on of delta phi/phi_b, delta K/K_b,
delta Pi/Pi_b and its square; the five early rows of the package (delta phi at dumps 7, 8, 9; delta K at 6, 7)
marked; beside them the slice-only lattice estimate of entry 5 (W = (1 + tanh[5 ln(e^N/|n|)])/2, |u|^2 ~
(1 + (|n| e^-N)^2)/|n|^3, |n| <= 16) and P1's early widths over our sixty-seed median (results/seeds60.json).

    kickoff_read.py OUT --off RUNDIR [--on RUNDIR]
Writes OUT/kickoff.json, OUT/fig_kickoff.png.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from seeds60 import read_case, ROWS  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
ON = f"{SCR}/E-20261202-141924-d80f37f/U3"


def lattice_share(N, s=5.0, nmax2=256):
    r = np.arange(-16, 17)
    X, Y, Z = np.meshgrid(r, r, r, indexing="ij")
    n2 = (X ** 2 + Y ** 2 + Z ** 2).ravel()
    n = np.sqrt(n2[(n2 > 0) & (n2 <= nmax2)].astype(float))
    W = lambda NN: 0.5 * (1.0 + np.tanh(s * np.log(np.exp(NN) / n)))  # noqa: E731
    F = (1.0 + (n * np.exp(-N)) ** 2) / n ** 3
    return float(np.sum(W(0.0) ** 2 * F) / np.sum(W(N) ** 2 * F))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--off", required=True)
    ap.add_argument("--on", default=ON)
    a = ap.parse_args()
    off = read_case(a.off)
    on = read_case(a.on)
    s60 = json.load(open(os.path.join(HERE, "..", "results", "seeds60.json")))
    rows = []
    for ro, rf in zip(on, off):
        assert ro["i"] == rf["i"] and abs(ro["t"] - rf["t"]) < 1e-9
        d = dict(i=ro["i"], t=ro["t"], N_on=ro["N"], N_off=rf["N"])
        for q in ("dphi68", "dK68", "dPi68"):
            d[q + "_on"], d[q + "_off"] = ro[q], rf[q]
            d[q + "_ratio"] = rf[q] / ro[q]
            d[q + "_var_share"] = (rf[q] / ro[q]) ** 2
        d["lattice_share_est"] = lattice_share(ro["N"])
        rows.append(d)
    early = []
    for key, i, pk in ROWS:
        d = [r for r in rows if r["i"] == i][0]
        q = key
        rr = s60["rows"][f"{key}_d{i}"]
        p1_over_median = rr["p1_over_fac"] / rr["median"]
        share = d[q + "_var_share"]
        deficit = 1.0 - p1_over_median ** 2
        early.append(dict(row=f"{key}_d{i}", N=d["N_on"], ratio=d[q + "_ratio"], var_share=share,
                          shell1_share_est=4.0 * share, max_removable_by_slice=4.0 * share,
                          p1_over_median=p1_over_median, var_deficit=deficit,
                          slice_can_explain=bool(4.0 * share >= deficit)))
    res = dict(off=a.off, on=a.on, rows=rows, early=early)
    json.dump(res, open(os.path.join(a.out, "kickoff.json"), "w"), indent=1)
    for e in early:
        print(f"{e['row']:10s} N={e['N']:.3f} w_off/w_on={e['ratio']:.3f} var share={e['var_share']:.4f} "
              f"4*share={e['max_removable_by_slice']:.3f} P1/median={e['p1_over_median']:.3f} deficit={e['var_deficit']:.3f}")
    for r in rows:
        print(f"dump {r['i']} N={r['N_on']:.3f} phi {r['dphi68_ratio']:.3f} K {r['dK68_ratio']:.3f} "
              f"Pi {r['dPi68_ratio']:.3f} est(phi) {np.sqrt(r['lattice_share_est']):.3f}")

    import matplotlib
    matplotlib.use("Agg")
    import figstyle  # noqa: F401
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.9))
    N = np.array([r["N_on"] for r in rows])
    for q, lab, m in (("dphi68", r"$\delta\phi/\phi_b$", "o"), ("dK68", r"$\delta K/K_b$", "s"), ("dPi68", r"$\delta\Pi/\Pi_b$", "^")):
        ax[0].plot(N[1:], [r[q + "_ratio"] for r in rows[1:]], m + "-", ms=4, lw=1, label=lab)
    ax[0].plot(N[1:], [np.sqrt(r["lattice_share_est"]) for r in rows[1:]], "k--", lw=1, label="lattice estimate")
    ax[0].set_xlabel("N (e-folds since the start)")
    ax[0].set_ylabel(r"$w_\mathrm{off}/w_\mathrm{on}$ (seed U3)")
    ax[0].set_title("(a) width with the kicks off over on", fontsize=9)
    ax[0].legend(fontsize=7)
    x = np.arange(len(early))
    ax[1].bar(x - 0.2, [e["var_share"] for e in early], 0.4, label="slice's own share (kicks off / on)$^2$")
    ax[1].bar(x + 0.2, [e["var_deficit"] for e in early], 0.4, label="P1 deficit (1 - (P1/median)$^2$)")
    ax[1].set_xticks(x)
    ax[1].set_xticklabels([e["row"].replace("68_d", " d") for e in early], fontsize=7)
    ax[1].set_ylabel("share of the variance")
    ax[1].set_title("(b) slice share against P1's early deficit", fontsize=9)
    ax[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_kickoff.png"), dpi=150)


if __name__ == "__main__":
    main()
