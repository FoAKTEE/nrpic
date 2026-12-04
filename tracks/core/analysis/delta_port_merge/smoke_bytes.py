#!/usr/bin/env python3
"""Byte comparison of two-rank runs of problems/tests/restart_outputs.athinput against the
two-rank run of the MPI smoke test of release core-v0.14 (batch 76, merge of core/delta-port).

    python3 tracks/core/analysis/delta_port_merge/smoke_bytes.py --ref REFDIR --run NAME=DIR [...] --out DIR

REFDIR is the smoke test's own two-rank output directory (mpi_smoke_v08.py, `mpi2`, run
core-20261204-120457-48946e9). Each DIR is a run of the same deck and particle file on two
ranks (here: the smoke line twice and scripts/mpi_run.sh, from scripts/tests/test_mpi_run.py).
Files compared: every output file of REFDIR except logs and restart files (the smoke test's own
rule); a run must hold each with the same bytes, and no further output file (the copy of the
deck, card samples and job files that mpi_run.sh writes beside athena's outputs are left out,
as in test_mpi_run.py).
Writes DIR/summary.json and DIR/fig_smoke_bytes.{pdf,png}; exit status 0 if every run matches.
"""
import argparse
import glob
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
DECK_NAME = "restart_outputs.athinput"


def outputs(d):
    out = {}
    for p in glob.glob(os.path.join(d, "**", "*"), recursive=True):
        rel = os.path.relpath(p, d)
        if (os.path.isdir(p) or rel.endswith(".log") or rel.startswith("rst") or rel.endswith(".gpumem.csv")
                or rel == DECK_NAME or rel.startswith("slurm-")):
            continue
        out[rel] = p
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("--run", action="append", required=True, help="NAME=DIR")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    ref = outputs(os.path.abspath(a.ref))
    rd = lambda p: open(p, "rb").read()
    runs = [r.split("=", 1) for r in a.run]
    S = {"ref": os.path.abspath(a.ref), "ref_files": len(ref), "runs": {}}
    ok = len(ref) > 0
    for name, d in runs:
        got = outputs(os.path.abspath(d))
        per = {k: (k in got and rd(ref[k]) == rd(got[k])) for k in sorted(ref)}
        extra = sorted(set(got) - set(ref))
        S["runs"][name] = {"dir": os.path.abspath(d), "equal": sum(per.values()), "of": len(per),
                           "differ_or_missing": [k for k, v in per.items() if not v], "extra": extra, "per_file": per}
        ok = ok and all(per.values()) and not extra
        print("%-10s %d of %d files identical to the smoke test's two-rank run; differ or missing %s; extra %s"
              % (name, sum(per.values()), len(per), S["runs"][name]["differ_or_missing"], extra))
    S["verdict"] = "PASS" if ok else "FAIL"
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
        f.write("\n")

    sys.path.insert(0, os.path.join(REPO, "python"))
    from nrpic import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    names = sorted(ref)
    fig, ax = plt.subplots(figsize=(4.8, 0.22 * len(names) + 1.4))
    fig.subplots_adjust(left=0.42, right=0.97, bottom=0.16, top=0.90)
    for j, (name, _) in enumerate(runs):
        per = S["runs"][name]["per_file"]
        for i, k in enumerate(names):
            ax.plot(j, i, "s", ms=11, color=fs.PAL["blue"] if per[k] else fs.PAL["red"], alpha=0.85)
            ax.text(j, i, "=" if per[k] else "x", ha="center", va="center", fontsize=7, color="white")
    ax.set_xticks(range(len(runs)))
    ax.set_xticklabels([n for n, _ in runs], fontsize=7)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(["%s (%d B)" % (k, os.path.getsize(ref[k])) for k in names], fontsize=6)
    ax.set_xlim(-0.6, len(runs) - 0.4)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_title("two ranks against the release smoke test's bytes", fontsize=8)
    fs.save(fig, os.path.join(out, "fig_smoke_bytes"))
    plt.close(fig)
    print("TEST", S["verdict"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
