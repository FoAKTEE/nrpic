#!/usr/bin/env python3
"""Figure and per-column numbers for the card check q0163 of core/tracks-acf (release session
of batch 72). acf_card.py (the judge named in JOURNAL-tracks-acf.md entry 4) prints only the
maximum over the columns np, sum_m, sum_mW of the history; this reader splits that maximum by
column and by row, and plots it with the clause's bound, and the K3 record against the
processor rounding spread.

    python3 acf_card_fig.py OUT CARD_DIR CPU_DIR --base DIR --plus DIR --minus DIR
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
from nrpic import figstyle as fs   # noqa: E402
import matplotlib                   # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt     # noqa: E402

COLS = {"np": 2, "sum_m": 3, "sum_mW": 4, "int_E": 8}


def hst(d):
    f = sorted(f for f in glob.glob(os.path.join(d, "*.nrpic.hst")))[0]
    return np.loadtxt(f, comments="#")


def adm(d):
    f = sorted(glob.glob(os.path.join(d, "*.adm_mass.txt")))[0]
    return np.loadtxt(f, comments="#", ndmin=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("card")
    ap.add_argument("cpu")
    ap.add_argument("--base", required=True)
    ap.add_argument("--plus", required=True)
    ap.add_argument("--minus", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    fs.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4))
    colors = fs.series_colors(len(COLS))
    for case, ls in (("k1_dcs", "-"), ("k1_dcs_u", "--"), ("k2_adp", ":")):
        c, p = hst(os.path.join(a.card, case)), hst(os.path.join(a.cpu, case))
        m = min(len(c), len(p))
        res[case] = {}
        for (nm, j), col in zip(COLS.items(), colors):
            r = np.abs(c[:m, j]/p[:m, j] - 1.0)
            res[case][nm] = {"max": float(r.max()), "card_row0": float(c[0, j]),
                             "cpu_row0": float(p[0, j])}
            axs[0].semilogy(c[:m, 0], np.maximum(r, 1e-17), ls, color=col,
                            label=nm if case == "k1_dcs" else None)
        res[case]["identity_max"] = float(np.max(np.abs(c[:, 8]/c[:, 4] - 1)))
    axs[0].axhline(1e-12, color="k", lw=0.8)
    axs[0].text(0.02, 1.4e-12, "K1 bound 1e-12", fontsize=8)
    axs[0].set_xlabel("t")
    axs[0].set_ylabel("|card/processor - 1|")
    axs[0].set_title("K1: k1_dcs (solid), k1_dcs_u (dashed), k2_adp (dotted)", fontsize=8)
    axs[0].legend(fontsize=7, loc="center right")
    cols = [2, 3, 5, 6, 8, 9]
    mc, mp = adm(os.path.join(a.card, "k3_adm")), adm(os.path.join(a.cpu, "k3_adm"))
    b, pl, mi = adm(a.base), adm(a.plus), adm(a.minus)
    spread = np.maximum(np.abs(pl[-1, cols] - b[-1, cols]), np.abs(mi[-1, cols] - b[-1, cols]))
    diff = np.abs(mc[-1, cols] - mp[-1, cols])
    x = np.arange(len(cols))
    axs[1].semilogy(x, np.maximum(diff, 1e-17), "o", label="card - processor (last record)")
    axs[1].semilogy(x, 10*spread, "_", ms=14, color="k", label="10 x processor rounding spread")
    axs[1].set_xticks(x)
    axs[1].set_xticklabels(["col %d" % (k + 1) for k in cols], fontsize=7)
    axs[1].set_ylabel("absolute difference")
    axs[1].set_title("K3: ADM mass record of k3_adm", fontsize=8)
    axs[1].legend(fontsize=7)
    res["k3_adm"] = {"diff": diff.tolist(), "spread": spread.tolist(),
                     "ratio_max": float(np.max(diff/np.maximum(spread, 1e-13)))}
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_acf_card.png"), dpi=150)
    fig.savefig(os.path.join(a.out, "fig_acf_card.pdf"))
    json.dump(res, open(os.path.join(a.out, "acf_card_fig.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
