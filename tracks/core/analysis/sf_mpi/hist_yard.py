#!/usr/bin/env python3
"""History columns of N ranks against the legacy one-rank run, judged against the two
yardsticks (decision 0083 item 5), from the output of `t_mpi.py --groups yard`.

    hist_yard.py OUT YARD_DIR

For every case <base> (directories <base>_s1l the legacy one-rank run, _m4 four ranks, _y1
the step changed by 1e-12, _y2 the build without contraction) and every history file: per
column D = largest relative difference of _m4 to _s1l over the records, Y1, Y2 the same for
the yardsticks.  A column whose values stay below 1e-13 in absolute size is judged in
absolute difference.  Holds if D <= 10 max(Y1, Y2), or D is below the floor (1e-15 relative,
1e-13 absolute).  Constraint residuals are differences of large terms: their columns move
by far more than the fields do, in the yardsticks as well.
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

FACTOR = 10.0


def col_dist(p1, p2):
    a, b = T.table(p1), T.table(p2)
    if a.shape != b.shape:
        return None
    den = np.maximum(np.abs(a), np.abs(b))
    rel = np.where(den > 1e-300, np.abs(a - b)/np.maximum(den, 1e-300), 0.0)
    return rel.max(axis=0), np.abs(a - b).max(axis=0), den.max(axis=0)


def field_rows(ref, other, y1, y2):
    """per dump and field: [dump, field, largest |difference| of other to ref, the same over the
    rms of the field (D), Y1, Y2 formed like D, the difference in units of eps max|field| (eps
    = 2^-52), holds as written (D <= 1e-13 or D <= 10 max(Y1, Y2)), holds with the absolute
    floor of 4 eps max|field| beside it]"""
    rows = []
    o = T.outputs(ref)
    for name in sorted(k for k in o if T.is_dump(k)):
        a, _ = T.read_dump(o[name])

        def rd(d):
            p = os.path.join(d, name)
            return T.read_dump(p)[0] if os.path.exists(p) else None
        b, c1, c2 = rd(other), rd(y1), rd(y2)
        if b is None:
            continue
        for f in T.FIELDS:
            if f not in a or f not in b:
                continue
            sc = float(np.std(a[f])) or float(np.max(np.abs(a[f]))) or 1.0
            mag = float(np.max(np.abs(a[f])))
            dabs = float(np.max(np.abs(a[f] - b[f])))
            yy = [float(np.max(np.abs(a[f] - c[f])))/sc if (c is not None and f in c) else 0.0 for c in (c1, c2)]
            ulps = dabs/(2.0**-52*mag) if mag > 0 else 0.0
            d = dabs/sc
            written = d <= 1e-13 or d <= FACTOR*max(yy)
            rows.append([name, f, dabs, d, yy[0], yy[1], ulps, bool(written), bool(written or ulps <= 4.0)])
    return rows


def main():
    out, yard = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    bases = sorted(os.path.basename(d)[:-4] for d in glob.glob(os.path.join(yard, "*_s1l")))
    res, ck = {}, {}
    for base in bases:
        d = lambda t: os.path.join(yard, base + "_" + t)   # noqa: E731
        for h in sorted(glob.glob(os.path.join(d("s1l"), "*.hst"))):
            name = os.path.basename(h)
            D = col_dist(h, os.path.join(d("m4"), name))
            Y1 = col_dist(h, os.path.join(d("y1"), name))
            Y2 = col_dist(h, os.path.join(d("y2"), name))
            if D is None or Y1 is None or Y2 is None:
                ck["%s %s: shapes" % (base, name)] = False
                continue
            rows, ok = [], True
            for c in range(len(D[0])):
                small = D[2][c] < 1e-13
                dv = float(D[1][c] if small else D[0][c])
                y1 = float(Y1[1][c] if small else Y1[0][c])
                y2 = float(Y2[1][c] if small else Y2[0][c])
                hold = dv <= FACTOR*max(y1, y2) or dv <= (1e-13 if small else 1e-15)
                rows.append([c + 1, "absolute" if small else "relative", dv, y1, y2, float(D[2][c]), bool(hold)])
                ok = ok and hold
            res["%s %s" % (base, name)] = rows
            worst = max(rows, key=lambda r: r[2]/max(r[3], r[4], 1e-300) if r[2] > 0 else 0.0)
            big = max(rows, key=lambda r: r[2] if r[1] == "relative" else 0.0)
            ck["%s %s: %d columns within ten times the larger yardstick (largest relative difference %.1e in "
               "column %d, where Y1 %.1e, Y2 %.1e; largest D/Y %.2g in column %d)"
               % (base, name, len(rows), big[2], big[0], big[3], big[4],
                  worst[2]/max(worst[3], worst[4], 1e-300), worst[0])] = ok
    fres = {}
    for base in bases:
        d = lambda t: os.path.join(yard, base + "_" + t)   # noqa: E731
        rows = field_rows(d("s1l"), d("m4"), d("y1"), d("y2"))
        fres[base] = rows
        late = [r for r in rows if not r[0].endswith("00000.dump") and max(r[4], r[5]) > 0]
        wr = max((r[3]/max(r[4], r[5]) for r in late), default=0.0)
        first = [r for r in rows if r[0].endswith("00000.dump")]
        ck["%s fields, as written (D <= 10 max(Y1, Y2) or D <= 1e-13 of the rms): fails in %d of %d parts; largest "
           "D/Y after the slice %.3g; at the slice largest difference %.2g eps max|field|"
           % (base, sum(not r[7] for r in rows), len(rows), wr, max((r[6] for r in first), default=0.0))] = all(
               r[7] for r in rows)
        ck["%s fields, with the absolute floor 4 eps max|field| beside the rule" % base] = all(r[8] for r in rows)
    res["fields"] = fres
    json.dump(dict(checks=ck, numbers=res, all_ok=all(ck.values())), open(os.path.join(out, "hist_yard.json"), "w"),
              indent=1)
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    keys = [k for k in sorted(res) if k.endswith(".sf.hst") or k.endswith(".sf.con.hst")][:8]
    fig, axs = plt.subplots(2, 4, figsize=(fs.FULL_WIDTH*1.5, 5.6), squeeze=False)
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.09, top=0.94, wspace=0.28, hspace=0.34)
    for ax, k in zip(axs.ravel(), keys):
        rows = res[k]
        x = np.array([r[0] for r in rows])
        for c, col, mk, lab in ((3, fs.PAL["blue"], "s", "Y1: step"), (4, fs.PAL["green"], "^", "Y2: no contraction"),
                                (2, fs.PAL["red"], "o", "D: 4 ranks")):
            y = np.array([r[c] for r in rows])
            ax.plot(x[y > 0], y[y > 0], ls="none", marker=mk, ms=4, color=col, label=lab)
            ax.plot(x[y <= 0], np.full((y <= 0).sum(), 1e-18), ls="none", marker=mk, ms=4, mfc="none", color=col)
        ax.set_yscale("log")
        ax.set_ylim(3e-19, 10.0)
        ax.set_title(k, fontsize=8)
        ax.set_xlabel("column")
    axs[0][0].set_ylabel("difference to the legacy one-rank run")
    axs[1][0].set_ylabel("difference to the legacy one-rank run")
    axs[0][0].legend(loc="upper left", fontsize=6)
    fs.save(fig, os.path.join(out, "fig_hist_yard"))
    for k, v in ck.items():
        print("%-4s %s" % ("ok" if v else "FAIL", k))
    return 0 if all(ck.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
