#!/usr/bin/env python3
"""Lead of E, batch 77, review X1: compare a rerun of check256.py read with the helper's run, row by row.

Inputs: the two check256_summary.json files (helper's run and the rerun). Output: x1_compare.json with every verdict
of both, the largest relative difference over all class-shell rows (|n|^2 <= 1024) per numeric field, and a figure of
the relative differences against |n|^2 (log scale; exact equality drawn at 1e-18).
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))


def flat(d, pre=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flat(v, f"{pre}{k}."))
    elif isinstance(d, (int, float)) and not isinstance(d, bool):
        out[pre[:-1]] = float(d)
    elif isinstance(d, bool):
        out[pre[:-1]] = d
    return out


def rel(a, b):
    if a == b:
        return 0.0
    s = max(abs(a), abs(b))
    return abs(a - b) / s if s > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    A = json.load(open(a.orig))
    B = json.load(open(a.new))
    va, vb = flat(A["verdicts"]), flat(B["verdicts"])
    vdiff = {k: (va.get(k), vb.get(k)) for k in sorted(set(va) | set(vb))
             if (isinstance(va.get(k), bool) or isinstance(vb.get(k), bool)) and va.get(k) != vb.get(k)
             or (isinstance(va.get(k), float) and isinstance(vb.get(k), float) and rel(va[k], vb[k]) > 1e-8)}
    vmax = max((rel(va[k], vb[k]) for k in va if isinstance(va[k], float) and isinstance(vb.get(k), float)), default=0.0)
    ra = {(r["n2"], r["cls"]): r for r in A["rows_n2_le_1024"]}
    rb = {(r["n2"], r["cls"]): r for r in B["rows_n2_le_1024"]}
    keys_same = sorted(ra) == sorted(rb)
    per_field = {}
    pts = []
    for k in ra:
        if k not in rb:
            continue
        for f, x in ra[k].items():
            if isinstance(x, (int, float)) and not isinstance(x, bool) and f in rb[k]:
                d = rel(float(x), float(rb[k][f]))
                per_field[f] = max(per_field.get(f, 0.0), d)
                if f.startswith("tt_"):
                    pts.append((k[0], d))
    res = {"orig": a.orig, "new": a.new, "rows_orig": len(ra), "rows_new": len(rb), "same_class_shells": keys_same,
           "verdicts_differing_above_1e-8": vdiff, "verdict_numbers_max_rel": vmax,
           "rows_max_rel_per_field": per_field, "rows_max_rel": max(per_field.values()) if per_field else None,
           "X1_holds": bool(keys_same and not vdiff and per_field and max(per_field.values()) <= 1e-8)}
    json.dump(res, open(out / "x1_compare.json", "w"), indent=1)
    print(json.dumps({k: res[k] for k in res if k != "rows_max_rel_per_field"}, indent=1))
    print("max rel per field (top 6):", sorted(per_field.items(), key=lambda t: -t[1])[:6])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    ax.semilogy([p[0] for p in pts], [max(p[1], 1e-18) for p in pts], ".", ms=3)
    ax.axhline(1e-10, color="k", lw=0.8, ls="--")
    ax.axhline(1e-8, color="r", lw=0.8, ls=":")
    ax.set_xlabel(r"$|n|^2$")
    ax.set_ylabel("relative difference, rerun vs helper (tt_*)")
    ax.set_title("check256 read, rerun against E-20261204-134902-94ecb55")
    fig.tight_layout()
    fig.savefig(out / "fig_x1_compare.png", dpi=130)


if __name__ == "__main__":
    main()
