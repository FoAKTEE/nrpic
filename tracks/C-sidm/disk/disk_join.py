#!/usr/bin/env python3
"""Join the sizes of scratch/C-sidm run directories (disk_list.sh) with their manifests.

    disk_join.py --du du_runs.tsv --runs tracks/C-sidm/runs --out DIR

Writes DIR/disk_table.tsv (run, MB, rst MB, rst files, status, gate, kind, purpose) sorted by size,
DIR/disk_summary.json (totals by gate and status, the share in restart files) and DIR/fig_disk.png
(cumulative size of the largest directories; restart share). Numbers only; classes in DISK.md.
"""
import argparse, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--du", required=True); ap.add_argument("--runs", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
rows = []
for line in open(a.du):
    p = line.rstrip("\n").split("\t")
    if len(p) < 4 or not p[1]:
        continue
    run, mb, rmb, rn = p[0], int(p[1]), int(p[2] or 0), int(p[3] or 0)
    man = os.path.join(a.runs, run, "manifest.json")
    st = gate = kind = purpose = ""
    if os.path.exists(man):
        try:
            m = json.load(open(man))
            st, gate, kind = str(m.get("status", "")), str(m.get("gate", "")), str(m.get("kind", ""))
            purpose = " ".join(str(m.get("purpose", "")).split())[:160]
        except Exception as e:  # malformed manifest: record, do not stop
            st = "unreadable: %s" % e
    else:
        st = "no manifest"
    rows.append((run, mb, rmb, rn, st, gate, kind, purpose))
rows.sort(key=lambda r: -r[1])
with open(os.path.join(a.out, "disk_table.tsv"), "w") as f:
    f.write("run\tMB\trst_MB\trst_files\tstatus\tgate\tkind\tpurpose\n")
    for r in rows:
        f.write("\t".join(str(x) for x in r) + "\n")
tot = sum(r[1] for r in rows); rtot = sum(r[2] for r in rows)
by = {}
for r in rows:
    k = r[5] or "none"
    by.setdefault(k, [0, 0, 0]); by[k][0] += 1; by[k][1] += r[1]; by[k][2] += r[2]
summ = {"directories": len(rows), "total_GB": tot / 1024, "rst_GB": rtot / 1024,
        "by_gate": {k: {"n": v[0], "GB": v[1] / 1024, "rst_GB": v[2] / 1024} for k, v in sorted(by.items())},
        "largest": [{"run": r[0], "GB": r[1] / 1024, "rst_GB": r[2] / 1024, "rst_files": r[3]} for r in rows[:25]]}
json.dump(summ, open(os.path.join(a.out, "disk_summary.json"), "w"), indent=1)
try:
    import sys
    sys.path.insert(0, "/data/haiyangw/nrpic/python")
    from nrpic import figstyle  # noqa: F401
    figstyle.apply() if hasattr(figstyle, "apply") else None
except Exception:
    pass
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
mb = np.array([r[1] for r in rows]) / 1024; rb = np.array([r[2] for r in rows]) / 1024
ax[0].plot(np.arange(1, len(mb) + 1), np.cumsum(mb), color="C0", label="all files")
ax[0].plot(np.arange(1, len(mb) + 1), np.cumsum(rb), color="C3", label="restart files (rst/)")
ax[0].set_xscale("log"); ax[0].set_xlabel("directories, largest first"); ax[0].set_ylabel("cumulative size [GB]")
ax[0].legend(frameon=False, fontsize=8)
n = min(20, len(rows))
ax[1].barh(np.arange(n)[::-1], mb[:n], color="C0", label="all")
ax[1].barh(np.arange(n)[::-1], rb[:n], color="C3", label="rst/")
ax[1].set_yticks(np.arange(n)[::-1]); ax[1].set_yticklabels([r[0][2:17] for r in rows[:n]], fontsize=6)
ax[1].set_xlabel("size [GB]"); ax[1].legend(frameon=False, fontsize=8)
fig.suptitle("scratch/C-sidm: %.0f GB in %d directories, %.0f GB restart files" % (tot / 1024, len(rows), rtot / 1024), fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(a.out, "fig_disk.png"), dpi=130)
print(json.dumps({k: summ[k] for k in ("directories", "total_GB", "rst_GB")}))
