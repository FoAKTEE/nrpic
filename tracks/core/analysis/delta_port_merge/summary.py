#!/usr/bin/env python3
"""Checks held per test of the merged tree (batch 76, merge of core/delta-port into core/nrpic).

    python3 tracks/core/analysis/delta_port_merge/summary.py --m1 RUNDIR --m2 RUNDIR --m3 RUNDIR \
        --m4 RUNDIR --m5 RUNDIR --m6 RUNDIR --out DIR

Each RUNDIR is the output directory of the registered run of that test (scratch/core/<run_id>/).
Counts are read from what the tests wrote: summary.json ("checks") of the three tests of the
branch and of smoke_bytes.py; the lines ending in "held" or "FAILED" of the older script tests;
the "N/M passed" line of the two harness self-tests; the ": OK" lines of sha256sum -c.
Writes DIR/summary.json and DIR/fig_merge_tests.{pdf,png}; exit status 0 if every check held.
"""
import argparse
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


def from_json(path):
    c = json.load(open(path))["checks"]
    return sum(bool(v) for v in c.values()), len(c)


def from_held_lines(path):
    held = failed = 0
    for ln in open(path, errors="replace"):
        s = ln.rstrip()
        if s.endswith(" held"):
            held += 1
        elif s.endswith(" FAILED"):
            failed += 1
    return held, held + failed


def from_passed_line(path):
    m = None
    for ln in open(path, errors="replace"):
        r = re.search(r"(\d+)/(\d+) passed", ln)
        if r:
            m = r
    return (int(m.group(1)), int(m.group(2))) if m else (0, 1)


def from_sha(path):
    lines = [ln.rstrip() for ln in open(path) if ln.strip()]
    return sum(ln.endswith(": OK") for ln in lines), len(lines)


def from_smoke(path):
    S = json.load(open(path))
    return sum(r["equal"] for r in S["runs"].values()), sum(r["of"] for r in S["runs"].values())


def main():
    ap = argparse.ArgumentParser()
    for k in ("m1", "m2", "m3", "m4", "m5", "m6"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = [
        ("M1 test_batch_options (hard condition 1)", from_json(os.path.join(a.m1, "m1", "summary.json"))),
        ("M2 test_build_args (hard condition 2)", from_json(os.path.join(a.m2, "m2", "summary.json"))),
        ("M3 test_mpi_run (mpi_run.sh, 2 ranks)", from_json(os.path.join(a.m3, "m3", "summary.json"))),
        ("M3 files = release smoke test (3 runs x 18)", from_smoke(os.path.join(a.m3, "smoke_bytes", "summary.json"))),
        ("M4 test_submit_chain", from_held_lines(os.path.join(a.m4, "chain.txt"))),
        ("M4 test_keep_rst", from_held_lines(os.path.join(a.m4, "keep_rst.txt"))),
        ("M4 test_queue_marker", from_held_lines(os.path.join(a.m4, "marker.txt"))),
        ("M5 harness test_nrpic_run", from_passed_line(os.path.join(a.m5, "test_nrpic_run.txt"))),
        ("M5 harness test_nrpic_env", from_passed_line(os.path.join(a.m5, "test_nrpic_env.txt"))),
        ("M6 sha256sum -c core_nrpic_v14", from_sha(os.path.join(a.m6, "sha256_check.txt"))),
    ]
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    S = {"rows": [{"test": n, "held": h, "of": t} for n, (h, t) in rows]}
    S["verdict"] = "PASS" if all(h == t and t > 0 for _, (h, t) in rows) else "FAIL"
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
        f.write("\n")
    for n, (h, t) in rows:
        print("%-48s %4d of %4d" % (n, h, t))

    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    fig.subplots_adjust(left=0.47, right=0.97, bottom=0.15, top=0.90)
    for i, (n, (h, t)) in enumerate(rows):
        ax.barh(i, t, color="0.85", height=0.6)
        ax.barh(i, h, color=fs.PAL["blue"] if h == t else fs.PAL["red"], height=0.6)
        ax.text(t * 1.08, i, "%d/%d" % (h, t), va="center", fontsize=7)
    ax.set_xscale("log")
    ax.set_xlim(5, 900)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([n for n, _ in rows], fontsize=7)
    ax.set_ylim(len(rows) - 0.5, -0.5)
    ax.set_xlabel("checks (blue: held; grey: total)")
    ax.set_title("merged tree core/nrpic + core/delta-port: tests on processors", fontsize=8)
    fs.save(fig, os.path.join(out, "fig_merge_tests"))
    plt.close(fig)
    print("TEST", S["verdict"])
    return 0 if S["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
