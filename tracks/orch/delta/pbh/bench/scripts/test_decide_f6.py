#!/usr/bin/env python3
"""Test of decide.py on the F6 card runs of C1 (bench/JOURNAL.md entry 2, prediction P-T1).

    python3 test_decide_f6.py OUT

F6 wrote axis slices along x only, every 1.0, as <base>.z4c.NNNNN.tab. For each run this writes OUT/<case>/
with the history linked and three slice files per time, z4cx (the x slice), z4cy and z4cz (the same values
with the coordinate and the tensor components relabelled: in spherical symmetry the radial component on
the y axis is gyy, a tangential one gzz), then applies decide.py at every slice time and at the end.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402

RUNS = {"above_n256": "/work/hdd/bfvt/hwang57/nrpic/scratch/orch/orch-20261205-010120-9a8be80",
        "below_n256": "/work/hdd/bfvt/hwang57/nrpic/scratch/orch/orch-20261205-011023-5ad6e63"}
# relabelling of the x-line columns: name on the y (z) line <- name on the x line
RELAB = {"z4cy": {"x2v": "x1v", "j": "i", "z4c_gyy": "z4c_gxx", "z4c_gzz": "z4c_gyy", "z4c_Ayy": "z4c_Axx",
                  "z4c_Azz": "z4c_Ayy"},
         "z4cz": {"x3v": "x1v", "k": "i", "z4c_gzz": "z4c_gxx", "z4c_gxx": "z4c_gyy", "z4c_Azz": "z4c_Axx",
                  "z4c_Axx": "z4c_Ayy"}}


def relabel(src, dst, m):
    lines = open(src).read().splitlines()
    names = lines[1].lstrip("#").split()
    new = [n for n in names]
    for i, n in enumerate(names):
        for to, frm in m.items():
            if n == frm:
                new[i] = to
    # a name that is relabelled away and not replaced keeps its old meaning only if not duplicated
    seen = {}
    for i, n in enumerate(new):
        seen.setdefault(n, []).append(i)
    for n, idx in seen.items():
        if len(idx) > 1:                 # keep the relabelled one, rename the other
            for i in idx:
                if names[i] == n:
                    new[i] = n + "_old"
    open(dst, "w").write(lines[0] + "\n# " + "  ".join(new) + "\n" + "\n".join(lines[2:]) + "\n")


def main():
    out = sys.argv[1]
    res = {}
    for case, run in RUNS.items():
        d = os.path.join(out, case)
        os.makedirs(os.path.join(d, "tab"), exist_ok=True)
        for f in glob.glob(os.path.join(run, "*.user.hst")):
            if ".z4c." not in f:
                dst = os.path.join(d, "f6.user.hst")
                if not os.path.exists(dst):
                    os.symlink(f, dst)
        times = []
        for f in sorted(glob.glob(os.path.join(run, "tab", "*.z4c.*.tab"))):
            num = re.search(r"\.(\d{5})\.tab$", f).group(1)
            x = os.path.join(d, "tab", "f6.z4cx.%s.tab" % num)
            if not os.path.exists(x):
                os.symlink(f, x)
            for ax, m in RELAB.items():
                relabel(f, os.path.join(d, "tab", "f6.%s.%s.tab" % (ax, num)), m)
            times.append(num)
        res[case] = decide.decide([d], tlim=60.0, box=92.0)
        print(case, json.dumps(res[case], default=float), flush=True)
    json.dump(res, open(os.path.join(out, "test_decide_f6.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
