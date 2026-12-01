#!/usr/bin/env python3
"""Implied amplitude factor P1/ours per quantity, from this package's own runs:
- ours: rows.json of amp_rows.py (run E-20261201-152111-b18ce53);
- P1: bands.json of band_read.py (pixel readings of P1 Figs. 2 and 4, run E-20261201-152248-5502b82);
- constraint plateaus: tests.json of tests_read.py (--tests-run), P1's Fig. 8a values by eye from the
  command line (not stored in the repository).
Writes summary.json and fig_factor.png.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"


def band(b, label, N=None, which="68"):
    best = None
    for r in b[label]["reads"]:
        if r["band"] != which:
            continue
        if N is None or best is None or abs(r["N"] - N) < abs(best["N"] - N):
            best = r
    return best["half_width"], best["N"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--rows-run", default="E-20261201-152111-b18ce53")
    ap.add_argument("--bands-run", default="E-20261201-152248-5502b82")
    ap.add_argument("--tests-run", default="")
    ap.add_argument("--p1-h", type=float, default=0.0)
    ap.add_argument("--p1-m", type=float, default=0.0)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    rows = json.load(open(os.path.join(SCR, args.rows_run, "rows.json")))["detail"]
    b = json.load(open(os.path.join(SCR, args.bands_run, "bands.json")))
    items = []

    def add(name, group, p1, p1N, mine, mineN):
        items.append({"name": name, "group": group, "P1": p1, "P1_N": p1N, "ours": mine,
                      "ours_N": mineN, "factor": p1 / mine})

    p, n = band(b, "SR dphi/phi_b")
    add("SR dphi/phi_b 68% end", "SR", p, n, rows["sr17"]["dphi68"], rows["sr17"]["N"])
    p, n = band(b, "SR dK/K_b")
    add("SR dK/K_b 68% end", "SR", p, n, rows["sr17"]["dK68"], rows["sr17"]["N"])
    p, n = band(b, "SR R^NR")
    add("SR R^NR 68% end", "SR", p, n, rows["sr17"]["R68"], rows["sr17"]["N"])
    for key in ("sr02", "sr04", "sr06"):
        p, n = band(b, "SR dPi/Pi_b", rows[key]["N"])
        add("SR dPi/Pi_b 68%% N=%.2f" % rows[key]["N"], "SR", p, n, rows[key]["dPi68"],
            rows[key]["N"])
    for key in ("usr07", "usr08", "usr09"):
        p, n = band(b, "USR dphi/phi_b", rows[key]["N"])
        add("USR dphi/phi_b 68%% N=%.2f" % rows[key]["N"], "USR early", p, n,
            rows[key]["dphi68"], rows[key]["N"])
    for key in ("usr06", "usr07"):
        p, n = band(b, "USR dK/K_b", rows[key]["N"])
        add("USR dK/K_b 68%% N=%.2f" % rows[key]["N"], "USR early", p, n, rows[key]["dK68"],
            rows[key]["N"])
    p, n = band(b, "USR dPi/Pi_b")
    add("USR dPi/Pi_b 68% end", "USR late", p, n, rows["usr40"]["dPi68"], rows["usr40"]["N"])
    p, n = band(b, "USR R^NR")
    add("USR R^NR 68% end", "USR late", p, n, rows["usr40"]["R68"], rows["usr40"]["N"])
    p, n = band(b, "USR R^NR", None, "100")
    add("USR R^NR 100% end", "USR late", p, n, rows["usr40"]["Rmaxdev"], rows["usr40"]["N"])
    out = {"items": items, "two_pi_3_4": (2 * math.pi) ** 0.75, "sqrt_4pi": math.sqrt(4 * math.pi)}
    for g in ("SR", "USR early", "USR late"):
        f = np.array([it["factor"] for it in items if it["group"] == g])
        out["group_" + g] = {"median": float(np.median(f)), "min": float(f.min()),
                             "max": float(f.max()), "n": int(f.size)}
    f_all = np.array([it["factor"] for it in items if it["group"] != "USR early"])
    out["median_SR_and_USR_late"] = float(np.median(f_all))
    if args.tests_run:
        t = json.load(open(os.path.join(SCR, args.tests_run, "tests.json")))
        out["tests"] = t
    for it in items:
        print("%-28s P1 %.4g (N %.2f)  ours %.4g (N %.2f)  P1/ours %.3f" %
              (it["name"], it["P1"], it["P1_N"], it["ours"], it["ours_N"], it["factor"]))
    for g in ("SR", "USR early", "USR late"):
        print(g, out["group_" + g])
    print("median SR + USR late:", out["median_SR_and_USR_late"])
    with open(os.path.join(args.out, "summary.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    figure(out, args, os.path.join(args.out, "fig_factor"))


def figure(out, args, path):
    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    cols = {"SR": PAL["blue"], "USR early": PAL["yellow"], "USR late": PAL["red"]}
    fig = plt.figure(figsize=(8, 3.8))
    ax = fig.add_axes([0.08, 0.36, 0.90, 0.60])
    items = out["items"]
    x = np.arange(len(items))
    for g, c in cols.items():
        sel = [i for i, it in enumerate(items) if it["group"] == g]
        ax.plot(x[sel], [items[i]["factor"] for i in sel], "o", color=c, ms=6,
                label="P1 (pixel) / ours, " + g)
    k = len(items)
    t = out.get("tests", {})
    if args.p1_h > 0 and t:
        for j, (lab, c) in enumerate((("Z1", PAL["blue"]), ("B1", PAL["red"]))):
            r = t["runs"].get(lab, {})
            if "H_plateau" in r:
                ax.plot([k + j], [math.sqrt(args.p1_h / r["H_plateau"])], "s", mfc="none",
                        color=c, ms=7, label="sqrt(P1 H plateau, eye / %s)" % lab)
        r = t["runs"].get("Z1", {})
        if args.p1_m > 0 and "M_plateau" in r:
            ax.plot([k + 2], [args.p1_m / r["M_plateau"]], "D", mfc="none", color=PAL["blue"],
                    ms=6, label="P1 M plateau (eye) / Z1")
    ax.axhline((2 * math.pi) ** 0.75, **figstyle.GUIDE)
    ax.axhline(math.sqrt(4 * math.pi), color="k", lw=1.0, ls=":")
    ax.text(len(items) + 2.6, (2 * math.pi) ** 0.75 * 1.02, r"$(2\pi)^{3/4}$", fontsize=8,
            ha="right")
    ax.text(len(items) + 2.6, math.sqrt(4 * math.pi) * 0.93, r"$\sqrt{4\pi}$", fontsize=8,
            ha="right")
    names = [it["name"] for it in items] + (["H (2nd order)", "H BSSN", "M"] if t else [])
    ax.set_xticks(np.arange(len(names)))
    ax.set_xticklabels(names, rotation=60, ha="right", fontsize=7)
    ax.set_ylabel("implied amplitude factor")
    ax.set_ylim(1.5, 7.5)
    ax.legend(loc="upper left", frameon=False, fontsize=7, ncol=2)
    figstyle.save(fig, path)


if __name__ == "__main__":
    main()
