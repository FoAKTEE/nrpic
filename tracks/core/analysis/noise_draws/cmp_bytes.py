#!/usr/bin/env python3
"""Byte comparison of two sets of runs of nd_runs.py (same cases and seeds).

    cmp_bytes.py <out> <runs A> <runs B> [--ens-a E] [--ens-b E] [--skip-text]

Every file of a run except athena.log; with --skip-text also the copy of the deck (it holds
the option line when the ensembles are named differently).  Writes cmp.json, prints one line
per run and VERDICT.
"""
import argparse
import hashlib
import json
import os
import sys


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--ens-a", default=None)
    ap.add_argument("--ens-b", default=None)
    ap.add_argument("--skip-text", action="store_true")
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    ra = json.load(open(os.path.join(o.a, "runs.json")))
    rb = json.load(open(os.path.join(o.b, "runs.json")))
    res, ok = [], True
    for x in ra:
        if o.ens_a and x["ensemble"] != o.ens_a:
            continue
        ys = [y for y in rb if y["deck_key"] == x["deck_key"] and y["seed"] == x["seed"]
              and y["ensemble"] == (o.ens_b or x["ensemble"])]
        if not ys:
            continue
        y = ys[0]
        fa = sorted(f for f in os.listdir(x["dir"]) if f != "athena.log")
        fb = sorted(f for f in os.listdir(y["dir"]) if f != "athena.log")
        if o.skip_text:
            fa = [f for f in fa if not f.endswith(".athinput")]
            fb = [f for f in fb if not f.endswith(".athinput")]
        same = [f for f in fa if f in fb and sha(os.path.join(x["dir"], f))
                == sha(os.path.join(y["dir"], f))]
        diff = sorted((set(fa) | set(fb)) - set(same))
        ok = ok and not diff and bool(same)
        res.append(dict(deck=x["deck_key"], seed=x["seed"], a=x["ensemble"],
                        b=y["ensemble"], identical=len(same), different=diff))
        print(x["deck_key"], x["seed"], x["ensemble"], "vs", y["ensemble"], "identical",
              len(same), "different", diff)
    ok = ok and bool(res)
    json.dump(dict(runs=res, verdict="PASS" if ok else "FAIL"),
              open(os.path.join(o.out, "cmp.json"), "w"), indent=1)
    print("VERDICT", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
