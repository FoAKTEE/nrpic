#!/usr/bin/env python3
"""Batch 56, decisions 0063 item 5 and 0064 item 7: the disk of F-hills, read without deleting.

    b56_disk.py --out DIR

For every entry of scratch/F-hills/ (run directories and tmp/):
  size              `ionice -c3 nice du -s --block-size=1M` (low priority, as the task asks)
  manifest          tracks/F-hills/runs/<id>/manifest.json: status, kind, gate, purpose, parents
  restart files     <dir>/rst/hills.NNNNN.rst: count, bytes, the first and the last (time from the
                    header, b42_finder_branches.header, read for those two only)
  named             restart files that a record of this owner names by path (any text file under
                    tracks/F-hills/ that holds '<run id>/rst/hills.NNNNN.rst', the 'nrpic_resume='
                    and '-r' paths of manifests), plus the list NAMED below (files a gate record or
                    a planned check names by number)
  thinning          for a chain that has ended (manifest status completed, closed or failed, not a
                    run still in the queue): what keeping the first, the last and the named restart
                    files would free. Nothing is deleted by this script or by this owner.
Writes DIR/b56_disk.json, DIR/b56_disk.tsv and DIR/fig_b56_disk.{pdf,png}.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import b42_finder_branches as fb  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

S = "/data/haiyangw/nrpic/scratch/F-hills"
TRACK = os.path.join(WT, "tracks", "F-hills")
RUNID = re.compile(r"(F-\d{8}-\d{6}-[0-9a-f]{7})/rst/(hills\.\d{5}\.rst)")
# Named by number in gate records or planned checks (path not spelled out in full there):
NAMED = {
    # A2 (m/16, 0-200 M): G1 OPEN.md l. 22 (in-place continuation from 00166); finder-grid checks
    # of decision 0057 item 3 at 110 M (00078) and 200 M (00180), b46_finder_grid.json
    "F-20261124-210400-902c650": {"hills.00078.rst", "hills.00166.rst", "hills.00180.rst"},
    # C2 (m/12, 20-200 M): the 200-M finder-grid case still owed (G46-2), newest file 00144
    "F-20261126-131751-89eaff8": {"hills.00144.rst"},
    # R12 (pair alone m/12, 0-21 M): restart 6 is the parent of q0129 (F-20261201-132855-a0e2e04)
    "F-20261121-153707-1eaa5d4": {"hills.00006.rst"},
}
RUNNING = {"submitted", "running", "queued", "pending"}


def du_mb(path):
    r = subprocess.run(["ionice", "-c3", "nice", "-n", "19", "du", "-s", "--block-size=1M", path],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.split()[0])
    except (IndexError, ValueError):
        return -1


def manifest(rid):
    p = os.path.join(TRACK, "runs", rid, "manifest.json")
    if not os.path.exists(p):
        return None
    try:
        return json.load(open(p))
    except Exception:  # noqa: BLE001
        return None


def named_in_records():
    named = {}
    for root, _dirs, files in os.walk(TRACK):
        if "/.venv" in root:
            continue
        for f in files:
            if not f.endswith((".md", ".py", ".json", ".athinput", ".sh", ".txt", ".tsv", ".tex")):
                continue
            p = os.path.join(root, f)
            try:
                if os.path.getsize(p) > 20 << 20:
                    continue
                txt = open(p, errors="replace").read()
            except OSError:
                continue
            for rid, rst in RUNID.findall(txt):
                named.setdefault(rid, {}).setdefault(rst, set()).add(os.path.relpath(p, WT))
    return named


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rec_named = named_in_records()
    rows = []
    for e in sorted(os.listdir(S)):
        d = os.path.join(S, e)
        if not os.path.isdir(d):
            continue
        row = {"entry": e, "mb": du_mb(d)}
        m = manifest(e)
        if m:
            row.update(status=m.get("status"), kind=m.get("kind"), gate=m.get("gate"),
                       purpose=(m.get("purpose") or "")[:160], parents=m.get("parents"))
        rst = sorted(glob.glob(os.path.join(d, "rst", "hills.*.rst")))
        sizes = {os.path.basename(p): os.path.getsize(p) for p in rst}
        row["n_rst"] = len(rst)
        row["rst_bytes"] = sum(sizes.values())
        if rst:
            first, last = os.path.basename(rst[0]), os.path.basename(rst[-1])
            row["first"], row["last"] = first, last
            for k, p in (("t_first", rst[0]), ("t_last", rst[-1])):
                try:
                    row[k] = fb.header(p)["time"]
                except Exception as ex:  # noqa: BLE001
                    row[k] = f"header: {ex}"
            nm = set(NAMED.get(e, set())) | set(rec_named.get(e, {}).keys())
            row["named"] = sorted(n for n in nm if n in sizes)
            row["named_missing"] = sorted(n for n in nm if n not in sizes)
            row["named_by"] = {k: sorted(v) for k, v in rec_named.get(e, {}).items()}
            keep = {first, last} | set(row["named"])
            row["keep_bytes"] = sum(sizes[k] for k in keep)
            ended = (row.get("status") or "") not in RUNNING
            row["thin_bytes"] = (row["rst_bytes"] - row["keep_bytes"]) if ended else 0
            row["chain_ended"] = ended
        rows.append(row)
        print(f"{e}: {row['mb']} MB, {row['n_rst']} rst, status {row.get('status')}", flush=True)
    rows.sort(key=lambda r: -r["mb"])
    tot = sum(r["mb"] for r in rows if r["mb"] > 0)
    out = {"total_mb": tot, "rows": rows,
           "thin_total_bytes": sum(r.get("thin_bytes", 0) for r in rows),
           "rst_total_bytes": sum(r.get("rst_bytes", 0) for r in rows)}
    json.dump(out, open(os.path.join(a.out, "b56_disk.json"), "w"), indent=1, default=str)
    with open(os.path.join(a.out, "b56_disk.tsv"), "w") as f:
        f.write("entry\tMB\tstatus\tkind\tgate\tn_rst\trst_GB\tthin_GB\tfirst\tlast\tnamed\tpurpose\n")
        for r in rows:
            f.write("\t".join(str(x) for x in (
                r["entry"], r["mb"], r.get("status"), r.get("kind"), r.get("gate"), r["n_rst"],
                f"{r['rst_bytes'] / 1e9:.1f}", f"{r.get('thin_bytes', 0) / 1e9:.1f}", r.get("first", ""),
                r.get("last", ""), ",".join(r.get("named", [])), r.get("purpose", "")))
                + "\n")
    # figure: the 15 largest entries, split into restart files kept / thinnable / everything else
    fs.use_style()
    top = rows[:15]
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    y = list(range(len(top)))[::-1]
    other = [max(r["mb"] / 1e3 - r.get("rst_bytes", 0) / 1e9, 0) for r in top]
    keep = [r.get("keep_bytes", 0) / 1e9 if r.get("n_rst") else 0 for r in top]
    thin = [r.get("thin_bytes", 0) / 1e9 for r in top]
    held = [(r.get("rst_bytes", 0) - r.get("keep_bytes", 0) - r.get("thin_bytes", 0)) / 1e9 if r.get("n_rst") else 0
            for r in top]
    left = [0.0] * len(top)
    for vals, lab, col in ((other, "other outputs", "0.6"), (keep, "restart: first, last, named", "C0"),
                           (thin, "restart: intermediate, chain ended", "C3"),
                           (held, "restart: chain still running", "C2")):
        ax.barh(y, vals, left=left, color=col, label=lab)
        left = [l + v for l, v in zip(left, vals)]
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['entry']}" for r in top], fontsize=7)
    ax.set_xlabel("size [GB]")
    ax.set_title(f"scratch/F-hills: {tot / 1e6:.2f} TB; thinnable {out['thin_total_bytes'] / 1e12:.2f} TB", fontsize=9)
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_b56_disk"))
    print(f"total {tot / 1e6:.3f} TB; restart {out['rst_total_bytes'] / 1e12:.3f} TB; "
          f"thinnable {out['thin_total_bytes'] / 1e12:.3f} TB", flush=True)


if __name__ == "__main__":
    main()
