#!/usr/bin/env python3
"""Seed scatter of the early USR one-point widths: read dumps 6-9 of the three 64^3 runs of
run_seeds.sh with this package's reader (amp_rows.Dump), against USF256 (rows.json of
E-20261201-152111-b18ce53) and P1's pixel readings (bands.json of E-20261201-152248-5502b82).
Writes seeds.json and fig_seeds.png.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from amp_rows import Dump, con_record, efolds_at, half68, contrast  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds-run", required=True)
    ap.add_argument("--rows-run", default="E-20261201-152111-b18ce53")
    ap.add_argument("--bands-run", default="E-20261201-152248-5502b82")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    res = {"runs": {}}
    for case in ("U0", "U1", "U2"):
        d0 = os.path.join(SCR, args.seeds_run, case)
        rec = con_record(os.path.join(d0, "usr.sf.con.hst"))
        out = []
        for i in (6, 7, 8, 9):
            p = os.path.join(d0, "usr.sf.%05d.dump" % i)
            if not os.path.exists(p):
                continue
            d = Dump(p)
            out.append({"i": i, "t": d.time, "N": efolds_at(rec, d.time),
                        "dphi68": half68(contrast(d.read("phi"))),
                        "dK68": half68(contrast(d.read("K")))})
        res["runs"][case] = out
        for o in out:
            print(case, "N=%.3f dphi68 %.4g dK68 %.4g" % (o["N"], o["dphi68"], o["dK68"]))
    rows = json.load(open(os.path.join(SCR, args.rows_run, "rows.json")))["detail"]
    res["USF256"] = [{"N": rows[k]["N"], "dphi68": rows[k]["dphi68"], "dK68": rows[k]["dK68"]}
                     for k in ("usr06", "usr07", "usr08", "usr09")]
    b = json.load(open(os.path.join(SCR, args.bands_run, "bands.json")))
    res["P1_pixel"] = {"dphi": [(r["N"], r["half_width"]) for r in b["USR dphi/phi_b"]["reads"]],
                       "dK": [(r["N"], r["half_width"]) for r in b["USR dK/K_b"]["reads"]]}
    # spread over seeds at each dump
    for j in range(4):
        v = [res["runs"][c][j]["dphi68"] for c in res["runs"] if len(res["runs"][c]) > j]
        k = [res["runs"][c][j]["dK68"] for c in res["runs"] if len(res["runs"][c]) > j]
        if v:
            print("dump %d: dphi max/min %.3f, dK max/min %.3f" % (6 + j, max(v) / min(v),
                                                                   max(k) / min(k)))
            res.setdefault("spread", []).append({"dump": 6 + j, "dphi_maxmin": max(v) / min(v),
                                                 "dK_maxmin": max(k) / min(k)})
    with open(os.path.join(args.out, "seeds.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    figure(res, os.path.join(args.out, "fig_seeds"))


def figure(res, path):
    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    fig = plt.figure(figsize=(8, 3.4))
    axes = [fig.add_axes([0.08, 0.15, 0.40, 0.78]), fig.add_axes([0.58, 0.15, 0.40, 0.78])]
    f = 3.9685778240728022
    for ax, key, pk, lab in ((axes[0], "dphi68", "dphi", r"$\delta\phi/\phi_b$"),
                              (axes[1], "dK68", "dK", r"$\delta K/K_b$")):
        for c, col in zip(("U0", "U1", "U2"), (PAL["blue"], PAL["yellow"], "0.4")):
            r = res["runs"][c]
            ax.plot([o["N"] for o in r], [o[key] * f for o in r], "o-", color=col, ms=4,
                    label="%s (64$^3$) x 3.97" % c)
        u = res["USF256"]
        ax.plot([o["N"] for o in u], [o[key] * f for o in u], "s--", color=PAL["red"], ms=4,
                label="USF256 x 3.97")
        p = np.array(res["P1_pixel"][pk])
        ax.plot(p[:, 0], p[:, 1], "kD", ms=5, label="P1 (pixel)")
        ax.set_xlabel(r"$\mathcal{N}$")
        ax.set_ylabel("68 per cent half-width of " + lab)
        ax.legend(loc="lower left", frameon=False, fontsize=7)
    figstyle.save(fig, path)


if __name__ == "__main__":
    main()
