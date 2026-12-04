"""delta N in phase space (phi, phi_N) for Case I: derivatives N_a, N_ab, N_abc, the all-order map, and the
comparison with the in-in bispectrum.

  python run_deltan.py OUT --amps 1e-3,... [--nproc 16]
The homogeneous system is integrated exactly in the reconstructed potential: the state is (s, p), s the
background e-fold at which phi_bg(s) equals the patch's field, p = dphi/dN:
  ds/dN = p/phi_bg'(s),  dp/dN = -(3 - p^2/2) (p + dlnV/dphi(s)),  dlnV/dphi = sqrt(2 eps)(3 - eta)/(3 - eps),
ended on the surface s = N_e (phi = phi_bg(N_e), N_e = 12 on the final attractor).
"""
import argparse
import json
import os
from multiprocessing import Pool

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

import th2_lib as L
from run_inin import M1JSON, TAGS, find_peak
import run_inin as RI

N_END = 12.0
_G = {}


def setup(bg):
    st = 4
    n = bg.N[::st]
    _G["lne"] = CubicSpline(n, bg.lne[::st])
    _G["phi"] = CubicSpline(n, bg.phi[::st])
    _G["eta"] = lambda s: bg.eta_fn(s, 0)
    _G["lo"], _G["hi"] = n[0] + 0.05, n[-1] - 0.05


def _rhs(n, y):
    s, p = y
    e = np.exp(_G["lne"](s))
    r2e = np.sqrt(2.0*e)
    return [-p/r2e, -(3.0 - 0.5*p*p)*(p + r2e*(3.0 - _G["eta"](s))/(3.0 - e))]


def n_of(arg):
    """e-folds from the state (phi_b + dphi, p_b + dp) at N_b to the end surface, minus the background's."""
    nb, dphi, dp = arg
    phib = float(_G["phi"](nb))
    pb = -np.sqrt(2.0*np.exp(_G["lne"](nb)))
    tgt = phib + dphi
    f = lambda s: float(_G["phi"](s)) - tgt
    if f(_G["lo"]) < 0 or f(_G["hi"]) > 0:
        return np.nan
    s0 = brentq(f, _G["lo"], _G["hi"], xtol=1e-14, rtol=1e-15)

    def ev(n, y):
        return y[0] - N_END
    ev.terminal = True

    def lost(n, y):
        return y[0] - _G["lo"]
    lost.terminal = True
    sol = solve_ivp(_rhs, (0.0, 60.0), [s0, pb + dp], method="DOP853", rtol=1e-12, atol=1e-16, events=(ev, lost),
                    max_step=0.05)
    if sol.t_events[0].size == 0:
        return np.inf                       # never reaches the end surface (trapped)
    return float(sol.t_events[0][0] - (N_END - nb))


def poly_fit(vals, h, deg=5):
    """vals[i, j] on (x, y) = h (i - 3, j - 3): least-squares bivariate polynomial of total degree <= deg.
    Returns dict of derivatives at the origin up to third order."""
    m = vals.shape[0]//2
    ii, jj = np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1), indexing="ij")
    x, y = (h*ii).ravel(), (h*jj).ravel()
    pw = [(a, b) for a in range(deg + 1) for b in range(deg + 1 - a)]
    A = np.stack([x**a*y**b for a, b in pw], axis=1)
    c, *_ = np.linalg.lstsq(A, vals.ravel(), rcond=None)
    co = {p: v for p, v in zip(pw, c)}
    fact = {0: 1, 1: 1, 2: 2, 3: 6}
    return {p: co[p]*fact[p[0]]*fact[p[1]] for p in pw if p[0] + p[1] <= 3}


def contract(d, t):
    """N_e, N_ee, N_eee along the direction (1, t) (t may be complex)."""
    n1 = d[(1, 0)] + d[(0, 1)]*t
    n2 = d[(2, 0)] + 2*d[(1, 1)]*t + d[(0, 2)]*t*t
    n3 = d[(3, 0)] + 3*d[(2, 1)]*t + 3*d[(1, 2)]*t*t + d[(0, 3)]*t**3
    return n1, n2, n3


def n2_mixed(d, t1, t2):
    return d[(2, 0)] + d[(1, 1)]*(t1 + t2) + d[(0, 2)]*t1*t2


def run_amp(pmax, out, nproc):
    tag = TAGS[pmax]
    dn_usr = 2.6 + 0.29*np.log10(pmax)
    m1 = json.load(open(M1JSON)).get(tag)
    prev = os.path.join(out, f"inin_{tag}.json")
    v_cmb = m1["v_cmb"] if m1 is not None else json.load(open(prev))["v_cmb_used"]
    bg = L.m1_bg(dn_usr, v_cmb, nlo=-12.0, nhi=13.0)
    setup(bg)
    ie = bg.idx(7.2)
    RI._BG, RI._IE = bg, ie
    pool = Pool(nproc)
    kp, pp = find_peak(bg, ie, pool)
    res = dict(pmax=pmax, tag=tag, kp=kp, p_peak=pp, n_end=N_END)
    kfac = [0.01, 0.05, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0]
    modes = pool.map(RI._w, [kf*kp for kf in kfac])
    fws = pool.map(RI._fw, [kf*kp for kf in kfac])
    h = 0.03
    base = []
    for nb in (1.0, 1.5, 2.0, 2.5, 3.0):
        ib = bg.idx(nb)
        pb = -np.sqrt(2.0*bg.eps[ib])
        beta = bg.eps[ib] - bg.eta[ib]                       # phi_NN/phi_N
        st = [(nb, h*i*pb, h*j*pb) for i in range(-3, 4) for j in range(-3, 4)]
        vals = np.array(pool.map(n_of, st)).reshape(7, 7)
        d = poly_fit(vals, h)
        row = dict(nb=nb, eta=float(bg.eta[ib]), eps=float(bg.eps[ib]), derivs={f"{a}{b}": float(v) for (a, b), v in d.items()},
                   time_shift=float(d[(1, 0)] + d[(0, 1)]*beta))        # must be -1
        # modes: direction t_k = beta + u_N/u, transfer T_k = -(N_x + N_y t_k)
        t, amp = [], []
        for (i0, u, un) in fws:
            t.append(beta + un[ib]/u[ib])
            amp.append(u[ib])
        t, amp = np.array(t), np.array(amp)
        zl = np.array([-(contract(d, tk)[0])*a for tk, a in zip(t, amp)])
        row["transfer_check"] = [float(abs(z)**2/m["P"]) for z, m in zip(zl, modes)]      # 1 where frozen after N_b
        row["rho"] = [[float(np.real(x - beta)), float(np.imag(x - beta))] for x in t]
        per = []
        for kf, tk in zip(kfac, t):
            tr = float(np.real(tk))
            n1, n2, n3 = contract(d, tr)
            per.append(dict(k=kf, fnl=float(5.0/6.0*n2/n1**2), gnl=float(25.0/54.0*n3/n1**3),
                            taunl=float((n2/n1**2)**2)))
        row["single_direction"] = per
        # tau_NL with the full covariance of the box modes at N_b: Sigma = sum_k w_k Re[v v^dagger]
        # delta N bispectrum for pairs against in-in
        pairs = []
        for (a, b_) in ((2, 4), (3, 4), (3, 5), (4, 6), (4, 7), (2, 6), (1, 4), (0, 4), (4, 4), (6, 6), (2, 2)):
            v = [amp[a]*np.array([1.0, t[a]]), amp[b_]*np.array([1.0, t[b_]]), amp[b_]*np.array([1.0, t[b_]])]
            z = [zl[a], zl[b_], zl[b_]]
            P = [abs(x)**2 for x in z]
            hess = np.array([[d[(2, 0)], d[(1, 1)]], [d[(1, 1)], d[(0, 2)]]])
            B = 0.0
            for (i, j) in ((0, 1), (0, 2), (1, 2)):
                B += np.real(z[i]*z[j]*np.conj(v[i] @ hess @ v[j]))
            fdn = 5.0/6.0*B/(P[0]*P[1] + P[1]*P[2] + P[2]*P[0])
            bi = L.bispectrum(bg, modes[a], modes[b_], modes[b_], ie)
            pairs.append(dict(kL=kfac[a], kS=kfac[b_], f_deltaN=float(fdn), f_inin=float(bi["f"]),
                              f_inin_bulk=float(bi["fbulk"])))
        row["pairs"] = pairs
        base.append(row)
        print(tag, "N_b", nb, "time shift", row["time_shift"], "peak-direction", per[4], flush=True)
        print(tag, "   pairs", [(p["kL"], p["kS"], round(p["f_deltaN"], 4), round(p["f_inin"], 4)) for p in pairs], flush=True)
    res["base"] = base
    # all-order map along the peak mode's direction at N_b = 2.5 and 1.5 (zeta_G = lam at linear order)
    maps = {}
    lam = np.concatenate([np.arange(-1.5, 1.9001, 0.02), [1.92, 1.94, 1.96, 1.98, 2.02, 2.1]])
    for nb in (1.5, 2.5):
        ib = bg.idx(nb)
        pb = -np.sqrt(2.0*bg.eps[ib])
        row = [r for r in base if r["nb"] == nb][0]
        d = {(int(k[0]), int(k[1])): v for k, v in row["derivs"].items()}
        tr = bg.eps[ib] - bg.eta[ib] + row["rho"][4][0]
        n1 = contract(d, tr)[0]
        st = [(nb, (l/n1)*pb, (l/n1)*tr*pb) for l in lam]
        z = np.array(pool.map(n_of, st))
        maps[str(nb)] = z
        ok = np.isfinite(z) & (lam < 1.9)
        wd = -2.0*np.log(1.0 - lam[ok]/2.0)
        sel = (lam[ok] >= -1.0) & (lam[ok] <= 1.5) & (np.abs(lam[ok]) > 0.05)
        res[f"map_{nb}"] = dict(
            max_rel_dev_wands=float(np.max(np.abs(z[ok][sel]/wd[sel] - 1.0))),
            at_0p3=dict(zeta=float(np.interp(0.3, lam, z)), wands=float(-2*np.log(1 - 0.15)),
                        sharp=float(-np.log(1 - 0.9)/3.0)),
            trapped_from=float(lam[np.isinf(z)].min()) if np.isinf(z).any() else None)
        # series coefficients of the numerical map: zeta = x + c2 x^2 + c3 x^3 + c4 x^4
        m = np.abs(lam) <= 0.4
        c = np.polyfit(lam[m], z[m], 8)[::-1]
        res[f"map_{nb}"]["series"] = [float(x) for x in c[:5]]
        print(tag, "map", nb, res[f"map_{nb}"], flush=True)
    pool.close()
    np.savez(os.path.join(out, f"deltan_{tag}.npz"), lam=lam, **{"z_" + k: v for k, v in maps.items()})
    json.dump(res, open(os.path.join(out, f"deltan_{tag}.json"), "w"), indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--amps", default="1e-2")
    ap.add_argument("--nproc", type=int, default=16)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for s in a.amps.split(","):
        run_amp(float(s), a.out, a.nproc)
