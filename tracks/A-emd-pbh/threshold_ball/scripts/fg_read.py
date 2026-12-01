#!/usr/bin/env python3
"""Entry 24 (FG) reader: horizon area mass of RT2a-B on the deck grid (ntheta 16, lmax 8) and on ntheta 32, lmax 16,
both from rst/ball.00014.rst (t = 48) on the v0.10 processor build (run given), with the card run's own rows near
t = 48. Only rows whose status file says found (column 3 = 1) are used (risk 37).
    fg_read.py --fg <FG run dir> --card <RT2a-B run dir> --out DIR
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "periodic_threshold", "scripts"))
import figstyle as fs  # noqa: E402


def found_rows(d):
    st = np.loadtxt(os.path.join(d, "ball.horizon_status_0.txt"), comments="#", usecols=(1, 2, 6))
    st = np.atleast_2d(st)
    return st[st[:, 1] == 1][:, [0, 2]]          # time, area mass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fg", required=True)
    ap.add_argument("--card", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    g16 = found_rows(os.path.join(a.fg, "nt16_l8"))
    g32 = found_rows(os.path.join(a.fg, "nt32_l16"))
    card = found_rows(a.card)
    card = card[(card[:, 0] > 47.5) & (card[:, 0] < 48.6)]
    m16 = dict(zip(np.round(g16[:, 0], 6), g16[:, 1]))
    m32 = dict(zip(np.round(g32[:, 0], 6), g32[:, 1]))
    mc = dict(zip(np.round(card[:, 0], 6), card[:, 1]))
    common = sorted(set(m16) & set(m32))
    out = {"rows": [{"t": t, "m16": m16[t], "m32": m32[t], "rel_32_minus_16": (m32[t] - m16[t]) / m16[t]}
                    for t in common]}
    t0 = 48.0
    out["card_m16_at_48"] = mc.get(t0)
    out["proc_m16_at_48"] = m16.get(t0)
    out["proc_minus_card_at_48"] = (m16.get(t0) - mc.get(t0)) if (t0 in m16 and t0 in mc) else None
    out["max_abs_rel_32_minus_16"] = max(abs(r["rel_32_minus_16"]) for r in out["rows"])
    with open(os.path.join(a.out, "fg_read.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(figsize=(5.0, 3.4))
    ax.plot(card[:, 0], card[:, 1], "o-", color="0.5", label="RT2a-B, card run (16/8)")
    ax.plot(g16[:, 0], g16[:, 1], "s", color="C0", label="restart t=48, processors, ntheta 16, lmax 8")
    ax.plot(g32[:, 0], g32[:, 1], "^", color="C3", label="restart t=48, processors, ntheta 32, lmax 16")
    ax.set_xlabel("t [M]")
    ax.set_ylabel("area mass of the found surface [M]")
    ax.set_title("FG: max |m32 - m16|/m16 = %.1e" % out["max_abs_rel_32_minus_16"], fontsize=8)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_fg.png"), dpi=150)
    fig.savefig(os.path.join(a.out, "fig_fg.pdf"))


if __name__ == "__main__":
    main()
