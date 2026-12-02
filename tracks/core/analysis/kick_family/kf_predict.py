"""Leading-order (separate-universe) prediction of how the members pi, flow and time change
the local coefficient of zeta, for the delta-N measurement of the item kick-family (journal
entry 3).  No mesh, no gradients: every cell is a Friedmann universe.

    python3 kf_predict.py <out> [--e 0.002] [--modes FILE] [--nmax2 64]

Background of Track E's inflection deck (inputs/usr_prod.athinput: potential, phi0, pi0) in
proper time: dphi/dt = Pi, dPi/dt = -3 H Pi - V', H^2 = (8 pi/3)(Pi^2/2 + V), dN/dt = H.
Mode functions as the code's lockstep data: R'' + (3 + eps2) H R' + (k/a)^2 R = 0 from the
values of the mode file at t = 0 (one complex function per shell |n|^2; its real and
imaginary parts are two independent real modes of a cell, each of variance m/L^3, m the
number of wave vectors of the shell).  First order of a cell: the linearised flow with the
kick of Pi of a mode, s(t) = (Pi/H) [R W'' + (2 R' + (3 + eps2) H R) W'], W the tanh window
of the deck (scalar_field_noise.cpp, NoiseModeRHS).  zeta of a source = dN(t_e) - H
dphi(t_e)/Pi(t_e) on the surface of uniform field at the end t_e = tlim.  Second order of a
member: the same linear flow with the source f of the member, the product of the kick of
one mode and the first-order field of another (or the same) mode:
    pi   : f = s_b (dH_a/H - dPi_a/Pi)              (K1/K = dH/H)
    flow : f = lambda f_pi,  lambda = 1 + 3 H Pi/V'
    time : f = d/dt [ s_b dN_a/H ]
    k    : f = 0
zeta2 = sum_ab c_ab r_a r_b, zeta1 = sum_a z_a r_a; with independent Gaussian r_a of
variance v_a the slope of zeta2 on zeta1^2 is
    Delta a = sum_ab c_ab z_a z_b v_a v_b / (sum_a z_a^2 v_a)^2
and the variance of zeta1 is sum_a z_a^2 v_a (a check of the model against the measured
variance).  Delta a is the change of the local coefficient a_zeta against the run without
a second-order kick of Pi (the first-order kick and the member k).  Assumptions: leading
order in gradients although the deck kicks at k = a H; the part of the modes that the
initial slice already holds (W(0) > 0 for the lowest shells) is left out.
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


def background(e):
    """The background on the grid of spacing e (rk4 of step 2 e on the even points and the
    dense output of a solve_ivp run in between): arrays of t, phi, Pi, N and what the
    linearised flow needs."""
    def f(t, y):
        v, dv = pot(y[0])
        h = np.sqrt((8.0*np.pi/3.0)*(0.5*y[1]*y[1] + v))
        return [y[1], -3.0*h*y[1] - dv, h]
    n = 4*int(TLIM/(4*e))
    t = e*np.arange(n + 1)
    sol = solve_ivp(f, (0.0, t[-1]), [PHI0, PI0, 0.0], rtol=1e-12, atol=1e-18,
                    method="DOP853", t_eval=t)
    phi, pi, nn = sol.y
    q = bg_quantities(phi, pi, nn)
    q.update(t=t, phi=phi, pi=pi, n=nn, d2v=d2v(phi))
    return q


def linear(q, s, g, step):
    """Fixed-step rk4 of the linearised flow on every step-th point of the grid, for
    sources s[..., grid] of dPi and parts g[..., grid] (dPi = dPit + g, a source dg/dt).
    Returns dphi, dPi, dH, dN on the points step*j (shape [..., points])."""
    h, pi, dv, v2 = q["h"], q["pi"], q["dv"], q["d2v"]
    e = q["t"][1] - q["t"][0]
    half = step//2
    npts = (len(q["t"]) - 1)//step + 1
    shape = s.shape[:-1]
    y = np.zeros((3,) + shape)
    out = np.zeros((4,) + shape + (npts,))

    def f(y, i):
        dpi = y[1] + g[..., i]
        dh = (4.0*np.pi/(3.0*h[i]))*(pi[i]*dpi + dv[i]*y[0])
        return np.stack([dpi, -3.0*h[i]*dpi - 3.0*pi[i]*dh - v2[i]*y[0] + s[..., i], dh])

    def record(y, i, j):
        dpi = y[1] + g[..., i]
        out[0][..., j] = y[0]
        out[1][..., j] = dpi
        out[2][..., j] = (4.0*np.pi/(3.0*h[i]))*(pi[i]*dpi + dv[i]*y[0])
        out[3][..., j] = y[2]

    dt = step*e
    record(y, 0, 0)
    for j in range(npts - 1):
        i = j*step
        k1 = f(y, i)
        k2 = f(y + 0.5*dt*k1, i + half)
        k3 = f(y + 0.5*dt*k2, i + half)
        k4 = f(y + dt*k3, i + step)
        y = y + (dt/6.0)*(k1 + 2.0*k2 + 2.0*k3 + k4)
        record(y, i + step, j + 1)
    return out


def zeta_end(q, out, step):
    """dN - H dphi/Pi at the last point."""
    i = ((len(q["t"]) - 1)//step)*step
    return out[3][..., -1] - q["h"][i]*out[0][..., -1]/q["pi"][i]


def multiplicity(nmax2):
    n = int(np.sqrt(nmax2)) + 1
    g = np.arange(-n, n + 1)
    x, y, z = np.meshgrid(g, g, g, indexing="ij")
    n2 = (x*x + y*y + z*z).ravel()
    return np.bincount(n2, minlength=nmax2 + 1)


def mode_functions(q, n2, y0, step):
    """rk4 of R'' + (3 + eps2) H R' + (k/a)^2 R = 0 for the real modes y0 = [R, R'] (shape
    [2, nm]) on every step-th point of the grid; returns R, R' [nm, points]."""
    e = q["t"][1] - q["t"][0]
    half = step//2
    npts = (len(q["t"]) - 1)//step + 1
    fric = (3.0 + q["eps2"])*q["h"]
    k2a2 = n2[:, None]/q["a"][None, :]**2
    y = np.array(y0, float)
    out = np.zeros((2, y.shape[1], npts))
    out[:, :, 0] = y

    def f(y, i):
        return np.stack([y[1], -fric[i]*y[1] - k2a2[:, i]*y[0]])
    dt = step*e
    for j in range(npts - 1):
        i = j*step
        k1 = f(y, i)
        k2 = f(y + 0.5*dt*k1, i + half)
        k3 = f(y + 0.5*dt*k2, i + half)
        k4 = f(y + dt*k3, i + step)
        y = y + (dt/6.0)*(k1 + 2.0*k2 + 2.0*k3 + k4)
        out[:, :, j + 1] = y
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--e", type=float, default=0.002)
    ap.add_argument("--modes", default="/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/"
                    "E-stoch-inf/usr/inputs/modes_usr_n64.txt")
    ap.add_argument("--nmax2", type=int, default=64)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    q = background(a.e)
    t = q["t"]
    rows = []
    for i in range(0, len(t), len(t)//42):
        rows.append(dict(t=float(t[i]), N=float(q["n"][i]), eps1=float(q["eps1"][i]),
                         eps2=float(q["eps2"][i]), d=float(q["d"][i]),
                         lam_flow=float(1.0 + 3.0*q["h"][i]*q["pi"][i]/q["dv"][i])))
    # the shells of the mode file; real and imaginary part of each as a real mode
    tab = np.loadtxt(a.modes)
    tab = tab[tab[:, 0] <= a.nmax2]
    sh = tab[:, 0].astype(int)
    mult = multiplicity(a.nmax2)[sh]
    n2 = np.concatenate([sh, sh]).astype(float)
    y0 = np.stack([np.concatenate([tab[:, 1], tab[:, 2]]),
                   np.concatenate([tab[:, 3], tab[:, 4]])])
    var = np.concatenate([mult, mult])/(2.0*np.pi)**3
    nm = n2.size
    # first order on the even points of the grid: mode functions, kicks, linear flow
    ev = slice(0, None, 2)
    q1 = {k: (v[ev] if isinstance(v, np.ndarray) else v) for k, v in q.items()}
    mf = mode_functions(q, n2, y0, 2)
    npt = mf.shape[-1]
    for k in q1:
        if isinstance(q1[k], np.ndarray):
            q1[k] = q1[k][:npt]
    h, pi, e1, e2, aa = q1["h"], q1["pi"], q1["eps1"], q1["eps2"], q1["a"]
    x = SHARP*np.log(SIGMA*aa[None, :]*h[None, :]/np.sqrt(n2)[:, None])
    sech2 = 1.0/np.cosh(x)**2
    dl = h*(1.0 - e1)
    d2l = h*h*e1*(-e2 - 1.0 + e1)
    w1 = 0.5*SHARP*sech2*dl
    w2 = 0.5*sech2*(SHARP*d2l - 2.0*SHARP*SHARP*np.tanh(x)*dl*dl)
    fric = (3.0 + e2)*h
    kicks = (pi/h)*(mf[0]*w2 + (2.0*mf[1] + fric*mf[0])*w1)      # [nm, even points]
    o1 = linear(q1, kicks, np.zeros_like(kicks), 2)              # on every 2nd even point
    z = zeta_end(q1, o1, 2)
    # second order on every 2nd even point
    ev2 = slice(0, None, 2)
    q2 = {k: (v[ev2] if isinstance(v, np.ndarray) else v) for k, v in q1.items()}
    np2 = o1.shape[-1]
    for k in q2:
        if isinstance(q2[k], np.ndarray):
            q2[k] = q2[k][:np2]
    k2 = kicks[:, ev2][:, :np2]
    h2, p2, dv2 = q2["h"], q2["pi"], q2["dv"]
    lam = 1.0 + 3.0*h2*p2/dv2
    members = ("pi", "flow", "time")
    c = {m: np.zeros((nm, nm)) for m in members}
    for i in range(nm):                   # the first-order field of mode i
        fpi = k2*(o1[2][i]/h2 - o1[1][i]/p2)[None, :]
        gt = k2*(o1[3][i]/h2)[None, :]
        zero = np.zeros_like(fpi)
        c["pi"][i] = zeta_end(q2, linear(q2, fpi, zero, 2), 2)
        c["flow"][i] = zeta_end(q2, linear(q2, lam[None, :]*fpi, zero, 2), 2)
        c["time"][i] = zeta_end(q2, linear(q2, zero, gt, 2), 2)
    zv = z*var
    var1 = float((z*z*var).sum())
    res = dict(deck=DECK, modes=a.modes, lam=LAM, vev=VEV, phi0=PHI0, pi0=PI0, tlim=TLIM,
               sharpness=SHARP, sigma=SIGMA, grid=a.e, background=rows, n2=sh.tolist(),
               multiplicity=mult.tolist(), zeta_per_mode_re=z[:sh.size].tolist(),
               zeta_per_mode_im=z[sh.size:].tolist(), variance_zeta1=var1,
               sigma_zeta1=float(np.sqrt(var1)), delta_a={}, delta_skew={})
    for m in members:
        da = float(zv @ c[m] @ zv)/var1**2
        res["delta_a"][m] = da
        res["delta_skew"][m] = 6.0*np.sqrt(var1)*da
        # the part of pairs of shells whose entry differs by more than 0.5 e-folds
        u = 0.5*np.log(n2)
        far = np.abs(u[:, None] - u[None, :]) > 0.5
        res["delta_a"][m + "_far_pairs"] = float(zv @ (c[m]*far) @ zv)/var1**2
    np.savez(os.path.join(a.out, "kf_predict_c.npz"), n2=n2, z=z, var=var,
             **{"c_" + m: c[m] for m in members})
    with open(os.path.join(a.out, "kf_predict.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print("  t      N    eps1      eps2      d       lambda_flow")
    for r in rows[::3]:
        print("%5.2f %6.3f %.3e %+.3e %+.4f %+.4e" % (r["t"], r["N"], r["eps1"], r["eps2"],
                                                    r["d"], r["lam_flow"]))
    print("variance of the first-order zeta %.4e (rms %.4e); zeta per unit amplitude of the "
          "lowest and highest shell: %.3e %.3e" % (var1, np.sqrt(var1), abs(z[0] + 1j*z[sh.size]),
                                                   abs(z[sh.size - 1] + 1j*z[-1])))
    for m in members:
        print("Delta a_zeta, member %-4s: %+.4e   (shells more than 0.5 e-folds apart: "
              "%+.4e)   Delta skewness %+.4e" % (m, res["delta_a"][m],
                                                 res["delta_a"][m + "_far_pairs"],
                                                 res["delta_skew"][m]))


if __name__ == "__main__":
    main()
