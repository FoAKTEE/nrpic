#!/usr/bin/env python3
"""The released ladder of <particles_amr> (lines "NRPIC refine: ...") against the lines of
<z4c_amr> method = lapse_ratio on the same deck (journal entry 2, P-pamr).

  cmp_pamr.py <log with NRPIC refine lines> <log with Z4c_AMR lapse_ratio lines (verbose 2)>

The released function counts every block it would let go as -1, root blocks included; the new
one gives a root block 0.  So d_released = d_new + (root blocks the new one flags 0)."""
import re
import sys

from c2lib import read_log

pat = re.compile(r"^NRPIC refine: cycle (\d+) time (\S+) blocks (\d+) flagged \+(\d+) -(\d+)"
                 r".*min lapse ratio (\S+)")
old = {}
for line in open(sys.argv[1], errors="replace"):
    m = pat.match(line)
    if m:
        old[int(m.group(1))] = (int(m.group(3)), int(m.group(4)), int(m.group(5)),
                                float(m.group(6)))
new = read_log(sys.argv[2])
ok = bool(old) and set(old) == set(new)
print(f"checks: released {len(old)}, new {len(new)}")
worst = 0.0
for c in sorted(set(old) & set(new)):
    n, u, d, r = old[c]
    ch = new[c]
    root0 = sum(1 for k, (ratio, f) in ch["blocks"].items() if k[0] == 0 and f == 0)
    rel = abs(r - ch["min_ratio"])/abs(ch["min_ratio"])
    worst = max(worst, rel)
    # the released line prints six digits: 5e-6 relative is its resolution
    good = (n == ch["nmb"] and u == ch["nup"] and d == ch["ndown"] + root0 and rel < 5e-6)
    ok = ok and good
    print(f"cycle {c}: blocks {n} / {ch['nmb']}; up {u} / {ch['nup']}; down {d} / "
          f"{ch['ndown']} + {root0} root blocks kept; min ratio {r} / {ch['min_ratio']:.17g} "
          f"({rel:.1e})  {'ok' if good else 'FAIL'}")
print(f"largest relative difference of the smallest ratio {worst:.2e} (six printed digits)")
print("PAMR COMPARE:", "HOLDS" if ok else "FAILS")
