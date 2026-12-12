#!/usr/bin/env python3
"""Byte comparison of the output files of two AthenaK run directories.

    cmp_runs.py A B [--skip-suffix .rst ...]

Per file present in either directory (athena.log, time.txt and symbolic links aside):
  identical         the same bytes
  identical-data    the same bytes after the embedded parameter dump (which differs)
  DIFFER            n differing bytes of m after the dump, or different lengths
  MISSING           in one directory only
Exit 0 if no file is DIFFER or MISSING.
"""
import os
import sys


def files(top):
    out = []
    for root, _, names in os.walk(top):
        for nm in names:
            p = os.path.join(root, nm)
            if nm in ("athena.log", "time.txt") or os.path.islink(p):
                continue
            out.append(os.path.relpath(p, top))
    return sorted(out)


def split_dump(data):
    i = data.find(b"<par_end>\n")
    if i < 0:
        return b"", data
    j = i + len(b"<par_end>\n")
    return data[:j], data[j:]


def main():
    a, b = sys.argv[1], sys.argv[2]
    skip = tuple(sys.argv[4:]) if len(sys.argv) > 3 and sys.argv[3] == "--skip-suffix" else ()
    fa, fb = files(a), files(b)
    bad = 0
    count = {"identical": 0, "identical-data": 0, "DIFFER": 0, "MISSING": 0}
    for f in sorted(set(fa) | set(fb)):
        if skip and f.endswith(skip):
            continue
        if f not in fa or f not in fb:
            print("MISSING         %s (in %s only)" % (f, "A" if f in fa else "B"))
            count["MISSING"] += 1
            bad = 1
            continue
        da = open(os.path.join(a, f), "rb").read()
        db = open(os.path.join(b, f), "rb").read()
        if da == db:
            count["identical"] += 1
            continue
        pa, ra = split_dump(da)
        pb, rb = split_dump(db)
        if ra == rb and pa != pb:
            count["identical-data"] += 1
            print("identical-data  %s (%d data bytes; parameter dumps differ)" % (f, len(ra)))
            continue
        if len(ra) != len(rb):
            print("DIFFER          %s: %d and %d bytes after the dump" % (f, len(ra), len(rb)))
        else:
            n = sum(1 for x, y in zip(ra, rb) if x != y)
            print("DIFFER          %s: %d of %d bytes after the dump" % (f, n, len(ra)))
        count["DIFFER"] += 1
        bad = 1
    print("compared %d files: %d identical, %d identical after the parameter dump, %d differ, "
          "%d missing" % (sum(count.values()), count["identical"], count["identical-data"],
                          count["DIFFER"], count["MISSING"]))
    return bad


if __name__ == "__main__":
    sys.exit(main())
