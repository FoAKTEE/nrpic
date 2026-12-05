#!/usr/bin/env python3
"""Tables for the flat-potential defect (core batch 64, journal FD-0 to FD-9).

From Track E's F8 flat table (every node V = V0 = 0.1194, dV/dphi = 0), write
  zero_table.txt    the same abscissas, V - V0 = 0 and dV/dphi = 0 at every node
                    (used with <scalar_field> v_offset = V0: the same potential to
                    rounding, but every product of the Hermite derivative is zero)
  coarse_table.txt  every 10th node of the original (node spacing x 10, same values)
and print V0 with 17 digits (for v_offset).

usage: make_tables.py <flat_table.txt> <outdir>
"""
import sys
from pathlib import Path


def read(path):
    rows, head = [], []
    for line in Path(path).read_text().splitlines():
        if line.startswith('#'):
            head.append(line)
            continue
        p = line.split()
        if len(p) == 3:
            rows.append(p)
    return head, rows


def main():
    src, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    head, rows = read(src)
    v0 = {r[1] for r in rows}
    d0 = {r[2] for r in rows}
    assert len(v0) == 1 and len(d0) == 1, 'table is not flat'
    v0s = rows[0][1]
    zero = ['# zero table from %s: V - V0 = 0, dV = 0 (use v_offset = %s)' % (src, v0s)]
    zero += ['%s 0.00000000000000000e+00 0.00000000000000000e+00' % r[0] for r in rows]
    (out / 'zero_table.txt').write_text('\n'.join(zero) + '\n')
    n = len(rows)
    keep = list(range(0, n, 10))
    if keep[-1] != n - 1:
        raise SystemExit('row count %d does not give every 10th node up to the end' % n)
    coarse = ['# every 10th node of %s (spacing x 10)' % src]
    coarse += [' '.join(rows[i]) for i in keep]
    (out / 'coarse_table.txt').write_text('\n'.join(coarse) + '\n')
    print('V0 %s rows %d coarse %d' % (v0s, n, len(keep)))


if __name__ == '__main__':
    main()
