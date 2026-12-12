#!/usr/bin/env python3
"""Byte comparison of two run directories with the classes of the release regression
(tracks/core/analysis/release/regress_v04.py: identical, a = restart file differing only in the 36
never-set header bytes, b = parameter dump differing only in last_time lines, other).

    cmp_bytes.py A B

time.txt (GNU time) is left out. Prints the class of every file; exit 1 if any file is "other".
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "release"))
import regress_v04 as R  # noqa: E402


def main():
    a, b = sys.argv[1], sys.argv[2]
    res = R.compare(os.path.basename(a.rstrip("/")), a, b, skip=("time.txt",))
    n = 0
    for cls in ("identical", "a", "b", "a+b", "other"):
        for f in res[cls]:
            n += 1
            extra = res["details"].get(f, "")
            print("%-10s %s %s" % (cls, f, extra if extra else ""))
    print("SUMMARY %d files: %s" % (n, ", ".join("%s %d" % (c, len(res[c]))
                                                for c in ("identical", "a", "b", "a+b", "other"))))
    sys.exit(1 if res["other"] or n == 0 else 0)


if __name__ == "__main__":
    main()
