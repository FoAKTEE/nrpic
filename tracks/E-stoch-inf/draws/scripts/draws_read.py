#!/usr/bin/env python3
"""draws (JOURNAL entry 1, D1-D6): pairs of runs that differ in the ensemble of the draws alone.

    draws_read.py OUT --ind <run dir of the independent members> [--pair <dn_pairs P32 run dir>] [--procs 4]

Members per seed i = 0..7 and sign s = p, m: pair ensemble f<s>00i (kick2/dn_pairs run E-20261202-124925-ab2a243, the
G3 deck, option absent) and independent ensemble i<s>00i (this package, noise_draws = independent); control cp000
(noise_draws = pair on core_noise-draws) against fp000 byte for byte (D1).
- delta-N statistics (D2, D3): kick2/dn_pairs/scripts/dn_read.seed_job, unchanged, on a directory of links in which
  o<s>00i points at the independent member and f<s>00i at the pair member: the "on - off" of that reader is here
  "independent - pair" (G3 table map at N_f, full map at the other dumps). Pair statistics over the two signs.
- one-point moments of phi, Pi (D2) and the box mean of the momentum density Pi D_i phi (spectral derivative, box
  2 pi so dk = 1) per dump, with its local rms (D6);
- the con.hst record (D4, D5): columns 22-24 <M_i>, 7 <|M|/[M]>, 9 <|M|>/<[M]>, 15 rms|M|, 11 <[M]>, at the dump times.
Writes OUT/draws.json, OUT/fig_draws.png.
"""
import argparse
import filecmp
import glob
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(TRK, "kick2", "dn_pairs", "scripts"))
import dn_read as DR  # noqa: E402

PAIR = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261202-124925-ab2a243"
NSEED = 8


def con_at(path, times):
    a = np.loadtxt(path, comments="#")
    out = []
    for t in times:
        j = int(np.argmin(np.abs(a[:, 0] - t)))
        r = a[j]
        out.append(dict(t=float(r[0]), Mx=float(r[21]), My=float(r[22]), Mz=float(r[23]), absM_over=float(r[6]),
                        absM_ratio=float(r[8]), rmsM=float(r[14]), Mmag=float(r[10])))
    return out, a


def onepoint(d, k):
    _, f = DR.fl.ll.read_dump(os.path.join(d, f"usr.sf.{k:05d}.dump"), ["phi", "Pi"])
    phi, Pi = f["phi"], f["Pi"]
    n = phi.shape[0]
    kk = np.fft.fftfreq(n, d=1.0 / n)
    ph = np.fft.fftn(phi)
    res = dict(var_phi=float(phi.var()), var_Pi=float(Pi.var()))
    axes = {"x": 2, "y": 1, "z": 0}     # arrays (z, y, x)
    for name, ax in axes.items():
        shape = [1, 1, 1]
        shape[ax] = n
        dphi = np.real(np.fft.ifftn(1j * kk.reshape(shape) * ph))
        j = Pi * dphi
        res["P" + name] = float(j.mean())
        res["P" + name + "_rms"] = float(np.sqrt(np.mean(j * j)))
    return res


def member_job(job):
    d, dumps = job
    times = []
    op = []
    for k in dumps:
        p = os.path.join(d, f"usr.sf.{k:05d}.dump")
        h, _ = DR.fl.ll.read_dump(p, ["phi"])
        times.append(float(h["time"]))
        op.append(onepoint(d, k))
    con, _ = con_at(os.path.join(d, "usr.sf.con.hst"), times)
    return dict(dir=d, times=times, onepoint=op, con=con)


def agg(x):
    return DR.agg(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--ind", required=True)
    ap.add_argument("--pair", default=PAIR)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dumps = [int(x) for x in DR.DUMPS.split(",")]

    # D1: control against the pair member of dn_pairs
    files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(a.pair, "fp000", "usr.sf.*")))
    d1 = {f: filecmp.cmp(os.path.join(a.pair, "fp000", f), os.path.join(a.ind, "cp000", f), shallow=False)
          for f in files if os.path.exists(os.path.join(a.ind, "cp000", f))}
    d1_missing = [f for f in files if not os.path.exists(os.path.join(a.ind, "cp000", f))]

    # links: o = independent, f = pair
    L = os.path.join(a.out, "links")
    os.makedirs(L, exist_ok=True)
    for i in range(NSEED):
        for s in "pm":
            for tag, src in (("o", os.path.join(a.ind, f"i{s}{i:03d}")), ("f", os.path.join(a.pair, f"f{s}{i:03d}"))):
                dst = os.path.join(L, f"{tag}{s}{i:03d}")
                if not os.path.islink(dst):
                    os.symlink(src, dst)
    lead = json.load(open(DR.LEAD))
    deck = dict(lam=DR.RP.deck_value(DR.DECK, "scalar_field", "lambda"), vev=DR.RP.deck_value(DR.DECK, "scalar_field", "vev"))
    cfg = dict(src=os.path.join(TRK, "zeta", "zeta_reader.py"), lam=deck["lam"], vev=deck["vev"], phi_e=lead["phi_e"],
               out=a.out, dumps=dumps)
    with Pool(a.procs) as pool:
        seeds = pool.map(DR.seed_job, [(i, L, cfg) for i in range(NSEED)])
        mem = pool.map(member_job, [(os.path.join(L, f"{t}{s}{i:03d}"), dumps)
                                     for t in "of" for s in "pm" for i in range(NSEED)])
    S = DR.summary(seeds)
    M = {os.path.basename(m["dir"]): m for m in mem}

    # per ensemble, per dump: one-point moments (pair mean over signs), momentum density, constraint record
    ens = {}
    for t, lab in (("f", "pair"), ("o", "independent")):
        rows = []
        for kd in range(len(dumps)):
            r = dict(k=dumps[kd], t=M[f"{t}p000"]["times"][kd])
            for q in ("var_phi", "var_Pi"):
                r[q] = agg([0.5 * (M[f"{t}p{i:03d}"]["onepoint"][kd][q] + M[f"{t}m{i:03d}"]["onepoint"][kd][q])
                            for i in range(NSEED)])
            for c in "xyz":
                # quadratic in the amplitude: the two signs carry the same momentum; seed value = mean of the signs
                r["P" + c] = agg([0.5 * (M[f"{t}p{i:03d}"]["onepoint"][kd]["P" + c] + M[f"{t}m{i:03d}"]["onepoint"][kd]["P" + c])
                                  for i in range(NSEED)])
                r["P" + c + "_rms"] = agg([M[f"{t}p{i:03d}"]["onepoint"][kd]["P" + c + "_rms"] for i in range(NSEED)])
                r["M" + c] = agg([0.5 * (M[f"{t}p{i:03d}"]["con"][kd]["M" + c] + M[f"{t}m{i:03d}"]["con"][kd]["M" + c])
                                  for i in range(NSEED)])
                r["M" + c + "_sign_diff"] = max(abs(M[f"{t}p{i:03d}"]["con"][kd]["M" + c] - M[f"{t}m{i:03d}"]["con"][kd]["M" + c])
                                                for i in range(NSEED))
                r["ratio_M_over_8piP_" + c] = agg([M[f"{t}p{i:03d}"]["con"][kd]["M" + c]
                                                   / (8 * np.pi * M[f"{t}p{i:03d}"]["onepoint"][kd]["P" + c])
                                                   for i in range(NSEED)])
            for q in ("rmsM", "absM_over", "absM_ratio"):
                r[q] = agg([0.5 * (M[f"{t}p{i:03d}"]["con"][kd][q] + M[f"{t}m{i:03d}"]["con"][kd][q]) for i in range(NSEED)])
            r["boxmean_over_rms"] = agg([np.sqrt(sum(M[f"{t}p{i:03d}"]["con"][kd]["M" + c] ** 2 for c in "xyz"))
                                         / M[f"{t}p{i:03d}"]["con"][kd]["rmsM"] for i in range(NSEED)])
            rows.append(r)
        ens[lab] = rows
    # paired relative differences (independent / pair - 1) per seed for the one-point and local constraint quantities
    paired = []
    for kd in range(len(dumps)):
        r = dict(k=dumps[kd])
        for q, src in (("var_phi", "onepoint"), ("var_Pi", "onepoint"), ("rmsM", "con"), ("absM_over", "con"),
                       ("absM_ratio", "con")):
            vals = []
            for i in range(NSEED):
                o = 0.5 * sum(M[f"o{s}{i:03d}"][src][kd][q] for s in "pm")
                f = 0.5 * sum(M[f"f{s}{i:03d}"][src][kd][q] for s in "pm")
                vals.append(o / f - 1.0)
            r[q] = agg(vals)
        paired.append(r)
    res = dict(ind=a.ind, pair=a.pair, d1_equal=d1, d1_missing=d1_missing, d1_all_equal=bool(d1) and all(d1.values()),
               dn=S, ensembles=ens, paired=paired)
    json.dump(res, open(os.path.join(a.out, "draws.json"), "w"), indent=1)

    Dl = S["dumps"][-1]
    print("D1 control bytes equal:", res["d1_all_equal"], "files", len(d1), "missing", d1_missing)
    for q in ("z_var", "z_skew", "z_exkurt", "z_a", "R_a", "R_var"):
        print(f"N_f {q}: pair {Dl['f_' + q]['mean']:.6e} +- {Dl['f_' + q]['se']:.2e}   "
              f"independent {Dl['o_' + q]['mean']:.6e} +- {Dl['o_' + q]['se']:.2e}")
    for q in ("dvar_rel", "dskew", "da", "da_rel", "dexkurt"):
        print(f"N_f d_z_{q} (ind - pair): {Dl['d_z_' + q]['mean']:+.4e} +- {Dl['d_z_' + q]['se']:.2e}")
    print(f"N_f d_R_da: {Dl['d_R_da']['mean']:+.4e} +- {Dl['d_R_da']['se']:.2e}; map part {Dl['map_part_da']['mean']:+.3e} +- {Dl['map_part_da']['se']:.2e}")
    print("tail count max |change| over members:", Dl["dtail_max_abs"])
    for lab in ("pair", "independent"):
        for r in ens[lab]:
            print(f"{lab:11s} k={r['k']} t={r['t']:.3f} <M_x> {r['Mx']['mean']:+.3e}+-{r['Mx']['se']:.1e} "
                  f"<M_y> {r['My']['mean']:+.3e}+-{r['My']['se']:.1e} <M_z> {r['Mz']['mean']:+.3e}+-{r['Mz']['se']:.1e} "
                  f"rms|M| {r['rmsM']['mean']:.3e} |<M>|/rms {r['boxmean_over_rms']['mean']:.3e} "
                  f"<P_x> {r['Px']['mean']:+.3e}+-{r['Px']['se']:.1e} M/8piP_x {r['ratio_M_over_8piP_x']['mean']:.4f}")
    for r in paired:
        print(f"paired k={r['k']}: var_phi {r['var_phi']['mean']:+.4f}+-{r['var_phi']['se']:.4f} var_Pi "
              f"{r['var_Pi']['mean']:+.4f}+-{r['var_Pi']['se']:.4f} rms|M| {r['rmsM']['mean']:+.4f}+-{r['rmsM']['se']:.4f} "
              f"<|M|/[M]> {r['absM_over']['mean']:+.4f}+-{r['absM_over']['se']:.4f}")

    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle  # noqa: F401
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.6))
    col = {"pair": "C0", "independent": "C1"}
    for lab in ("pair", "independent"):
        rr = ens[lab]
        t = [r["t"] for r in rr]
        for c, m in (("x", "o"), ("y", "s"), ("z", "^")):
            ax[0, 0].errorbar(t, [r["M" + c]["mean"] / r["rmsM"]["mean"] for r in rr],
                              yerr=[r["M" + c]["se"] / r["rmsM"]["mean"] for r in rr], fmt=m + "-", color=col[lab], ms=3, lw=0.8,
                              label=f"{lab}, {c}" if lab == "pair" or c == "x" else None)
    ax[0, 0].axhline(0, color="k", lw=0.5)
    ax[0, 0].set_xlabel("t")
    ax[0, 0].set_ylabel(r"$\langle M_i\rangle$ / rms$|M|$ (mean of 8 seeds)")
    ax[0, 0].set_title("(a) box mean of the momentum constraint", fontsize=9)
    ax[0, 0].legend(fontsize=6)
    for q, m in (("var_phi", "o"), ("var_Pi", "s"), ("rmsM", "^"), ("absM_over", "v")):
        ax[0, 1].errorbar([r["k"] for r in paired], [r[q]["mean"] for r in paired], yerr=[2 * r[q]["se"] for r in paired],
                          fmt=m + "-", ms=3, lw=0.8, capsize=2, label=q)
    ax[0, 1].axhline(0, color="k", lw=0.5)
    ax[0, 1].set_xlabel("dump")
    ax[0, 1].set_ylabel("independent / pair - 1 (8 seeds, 2 s.e.)")
    ax[0, 1].set_title("(b) one-point and local constraint", fontsize=9)
    ax[0, 1].legend(fontsize=6)
    ql = [("z_var", r"var $\zeta$"), ("z_skew", r"skew $\zeta$"), ("z_a", r"$a_\zeta$"), ("R_a", r"$a_R$")]
    for j, (q, lab) in enumerate(ql):
        f, o = Dl["f_" + q], Dl["o_" + q]
        ax[1, 0].errorbar([j - 0.1], [0.0], yerr=[2 * f["se"] / abs(f["mean"])], fmt="o", color=col["pair"], capsize=2,
                          label="pair (2 s.e.)" if j == 0 else None)
        ax[1, 0].errorbar([j + 0.1], [o["mean"] / f["mean"] - 1], yerr=[2 * o["se"] / abs(f["mean"])], fmt="s",
                          color=col["independent"], capsize=2, label="independent / pair - 1" if j == 0 else None)
    ax[1, 0].axhline(0, color="k", lw=0.5)
    ax[1, 0].set_xticks(range(len(ql)))
    ax[1, 0].set_xticklabels([l for _, l in ql])
    ax[1, 0].set_ylabel("relative to the pair ensemble")
    ax[1, 0].set_title(r"(c) $\delta N$ statistics at $N_f$", fontsize=9)
    ax[1, 0].legend(fontsize=6)
    for lab in ("pair", "independent"):
        tag = "f" if lab == "pair" else "o"
        vals = [0.5 * sum(s["dumps"][-1]["per_option"][tag]["z"]["var"] for s in [x]) for x in seeds]
        ax[1, 1].plot(range(NSEED), vals, "o" if lab == "pair" else "s", color=col[lab], label=lab)
    ax[1, 1].set_xlabel("seed")
    ax[1, 1].set_ylabel(r"var $\zeta$ at $N_f$ (pair mean of signs)")
    ax[1, 1].set_title("(d) per seed", fontsize=9)
    ax[1, 1].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_draws.png"), dpi=150)


if __name__ == "__main__":
    main()
