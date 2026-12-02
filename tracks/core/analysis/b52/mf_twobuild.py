#!/usr/bin/env python3
"""Two builds of the same multi-field source, byte for byte (batch 52, prediction M12).

Runs the card cases k1_ds32 and k2_dq32t of tracks/core/analysis/multi_field/card.list
(32^3, t = 4.5; two spectators in de Sitter space, two rolling fields with the tensor
sector) with the branch's published processor build and with the trial-merge build, four
runs side by side on one core each, and compares every output file with cmp.

  mf_twobuild.py OUTDIR --a EXE_A --b EXE_B
"""
import argparse
import filecmp
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs  # noqa: E402

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_multi-field/examples"
CASES = {
    "k1_ds32": [os.path.join(EX, "mf_desitter.athinput"),
                "scalar_field/noise_mode_file=" + os.path.join(EX, "mf_desitter_modes.txt"),
                "time/tlim=4.5"],
    "k2_dq32t": [os.path.join(EX, "mf_double_quadratic.athinput"),
                 "scalar_field/noise_mode_file="
                 + os.path.join(EX, "mf_double_quadratic_modes.txt"),
                 "scalar_field/noise_tensor=true",
                 "scalar_field/noise_tensor_mode_file="
                 + os.path.join(EX, "mf_double_quadratic_tensor_modes.txt"),
                 "time/tlim=4.5"],
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    a = p.parse_args()
    procs = []
    for case, args in CASES.items():
        for tag, exe in (("a", a.a), ("b", a.b)):
            d = os.path.join(a.out, case, tag)
            os.makedirs(d, exist_ok=True)
            fp = open(os.path.join(d, "stdout.txt"), "w")
            procs.append((case, tag, fp, subprocess.Popen(
                [exe, "-i", args[0], "-d", d] + args[1:], stdout=fp, stderr=subprocess.STDOUT,
                env=dict(os.environ, OMP_NUM_THREADS="1"))))
    rc = {}
    for case, tag, fp, pr in procs:
        rc[f"{case}/{tag}"] = pr.wait()
        fp.close()
    res = {"exe_a": a.a, "exe_b": a.b, "rc": rc, "cases": {}}
    for case in CASES:
        da, db = os.path.join(a.out, case, "a"), os.path.join(a.out, case, "b")
        files = sorted(f for f in os.listdir(da) if f != "stdout.txt")
        same = [f for f in files if os.path.exists(os.path.join(db, f))
                and filecmp.cmp(os.path.join(da, f), os.path.join(db, f), shallow=False)]
        res["cases"][case] = {"files": len(files), "identical": len(same),
                              "differ": [f for f in files if f not in same]}
    res["held"] = all(v["files"] > 0 and v["identical"] == v["files"]
                      for v in res["cases"].values()) and all(v == 0 for v in rc.values())
    with open(os.path.join(a.out, "summary.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))
    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(4.6, 2.0))
    names = list(res["cases"])
    same = [res["cases"][c]["identical"] for c in names]
    diff = [res["cases"][c]["files"] - res["cases"][c]["identical"] for c in names]
    ax.barh(names, same, color=fs.PAL["blue"], label="identical")
    ax.barh(names, diff, left=same, color=fs.PAL["red"], label="differ")
    ax.set_xlabel("output files, two builds of one source")
    ax.legend(fontsize=6, loc="lower right")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_twobuild"))


if __name__ == "__main__":
    main()
