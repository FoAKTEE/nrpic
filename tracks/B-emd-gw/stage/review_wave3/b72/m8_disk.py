#!/usr/bin/env python3
"""DISK.md of batch 72: the directory of M8 (q0127, B-20261201-143118-79d4c7a) by kind, and its restart
files that no reading names (decision 0072 item 2; the task of batch 72). Reads file sizes only
(os.stat; run under ionice -c3 nice). A restart file is "named" when its name (pop.NNNNN.rst) occurs in
a text file of tracks/B-emd-gw/ on a line with the run id, or is the first or the last file. The chain's
own continuations (chain/events.log, "-r .../pop.NNNNN.rst") are listed apart: they were uses of the
chain, not readings. Writes m8_disk.json, m8_disk.tsv and m8_disk.png into OUT.

    python3 m8_disk.py OUT
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

RID = "B-20261201-143118-79d4c7a"
RUN = f"/data/haiyangw/nrpic/scratch/B-emd-gw/{RID}"
GiB = 2.0**30


def kind(rel):
    if rel.startswith("rst/"):
        return "restart files (rst/pop.NNNNN.rst + .rst.prt)"
    if rel.startswith("bin/"):
        return "Z4c dumps (bin/pop.z4cd.NNNNN.bin)"
    if re.match(r"pop\.part\.\d+\.bin$", rel):
        return "particle snapshots (pop.part.NNNNN.bin)"
    if rel.startswith("chain/"):
        return "chain records and logs (chain/)"
    if rel.endswith(".hst"):
        return "histories (pop.*.hst)"
    if rel.startswith(".nrpic/") or rel == "sha256sums.txt":
        return "run records (.nrpic/, sha256sums.txt)"
    return "other (pop.field.00000.bin, ...)"


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    by_kind, files = {}, []
    for dp, dn, fn in os.walk(RUN):
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, RUN)
            s = os.lstat(p).st_size
            k = kind(rel)
            by_kind.setdefault(k, [0, 0])
            by_kind[k][0] += 1
            by_kind[k][1] += s
            files.append((rel, s))
    rst = {}
    for rel, s in files:
        m = re.match(r"rst/pop\.(\d+)\.rst", rel)
        if m:
            rst.setdefault(int(m.group(1)), 0)
            rst[int(m.group(1))] += s
    nums = sorted(rst)
    named = {nums[0]: "first", nums[-1]: "last"}
    for dp, dn, fn in os.walk(TRK):
        if "/runs/" in dp + "/" and RID not in dp:
            continue
        for f in fn:
            if not f.endswith((".md", ".py", ".list", ".json", ".txt", ".tex", ".sh")):
                continue
            try:
                txt = open(os.path.join(dp, f), errors="replace").read()
            except OSError:
                continue
            for line in txt.splitlines():
                if RID in line:
                    for n in re.findall(r"pop\.(\d{5})\.rst", line):
                        named.setdefault(int(n), os.path.relpath(os.path.join(dp, f), TRK))
    chain_used = sorted({int(n) for n in re.findall(r"-r \S*pop\.(\d{5})\.rst",
                                                     open(os.path.join(RUN, "chain", "events.log")).read())})
    unnamed = [n for n in nums if n not in named]
    res = {"run": RUN, "total_GiB": sum(s for _, s in files)/GiB, "n_files": len(files),
           "by_kind": {k: {"files": v[0], "GiB": v[1]/GiB} for k, v in sorted(by_kind.items(), key=lambda x: -x[1][1])},
           "restart_numbers": nums, "restart_GiB_each": {n: rst[n]/GiB for n in nums},
           "named": {str(k): v for k, v in sorted(named.items())}, "chain_continued_from": chain_used,
           "unnamed": unnamed, "unnamed_GiB": sum(rst[n] for n in unnamed)/GiB,
           "unnamed_paths": [f"{RUN}/rst/pop.{n:05d}.rst{x}" for n in unnamed for x in ("", ".prt")]}
    json.dump(res, open(os.path.join(out, "m8_disk.json"), "w"), indent=1)
    with open(os.path.join(out, "m8_disk.tsv"), "w") as f:
        f.write("kind\tfiles\tGiB\n")
        for k, v in res["by_kind"].items():
            f.write(f"{k}\t{v['files']}\t{v['GiB']:.1f}\n")
    for k, v in res["by_kind"].items():
        print(f"{v['GiB']:9.1f} GiB  {v['files']:5d}  {k}")
    print(f"total {res['total_GiB']:.1f} GiB; restart files {len(nums)}; named {res['named']}; "
          f"unnamed {len(unnamed)} = {res['unnamed_GiB']:.1f} GiB")
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ks = list(res["by_kind"])
    ax[0].barh(range(len(ks)), [res["by_kind"][k]["GiB"] for k in ks])
    ax[0].set_yticks(range(len(ks)))
    ax[0].set_yticklabels([k.split(" (")[0] for k in ks], fontsize=8)
    ax[0].invert_yaxis()
    ax[0].set_xlabel("GiB")
    ax[0].set_title(f"M8 directory {res['total_GiB']:.0f} GiB by kind")
    ax[1].bar(nums, [rst[n]/GiB for n in nums], color=["C3" if n in named else "C0" for n in nums])
    ax[1].set_xlabel("restart file number")
    ax[1].set_ylabel("GiB (rst + prt)")
    ax[1].set_title(f"red: named (kept); blue: no reading names them ({res['unnamed_GiB']:.0f} GiB)")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "m8_disk.png"), dpi=130)


if __name__ == "__main__":
    main()
