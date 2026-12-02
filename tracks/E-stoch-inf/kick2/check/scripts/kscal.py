#!/usr/bin/env python3
"""kick2/check part 3: the scalar kicks on a pair of signs (DERIVATION.md (2.1), (2.2), (3.2)-(3.5)).

    kscal.py --plus DIR --minus DIR --out DIR [--variant full|nosrc]

The even part of the momentum constraint of the pair, (M(+) + M(-))/2, is predicted from its value at t = 0 by
the constraint subsystem (3.2)-(3.5) driven by the even part of the kick source, which is computed at every
dump (one per cycle) from each member's own state and noise fields with the code's momentum operator:
  J_a = M_op[g, sA^TF/chi + g sK/3] + 8 pi sPi D_a phi,   J_H = (4/3) K sK - 2 At^ab sA^TF_ab - 16 pi Pi sPi,
sA = fa (delta I/3 - T), sK = fk I, sPi = fpi I (factors from the .modes header of the dump). Sources at the
stage midpoints by cubic interpolation in time between dumps. Background a(t), H(t) by the lockstep equations
(own RK4). Reads the dumps; writes kscal_<variant>.json.
"""
import argparse
import glob
import json
import math
import os
import re

import numpy as np

import k2lib as K
from kpred import VdV, DECK, CFL, L


def kick_factors(path):
    with open(path) as fh:
        for ln in fh:
            if ln.startswith("# kick factors"):
                v = [float(x) for x in re.findall(r"[-+]?\d\.\d+e[-+]\d+", ln)]
                return v[0], v[1], v[2]
    raise ValueError("no kick factors in " + path)


NAMES = ["phi", "Pi", "chi", "K", "H", "Mx", "My", "Mz", "gxx", "gxy", "gxz", "gyy", "gyz", "gzz",
         "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz", "noise0", "noise1", "noise2", "noise3", "noise4", "noise5"]


def sym(f, pre):
    T = np.empty((3, 3) + f[pre + "xx"].shape)
    for (a, b), nm in zip(K.COMP, ["xx", "xy", "xz", "yy", "yz", "zz"]):
        T[a, b] = T[b, a] = f[pre + nm]
    return T


def sources(f, fac, dx):
    fpi, fk, fa = fac
    gt = sym(f, "g")
    A = sym(f, "A")
    chi = f["chi"]
    I = f["noise0"]
    T = np.empty_like(gt)
    for (a, b), nm in zip([(0, 0), (0, 1), (0, 2), (1, 1), (1, 2)], ["noise1", "noise2", "noise3", "noise4", "noise5"]):
        T[a, b] = T[b, a] = f[nm]
    T[2, 2] = I - T[0, 0] - T[1, 1]
    sA = fa * (np.eye(3)[:, :, None, None, None] * I / 3.0 - T)
    sA = K.trace_free(sA, gt)
    sK = fk * I
    sPi = fpi * I
    g = gt / chi
    dK = sA / chi + g * sK / 3.0
    J = K.momentum_lin(g, dK, dx)
    for a in range(3):
        J[a] = J[a] + 8.0 * math.pi * sPi * K.D1(f["phi"], a, dx)
    gi = K.inv3(gt)
    JH = (4.0 / 3.0) * f["K"] * sK - 2.0 * np.einsum("ac...,bd...,ab...,cd...->...", gi, gi, A, sA) \
        - 16.0 * math.pi * f["Pi"] * sPi
    return J, JH


def bg_rhs(y):
    phi, pi, lna = y
    V, dV = VdV(phi)
    H = math.sqrt(8.0 * math.pi / 3.0 * (0.5 * pi * pi + V))
    return np.array([pi, -3.0 * H * pi - dV, H]), H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plus", required=True)
    ap.add_argument("--minus", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--variant", default="full", choices=["full", "nosrc", "nocoup"])
    ap.add_argument("--cmp-plus", help="nosrc only: compare with the even M of this pair (same slice; any dump cadence)")
    ap.add_argument("--cmp-minus")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dp = {K.read_dump(p, want=[])[1]: p for p in sorted(glob.glob(os.path.join(a.plus, "*.sf.*.dump")))}
    dm = {K.read_dump(p, want=[])[1]: p for p in sorted(glob.glob(os.path.join(a.minus, "*.sf.*.dump")))}
    cyc = sorted(set(dp) & set(dm))
    assert cyc == list(range(len(cyc))), "need a dump at every cycle"
    meas, SMk, SHk, times = {}, [], [], []
    N = None
    # kick factors of the background at every cycle (own RK4 of the lockstep background at the run's step)
    N0 = K.read_dump(dp[0], want=["phi"])[2]["phi"].shape[0]
    dt0 = CFL * L / N0
    yb = np.array([DECK["phi0"], DECK["pi0"], 0.0])
    facs = []
    for c in cyc:
        _, Hb = bg_rhs(yb)
        e1 = 4.0 * math.pi * yb[1] ** 2 / Hb ** 2
        facs.append((yb[1] / Hb, -e1, e1))
        k1 = bg_rhs(yb)[0]
        k2 = bg_rhs(yb + 0.5 * dt0 * k1)[0]
        k3 = bg_rhs(yb + 0.5 * dt0 * k2)[0]
        k4 = bg_rhs(yb + dt0 * k3)[0]
        yb = yb + dt0 / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
    print("kick factors at t=0: own", facs[0], "header", kick_factors(dp[0].replace(".dump", ".modes")))
    for c in cyc:
        tp, _, fp = K.read_dump(dp[c], want=NAMES)
        tm, _, fm = K.read_dump(dm[c], want=NAMES)
        N = fp["phi"].shape[0]
        dx = L / N
        Mev = 0.5 * (np.array([fp["Mx"], fp["My"], fp["Mz"]]) + np.array([fm["Mx"], fm["My"], fm["Mz"]]))
        Hev = 0.5 * (fp["H"] + fm["H"])
        meas[c] = (tp, Mev, Hev)
        times.append(tp)
        if a.variant == "nosrc":
            continue
        Jp, JHp = sources(fp, facs[c], dx)
        Jm, JHm = sources(fm, facs[c], dx)
        J = 0.5 * (Jp + Jm)
        JH = 0.5 * (JHp + JHm)
        SMk.append(np.array([np.fft.fftn(J[i]) for i in range(3)]))
        SHk.append(np.fft.fftn(JH))
    dx = L / N
    dt = CFL * dx
    f = np.fft.fftfreq(N, 1.0 / N)
    q1 = K.sym1(f, N) / dx
    q = np.array(np.meshgrid(q1, q1, q1, indexing="ij"))
    q2 = (q ** 2).sum(0)

    def src(s):
        """source at fractional cycle s (cubic Lagrange through the nearest four dumps)"""
        if a.variant == "nosrc":
            return 0.0, 0.0
        n = len(SMk)
        i0 = int(math.floor(s))
        if abs(s - i0) < 1e-12:
            return SMk[i0], SHk[i0]
        lo = min(max(i0 - 1, 0), n - 4)
        nodes = list(range(lo, lo + 4))
        w = [np.prod([(s - m) / (k - m) for m in nodes if m != k]) for k in nodes]
        return sum(wk * SMk[k] for wk, k in zip(w, nodes)), sum(wk * SHk[k] for wk, k in zip(w, nodes))

    t0, M0, H0 = meas[0]
    Y = dict(Mk=np.array([np.fft.fftn(M0[i]) for i in range(3)]), Hk=np.fft.fftn(H0),
             Th=np.zeros((N,) * 3, complex), Zk=np.zeros((3,) + (N,) * 3, complex),
             bg=np.array([DECK["phi0"], DECK["pi0"], 0.0]))

    def rhs(s, Y):
        dbg, Hb = bg_rhs(Y["bg"])
        ia2 = math.exp(-2.0 * Y["bg"][2])
        SM, SH = src(s)
        qM = (q * Y["Mk"]).sum(0)
        F = dict(bg=dbg)
        if a.variant == "nocoup":
            F["Th"] = np.zeros_like(Y["Th"])
            F["Zk"] = np.zeros_like(Y["Zk"])
            F["Hk"] = -6.0 * Hb * Y["Hk"] - 2.0 * ia2 * 1j * qM + SH
            F["Mk"] = -3.0 * Hb * Y["Mk"] - 0.5j * q * Y["Hk"][None] + SM
            return F
        qZ = (q * Y["Zk"]).sum(0)
        F["Th"] = 0.5 * Y["Hk"] + ia2 * 1j * qZ
        F["Zk"] = Y["Mk"] + 1j * q * Y["Th"][None]
        F["Hk"] = -6.0 * Hb * Y["Hk"] - 2.0 * ia2 * 1j * qM - 8.0 * Hb * ia2 * 1j * qZ + SH
        F["Mk"] = -3.0 * Hb * Y["Mk"] - 0.5j * q * Y["Hk"][None] - ia2 * (q2[None] * Y["Zk"] - q * qZ[None]) + SM
        return F

    def add(Y, F, c):
        return {k: Y[k] + c * F[k] for k in Y}

    res = dict(variant=a.variant, plus=a.plus, minus=a.minus, dt=dt, rows=[])
    if a.cmp_plus:
        assert a.variant == "nosrc"
        cp = {K.read_dump(p, want=[])[1]: p for p in sorted(glob.glob(os.path.join(a.cmp_plus, "*.sf.*.dump")))}
        cm = {K.read_dump(p, want=[])[1]: p for p in sorted(glob.glob(os.path.join(a.cmp_minus, "*.sf.*.dump")))}
        meas = {}
        for c in sorted(set(cp) & set(cm)):
            tp, _, fp = K.read_dump(cp[c], want=["Mx", "My", "Mz", "H"])
            _, _, fm = K.read_dump(cm[c], want=["Mx", "My", "Mz", "H"])
            meas[c] = (tp, 0.5 * (np.array([fp["Mx"], fp["My"], fp["Mz"]]) + np.array([fm["Mx"], fm["My"], fm["Mz"]])),
                       0.5 * (fp["H"] + fm["H"]))
        res["cmp"] = [a.cmp_plus, a.cmp_minus]
        cyc = list(range(max(meas) + 1))
    for c in cyc:
        if c > 0:
            s = c - 1
            k1 = rhs(s, Y)
            k2 = rhs(s + 0.5, add(Y, k1, 0.5 * dt))
            k3 = rhs(s + 0.5, add(Y, k2, 0.5 * dt))
            k4 = rhs(s + 1.0, add(Y, k3, dt))
            Y = {k: Y[k] + dt / 6.0 * (k1[k] + 2 * k2[k] + 2 * k3[k] + k4[k]) for k in Y}
        if c not in meas:
            continue
        tm, Mm, Hm = meas[c]
        Mp = np.array([np.fft.ifftn(Y["Mk"][i]).real for i in range(3)])
        Mm0 = Mm - Mm.mean(axis=(1, 2, 3), keepdims=True)
        Mp0 = Mp - Mp.mean(axis=(1, 2, 3), keepdims=True)
        row = dict(cycle=c, time=tm, rms_meas=K.rms(Mm), rms_pred=K.rms(Mp), corr=K.corr(Mp, Mm),
                   rms_ratio=K.rms(Mp) / K.rms(Mm), corr_nomean=K.corr(Mp0, Mm0),
                   rms_ratio_nomean=K.rms(Mp0) / K.rms(Mm0), rel_err_nomean=K.rms(Mp0 - Mm0) / K.rms(Mm0),
                   mean_meas=[float(v) for v in Mm.mean(axis=(1, 2, 3))],
                   mean_pred=[float(v) for v in Mp.mean(axis=(1, 2, 3))])
        res["rows"].append(row)
        print("c=%2d t=%.4f corr=%.5f ratio=%.4f | no mean: corr=%.5f ratio=%.4f err=%.4f" % (
            c, tm, row["corr"], row["rms_ratio"], row["corr_nomean"], row["rms_ratio_nomean"],
            row["rel_err_nomean"]), flush=True)
    tag = a.variant + ("_cmp" if a.cmp_plus else "")
    json.dump(res, open(os.path.join(a.out, "kscal_%s.json" % tag), "w"), indent=1)


if __name__ == "__main__":
    main()
