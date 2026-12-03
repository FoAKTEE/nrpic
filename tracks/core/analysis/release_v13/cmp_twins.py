#!/usr/bin/env python3
"""Prediction Y0 of batch 73: byte comparison of runs of the candidate's contracting build with
the processor twins the yardstick uses as the other side.

    python3 cmp_twins.py <out> NEW_DIR:TWIN_DIR [NEW_DIR:TWIN_DIR ...]

Every regular file of TWIN_DIR (recursively, rst/ included) except athena*.log is compared
with the file of the same relative path in NEW_DIR. Writes cmp_twins.json; prints one line
per pair and VERDICT (IDENTICAL when every file has the same bytes).
"""
import hashlib
import json
import os
import sys


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def files(d):
    out = []
    for root, _, fs in os.walk(d):
        for f in fs:
            if f.startswith("athena") and f.endswith(".log"):
                continue
            out.append(os.path.relpath(os.path.join(root, f), d))
    return sorted(out)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res, ok = {}, True
    for spec in sys.argv[2:]:
        new, twin = spec.split(":")
        ft = files(twin)
        diff, missing = [], []
        for f in ft:
            p = os.path.join(new, f)
            if not os.path.exists(p):
                missing.append(f)
            elif sha(p) != sha(os.path.join(twin, f)):
                diff.append(f)
        same = not diff and not missing
        ok &= same
        res[spec] = dict(n=len(ft), differ=diff, missing=missing, identical=same)
        print("%s against %s: %d files, %d differ, %d missing%s" % (
            new, twin, len(ft), len(diff), len(missing),
            "" if same else " (first: %s)" % (diff + missing)[:3]))
    json.dump(res, open(os.path.join(out, "cmp_twins.json"), "w"), indent=1)
    print("VERDICT", "IDENTICAL" if ok else "DIFFER")


if __name__ == "__main__":
    main()
