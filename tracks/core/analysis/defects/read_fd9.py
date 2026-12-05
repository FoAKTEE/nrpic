#!/usr/bin/env python3
"""A-T5: Track E's decks, homogeneous (the lead's FD-9), on the new build against the release
core-v0.12 and against the release source built without contraction: per deck the maximum over
the common rows of |Pi_b(new) - Pi_b(other)|/max|Pi_b| and the same for <Pi>.

  read_fd9.py <new run dir> <release run dir (v12_*)> <no-contraction run dir (nofma_*)> <outdir>
"""
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "python"))
sys.path.insert(0, str(HERE))
from read_a import read_hst             # noqa: E402
from nrpic import figstyle              # noqa: E402
figstyle.use_style()
import matplotlib                       # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt         # noqa: E402


def one(d):
    f = sorted(glob.glob(os.path.join(d, "*.sf.hst")))
    return read_hst(f[0]) if f else None


def main():
    new, rel, nof, out = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    for i, name in enumerate(("usr32", "sr32", "f11", "f4R")):
        hn = one(os.path.join(new, "new_" + name))
        row = {}
        for tag, d in (("release", os.path.join(rel, "v12_" + name)),
                       ("no_contraction", os.path.join(nof, "nofma_" + name))):
            ho = one(d)
            if hn is None or ho is None:
                row[tag] = "missing"
                continue
            n = min(len(hn["time"]), len(ho["time"]))
            dt = float(np.max(np.abs(hn["time"][:n] - ho["time"][:n])))
            r = dict(rows=int(n), t_end=float(hn["time"][n-1]), max_dt=dt)
            for k in ("Pi_b", "<Pi>"):
                sc = max(float(np.max(np.abs(ho[k][:n]))), 1e-300)
                r[k] = float(np.max(np.abs(hn[k][:n] - ho[k][:n]))/sc)
            r["min_abs_Pi_b"] = float(np.min(np.abs(ho["Pi_b"][:n])))
            row[tag] = r
            if tag == "release":
                sc = np.max(np.abs(ho["Pi_b"][:n]))
                ax.semilogy(ho["time"][:n], np.abs(hn["Pi_b"][:n] - ho["Pi_b"][:n])/sc + 1e-18,
                            color=f"C{i}", lw=1.0, label=name)
        res[name] = row
    ax.set_xlabel("$t$")
    ax.set_ylabel(r"$|\Pi_b^{\rm new}-\Pi_b^{\rm v0.12}|/\max|\Pi_b|$")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "fig_fd9_new.png", dpi=200)
    fig.savefig(out / "fig_fd9_new.pdf")
    (out / "read_fd9.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
