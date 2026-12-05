"""In-in tree-level bispectrum: the analytic sharp family (check) and Case I at the amplitudes of the program.

  python run_inin.py OUT [--cai] [--amps 1e-3,2e-3,...] [--nproc 16] [--quick]
Writes OUT/inin_cai.json, OUT/inin_<tag>.npz and OUT/inin_<tag>.json.
"""
import argparse
import itertools
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

import th2_lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
M1JSON = os.path.normpath(os.path.join(HERE, "..", "..", "m1", "results", "m1_build.json"))
TAGS = {1e-3: "1e-3", 2e-3: "2e-3", 5e-3: "5e-3", 1e-2: "1e-2", 1.5e-2: "1.5e-2", 2e-2: "2e-2"}
NLIST = [1, 1.414, 1.732, 2, 2.449, 2.828, 3.2, 3.6, 4, 4.5, 5, 5.66, 6.4, 7.2, 8, 9, 10, 11.3, 12.7, 14.3, 16, 18,
         20, 22.6, 25.4, 28.5, 32, 38, 45, 54, 64]
_BG = None
_IE = None


def _w(kap):
    return L.mode_w(_BG, kap, _IE)


def _pk(kap):
    return L.power_k(_BG, [kap], _IE)[0]


def _tri(arg):
    i, j, l, modes = arg
    return L.bispectrum(_BG, modes[0], modes[1], modes[2], _IE)


def cai(out, nproc):
    global _BG, _IE
    res = []
    for h in (-6.0, -20.0, -60.0, -200.0):
        bg = L.cai_bg(h, nlo=-8.0, nhi=8.5, dn=2.5e-5)
        ie = bg.idx(8.4)
        _BG, _IE = bg, ie
        ib = bg.ib[0]
        kaps = [0.1/bg.kah(1.0)[ib], 0.3/bg.kah(1.0)[ib]]
        with Pool(2) as p:
            ms = p.map(_w, kaps)
        row = dict(h=h, exact=2.5*h*h/(h - 6.0)**2)
        for nm, m in zip(("x0.1", "x0.3"), ms):
            b = L.bispectrum(bg, m, m, m, ie)
            row[nm] = dict(f=b["f"], f4=b["f4"], fb=b["fb"], feps=b["feps"], chk=m["chk"])
        b = L.bispectrum(bg, ms[0], ms[1], ms[1], ie)
        row["mixed"] = b["f"]
        res.append(row)
        print("cai", h, row["exact"], row["x0.1"]["f"], row["x0.3"]["f"], row["mixed"], flush=True)
    json.dump(res, open(os.path.join(out, "inin_cai.json"), "w"), indent=1)


def find_peak(bg, ie, pool):
    kk = np.exp(np.linspace(np.log(3.6), np.log(5.0), 15))
    pp = np.array(pool.map(_pk, kk))
    i = int(np.argmax(pp))
    c = np.polyfit(np.log(kk[i - 2:i + 3]), np.log(pp[i - 2:i + 3]), 2)
    lk = -c[1]/(2*c[0])
    return float(np.exp(lk)), float(np.exp(np.polyval(c, lk)))


def run_amp(pmax, out, nproc, quick=False):
    global _BG, _IE
    tag = TAGS[pmax]
    dn_usr = 2.6 + 0.29*np.log10(pmax)
    m1 = json.load(open(M1JSON)).get(tag)
    res = dict(pmax=pmax, tag=tag, delta_n=dn_usr)
    n0 = 7.2
    # --- normalisation: own v_cmb, compared with M1's
    bg = L.m1_bg(dn_usr, L.S.V_CMB, nlo=-18.0)
    ie = bg.idx(n0)
    _BG, _IE = bg, ie
    with Pool(nproc) as pool:
        kp, pp = find_peak(bg, ie, pool)
    v_cmb = L.S.V_CMB*pmax/pp
    res["v_cmb_own"] = v_cmb
    if m1 is not None:
        res["v_cmb_m1"] = m1["v_cmb"]
        res["kp_m1"] = m1["peak"]["k_over_kref"]
        v_use = m1["v_cmb"]
    else:
        v_use = v_cmb
    bg = L.m1_bg(dn_usr, v_use, nlo=-18.0)
    _BG, _IE = bg, ie
    pool = Pool(nproc)
    kp, pp = find_peak(bg, ie, pool)
    res.update(kp=kp, p_peak=pp, n0=n0, v_cmb_used=v_use)
    print(tag, "peak", kp, pp, "v_cmb own/m1", v_cmb, res.get("v_cmb_m1"), flush=True)
    # --- spectrum and tilt on a dense grid
    ks = np.exp(np.linspace(np.log(1e-5), np.log(70.0/4.0), 121 if not quick else 41))*kp
    pk = np.array(pool.map(_pk, ks))
    lnk, lnp = np.log(ks/kp), np.log(pk)
    ns1 = np.gradient(lnp, lnk)
    # --- the table on the box's wave numbers
    nlist = NLIST if not quick else [1, 2, 4, 8, 16, 32]
    kaps = [n*kp/4.0 for n in nlist]
    modes = pool.map(_w, kaps)
    res["mode_chk_max"] = float(max(m["chk"] for m in modes))
    tri = [(i, j, l) for i, j, l in itertools.combinations_with_replacement(range(len(nlist)), 3)
           if nlist[l] <= nlist[i] + nlist[j]*(1 + 1e-9)]
    args = [(i, j, l, (modes[i], modes[j], modes[l])) for i, j, l in tri]
    bs = pool.map(_tri, args, chunksize=8)
    keys = ("f", "f4", "fb", "fb_eps2", "fb_dot", "f1", "f2", "f3", "f5", "feps", "fbulk")
    tab = {k: np.array([b[k] for b in bs]) for k in keys}
    tri = np.array(tri)
    nl = np.array(nlist, float)
    # --- squeezed limit against the consistency relation
    sq = []
    for ks_ in ((0.01, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0) if not quick else (0.25, 1.0, 4.0)):
        for ratio in (10.0, 100.0, 1000.0, 1e4):
            kl = ks_/ratio
            if kl < 0.99e-5:
                continue
            ml, mS = pool.map(_w, [kl*kp, ks_*kp])
            b = L.bispectrum(bg, ml, mS, mS, ie)
            d = 0.02
            pS = np.array(pool.map(_pk, [ks_*kp*np.exp(-d), ks_*kp*np.exp(d)]))
            tilt = float(np.log(pS[1]/pS[0])/(2*d))
            sq.append(dict(kS=ks_, ratio=ratio, f=b["f"], f4=b["f4"], fb=b["fb"], feps=b["feps"], ns1=tilt,
                           cr=-5.0/12.0*tilt))
            print(tag, "squeezed", ks_, ratio, b["f"], -5.0/12.0*tilt, b["feps"], flush=True)
    res["squeezed"] = sq
    # --- slow-roll check far below the peak
    sr = []
    for kk in (1e-5, 1e-4, 1e-3):
        m = pool.map(_w, [kk*kp])[0]
        b = L.bispectrum(bg, m, m, m, ie)
        ix = int(np.argmin(np.abs(bg.kah(kk*kp) - 1.0)))
        sr.append(dict(k=kk, f=b["f"], feps=b["feps"], f4=b["f4"], fb=b["fb"],
                       maldacena=5.0/12.0*(bg.eps2[ix] + 11.0*bg.eps[ix]/3.0), eps=float(bg.eps[ix])))
        print(tag, "slow roll", kk, b["f"], sr[-1]["maldacena"], flush=True)
    res["slow_roll"] = sr
    # --- dependence on the evaluation time and on the damping (equilateral at k_p, folded (1,1,2) k_p/..)
    var = []
    for n0b in (6.0, 6.6, 7.8):
        _IE = bg.idx(n0b)
        pool.close()
        pool = Pool(nproc)
        mm = pool.map(_w, [kp/4.0, kp, 2.0*kp])
        b1 = L.bispectrum(bg, mm[1], mm[1], mm[1], _IE)
        b2 = L.bispectrum(bg, mm[0], mm[1], mm[1], _IE)
        b3 = L.bispectrum(bg, mm[1], mm[1], mm[2], _IE)
        var.append(dict(n0=n0b, eq=b1["f"], sq=b2["f"], fold=b3["f"]))
    _IE = ie
    pool.close()
    pool = Pool(nproc)
    mm = pool.map(_w, [kp/4.0, kp, 2.0*kp])
    for dl in (0.015, 0.03, 0.06):
        b1 = L.bispectrum(bg, mm[1], mm[1], mm[1], ie, delta=dl)
        b2 = L.bispectrum(bg, mm[0], mm[0], mm[0], ie, delta=dl)
        var.append(dict(delta=dl, eq=b1["f"], eq_feps=b1["feps"], eq_n1=b2["f"], eq_n1_feps=b2["feps"]))
    res["variations"] = var
    print(tag, "variations", var, flush=True)
    # --- time dependence: equilateral at k_p/4, k_p, 4 k_p
    times = np.arange(0.4, 7.21, 0.1) if not quick else np.arange(1.0, 7.21, 1.0)
    tk = [0.25, 1.0, 4.0]
    fw = pool.map(_fw, [kk*kp for kk in tk])
    targs = [(kk*kp, fw[i], float(t)) for i, kk in enumerate(tk) for t in times]
    tr = pool.map(_time_one, targs, chunksize=4)
    tdep = {k: np.array([r[k] for r in tr]).reshape(len(tk), len(times)) for k in ("f", "fbulk", "fb", "P")}
    pool.close()
    np.savez(os.path.join(out, f"inin_{tag}.npz"), nlist=nl, tri=tri, kp=kp, ks=ks/kp, pk=pk, ns1=ns1,
             times=times, tk=np.array(tk), **{"t_" + k: v for k, v in tdep.items()}, **tab,
             N=bg.N[::40], eps=bg.eps[::40], eta=bg.eta[::40], H=bg.H[::40], phi=bg.phi[::40], h_in=bg.h_in,
             pmodes=np.array([m["P"]*m["k"]**3/(2*np.pi**2) for m in modes]))
    # --- summary numbers
    def pick(a, b, c):
        ia, ib_, ic = sorted([nlist.index(a), nlist.index(b), nlist.index(c)])
        j = np.where((tri[:, 0] == ia) & (tri[:, 1] == ib_) & (tri[:, 2] == ic))[0][0]
        return {k: float(tab[k][j]) for k in keys}
    summ = {}
    for nm, t in (("eq_n1", (1, 1, 1)), ("eq_n2", (2, 2, 2)), ("eq_n4", (4, 4, 4)), ("eq_n8", (8, 8, 8)),
                  ("eq_n16", (16, 16, 16)), ("eq_n32", (32, 32, 32)), ("fold_n4", (2, 2, 4)), ("fold_n8", (4, 4, 8)),
                  ("fold_n16", (8, 8, 16)), ("fold_n32", (16, 16, 32)), ("sq_1_4_4", (1, 4, 4)),
                  ("sq_1_8_8", (1, 8, 8)), ("sq_1_16_16", (1, 16, 16)), ("sq_1_32_32", (1, 32, 32)),
                  ("sq_4_32_32", (4, 32, 32)), ("sq_2_4_4", (2, 4, 4))):
        if all(x in nlist for x in t):
            summ[nm] = pick(*t)
    res["summary"] = summ
    big = np.all(nl[tri] >= 8, axis=1)
    res["all_k_ge_2kp"] = dict(min=float(tab["f"][big].min()), max=float(tab["f"][big].max()),
                               mean=float(tab["f"][big].mean()), n=int(big.sum()))
    res["feps_abs_max_box"] = float(np.abs(tab["feps"]).max())
    res["tdep_peak"] = dict(fmax=float(tdep["f"][1].max()), n_at_max=float(times[int(np.argmax(tdep["f"][1]))]),
                            final=float(tdep["f"][1][-1]), bulk_abs_max_after_1p5=float(
                                np.abs(tdep["fbulk"][1][times > 1.5]).max()))
    json.dump(res, open(os.path.join(out, f"inin_{tag}.json"), "w"), indent=1)
    print(tag, "summary", json.dumps(res["summary"]["eq_n4"]), res["all_k_ge_2kp"], res["tdep_peak"], flush=True)


def _fw(kap):
    return L.mode_fwd(_BG, kap)


def _time_one(arg):
    kap, fw, t = arg
    ie = _BG.idx(t)
    i0, u, un = fw
    if ie <= i0 + 10:
        return dict(f=np.nan, fbulk=np.nan, fb=np.nan, P=np.nan)
    m = L.mode_w(_BG, kap, ie, fwd=(i0, u, un))
    b = L.bispectrum(_BG, m, m, m, ie)
    return dict(f=b["f"], fbulk=b["fbulk"], fb=b["fb"], P=m["P"]*m["k"]**3/(2*np.pi**2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--cai", action="store_true")
    ap.add_argument("--amps", default="")
    ap.add_argument("--nproc", type=int, default=16)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.cai:
        cai(a.out, a.nproc)
    for s in [x for x in a.amps.split(",") if x]:
        run_amp(float(s), a.out, a.nproc, a.quick)
