#!/usr/bin/env python3
"""The criterion's lines of two runs, cycle by cycle.

  cmp_lines.py <reference athena.log> <other athena.log> [--from CYCLE] [--tol T]

For every check cycle the second log has (from CYCLE on): are the lines of that cycle the
same text as the reference's; are the MeshBlocks the same; are the flags the same; how far
apart are the ratios and the means.  Without --tol: exit 0 only if every cycle of the
second log is in the reference and is the same text.  With --tol T: exit 0 if the
MeshBlocks and the flags are the same at every cycle and no ratio differs by more than T."""
import argparse
import sys

from c2lib import read_log

ap = argparse.ArgumentParser()
ap.add_argument("ref")
ap.add_argument("other")
ap.add_argument("--from", dest="start", type=int, default=0)
ap.add_argument("--tol", type=float, default=None)
a = ap.parse_args()
A, B = read_log(a.ref), read_log(a.other)
cyc = [c for c in sorted(B) if c >= a.start]
missing = [c for c in cyc if c not in A]
common = [c for c in cyc if c in A]
same = [c for c in common if A[c]["text"] == B[c]["text"]]
diff = [c for c in common if A[c]["text"] != B[c]["text"]]
print(f"checks of the second log: {len(cyc)} (cycles {cyc[0] if cyc else '-'} to {cyc[-1] if cyc else '-'}); "
      f"same text {len(same)}; different text {len(diff)}; not in the reference {len(missing)}")
mesh_bad = [c for c in common if set(A[c]["blocks"]) != set(B[c]["blocks"])]
flag_bad = [c for c in common if c not in mesh_bad and
            any(A[c]["blocks"][k][1] != B[c]["blocks"][k][1] for k in A[c]["blocks"])]
worst = wmean = wtime = 0.0
for c in common:
    wmean = max(wmean, abs(A[c]["mean"] - B[c]["mean"]))
    wtime = max(wtime, abs(A[c]["time"] - B[c]["time"]))
    for k in A[c]["blocks"]:
        if k in B[c]["blocks"]:
            worst = max(worst, abs(A[c]["blocks"][k][0] - B[c]["blocks"][k][0]))
print(f"MeshBlocks differ at {len(mesh_bad)} of {len(common)} common checks"
      + (f" (first at cycle {mesh_bad[0]})" if mesh_bad else "")
      + f"; flags differ at {len(flag_bad)}" + (f" (first at cycle {flag_bad[0]})" if flag_bad else ""))
print(f"largest |ratio difference| {worst:.3e}; largest |mean difference| {wmean:.3e}; "
      f"largest |time difference| {wtime:.3e}")
if a.tol is None:
    ok = bool(cyc) and not diff and not missing
    print("LINES:", "SAME TEXT" if ok else "DIFFER")
else:
    ok = bool(cyc) and not missing and not mesh_bad and not flag_bad and worst <= a.tol
    print(f"LINES within {a.tol:g}:", "HOLDS" if ok else "FAILS")
sys.exit(0 if ok else 1)
