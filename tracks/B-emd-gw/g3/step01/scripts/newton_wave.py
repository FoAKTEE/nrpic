#!/usr/bin/env python3
"""R_rel^{N,wave} of scope/SCOPE_G3.md A3: the Newtonian source sequence of the 128^3 pair
(newton_s014 B-20261124-172958-fc4a2cf, newton_s028 B-20261124-172958-73b0662), taken through
the population code's own near-field source (population/scripts/analyze.py TTBox.source:
F = a S^TT, quasi-static strain h_qs = F/(a k^2), ng = 64 mesh, band 1 <= rint(|k|/k_f) <= 8,
Nyquist planes out), is propagated per mode and component by the linear tensor equation of the
matter era in conformal time tau = t + 2 (a = tau^2/4, a'/a = 2/tau):

    h'' + (4/tau) h' + k^2 h = k^2 h_qs(tau),   h = h' = 0 at tau0 = 2 (conformally flat data),

with h_qs linear in tau between snapshots (RK4, step <= 0.1/k_max). Band power of h and of h_qs
at the epochs; R = sqrt(P_028(a)/P_014(2a))/4 - 1 for both. Check: a constant source on one
shell-1 mode against the closed form 1 + c1 j1(x)/x + c2 y1(x)/x (check_b123.hlin_exact).
Predictions: ../JOURNAL.md, entry 2026-12-01 05:00.

    python3 newton_wave.py OUTDIR [--np 3] [--stride 1] [--s014 DIR --s028 DIR]

--s014/--s028 (batch 77): another pair of member directories in place of the seed-1 128^3 pair
(the PM leg B-20261203-030147-148a354, 64^3 force mesh); everything else unchanged.
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from scipy.special import spherical_jn, spherical_yn

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402
import analyze as an                 # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
MEMBERS = {"s014": (f"{S}/B-20261124-172958-fc4a2cf/newton_s014", 21.2),
           "s028": (f"{S}/B-20261124-172958-73b0662/newton_s028", 14.5)}
L, NG, NB = 8.0, 64, 8
KF = 2*np.pi/L
EPOCHS = (4.0, 8.0, 16.0, 25.0, 32.0, 49.0, 66.0)
COMP = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))
MULT = np.array([1.0 if i == j else 2.0 for i, j in COMP])

_BOX = None


def box():
    global _BOX
    if _BOX is None:
        _BOX = an.TTBox(NG, L)
    return _BOX


def band_mask(b):
    nk = np.rint(b.kk/KF).astype(int)
    return b.ok & (nk >= 1) & (nk <= NB)


def snap_job(fn):
    b = box()
    t, _, x, p, m, tag = an.read_snapshot(fn)
    a = float((1 + t/2)**2)
    F = b.source(x, p, m, a)
    msk = band_mask(b)
    h = np.stack([(F[c]/(a*b.k2s))[msk] for c in COMP], axis=1)      # (modes, 6) complex
    return float(t), h


def rk4(tau_s, H, k, tau_out):
    """Integrate per mode/component; H: (nsnap, modes, 6) quasi-static strain at tau_s."""
    k2 = (k**2)[:, None]
    hmax = 0.1/float(k.max())

    def src(tau):
        i = int(np.clip(np.searchsorted(tau_s, tau) - 1, 0, len(tau_s) - 2))
        w = (tau - tau_s[i])/(tau_s[i + 1] - tau_s[i])
        return (1 - w)*H[i] + w*H[i + 1]

    def f(tau, y, v):
        return v, k2*src(tau) - k2*y - (4.0/tau)*v
    y = np.zeros(H.shape[1:], complex)
    v = np.zeros_like(y)
    out, tau = {}, 2.0
    # segment by segment, so that every output time is a step boundary (the first version took
    # the first step boundary after each target: an error of up to one step times h', W0 = 0.012)
    for target in sorted(tau_out):
        n = max(1, int(np.ceil((target - tau)/hmax)))
        dt = (target - tau)/n
        for _ in range(n):
            a1, b1 = f(tau, y, v)
            a2, b2 = f(tau + dt/2, y + dt/2*a1, v + dt/2*b1)
            a3, b3 = f(tau + dt/2, y + dt/2*a2, v + dt/2*b2)
            a4, b4 = f(tau + dt, y + dt*a3, v + dt*b3)
            y = y + dt/6*(a1 + 2*a2 + 2*a3 + a4)
            v = v + dt/6*(b1 + 2*b2 + 2*b3 + b4)
            tau += dt
        out[target] = y.copy()
    return out


def hlin_exact(k, tau):
    x0 = 2*k
    f1 = lambda x: spherical_jn(1, x)/x
    f2 = lambda x: spherical_yn(1, x)/x
    d1 = lambda x: (spherical_jn(1, x, derivative=True) - spherical_jn(1, x)/x)/x
    d2 = lambda x: (spherical_yn(1, x, derivative=True) - spherical_yn(1, x)/x)/x
    M = np.array([[f1(x0), f2(x0)], [d1(x0), d2(x0)]])
    c = np.linalg.solve(M, [-1.0, 0.0])
    x = k*np.asarray(tau)
    return 1 + c[0]*f1(x) + c[1]*f2(x)


def power(h, w):
    return float((w[:, None]*MULT[None, :]*np.abs(h)**2).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=3)
    ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--s014", default=None)
    ap.add_argument("--s028", default=None)
    args = ap.parse_args()
    if args.s014:
        MEMBERS["s014"] = (args.s014, MEMBERS["s014"][1])
    if args.s028:
        MEMBERS["s028"] = (args.s028, MEMBERS["s028"][1])
    print("members:", MEMBERS, flush=True)
    os.makedirs(args.out, exist_ok=True)
    b = box()
    msk = band_mask(b)
    k = b.kk[msk]
    w = b.w[msk]
    # closed-form check of the integrator (constant source, shell-1 mode)
    kc = np.array([KF])
    taus = [2*np.sqrt(e) for e in (4.0, 16.0, 66.0)]
    Hc = np.ones((2, 1, 1), complex)
    yc = rk4(np.array([2.0, 30.0]), Hc, kc, taus)
    check = max(abs(yc[t][0, 0].real - hlin_exact(KF, t)) for t in taus)
    print("integrator vs closed form", check, flush=True)

    res = {"check_rk4_vs_closed_form": float(check), "members": {}, "epochs": [],
           "member_dirs": {k: v[0] for k, v in MEMBERS.items()}}
    seq = {}
    for name, (d, tmax) in MEMBERS.items():
        files = []
        for fn in an.snapshots(d)[::args.stride]:
            with open(fn, "rb") as fh:             # NRPSNAP1 magic, then float64 t
                head = fh.read(16)
            assert head[:8] == b"NRPSNAP1", fn
            if np.frombuffer(head[8:16], np.float64)[0] <= tmax:
                files.append(fn)
        with Pool(args.np) as p:
            rows = p.map(snap_job, files, chunksize=4)
        rows.sort(key=lambda r: r[0])
        tt = np.array([r[0] for r in rows])
        H = np.stack([r[1] for r in rows])
        seq[name] = (tt + 2.0, H)
        res["members"][name] = {"n_snap": len(tt), "t_first": float(tt[0]), "t_last": float(tt[-1])}
        print(name, res["members"][name], flush=True)
    need = {"s028": [2*np.sqrt(e) for e in EPOCHS], "s014": [2*np.sqrt(2*e) for e in EPOCHS]}
    wave = {nm: rk4(seq[nm][0], seq[nm][1], k, need[nm]) for nm in seq}

    def qs_at(nm, tau):
        ts, H = seq[nm]
        i = int(np.clip(np.searchsorted(ts, tau) - 1, 0, len(ts) - 2))
        ww = (tau - ts[i])/(ts[i + 1] - ts[i])
        return (1 - ww)*H[i] + ww*H[i + 1]
    nk = np.rint(k/KF).astype(int)
    for e in EPOCHS:
        tA, tB = 2*np.sqrt(e), 2*np.sqrt(2*e)
        hA, hB = wave["s028"][tA], wave["s014"][tB]
        qA, qB = qs_at("s028", tA), qs_at("s014", tB)
        Pw = (power(hA, w), power(hB, w))
        Pq = (power(qA, w), power(qB, w))
        shell = {}
        for n in range(1, NB + 1):
            s = nk == n
            shell[n] = {"wave_over_qs_028": float(np.sqrt(power(hA[s], w[s])/power(qA[s], w[s]))),
                        "wave_over_qs_014_2a": float(np.sqrt(power(hB[s], w[s])/power(qB[s], w[s])))}
        row = {"a": e, "R_wave": float(np.sqrt(Pw[0]/Pw[1])/4 - 1),
               "R_qs": float(np.sqrt(Pq[0]/Pq[1])/4 - 1),
               "wave_over_qs_028": float(np.sqrt(Pw[0]/Pq[0])),
               "wave_over_qs_014_2a": float(np.sqrt(Pw[1]/Pq[1])), "per_shell": shell}
        res["epochs"].append(row)
        print({kk: v for kk, v in row.items() if kk != "per_shell"}, flush=True)
    json.dump(res, open(os.path.join(args.out, "newton_wave.json"), "w"), indent=1)

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.0))
    E = res["epochs"]
    a = [x["a"] for x in E]
    ax[0].plot(a, [x["R_qs"] for x in E], "o-", label=r"$R^{N}_{\rm rel}$, quasi-static")
    ax[0].plot(a, [x["R_wave"] for x in E], "s-", label=r"$R^{N,\rm wave}_{\rm rel}$ (tensor equation)")
    gr = {16.0: -0.003, 25.0: 0.026, 32.0: -0.025, 49.0: 0.179, 66.0: 0.023}
    ax[0].plot(list(gr), list(gr.values()), "kx", ms=8, label="GR, batch 45 (1 ppc)")
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R_{\rm rel}$ in the band $n \leq 8$")
    ax[0].legend(fontsize=8)
    ax[0].set_title("A3: Newtonian references")
    ax[1].plot(a, [x["wave_over_qs_028"] for x in E], "o-", label="0.028 at a")
    ax[1].plot(a, [x["wave_over_qs_014_2a"] for x in E], "s--", label="0.014 at 2a")
    ax[1].axhline(1, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"$h_B^{\rm wave}/h_B^{\rm qs}$")
    ax[1].legend(fontsize=8)
    ax[1].set_title("wave over quasi-static band strain")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"newton_wave.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
