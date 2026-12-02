#!/usr/bin/env python3
"""Reader of mf_selfconv.sh: self-convergence in the step of the one-field path (SP1) and of the
two-field path with the spectator off (SPoff), and the order of their difference, for Track E's
request 2 (mf_check CHECK.md 2b, row M1'').
For each path P and dump time t: e1 = rms(f_0.25 - f_0.125), e2 = rms(f_0.125 - f_0.0625),
Q = e1/e2 (16 for fourth order, 4 for second). Cross difference D(c) = rms(f_SPoff(c) - f_SP1(c))
and R = D(0.125)/D(0.0625). Fields: phi, Pi, K, chi, gxx, Axx..Azz (A as the rms over the six).
usage: mf_selfconv.py <run_dir> <out_dir>
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../python"))
from nrpic.scalar_field import read_dump   # noqa: E402
from nrpic import figstyle                   # noqa: E402
import matplotlib                            # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt              # noqa: E402

RUN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TAGS = ["25", "125", "0625"]
AV = ["Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]
FIELDS = ["phi", "Pi", "K", "chi", "gxx", "A"]


def dumps(name):
    d = os.path.join(RUN, name)
    fs = sorted(f for f in os.listdir(d) if f.endswith(".dump"))
    out = {}
    for f in fs:
        r = read_dump(os.path.join(d, f))
        out[round(r["time"], 9)] = r["fields"]
    return out


def get(fl, name):
    if name == "A":
        return np.stack([fl[v] for v in AV])
    return fl[name]


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


runs = {(p, t): dumps(f"{p}_{t}") for p in ("SP1", "SPoff") for t in TAGS}
times = sorted(set.intersection(*[set(v) for v in runs.values()]))
times = [t for t in times if t > 0]
res = {"times": times, "self": {}, "cross": {}}
for p in ("SP1", "SPoff"):
    res["self"][p] = {}
    for f in FIELDS:
        rows = []
        for t in times:
            a, b, c = (get(runs[(p, tag)][t], f) for tag in TAGS)
            e1, e2 = rms(a - b), rms(b - c)
            rows.append({"t": t, "e1": e1, "e2": e2, "Q": e1 / e2 if e2 > 0 else None,
                         "scale": rms(c - c.mean())})
        res["self"][p][f] = rows
for f in FIELDS:
    rows = []
    for t in times:
        D = [rms(get(runs[("SPoff", tag)][t], f) - get(runs[("SP1", tag)][t], f)) for tag in TAGS]
        rows.append({"t": t, "D25": D[0], "D125": D[1], "D0625": D[2],
                     "R1": D[0] / D[1] if D[1] > 0 else None, "R2": D[1] / D[2] if D[2] > 0 else None})
    res["cross"][f] = rows
json.dump(res, open(os.path.join(OUT, "mf_selfconv.json"), "w"), indent=1)
for p in ("SP1", "SPoff"):
    for f in FIELDS:
        print(p, f, " ".join(f"t={r['t']:.3f}:Q={r['Q']:.2f}" for r in res["self"][p][f]))
for f in FIELDS:
    print("cross", f, " ".join(f"t={r['t']:.3f}:D={r['D0625']:.2e},R1={r['R1']:.2f},R2={r['R2']:.2f}"
                              for r in res["cross"][f]))

figstyle.use_style()
fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6))
for p, ls in (("SP1", "-"), ("SPoff", "--")):
    for f, col in zip(("phi", "K", "A", "Pi"), ("C0", "C1", "C2", "C3")):
        rr = res["self"][p][f]
        ax[0].plot([r["t"] for r in rr], [r["Q"] for r in rr], ls, color=col, marker="o", ms=3,
                   label=f"{p} {f}")
for y in (4, 16):
    ax[0].axhline(y, color="0.6", lw=0.8, ls=":")
ax[0].set_yscale("log"); ax[0].set_xlabel("t"); ax[0].set_ylabel("self-convergence Q = e1/e2")
ax[0].legend(fontsize=6, ncol=2)
for f, col in zip(("phi", "K", "A", "Pi"), ("C0", "C1", "C2", "C3")):
    rr = res["cross"][f]
    ax[1].plot([r["t"] for r in rr], [r["R1"] for r in rr], "-", color=col, marker="o", ms=3,
               label=f"{f} D(.25)/D(.125)")
    ax[1].plot([r["t"] for r in rr], [r["R2"] for r in rr], "--", color=col, marker="s", ms=3,
               label=f"{f} D(.125)/D(.0625)")
for y in (4, 16):
    ax[1].axhline(y, color="0.6", lw=0.8, ls=":")
ax[1].set_yscale("log"); ax[1].set_xlabel("t"); ax[1].set_ylabel("ratio of path differences")
ax[1].legend(fontsize=6, ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_mf_selfconv.png"), dpi=150)
print("figure", os.path.join(OUT, "fig_mf_selfconv.png"))
