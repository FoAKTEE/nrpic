#!/usr/bin/env python3
"""Batch 56 (decisions 0063 item 5, 0064 item 7): restart files of Track A's finished runs that could be thinned to the
first, the last and those a record names. Read-only; deletes nothing.

    thin_list.py --du du_runs.tsv --tracks tracks/A-emd-pbh --out DIR

For every run directory of du_runs.tsv (from du_runs.sh) whose manifest says completed/failed/stopped, the restart files
(<name>.NNNNN.rst and its <name>.NNNNN.rst.prt, any depth) are sorted by name. Kept: the first, the last, and every
file whose name appears on a line of a committed text file under --tracks that also names the run id (a gate record,
a journal, a review). The rest are listed as thinning candidates with their size. Writes DIR/thin_list.tsv (one row per
candidate file), DIR/thin_summary.tsv (per run: files, bytes kept, bytes that could go) and DIR/fig_thin.png.
"""
import argparse
import collections
import json
import os
import re

S = "/data/haiyangw/nrpic/scratch/A-emd-pbh"


def records(tracks):
    """run id -> set of restart file names mentioned on the same line."""
    named = collections.defaultdict(set)
    rid = re.compile(r"A(?:-emd-pbh)?-\d{8}-\d{6}-[0-9a-f]{7}")
    rst = re.compile(r"[A-Za-z0-9_]+\.\d{5}\.rst")
    for root, _, files in os.walk(tracks):
        if "/runs/" in root + "/":
            continue
        for f in files:
            if not f.endswith((".md", ".json", ".txt", ".tsv", ".sh", ".py", ".list")):
                continue
            try:
                for ln in open(os.path.join(root, f), errors="replace"):
                    ids = rid.findall(ln)
                    if ids:
                        for r in rst.findall(ln):
                            for i in ids:
                                named[i].add(r)
            except OSError:
                pass
    return named


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--du", required=True)
    ap.add_argument("--tracks", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    named = records(a.tracks)
    rows, summ = [], []
    for ln in open(a.du):
        sz, d, nr, rs = ln.rstrip("\n").split("\t")
        man = os.path.join(a.tracks, "runs", d, "manifest.json")
        try:
            st = str(json.load(open(man)).get("status", ""))
        except Exception:
            st = "no manifest"
        if not any(w in st for w in ("completed", "failed", "stopped", "done", "finished")):
            continue
        files = []
        for root, _, fs in os.walk(os.path.join(S, d)):
            for f in fs:
                if re.search(r"\.\d{5}\.rst$", f):
                    p = os.path.join(root, f)
                    b = os.path.getsize(p) + (os.path.getsize(p + ".prt") if os.path.exists(p + ".prt") else 0)
                    files.append((os.path.relpath(p, os.path.join(S, d)), f, b))
        if len(files) < 3:
            continue
        files.sort()
        keep = {files[0][0], files[-1][0]} | {p for p, f, _ in files if f in named.get(d, set())}
        go = [(p, b) for p, f, b in files if p not in keep]
        for p, b in go:
            rows.append((d, p, b))
        summ.append((d, st, len(files), len(keep), sum(b for p, f, b in files if p in keep), len(go), sum(b for _, b in go)))
    summ.sort(key=lambda r: -r[6])
    with open(os.path.join(a.out, "thin_list.tsv"), "w") as fo:
        fo.write("# run_id\trestart file (relative, with its .prt)\tbytes\n")
        for r in rows:
            fo.write("%s\t%s\t%d\n" % r)
    with open(os.path.join(a.out, "thin_summary.tsv"), "w") as fo:
        fo.write("# run_id\tstatus\tn_rst\tn_kept\tGB_kept\tn_could_go\tGB_could_go\n")
        for r in summ:
            fo.write("%s\t%s\t%d\t%d\t%.2f\t%d\t%.2f\n" % (r[0], r[1], r[2], r[3], r[4] / 2**30, r[5], r[6] / 2**30))
    tot = sum(r[6] for r in summ) / 2**30
    print("runs with >= 3 restart files: %d; could go: %.1f GB in %d files" % (len(summ), tot, len(rows)))
    for r in summ[:25]:
        print("%-36s %-10s rst %3d kept %2d (%.1f GB) could go %3d (%.1f GB)" % (r[0], r[1][:10], r[2], r[3], r[4] / 2**30, r[5], r[6] / 2**30))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    top = summ[:20]
    fig, ax = plt.subplots(figsize=(7.0, 4.2), constrained_layout=True)
    y = range(len(top))
    ax.barh(list(y), [r[4] / 2**30 for r in top], color="#1f77b4", label="kept (first, last, named)")
    ax.barh(list(y), [r[6] / 2**30 for r in top], left=[r[4] / 2**30 for r in top], color="#d62728", label="could go")
    ax.set_yticks(list(y))
    ax.set_yticklabels([r[0] for r in top], fontsize=6)
    ax.invert_yaxis()
    ax.set_xlabel("restart files (GB)")
    ax.set_title("Track A: restart files of finished runs (batch 56, nothing deleted)", fontsize=9)
    ax.legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(a.out, "fig_thin.png"), dpi=130)


if __name__ == "__main__":
    main()
