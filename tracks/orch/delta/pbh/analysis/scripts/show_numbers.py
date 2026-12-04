"""Print the numbers of the cached cases (PBH_CASE_CACHE) that the journal quotes. Usage: show_numbers.py DIR"""
import glob
import os
import sys

import numpy as np

np.set_printoptions(precision=4, linewidth=160)


def short(v):
    if isinstance(v, np.ndarray):
        return v if v.size <= 12 else f"<array {v.shape}>"
    if isinstance(v, dict):
        return {k: short(x) for k, x in v.items()}
    if isinstance(v, list):
        return [short(x) for x in v] if len(v) <= 12 else f"<list {len(v)}>"
    if isinstance(v, float):
        return float(f"{v:.6g}")
    return v


for path in sorted(glob.glob(os.path.join(sys.argv[1], "*.npy"))):
    r = np.load(path, allow_pickle=True).item()
    print("==", os.path.basename(path))
    for k, v in r.items():
        if k in ("rep_ests", "rep_ses", "counts", "curve"):
            continue
        print("  ", k, ":", short(v))
