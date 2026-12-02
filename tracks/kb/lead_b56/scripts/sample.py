#!/usr/bin/env python3
"""kb lead batch 56: seeded sample of claims 937-987 for a reading at their locators.

Reads the two claim plans (tensor_sota, future_work; the add actions in order are claims 937-953
and 954-987), checks the numbering against the claims_after tables of the packages, puts each
claim in a stratum, draws the sample with a fixed seed and prints, for every drawn claim, its text,
label and the source lines of each locator (with two lines of context) from kb-data/raw (read as
data, never executed). Output: sample.tsv and lines.md in --out.

Strata (the ones the tracks rely on first, named in the batch-56 task), all members taken:
  T, K, S, E  by id (STRATA below): linear tensor results, the induced-wave kernel, the printed
              stochastic Runge-Kutta step, the STOLAS set-up
  R           a seeded draw from the remaining fulltext claims until the sample has --n of the 51
  D           the draw-prefactor claims of arXiv:2502.06783 (604, 824, 825; not among the 51)
Judgement claims on runs (953, 957, 959) are checked against the run outputs, not here.
"""
import argparse, csv, json, os, random, re

RAW = "/data/haiyangw/nrpic/kb-data/raw/arxiv"
PLANS = [("tracks/kb/tensor_sota/plans/plan_claims.json", 937, "tracks/kb/tensor_sota/results/claims_after.tsv"),
         ("tracks/kb/future_work/plans/plan_claims.json", 954, "tracks/kb/future_work/results/claims_after.tsv")]


# Strata fixed by id before any locator was read (lead b56, from the claim texts only):
STRATA = {"T": [937, 942, 945, 950, 951, 952],      # linear tensor results and the tensor source
          "K": [958, 960],                          # kernel of the scalar-induced waves, review tails
          "S": [956],                               # the printed stochastic Runge-Kutta step
          "E": [967]}                               # STOLAS set-up (Track E's open question)
# D: the draw prefactor of arXiv:2502.06783 is in none of the 51; the claims on it (604, 824, 825)
# are read from the working database (read-only) and reported apart from the sample of the 51.
D_IDS = [604, 824, 825]
DB = "/data/haiyangw/nrpic/kb-data/db/kb.sqlite"


def stratum(c):
    for s, ids in STRATA.items():
        if c["id"] in ids:
            return s
    return "R" if c["label"] == "fulltext" else "J"


def load():
    out = []
    for plan, start, after in PLANS:
        acts = [a for a in json.load(open(plan))["actions"] if a["do"] == "add"]
        locs = {}
        with open(after) as f:
            for r in csv.DictReader(f, delimiter="\t"):
                locs[int(r["claim_id"])] = r.get("locator", "")
        for i, a in enumerate(acts):
            cid = start + i
            first = (a.get("locator") or "").split(";")[0].strip()
            ok = (not first) or (first in locs.get(cid, "")) or not locs.get(cid)
            out.append({"id": cid, "text": a["text"], "label": a["label"], "paper": a.get("paper"),
                        "locator": a.get("locator") or "", "numbering_ok": ok})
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
    return "\n".join(f"{'>' if a <= k <= b else ' '}{k:5d}: {src[k - 1][:400]}" for k in range(lo, hi + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=5620261202)
    ap.add_argument("--n", type=int, default=16)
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
    import sqlite3
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    for cid in D_IDS:
        r = db.execute("select text, label, paper_id, locator from claims where claim_id = ?", (cid,)).fetchone()
        sample.append({"id": cid, "text": r[0], "label": r[1], "paper": r[2], "locator": r[3] or "", "stratum": "D"})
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
    n = {s: sum(1 for c in sample if c["stratum"] == s) for s in "TKSERD"}
    print(f"claims {len(cl)}; numbering ok {sum(c['numbering_ok'] for c in cl)}; sample {len(sample)} {n}")


if __name__ == "__main__":
    main()
