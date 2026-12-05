#!/usr/bin/env python3
"""Byte regression of the file path of nrpic_cosmo without <mhd> (source item C1, clause 5).

    byte_file_cases.py --base EXE --new EXE --out DIR

The release suite (tracks/core/analysis/release/regress_v04.py) has one case that reads an
NRCOSMO1 file, `east`, and its input lives on another machine. This script makes that
input here with the generator of the repository (cosmo/ic/make_east.py, 16^3) and runs
two cases with both executables:

    east      problems/cosmo/east.athinput as in the release suite (uniform mesh; the
              file's values are taken without interpolation)
    east_smr  the same deck with one static level over an octant (the cubic
              interpolation of the file onto refined blocks; particles deposit on both
              levels)

Files are compared with the release suite's own function (identical, or the classes a/b
of that suite, or "other"). Exit 0 if every file of both cases is identical.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "release"))
import regress_v04 as rg  # noqa: E402

SMR = """
<mesh_refinement>
refinement       = static
max_nmb_per_rank = 64

<refined_region1>
level = 1
x1min = 0.1
x1max = 1.9
x2min = 0.1
x2max = 1.9
x3min = 0.1
x3max = 1.9
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    ic = os.path.join(out, "ic_east16")
    os.makedirs(ic, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(rg.REPO, "cosmo", "ic", "make_east.py"),
                    "--delta", "0.01", "--n", "16", "--ppc", "1", "--nfilter", "2",
                    "--out", ic], check=True, stdout=subprocess.DEVNULL,
                   cwd=os.path.join(rg.REPO, "cosmo", "ic"))
    deck = os.path.join(rg.REPO, "problems", "cosmo", "east.athinput")
    deck_smr = os.path.join(out, "east_smr.athinput")
    with open(deck) as f, open(deck_smr, "w") as g:
        g.write(f.read() + SMR)
    args = ["mesh/nx1=16", "mesh/nx2=16", "mesh/nx3=16", "meshblock/nx1=8",
            "meshblock/nx2=8", "meshblock/nx3=8", "time/nlim=20",
            "particles/snap_dt=0.2", "particles/traj_ntrack=46"]
    links = [ic + "/particles.nrp", ic + "/fields.bin"]
    cases = {"east": (deck, links, args), "east_smr": (deck_smr, links, args)}
    summary, bad = {}, 0
    for name, spec in cases.items():
        da, db = os.path.join(out, name, "base"), os.path.join(out, name, "new")
        ra, ta = rg.run(a.base, da, spec)
        rb, tb = rg.run(a.new, db, spec)
        res = rg.compare(name, da, db)
        res["status"] = [ra, rb]
        res["seconds"] = [ta, tb]
        summary[name] = res
        nid = len(res["identical"])
        print("%-9s status %d %d  identical %d/%d  a %d  b %d  a+b %d  other %d  (%.0f s, %.0f s)"
              % (name, ra, rb, nid, res["compared"], len(res["a"]), len(res["b"]),
                 len(res["a+b"]), len(res["other"]), ta, tb))
        for f in res["other"]:
            print("    other:", f, res["details"].get(f))
        if ra != 0 or rb != 0 or nid != res["compared"] or res["compared"] == 0:
            bad = 1
    with open(os.path.join(out, "byte_file_cases.json"), "w") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
    tot = sum(len(r["identical"]) for r in summary.values())
    cmp_ = sum(r["compared"] for r in summary.values())
    print("file cases: %d/%d identical" % (tot, cmp_))
    return bad


if __name__ == "__main__":
    sys.exit(main())
