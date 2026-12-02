"""Leading-order (separate-universe) prediction of how the members pi, flow and time change
the local coefficient of zeta, for the delta-N measurement of the item kick-family (journal
entry 3).  No mesh, no gradients: every cell is a Friedmann universe.

    python3 kf_predict.py <out> [--nk 14]

Background of Track E's inflection deck (inputs/usr_prod.athinput: potential, phi0, pi0) in
proper time: dphi/dt = Pi, dPi/dt = -3 H Pi - V', H^2 = (8 pi/3)(Pi^2/2 + V), dN/dt = H.
First order of a cell: the linearised flow with the kick of Pi of a mode of curvature
amplitude r that enters at k = sigma a H (frozen: the mode's own time derivative is left
out), s_k(t) = (Pi/H) r [W'' + (3 + eps2) H W'], W the tanh window of the deck (sharpness 5,
sigma 1).  zeta of a source = dN(t_e) - H dphi(t_e)/Pi(t_e) on the surface of uniform field
at the reading time t_e = tlim.  Second order of a member: the same linear flow with the
source f of the member, a product of the kick of one mode and the first-order field of
another (or the same) mode:
    pi   : f = s_k' (dH_k/H - dPi_k/Pi)              (K1/K = dH/H)
    flow : f = lambda f_pi,  lambda = 1 + 3 H Pi/V'
    time : f = d/dt [ s_k' dN_k/H ]
    k    : f = 0
zeta2 = sum_kk' c_kk' r_k r_k', zeta1 = sum_k z_k r_k; with independent Gaussian r_k of
variance v_k = 1/eps1(entry) per interval of ln k, the slope of zeta2 on zeta1^2 is
    Delta a = sum_kk' c_kk' z_k z_k' v_k v_k' / (sum_k z_k^2 v_k)^2 .
This is the change of the local coefficient a_zeta against the run without second-order
kick of Pi (the first-order kick and the member k).  Assumptions: leading order in
gradients although the deck kicks at k = a H; frozen modes at entry; the initial slice
left out (modes with ln(k/k_1) >= 0.3 of the band |n| <= 8).
"""
import argparse
import json
import os
import re

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.join(HERE, "inputs", "usr_prod.athinput")


def deck_value(key):
    for line in open(DECK):
        m = re.match(r"\s*%s\s*=\s*(\S+)" % re.escape(key), line)
        if m:
            return float(m.group(1))
    raise KeyError(key)


LAM, VEV = deck_value("lambda"), deck_value("vev")
PHI0, PI0, TLIM = deck_value("phi0"), deck_value("pi0"), deck_value("tlim")
SHARP, SIGMA = deck_value("noise_sharpness"), deck_value("noise_sigma")


def pot(phi):
    s2 = np.sqrt(2.0)
    pp = 3.0*phi*phi + 2.0*s2*phi*VEV + 6.0*VEV*VEV
    qq = 3.0*phi*phi + 2.0*VEV*VEV
    c = LAM*VEV**4/3.0
    v = c*phi*phi*pp/(qq*qq)
    dv = c*((2.0*phi*pp + phi*phi*(6.0*phi + 2.0*s2*VEV))/(qq*qq)
            - 2.0*phi*phi*pp*6.0*phi/(qq*qq*qq))
    return v, dv


def d2v(phi):
    h = 1e-6
    return (pot(phi + h)[1] - pot(phi - h)[1])/(2.0*h)


def bg_quantities(phi, pi, n):
    v, dv = pot(phi)
    h = np.sqrt((8.0*np.pi/3.0)*(0.5*pi*pi + v))
    eps1 = 4.0*np.pi*pi*pi/(h*h)
    d = (-3.0*h*pi - dv)/(h*pi)
    return dict(v=v, dv=dv, h=h, eps1=eps1, d=d, eps2=2.0*(d + eps1), a=np.exp(n))


def kick(q, pi, k):
    """s_k/r at the background state: (Pi/H) [W'' + (3 + eps2) H W']."""
    h, e1, e2 = q["h"], q["eps1"], q["eps2"]
    x = SHARP*np.log(SIGMA*q["a"]*h/k)
    sech2 = 1.0/np.cosh(x)**2
    dl = h*(1.0 - e1)
    d2l = h*h*e1*(-e2 - 1.0 + e1)
    w1 = 0.5*SHARP*sech2*dl
    w2 = 0.5*sech2*(SHARP*d2l - 2.0*SHARP*SHARP*np.tanh(x)*dl*dl)
    return (pi/h)*(w2 + (3.0 + e2)*h*w1)


def rhs(t, y, src):
    """Background (phi, Pi, N) and the linearised flow (dphi, dPit, dN); src(t, q, y) returns
    (s, g): a source s of dPi and a part g with dPi = dPit + g (a source dg/dt)."""
    phi, pi, n, dphi, dpit, dn = y
    q = bg_quantities(phi, pi, n)
    s, g = src(t, q, y)
    dpi = dpit + g
    dh = (4.0*np.pi/(3.0*q["h"]))*(pi*dpi + q["dv"]*dphi)
    return [pi, -3.0*q["h"]*pi - q["dv"], q["h"],
            dpi, -3.0*q["h"]*dpi - 3.0*pi*dh - d2v(phi)*dphi + s, dh]


def integrate(src, dense=False):
    return solve_ivp(rhs, (0.0, TLIM), [PHI0, PI0, 0.0, 0.0, 0.0, 0.0], args=(src,),
                     rtol=1e-9, atol=1e-18, method="DOP853", dense_output=dense,
                     max_step=0.02)


def zeta_of(sol):
    phi, pi, n, dphi, dpit, dn = sol.y[:, -1]
    h = bg_quantities(phi, pi, n)["h"]
    return dn - h*dphi/pi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--nk", type=int, default=14)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    # background table
    bg = integrate(lambda t, q, y: (0.0, 0.0), dense=True)
    rows = []
    for t in np.linspace(0.0, TLIM, 43):
        phi, pi, n = bg.sol(t)[:3]
        q = bg_quantities(phi, pi, n)
        rows.append(dict(t=float(t), N=float(n), eps1=float(q["eps1"]), eps2=float(q["eps2"]),
                         d=float(q["d"]), lam_flow=float(1.0 + 3.0*q["h"]*pi/q["dv"])))
    # modes of the band: ln k uniform, entry at sigma a H = k
    us = np.linspace(0.3, np.log(8.0), a.nk)
    ks = np.exp(us)
    ts = np.linspace(0.0, 4.0, 4001)
    lnah = np.array([bg.sol(t)[2] + np.log(bg_quantities(*bg.sol(t)[:3])["h"]) for t in ts])
    t_in = np.interp(us, lnah - lnah[0], ts)
    e1_in = np.array([bg_quantities(*bg.sol(t)[:3])["eps1"] for t in t_in])
    first = []
    for k in ks:
        first.append(integrate(lambda t, q, y, k=k: (kick(q, y[1], k), 0.0), dense=True))
    z = np.array([zeta_of(s) for s in first])
    v = 1.0/e1_in
    members = ("pi", "flow", "time")
    c = {m: np.zeros((a.nk, a.nk)) for m in members}
    for i, ki in enumerate(ks):          # first-order field of mode i
        fi = first[i].sol
        for j, kj in enumerate(ks):      # kick of mode j
            def src_pi(t, q, y, lam=False):
                f1 = fi(t)
                dh = (4.0*np.pi/(3.0*q["h"]))*(y[1]*f1[4] + q["dv"]*f1[3])
                f = kick(q, y[1], kj)*(dh/q["h"] - f1[4]/y[1])
                if lam:
                    f *= 1.0 + 3.0*q["h"]*y[1]/q["dv"]
                return f, 0.0

            def src_time(t, q, y):
                return 0.0, kick(q, y[1], kj)*fi(t)[5]/q["h"]
            c["pi"][i, j] = zeta_of(integrate(src_pi))
            c["flow"][i, j] = zeta_of(integrate(lambda t, q, y: src_pi(t, q, y, True)))
            c["time"][i, j] = zeta_of(integrate(src_time))
    den = float((z*z*v).sum())**2
    res = dict(deck=DECK, lam=LAM, vev=VEV, phi0=PHI0, pi0=PI0, tlim=TLIM, sharpness=SHARP,
               sigma=SIGMA, background=rows, lnk=us.tolist(), t_entry=t_in.tolist(),
               eps1_entry=e1_in.tolist(), zeta_per_r=z.tolist(), delta_a={}, c={})
    zv = z*v
    for m in members:
        num = float(zv @ c[m] @ zv)
        res["delta_a"][m] = num/den
        res["c"][m] = c[m].tolist()
        # share of the pairs of modes more than 0.5 apart in ln k
        far = np.abs(us[:, None] - us[None, :]) > 0.5
        res["delta_a"][m + "_far_pairs"] = float(zv @ (c[m]*far) @ zv)/den
    with open(os.path.join(a.out, "kf_predict.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print("  t      N    eps1      eps2      d       lambda_flow")
    for r in rows[::3]:
        print("%5.2f %6.3f %.3e %+.3e %+.4f %+.4e" % (r["t"], r["N"], r["eps1"], r["eps2"],
                                                    r["d"], r["lam_flow"]))
    print("entry times of the modes:", np.array2string(t_in, precision=3))
    print("zeta per unit r:", np.array2string(z, precision=3))
    for m in members:
        print("Delta a_zeta, member %-4s: %+.4e   (pairs more than 0.5 apart in ln k: %+.4e)"
              % (m, res["delta_a"][m], res["delta_a"][m + "_far_pairs"]))


if __name__ == "__main__":
    main()
