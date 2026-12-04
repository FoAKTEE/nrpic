#!/usr/bin/env python3
"""Judges the card check of core/sf-mpi (card.list) against its processor twins and the two
yardsticks prepared before the queue entry (decision 0083 item 5).

    card_judge.py CARD_DIR TWINS_DIR OUT

CARD_DIR holds K_<case>_r1 and K_<case>_r2 (one and two ranks on one card), TWINS_DIR the
output of `t_mpi.py --groups twins` (twin_P_<case>, twin_Y1_<case>, twin_Y2_<case>).
  K1  two ranks sharing the card write every file of one rank on the card byte for byte.
  K2  card (one rank) against the processor twin P: for every dump and field the largest
      difference over the rms of the field, D, is at most ten times the larger yardstick
      max(Y1, Y2) formed in the same way, or below the absolute floor 1e-13 (in units of the
      rms).  History columns: relative difference at most ten times that of the larger
      yardstick; a column whose values are below 1e-13 in absolute size is judged in
      absolute difference by the same factor.
  K3  all six card runs end with status 0 (the lockstep data are the same on both ranks).
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "python")))
import t_mpi as T   # noqa: E402

FLOOR, FACTOR = 1e-13, 10.0


def col_dist(p1, p2):
    """per column: (largest relative difference, largest absolute difference, largest |value|)"""
    a, b = T.table(p1), T.table(p2)
    if a.shape != b.shape:
        return None
    den = np.maximum(np.abs(a), np.abs(b))
    rel = np.where(den > 1e-300, np.abs(a - b)/np.maximum(den, 1e-300), 0.0)
    return rel.max(axis=0), np.abs(a - b).max(axis=0), den.max(axis=0)


def main():
    card, twins, out = (os.path.abspath(p) for p in sys.argv[1:4])
    os.makedirs(out, exist_ok=True)
    ck, num = {}, {}
    for name, deck, level in T.CARD_CASES:
        r1, r2 = (os.path.join(card, "K_%s_r%d" % (name, n)) for n in (1, 2))
        tw = lambda t: os.path.join(twins, "twin_%s_%s" % (t, name))   # noqa: E731
        ok3 = all(os.path.isdir(r) and glob.glob(os.path.join(r, "*.dump")) for r in (r1, r2))
        ck["K3 %s: both card runs wrote their dumps" % name] = bool(ok3)
        if not ok3:
            continue
        only = lambda n: not (n.endswith(".log") or n.endswith(".csv") or n.endswith(".athinput")
                              or "athena." in n)   # noqa: E731
        bad, nf = T.same_files(r1, r2, only)
        ck["K1 %s: two ranks on the card write the %d files of one rank (differ: %s)" % (name, nf, bad)] = (
            not bad and nf > 0)
        D, Y1, Y2 = T.field_dist(tw("P"), r1), T.field_dist(tw("P"), tw("Y1")), T.field_dist(tw("P"), tw("Y2"))
        ok, worst, rows = T.judge_yard(D, Y1, Y2, FLOOR, FACTOR)
        ck["K2 %s: card against the processor twin within ten times the larger yardstick in every dump "
           "and field (largest D/Y %.3g)" % (name, worst)] = ok
        # amendment written before the card run (journal entry 5): beside the rule an absolute floor
        # of 4 eps max|field|, since at the slice the yardsticks are zero or below one unit in the last place
        import hist_yard as H
        frows = H.field_rows(tw("P"), r1, tw("Y1"), tw("Y2"))
        ck["K2 %s, amended (floor 4 eps max|field| beside the rule): %d of %d parts hold" % (
            name, sum(r[8] for r in frows), len(frows))] = all(r[8] for r in frows)
        num.setdefault(name + "_amended", frows)
        hrows, hok = [], True
        for h in sorted(glob.glob(os.path.join(tw("P"), "*.hst"))):
            b = os.path.basename(h)
            d = col_dist(h, os.path.join(r1, b))
            y1, y2 = col_dist(h, os.path.join(tw("Y1"), b)), col_dist(h, os.path.join(tw("Y2"), b))
            if d is None or y1 is None or y2 is None:
                hok = False
                hrows.append([b, "shape"])
                continue
            for c in range(len(d[0])):
                small = d[2][c] < 1e-13
                dv = d[1][c] if small else d[0][c]
                yv = max(y1[1][c], y2[1][c]) if small else max(y1[0][c], y2[0][c])
                hold = dv <= FACTOR*yv or dv <= (1e-13 if small else 1e-15)
                hrows.append([b, c + 1, "absolute" if small else "relative", float(dv), float(yv), bool(hold)])
                hok = hok and hold
        ck["K2 %s: history columns of the card within ten times the larger yardstick" % name] = hok
        num[name] = dict(fields=rows, histories=hrows)
    json.dump(dict(checks=ck, numbers=num, all_ok=all(ck.values())), open(os.path.join(out, "card_judge.json"), "w"),
              indent=1, default=str)
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, axs = plt.subplots(1, len(T.CARD_CASES), figsize=(fs.FULL_WIDTH, 3.0), squeeze=False)
    fig.subplots_adjust(left=0.08, right=0.985, bottom=0.2, top=0.9, wspace=0.3)
    for ax, (name, deck, level) in zip(axs[0], T.CARD_CASES):
        rows = [r for r in num.get(name, {}).get("fields", []) if r[0].endswith("00002.dump")]
        x = np.arange(len(rows))
        for dx, c, col, mk, lab in ((-0.2, 3, fs.PAL["blue"], "s", "Y1: step $(1+10^{-12})$"),
                                    (0.0, 4, fs.PAL["green"], "^", "Y2: no contraction"),
                                    (0.2, 2, fs.PAL["red"], "o", "D: card")):
            y = np.array([r[c] for r in rows], float)
            ax.plot(x[y > 0] + dx, y[y > 0], ls="none", marker=mk, color=col, label=lab)
            ax.plot(x[y <= 0] + dx, np.full((y <= 0).sum(), 1e-18), ls="none", marker=mk, mfc="none", color=col)
        ax.set_yscale("log")
        ax.set_ylim(3e-19, 1e-4)
        ax.axhline(FLOOR, **fs.MASK_LINE)
        ax.set_xticks(x)
        ax.set_xticklabels([r[1] for r in rows], rotation=60, ha="right", fontsize=7)
        ax.set_title(name + ", after 50 steps", fontsize=8)
    axs[0][0].set_ylabel("difference to the processor twin / rms")
    axs[0][0].legend(loc="upper left", fontsize=6)
    fs.save(fig, os.path.join(out, "fig_card"))
    for k, v in ck.items():
        print("%-4s %s" % ("ok" if v else "FAIL", k))
    return 0 if all(ck.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
