"""Disk reading of the runs of the source item tt2-ensemble (low priority: ionice -c3
nice du), largest first.

    python3 disk.py <out> RUN_ID [RUN_ID ...]
"""
import json
import os
import subprocess
import sys

SCRATCH = "/data/haiyangw/nrpic/scratch/core"


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    rows = []
    for rid in sys.argv[2:]:
        d = os.path.join(SCRATCH, rid)
        if not os.path.isdir(d):
            rows.append(dict(run=rid, bytes=None))
            continue
        r = subprocess.run(["ionice", "-c3", "nice", "du", "-sb", d], capture_output=True,
                           text=True)
        nb = int(r.stdout.split()[0])
        nrst = 0
        for root, _, files in os.walk(d):
            nrst += sum(1 for f in files if f.endswith(".rst"))
        rows.append(dict(run=rid, bytes=nb, restart_files=nrst))
    rows.sort(key=lambda r: -(r["bytes"] or 0))
    for r in rows:
        print(f"{r['run']}  {('%.3f GB' % (r['bytes']/1e9)) if r['bytes'] else 'missing'}"
              f"  restart files {r.get('restart_files')}")
    tot = sum(r["bytes"] or 0 for r in rows)
    print(f"total {tot/1e9:.3f} GB")
    with open(os.path.join(out, "disk.json"), "w") as fp:
        json.dump(dict(rows=rows, total_bytes=tot), fp, indent=1)


if __name__ == "__main__":
    main()
