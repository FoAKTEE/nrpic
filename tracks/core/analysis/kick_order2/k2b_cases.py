"""Readings of the cases of item (2) of the second round (entry 15 of
tracks/core/JOURNAL-kick-order2.md), from the run directories of k2b_runs.py.

    python3 k2b_cases.py <out> --runs DIR [DIR ...] [--ckp DIR_OF_CKP]
        [--only bytes,pair,lattice]

bytes   : MB1 against MB8 and MB1N against MB8N (fields of every dump assembled on the
          mesh, compared value for value; the files differ by their MeshBlock headers),
          RSA against RSB (every dump RSB wrote, and the text files of both);
pair    : BP, BM (option) and BNP, BNM (without): even part of M without its box mean,
          odd parts of M, phi and gt_xy, even part of K without its box mean;
lattice : CL (option) and NL (without), lattice mode functions: rms of M without its box
          mean, and the slice (dump 0) of CL against that of CKP (shells, round 1).
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import figstyle as fs          # noqa: E402


def find(runs, name):
    for r in runs:
        p = os.path.join(r, name)
        if os.path.isdir(p):
            return p
    raise FileNotFoundError(name)


def dumps(d):
    return sorted(glob.glob(os.path.join(d, "*.sf.?????.dump")))


def rms(a):
    return float(np.sqrt((np.asarray(a)**2).mean()))


def vec(f, pre):
    return np.stack([f[pre + c] for c in ("x", "y", "z")])


def demean(v):
    return v - v.mean(axis=tuple(range(1, v.ndim)), keepdims=True)


def compare_fields(da, db):
    """Dumps of the same number in both directories: per dump, the number of fields and of
    fields equal value for value, and the largest |a - b| over all fields."""
    rows = []
    fa = {os.path.basename(f): f for f in dumps(da)}
    fb = {os.path.basename(f): f for f in dumps(db)}
    for name in sorted(set(fa) & set(fb)):
        a, b = sf.read_dump(fa[name]), sf.read_dump(fb[name])
        same, mx, nv = 0, 0.0, 0
        for v in a["fields"]:
            x, y = a["fields"][v], b["fields"][v]
            nv += 1
            if np.array_equal(x.view(np.int64), y.view(np.int64)):
                same += 1
            else:
                mx = max(mx, float(np.abs(x - y).max()))
        rows.append(dict(file=name, time=a["time"], cycle=a["cycle"],
                         time_b=b["time"], nvar=nv, identical=same, max_abs=mx))
    return rows


def compare_text(da, db, patterns):
    """Text outputs present in both: byte for byte, and for the record files (hst) the
    rows of equal time."""
    out = []
    for pat in patterns:
        fa = {os.path.basename(f): f for f in glob.glob(os.path.join(da, pat))}
        fb = {os.path.basename(f): f for f in glob.glob(os.path.join(db, pat))}
        for name in sorted(set(fa) & set(fb)):
            ba, bb = open(fa[name], "rb").read(), open(fb[name], "rb").read()
            out.append(dict(file=name, identical=ba == bb, bytes_a=len(ba), bytes_b=len(bb)))
    return out


def hst_tail_equal(fa, fb):
    """Rows of two record files (comment lines skipped) with equal first column: how many
    and how many are equal as text."""
    def rows(f):
        r = {}
        for line in open(f):
            if line.startswith("#") or not line.strip():
                continue
            r[line.split()[0]] = line
        return r
    ra, rb = rows(fa), rows(fb)
    common = sorted(set(ra) & set(rb), key=float)
    mx = 0.0
    for k in common:
        xa = np.array([float(v) for v in ra[k].split()])
        xb = np.array([float(v) for v in rb[k].split()])
        den = np.maximum(np.abs(xa), 1e-300)
        mx = max(mx, float((np.abs(xa - xb)/den).max()))
    return dict(common=len(common), equal=sum(ra[k] == rb[k] for k in common),
                max_rel_diff=mx)


def do_bytes(runs, res):
    out = {}
    for a, b in (("MB1", "MB8"), ("MB1N", "MB8N"), ("RSA", "RSB"), ("BNP", "BNPv12")):
        try:
            da, db = find(runs, a), find(runs, b)
        except FileNotFoundError:
            continue
        rows = compare_fields(da, db)
        txt = compare_text(da, db, ["*.modes", "*.tmodes"])
        hst = {}
        for pat in ("*.sf.hst", "*.sf.con.hst", "*.sf.tens.hst"):
            fa, fb = glob.glob(os.path.join(da, pat)), glob.glob(os.path.join(db, pat))
            if fa and fb:
                hst[pat] = hst_tail_equal(fa[0], fb[0])
        out[a + "_" + b] = dict(dumps=rows, text=txt, records=hst)
        nid = sum(r["identical"] == r["nvar"] for r in rows)
        print("%s against %s: %d of %d dumps with every field identical; largest |diff| %.3e;"
              " text files identical %d of %d; records %s" % (
                  a, b, nid, len(rows), max([r["max_abs"] for r in rows] + [0.0]),
                  sum(t["identical"] for t in txt), len(txt), hst))
    res["bytes"] = out
    return out


def pair_series(dp, dm):
    rows = []
    for fp_, fm_ in zip(dumps(dp), dumps(dm)):
        p, m = sf.read_dump(fp_), sf.read_dump(fm_)
        assert p["cycle"] == m["cycle"]
        fpf, fmf = p["fields"], m["fields"]
        mp, mm = vec(fpf, "M"), vec(fmf, "M")
        rows.append(dict(time=p["time"], M_even=0.5*(mp + mm), M_odd=0.5*(mp - mm),
                         phi_odd=0.5*(fpf["phi"] - fmf["phi"]),
                         gxy_odd=0.5*(fpf["gxy"] - fmf["gxy"]),
                         K_even=0.5*(fpf["K"] + fmf["K"])))
    return rows


def do_pair(runs, res, names=("BP", "BM", "BNP", "BNM")):
    w = pair_series(find(runs, names[0]), find(runs, names[1]))
    n = pair_series(find(runs, names[2]), find(runs, names[3]))
    rows = []
    for a, b in zip(w, n):
        assert abs(a["time"] - b["time"]) < 1e-9   # step realisations differ by 1e-12 relative
        ew, en = demean(a["M_even"]), demean(b["M_even"])
        r = dict(time=a["time"],
                 M_even_nomean_with=float(np.sqrt((ew**2).sum(axis=0).mean())),
                 M_even_nomean_without=float(np.sqrt((en**2).sum(axis=0).mean())),
                 M_even_mean_with=float(np.sqrt((a["M_even"].mean(axis=(1, 2, 3))**2).sum())),
                 M_even_mean_without=float(np.sqrt((b["M_even"].mean(axis=(1, 2, 3))**2).sum())),
                 M_odd_rms=float(np.sqrt((b["M_odd"]**2).sum(axis=0).mean())),
                 K_even_nomean_with=rms(a["K_even"] - a["K_even"].mean()),
                 K_even_nomean_without=rms(b["K_even"] - b["K_even"].mean()))
        for q in ("M_odd", "phi_odd", "gxy_odd"):
            den = np.sqrt((b[q]**2).sum())
            r[q + "_rel_change"] = float(np.sqrt(((a[q] - b[q])**2).sum())/den) if den > 0 \
                else 0.0
        r["ratio_M_even_nomean"] = r["M_even_nomean_with"]/r["M_even_nomean_without"]
        r["M_odd_abs_change"] = float(np.sqrt(((a["M_odd"] - b["M_odd"])**2).sum(axis=0).mean()))
        rows.append(r)
    res["pair"] = rows
    print("pairs %s, %s against %s, %s" % names)
    print("  time   even M (no mean) with  without  ratio | odd change: M  phi  gxy |"
          " even K (no mean) with without | odd M rms, abs change")
    for r in rows:
        print("%6.3f  %.3e  %.3e  %.4f | %.1e %.1e %.1e | %.3e %.3e | %.3e %.3e" % (
            r["time"], r["M_even_nomean_with"], r["M_even_nomean_without"],
            r["ratio_M_even_nomean"], r["M_odd_rel_change"], r["phi_odd_rel_change"],
            r["gxy_odd_rel_change"], r["K_even_nomean_with"], r["K_even_nomean_without"],
            r["M_odd_rms"], r["M_odd_abs_change"]))
    return rows


def do_lattice(runs, ckp, res):
    cl, nl = find(runs, "CL"), find(runs, "NL")
    rows = []
    for fa, fb in zip(dumps(cl), dumps(nl)):
        a, b = sf.read_dump(fa), sf.read_dump(fb)
        ma, mb = vec(a["fields"], "M"), vec(b["fields"], "M")
        r = dict(time=a["time"],
                 M_nomean_CL=float(np.sqrt((demean(ma)**2).sum(axis=0).mean())),
                 M_nomean_NL=float(np.sqrt((demean(mb)**2).sum(axis=0).mean())),
                 M_mean_CL=float(np.sqrt((ma.mean(axis=(1, 2, 3))**2).sum())),
                 M_mean_NL=float(np.sqrt((mb.mean(axis=(1, 2, 3))**2).sum())))
        r["ratio"] = r["M_nomean_CL"]/r["M_nomean_NL"]
        rows.append(r)
    out = dict(rows=rows)
    if ckp:
        rows0 = compare_fields(cl, ckp)
        out["slice_against_CKP"] = [r for r in rows0 if r["cycle"] == 0]
        out["later_against_CKP"] = [r for r in rows0 if r["cycle"] > 0]
    res["lattice"] = out
    print("  time   M (no mean) CL   NL   ratio   | box mean CL  NL")
    for r in rows:
        print("%6.3f  %.3e  %.3e  %.4f | %.3e %.3e" % (
            r["time"], r["M_nomean_CL"], r["M_nomean_NL"], r["ratio"], r["M_mean_CL"],
            r["M_mean_NL"]))
    if ckp:
        for r in out["slice_against_CKP"]:
            print("slice of CL against CKP: %d of %d fields identical, largest |diff| %.3e" % (
                r["identical"], r["nvar"], r["max_abs"]))
    return out


def figures(res, out):
    fs.use_style()
    import matplotlib.pyplot as plt
    panels = [k for k in ("bytes", "pair", "lattice") if k in res]
    fig, axs = plt.subplots(1, len(panels), figsize=(fs.FULL_WIDTH*0.5*len(panels), 3.4),
                            squeeze=False)
    for ax, k in zip(axs[0], panels):
        if k == "bytes":
            for i, (name, v) in enumerate(res["bytes"].items()):
                t = [r["time_b"] for r in v["dumps"]]
                frac = [r["identical"]/r["nvar"] for r in v["dumps"]]
                ax.plot(t, np.array(frac) + 0.02*i, "o-", ms=4, label=name.replace("_", " vs "))
            ax.set_ylim(-0.05, 1.15)
            ax.set_xlabel(r"$t$ of the dump")
            ax.set_ylabel("fraction of fields identical")
            ax.legend(fontsize=7)
        elif k == "pair":
            t = [r["time"] for r in res["pair"]]
            ax.semilogy(t, [r["M_even_nomean_without"] for r in res["pair"]], "o-",
                        color=fs.PAL["red"], ms=4, label="even $M$, without option")
            ax.semilogy(t, [r["M_even_nomean_with"] for r in res["pair"]], "s-",
                        color=fs.PAL["blue"], ms=4, label="even $M$, with option")
            ax.semilogy(t, [r["M_odd_rms"] for r in res["pair"]], ":", color="grey",
                        label="odd $M$ (first order)")
            ax.set_xlabel(r"$t$")
            ax.set_ylabel(r"rms $M_a$ (box mean removed), both sectors")
            ax.legend(fontsize=7)
        else:
            rows = res["lattice"]["rows"]
            t = [r["time"] for r in rows]
            ax.semilogy(t, [r["M_nomean_NL"] for r in rows], "o-", color=fs.PAL["red"], ms=4,
                        label="lattice, without option")
            ax.semilogy(t, [r["M_nomean_CL"] for r in rows], "s-", color=fs.PAL["blue"], ms=4,
                        label="lattice, with option")
            ax.set_xlabel(r"$t$")
            ax.set_ylabel(r"rms $M_a$ (box mean removed), tensor only")
            ax.legend(fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_k2b_cases"))
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--ckp", default="")
    ap.add_argument("--only", default="bytes,pair,lattice")
    ap.add_argument("--pair-names", default="BP,BM,BNP,BNM",
                    help="the pair read as 'with' and the pair read as 'without'")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    todo = a.only.split(",")
    if "bytes" in todo:
        do_bytes(a.runs, res)
    if "pair" in todo:
        do_pair(a.runs, res, tuple(a.pair_names.split(",")))
    if "lattice" in todo:
        do_lattice(a.runs, a.ckp, res)
    with open(os.path.join(a.out, "k2b_cases.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    figures(res, a.out)


if __name__ == "__main__":
    main()
