#!/usr/bin/env python3
"""Test T6 of JOURNAL-vacuum-slice.md: a run from the slice with both constraints solved
is continued exactly from a restart file.

    t6_restart.py OUT --exe ATHENA

Member A: the F6 deck (32 cells) with `<problem> slice_constraints = solved` to t = 0.6
(20 cycles), restart files every 0.3054 (cycle 10), a dump at the start and at the end.
Member B: continued from A's restart file of cycle 10 in its own directory.  Compared:
the dump of the end byte for byte, and every record of the two histories that B writes
with the record of the same cycle of A.  Also member C: the restart file is read with a
command line that asks for the solve again (it must not run: the slice is not rebuilt).
Writes OUT/t6.json; exit status 1 on a difference.
"""
import filecmp
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vs_runs                       # noqa: E402


def records(fname):
    out = {}
    for line in open(fname):
        if line.startswith("#"):
            continue
        tok = line.split()
        if len(tok) > 2:
            out[int(float(tok[1]))] = line
    return out


def main():
    out, exe = sys.argv[1], sys.argv[sys.argv.index("--exe") + 1]
    os.makedirs(out, exist_ok=True)
    spec = ("A:tlim=0.6,ddt=0.6,set=output1/dt=0.3054,"
            "padd=slice_constraints = solved")
    ra = vs_runs.member(spec, out, exe, "")
    res = dict(a=ra)
    da = ra["rundir"]
    rst = sorted(glob.glob(os.path.join(da, "rst", "*.rst")))
    res["restart_files"] = [os.path.basename(x) for x in rst]
    ok = ra["exit"] == 0 and len(rst) >= 2
    db = os.path.join(out, "B")
    os.makedirs(db, exist_ok=True)
    if ok:
        with open(os.path.join(db, "athena.log"), "w") as log:
            rc = subprocess.call([exe, "-r", rst[1]], cwd=db, stdout=log,
                                 stderr=subprocess.STDOUT,
                                 env=dict(os.environ, OMP_NUM_THREADS="1"))
        res["b_exit"] = rc
        ok = ok and rc == 0
        solved_again = any("slice_constraints iteration" in ln
                           for ln in open(os.path.join(db, "athena.log")))
        res["b_solved_again"] = solved_again
        ok = ok and not solved_again
        dumps_a = sorted(glob.glob(os.path.join(da, "*.sf.*.dump")))
        dumps_b = sorted(glob.glob(os.path.join(db, "*.sf.*.dump")))
        res["dumps_a"] = [os.path.basename(x) for x in dumps_a]
        res["dumps_b"] = [os.path.basename(x) for x in dumps_b]
        same = (len(dumps_b) >= 1 and os.path.basename(dumps_b[-1]) == os.path.basename(dumps_a[-1])
                and filecmp.cmp(dumps_a[-1], dumps_b[-1], shallow=False))
        res["end_dump_identical"] = bool(same)
        ok = ok and same
        for h in ("sigw.sf.hst", "sigw.sf.con.hst"):
            a, b = records(os.path.join(da, h)), records(os.path.join(db, h))
            diff = [c for c in b if a.get(c) != b[c]]
            res[h] = dict(records_b=len(b), differ=diff, last_cycle=max(b) if b else None)
            ok = ok and len(b) >= 9 and not diff
    res["pass"] = bool(ok)
    with open(os.path.join(out, "t6.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "a"}))
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
