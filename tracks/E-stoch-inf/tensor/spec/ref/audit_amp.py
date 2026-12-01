#!/usr/bin/env python3
"""AUDIT.md section 3: our real-space amplitudes times (2 pi)^(3/4) against P1's figures.

Inputs are numbers quoted in tracks/E-stoch-inf/repro/figs/RESULTS.md (line given per row, each
with its run id there) and the values RESULTS.md reads off P1's figures. No new measurement.
Usage: python3 -I audit_amp.py OUTDIR
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

F = (2 * math.pi) ** 0.75
# (label, RESULTS.md line, ours, P1 read, order in the noise amplitude)
ROWS = [
    ("SR dphi/phi 68% N_f", 86, 2.88e-7, 1.0e-6, 1),
    ("SR dPi/Pi pre-entry", 87, 1.5e-5, 0.6e-4, 1),
    ("SR R^NR 68%", 88, 2.28e-5, 0.8e-4, 1),
    ("USR dphi/phi N=2", 123, 8.5e-6, 2e-5, 1),
    ("USR dK/K N=1.8", 123, 4.2e-7, 0.95e-6, 1),
    ("USR dPi/Pi late", 124, 1.24e-2, 5e-2, 1),
    ("USR R^NR 68% late", 124, 0.89, 3.4, 1),
    ("USR R^NR 100% band", 125, 4.57, 18.0, 1),
    ("SR <|M|/[M]> plateau", 219, 5e-6, 1.5e-5, 1),
    ("SR <|H|/[H]> plateau", 219, 5e-13, 2e-11, 2),
]


def main():
    out = os.path.abspath(sys.argv[1])
    os.makedirs(out, exist_ok=True)
    res = []
    for lab, line, ours, p1, order in ROWS:
        pred = ours * F ** (2 if order == 2 else 1)
        res.append(dict(label=lab, results_line=line, ours=ours, p1_read=p1, order=order,
                        ours_times_factor=pred, p1_over_pred=p1 / pred, p1_over_ours=p1 / ours))
    with open(os.path.join(out, "audit_amp.json"), "w") as fh:
        json.dump(dict(factor=F, factor_power=F**2, rows=res), fh, indent=1)
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    x = range(len(res))
    ax.semilogy(x, [r["p1_over_ours"] for r in res], "o", mfc="none", label="P1 (read) / ours")
    ax.semilogy(x, [r["p1_over_pred"] for r in res], "s", label=r"P1 (read) / (ours $\times (2\pi)^{3n/4}$)")
    ax.axhline(1.0, color="k", lw=0.6)
    ax.axhline(F, color="C0", lw=0.6, ls=":")
    ax.axhline(F**2, color="C0", lw=0.6, ls="--")
    ax.set_xticks(list(x))
    ax.set_xticklabels([r["label"] for r in res], rotation=60, ha="right", fontsize=6.5)
    ax.set_ylabel("ratio")
    ax.set_title(r"P1 real-space figures against ours ($n$ = order in the amplitude)", fontsize=8)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(out, "fig_audit_amp"))
    for r in res:
        print("%-22s ours %.3g  x F^n %.3g  P1 %.3g  P1/pred %.2f" % (
            r["label"], r["ours"], r["ours_times_factor"], r["p1_read"], r["p1_over_pred"]))


if __name__ == "__main__":
    main()
