"""A sign pair of the F6 form (f6_runs.py) against the synthesis from the pair responses
of the ensemble-mean reference with the draws of the pair's seed, wave vector by wave
vector: the kicks-off path of python/nrpic/sf_tt2_mean.py against a run of AthenaK.

    python3 f6_read.py <out> --runs DIR [--plus F6P --minus F6M] [--tag f6] [--dumps 2,4,8,12]

Seven wave vectors of |q|^2 <= 4.  Writes <tag>.json and fig_<tag>.png.  With --plus
UT32P --minus UT32M it reads a pair of ../tt_second_order/tt2_runs.py with the tensor
sources (three stochastic degrees of freedom per wave vector).
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402

QVEC = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, 0, -1], [1, 1, 1],
                 [2, 0, 0]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--runs", required=True)
    ap.add_argument("--plus", default="F6P")
    ap.add_argument("--minus", default="F6M")
    ap.add_argument("--tag", default="f6")
    ap.add_argument("--dumps", default=None, help="dump indices (default: all but the first)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rec = [r for r in json.load(open(os.path.join(a.runs, "runs.json")))
           if r["name"] == a.plus][0]
    path = os.path.join(a.runs, a.plus, a.plus + ".athinput")
    mr = tm.from_deck(path, rec["args"], qvec=QVEC, mult=2.0*np.ones(len(QVEC)))
    seed, nn = mr.model["seed"], mr.model["nroot"]
    dumps = [sorted(glob.glob(os.path.join(a.runs, n, "*.sf.*.dump")))
             for n in (a.plus, a.minus)]
    if a.dumps is not None:
        keep = [int(k) for k in a.dumps.split(",")]
        dumps = [[d[k] for k in keep] for d in dumps]
    proj = t2.Projector(nn, mr.model["nghost"], "stencil")
    idx = np.ravel_multi_index((QVEC % nn).T, (nn, nn, nn))
    draws = mr.draws(seed)
    rows = []
    for dp, dm in zip(*dumps):
        cyc = sf.read_dump(dp)["cycle"]
        if cyc == 0:
            continue
        pt = t2.pair_tt(dp, dm, proj)
        s = mr.run(cycles=[cyc])[0]
        assert abs(s["time"] - pt["time"]) < 1e-9
        xm = pt["g_even"][:, idx].T/mr.phase_q[:, None]
        xo = pt["g_odd"][:, idx].T
        row = dict(cycle=int(cyc), time=s["time"], a=s["a"])
        for v in ("code", "matter"):
            xs = mr.realise(s["Z"][v], draws)
            row["d_" + v] = float(np.sqrt((np.abs(xm - xs)**2).sum()/(np.abs(xs)**2).sum()))
            row["per_q_" + v] = (np.sqrt((np.abs(xm - xs)**2).sum(axis=1)
                                         / (np.abs(xs)**2).sum(axis=1))).tolist()
        xs = mr.realise(s["Z"]["code"], draws)
        row["rho"] = float((np.conj(xs)*xm).sum().real/np.sqrt((np.abs(xs)**2).sum()
                                                               * (np.abs(xm)**2).sum()))
        row["rms_even"] = float(np.sqrt((np.abs(xm)**2).mean()))
        row["rms_odd"] = float(np.sqrt((np.abs(xo)**2).mean()))
        row["mean_shell1"] = float(mr.shell_power(s["Z"]["code"])[2][0])
        row["pair_shell1"] = float(mr.shell_estimate(xm)[0])
        rows.append(row)
        print(f"cycle {cyc} t = {s['time']:.3f}: d = {row['d_code']:.3e} (matter term alone "
              f"{row['d_matter']:.3e}), rho = {row['rho']:.8f}, rms even {row['rms_even']:.3e}"
              f", odd {row['rms_odd']:.3e}; shell 1: pair {row['pair_shell1']:.3e}, mean "
              f"{row['mean_shell1']:.3e}", flush=True)
    res = dict(deck=path, args=rec["args"], seed=seed, pairs=int(mr.i1.size),
               aliased=mr.aliased, kicks=mr.kicks, dofs=mr.dofs, qvec=QVEC.tolist(),
               rows=rows)
    with open(os.path.join(a.out, a.tag + ".json"), "w") as fp:
        json.dump(res, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(8.0, 3.2))
    t = [r["time"] for r in rows]
    ax[0].semilogy(t, [r["d_code"] for r in rows], "o-", ms=4, label="synthesis, all terms")
    ax[0].semilogy(t, [r["d_matter"] for r in rows], "s--", ms=4, label="matter term alone")
    ax[0].axhline(1e-2, color="k", lw=0.5, ls=":")
    ax[0].set_xlabel("$t$")
    ax[0].set_ylabel("$d$(even TT of the pair, synthesis), 7 wave vectors")
    ax[0].legend(fontsize=7)
    ax[1].semilogy(t, [r["rms_even"] for r in rows], "o-", ms=4, label="even TT (second order)")
    ax[1].semilogy(t, [r["rms_odd"] for r in rows], "s-", ms=4, label="odd TT (first-order leak)")
    ax[1].set_xlabel("$t$")
    ax[1].set_ylabel("rms TT coefficient")
    ax[1].legend(fontsize=7)
    ax[0].set_title(f"{a.plus}/{a.minus}: degrees of freedom {''.join(mr.dofs)}, kicks "
                    f"{'on' if mr.kicks else 'off'}", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, f"fig_{a.tag}.png"), dpi=150)


if __name__ == "__main__":
    main()
