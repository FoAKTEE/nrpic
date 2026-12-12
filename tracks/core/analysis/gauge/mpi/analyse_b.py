#!/usr/bin/env python3
"""Absolute differences of the binary dumps of test b (tracks/core/JOURNAL-delta-gauge.md entry 4).

    analyse_b.py <t_b.sh output dir> <out.json> [<set> ...]   (default: every set directory with np1)

For each set, each multi-rank run against the one-rank run, and np2 against np8: per variable, over all
dumps and cells, A = max |x_np - x_ref| and S = max |x_ref| (MeshBlocks matched by logical location).
Prints one table per pair (A, S, A/S) and writes the numbers to <out.json>.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cmp_fields as C  # noqa: E402


def pair(a, b):
    out = {}
    for f in C.files(a, ".bin"):
        pb = os.path.join(b, f)
        if not os.path.exists(pb):
            out.setdefault("_missing", []).append(f)
            continue
        fa, fb = C.bin_convert.read_binary(os.path.join(a, f)), C.bin_convert.read_binary(pb)
        ka = {tuple(map(int, l)): m for m, l in enumerate(fa["mb_logical"])}
        kb = {tuple(map(int, l)): m for m, l in enumerate(fb["mb_logical"])}
        if set(ka) != set(kb):
            out.setdefault("_layout", []).append(f)
            continue
        keys = sorted(ka)
        for v in fa["var_names"]:
            x = np.concatenate([np.ravel(fa["mb_data"][v][ka[k]]) for k in keys])
            y = np.concatenate([np.ravel(fb["mb_data"][v][kb[k]]) for k in keys])
            A, S = float(np.max(np.abs(x - y))), float(np.max(np.abs(x)))
            r = out.setdefault(v, {"A": 0.0, "S": 0.0, "A_at": None, "A_by_cycle": {}})
            r["A_by_cycle"][str(fa["cycle"])] = A
            if A > r["A"]:
                r["A"], r["A_at"] = A, "%s (cycle %d)" % (f, fa["cycle"])
            r["S"] = max(r["S"], S)
    return out


def main():
    top, jout = sys.argv[1], sys.argv[2]
    sets = sys.argv[3:] or sorted(d for d in os.listdir(top)
                                  if os.path.isdir(os.path.join(top, d, "np1")))
    res = {}
    for s in sets:
        runs = [n for n in ("np2", "np8") if os.path.isdir(os.path.join(top, s, n))]
        pairs = [("np1", n) for n in runs] + ([("np2", "np8")] if len(runs) == 2 else [])
        for r, n in pairs:
            key = "%s %s-%s" % (s, n, r)
            res[key] = pair(os.path.join(top, s, r), os.path.join(top, s, n))
            print("== %s" % key)
            for v, d in res[key].items():
                if v.startswith("_"):
                    print("   %s: %s" % (v, d))
                    continue
                q = d["A"] / d["S"] if d["S"] > 0 else float("nan")
                print("   %-12s A = %.3e   S = %.3e   A/S = %.3e   %s" % (v, d["A"], d["S"], q,
                                                                     d["A_at"] or ""))
                if v in ("z4c_alpha", "z4c_Khat", "z4c_Gamz", "velz"):
                    print("      A by cycle: " + " ".join("%s:%.1e" % kv for kv in
                                                         sorted(d["A_by_cycle"].items(),
                                                                key=lambda kv: int(kv[0]))))
    with open(jout, "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
