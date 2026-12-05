#!/usr/bin/env python3
"""The criterion's lines of two runs, cycle by cycle, as text.

  cmp_lines.py <reference athena.log> <other athena.log> [--from CYCLE]

For every check cycle the second log has (from CYCLE on): the lines of that cycle must be the
same text as the reference's.  Prints the first difference and the largest difference of a
ratio where the texts differ.  Exit 0 if every common cycle is the same text and the second
log has at least one check."""
import argparse
import sys

from c2lib import read_log

ap = argparse.ArgumentParser()
ap.add_argument("ref")
ap.add_argument("other")
ap.add_argument("--from", dest="start", type=int, default=0)
a = ap.parse_args()
A, B = read_log(a.ref), read_log(a.other)
cyc = [c for c in sorted(B) if c >= a.start]
missing = [c for c in cyc if c not in A]
same = [c for c in cyc if c in A and A[c]["text"] == B[c]["text"]]
diff = [c for c in cyc if c in A and A[c]["text"] != B[c]["text"]]
print(f"checks of the second log: {len(cyc)} (cycles {cyc[0] if cyc else '-'} to {cyc[-1] if cyc else '-'}); "
      f"same text {len(same)}; different text {len(diff)}; not in the reference {len(missing)}")
if diff:
    c = diff[0]
    mesh = set(A[c]["blocks"]) == set(B[c]["blocks"])
    flags = mesh and all(A[c]["blocks"][k][1] == B[c]["blocks"][k][1] for k in A[c]["blocks"])
    worst = 0.0
    for c2 in diff:
        for k in A[c2]["blocks"]:
            if k in B[c2]["blocks"]:
                worst = max(worst, abs(A[c2]["blocks"][k][0] - B[c2]["blocks"][k][0]))
    print(f"first differing cycle {c}: same MeshBlocks {mesh}; same flags {flags}; largest "
          f"|ratio difference| over differing cycles {worst:.3e}")
    meshes = all(set(A[c2]["blocks"]) == set(B[c2]["blocks"]) for c2 in diff)
    print(f"MeshBlocks equal at every differing cycle: {meshes}")
ok = bool(cyc) and not diff and not missing
print("LINES:", "SAME TEXT" if ok else "DIFFER")
sys.exit(0 if ok else 1)
