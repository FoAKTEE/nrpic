#!/usr/bin/env python3
"""Compare the summary.json of the tensor battery (branch core/noise-tensor, t_runs.py)
written by two analysis passes over the same run directories.

Batch 48 of core (tracks/core/JOURNAL.md, predictions B2 and B3): the first pass is the
battery core-20261201-133628-edb953a (criteria as first written), the second a rerun with
the corrected criteria. Every numeric leaf of every test is compared exactly; the
`held` words of both passes are listed side by side. Writes OUT/compare.json and
OUT/fig_compare.{png,pdf} (per test: numeric leaves equal, differing, only in one pass).

Usage: compare_summaries.py --first A/summary.json --second B/summary.json --out DIR
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))

SKIP = {"exe", "exe_sha256", "wall", "trace"}


def leaves(obj, prefix=""):
    """flatten to {path: value} for numbers and booleans (lists indexed)"""
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in SKIP:
                continue
            out.update(leaves(v, f"{prefix}/{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(leaves(v, f"{prefix}[{i}]"))
    elif isinstance(obj, bool):
        out[prefix] = obj
    elif isinstance(obj, (int, float)):
        out[prefix] = float(obj)
    return out


def held_words(s):
    return {k: v.get("held", v.get("held_T3")) for k, v in s.items()
            if isinstance(v, dict) and k not in SKIP} | (
        {"T4": s["T3_T4"].get("held_T4")} if isinstance(s.get("T3_T4"), dict) else {})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", required=True)
    ap.add_argument("--second", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    s1, s2 = json.load(open(a.first)), json.load(open(a.second))
    tests = sorted(set(k for k in s1 if k not in SKIP) | set(k for k in s2 if k not in SKIP))
    res = {}
    for t in tests:
        l1, l2 = leaves(s1.get(t, {})), leaves(s2.get(t, {}))
        # the held words are criteria, not measured numbers
        num1 = {k: v for k, v in l1.items() if not k.split("/")[-1].startswith("held")}
        num2 = {k: v for k, v in l2.items() if not k.split("/")[-1].startswith("held")}
        common = sorted(set(num1) & set(num2))
        diff = [k for k in common if num1[k] != num2[k]]
        res[t] = {"equal": len(common) - len(diff), "differing": diff,
                  "max_rel_diff": max([abs(num1[k] - num2[k])/max(abs(num1[k]), 1e-300)
                                       for k in diff], default=0.0),
                  "only_first": sorted(set(num1) - set(num2)),
                  "only_second": sorted(set(num2) - set(num1)),
                  "error_first": s1.get(t, {}).get("error"),
                  "error_second": s2.get(t, {}).get("error")}
    out = {"first": a.first, "second": a.second, "tests": res,
           "held_first": held_words(s1), "held_second": held_words(s2)}
    with open(os.path.join(a.out, "compare.json"), "w") as f:
        json.dump(out, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(9.0, 3.6))
    c = figstyle.series_colors(3)
    x = list(range(len(tests)))
    eq = [res[t]["equal"] for t in tests]
    df = [len(res[t]["differing"]) for t in tests]
    on = [len(res[t]["only_first"]) + len(res[t]["only_second"]) for t in tests]
    ax.bar(x, eq, color=c[0], label="numeric leaves equal")
    ax.bar(x, df, bottom=eq, color=c[1], label="differing")
    ax.bar(x, on, bottom=[e + d for e, d in zip(eq, df)], color=c[2],
           label="in one pass only")
    hf, hs = out["held_first"], out["held_second"]
    for i, t in enumerate(tests):
        w = f"{'H' if hf.get(t) else '-'}/{'H' if hs.get(t) else '-'}"
        ax.text(i, eq[i] + df[i] + on[i] + 2, w, ha="center", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(tests, fontsize=8)
    ax.set_yscale("symlog", linthresh=10)
    ax.set_ylabel("leaves of summary.json")
    ax.set_title("first pass against rerun; held first/second (H = held)", fontsize=9)
    ax.legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_compare"))
    print(json.dumps({t: {k: v for k, v in r.items() if k != "differing"} | {
        "n_differing": len(r["differing"]), "differing_first5": r["differing"][:5]}
        for t, r in res.items()}, indent=1))
    print("held first ", hf)
    print("held second", hs)


if __name__ == "__main__":
    main()
