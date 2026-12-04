"""A sign pair of the F6 form of the scalar sector (problems/scalar/f6_scalar.athinput:
every mode in its vacuum state on the slice, kicks off), release executable core-v0.12.

    python3 f6_runs.py <out> [--cores 2] [--scale S] [override ...]

Members F6P, F6M (noise_mode_scale = +1, -1) in <out>/<name>/; runs.json has the
arguments.
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
EXE = "/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena"
DECK = os.path.join(ROOT, "problems", "scalar", "f6_scalar.athinput")
MODES = os.path.join(ROOT, "problems", "scalar", "f6_scalar_modes.txt")


def run(name, out, extra, amp=1.0):
    rundir = os.path.join(out, name)
    os.makedirs(rundir, exist_ok=True)
    dpath = os.path.join(rundir, name + ".athinput")
    with open(dpath, "w") as fp:
        fp.write(open(DECK).read())
    scale = amp if name.endswith("P") else -amp
    args = ["scalar_field/noise_mode_file=" + MODES,
            f"scalar_field/noise_mode_scale={scale}"] + list(extra)
    t0 = time.time()
    with open(os.path.join(rundir, "athena.log"), "w") as log:
        proc = subprocess.run([EXE, "-i", dpath] + args + ["-d", rundir], cwd=rundir,
                              stdout=log, stderr=subprocess.STDOUT,
                              env=dict(os.environ, OMP_NUM_THREADS="1"))
    return dict(name=name, exit=proc.returncode, wall_s=round(time.time() - t0, 1),
                deck=DECK, args=args, scale=scale)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("overrides", nargs="*")
    ap.add_argument("--cores", type=int, default=2)
    ap.add_argument("--scale", type=float, default=1.0,
                    help="noise_mode_scale = +scale, -scale of the two members")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
        res = list(ex.map(lambda n: run(n, a.out, a.overrides, a.scale), ["F6P", "F6M"]))
    with open(os.path.join(a.out, "runs.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for r in res:
        print(r["name"], "exit", r["exit"], "wall", r["wall_s"], "s")
    if any(r["exit"] != 0 for r in res):
        sys.exit(1)


if __name__ == "__main__":
    main()
