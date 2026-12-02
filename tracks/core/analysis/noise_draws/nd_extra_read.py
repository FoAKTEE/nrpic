#!/usr/bin/env python3
"""Reading of the further tests of JOURNAL-noise-draws.md entry 4.

    nd_extra_read.py <out> --extra DIR [--runs DIR ...] [--ref DIR]

--extra: a directory of nd_extra.py (restart, kick option, several fields); --runs:
directories of nd_runs.py holding SR:independent on 2^3 MeshBlocks, SR/US:equal, UT:*;
--ref: the eight-seed set (one MeshBlock, absent and independent) to compare with.
Writes nd_extra.json and fig_extra.png.
"""
import argparse
import glob
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import figstyle                # noqa: E402


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def dumps(d):
    return sorted(glob.glob(os.path.join(d, "*.sf.*.dump")))


def maxrel(da, db):
    """largest |a - b| / largest |a| over the common variables of two dumps"""
    a, b = sf.read_dump(da)["fields"], sf.read_dump(db)["fields"]
    out = 0.0
    for k in a:
        if k in b:
            sc = np.abs(a[k] - a[k].mean()).max()
            if sc > 0.0:
                out = max(out, float(np.abs(a[k] - b[k]).max()/sc))
    return out


def hst(d, pat):
    return np.atleast_2d(np.loadtxt(glob.glob(os.path.join(d, pat))[0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--extra", default=None)
    ap.add_argument("--runs", action="append", default=[])
    ap.add_argument("--ref", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    ex = json.load(open(os.path.join(a.extra, "runs.json"))) if a.extra else []
    by = {(r["kind"], r["ensemble"], r["sub"]): r for r in ex}

    # ---- T6 restart: the dumps the continued run writes against those of the
    # uninterrupted one (bytes), and its history records as lines of the other's
    for ens in sorted({r["ensemble"] for r in ex if r["kind"] == "R"}):
        s, c = by[("R", ens, "straight")]["dir"], by[("R", ens, "cut")]["dir"]
        names = sorted(os.path.basename(f) for f in glob.glob(os.path.join(c, "*.sf.0*")))
        diff = [n for n in names if not os.path.exists(os.path.join(s, n))
                or sha(os.path.join(s, n)) != sha(os.path.join(c, n))]
        lines, missing = 0, 0
        for h in ("*.sf.hst", "*.sf.con.hst"):
            ref = set(l for l in open(glob.glob(os.path.join(s, h))[0])
                      if not l.startswith("#"))
            for l in open(glob.glob(os.path.join(c, h))[0]):
                if not l.startswith("#"):
                    lines += 1
                    missing += l not in ref
        res["restart_" + ens] = dict(files=names, different=diff, history_lines=lines,
                                     history_lines_not_in_straight=missing)
        print(f"T6 restart {ens}: {len(names)} dump and mode files of the continued run "
              f"compared, different: {diff}; {lines} history records, {missing} not "
              f"among those of the uninterrupted run")

    # ---- kick option: the momentum-constraint record at the end
    k2 = {}
    for (kind, ens, v), r in sorted(by.items()):
        if kind != "K2":
            continue
        c = hst(r["dir"], "*.sf.con.hst")[-1]
        k2[f"{ens}_{v}"] = dict(time=float(c[0]), m_rel=float(c[6]), m_max=float(c[7]),
                                m_rms=float(c[14]), h_rel=float(c[3]),
                                mean_m=c[21:24].tolist(), wall_s=r["wall_s"])
        print(f"kick option {ens} {v}: t = {c[0]:.3f} <|M|/[M]> {c[6]:.4e} max {c[7]:.4e} "
              f"rms|M| {c[14]:.4e} <|H|/[H]> {c[3]:.4e} <M_x> {c[21]:+.3e}")
    res["kick2"] = k2
    for v in sorted({v for (kind, _, v) in by if kind == "K2"}):
        if ("K2", "equal", v) in by and ("K2", "absent", v) in by:
            e = maxrel(dumps(by[("K2", "absent", v)]["dir"])[-1],
                       dumps(by[("K2", "equal", v)]["dir"])[-1])
            res[f"kick2_equal_{v}"] = e
            print(f"kick option {v}: equal against absent, last dump, largest relative "
                  f"difference {e:.2e}")

    # ---- several fields
    if ("MF", "absent", "") in by:
        ref = by[("MF", "absent", "")]["dir"]
        mf = {}
        for ens in ("equal", "independent"):
            if ("MF", ens, "") not in by:
                continue
            d = by[("MF", ens, "")]["dir"]
            c0, c1 = hst(d, "*.sf.con.hst")[0], hst(d, "*.sf.con.hst")[-1]
            r0, r1 = hst(ref, "*.sf.con.hst")[0], hst(ref, "*.sf.con.hst")[-1]
            mf[ens] = dict(maxrel_first=maxrel(dumps(ref)[0], dumps(d)[0]),
                           maxrel_last=maxrel(dumps(ref)[-1], dumps(d)[-1]),
                           h_rel=[float(c0[3]), float(c1[3])],
                           m_rel=[float(c0[6]), float(c1[6])],
                           h_rel_pair=[float(r0[3]), float(r1[3])],
                           m_rel_pair=[float(r0[6]), float(r1[6])],
                           mean_m_last=c1[21:24].tolist(), mean_m_pair=r1[21:24].tolist())
            print(f"several fields {ens}: fields against the one-draw run, first dump "
                  f"{mf[ens]['maxrel_first']:.2e}, last {mf[ens]['maxrel_last']:.2e}; "
                  f"<|H|/[H]> at t = 0 {c0[3]:.3e} (one draw {r0[3]:.3e}), <|M|/[M]> "
                  f"{c0[6]:.3e} ({r0[6]:.3e}); at the end {c1[3]:.3e} ({r1[3]:.3e}), "
                  f"{c1[6]:.3e} ({r1[6]:.3e}); <M_x> {c1[21]:+.3e} ({r1[21]:+.3e})")
        res["multi"] = mf

    # ---- runs of nd_runs.py
    runs = []
    for d in a.runs:
        runs += json.load(open(os.path.join(d, "runs.json")))
    ref = json.load(open(os.path.join(a.ref, "runs.json"))) if a.ref else []

    def find(rs, deck, ens, seed):
        m = [r for r in rs if r["deck_key"] == deck and r["ensemble"] == ens
             and r["seed"] == seed]
        return m[0] if m else None

    for r in runs:
        tag = f"{r['deck_key']}_{r['ensemble']}"
        mb = [x for x in r["args"] if x.startswith("meshblock/nx1=")][-1].split("=")[1]
        if int(mb) < r["cells"]:
            # T7: several MeshBlocks against one
            o = find(ref, r["deck_key"], r["ensemble"], r["seed"])
            if o is not None:
                da, db = dumps(o["dir"]), dumps(r["dir"])
                e = [maxrel(x, y) for x, y in zip(da, db)]
                res["meshblocks_" + tag] = e
                print(f"T7 {tag} on MeshBlocks of {mb} cells against one MeshBlock: "
                      f"largest relative difference per dump "
                      + " ".join(f"{x:.1e}" for x in e))
        elif r["ensemble"] == "equal":
            o = find(ref, r["deck_key"], "absent", r["seed"]) \
                or find(runs, r["deck_key"], "absent", r["seed"])
            if o is not None:
                da, db = dumps(o["dir"]), dumps(r["dir"])
                e = [maxrel(x, y) for x, y in zip(da, db)]
                same = [sha(x) == sha(y) for x, y in zip(da, db)]
                res["equal_" + tag] = dict(maxrel=e, identical=same)
                print(f"T5 {tag} against the one-draw run: dumps identical "
                      f"{sum(same)} of {len(same)}, largest relative difference "
                      f"{max(e):.1e}")
        if r["deck_key"] == "UT":
            # tensor sector: the record of the mesh against the linear sums of the
            # realisation, and the slice against the twin
            th = hst(r["dir"], "*.sf.tens.hst")
            deck = t2.read_deck(os.path.join(r["dir"], r["name"] + ".athinput"), r["args"])
            model = t2.model_from_deck(deck)
            rf = t2.Reference(second_order=False, **model)
            g0 = rf.state[4]                                    # [3, 3, M]
            d0 = sf.read_dump(dumps(r["dir"])[0])["fields"]
            err, big = 0.0, 0.0
            for (i, j), nm in zip(((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)),
                                  ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")):
                cm, _ = sf.analyse(d0[nm], rf.n)
                err = max(err, float(np.abs(cm - g0[i, j]).max()))
                big = max(big, float(np.abs(g0[i, j]).max()))
            res["tensor_" + tag] = dict(
                slice_err=err/big, h_ratio=[float(th[0, 2]/th[0, 4]), float(th[-1, 2]/th[-1, 4])],
                a_ratio=[float(th[0, 3]/th[0, 5]), float(th[-1, 3]/th[-1, 5])],
                real_over_exp=[float(th[0, 4]/th[0, 6]), float(th[0, 5]/th[0, 7])])
            print(f"tensor {tag}: coefficients of gt_ij of the slice against the twin "
                  f"{err/big:.2e}; mesh <gtTF gtTF> / sum of the realisation at t = 0 "
                  f"{th[0, 2]/th[0, 4]:.6f}, at the end {th[-1, 2]/th[-1, 4]:.6f}; <At At> "
                  f"{th[0, 3]/th[0, 5]:.6f}, {th[-1, 3]/th[-1, 5]:.6f}; realisation over "
                  f"expectation {th[0, 4]/th[0, 6]:.4f}")
    with open(os.path.join(a.out, "nd_extra.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.3))
    if k2:
        labs = sorted(k2)
        ax[0].bar(range(len(labs)), [k2[x]["m_rel"] for x in labs],
                  color=["C1" if x.startswith("independent") else
                         ("C2" if x.startswith("equal") else "C0") for x in labs])
        ax[0].set_xticks(range(len(labs)))
        ax[0].set_xticklabels([x.replace("_", "\n") for x in labs], fontsize=6)
        ax[0].set_yscale("log")
        ax[0].set_ylabel(r"$\langle|M|/[M]\rangle$ at t = 1.26 (inflection deck)")
    items = [(k, v) for k, v in res.items() if k.startswith("meshblocks_")]
    items += [(k, v["maxrel"]) for k, v in res.items() if k.startswith("equal_")]
    for k, v in items:
        ax[1].semilogy(range(len(v)), np.maximum(v, 1e-17), "o-", ms=3, label=k)
    ax[1].set_xlabel("dump")
    ax[1].set_ylabel("largest relative difference of the fields")
    if items:
        ax[1].legend(fontsize=5)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_extra.png"), dpi=150)


if __name__ == "__main__":
    main()
