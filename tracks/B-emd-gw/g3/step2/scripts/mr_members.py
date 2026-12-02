#!/usr/bin/env python3
"""G3-5 (scope/SCOPE_G3.md section 10): the momentum-constraint level Mr (pop.cstat.hst column 16) at
a = 49, 66, 100, 132 of every step-1 and step-2 member at 128^3 and 64^3, so that the seed-2 members
(q0158) are read beside the seed-1 members of equal amplitude and sampling. Writes mr.json, mr.png.

    python3 mr_members.py OUT
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "g3", "step01", "scripts"))
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
import read_step1 as rs              # noqa: E402
from analyze_gr import read_hst      # noqa: E402
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = rs.S
B158 = f"{S}/B-20261202-174402-1199833"
RUNS = {  # label: (directory, sigma1, sampling, seed)
    "gd1 0.014 1ppc s1": (f"{S}/B-20261124-210431-6bf48af", 0.014, 1, 1),
    "S-a 0.028 1ppc s1": (f"{S}/B-20261201-123634-1957b7e", 0.028, 1, 1),
    "S2a 0.014 1ppc s2": (f"{B158}/S2a", 0.014, 1, 2),
    "S2b 0.028 1ppc s2": (f"{B158}/S2b", 0.028, 1, 2),
    "q0107 0.014 8ppc s1": (f"{S}/B-20261128-034731-640f4f4", 0.014, 8, 1),
    "A2 0.028 8ppc s1": (f"{S}/B-20261202-173156-90320c8", 0.028, 8, 1),
    "M64a 0.014 64^3": (f"{S}/B-20261202-065800-c054938", 0.014, 8, 1),
    "M64b 0.028 64^3": (f"{B158}/M64b", 0.028, 8, 1),
}
EP = (16.0, 25.0, 32.0, 49.0, 66.0, 100.0, 132.0)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {}
    fs.use_style()
    fig, ax = plt.subplots(figsize=(7, 4.3))
    for lab, (d, s1, ppc, seed) in RUNS.items():
        c = read_hst([os.path.join(d, "pop.cstat.hst")])
        t, mr = c[:, 0], c[:, 15]
        a = np.array([float(rs.rc.vlib.scale(x)) for x in t])
        row = {}
        for e in EP:
            i = int(np.argmin(np.abs(a - e)))
            if abs(a[i] - e) / e < 0.05:
                row[e] = float(mr[i])
        res[lab] = row
        ax.plot(a, mr, "-" if seed == 1 else "--", lw=1.4 if ppc == 8 else 0.9, label=lab)
        print(lab, {k: round(v, 4) for k, v in row.items()}, flush=True)
    ax.axhline(0.10, c="k", lw=0.7, ls=":", label="G3-5 bound 0.10 at a = 132")
    ax.set_xscale("log")
    ax.set_xlabel("a")
    ax.set_ylabel(r"$M_r$ (pop.cstat.hst column 16)")
    ax.set_xlim(4, 150)
    ax.legend(fontsize=6.5)
    ax.set_title("momentum-constraint level of the G3 members")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "mr.png"), dpi=130)
    json.dump(res, open(os.path.join(out, "mr.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
