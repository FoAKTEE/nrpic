#!/usr/bin/env python3
"""B12: the branch's tests T15 (group n: three and four fields in de Sitter space) and T16
(group q3: three rolling fields coupled through gravity, mode scales +1 and -1) run again
with the release candidate's processor build, and every output file compared byte for byte
with the branch's runs of record (core-20261201-182918-cde81c1, core-20261201-183752-cec4046,
built from the same athenak/src tree 6b877f9c).

  mf_rerun_cmp.py OUT --mf MF_DIR --exe EXE --ref RUNDIR [--ref RUNDIR ...] [--workers N]

MF_DIR is tracks/core/analysis/multi_field of a checkout holding mf_runs.py (its decks are
read from that checkout's problems/scalar). Log files (athena.log, *.log, stdout) are not
compared (they hold wall times). Writes OUT/cmp.json and OUT/fig_rerun_cmp.png.
"""
import argparse
import filecmp
import json
import os
import subprocess
import sys


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--mf", required=True)
    p.add_argument("--exe", required=True)
    p.add_argument("--ref", action="append", required=True)
    p.add_argument("--workers", default="2")
    p.add_argument("--groups", default="n,q3")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    groups = a.groups.split(",")
    rc = subprocess.call([sys.executable, os.path.join(a.mf, "mf_runs.py"), a.out, "--exe",
                          a.exe, "--workers", a.workers] + groups)
    res = {"mf_runs_exit": rc, "cases": {}}
    for g in groups:
        ref = None
        for r in a.ref:
            if os.path.isdir(os.path.join(r, g)):
                ref = os.path.join(r, g)
        for case in sorted(os.listdir(os.path.join(a.out, g))):
            new = os.path.join(a.out, g, case)
            old = os.path.join(ref, case) if ref else None
            names = sorted(f for f in os.listdir(new)
                           if not (f.endswith(".log") or f.startswith("stdout")))
            oldnames = sorted(f for f in os.listdir(old)
                              if not (f.endswith(".log") or f.startswith("stdout"))) if old else []
            same = [f for f in names if f in oldnames
                    and filecmp.cmp(os.path.join(new, f), os.path.join(old, f), shallow=False)]
            diff = [f for f in names if f in oldnames and f not in same]
            res["cases"][f"{g}/{case}"] = dict(ref=old, n_new=len(names), n_ref=len(oldnames),
                                               identical=len(same), differing=diff,
                                               only_new=[f for f in names if f not in oldnames],
                                               only_ref=[f for f in oldnames if f not in names])
    res["all_identical"] = bool(rc == 0 and res["cases"] and all(
        not c["differing"] and not c["only_new"] and not c["only_ref"] and c["identical"] > 0
        for c in res["cases"].values()))
    with open(os.path.join(a.out, "cmp.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))
    sys.path.insert(0, a.mf)
    from mf_read import plt                          # noqa: E402  (figstyle applied there)
    keys = list(res["cases"])
    fig, ax = plt.subplots(figsize=(4.8, 3.2), constrained_layout=True)
    ax.bar(range(len(keys)), [res["cases"][k]["identical"] for k in keys], color="C0",
           label="identical bytes")
    ax.bar(range(len(keys)), [len(res["cases"][k]["differing"]) for k in keys],
           bottom=[res["cases"][k]["identical"] for k in keys], color="C3", label="differing")
    ax.set_xticks(range(len(keys)))
    ax.set_xticklabels(keys, fontsize=7)
    ax.set_ylabel("output files")
    ax.legend(fontsize=7)
    fig.savefig(os.path.join(a.out, "fig_rerun_cmp.png"), dpi=150)


if __name__ == "__main__":
    main()
