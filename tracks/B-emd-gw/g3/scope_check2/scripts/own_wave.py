#!/usr/bin/env python3
"""Independent rebuild of R^{N,wave} (SCOPE_G3 A3, A11) for g3/scope_check2.

Source (the definition of the reference, taken from the scope): the code's Newtonian near-field
source of the 128^3, L = 8 pair (newton_s014 B-20261124-172958-fc4a2cf, newton_s028
B-20261124-172958-73b0662), population/scripts/analyze.py TTBox.source, quasi-static strain
h_qs = F/(a k^2) per band mode (1 <= rint(|k|/k_f) <= 8, Nyquist planes and k = 0 out), on two
analysis meshes, ng = 64 (the lead's) and ng = 128, computed in one pass per snapshot.

Propagation (mine, not the lead's RK4): the exact Green's function of
    h'' + (4/tau) h' + k^2 h = k^2 h_qs(tau),   h = h' = 0 at tau0 = 2,
homogeneous solutions u1 = j1(k tau)/(k tau), u2 = y1(k tau)/(k tau), Wronskian 1/(k^3 tau^4):
    h(tau) = k^5 int_{tau0}^{tau} [u2(tau) u1(s) - u1(tau) u2(s)] s^4 h_qs(s) ds,
8-point Gauss-Legendre on every interval between snapshots (and on the last partial interval).
h_qs between snapshots: linear in tau (as the lead) or a cubic spline in tau (variant).

Outputs: own_wave.json (R at the seven epochs per variant, per shell, shells 2-8 only, a fine grid
in a, a mode jackknife), own_wave.png/pdf. Predictions: ../JOURNAL.md 2026-12-01 06:10.

    python3 own_wave.py OUTDIR [--np 5]
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import spherical_jn, spherical_yn

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
import figstyle as fs                # noqa: E402  (vendored copy in this directory)
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402
import analyze as an                 # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
MEMBERS = {"s014": (f"{S}/B-20261124-172958-fc4a2cf/newton_s014", 21.2),
           "s028": (f"{S}/B-20261124-172958-73b0662/newton_s028", 14.5)}
L, NB = 8.0, 8
KF = 2*np.pi/L
EPOCHS = (4.0, 8.0, 16.0, 25.0, 32.0, 49.0, 66.0)
LEAD = {4.0: -0.208, 8.0: 0.013, 16.0: -0.002, 25.0: -0.035, 32.0: -0.004, 49.0: 0.164, 66.0: 0.050}
GR_ETA1 = {4.0: -0.199, 8.0: 0.021, 16.0: 0.002, 25.0: -0.059, 32.0: -0.038, 49.0: 0.179, 66.0: 0.005}
COMP = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))
MULT = np.array([1.0 if i == j else 2.0 for i, j in COMP])
NGS = (64, 128)
XG, WG = np.polynomial.legendre.leggauss(8)

_BOX = {}


def box(ng):
    if ng not in _BOX:
        _BOX[ng] = an.TTBox(ng, L)
    return _BOX[ng]


def band(b):
    nk = np.rint(b.kk/KF).astype(int)
    return b.ok & (nk >= 1) & (nk <= NB)


def snap_job(fn):
    t, _, x, p, m, tag = an.read_snapshot(fn)
    a = float((1 + t/2)**2)
    out = {"t": float(t)}
    for ng in NGS:
        b = box(ng)
        F = b.source(x, p, m, a)
        msk = band(b)
        out[ng] = np.stack([(F[c]/(a*b.k2s))[msk] for c in COMP], axis=1).astype(np.complex128)
    return out


def u12(k, tau):
    x = np.multiply.outer(tau, k)
    return spherical_jn(1, x)/x, spherical_yn(1, x)/x


def propagate(tau_s, H, k, tau_out, interp="linear"):
    """h at each tau_out (dict), H: (nsnap, modes, 6) h_qs at tau_s; Green's function, GL-8."""
    if interp == "cubic":
        csr = CubicSpline(tau_s, H.real, axis=0)
        csi = CubicSpline(tau_s, H.imag, axis=0)
    out = {}
    for T in tau_out:
        edges = np.concatenate([tau_s[tau_s < T], [T]])
        lo, hi = edges[:-1], edges[1:]
        nodes = (0.5*(hi - lo)[:, None]*XG[None, :] + 0.5*(hi + lo)[:, None]).ravel()
        wts = (0.5*(hi - lo)[:, None]*WG[None, :]).ravel()
        if interp == "linear":
            i = np.clip(np.searchsorted(tau_s, nodes) - 1, 0, len(tau_s) - 2)
            w = (nodes - tau_s[i])/(tau_s[i + 1] - tau_s[i])
            Hn = (1 - w)[:, None, None]*H[i] + w[:, None, None]*H[i + 1]
        else:
            Hn = csr(nodes) + 1j*csi(nodes)
        U1, U2 = u12(k, nodes)                                   # (nodes, modes)
        g = (wts*nodes**4)[:, None]
        I1 = np.einsum("nm,nmc->mc", g*U1, Hn)
        I2 = np.einsum("nm,nmc->mc", g*U2, Hn)
        u1T, u2T = u12(k, np.array([T]))
        out[T] = (k**5)[:, None]*(u2T[0][:, None]*I1 - u1T[0][:, None]*I2)
    return out


def closed_form(k, tau):
    """Constant h_qs = 1 from h = h' = 0 at tau0 = 2: 1 + c1 u1 + c2 u2 (my own solve)."""
    def du(n, x, fn):
        return (fn(n, x, derivative=True) - fn(n, x)/x)/x
    out = []
    for kk in np.atleast_1d(k):               # one 2x2 solve per wavenumber
        x0 = 2*kk
        M = np.array([[spherical_jn(1, x0)/x0, spherical_yn(1, x0)/x0],
                      [kk*du(1, x0, spherical_jn), kk*du(1, x0, spherical_yn)]])
        c = np.linalg.solve(M, [-1.0, 0.0])
        x = kk*tau
        out.append(1 + c[0]*spherical_jn(1, x)/x + c[1]*spherical_yn(1, x)/x)
    return np.array(out)


def power(h, w, sel=None):
    p = w[:, None]*MULT[None, :]*np.abs(h)**2
    return float(p.sum() if sel is None else p[sel].sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=5)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    res = {"variants": {}}

    # 1. self-test of the Green's-function propagation against the closed form (no data)
    kc = np.array([KF, np.sqrt(2)*KF, 8.4*KF])
    ts = np.linspace(2.0, 30.0, 300)
    Hc = np.ones((len(ts), 3, 1), complex)
    taus = [2*np.sqrt(e) for e in (4.0, 16.0, 49.0, 66.0, 132.0)]
    errs = {}
    for interp in ("linear", "cubic"):
        y = propagate(ts, Hc, kc, taus, interp)
        errs[interp] = max(float(np.max(np.abs(y[T][:, 0].real - closed_form(kc, T)))) for T in taus)
    res["selftest_max_abs_err"] = errs
    print("self-test (constant source, k = 1, sqrt2, 8.4 k_f):", errs, flush=True)

    # 2. source sequences on both analysis meshes, one pass per snapshot
    seq = {}
    for name, (d, tmax) in MEMBERS.items():
        files = []
        for fn in an.snapshots(d):
            with open(fn, "rb") as fh:
                head = fh.read(16)
            assert head[:8] == b"NRPSNAP1", fn
            if np.frombuffer(head[8:16], np.float64)[0] <= tmax:
                files.append(fn)
        with Pool(args.np) as p:
            rows = p.map(snap_job, files, chunksize=2)
        rows.sort(key=lambda r: r["t"])
        tt = np.array([r["t"] for r in rows])
        assert np.all(np.diff(tt) > 0), "repeated snapshot times"
        seq[name] = {"tau": tt + 2.0, **{ng: np.stack([r[ng] for r in rows]) for ng in NGS}}
        res.setdefault("members", {})[name] = {"n_snap": len(tt), "t_first": float(tt[0]),
                                                "t_last": float(tt[-1]),
                                                "dt_max": float(np.diff(tt).max())}
        print(name, res["members"][name], flush=True)
    mk = {}
    for ng in NGS:
        b = box(ng)
        msk = band(b)
        mk[ng] = (b.kk[msk], b.w[msk], np.rint(b.kk[msk]/KF).astype(int))
    res["n_modes"] = {str(ng): int(len(mk[ng][0])) for ng in NGS}

    # 3. variants at the seven epochs
    def R_at(ng, interp, stride, epochs, sel=None):
        k, w, nk = mk[ng]
        hA = propagate(seq["s028"]["tau"][::stride], seq["s028"][ng][::stride], k,
                       [2*np.sqrt(e) for e in epochs], interp)
        hB = propagate(seq["s014"]["tau"][::stride], seq["s014"][ng][::stride], k,
                       [2*np.sqrt(2*e) for e in epochs], interp)
        rows = []
        for e in epochs:
            A, B = hA[2*np.sqrt(e)], hB[2*np.sqrt(2*e)]
            row = {"a": e, "R": float(np.sqrt(power(A, w, sel)/power(B, w, sel))/4 - 1)}
            if sel is None:
                row["per_shell"] = {}
                for n in range(1, NB + 1):
                    s = nk == n
                    row["per_shell"][n] = float(np.sqrt(power(A, w, s)/power(B, w, s))/4 - 1)
                s = nk >= 2
                row["R_shells_2_8"] = float(np.sqrt(power(A, w, s)/power(B, w, s))/4 - 1)
                row["shell1_power_fraction_028"] = power(A, w, nk == 1)/power(A, w)
            rows.append(row)
        return rows

    for name, (ng, interp, stride) in {"lin64": (64, "linear", 1), "cub64": (64, "cubic", 1),
                                       "lin64_stride2": (64, "linear", 2),
                                       "lin128": (128, "linear", 1),
                                       "cub128": (128, "cubic", 1)}.items():
        res["variants"][name] = R_at(ng, interp, stride, EPOCHS)
        print(name, [(r["a"], round(r["R"], 4)) for r in res["variants"][name]], flush=True)

    # 4. fine grid in a (0.028 at a, 0.014 at 2a; a <= 66 keeps both inside their snapshots)
    fine = np.exp(np.linspace(np.log(3.0), np.log(66.0), 140))
    res["fine"] = {"a": fine.tolist(),
                   "lin64": [r["R"] for r in R_at(64, "linear", 1, list(fine))],
                   "lin128": [r["R"] for r in R_at(128, "linear", 1, list(fine))]}

    # 5. mode jackknife (ng = 64): 20 random halves of the band modes
    rng = np.random.default_rng(20261201)
    nmode = len(mk[64][0])
    jk = []
    for _ in range(20):
        sel = np.zeros(nmode, bool)
        sel[rng.permutation(nmode)[:nmode//2]] = True
        jk.append([r["R"] for r in R_at(64, "linear", 1, EPOCHS, sel)])
    jk = np.array(jk)
    res["jackknife_half_modes"] = {"mean": jk.mean(0).tolist(), "std": jk.std(0).tolist(),
                                   "min": jk.min(0).tolist(), "max": jk.max(0).tolist()}

    # 6. verdicts
    base = {r["a"]: r for r in res["variants"]["lin64"]}
    def dmax(v, eps=EPOCHS):
        other = {r["a"]: r["R"] for r in res["variants"][v]}
        return {e: other[e] - base[e]["R"] for e in eps}
    va = {e: base[e]["R"] - LEAD[e] for e in EPOCHS}
    vb_c, vb_s, vc = dmax("cub64"), dmax("lin64_stride2"), dmax("lin128")
    f = np.array(res["fine"]["lin64"])
    win = (fine >= 40) & (fine <= 60)
    v = {"W-a lin64 - lead": va, "W-a holds": all(abs(x) <= 0.002 for x in va.values()),
         "W-a refuted": any(abs(x) > 0.01 for x in va.values()),
         "W-b cubic - linear": vb_c, "W-b stride2 - all": vb_s,
         "W-b holds": all(abs(x) <= 0.005 for x in vb_c.values()) and all(abs(x) <= 0.01 for x in vb_s.values()),
         "W-b refuted": any(abs(vb_c[e]) > 0.02 or abs(vb_s[e]) > 0.02 for e in (49.0, 66.0)),
         "W-c ng128 - ng64": vc, "W-c holds": all(abs(vc[e]) <= 0.01 for e in EPOCHS if e >= 16),
         "W-c refuted": any(abs(vc[e]) > 0.03 for e in (49.0, 66.0)),
         "W-d R_shells_2_8 at 49": base[49.0]["R_shells_2_8"],
         "W-d holds": base[49.0]["R_shells_2_8"] < 0.08, "W-d refuted": base[49.0]["R_shells_2_8"] >= 0.12,
         "W-e range 40-60": float(f[win].max() - f[win].min()),
         "W-e holds": float(f[win].max() - f[win].min()) > 0.05,
         "W-e refuted": float(f[win].max() - f[win].min()) < 0.03,
         "W-f jackknife std at 49": float(jk.std(0)[EPOCHS.index(49.0)]),
         "W-f holds": float(jk.std(0)[EPOCHS.index(49.0)]) >= 0.03,
         "Delta R (GR eta1 - own lin64)": {e: GR_ETA1[e] - base[e]["R"] for e in EPOCHS},
         "reference spread (max |cub64|,|stride2|,|ng128| - lin64)":
             {e: max(abs(vb_c[e]), abs(vb_s[e]), abs(vc[e])) for e in EPOCHS}}
    res["verdict"] = v
    json.dump(res, open(os.path.join(args.out, "own_wave.json"), "w"), indent=1)
    print(json.dumps(v, indent=1), flush=True)

    # 7. figure
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    ax[0].plot(fine, res["fine"]["lin64"], "-", label=r"own, $n_g = 64$ (fine grid)")
    ax[0].plot(fine, res["fine"]["lin128"], "--", label=r"own, $n_g = 128$")
    ax[0].plot(list(LEAD), list(LEAD.values()), "ks", mfc="none", ms=7, label="lead (RK4), b4fcace")
    ax[0].plot(list(GR_ETA1), list(GR_ETA1.values()), "rx", ms=8, label=r"GR, $\eta = 1$ pair (lead)")
    ax[0].plot(EPOCHS, [base[e]["R_shells_2_8"] for e in EPOCHS], "^:", c="0.4", label="own, shells 2-8 only")
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R^{N,\rm wave}_{\rm rel}$")
    ax[0].set_title("Newtonian wave reference, rebuilt")
    ax[0].legend(fontsize=7)
    for name, mkr in (("cub64", "o"), ("lin64_stride2", "s"), ("lin128", "^"), ("cub128", "v")):
        d = dmax(name)
        ax[1].plot(EPOCHS, [d[e] for e in EPOCHS], mkr + "-", label=name + " - lin64")
    ax[1].plot(EPOCHS, [va[e] for e in EPOCHS], "kd--", label="lin64 - lead")
    gr = v["Delta R (GR eta1 - own lin64)"]
    ax[1].axhspan(-0.045, 0.045, color="0.92", label=r"$|\Delta R| \leq 0.045$ (lead's residual)")
    ax[1].axhline(0, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel("change of the reference")
    ax[1].set_title("own error of the reference")
    ax[1].legend(fontsize=7)
    jm, jsd = np.array(res["jackknife_half_modes"]["mean"]), np.array(res["jackknife_half_modes"]["std"])
    ax[2].errorbar(EPOCHS, jm, yerr=jsd, fmt="o", capsize=3, label="half-mode jackknife (20), mean and std")
    ax[2].plot(EPOCHS, [gr[e] for e in EPOCHS], "rx-", label=r"$\Delta R$ = GR($\eta$=1) - own lin64")
    ax[2].axhline(0, c="k", lw=0.6)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel(r"$R$")
    ax[2].set_title("mode sampling of the band; residual")
    ax[2].legend(fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"own_wave.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
