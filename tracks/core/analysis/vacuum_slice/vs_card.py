#!/usr/bin/env python3
"""Judging of the card check of core/vacuum-slice (card.list; JOURNAL-vacuum-slice.md
entry 5).

    vs_card.py OUT --card DIR --proc DIR [--list card.list] [--factor 10] [--card-prefix C_]

--card: the output directory of the card batch (one sub-directory C_<case> per line of
the list); --proc: the directory of vs_card_runs.py (P_, Pu_, Pd_, Poff_<case>).  The rule
of decision 0083 item 5, fixed before the card run: a quantity q that rounding moves holds
when  |q_card - q_P| <= factor max(|q_Pu - q_P|, |q_Pd - q_P|, |q_Poff - q_P|, floor).
Clauses per case:
  K1  the slice (dump of cycle 0): the largest difference over the cells of phi, Pi, chi,
      K and At_ij, each with the floor 1e-14 (chi and K are of order one; At_ij takes its
      rounding from them); yardstick Poff alone (a step change does not move a slice).
  K2  the solve (cases with slice_constraints = solved): the same number of corrections
      as on processors, rms H of the card's last iteration below 1e-11, and the part of M
      that is not removed within 1e-5 of the processors' (plus 1e-14).
  K3  the end of the run: every column of the last record of .sf.hst and .sf.con.hst,
      floor 1e-13 |q_P| + 1e-15.
The case without the option (C_F6n) is the control of the rule: K1 and K3 must hold there
too.  With --card DIR pointing at a processor directory and --card-prefix Poff_ the script
judges the contraction-off build in the card's place (a dry run of the rule).
Writes OUT/vs_card.json and OUT/fig_vs_card.{png,pdf}; prints one line per case and
clause and VERDICT.
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import figstyle as fs          # noqa: E402

FIELDS = ["phi", "Pi", "chi", "K", "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]
IT = re.compile(r"slice_constraints iteration (\d+): rms H (\S+)\s+rms M \(solvable part\) "
                r"(\S+)\s+rest (\S+)")


def dump0(d):
    f = sorted(glob.glob(os.path.join(d, "*.sf.*.dump")))
    return sf.read_dump(f[0])["fields"]


def last(d, pat):
    f = [x for x in glob.glob(os.path.join(d, pat)) if ".tens." not in x]
    if pat == "*.sf.hst":
        f = [x for x in f if not x.endswith(".con.hst")]
    return np.atleast_2d(np.loadtxt(f[0]))[-1]


def iterations(d):
    logs = glob.glob(os.path.join(d, "athena.log")) + glob.glob(os.path.join(d, "*.log")) \
        + glob.glob(os.path.join(d, "*.out"))
    rows = []
    for lg in logs:
        for line in open(lg, errors="replace"):
            m = IT.search(line)
            if m:
                rows.append((int(m.group(1)), float(m.group(2)), float(m.group(3)),
                             float(m.group(4))))
        if rows:
            break
    return rows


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
    names = [ln.split()[0][2:] for ln in open(a.list) if ln.strip() and not ln.startswith("#")]
    res, ok = [], True
    for nm in names:
        dc = os.path.join(a.card, a.card_prefix + nm)
        dp, du, dd, do = (os.path.join(a.proc, p + nm) for p in ("P_", "Pu_", "Pd_", "Poff_"))
        r = dict(case=nm, clauses={})
        # K1
        fc, fp, fo = dump0(dc), dump0(dp), dump0(do)
        k1, k1ok = {}, True
        for v in FIELDS:
            dq = float(np.abs(fc[v] - fp[v]).max())
            y = max(float(np.abs(fo[v] - fp[v]).max()), 1e-14)
            k1[v] = dict(d=dq, y=y, ratio=dq/y)
            k1ok = k1ok and dq <= a.factor*y
        r["clauses"]["K1"] = dict(hold=bool(k1ok), worst=max(q["ratio"] for q in k1.values()),
                                  fields=k1)
        # K2
        ic, ip = iterations(dc), iterations(dp)
        if ip:
            k2ok = (len(ic) == len(ip) and len(ic) > 0 and ic[-1][1] < 1e-11
                    and abs(ic[-1][3] - ip[-1][3]) <= 1e-5*abs(ip[-1][3]) + 1e-14)
            r["clauses"]["K2"] = dict(hold=bool(k2ok), corrections_card=len(ic) - 1,
                                      corrections_proc=len(ip) - 1,
                                      rms_h_card=ic[-1][1] if ic else None,
                                      rest_card=ic[-1][3] if ic else None, rest_proc=ip[-1][3])
        # K3
        k3, k3ok, worst = [], True, 0.0
        for pat, lab in (("*.sf.hst", "hst"), ("*.sf.con.hst", "con")):
            qc, qp, qu, qd, qo = (last(d, pat) for d in (dc, dp, du, dd, do))
            for i in range(len(qp)):
                dq = abs(qc[i] - qp[i])
                y = max(abs(qu[i] - qp[i]), abs(qd[i] - qp[i]), abs(qo[i] - qp[i]),
                        1e-13*abs(qp[i]) + 1e-15)
                k3.append(dict(q=f"{lab} column {i+1}", d=float(dq), y=float(y), ratio=float(dq/y)))
                worst = max(worst, dq/y)
                k3ok = k3ok and dq <= a.factor*y
        r["clauses"]["K3"] = dict(hold=bool(k3ok), worst=float(worst),
                                  failing=[q for q in k3 if q["d"] > a.factor*q["y"]], all=k3)
        for c, q in r["clauses"].items():
            ok = ok and q["hold"]
            print(nm, c, "HOLDS" if q["hold"] else "FAILS",
                  json.dumps({k: v for k, v in q.items() if k not in ("fields", "all", "hold")}))
        res.append(r)
    with open(os.path.join(a.out, "vs_card.json"), "w") as fp:
        json.dump(dict(cases=res, factor=a.factor, verdict="PASS" if ok else "FAIL"), fp, indent=1)

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.2, top=0.95, wspace=0.25)
    cols = fs.series_colors(max(2, len(res)))
    for r, c in zip(res, cols):
        f = r["clauses"]["K1"]["fields"]
        ax[0].semilogy(range(len(FIELDS)), [max(f[v]["ratio"], 1e-4) for v in FIELDS], "o",
                       color=c, label=r["case"])
        q = r["clauses"]["K3"]["all"]
        ax[1].semilogy(range(len(q)), [max(x["ratio"], 1e-4) for x in q], ".", color=c,
                       label=r["case"])
    for p in ax:
        p.axhline(a.factor, **fs.GUIDE)
        p.legend(fontsize=7, ncol=2)
    ax[0].set_xticks(range(len(FIELDS)))
    ax[0].set_xticklabels(FIELDS, rotation=90, fontsize=7)
    ax[0].set_ylabel("slice: D/Y (dashed: the bound)")
    ax[1].set_xlabel("column of the last records (.sf.hst, then .sf.con.hst)")
    ax[1].set_ylabel("end of the run: D/Y")
    fs.save(fig, os.path.join(a.out, "fig_vs_card"))
    print("VERDICT", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
