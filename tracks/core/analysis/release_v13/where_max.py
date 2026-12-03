#!/usr/bin/env python3
"""Where the K3(ii) maxima sit: cycle of the largest |x - x_base|/|x_base| of rms(H) (col 14 of
.sf.con.hst) for the card (q0156) and the contraction-off run, C_BP and C_BM; the first three
cycles printed. Reads closed runs only.  usage: where_max.py <out> CARD OFF PROC"""
import glob, json, os, sys
out, card, off, proc = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
def rec(d):
    f = glob.glob(os.path.join(d, "*.sf.con.hst"))[0]; r = {}
    for l in open(f):
        if l.startswith("#") or not l.strip(): continue
        t = l.split(); r[int(t[1])] = float(t[13])
    return r
res = {}
for lab, base in (("C_BP", "BP"), ("C_BM", "BM")):
    b = rec(os.path.join(proc, base))
    for nm, d in (("card", card), ("off", off)):
        x = rec(os.path.join(d, lab)); cyc = sorted(set(x) & set(b))
        rel = {k: abs(x[k] - b[k])/abs(b[k]) for k in cyc}
        kmax = max(rel, key=rel.get)
        res[f"{lab} {nm}"] = dict(argmax_cycle=kmax, max=rel[kmax], first=[rel[k] for k in cyc[:3]])
        print(lab, nm, "max at cycle", kmax, "%.3e" % rel[kmax], "first three", ["%.2e" % rel[k] for k in cyc[:3]])
json.dump(res, open(os.path.join(out, "where_max.json"), "w"), indent=1)
