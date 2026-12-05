#!/usr/bin/env python3
"""Disk reading of scratch/core for batch 72 (batch spec 72: registered, at low priority).
(1) du of every entry of scratch/core (one ionice -c3 nice du call); (2) the restart files of
every chain directory (a 'chain' subdirectory) and what a thinning to the first, the last and
the named files would free; (3) the runs since batch 52's listing (run ids from
20261201-211300) with branch (from the manifests on core/nrpic and the slot branches), status
and purpose, for classification in DISK.md; figure of the largest entries.
usage: disk_b72.py <out_dir>"""
import json, os, re, subprocess, sys
OUT = sys.argv[1]
SCR = "/data/haiyangw/nrpic/scratch/core"
ROOT = "/data/haiyangw/nrpic/wt/core"
os.makedirs(OUT, exist_ok=True)
du = subprocess.run(["ionice", "-c3", "nice", "-n", "19", "du", "-x", "--max-depth=1",
                     "--block-size=1M", SCR], capture_output=True, text=True).stdout
sizes = {}
for line in du.splitlines():
    s, p = line.split("\t", 1)
    sizes[os.path.relpath(p, SCR)] = int(s)
total = sizes.pop(".", None)
with open(os.path.join(OUT, "du_b72.tsv"), "w") as f:
    for k, v in sorted(sizes.items(), key=lambda kv: -kv[1]):
        f.write(f"{v}\t{k}\n")
# chains
chains = []
for d in sorted(sizes):
    cdir = os.path.join(SCR, d, "chain")
    if not os.path.isdir(cdir):
        continue
    rst = []
    for dp, dn, fn in os.walk(os.path.join(SCR, d)):
        for n in fn:
            if n.endswith(".rst"):
                p = os.path.join(dp, n)
                rst.append((os.path.relpath(p, SCR), os.path.getsize(p)))
    rst.sort()
    status = ""
    sf = os.path.join(cdir, "STATUS")
    if os.path.exists(sf):
        status = open(sf).read().strip().splitlines()[0] if open(sf).read().strip() else ""
    keep = {rst[0][0], rst[-1][0]} if rst else set()
    free = sum(s for p, s in rst if p not in keep)
    chains.append({"dir": d, "status": status, "n_rst": len(rst),
                   "rst_bytes": sum(s for _, s in rst), "thinning_frees": free,
                   "keep": sorted(keep), "size_MB": sizes[d]})
# runs since batch 52's listing
def branch_runs(br):
    r = subprocess.run(["git", "-C", ROOT, "ls-tree", "--name-only", f"{br}:tracks/core/runs/"],
                       capture_output=True, text=True)
    return set(r.stdout.split()) if r.returncode == 0 else set()
brs = {"core/nrpic": branch_runs("HEAD"), "core/kick-order2": branch_runs("origin/core/kick-order2"),
       "core/tt-second-order": branch_runs("origin/core/tt-second-order"), "core/kick-family": branch_runs("origin/core/kick-family"), "core/tracks-acf": branch_runs("origin/core/tracks-acf"), "core/defects": branch_runs("origin/core/defects"), "core/noise-draws": branch_runs("origin/core/noise-draws"), "core/tt2-ensemble": branch_runs("origin/core/tt2-ensemble")}
new = []
for d in sorted(sizes):
    m = re.match(r"core-(\d{8})-(\d{6})-", d)
    if not m or (m.group(1), m.group(2)) < ("20261202", "101210"):
        continue
    br = [b for b, s in brs.items() if d in s]
    man = {}
    for b in br[:1]:
        ref = "HEAD" if b == "core/nrpic" else f"origin/{b}"
        r = subprocess.run(["git", "-C", ROOT, "show", f"{ref}:tracks/core/runs/{d}/manifest.json"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            man = json.loads(r.stdout)
    new.append({"dir": d, "size_MB": sizes[d], "branches": br, "status": man.get("status", ""),
                "kind": man.get("kind", ""), "purpose": man.get("purpose", "")[:160]})
res = {"total_MB": total, "n_entries": len(sizes), "chains": chains, "new_since_b52": new,
       "largest": sorted(sizes.items(), key=lambda kv: -kv[1])[:40]}
json.dump(res, open(os.path.join(OUT, "disk_b72.json"), "w"), indent=1)
print(f"scratch/core total {total/1e6:.3f} TB in {len(sizes)} entries")
print(f"chains: {len(chains)}, restart bytes {sum(c['rst_bytes'] for c in chains)/1e12:.3f} TB, "
      f"thinning to first+last frees {sum(c['thinning_frees'] for c in chains)/1e12:.3f} TB")
for c in chains:
    print(f"  {c['dir']} {c['status'][:30]:30s} rst {c['n_rst']:3d} {c['rst_bytes']/1e9:7.1f} GB frees {c['thinning_frees']/1e9:7.1f} GB")
print(f"new since b52: {len(new)} dirs, {sum(n['size_MB'] for n in new)/1e3:.1f} GB")
for n in sorted(new, key=lambda n: -n["size_MB"])[:25]:
    print(f"  {n['size_MB']:8d} MB {n['dir']} {','.join(n['branches'])} {n['status']} {n['purpose'][:90]}")
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
figstyle.use_style()
top = res["largest"][:30]
newset = {n["dir"] for n in new}
chainset = {c["dir"] for c in chains}
fig, ax = plt.subplots(figsize=(8.0, 6.0))
cols = ["C3" if k in newset else ("C1" if k in chainset else "C0") for k, _ in top]
ax.barh(range(len(top)), [v / 1e3 for _, v in top], color=cols)
ax.set_yticks(range(len(top))); ax.set_yticklabels([k for k, _ in top], fontsize=6)
ax.invert_yaxis(); ax.set_xlabel("size [GB] (blue: older run, orange: chain, red: since batch 52)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_disk_b72.png"), dpi=150)
print("figure", os.path.join(OUT, "fig_disk_b72.png"))
