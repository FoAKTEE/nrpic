#!/usr/bin/env python3
"""Reader of fq_scan.sh against Track C's scan run C-20261202-055316-dc12714 (A340/g16, g32):
area and mean expansion of the 48 round spheres per angular grid; figure.
usage: fq_read.py <fq_run_dir> <out_dir>"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../python"))
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
C = "/data/haiyangw/nrpic/scratch/C-sidm/C-20261202-055316-dc12714/A340"


def scan(path):
    rows = [l.split() for l in open(path) if l.startswith("scan")]
    first = {}
    for r in rows:              # the first scan of the file (one search)
        i = int(r[1])
        if i not in first:
            first[i] = (float(r[2]), float(r[3]), float(r[4]))
    k = sorted(first)
    return np.array([first[i] for i in k])


cases = {"C g16 (ntheta 17, lmax 16)": f"{C}/g16/cc.horizon_verbose_0.txt",
         "C g32 (ntheta 33, lmax 32)": f"{C}/g32/cc.horizon_verbose_0.txt",
         "q17l16": f"{RUN}/q17l16/cc.horizon_verbose_0.txt",
         "q33l16": f"{RUN}/q33l16/cc.horizon_verbose_0.txt",
         "q65l32": f"{RUN}/q65l32/cc.horizon_verbose_0.txt"}
d = {k: scan(v) for k, v in cases.items() if os.path.exists(v)}
ref = d["C g32 (ntheta 33, lmax 32)"]
res = {}
for k, a in d.items():
    res[k] = {"r": a[:, 0].tolist(), "area": a[:, 1].tolist(), "hmean": a[:, 2].tolist(),
              "max_rel_area_vs_g32": float(np.max(np.abs(a[:, 1] / ref[:, 1] - 1))),
              "max_abs_hmean_vs_g32": float(np.max(np.abs(a[:, 2] - ref[:, 2])))}
    # zero of the mean expansion (first sign change, linear in r) and its area mass
    r, A, H = a[:, 0], a[:, 1], a[:, 2]
    z = [i for i in range(len(H) - 1) if H[i] * H[i + 1] <= 0]
    if z:
        i = z[0]
        f = H[i] / (H[i] - H[i + 1])
        rz, Az = r[i] + f * (r[i + 1] - r[i]), A[i] + f * (A[i + 1] - A[i])
        res[k]["zero_r"], res[k]["zero_mass"], res[k]["n_zero"] = float(rz), float(np.sqrt(Az / (16 * np.pi))), len(z)
    print(f"{k:28s} max|area/g32-1| {res[k]['max_rel_area_vs_g32']:.3e}  "
          f"max|H-H_g32| {res[k]['max_abs_hmean_vs_g32']:.3e}  zero r {res[k].get('zero_r', float('nan')):.4f} "
          f"area mass {res[k].get('zero_mass', float('nan')):.4f} sign changes {res[k].get('n_zero', 0)}")
json.dump(res, open(os.path.join(OUT, "fq_read.json"), "w"), indent=1)
figstyle.use_style()
fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6))
for k, a in d.items():
    ax[0].plot(a[:, 0], a[:, 2], marker=".", ms=3, lw=0.8, label=k)
    ax[1].plot(a[:, 0], a[:, 2] - ref[:, 2], marker=".", ms=3, lw=0.8, label=k)
ax[0].axhline(0, color="0.6", lw=0.6)
ax[0].set_xlabel("coordinate radius of the round sphere [M]"); ax[0].set_ylabel("mean expansion")
ax[1].set_xlabel("coordinate radius [M]"); ax[1].set_ylabel("mean expansion - C g32")
ax[0].legend(fontsize=6)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_fq_scan.png"), dpi=150)
print("figure", os.path.join(OUT, "fig_fq_scan.png"))
