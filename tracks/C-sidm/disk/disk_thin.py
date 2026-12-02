#!/usr/bin/env python3
"""What thinning the restart files of finished chains would free (batch 56; decision 0064 item 7).

    disk_thin.py --table disk_table.tsv --out DIR [--keep RUN:N ...]

For every run directory with restart files and status completed: keep the first and the last restart
file plus N named ones (default 0; --keep RUN:N for runs whose restart files a gate record or a
journal entry names), estimate what removing the rest frees (restart MB x (1 - kept/files)). Runs still
running (status submitted) are listed apart and not counted. Writes DIR/thin.tsv and prints totals.
"""
import argparse, os
ap = argparse.ArgumentParser()
ap.add_argument("--table", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--keep", nargs="*", default=[])
a = ap.parse_args()
extra = {k.split(":")[0]: int(k.split(":")[1]) for k in a.keep}
rows = [l.rstrip("\n").split("\t") for l in open(a.table)][1:]
tot = {"completed": 0.0, "other": 0.0}; n = 0
with open(os.path.join(a.out, "thin.tsv"), "w") as f:
    f.write("run\tgate\tstatus\trst_files\trst_MB\tkept\tfreed_MB\n")
    for r in rows:
        run, mb, rmb, rn, st, gate = r[0], int(r[1]), int(r[2]), int(r[3]), r[4], r[5]
        if rn <= 2:
            continue
        kept = min(rn, 2 + extra.get(run, 0))
        freed = rmb * (1 - kept / rn)
        f.write("%s\t%s\t%s\t%d\t%d\t%d\t%.0f\n" % (run, gate, st, rn, rmb, kept, freed))
        if st == "completed":
            tot["completed"] += freed; n += 1
        else:
            tot["other"] += freed
print("completed runs with restart files: %d; thinning frees %.0f GB; runs not completed (not counted): %.0f GB"
      % (n, tot["completed"] / 1024, tot["other"] / 1024))
