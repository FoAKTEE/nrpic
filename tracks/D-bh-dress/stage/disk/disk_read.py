#!/usr/bin/env python3
"""Disk of D-bh-dress, read without deleting (batch 60; decisions 0063 item 5, 0064 item 7, 0069 item 6).

    disk_read.py --out DIR

For every entry of scratch/D-bh-dress/ (run directories, tmp/):
  size           `ionice -c3 nice -n 19 du -s --block-size=1M` (low priority)
  manifest       tracks/D-bh-dress/runs/<id>/manifest.json: status, kind, gate, purpose, launcher
  chain          <dir>/chain/STATUS when the run is a chain
  restart files  <dir>/rst/<base>.NNNNN.rst with their companions <base>.NNNNN.* (prt, prt.nwt, ...): count,
                 bytes, the first and the last by number
  named          restart files a record of this owner names: any text file under tracks/D-bh-dress/ holding
                 '<run id>/rst/<base>.NNNNN.rst', or '<base>.NNNNN' (with or without .rst) where <base> is the
                 restart base of the run (a base used by several runs counts as named in each: conservative)
  thinning       for a run that has ended (chain STATUS DONE/FAILED/STOPPED, or a manifest closed): the bytes
                 that keeping the first, the last and the named restart files would free. Nothing is deleted.
Writes DIR/disk.json, DIR/disk.tsv and DIR/fig_disk.png (the 15 largest entries, split into kept restart
files, thinnable restart files and everything else).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRACK = os.path.abspath(os.path.join(HERE, "..", ".."))
WT = os.path.abspath(os.path.join(TRACK, "..", ".."))
sys.path.insert(0, os.path.join(WT, "python"))
from nrpic import figstyle as fs  # noqa: E402

S = "/data/haiyangw/nrpic/scratch/D-bh-dress"
FULL = re.compile(r"(D-\d{8}-\d{6}-[0-9a-f]{7})/rst/([A-Za-z0-9_]+\.\d{5}\.rst)")
SHORT = re.compile(r"\b([A-Za-z][A-Za-z0-9_]*)\.(\d{5})(?:\.rst)?\b")
RUNNING = {"QUEUED", "RUNNING", "PENDING"}


def du_mb(path):
    r = subprocess.run(["ionice", "-c3", "nice", "-n", "19", "du", "-s", "--block-size=1M", path],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.split()[0])
    except (IndexError, ValueError):
        return -1


def manifest(rid):
    p = os.path.join(TRACK, "runs", rid, "manifest.json")
    try:
        return json.load(open(p))
    except Exception:  # noqa: BLE001
        return None


def records():
    texts = []
    for root, dirs, files in os.walk(TRACK):
        dirs[:] = [d for d in dirs if d not in (".venv", "__pycache__")]
        for f in files:
            if not f.endswith((".md", ".py", ".json", ".athinput", ".sh", ".txt", ".tsv", ".tex", ".list")):
                continue
            p = os.path.join(root, f)
            try:
                if os.path.getsize(p) > 20 << 20:
                    continue
                texts.append((os.path.relpath(p, WT), open(p, errors="replace").read()))
            except OSError:
                continue
    return texts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    texts = records()
    full = {}
    short = {}
    for rel, txt in texts:
        for rid, rst in FULL.findall(txt):
            full.setdefault(rid, {}).setdefault(rst, set()).add(rel)
        for base, num in SHORT.findall(txt):
            short.setdefault(f"{base}.{num}.rst", set()).add(rel)
    rows = []
    for e in sorted(os.listdir(S)):
        d = os.path.join(S, e)
        if not os.path.isdir(d):
            continue
        row = {"entry": e, "mb": du_mb(d)}
        m = manifest(e)
        if m:
            row.update(status=m.get("status"), kind=m.get("kind"), gate=m.get("gate"), launcher=m.get("launcher"),
                       purpose=(m.get("purpose") or "")[:200])
        st = os.path.join(d, "chain", "STATUS")
        if os.path.exists(st):
            row["chain_status"] = open(st).read().split()[0] if open(st).read().split() else ""
        rst = sorted(glob.glob(os.path.join(d, "rst", "*.rst")))
        files = glob.glob(os.path.join(d, "rst", "*"))
        size = {}
        for p in files:
            b = os.path.basename(p)
            mm = re.match(r"([A-Za-z0-9_]+\.\d{5})\.", b)
            if mm and os.path.isfile(p) and not os.path.islink(p):
                size[mm.group(1) + ".rst"] = size.get(mm.group(1) + ".rst", 0) + os.path.getsize(p)
        names = sorted(os.path.basename(p) for p in rst)
        row["n_rst"] = len(names)
        row["rst_bytes"] = sum(size.get(n, 0) for n in names)
        if names:
            first, last = names[0], names[-1]
            row["first"], row["last"] = first, last
            nm = {}
            for n, by in full.get(e, {}).items():
                nm.setdefault(n, set()).update(by)
            for n in names:
                if n in short:
                    nm.setdefault(n, set()).update(short[n])
            row["named"] = sorted(n for n in nm if n in names)
            row["named_by"] = {n: sorted(v)[:4] for n, v in nm.items() if n in names}
            keep = {first, last} | set(row["named"])
            row["keep_bytes"] = sum(size.get(k, 0) for k in keep)
            cs = row.get("chain_status", "")
            ended = (cs not in RUNNING) and ((row.get("status") or "") not in ("submitted", "running", "queued"))
            row["ended"] = bool(ended)
            row["thin_bytes"] = (row["rst_bytes"] - row["keep_bytes"]) if ended else 0
        rows.append(row)
        print(f"{e}: {row['mb']} MiB, {row['n_rst']} rst, status {row.get('status')} {row.get('chain_status', '')}",
              flush=True)
    rows.sort(key=lambda r: -r["mb"])
    tot = sum(r["mb"] for r in rows if r["mb"] > 0)
    out = {"total_mib": tot, "rows": rows,
           "rst_total_bytes": sum(r.get("rst_bytes", 0) for r in rows),
           "thin_total_bytes": sum(r.get("thin_bytes", 0) for r in rows),
           "failed_mib": sum(r["mb"] for r in rows if r.get("status") == "failed" and r["mb"] > 0)}
    json.dump(out, open(os.path.join(a.out, "disk.json"), "w"), indent=1, default=str)
    with open(os.path.join(a.out, "disk.tsv"), "w") as f:
        f.write("entry\tMiB\tstatus\tchain\tkind\tgate\tn_rst\trst_GiB\tthin_GiB\tfirst\tlast\tnamed\tpurpose\n")
        for r in rows:
            f.write("\t".join(str(x) for x in (
                r["entry"], r["mb"], r.get("status"), r.get("chain_status", ""), r.get("kind"), r.get("gate"),
                r["n_rst"], f"{r.get('rst_bytes', 0) / 2**30:.1f}", f"{r.get('thin_bytes', 0) / 2**30:.1f}",
                r.get("first", ""), r.get("last", ""), ",".join(r.get("named", [])), r.get("purpose", ""))) + "\n")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    top = rows[:15]
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    y = range(len(top))
    kept = [r.get("keep_bytes", 0) / 2**30 if r.get("n_rst") else 0 for r in top]
    thin = [r.get("thin_bytes", 0) / 2**30 for r in top]
    other = [max(r["mb"] / 1024 - k - t, 0) for r, k, t in zip(top, kept, thin)]
    unended = [(r.get("rst_bytes", 0) - r.get("keep_bytes", 0)) / 2**30 if r.get("n_rst") and not r.get("ended")
               else 0 for r in top]
    ax.barh(y, kept, color="C0", label="restart files kept (first, last, named)")
    ax.barh(y, thin, left=kept, color="C3", label="intermediate restart files of ended runs")
    ax.barh(y, unended, left=[k + t for k, t in zip(kept, thin)], color="C1", label="restart files of running runs")
    ax.barh(y, other, left=[k + t + u for k, t, u in zip(kept, thin, unended)], color="0.7", label="other outputs")
    ax.set_yticks(list(y))
    ax.set_yticklabels([r["entry"] for r in top], fontsize=6.5)
    ax.invert_yaxis()
    ax.set_xlabel("GiB")
    ax.set_title(f"scratch/D-bh-dress: {tot / 1024:.0f} GiB in {len(rows)} entries; 15 largest", fontsize=9)
    ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_disk.png"), dpi=130)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
