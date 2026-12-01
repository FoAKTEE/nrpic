#!/usr/bin/env python3
"""Sizes of the directories under scratch/core/ and which of them are superseded
(batch 52 item 4, decision 0063 item 5).  Deletes nothing.

Input: a `du -s --block-size=1M` listing of scratch/core/* (one line per directory),
the run manifests of every core branch (read through git, local branches and
origin/core/*), and which branches are merged into core/nrpic.

Classes (a directory is put in the first that applies):
  exe          published executables (kept: old releases stay)
  regression   a byte regression (regress_v04.py, t_regress.py, rerun_compare.py) whose
               verdict is in a release file: its outputs repeat those of two executables
  merged-test  a run registered (manifest field git.branch) on a branch other than
               core/nrpic that is merged into core/nrpic (its release has its verdict),
               kind scouting, and not cited in a gate package or note of core
               (tracks/core/stage/, tracks/core/note/)
  failed       manifest status failed or stopped
  open         everything else (production, unmerged branches, runs of this batch,
               runs with no manifest found)
Writes disk_table.tsv, disk_summary.json and fig_disk.png into OUTDIR.

Usage: disk_list.py OUTDIR --du DU_LISTING [--repo PATH]
"""
import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs  # noqa: E402

REGRESS = ("regress_v04.py", "t_regress.py", "rerun_compare.py", "regress_sf",
           "mpi_smoke", "restart_test.py")
THIS_BATCH = "core-20261201-2"          # runs of batch 52 (from 20:00Z) stay open


def git(repo, *args, inp=None):
    return subprocess.run(["git", "-C", repo] + list(args), input=inp, capture_output=True,
                          check=True).stdout


def manifests(repo):
    refs = git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/core",
               "refs/remotes/origin/core").decode().split()
    merged = set(git(repo, "branch", "-a", "--merged", "core/nrpic", "--format=%(refname:short)")
                 .decode().split())
    where = {}                          # run id -> (ref, blob sha)
    for r in refs:
        out = git(repo, "ls-tree", "-r", r, "tracks/core/runs/").decode().splitlines()
        for line in out:
            meta, path = line.split("\t")
            if not path.endswith("/manifest.json"):
                continue
            rid = path.split("/")[-2]
            sha = meta.split()[2]
            # prefer a ref that is merged into core/nrpic, then core/nrpic itself
            if rid not in where or (r in merged and where[rid][0] not in merged):
                where[rid] = (r, sha)
    shas = sorted({v[1] for v in where.values()})
    blob = {}
    raw = git(repo, "cat-file", "--batch", inp=("\n".join(shas) + "\n").encode())
    i = 0
    for s in shas:
        hdr_end = raw.index(b"\n", i)
        _, _, size = raw[i:hdr_end].split()
        size = int(size)
        body = raw[hdr_end + 1:hdr_end + 1 + size]
        i = hdr_end + 1 + size + 1
        try:
            blob[s] = json.loads(body)
        except ValueError:
            blob[s] = {}
    return {rid: (ref, ref in merged, blob[sha]) for rid, (ref, sha) in where.items()}, merged


def cited_runs(repo):
    """run ids named anywhere under tracks/core/stage and tracks/core/note on core/nrpic"""
    out = subprocess.run(["git", "-C", repo, "grep", "-ohE", "core-20[0-9]{6}-[0-9]{6}-[0-9a-f]{7}",
                          "core/nrpic", "--", "tracks/core/stage", "tracks/core/note"],
                         capture_output=True).stdout.decode().split()
    return {x.split(":")[-1] for x in out}


def classify(name, info, cited, merged):
    if name == "exe":
        return "exe", ""
    if name.startswith(THIS_BATCH) or not name.startswith("core-"):
        return "open", "this batch or not a run directory"
    if info is None:
        return "open", "no manifest on any core branch"
    ref, _on_merged, m = info
    cmd = m.get("command", "")
    cmd = " ".join(cmd) if isinstance(cmd, list) else str(cmd)
    status = str(m.get("status", ""))
    purpose = str(m.get("purpose", ""))[:90].replace("\t", " ")
    if any(k in cmd for k in REGRESS):
        return "regression", purpose
    if status in ("failed", "stopped"):
        return "failed", purpose
    br = (m.get("git") or {}).get("branch") if isinstance(m.get("git"), dict) else None
    if name in cited:
        return "open", "cited in stage/ or note/: " + purpose
    if (br and br not in ("core/nrpic", "main") and (br in merged or "origin/" + br in merged)
            and str(m.get("kind", "scouting")) == "scouting"):
        return "merged-test", br + ": " + purpose
    return "open", (br or "no branch in manifest") + ": " + purpose


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--du", required=True)
    p.add_argument("--repo", default=".")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    man, merged = manifests(a.repo)
    cited = cited_runs(a.repo)
    rows = []
    with open(a.du) as fp:
        for line in fp:
            mb, path = line.split(None, 1)
            path = path.strip()
            if "/exe/" in path:          # the listing holds exe/* as well: counted in exe
                continue
            name = os.path.basename(path)
            info = man.get(name)
            cls, why = classify(name, info, cited, merged)
            ref = info[0] if info else ""
            rows.append((int(mb), name, cls, ref, why))
    rows.sort(reverse=True)
    tot = defaultdict(int)
    cnt = defaultdict(int)
    for mb, _, cls, _, _ in rows:
        tot[cls] += mb
        cnt[cls] += 1
    with open(os.path.join(a.out, "disk_table.tsv"), "w") as fp:
        fp.write("MB\tdirectory\tclass\tbranch of the manifest\tpurpose\n")
        for r in rows:
            fp.write("%d\t%s\t%s\t%s\t%s\n" % r)
    summ = {"total_MB": sum(tot.values()), "by_class_MB": dict(tot), "count": dict(cnt),
            "merged_branches": sorted(merged), "manifests_found": len(man),
            "cited_in_stage_or_note": len(cited),
            "largest": [list(r[:4]) for r in rows[:40]]}
    with open(os.path.join(a.out, "disk_summary.json"), "w") as fp:
        json.dump(summ, fp, indent=1)
    print(json.dumps({k: summ[k] for k in ("total_MB", "by_class_MB", "count",
                                            "manifests_found")}, indent=1))
    fs.use_style()
    import matplotlib.pyplot as plt
    order = ["regression", "merged-test", "failed", "open", "exe"]
    col = [fs.PAL["red"], fs.PAL["yellow"], fs.PAL["orange"], fs.PAL["blue"],
           fs.PAL["green"]]
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    ax.barh(range(len(order)), [tot[c]/1024.0 for c in order], color=col)
    for i, c in enumerate(order):
        ax.text(tot[c]/1024.0, i, "  %d dirs" % cnt[c], va="center", fontsize=7)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.invert_yaxis()
    ax.set_xlabel("GB under scratch/core/ (du, 2026-12-01 21:1x UTC)")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_disk"))


if __name__ == "__main__":
    main()
