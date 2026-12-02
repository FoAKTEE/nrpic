"""Test R5: the ensemble-mean reference on the F6 deck problems/scalar/f6_scalar.athinput
for two windows (|n| = 6 and 12, the same width in k), shells |q|^2 <= 4.

    python3 r5_ref.py <out> --window 12 [--times 1,2,3,4] [--which hemisphere --n2max 1]
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import sf_tt2_mean as tm       # noqa: E402

PROB = os.path.join(ROOT, "problems", "scalar")
WINDOWS = {12: (30.674426604524562, 2.5132741228718345),
           6: (15.337213302262281, 1.2566370614359172)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--window", type=int, required=True)
    ap.add_argument("--times", default="1,2,3,4")
    ap.add_argument("--n2max", type=int, default=4)
    ap.add_argument("--which", default="orbit", help="orbit (one wave vector per lattice "
                    "orbit: the runs of entry 5) or hemisphere (the shell mean)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sigma, sharp = WINDOWS[a.window]
    ov = ["scalar_field/noise_mode_file=" + os.path.join(PROB, "f6_scalar_modes.txt"),
          f"scalar_field/noise_sigma={sigma!r}", f"scalar_field/noise_sharpness={sharp!r}"]
    t0 = time.time()
    mr = tm.from_deck(os.path.join(PROB, "f6_scalar.athinput"), ov, n2max=a.n2max,
                      which=a.which)
    snaps = mr.run(times=[float(t) for t in a.times.split(",")])
    res = dict(window=a.window, which=a.which, qvec=mr.qvec.tolist(), args=ov,
               pairs=int(mr.i1.size), aliased=mr.aliased,
               modes=int(mr.m), kicks=mr.kicks, wall_s=round(time.time() - t0, 1), rows=[])
    for s in snaps:
        row = dict(time=s["time"], cycle=s["cycle"], eps1=s["eps1"], a=s["a"],
                   shells=mr.shells().tolist(), mean={}, sd_gauss={})
        for v in tm.VARIANTS:
            _, cnt, mean, sd = mr.shell_power(s["Z"][v])
            row["mean"][v], row["sd_gauss"][v] = mean.tolist(), sd.tolist()
        m = mr.moments(s["Z"]["code"])
        row["per_q_code"] = (2.0*(m[:, 0, 0] + m[:, 1, 1]).real).tolist()
        res["rows"].append(row)
        print(f"t = {s['time']:.3f}: shell 1 code {row['mean']['code'][0]:.4e} dec "
              f"{row['mean']['dec'][0]:.4e} flat {row['mean']['flat'][0]:.4e} matter "
              f"{row['mean']['matter'][0]:.4e}; shells {row['shells']} code "
              f"{['%.3e' % x for x in row['mean']['code']]}", flush=True)
    with open(os.path.join(a.out, f"r5_w{a.window}_{a.which}.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print("pairs", res["pairs"], "aliased", res["aliased"], "wall", res["wall_s"])


if __name__ == "__main__":
    main()
