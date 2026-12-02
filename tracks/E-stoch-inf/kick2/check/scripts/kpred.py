#!/usr/bin/env python3
"""Predict the momentum-constraint field of a tensor-only run (U32TO) from the mode file, the keys and the
deck alone, and compare it with the dumps (kick2/check part 2; DERIVATION.md sections 2, 3).

    kpred.py --run DIR --out DIR [--tend 5.5] [--variant full|nosrc|nocoup|formula]

full     sources (2.3)-(2.4) as the code's finite differences of the synthesized fields (momentum_lin),
         propagation (3.2)-(3.5)
formula  sources by the second-order formula (2.3) with first differences (test of the derivation)
nosrc    no kick source after t = 0 (control i)
nocoup   no Theta / Z coupling (pure ADM propagation, control ii)

Everything the prediction uses: deck usr_tensor.athinput values (potential, phi0, pi0, window s = 5,
sigma = 1, cfl 0.25, 32^3, nmax2 64, seed), the tensor mode file. The dumps are read only to compare.
"""
import argparse
import glob
import json
import math
import os
import time as _time

import numpy as np

import k2lib as K

L = 2.0 * math.pi
SEED = 20261115
DECK = dict(lam=5.33317648526340374e+05, vev=3.94952857597418439e-02,
            phi0=-1.64328188347202975e-01, pi0=3.23658652791244811e-02)
S_SHARP, SIGMA, CFL = 5.0, 1.0, 0.25
TRK = K.TRK
MODEFILE = os.path.join(TRK, "tensor", "spec", "modes", "modes_tensor_usr_n64.txt")


def VdV(f):
    lam, v = DECK["lam"], DECK["vev"]
    s2 = math.sqrt(2.0)
    g = lam * v ** 4 * (3 * f ** 4 + 2 * s2 * f ** 3 * v + 6 * f * f * v * v)
    dg = lam * v ** 4 * (12 * f ** 3 + 6 * s2 * f * f * v + 12 * f * v * v)
    d = 3.0 * (3 * f * f + 2 * v * v) ** 2
    dd = 3.0 * 2 * (3 * f * f + 2 * v * v) * 6 * f
    return g / d, (dg * d - g * dd) / (d * d)


class Model:
    def __init__(self, N, nmax2, variant, scale=1.0):
        self.N, self.dx = N, L / N
        self.variant = variant
        self.modes = K.hemisphere(nmax2)
        nm = np.array(self.modes)
        n2 = (nm * nm).sum(1)
        self.shells = sorted(set(int(v) for v in n2))
        sidx = {s: i for i, s in enumerate(self.shells)}
        self.mshell = np.array([sidx[int(v)] for v in n2])
        self.kshell = np.sqrt(np.array(self.shells, float))       # k = |n| (L = 2 pi)
        self.kap2 = (K.sym2(nm[:, 0], N) + K.sym2(nm[:, 1], N) + K.sym2(nm[:, 2], N)) / self.dx ** 2
        rows = np.loadtxt(MODEFILE, comments="#", ndmin=2)
        mf = {int(round(r[0])): (r[1] + 1j * r[2], r[3] + 1j * r[4]) for r in rows}
        self.r0 = np.array([mf[s][0] for s in self.shells]) * scale
        self.rd0 = np.array([mf[s][1] for s in self.shells]) * scale
        self.P = K.tensor_pols(self.modes, N, SEED)
        self.syn = K.Synth(self.modes, N, L)
        f = np.fft.fftfreq(N, 1.0 / N)
        q1 = K.sym1(f, N) / self.dx
        self.q = np.array(np.meshgrid(q1, q1, q1, indexing="ij"))
        self.q2 = (self.q ** 2).sum(0)

    def bg(self, Y):
        phi, pi, lna = Y["bg"]
        V, dV = VdV(phi)
        H = math.sqrt(8.0 * math.pi / 3.0 * (0.5 * pi * pi + V))
        e1 = 4.0 * math.pi * pi * pi / (H * H)
        e2 = 6.0 + 2.0 * dV / (H * pi) - 2.0 * e1
        return dict(phi=phi, pi=pi, a=math.exp(lna), H=H, e1=e1, e2=e2, dV=dV)

    def window(self, b):
        x = S_SHARP * np.log(SIGMA * b["a"] * b["H"] / self.kshell)
        ch = np.cosh(x)
        sech2 = 1.0 / (ch * ch)
        W = 0.5 * (1.0 + np.tanh(x))
        dl = b["H"] * (1.0 - b["e1"])
        d2l = b["H"] ** 2 * b["e1"] * (b["e2"] - 1.0 + b["e1"])
        w1 = 0.5 * S_SHARP * sech2 * dl
        w2 = 0.5 * sech2 * (S_SHARP * d2l - 2.0 * S_SHARP ** 2 * np.tanh(x) * dl * dl)
        return W, w1, w2

    def initial(self):
        Y = dict(bg=np.array([DECK["phi0"], DECK["pi0"], 0.0]), r=self.r0.copy(), rd=self.rd0.copy())
        b = self.bg(Y)
        W, w1, w2 = self.window(b)
        s = self.mshell
        Y["u"] = (W * self.r0)[s]
        Y["ud"] = (w1 * self.r0 + W * self.rd0)[s]
        # residual of the slice (code: gt = (delta + H) det^-1/3, At = -(1/2) B trace-free w.r.t. gt, chi = 1)
        h = self.syn.tensor(Y["u"], self.P)
        B = self.syn.tensor(Y["ud"], self.P)
        g = K.norm_det(np.eye(3)[:, :, None, None, None] + h)
        A = K.trace_free(-0.5 * B, g)
        M0 = K.momentum_lin(g, A, self.dx)
        gi = K.inv3(g)
        AA = np.einsum("ac...,bd...,ab...,cd...->...", gi, gi, A, A)
        H0 = K.ricci_scalar(g, self.dx) - AA
        Y["Hk"] = np.fft.fftn(H0)
        Y["Mk"] = np.array([np.fft.fftn(M0[i]) for i in range(3)])
        Y["Th"] = np.zeros_like(Y["Hk"])
        Y["Zk"] = np.zeros_like(Y["Mk"])
        self.slice = dict(M0=M0, H0=H0, h=h, A=A)
        return Y

    def first_order(self, Y, b, S=None):
        h = self.syn.tensor(Y["u"], self.P)
        A = -0.5 * self.syn.tensor(Y["ud"], self.P)
        T = self.syn.tensor(S, self.P) if S is not None else None
        return h, A, T

    def rhs(self, t, Y):
        b = self.bg(Y)
        H, a = b["H"], b["a"]
        F = {}
        F["bg"] = np.array([b["pi"], -3.0 * H * b["pi"] - b["dV"], H])
        F["r"] = Y["rd"]
        F["rd"] = -3.0 * H * Y["rd"] - (self.kshell ** 2 / a ** 2) * Y["r"]
        W, w1, w2 = self.window(b)
        Ss = Y["r"] * w2 + (2.0 * Y["rd"] + 3.0 * H * Y["r"]) * w1
        Sn = Ss[self.mshell]
        F["u"] = Y["ud"]
        F["ud"] = -3.0 * H * Y["ud"] - (self.kap2 / a ** 2) * Y["u"] + Sn
        ia2 = 1.0 / (a * a)
        if self.variant == "nosrc":
            SMk = np.zeros_like(Y["Mk"])
            SHk = np.zeros_like(Y["Hk"])
        else:
            h, A, T = self.first_order(Y, b, Sn)
            gt = K.norm_det(np.eye(3)[:, :, None, None, None] + h)
            kap = K.trace_free(-0.5 * T, gt)               # At-kick rate after AlgConstr (alpha = 1)
            if self.variant == "formula":
                dx = self.dx
                SM = np.zeros((3,) + h.shape[2:])
                hT = np.einsum("jk...,ki...->ji...", h, T)
                trhT = np.einsum("kl...,kl...->...", h, T)
                for i in range(3):
                    SM[i] = (0.5 * sum(K.D1(hT[j, i], j, dx) for j in range(3)) - K.D1(trhT, i, dx) / 6.0
                             + 0.25 * np.einsum("jk...,jk...->...", T, np.array(
                                 [[K.D1(h[j, k], i, dx) for k in range(3)] for j in range(3)])))
                SH = np.einsum("ij...,ij...->...", A, T)
            else:
                SM = K.momentum_lin(a * a * gt, a * a * kap, self.dx)
                gi = K.inv3(gt)
                SH = -2.0 * np.einsum("ac...,bd...,ab...,cd...->...", gi, gi, A, kap)
            SMk = np.array([np.fft.fftn(SM[i]) for i in range(3)])
            SHk = np.fft.fftn(SH)
        q = self.q
        qM = (q * Y["Mk"]).sum(0)
        if self.variant == "nocoup":
            F["Th"] = np.zeros_like(Y["Th"])
            F["Zk"] = np.zeros_like(Y["Zk"])
            F["Hk"] = -6.0 * H * Y["Hk"] - 2.0 * ia2 * 1j * qM + SHk
            F["Mk"] = -3.0 * H * Y["Mk"] - 0.5j * q * Y["Hk"][None] + SMk
        else:
            qZ = (q * Y["Zk"]).sum(0)
            F["Th"] = 0.5 * Y["Hk"] + ia2 * 1j * qZ
            F["Zk"] = Y["Mk"] + 1j * q * Y["Th"][None]
            F["Hk"] = -6.0 * H * Y["Hk"] - 2.0 * ia2 * 1j * qM - 8.0 * H * ia2 * 1j * qZ + SHk
            F["Mk"] = (-3.0 * H * Y["Mk"] - 0.5j * q * Y["Hk"][None]
                       - ia2 * (self.q2[None] * Y["Zk"] - q * qZ[None]) + SMk)
        return F


def rk4(model, t, Y, dt):
    def add(Y, F, c):
        return {k: Y[k] + c * F[k] for k in Y}
    k1 = model.rhs(t, Y)
    k2 = model.rhs(t + 0.5 * dt, add(Y, k1, 0.5 * dt))
    k3 = model.rhs(t + 0.5 * dt, add(Y, k2, 0.5 * dt))
    k4 = model.rhs(t + dt, add(Y, k3, dt))
    return {k: Y[k] + dt / 6.0 * (k1[k] + 2 * k2[k] + 2 * k3[k] + k4[k]) for k in Y}


def split_TL(Mx, q, q2):
    """transverse and longitudinal parts (stencil wave vector) of a real vector field"""
    Mk = np.array([np.fft.fftn(c) for c in Mx])
    qq = np.where(q2 > 0, q2, 1.0)
    lon = q * ((q * Mk).sum(0) / qq)[None]
    lon[:, q2 == 0] = 0.0
    tra = Mk - lon
    tra[:, q2 == 0] = Mk[:, q2 == 0]          # box mean (and Nyquist zero-symbol modes) counted transverse
    return np.array([np.fft.ifftn(c).real for c in tra]), np.array([np.fft.ifftn(c).real for c in lon])


def compare(pred, meas, model):
    out = {}
    out["rms_meas"] = K.rms(meas)
    out["rms_pred"] = K.rms(pred)
    out["rms_ratio"] = out["rms_pred"] / out["rms_meas"]
    out["corr"] = K.corr(pred, meas)
    out["corr_centred"] = K.corr(pred, meas, True)
    out["corr_comp"] = [K.corr(pred[i], meas[i]) for i in range(3)]
    out["rel_err"] = K.rms(pred - meas) / out["rms_meas"]
    out["mean_meas"] = [float(meas[i].mean()) for i in range(3)]
    out["mean_pred"] = [float(pred[i].mean()) for i in range(3)]
    pT, pL = split_TL(pred, model.q, model.q2)
    mT, mL = split_TL(meas, model.q, model.q2)
    out["corr_T"], out["corr_L"] = K.corr(pT, mT), K.corr(pL, mL)
    out["rms_ratio_T"], out["rms_ratio_L"] = K.rms(pT) / K.rms(mT), K.rms(pL) / max(K.rms(mL), 1e-300)
    out["rms_T_meas"], out["rms_L_meas"] = K.rms(mT), K.rms(mL)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--variant", default="full", choices=["full", "nosrc", "nocoup", "formula"])
    ap.add_argument("--tend", type=float, default=5.5)
    ap.add_argument("--N", type=int, default=32)
    ap.add_argument("--nmax2", type=int, default=64)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0w = _time.time()
    model = Model(a.N, a.nmax2, a.variant)
    dt = CFL * model.dx
    dumps = sorted(glob.glob(os.path.join(a.run, "*.sf.*.dump")))
    targets = []
    for p in dumps:
        tm, cyc, _ = K.read_dump(p, want=[])
        if tm <= a.tend + 1e-9:
            targets.append((cyc, tm, p))
    Y = model.initial()
    res = dict(variant=a.variant, run=a.run, N=a.N, nmax2=a.nmax2, dt=dt, nmodes=len(model.modes),
               nshell=len(model.shells), dumps=[])
    cyc = 0
    t = 0.0
    for (c_t, tm, p) in targets:
        while cyc < c_t:
            Y = rk4(model, t, Y, dt)
            cyc += 1
            t = cyc * dt
        _, _, f = K.read_dump(p, want=["Mx", "My", "Mz", "H", "gxx", "gxy", "gxz", "gyy", "gyz", "gzz",
                                        "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"])
        meas = np.array([f["Mx"], f["My"], f["Mz"]])
        pred = np.array([np.fft.ifftn(Y["Mk"][i]).real for i in range(3)])
        Hp = np.fft.ifftn(Y["Hk"]).real
        d = compare(pred, meas, model)
        d.update(time=tm, cycle=c_t, t_model=t, dump=os.path.basename(p))
        d["H_corr"] = K.corr(Hp, f["H"])
        d["H_corr_centred"] = K.corr(Hp, f["H"], True)
        d["H_rms_ratio"] = K.rms(Hp - Hp.mean()) / K.rms(f["H"] - f["H"].mean())
        d["H_mean_meas"], d["H_mean_pred"] = float(f["H"].mean()), float(Hp.mean())
        # first-order fields against the dump (a check of the synthesis, not an input)
        b = model.bg(Y)
        h, A, _ = model.first_order(Y, b)
        names = ["xx", "xy", "xz", "yy", "yz", "zz"]
        hm = np.array([f["g" + n] - (1.0 if n[0] == n[1] else 0.0) for n in names])
        hp = np.array([h[i, j] for (i, j) in K.COMP])
        Am = np.array([f["A" + n] for n in names])
        Ap = np.array([A[i, j] for (i, j) in K.COMP])
        d["h_relerr"] = K.rms(hp - hm) / K.rms(hm)
        d["A_relerr"] = K.rms(Ap - Am) / K.rms(Am)
        d["a"], d["Hub"] = b["a"], b["H"]
        res["dumps"].append(d)
        np.save(os.path.join(a.out, "Mpred_%s_c%05d.npy" % (a.variant, c_t)), pred)
        print("t=%.4f corr=%.6f centred=%.6f rms_ratio=%.4f relerr=%.4f T %.4f L %.4f | H corr %.4f | h %.2e A %.2e"
              % (tm, d["corr"], d["corr_centred"], d["rms_ratio"], d["rel_err"], d["corr_T"], d["corr_L"],
                 d["H_corr_centred"], d["h_relerr"], d["A_relerr"]), flush=True)
    res["wall_s"] = _time.time() - t0w
    json.dump(res, open(os.path.join(a.out, "kpred_%s.json" % a.variant), "w"), indent=1)


if __name__ == "__main__":
    main()
