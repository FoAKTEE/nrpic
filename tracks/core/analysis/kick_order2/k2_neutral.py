"""Option absent, final build: the outputs of problems/scalar/usr_stochastic_tensor.athinput
(both sectors, no noise_kick_consistent) with the release executable against those of the
build of branch core/kick-order2 (member `without` of k2_example.py), byte by byte.

    python3 k2_neutral.py <directory of k2_example.py> <out directory>
"""
import filecmp
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
REL = "/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v11/athena_cpu"
OVER = ["time/tlim=1.26", "scalar_field/dump_dt=0.1"]


def main():
    ex, out = sys.argv[1:3]
    rundir = os.path.join(out, "release")
    os.makedirs(rundir, exist_ok=True)
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        rc = subprocess.run([REL, "-i", "usr_stochastic_tensor.athinput"] + OVER + ["-d", rundir],
                            cwd=os.path.join(REPO, "problems", "scalar"), stdout=log,
                            stderr=subprocess.STDOUT,
                            env=dict(os.environ, OMP_NUM_THREADS="1")).returncode
    new = os.path.join(ex, "without")
    names = sorted(set(os.listdir(rundir)) | set(os.listdir(new)))
    rows = []
    for n in names:
        if n == "athena.log":
            continue
        a, b = os.path.join(rundir, n), os.path.join(new, n)
        if not (os.path.isfile(a) and os.path.isfile(b)):
            rows.append(dict(file=n, state="missing in " + ("release" if not os.path.isfile(a)
                                                            else "new")))
            continue
        rows.append(dict(file=n, state="identical" if filecmp.cmp(a, b, shallow=False)
                         else "DIFFERENT", bytes=os.path.getsize(a)))
    nid = sum(r["state"] == "identical" for r in rows)
    with open(os.path.join(out, "k2_neutral.json"), "w") as fp:
        json.dump(dict(exit_release=rc, rows=rows, identical=nid, files=len(rows)), fp, indent=1)
    for r in rows:
        if r["state"] != "identical":
            print(r)
    print("release exit", rc, "files", len(rows), "identical", nid,
          "NEUTRAL" if (rc == 0 and nid == len(rows) and rows) else "NOT NEUTRAL")
    if not (rc == 0 and nid == len(rows) and rows):
        sys.exit(1)


if __name__ == "__main__":
    main()
