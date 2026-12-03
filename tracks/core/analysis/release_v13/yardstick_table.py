#!/usr/bin/env python3
"""Decision 0083 item 3: the table of every failed part of the card checks of core-v0.13.

    python3 yardstick_table.py <out> --d-k2 J --y-k2 J --d-kf DIR --y-kf DIR --d-nd J --y-nd J

Reads only what the judging scripts wrote: k2b_card.json (q0156), <member>/k2b_card.json of
kf_card.py (q0167) and nd_card.json (q0171), once with the card in the card's place (the first
release session's judge runs: D) and once with the processor run of the contraction-off build
in the card's place (Y). No new measure: each part's quantity is the number the script
computes for that clause, card against processor.
  K3 (ii): max over common records of |x - x_base|/|x_base| (rms(H));
  K3 (i):  median of the same (rms|M|, C_64);
  K4:      |q/q_proc - 1| at the failing cycle;
  q0171 K2, column 16 of the last .sf.con.hst record: |x - x_P| in ABSOLUTE size (item 3(d)).
Part HELD (restated) if D <= 10 Y (factor fixed by decision 0083). Writes yardstick.json,
yardstick.md (the table) and fig_yardstick.png/pdf; prints the table.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs   # noqa: E402

FACTOR = 10.0


def load(p):
    return json.load(open(p))


def k3(j, lab, col, which):
    return j["labels"][lab]["records"][col][which]


def k4(j, cycle):
    for r in j["K4"]["rows"]:
        if r["cycle"] == cycle:
            return r["dev"]
    raise KeyError(cycle)


def col16(j, case):
    r = j[case]["rows"]["con column 16"]
    return abs(r["card"] - r["proc"]), r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--d-k2", required=True)
    ap.add_argument("--y-k2", required=True)
    ap.add_argument("--d-kf", required=True)
    ap.add_argument("--y-kf", required=True)
    ap.add_argument("--d-nd", required=True)
    ap.add_argument("--y-nd", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dk2, yk2 = load(a.d_k2), load(a.y_k2)
    parts = []

    def add(entry, clause, d, y, old, kind="relative"):
        parts.append(dict(entry=entry, part=clause, D=float(d), Y=float(y), kind=kind,
                          ratio=(float(d)/float(y) if y > 0 else float("inf")),
                          held=bool(d <= FACTOR*y), old_bound=old))

    for lab in ("C_BP", "C_BM"):
        add("q0156", "K3(ii) rms(H) max, %s" % lab, k3(dk2, lab, "rmsH", "max_card"),
            k3(yk2, lab, "rmsH", "max_card"), 3*k3(dk2, lab, "rmsH", "max_real"))
    add("q0156", "K3(i) rms|M| median, C_64", k3(dk2, "C_64", "rmsM", "median_card"),
        k3(yk2, "C_64", "rmsM", "median_card"), 3*k3(dk2, "C_64", "rmsM", "median_real"))
    for c in (21,):
        row = [r for r in dk2["K4"]["rows"] if r["cycle"] == c][0]
        add("q0156", "K4 cycle %d" % c, k4(dk2, c), k4(yk2, c), max(3*row["spread"], 1e-6))
    for m in ("pi", "flow", "time"):
        dj = load(os.path.join(a.d_kf, m, "k2b_card.json"))
        yj = load(os.path.join(a.y_kf, m, "k2b_card.json"))
        for lab, nm in (("C_BP", "C_%s_P" % m), ("C_BM", "C_%s_M" % m)):
            add("q0167", "K3(ii) rms(H) max, %s" % nm, k3(dj, lab, "rmsH", "max_card"),
                k3(yj, lab, "rmsH", "max_card"), 3*k3(dj, lab, "rmsH", "max_real"))
        for c in {"pi": (11,), "flow": (17, 25), "time": ()}[m]:
            row = [r for r in dj["K4"]["rows"] if r["cycle"] == c][0]
            add("q0167", "K4 %s cycle %d" % (m, c), k4(dj, c), k4(yj, c),
                max(3*row["spread"], 1e-6))
    dnd, ynd = load(a.d_nd), load(a.y_nd)
    for case in ("SRi", "USi"):
        d, rd = col16(dnd, case)
        y, ry = col16(ynd, case)
        if rd["proc"] != ry["proc"]:
            raise SystemExit("processor base differs between the two judge runs")
        sp = max(abs(rd["up"] - rd["proc"]), abs(rd["down"] - rd["proc"]), 1e-13*abs(rd["proc"]))
        add("q0171", "K2 column 16, %s (|x - P|, absolute; value %.3e)" % (case, rd["proc"]),
            d, y, 10*sp, kind="absolute")
    ok = all(p["held"] for p in parts)
    json.dump(dict(parts=parts, factor=FACTOR, all_held=ok), open(os.path.join(a.out, "yardstick.json"), "w"),
              indent=1)
    lines = ["| entry | part | D (card - processor) | Y (contraction off - processor) | D/Y | "
             "bound as written | verdict by 0083 |", "|---|---|---|---|---|---|---|"]
    for p in parts:
        lines.append("| %s | %s | %.3e | %.3e | %.2f | %.2e | %s |" % (
            p["entry"], p["part"], p["D"], p["Y"], p["ratio"], p["old_bound"],
            "HELD (restated)" if p["held"] else "STAYS FAILED"))
    open(os.path.join(a.out, "yardstick.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("ALL PARTS HELD" if ok else "NOT ALL PARTS HELD:",
          [p["entry"] + " " + p["part"] for p in parts if not p["held"]])

    fs.use_style()
    import matplotlib.pyplot as plt
    import numpy as np
    fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 4.2), gridspec_kw=dict(width_ratios=[3, 2]))
    x = np.arange(len(parts))
    col = [{"q0156": fs.PAL["blue"], "q0167": fs.PAL["green"], "q0171": fs.PAL["orange"]}[p["entry"]]
           for p in parts]
    ax = axs[0]
    ax.semilogy(x, [p["D"] for p in parts], "o", color=fs.PAL["red"], label="D: card $-$ processor")
    ax.semilogy(x, [p["Y"] for p in parts], "s", mfc="none", color="k",
                label="Y: contraction off $-$ processor")
    ax.semilogy(x, [FACTOR*p["Y"] for p in parts], "_", ms=14, color="k", label="10 Y (the bound)")
    ax.semilogy(x, [p["old_bound"] for p in parts], "x", color="grey", label="bound as written")
    ax.set_xticks(x)
    ax.set_xticklabels(["%d" % (i + 1) for i in x])
    for t, c in zip(ax.get_xticklabels(), col):
        t.set_color(c)
    ax.set_xlabel("part (blue q0156, green q0167, orange q0171: absolute)")
    ax.set_ylabel("difference in the clause's quantity")
    ax.legend(fontsize=6)
    ax = axs[1]
    ax.semilogy(x, [p["ratio"] for p in parts], "o", color=fs.PAL["red"])
    ax.axhline(FACTOR, color="k", lw=0.8)
    ax.text(0, FACTOR*1.15, "D = 10 Y", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(["%d" % (i + 1) for i in x])
    ax.set_xlabel("part")
    ax.set_ylabel("D / Y")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_yardstick"))
    plt.close(fig)


if __name__ == "__main__":
    main()
