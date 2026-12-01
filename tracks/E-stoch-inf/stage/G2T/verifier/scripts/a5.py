"""T3(v)/A5: the continuum-projector control (members PC, PCm of E-20261201-150553-0707bfd): rms of the odd part of
M_i over my rms(qh At) at every dump; with the stencil pair P1/PM beside it. Usage: python3 a5.py OUTDIR"""
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib  # noqa: E402
import figstyle  # noqa: E402

RB = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-150553-0707bfd"


def main(out):
    rows = []
    fs = {m: sorted(glob.glob(RB + "/%s/sr.sf.*.dump" % m)) for m in ("PC", "PCm", "P1", "PM")}
    for i in range(min(len(v) for v in fs.values())):
        d = {m: vlib.read_dump(fs[m][i]) for m in fs}
        r = dict(t=d["PC"]["time"])
        for name, (p, q) in dict(cont=("PC", "PCm"), sten=("P1", "PM")).items():
            N, L = d[p]["n"][0], d[p]["L"]
            dx = L / N
            oM = np.stack([(d[p]["f"][c] - d[q]["f"][c]) / 2 for c in ("Mx", "My", "Mz")])
            A = [[None] * 3 for _ in range(3)]
            for (a, b), an in zip(vlib.COMP, vlib.ANAMES):
                A[a][b] = A[b][a] = (d[p]["f"][an] - d[q]["f"][an]) / 2
            qhA = np.sqrt(np.mean(sum(vlib.dx1(A[a][b], b, dx) ** 2 for a in range(3) for b in range(3))))
            r[name] = float(np.sqrt(np.mean(np.sum(oM ** 2, axis=0))) / qhA)
        rows.append(r)
    res = dict(rows=rows, min_cont_after0=min(r["cont"] for r in rows if r["t"] > 0), cont_t0=rows[0]["cont"],
               A5_held=all(r["cont"] >= 1e-6 for r in rows if r["t"] > 0))
    with open(os.path.join(out, "a5.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    ax.semilogy([r["t"] for r in rows], [r["cont"] for r in rows], "o-", ms=3, label="continuum projector (PC/PCm)")
    ax.semilogy([r["t"] for r in rows], [r["sten"] for r in rows], "s-", ms=3, label="stencil projector (P1/PM)")
    ax.axhline(1e-6, color="k", ls="--", lw=0.8)
    ax.set_xlabel("t")
    ax.set_ylabel("rms odd M / rms(qh At)")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("T3(v) control", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_a5.png"), dpi=150)
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
