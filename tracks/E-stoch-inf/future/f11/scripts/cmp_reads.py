#!/usr/bin/env python3
"""Two reads of the same box compared cell by cell (F11, JOURNAL entry 13).

    cmp_reads.py OUT --a NPZ --b NPZ --label NAME [--tstar 1,2,3,4]

NPZ: read_run.py outputs of two members with the same draws (e.g. the dump cadence 0.1 with the full
dump against 0.2 with the lean dump).  Per slice: rms of dN_a - dN_b over the cells flagged in neither,
relative to rms(dN_b - mean); the moments of both; the same for alpha - 1.
Writes OUT/<label>.json.
"""
import argparse
import json
import os

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--a", required=True)
ap.add_argument("--b", required=True)
ap.add_argument("--label", default="cmp")
ap.add_argument("--tstar", default="1,2,3,4")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
A, B = np.load(a.a), np.load(a.b)


def mom(x):
    c = x - x.mean()
    s = c.std()
    return dict(std=float(s), skew=float(np.mean(c ** 3) / s ** 3), exkurt=float(np.mean(c ** 4) / s ** 4 - 3))


res = dict(a=a.a, b=a.b, slices={})
for ts in a.tstar.split(","):
    k = f"{float(ts):g}"
    ok = ~(A[f"none_{k}"] | A[f"backward_{k}"] | B[f"none_{k}"] | B[f"backward_{k}"])
    row = dict(cells=int(ok.sum()))
    for q in ("dN", "alpha"):
        x, y = A[f"{q}_{k}"][ok], B[f"{q}_{k}"][ok]
        xc, yc = x - x.mean(), y - y.mean()
        row[q] = dict(rms_diff=float(np.std(x - y)), rel=float(np.std(xc - yc) / np.std(yc)), a=mom(x), b=mom(y))
    res["slices"][k] = row
    print(k, row["cells"], "dN rms diff %.3g rel %.3g skew %.4f %.4f | alpha rel %.3g" % (
        row["dN"]["rms_diff"], row["dN"]["rel"], row["dN"]["a"]["skew"], row["dN"]["b"]["skew"], row["alpha"]["rel"]))
json.dump(res, open(os.path.join(a.out, f"{a.label}.json"), "w"), indent=1)
