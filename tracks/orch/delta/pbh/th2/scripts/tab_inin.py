"""Table of the in-in results from th2/results/inin_<tag>.{npz,json} (post-processing, no new numbers).
  python tab_inin.py RESULTS   -> RESULTS/inin_table.json and a printout."""
import json
import os
import sys

import numpy as np

TAGS = ["1e-3", "2e-3", "5e-3", "1e-2", "1.5e-2", "2e-2"]
res = sys.argv[1]
out = {}
for t in TAGS:
    p = os.path.join(res, f"inin_{t}.npz")
    if not os.path.exists(p):
        continue
    d = np.load(p)
    j = json.load(open(os.path.join(res, f"inin_{t}.json")))
    nl, tri, f, fb = d["nlist"], d["tri"], d["f"], d["fbulk"]
    n = nl[tri]                                   # (ntri, 3), sorted n1 <= n2 <= n3, in units of the box; k_p = 4
    row = {}

    def get(a, b, c):
        m = (np.abs(n[:, 0] - a) < 1e-9) & (np.abs(n[:, 1] - b) < 1e-9) & (np.abs(n[:, 2] - c) < 1e-9)
        i = np.flatnonzero(m)
        return (float(f[i[0]]), float(fb[i[0]])) if i.size else None
    for x in (1, 2, 4, 8, 16, 32):
        row[f"eq_{x/4:g}"] = get(x, x, x)
    for x in (1, 2, 4, 8, 16):
        row[f"fold_{x/4:g}"] = get(x, x, 2*x)
    for x in (4, 8, 16, 32):
        row[f"sq_{x/4:g}"] = get(1, x, x)
    box = n[:, 2] <= 32
    hi = box & (n[:, 0] >= 8)
    row["box"] = dict(n=int(box.sum()), fmin=float(f[box].min()), fmax=float(f[box].max()),
                      argmin=[float(v) for v in n[box][np.argmin(f[box])]],
                      bulk_min=float(fb[box].min()), bulk_max=float(fb[box].max()))
    row["k_ge_2kp"] = dict(n=int(hi.sum()), fmin=float(f[hi].min()), fmax=float(f[hi].max()), mean=float(f[hi].mean()))
    tf = d["t_f"]
    tn = d["times"]
    ip = 1 if tf.ndim == 2 and tf.shape[0] == 3 else None
    y = tf[ip] if ip is not None else tf[:, 1]
    yb = d["t_fbulk"][ip] if ip is not None else d["t_fbulk"][:, 1]
    k = int(np.nanargmax(y))
    row["tdep_peak"] = dict(fmax=float(y[k]), n_at=float(tn[k]), final=float(y[-1]),
                            bulk_abs_max_after_1p5=float(np.nanmax(np.abs(yb[tn > 1.5]))))
    row["kp_over_kref"] = j["kp"]
    row["p_peak"] = j["p_peak"]
    row["feps_abs_max_box"] = j["feps_abs_max_box"]
    row["squeezed_1e4"] = [(s[0], s[2], s[3]) for s in j["squeezed"] if s[1] == 1e4] if isinstance(j["squeezed"][0], list) else j["squeezed"]
    row["slow_roll"] = j["slow_roll"]
    row["variations"] = j["variations"]
    out[t] = row
    print(t, json.dumps({k: v for k, v in row.items() if k not in ("squeezed_1e4", "variations")}))
json.dump(out, open(os.path.join(res, "inin_table.json"), "w"), indent=1)
