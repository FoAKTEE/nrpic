#!/usr/bin/env python3
"""One example deck of each merged branch, run with the branch's published executable and
with the union's, every output file except the log compared byte for byte.

    branch_decks.py --new ATHENA --out DIR [--cases a,b,c,d]

Cases (decks and executables under /data/haiyangw/nrpic/scratch/core/exe/<dir>/):
  a  core_tracks-acf    examples/deposit_cap_spread.athinput
  b  core_defects       examples/f8l32_s0.1.athinput (flat table, kicks on, to t = 1)
  c  core_kick-order2b  examples/usr_stochastic_consistent.athinput to t = 1.26
  d  core_kick-family   examples/usr_stochastic_consistent_time.athinput to t = 1.26
Writes DIR/summary.json and DIR/fig_branch_decks.png.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import subprocess
import sys
import time

EXE = "/data/haiyangw/nrpic/scratch/core/exe"
CASES = {
    "a": ("core_tracks-acf", "deposit_cap_spread.athinput",
          ["particles/particle_file=" + EXE + "/core_tracks-acf/examples/blob.nrp"]),
    "b": ("core_defects", "f8l32_s0.1.athinput",
          ["time/tlim=1.0", "scalar_field/noise_mode_file=modes_flat_s0.1_n64.txt",
           "scalar_field/table_file=flat_table.txt"]),
    "c": ("core_kick-order2b", "usr_stochastic_consistent.athinput", ["time/tlim=1.26"]),
    "d": ("core_kick-family", "usr_stochastic_consistent_time.athinput", ["time/tlim=1.26"]),
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def run(exe, exdir, deck, args, outdir):
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    with open(os.path.join(outdir, "log.txt"), "w") as log:
        rc = subprocess.call([exe, "-i", deck, "-d", outdir] + args, cwd=exdir, stdout=log,
                             stderr=subprocess.STDOUT)
    return rc, time.time() - t0


def files(top):
    out = {}
    for root, _, names in os.walk(top):
        for n in names:
            if n == "log.txt":
                continue
            p = os.path.join(root, n)
            out[os.path.relpath(p, top)] = p
    return out


def one(case, new, out):
    d, deck, args = CASES[case]
    exdir = os.path.join(EXE, d, "examples")
    ref = os.path.join(EXE, d, "athena_cpu")
    res = {"branch_exe": ref, "branch_exe_sha256": sha(ref), "deck": deck, "args": args}
    for tag, exe in (("ref", ref), ("new", new)):
        rc, wall = run(exe, exdir, deck, args, os.path.join(out, case, tag))
        res[tag + "_status"] = rc
        res[tag + "_wall_s"] = round(wall, 1)
    fa, fb = files(os.path.join(out, case, "ref")), files(os.path.join(out, case, "new"))
    same, diff = [], []
    for n in sorted(set(fa) | set(fb)):
        if n in fa and n in fb and sha(fa[n]) == sha(fb[n]):
            same.append(n)
        else:
            diff.append(n)
    res["identical"], res["different"] = same, diff
    return case, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cases", default="a,b,c,d")
    ap.add_argument("--cores", type=int, default=4)
    a = ap.parse_args()
    new = os.path.abspath(a.new)
    summary = {"new_exe": new, "new_exe_sha256": sha(new), "cases": {}}
    with cf.ThreadPoolExecutor(max_workers=a.cores) as ex:
        for case, res in ex.map(lambda c: one(c, new, a.out), a.cases.split(",")):
            summary["cases"][case] = res
    ok = all(not r["different"] and r["identical"] and r["ref_status"] == 0
             and r["new_status"] == 0 for r in summary["cases"].values())
    summary["verdict"] = "PASS" if ok else "FAIL"
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                    "..", "..", "python"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        from nrpic import figstyle
        figstyle.use_style()
    except Exception:
        pass
    fig, ax = plt.subplots(figsize=(5.0, 2.8))
    names = sorted(summary["cases"])
    ni = [len(summary["cases"][c]["identical"]) for c in names]
    nd = [len(summary["cases"][c]["different"]) for c in names]
    ax.bar(names, ni, color="C0", label="identical")
    ax.bar(names, nd, bottom=ni, color="C3", label="different")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels([CASES[c][0].replace("core_", "") for c in names], fontsize=7)
    ax.set_ylabel("output files")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_branch_decks.png"), dpi=160)
    for c in names:
        r = summary["cases"][c]
        print(c, CASES[c][0], "identical", len(r["identical"]), "different", r["different"],
              "status", r["ref_status"], r["new_status"], "wall", r["ref_wall_s"],
              r["new_wall_s"])
    print("VERDICT", summary["verdict"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
