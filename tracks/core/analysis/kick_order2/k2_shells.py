"""Where in wave number the derivation misses the run (item (3) of the second round, entry
14 of tracks/core/JOURNAL-kick-order2.md): per shell of the wave vector of M_a, the power
of (prediction - run) over the power of the run, from the files fields_<tag>.npz that
k2_tensor.py --save-fields writes.

    python3 k2_shells.py <out> NAME=path/to/fields_tag.npz [...] [--times 2.0,2.5,3.0]

The shell of an integer wave vector n of an N^3 mesh is round(|n|); it is shown against
k h = 2 pi |n|/N, so that meshes of different N can be laid over one another (truncation
of the differences depends on k h; a product at the Nyquist plane has a component |n_i| =
N/2).  Also: the fraction of the difference's power in the wave vectors with a component
at or above N/2 - 1 (next to the Nyquist plane).  Reported, not judged (the judgement is
P10 and P11 of entry 14, on the rms numbers of k2_tensor.py).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))

from nrpic import figstyle as fs          # noqa: E402


def shells(v):
    n = v.shape[-1]
    m = np.fft.fftfreq(n, d=1.0/n)
    mx, my, mz = np.meshgrid(m, m, m, indexing="ij")
    mag = np.sqrt(mx**2 + my**2 + mz**2)
    near_nyq = (np.maximum(np.maximum(abs(mx), abs(my)), abs(mz)) >= n//2 - 1)
    return mag, near_nyq


def power(v):
    f = np.stack([np.fft.fftn(v[a]) for a in range(3)])
    return (np.abs(f)**2).sum(axis=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--times", default="2.0,2.5,3.0")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    want = [float(x) for x in a.times.split(",")]
    res = {}
    fs.use_style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, len(want), figsize=(fs.FULL_WIDTH*0.5*len(want), 3.4),
                            squeeze=False)
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"], "k", "grey"]
    for ci, spec in enumerate(a.files):
        name, path = spec.split("=", 1)
        z = np.load(path)
        times = z["times"]
        res[name] = []
        for wi, tw in enumerate(want):
            j = int(np.argmin(abs(times - tw)))
            run, pred = z["run"][j], z["pred"][j]
            n = run.shape[-1]
            mag, nyq = shells(run)
            pr, pd = power(run), power(pred - run)
            sh = np.rint(mag).astype(int)
            ks, rel = [], []
            for s in range(1, sh.max() + 1):
                sel = sh == s
                if pr[sel].sum() <= 0:
                    continue
                ks.append(2.0*np.pi*s/n)
                rel.append(float(np.sqrt(pd[sel].sum()/pr[sel].sum())))
            frac_nyq = float(pd[nyq].sum()/pd.sum())
            frac_run_nyq = float(pr[nyq].sum()/pr.sum())
            tot = float(np.sqrt(pd.sum()/pr.sum()))
            res[name].append(dict(time=float(times[j]), n=int(n), rel_total=tot,
                                  diff_power_fraction_near_nyquist=frac_nyq,
                                  run_power_fraction_near_nyquist=frac_run_nyq,
                                  kh=ks, rel_shell=rel))
            ax = axs[0, wi]
            ax.semilogy(ks, rel, "o-", ms=3, color=cols[ci % len(cols)],
                        label="%s (N = %d), t = %.2f" % (name, n, times[j]))
            ax.set_xlabel(r"$k h$ of the shell")
            ax.set_ylabel("rms(derivation - run)/rms(run) per shell")
            ax.axvline(np.pi, **fs.THIN)
            ax.legend(fontsize=6)
            print("%-6s N=%d t=%.3f  rel total %.3e  power of the difference near the Nyquist"
                  " plane %.3f (of the run %.3f)" % (name, n, times[j], tot, frac_nyq,
                                                    frac_run_nyq))
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_k2_shells"))
    plt.close(fig)
    with open(os.path.join(a.out, "k2_shells.json"), "w") as fp:
        json.dump(res, fp, indent=1)


if __name__ == "__main__":
    main()
