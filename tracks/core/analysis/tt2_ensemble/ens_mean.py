"""The ensemble-mean reference (python/nrpic/sf_tt2_mean.py) for the deck of a member of
tt2_runs.py or ens_runs.py: pair responses at the dump cycles, shell tables with the
exact variance.

    python3 ens_mean.py <out> --member DIR --name SR32P [--cycles 10,20,40,60]
                        [--n2max 16] [--which hemisphere|orbit] [--no-variance] [--tag T]
                        [override ...]

DIR holds <name>/<name>.athinput and runs.json (the arguments of the member).  The seed
plays no part.  Further "block/key=value" overrides are applied last.  Writes <tag>.npz
(pair tables and Z of every variant per cycle) and <tag>.json (per cycle and shell: mean
Delta_tt of every variant, Gaussian and exact standard deviation of one realisation for
the code's gauge, leak factor, timings).
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402


def member_deck(member, name):
    rec = [r for r in json.load(open(os.path.join(member, "runs.json"))) if r["name"] == name]
    return os.path.join(member, name, name + ".athinput"), rec[0]["args"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("overrides", nargs="*")
    ap.add_argument("--member", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--cycles", default="10,20,40,60")
    ap.add_argument("--n2max", type=int, default=16)
    ap.add_argument("--which", default="hemisphere")
    ap.add_argument("--no-variance", action="store_true")
    ap.add_argument("--no-rest", action="store_true")
    ap.add_argument("--tag", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tag = a.tag or a.name.lower()
    path, args = member_deck(a.member, a.name)
    t0 = time.time()
    mr = tm.from_deck(path, list(args) + a.overrides, n2max=a.n2max, which=a.which,
                      rest=not a.no_rest)
    cycles = [int(c) for c in a.cycles.split(",")]
    snaps = mr.run(cycles=cycles)
    t_run = time.time() - t0
    res = dict(deck=path, args=list(args) + a.overrides, pairs=int(mr.i1.size),
               aliased=mr.aliased, nq=int(mr.qvec.shape[0]), modes=int(mr.m),
               dofs=mr.dofs, kicks=mr.kicks, dt=mr.dt, wall_run_s=round(t_run, 1),
               s_per_step=round(t_run/max(cycles), 3), cycles=[])
    arrs = dict(qvec=mr.qvec, mult=mr.mult, i1=mr.i1, i2=mr.i2, iq=mr.iq, sig=mr.sig,
                cp=mr.cp, wp=mr.wp, n=mr.n, phase_q=mr.phase_q, lam=mr.lam)
    sh, leak = mr.leak_factor()
    for s in snaps:
        row = dict(cycle=s["cycle"], time=s["time"], a=s["a"], H=s["H"], eps1=s["eps1"],
                   shells=sh.tolist(), leak_factor=leak.tolist(), mean={}, sd_gauss={})
        for v in tm.VARIANTS:
            _, cnt, mean, sd = mr.shell_power(s["Z"][v])
            row["mean"][v], row["sd_gauss"][v] = mean.tolist(), sd.tolist()
            arrs[f"Z_{v}_{s['cycle']}"] = s["Z"][v]
        row["count"] = cnt.tolist()
        for c in ("half", "coherent"):
            row["mean"]["control_" + c] = mr.shell_power(s["Z"]["code"], control=c)[2].tolist()
        if not a.no_variance:
            t1 = time.time()
            for v in ("code", "flat", "dec"):
                _, vg, vc = mr.shell_variance(s["Z"][v])
                row.setdefault("var_gauss", {})[v] = vg.tolist()
                row.setdefault("var_conn", {})[v] = vc.tolist()
            row["wall_variance_s"] = round(time.time() - t1, 1)
        res["cycles"].append(row)
        print(f"cycle {s['cycle']} t = {s['time']:.3f} eps1 = {s['eps1']:.3e}")
        for i, n2 in enumerate(sh):
            line = f"  n2 {n2:3d} count {int(cnt[i]):3d} code {row['mean']['code'][i]:.4e}"
            if "var_gauss" in row:
                sd_e = np.sqrt(row["var_gauss"]["code"][i] + row["var_conn"]["code"][i])
                line += (f" sd/mean {sd_e/row['mean']['code'][i]:.3f} (Gaussian "
                         f"{row['sd_gauss']['code'][i]/row['mean']['code'][i]:.3f})")
            line += (f" matter {row['mean']['matter'][i]:.4e} dec {row['mean']['dec'][i]:.4e}"
                     f" poisson {row['mean']['poisson'][i]:.4e} flat "
                     f"{row['mean']['flat'][i]:.4e}")
            print(line)
    np.savez(os.path.join(a.out, tag + ".npz"), **arrs)
    with open(os.path.join(a.out, tag + ".json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print("pairs", res["pairs"], "s/step", res["s_per_step"], "wall", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
