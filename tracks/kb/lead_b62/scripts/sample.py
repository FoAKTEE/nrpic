#!/usr/bin/env python3
"""kb lead batch 62: seeded sample of claims 990-1006 (package gauge_tt2) for a reading at their
locators by a session that did not write them.

Reads the claim plan of gauge_tt2 (its add actions in order are claims 990-1006), checks the
numbering against the package's claims_after.tsv, puts each claim in a stratum, draws the sample
with a fixed seed and prints, for every drawn claim, its text, label and the source lines of each
locator (two lines of context) from kb-data/raw (read as text data, never executed).
Output: all.tsv, sample.tsv and lines.md in --out.

Strata fixed by id before any locator was read (the batch-62 task names what Track E and core
rely on first):
  G  996        the general second-order gauge rule (9.1) was checked against (De Luca et al.)
  K  997        the gauge of the radiation-era kernel (Kohri-Terada)
  S  992, 995   growth of the terms with E in the synchronous gauge (Domenech-Sasaki, Lu et al.)
  L  998        set-up of the published STOLAS lattice run with the linear potential
  W  1000, 1001 well-posed formulations beyond GR (Launay et al., Kovacs-Reall)
  R             a seeded draw from the other fulltext claims (990, 991, 993, 994, 999, 1002)
  J             judgement claims 1003-1006: checked against the run outputs, not here
"""
import argparse
import csv
import json
import os
import random
import re

RAW = "/data/haiyangw/nrpic/kb-data/raw/arxiv"
PLAN = "tracks/kb/gauge_tt2/plans/plan_claims.json"
AFTER = "tracks/kb/gauge_tt2/results/claims_after.tsv"
START = 990
STRATA = {"G": [996], "K": [997], "S": [992, 995], "L": [998], "W": [1000, 1001]}


def stratum(c):
    for s, ids in STRATA.items():
        if c["id"] in ids:
            return s
    return "R" if c["label"] == "fulltext" else "J"


def load():
    acts = [a for a in json.load(open(PLAN))["actions"] if a["do"] == "add"]
    locs = {}
    with open(AFTER) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            locs[int(r["claim_id"])] = r.get("locator", "")
    out = []
    for i, a in enumerate(acts):
        cid = START + i
        loc = a.get("locator") or ""
        out.append({"id": cid, "text": a["text"], "label": a["label"], "paper": a.get("paper"),
                    "locator": loc, "numbering_ok": loc.strip() == (locs.get(cid) or "").strip()})
    return out


def lines(loc):
    m = re.match(r"\s*([^:]+?)(v\d+):([^:]+):L(\d+)(?:-(\d+))?\s*$", loc)
    if not m:
        return f"(locator not of the form id vN:file:Lx-y: {loc!r})"
    pid, ver, fn, a, b = m.group(1), m.group(2), m.group(3), int(m.group(4)), int(m.group(5) or m.group(4))
    path = os.path.join(RAW, pid.replace("/", "_"), ver, "src", fn)
    if not os.path.isfile(path):
        return f"(file missing: {path})"
    with open(path, encoding="utf-8", errors="replace") as f:
        src = f.read().splitlines()
    lo, hi = max(1, a - 2), min(len(src), b + 2)
    return "\n".join(f"{'>' if a <= k <= b else ' '}{k:5d}: {src[k - 1][:500]}" for k in range(lo, hi + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=6220261202)
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--out", required=True)
    o = ap.parse_args()
    cl = load()
    for c in cl:
        c["stratum"] = stratum(c)
    rng = random.Random(o.seed)
    first = [c for c in cl if c["stratum"] not in ("R", "J")]
    rest = [c for c in cl if c["stratum"] == "R"]
    rng.shuffle(rest)
    sample = first + rest[:max(0, o.n - len(first))]
    os.makedirs(o.out, exist_ok=True)
    with open(os.path.join(o.out, "all.tsv"), "w") as f:
        f.write("claim_id\tstratum\tlabel\tpaper\tnumbering_ok\tlocator\n")
        for c in cl:
            f.write(f"{c['id']}\t{c['stratum']}\t{c['label']}\t{c['paper']}\t{c['numbering_ok']}\t{c['locator']}\n")
    with open(os.path.join(o.out, "sample.tsv"), "w") as f:
        f.write("claim_id\tstratum\tlabel\tpaper\tlocator\n")
        for c in sample:
            f.write(f"{c['id']}\t{c['stratum']}\t{c['label']}\t{c['paper']}\t{c['locator']}\n")
    with open(os.path.join(o.out, "lines.md"), "w") as f:
        for c in sample:
            f.write(f"## claim {c['id']} [{c['stratum']}] {c['label']} {c['paper']}\n\n{c['text']}\n\n")
            for loc in [x for x in c["locator"].split(";") if x.strip()]:
                f.write(f"locator {loc.strip()}\n```\n{lines(loc)}\n```\n")
            f.write("\n")
    n = {s: sum(1 for c in sample if c["stratum"] == s) for s in "GKSLWR"}
    print(f"claims {len(cl)}; numbering ok {sum(c['numbering_ok'] for c in cl)}; "
          f"sample {len(sample)} {n}; drawn R: {[c['id'] for c in sample if c['stratum'] == 'R']}")


if __name__ == "__main__":
    main()
