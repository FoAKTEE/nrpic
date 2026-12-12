#!/usr/bin/env python3
"""Numerical comparison of two AthenaK run directories of the same deck run on different rank counts
(tracks/core/JOURNAL-delta-gauge.md, test b).

    cmp_fields.py A B [--json OUT]

Binary dumps (*.bin, matched by name): MeshBlocks matched by their logical location, then per variable
    d_var = max |a - b| / max |a|         (over all cells of all MeshBlocks; max |a| = 0: max |a - b|)
History files (*.hst, matched by name): rows matched by line number, per column
    d_col = max |a - b| / max |a|
Tables (*.tab): per numerical column as for history files.
Prints one line per file with the largest d and the variable or column that has it; with --json the
whole table. Exit status 0.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "athenak", "vis", "python"))
import bin_convert  # noqa: E402


def files(top, suffix):
    out = []
    for root, _, names in os.walk(top):
        for nm in names:
            if nm.endswith(suffix):
                out.append(os.path.relpath(os.path.join(root, nm), top))
    return sorted(out)


def rel(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    s = float(np.max(np.abs(a))) if a.size else 0.0
    d = float(np.max(np.abs(a - b))) if a.size else 0.0
    return d / s if s > 0.0 else d


def cmp_bin(pa, pb):
    fa, fb = bin_convert.read_binary(pa), bin_convert.read_binary(pb)
    if fa["var_names"] != fb["var_names"] or fa["n_mbs"] != fb["n_mbs"]:
        return {"error": "different variables or MeshBlock counts"}
    ka = {tuple(map(int, l)): m for m, l in enumerate(fa["mb_logical"])}
    kb = {tuple(map(int, l)): m for m, l in enumerate(fb["mb_logical"])}
    if set(ka) != set(kb):
        return {"error": "different MeshBlock locations"}
    keys = sorted(ka)
    out = {"time": [fa["time"], fb["time"]], "cycle": [fa["cycle"], fb["cycle"]], "d": {}}
    for v in fa["var_names"]:
        a = np.concatenate([np.ravel(fa["mb_data"][v][ka[k]]) for k in keys])
        b = np.concatenate([np.ravel(fb["mb_data"][v][kb[k]]) for k in keys])
        out["d"][v] = rel(a, b)
    return out


def table(path):
    rows, names = [], None
    with open(path) as f:
        for ln in f:
            if ln.startswith("#"):
                if not rows:            # the last comment line before the data names the columns
                    names = ln.lstrip("#").split()
                continue
            if ln.strip():
                rows.append([float(x) for x in ln.split()])
    if len(set(len(r) for r in rows)) > 1:
        raise ValueError("rows of different lengths")
    return names, np.array(rows)


def cmp_table(pa, pb):
    na, a = table(pa)
    nb, b = table(pb)
    if a.shape != b.shape:
        return {"error": "shapes %s and %s" % (a.shape, b.shape)}
    out = {"rows": int(a.shape[0]), "d": {}}
    for c in range(a.shape[1]):
        nm = na[c] if na and c < len(na) else "col%d" % c
        out["d"]["%d:%s" % (c, nm)] = rel(a[:, c], b[:, c])
    return out


def main():
    a, b = sys.argv[1], sys.argv[2]
    jout = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    res = {}
    for suf, fn in ((".bin", cmp_bin), (".hst", cmp_table), (".tab", cmp_table)):
        fa, fb = files(a, suf), files(b, suf)
        for f in sorted(set(fa) | set(fb)):
            if f not in fa or f not in fb:
                res[f] = {"error": "missing in one run"}
            else:
                try:
                    res[f] = fn(os.path.join(a, f), os.path.join(b, f))
                except (ValueError, KeyError, IndexError) as e:
                    res[f] = {"error": "not compared: %s" % e}
    worst = 0.0
    for f, r in res.items():
        if "error" in r:
            print("%-40s ERROR %s" % (f, r["error"]))
            worst = float("inf")
            continue
        k = max(r["d"], key=lambda x: r["d"][x]) if r["d"] else "-"
        m = r["d"][k] if r["d"] else 0.0
        worst = max(worst, m)
        print("%-40s max d = %.3e (%s)" % (f, m, k))
    print("LARGEST %.3e over %d files" % (worst, len(res)))
    if jout:
        with open(jout, "w") as f:
            json.dump({"largest": worst, "files": res}, f, indent=1)


if __name__ == "__main__":
    main()
