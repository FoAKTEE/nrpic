#!/usr/bin/env python3
"""K3 of M8 (population/JOURNAL.md 2026-11-27 19:02): halo counts above the common limit 100 m_N,
256^3 at 8 per cell (M8, catalogue of halo_sorted.py) against 256^3 at 1 per cell (q0060,
B-20261126-221911-a0531db), within 2 sqrt(N) + 2 with N the q0060 count, at a = 64, 81, 100, 121, 132.
The 128^3 equal-mass catalogue of the same gauge (B-20261126-022407-87e8803, GM3's base) is drawn
beside it: K3's refutation is the 8-per-cell count rising past the band toward the 128^3 counts.

    python3 k3_judge.py OUT M8_CATALOGUE_DIR [M8_CATALOGUE_DIR ...]

Several directories (one catalogue time each, batch 77's second K3 run) are merged by time.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
Q60 = f"{S}/B-20261126-221911-a0531db/analysis_gr_m256gd.json"
B128 = f"{S}/B-20261126-022407-87e8803/analysis_gr_gd.json"
EPOCHS = (64.0, 81.0, 100.0, 121.0, 132.25)


def counts(*paths):
    out = {}
    for path in paths:
        r = json.load(open(path))
        if isinstance(r, list):
            r = r[0]
        out.update({round(c["a"], 2): c for c in r["halos"]})
    return out


def near(d, a):
    k = min(d, key=lambda x: abs(x - a))
    return d[k] if abs(k - a) < 0.5 else None


def main():
    out, m8dirs = sys.argv[1], sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    m8files = [os.path.join(d, "analysis_gr_m8.json") for d in m8dirs
               if os.path.exists(os.path.join(d, "analysis_gr_m8.json"))]
    m8 = counts(*m8files)
    q60 = counts(Q60)
    b128 = counts(B128) if os.path.exists(B128) else {}
    rows = []
    for a in EPOCHS:
        cm, cq = near(m8, a), near(q60, a)
        if cm is None:
            print("no M8 catalogue at a =", a, flush=True)
            continue
        cb = near(b128, a) if b128 else None
        n_q = cq["n_halos_common"]
        band = 2*np.sqrt(n_q) + 2
        row = {"a": a, "n_m8": cm["n_halos_common"], "n_q0060": n_q,
               "n_128": cb["n_halos_common"] if cb else None, "band": float(band),
               "diff": cm["n_halos_common"] - n_q, "within": bool(abs(cm["n_halos_common"] - n_q) <= band),
               "M1_m8": max(cm["masses"]) if cm["masses"] else None,
               "M1_q0060": max(cq["masses"]) if cq["masses"] else None,
               "n100own_m8": cm["n_halos_100"], "m_particle_m8": cm["m_particle"]}
        rows.append(row)
        print(json.dumps(row), flush=True)
    verdict = {"K3_holds_at_every_epoch": all(r["within"] for r in rows),
               "epochs_outside": [r["a"] for r in rows if not r["within"]],
               "rises_past_band_toward_128": [r["a"] for r in rows if r["n_128"] is not None
                                              and r["diff"] > r["band"] and r["n_128"] > r["n_q0060"]]}
    print("verdict", json.dumps(verdict), flush=True)
    json.dump({"rows": rows, "verdict": verdict, "inputs": m8files + [Q60, B128]},
              open(os.path.join(out, "k3.json"), "w"), indent=1)
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
    A = [r["a"] for r in rows]
    nq = np.array([r["n_q0060"] for r in rows], float)
    bd = np.array([r["band"] for r in rows])
    ax[0].fill_between(A, nq - bd, nq + bd, color="0.85", label=r"q0060 $\pm (2\sqrt{N}+2)$")
    ax[0].plot(A, nq, "s-", label="256$^3$, 1 ppc (q0060)")
    ax[0].plot(A, [r["n_m8"] for r in rows], "D-", label="256$^3$, 8 ppc (M8)")
    if b128:
        ax[0].plot(A, [r["n_128"] for r in rows], "o--", label="128$^3$, 1 ppc (GM3 base)")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a")
    ax[0].set_ylabel(r"halos above 100 $m_N$")
    ax[0].legend(fontsize=8)
    ax[0].set_title("K3: halo counts, equal-mass FoF")
    ax[1].plot(A, [r["M1_q0060"] for r in rows], "s-", label="q0060")
    ax[1].plot(A, [r["M1_m8"] for r in rows], "D-", label="M8")
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel("largest halo mass")
    ax[1].legend(fontsize=8)
    ax[1].set_title("largest halo")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "k3.png"), dpi=130)


if __name__ == "__main__":
    main()
