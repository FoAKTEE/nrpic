#!/usr/bin/env python3
"""Judging of the card check of core/noise-draws (JOURNAL-noise-draws.md, entry 8).

    nd_card.py <out> --card DIR --proc DIR [--list card.list] [--factor 10]

--card: the output directory of the card batch (one sub-directory C_<case> per line of
card.list); --proc: the directory of nd_card_runs.py (P_<case>, Pu_<case>, Pd_<case>).
Per case and quantity q the rule is |q_card - q_P| <= factor max(|q_Pu - q_P|, |q_Pd -
q_P|, floor), floor = 1e-13 |q_P| (rounding of one evaluation).  Quantities: the box mean
J_x of Pi D_x phi of every dump over its one-draw scatter, every column of the last record
of .sf.hst and of .sf.con.hst.  Clause K1 apart: the coefficients of delta phi of the slice
against the Python twin with the draws of the deck's ensemble (bound 1e-8 of the largest).
Writes nd_card.json and fig_card.png; prints one line per case and clause and VERDICT.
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
sys.path.insert(0, os.path.join(HERE, "..", "tt2_ensemble"))
from nrpic import rng                     # noqa: E402
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402
import momentum                           # noqa: E402


def quantities(d, model, tr_at):
    """dict name -> value of one run directory"""
    out = {}
    dumps = sorted(glob.glob(os.path.join(d, "*.sf.*.dump")))
    for k, f in enumerate(dumps):
        cyc, _, meas = momentum.measured(f, model["nroot"], model["length"], model["nghost"])
        out[f"J_x dump {k}"] = meas[0]/tr_at(cyc)[2]
    for pat, lab in (("*.sf.hst", "hst"), ("*.sf.con.hst", "con")):
        fs = [x for x in glob.glob(os.path.join(d, pat))
              if lab == "con" or not x.endswith(".con.hst")]
        fs = [x for x in fs if ".tens." not in x]
        row = np.atleast_2d(np.loadtxt(fs[0]))[-1]
        for i, v in enumerate(row):
            out[f"{lab} column {i+1}"] = float(v)
    return out, dumps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--card", required=True)
    ap.add_argument("--proc", required=True)
    ap.add_argument("--list", default=os.path.join(HERE, "card.list"))
    ap.add_argument("--factor", type=float, default=10.0)
    ap.add_argument("--card-prefix", default="C_")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res, ok = {}, True
    for line in open(a.list):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        case = p[0][2:]
        deck = t2.read_deck(p[1], p[2:])
        model, kicks = tm.model_from_deck(deck)
        tr = tm.Transfer("R", kicks, **model)
        cache = {}

        def tr_at(cyc, tr=tr, cache=cache):
            if cyc not in cache:
                while tr.cycle < cyc:
                    tr.step()
                f, pp = tr.state[3][0].copy(), tr.state[3][1].copy()
                w = 2.0*np.imag(pp*np.conj(f))
                cache[cyc] = (f, pp, float(np.sqrt(((tr.q[:, 0]*w)**2).sum())))
            return cache[cyc]

        dirs = {"C": os.path.join(a.card, a.card_prefix + case)}
        for t in ("P", "Pu", "Pd"):
            dirs[t] = os.path.join(a.proc, f"{t}_{case}")
        q, dumps = {}, {}
        for t, d in dirs.items():
            q[t], dumps[t] = quantities(d, model, tr_at)
        worst, worst_name, rows = 0.0, "", {}
        for name in q["P"]:
            c, pv, u, dn = q["C"][name], q["P"][name], q["Pu"][name], q["Pd"][name]
            spread = max(abs(u - pv), abs(dn - pv), 1e-13*abs(pv))
            ratio = abs(c - pv)/spread if spread > 0.0 else (0.0 if c == pv else np.inf)
            rows[name] = dict(card=c, proc=pv, up=u, down=dn, ratio=float(ratio))
            if ratio > worst:
                worst, worst_name = float(ratio), name
        # K1: the slice against the twin
        al = sf.mode_alpha(model["seed"], 0, 0, tr.n)
        be = (sf.mode_alpha(model["seed"], rng.stochastic_second_draw(0), 0, tr.n)
              if model.get("draws") == "independent" else al)
        f0 = tr_at(0)[0]
        cp = f0.real*al + 1j*f0.imag*be
        k1 = {}
        for t in ("C", "P"):
            cm, _ = sf.analyse(sf.read_dump(dumps[t][0])["fields"]["phi"], tr.n)
            k1[t] = float(np.abs(cm - cp).max()/np.abs(cp).max())
        jx = [rows[n] for n in rows if n.startswith("J_x")]
        good = worst <= a.factor and k1["C"] <= 1.0e-8
        ok = ok and good
        res[case] = dict(rows=rows, worst=worst, worst_name=worst_name, k1=k1, passed=good)
        print(f"{case}: K1 slice against the twin, card {k1['C']:.1e} processor {k1['P']:.1e} "
              f"(bound 1e-8); J_x over the one-draw scatter, last dump: card "
              f"{jx[-1]['card']:+.9f} processor {jx[-1]['proc']:+.9f} up {jx[-1]['up']:+.9f} "
              f"down {jx[-1]['down']:+.9f}; worst |card - P| over the rounding spread "
              f"{worst:.2f} ({worst_name}; bound {a.factor:g}): "
              f"{'PASS' if good else 'FAIL'}")
    json.dump(res, open(os.path.join(a.out, "nd_card.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    for i, (case, r) in enumerate(res.items()):
        v = np.array([x["ratio"] for x in r["rows"].values()])
        ax.semilogy(np.arange(v.size), np.maximum(v, 1e-3), ".", ms=4, label=case)
    ax.axhline(a.factor, color="k", lw=0.6)
    ax.set_xlabel("quantity (J_x of the dumps, columns of the last history records)")
    ax.set_ylabel("|card - processor| / rounding spread")
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_card.png"), dpi=150)
    print("VERDICT", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
