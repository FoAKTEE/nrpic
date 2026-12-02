"""Card check of noise_kick_consistent (entry 16 of tracks/core/JOURNAL-kick-order2.md):
the card runs against the processor runs of the same decks, every quantity that rounding
moves judged against the spread of two processor realisations whose step differs by one
part in 1e12 either way (decisions 0063 item 2, 0067, 0068).

    python3 k2b_card.py <out> --card DIR --proc DIR [DIR ...]

Card labels and their processor bases and realisations (k2b_runs.py):
    C_BP -> BP  (BPu, BPd)       C_BM -> BM  (BMu, BMd)       C_64 -> R64C (C64u, C64d)
the processor twin without the option of the pair: BNP, BNM.

Clauses (fixed before the card run; journal entry 16):
 K1 first-order fields (phi, gt_xy; C_64: gt_xy, At_xy): at every common dump
    rms(card - base)/rms(base - <base>) <= max(3 x the larger realisation's, 1e-12) (the
    absolute cap 1e-8 of entry 16 dropped in entry 22, before any card output existed).
 K2 momentum constraint field M_a (rounding moves it): over the common dumps of all three
    labels, d = rms(M - M_base)/rms(M_base); (i) median of d(card) <= 3 x median of
    max(d(u), d(d)); (ii) max d(card) <= 3 x max over realisations.
 K3 records (.sf.con.hst columns 14 rms(H) and 15 rms|M|, every cycle in common), relative
    difference from the base: (i) median card <= 3 x median of the larger realisation; (ii)
    max card <= 3 x max realisation; for each column and label.
 K4 the option's effect on the card: q = rms(even M without box mean) of the card pair over
    that of the processor pair without the option (BNP, BNM); at every common dump
    |q_card/q_proc - 1| <= max(3 x max(|q_u/q_proc - 1|, |q_d/q_proc - 1|), 1e-6).
 K5 every card label ended its run (a last dump at the deck's tlim) with finite fields.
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
sys.path.insert(0, HERE)

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import figstyle as fs          # noqa: E402
from k2b_cases import find, dumps, vec, demean   # noqa: E402

LABELS = {"C_BP": ("BP", "BPu", "BPd"), "C_BM": ("BM", "BMu", "BMd"),
          "C_64": ("R64C", "C64u", "C64d")}


def by_cycle(d):
    return {sf.read_dump(f)["cycle"]: f for f in dumps(d)}


def load(f):
    return sf.read_dump(f)


def rel(a, b, center=False):
    den = b - b.mean() if center else b
    n = np.sqrt((den**2).mean())
    return float(np.sqrt(((a - b)**2).mean())/n) if n > 0 else 0.0


def relv(a, b):
    n = np.sqrt((b**2).sum(axis=0).mean())
    return float(np.sqrt(((a - b)**2).sum(axis=0).mean())/n)


def records(d):
    f = glob.glob(os.path.join(d, "*.sf.con.hst"))[0]
    rows = {}
    for line in open(f):
        if line.startswith("#") or not line.strip():
            continue
        t = line.split()
        rows[int(t[1])] = (float(t[13]), float(t[14]))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--card", required=True)
    ap.add_argument("--proc", nargs="+", required=True)
    ap.add_argument("--labels", default="C_BP,C_BM,C_64")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = dict(card=a.card, proc=a.proc, labels={})
    k1_ok, dmc, dmr, rec_ok = True, [], [], True
    fields_of = {"C_BP": ("phi", "gxy"), "C_BM": ("phi", "gxy"), "C_64": ("gxy", "Axy")}
    for lab in a.labels.split(","):
        base, ru, rd = LABELS[lab]
        dc = find([a.card], lab)
        db, du, dd = (find(a.proc, x) for x in (base, ru, rd))
        cc, cb, cu, cd = by_cycle(dc), by_cycle(db), by_cycle(du), by_cycle(dd)
        common = sorted(set(cc) & set(cb) & set(cu) & set(cd))
        rows = []
        finite = True
        for c in common:
            fc, fb, fu, fd = (load(x[c]) for x in (cc, cb, cu, cd))
            r = dict(cycle=c, time=fb["time"], time_card=fc["time"])
            for q in fields_of[lab]:
                r[q + "_card"] = rel(fc["fields"][q], fb["fields"][q], center=True)
                r[q + "_real"] = max(rel(fu["fields"][q], fb["fields"][q], center=True),
                                     rel(fd["fields"][q], fb["fields"][q], center=True))
                # the absolute cap 1e-8 of entry 16 was dropped before any card output existed
                # (entry 22): a processor realisation itself moves phi by 4e-8 to 7e-8
                bound = max(3.0*r[q + "_real"], 1e-12)
                r[q + "_ok"] = r[q + "_card"] <= bound
                k1_ok &= r[q + "_ok"]
            mb = vec(fb["fields"], "M")
            r["M_card"] = relv(vec(fc["fields"], "M"), mb)
            r["M_u"] = relv(vec(fu["fields"], "M"), mb)
            r["M_d"] = relv(vec(fd["fields"], "M"), mb)
            dmc.append(r["M_card"])
            dmr.append(max(r["M_u"], r["M_d"]))
            finite &= all(np.isfinite(v).all() for v in fc["fields"].values())
            rows.append(r)
        # records
        rc, rb, ru_, rd_ = (records(x) for x in (dc, db, du, dd))
        cyc = sorted(set(rc) & set(rb) & set(ru_) & set(rd_))
        recs = {}
        for col, name in ((0, "rmsH"), (1, "rmsM")):
            def d(x):
                return np.array([abs(x[k][col] - rb[k][col])/abs(rb[k][col]) for k in cyc])
            dcard, dreal = d(rc), np.maximum(d(ru_), d(rd_))
            ok_i = np.median(dcard) <= 3.0*np.median(dreal)
            ok_ii = dcard.max() <= 3.0*dreal.max()
            recs[name] = dict(n=len(cyc), median_card=float(np.median(dcard)),
                              median_real=float(np.median(dreal)), max_card=float(dcard.max()),
                              max_real=float(dreal.max()), i=bool(ok_i), ii=bool(ok_ii))
            rec_ok &= bool(ok_i and ok_ii)
        last = max(cc)
        res["labels"][lab] = dict(rows=rows, records=recs, finite=bool(finite),
                                  last_cycle=int(last), last_time=load(cc[last])["time"],
                                  n_common=len(common))
    dmc, dmr = np.array(dmc), np.array(dmr)
    k2 = dict(median_card=float(np.median(dmc)), median_real=float(np.median(dmr)),
              max_card=float(dmc.max()), max_real=float(dmr.max()))
    k2["i"] = bool(k2["median_card"] <= 3.0*k2["median_real"])
    k2["ii"] = bool(k2["max_card"] <= 3.0*k2["max_real"])
    # K4: the option's effect, the even part of the pair
    k4_rows, k4_ok = [], True
    if "C_BP" in a.labels and "C_BM" in a.labels:
        def even(p, m):
            return demean(0.5*(vec(p["fields"], "M") + vec(m["fields"], "M")))

        def q_of(dp, dm, dnp, dnm, c):
            e = even(load(dp[c]), load(dm[c]))
            n = even(load(dnp[c]), load(dnm[c]))
            return float(np.sqrt((e**2).sum(axis=0).mean())/np.sqrt((n**2).sum(axis=0).mean()))
        C = {k: by_cycle(find([a.card], k)) for k in ("C_BP", "C_BM")}
        P = {k: by_cycle(find(a.proc, k)) for k in ("BP", "BM", "BPu", "BMu", "BPd", "BMd",
                                                      "BNP", "BNM")}
        common = sorted(set.intersection(*[set(v) for v in list(C.values()) + list(P.values())]))
        for c in common:
            if c == 0:
                continue
            qp = q_of(P["BP"], P["BM"], P["BNP"], P["BNM"], c)
            qc = q_of(C["C_BP"], C["C_BM"], P["BNP"], P["BNM"], c)
            qu = q_of(P["BPu"], P["BMu"], P["BNP"], P["BNM"], c)
            qd = q_of(P["BPd"], P["BMd"], P["BNP"], P["BNM"], c)
            spread = max(abs(qu/qp - 1.0), abs(qd/qp - 1.0))
            dev = abs(qc/qp - 1.0)
            ok = dev <= max(3.0*spread, 1e-6)
            k4_ok &= ok
            k4_rows.append(dict(cycle=c, q_proc=qp, q_card=qc, dev=dev, spread=spread, ok=ok))
    k5 = all(v["finite"] for v in res["labels"].values())
    res.update(K1=bool(k1_ok), K2=k2, K3=bool(rec_ok), K4=dict(rows=k4_rows, ok=bool(k4_ok)),
               K5=bool(k5))
    with open(os.path.join(a.out, "k2b_card.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for lab, v in res["labels"].items():
        print("%s: %d common dumps, last t = %.4f, finite %s" % (lab, v["n_common"],
                                                                v["last_time"], v["finite"]))
        for r in v["rows"]:
            extra = "  ".join("%s %.2e (real %.2e)" % (q, r[q + "_card"], r[q + "_real"])
                              for q in fields_of[lab])
            print("  t=%.3f  M card %.2e  u %.2e  d %.2e  %s" % (r["time"], r["M_card"],
                                                               r["M_u"], r["M_d"], extra))
        print("  records:", v["records"])
    print("K1 first-order fields:", res["K1"])
    print("K2 M field:", k2)
    print("K3 records:", res["K3"])
    print("K4 option's effect:", res["K4"]["ok"], [(r["cycle"], "%.3e" % r["dev"],
                                                    "%.3e" % r["spread"]) for r in k4_rows])
    print("K5 finite:", res["K5"])

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.4))
    ax = axs[0]
    for i, (lab, v) in enumerate(res["labels"].items()):
        t = [r["time"] for r in v["rows"]]
        col = (fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"])[i % 3]
        ax.semilogy(t, np.maximum([r["M_card"] for r in v["rows"]], 1e-18), "o-", color=col,
                    ms=4, label=lab + " card")
        ax.semilogy(t, np.maximum([max(r["M_u"], r["M_d"]) for r in v["rows"]], 1e-18), "--",
                    color=col, label=lab + " step $\\pm 10^{-12}$")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms$(M - M_{\rm proc})$/rms $M_{\rm proc}$")
    ax.legend(fontsize=6)
    ax = axs[1]
    if k4_rows:
        t = [r["cycle"] for r in k4_rows]
        ax.semilogy(t, np.maximum([r["dev"] for r in k4_rows], 1e-18), "o-",
                    color=fs.PAL["blue"], label="card")
        ax.semilogy(t, np.maximum([r["spread"] for r in k4_rows], 1e-18), "--",
                    color="grey", label="processor, step $\\pm 10^{-12}$")
        ax.set_xlabel("cycle")
        ax.set_ylabel(r"$|q/q_{\rm proc} - 1|$, $q$ = even $M$ with/without option")
        ax.legend(fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_k2b_card"))
    plt.close(fig)


if __name__ == "__main__":
    main()
