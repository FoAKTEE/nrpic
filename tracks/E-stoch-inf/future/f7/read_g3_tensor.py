#!/usr/bin/env python3
"""Reading R2b of journal entry 4 (package future/f7): the induced TT field of the scalar-only G3 boxes, mirrored.

    read_g3_tensor.py OUT --read <G3 reading run dir> [--read ...] [--pairs 0-7] [--procs 2]

For each mirrored pair (p, m) of gate G3: h_ij = TT[gt_ij - delta_ij] of the member's final dump (stencil projector,
nghost 4), zeta of the delta-N map and x = -R^NR from the saved maps of g3/read_pilot.py --save-fields. The mixed
estimator S_zzh and the tensor estimator S_hhh of bispec.py per configuration; the pair mean keeps the part even in
the first-order fields, the half difference the odd part. The amplitude c of the pattern h = c TT[d zeta d zeta] per
pair uses the exact template of bispec.TensorEstimators.zzh_template with the power of -R^NR of pair 0 and weights from
the scatter of the even part over the pairs. Decision 0069: second order, read with the first-order kick.
Writes OUT/g3_tensor.json and OUT/fig_f7_g3_tensor.{png,pdf}.
"""
import argparse
import glob
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "python", "nrpic"))
import bispec as bs  # noqa: E402
import read_tensor as RT  # noqa: E402

EDGES = RT.EDGES
N = 128
USR128S = dict(c=1.107e-15, se=3.1e-17)     # run E-20261202-131108-3ef2d53, stencil (journal entry 4)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def members(dirs):
    mem = {}
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, "*.json"))):
            name = os.path.basename(f)[:-5]
            if not (name[0] in "pmb" and name[1:].isdigit()):
                continue
            if not os.path.exists(os.path.join(d, name + "_zeta.npy")):
                continue
            run = json.load(open(f))["run"]
            dumps = sorted(glob.glob(os.path.join(run, "*.sf.*.dump")))
            lab = "p" + name[1:] if name[0] == "b" else name
            mem[lab] = dict(base=os.path.join(d, name), dump=dumps[-1])
    return mem


_TE = None


def init():
    global _TE
    _TE = bs.TensorEstimators(N, EDGES)


def one_member(args):
    lab, m = args
    te = _TE
    h6 = RT.read_h(m["dump"])
    Hh = bs.tensor_from_fields(h6, te.g, projector="stencil", ng=4)
    del h6
    Hf = te.filt_tensor(Hh)
    out = dict(label=lab, hhh=[v for v in te.hhh(Hf).values()])
    for tag, sign in (("zeta", 1.0), ("R", -1.0)):
        z = sign * np.load(m["base"] + f"_{tag}.npy").astype(np.float64)
        Zh = bs.rfft(z)
        Zh[0, 0, 0] = 0.0
        Gf = te.filt_grad(Zh)
        r = te.zzh(Gf, Hf)
        out[f"zzh_{tag}"] = [r[c] for c in te.cfg_zzh]
        if lab == "p000" and tag == "R":
            s, n = te.g.shell_power(Zh)
            with np.errstate(invalid="ignore", divide="ignore"):
                out["P_table"] = np.where(n > 0, s / n, 0.0).tolist()
    Hr = bs.half_to_real(Hh, N)
    out["rms_h"] = math.sqrt(sum((2.0 if c[0] != c[1] else 1.0) * float(np.mean(Hr[c] ** 2)) for c in bs.COMP))
    return out


def amplitude(S, T, var):
    w = T / var
    return (S * w).sum(-1) / np.sum(T * w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--read", action="append", required=True)
    ap.add_argument("--pairs", default="0-7")
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    lo, hi = (int(x) for x in a.pairs.split("-"))
    mem = members(a.read)
    labs = []
    for i in range(lo, hi + 1):
        if f"p{i:03d}" in mem and f"m{i:03d}" in mem:
            labs += [f"p{i:03d}", f"m{i:03d}"]
    log(f"{len(labs) // 2} pairs; dumps e.g. {mem[labs[0]]['dump']}")
    with Pool(a.procs, initializer=init) as pool:
        rows = {r["label"]: r for r in pool.imap(one_member, [(lb, mem[lb]) for lb in labs])}
    te = bs.TensorEstimators(N, EDGES)
    P = te.g.power_from_table(np.array(rows["p000"]["P_table"]))
    tmpl = te.zzh_template(P)
    tmax = max(abs(v) for v in tmpl.values())
    keep = np.array([abs(tmpl[c]) > 1e-6 * tmax for c in te.cfg_zzh])
    T = np.array([tmpl[c] for c in te.cfg_zzh])[keep]
    pairs = sorted({lb[1:] for lb in labs})
    res = dict(n_pairs=len(pairs), edges=EDGES, projector="stencil", USR128S=USR128S,
               rms_h=[rows["p" + p]["rms_h"] for p in pairs] + [rows["m" + p]["rms_h"] for p in pairs])
    for tag in ("zeta", "R"):
        Sp = np.array([rows["p" + p][f"zzh_{tag}"] for p in pairs])[:, keep]
        Sm = np.array([rows["m" + p][f"zzh_{tag}"] for p in pairs])[:, keep]
        even, odd = 0.5 * (Sp + Sm), 0.5 * (Sp - Sm)
        var_e = even.var(0, ddof=1)
        var_o = odd.var(0, ddof=1)
        ce, co = amplitude(even, T, var_e), amplitude(odd, T, var_o)
        cp, cm = amplitude(Sp, T, var_e + var_o), amplitude(Sm, T, var_e + var_o)
        n = len(pairs)
        res[f"zzh_{tag}"] = dict(
            c_even_per_pair=ce.tolist(), c_even=float(ce.mean()), c_even_se=float(ce.std(ddof=1) / math.sqrt(n)),
            c_even_rel_scatter=float(ce.std(ddof=1) / abs(ce.mean())),
            c_odd_per_pair=co.tolist(), c_odd=float(co.mean()), c_odd_se=float(co.std(ddof=1) / math.sqrt(n)),
            c_plus=float(cp.mean()), c_minus=float(cm.mean()),
            chi2_even_vs0=float(np.sum(even.mean(0) ** 2 / (var_e / n))), chi2_odd_vs0=float(np.sum(odd.mean(0) ** 2 / (var_o / n))),
            dof=int(keep.sum()))
    Hp = np.array([rows["p" + p]["hhh"] for p in pairs])
    Hm = np.array([rows["m" + p]["hhh"] for p in pairs])
    he, ho = 0.5 * (Hp + Hm), 0.5 * (Hp - Hm)
    n = len(pairs)
    res["hhh"] = dict(chi2_even_vs0=float(np.sum(he.mean(0) ** 2 / (he.var(0, ddof=1) / n))),
                      chi2_odd_vs0=float(np.sum(ho.mean(0) ** 2 / (ho.var(0, ddof=1) / n))), dof=int(Hp.shape[1]),
                      even_mean=he.mean(0).tolist(), odd_mean=ho.mean(0).tolist())
    rz, rr = res["zzh_zeta"], res["zzh_R"]
    res["c_zeta_over_c_R"] = rz["c_even"] / rr["c_even"]
    json.dump(res, open(os.path.join(a.out, "g3_tensor.json"), "w"), indent=1)
    log(f"c_even (zeta) {rz['c_even']:.4e} +- {rz['c_even_se']:.1e} scatter {rz['c_even_rel_scatter']:.3f}; "
        f"(-R) {rr['c_even']:.4e} +- {rr['c_even_se']:.1e}; odd (zeta) {rz['c_odd']:.2e} +- {rz['c_odd_se']:.1e}; "
        f"hhh chi2 even {res['hhh']['chi2_even_vs0']:.1f} odd {res['hhh']['chi2_odd_vs0']:.1f} / {res['hhh']['dof']}")
    figure(a.out, res, pairs)
    log("done")


def figure(out, res, pairs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.8))
    x = np.arange(len(pairs))
    a = ax[0]
    for tag, col, mk in (("zeta", fs.PAL["blue"], "o"), ("R", fs.PAL["green"], "s")):
        d = res[f"zzh_{tag}"]
        a.plot(x, np.array(d["c_even_per_pair"]) / 1e-15, mk, color=col, ms=4,
               label=(r"$\zeta$" if tag == "zeta" else r"$-\mathcal{R}$") + f": {d['c_even'] / 1e-15:.3f} +- {d['c_even_se'] / 1e-15:.3f}")
    a.axhspan((USR128S["c"] - 3 * USR128S["se"]) / 1e-15, (USR128S["c"] + 3 * USR128S["se"]) / 1e-15, color="grey", alpha=0.2,
              label="USR128S (one box, 3 s.e.)")
    a.set_xlabel("G3 pair")
    a.set_ylabel(r"even part: $c\ /\ 10^{-15}$")
    a.set_title(r"(a) $h = c\,{\rm TT}[\partial\zeta\partial\zeta]$, pair means", fontsize=8)
    a.legend(fontsize=6)
    a = ax[1]
    for tag, col, mk in (("zeta", fs.PAL["blue"], "o"), ("R", fs.PAL["green"], "s")):
        d = res[f"zzh_{tag}"]
        a.plot(x, np.array(d["c_odd_per_pair"]) / 1e-15, mk, color=col, ms=4)
    a.axhline(0.0, **fs.GUIDE)
    a.set_xlabel("G3 pair")
    a.set_ylabel(r"odd part: $c\ /\ 10^{-15}$")
    a.set_title("(b) half difference of the pair", fontsize=8)
    a = ax[2]
    h = res["hhh"]
    a.bar([0, 1], [h["chi2_even_vs0"] / h["dof"], h["chi2_odd_vs0"] / h["dof"]], color=[fs.PAL["red"], fs.PAL["orange"]])
    a.axhline(1.0, **fs.GUIDE)
    a.set_yscale("log")
    a.set_xticks([0, 1])
    a.set_xticklabels(["even", "odd"])
    a.set_ylabel(r"$\chi^2$/dof against zero")
    a.set_title(r"(c) $\langle hhh\rangle$ of the pairs", fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_f7_g3_tensor"))


if __name__ == "__main__":
    main()
