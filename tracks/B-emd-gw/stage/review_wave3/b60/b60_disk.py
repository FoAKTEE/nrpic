#!/usr/bin/env python3
"""Disk of B-emd-gw under scratch/B-emd-gw/ (batch 60; decisions 0063 item 5, 0064 item 7, 0067
item 3, 0069 item 6). Reads only; deletes nothing.

Per entry of scratch/B-emd-gw/: size (`ionice -c3 nice -n 19 du -s --block-size=1M`), the run's
manifest (status, kind, purpose), chain status, restart files (`rst/<base>.NNNNN.rst` with their
companions `.prt`, `.prt.nwt`, `.sf`, `.amr`) per file number; restart files named by a record of
this owner (any text file under tracks/B-emd-gw/ that names `<base>.NNNNN.rst` on a line with the
run id, and every `-r <file>` of a manifest command); for chains that have ended, the
intermediate files a thinning to the first, the last and the named ones would free.

    python3 b60_disk.py OUTDIR
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
RST = re.compile(r"^(?P<base>.+)\.(?P<num>\d{5})\.rst(?P<comp>\..+)?$")
NAMED = re.compile(r"([A-Za-z0-9_\-]+\.\d{5}\.rst)")
RUNID = re.compile(r"B-\d{8}-\d{6}-[0-9a-f]{7}")


def du_mib(path):
    r = subprocess.run(["ionice", "-c3", "nice", "-n", "19", "du", "-s", "--block-size=1M", path],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.split()[0])
    except Exception:
        return None


def named_restarts():
    named = {}
    for fn in glob.glob(os.path.join(TRK, "**", "*"), recursive=True):
        if not os.path.isfile(fn) or os.path.getsize(fn) > 5_000_000:
            continue
        if not fn.endswith((".md", ".json", ".py", ".sh", ".list", ".athinput", ".txt", ".tsv")):
            continue
        try:
            txt = open(fn, errors="replace").read()
        except Exception:
            continue
        for line in txt.splitlines():
            names = NAMED.findall(line)
            if not names:
                continue
            for rid in RUNID.findall(line):
                for n in names:
                    named.setdefault(rid, {}).setdefault(n, set()).add(os.path.relpath(fn, TRK))
    for mf in glob.glob(os.path.join(TRK, "runs", "*", "manifest.json")):
        try:
            m = json.load(open(mf))
        except Exception:
            continue
        cmd = m.get("command") or []
        cmd = cmd if isinstance(cmd, list) else str(cmd).split()
        for i, c in enumerate(cmd):
            if c == "-r" and i + 1 < len(cmd):
                p = cmd[i + 1]
                for rid in RUNID.findall(p):
                    named.setdefault(rid, {}).setdefault(os.path.basename(p), set()).add(
                        os.path.relpath(mf, TRK) + " (-r)")
    return named


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    named = named_restarts()
    rows = []
    for e in sorted(os.listdir(S)):
        p = os.path.join(S, e)
        if not os.path.isdir(p):
            continue
        row = {"entry": e, "mib": du_mib(p)}
        mf = os.path.join(TRK, "runs", e, "manifest.json")
        if os.path.exists(mf):
            try:
                m = json.load(open(mf))
                row.update({"status": m.get("status"), "kind": m.get("kind"),
                            "purpose": (m.get("purpose") or "")[:140]})
            except Exception:
                pass
        st = os.path.join(p, "chain", "STATUS")
        row["chain"] = open(st).read().strip() if os.path.exists(st) else None
        rdir = os.path.join(p, "rst")
        nums = {}
        if os.path.isdir(rdir):
            for f in os.listdir(rdir):
                mm = RST.match(f)
                if mm:
                    k = int(mm.group("num"))
                    nums.setdefault(k, {"bytes": 0, "base": mm.group("base")})
                    nums[k]["bytes"] += os.path.getsize(os.path.join(rdir, f))
        if nums:
            ks = sorted(nums)
            nm = named.get(e, {})
            keep = {ks[0], ks[-1]}
            for n in nm:
                mm = RST.match(n)
                if mm:
                    keep.add(int(mm.group("num")))
            ended = row["chain"] in ("DONE", "FAILED", "STOPPED") or (row["chain"] is None and row.get("status") in ("completed", "failed", "stopped"))
            inter = [k for k in ks if k not in keep]
            row.update({"rst_files": len(ks), "rst_first": ks[0], "rst_last": ks[-1],
                        "rst_mib": sum(v["bytes"] for v in nums.values())/2**20,
                        "rst_per_file_mib": nums[ks[-1]]["bytes"]/2**20,
                        "named": {n: sorted(v) for n, v in nm.items()},
                        "ended": ended,
                        "intermediate_mib": (sum(nums[k]["bytes"] for k in inter)/2**20) if ended else None,
                        "keep": sorted(keep)})
        rows.append(row)
        print(e, row["mib"], row.get("rst_files"), flush=True)
    tot = sum(r["mib"] or 0 for r in rows)
    res = {"total_mib": tot, "n_entries": len(rows),
           "rst_mib": sum(r.get("rst_mib", 0) for r in rows),
           "intermediate_mib_ended": sum(r.get("intermediate_mib") or 0 for r in rows),
           "failed_mib": sum(r["mib"] or 0 for r in rows if r.get("status") == "failed"),
           "rows": sorted(rows, key=lambda r: -(r["mib"] or 0))}
    json.dump(res, open(os.path.join(out, "b60_disk.json"), "w"), indent=1, default=str)
    with open(os.path.join(out, "b60_disk.tsv"), "w") as f:
        f.write("entry\tGiB\tstatus\tchain\trst_files\trst_GiB\tintermediate_GiB\tkeep\tpurpose\n")
        for r in res["rows"]:
            f.write("\t".join(str(x) for x in (
                r["entry"], round((r["mib"] or 0)/1024, 1), r.get("status"), r.get("chain"),
                r.get("rst_files", ""), round(r.get("rst_mib", 0)/1024, 1),
                "" if r.get("intermediate_mib") is None else round(r["intermediate_mib"]/1024, 1),
                ",".join(str(k) for k in r.get("keep", [])), r.get("purpose", ""))) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))

    from nrpic import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    top = res["rows"][:20]
    fig, ax = plt.subplots(figsize=(10, 6.5))
    y = range(len(top))[::-1]
    tot_g = [(r["mib"] or 0)/1024 for r in top]
    rst_g = [r.get("rst_mib", 0)/1024 for r in top]
    int_g = [(r.get("intermediate_mib") or 0)/1024 for r in top]
    ax.barh(list(y), tot_g, color="0.8", label="whole directory")
    ax.barh(list(y), rst_g, color="C0", label="restart files")
    ax.barh(list(y), int_g, color="C3", label="intermediate restart files of ended chains")
    ax.set_yticks(list(y))
    ax.set_yticklabels([r["entry"] + (" (running)" if r.get("chain") == "RUNNING" else "") for r in top], fontsize=7)
    ax.set_xlabel("GiB")
    ax.set_title(f"scratch/B-emd-gw: {tot/2**20:.2f} TiB in {len(rows)} entries (20 largest)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_b60_disk.png"), dpi=130)


if __name__ == "__main__":
    main()
