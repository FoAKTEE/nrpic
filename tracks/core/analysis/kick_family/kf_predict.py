"""Leading-order prediction of the change of the local coefficient of zeta by the members
time and pi, for the delta-N measurement of the item kick-family (journal entry 3).

    python3 kf_predict.py <out>

Background of Track E's inflection deck (inputs/usr_prod.athinput: potential, phi0, pi0) in
proper time (G = 1: H^2 = (8 pi/3)(Pi^2/2 + V), dPi/dt = -3 H Pi - V').  With G_Pi = dN_end/dPi
the response of the final number of e-folds of a cell to a kick of its field momentum,
found by differencing the background flow to a fixed end value of phi:
  time : Delta zeta = -int sPi dt_N (dG_Pi/dt) dt,  dt_N = dN/H, dN = zeta of the modes that
         entered before: Delta a = (1/2) <-(dG_Pi/dt)/(H G_Pi)>, the mean over the entry of
         the band (uniform in ln k = N - N*, 0 <= N - N* <= ln 8);
  pi   : f = -sPi Pi1/Pi (the K1 term is of relative order eps1), Pi1 the momentum
         perturbation that the kicks themselves left and that decays as exp(-int (3 H +
         V''/(3H) ...)), here as the linear response dPi(t)/dPi(t') of the flow.
Also printed: eps1, eps2, d = (dPi/dt)/(H Pi), lambda of the member flow = d/(d + 3), and
3 H Pi/V' along the band's entry and to the reading time.
"""
import json
import os
import re
import sys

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


def pot(phi):
    s2 = np.sqrt(2.0)
    pp = 3.0*phi*phi + 2.0*s2*phi*VEV + 6.0*VEV*VEV
    qq = 3.0*phi*phi + 2.0*VEV*VEV
    c = LAM*VEV**4/3.0
    v = c*phi*phi*pp/(qq*qq)
    dv = c*((2.0*phi*pp + phi*phi*(6.0*phi + 2.0*s2*VEV))/(qq*qq)
            - 2.0*phi*phi*pp*6.0*phi/(qq*qq*qq))
    return v, dv


def rhs(t, y):
    phi, pi, n = y
    v, dv = pot(phi)
    h = np.sqrt((8.0*np.pi/3.0)*(0.5*pi*pi + v))
    return [pi, -3.0*h*pi - dv, h]


def flow(y0, t0, t1, dense=False):
    return solve_ivp(rhs, (t0, t1), y0, rtol=1e-11, atol=1e-16, dense_output=dense,
                     method="DOP853")


def n_end(phi, pi, t0, phi_end):
    """e-folds from the state (phi, pi) to phi = phi_end."""
    ev = lambda t, y: y[0] - phi_end      # noqa: E731
    ev.terminal = True
    s = solve_ivp(rhs, (t0, t0 + 400.0), [phi, pi, 0.0], rtol=1e-11, atol=1e-16,
                  events=ev, method="DOP853")
    assert s.t_events[0].size == 1
    return s.y_events[0][0][2]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    bg = flow([PHI0, PI0, 0.0], 0.0, TLIM, dense=True)
    phi_end = float(bg.sol(TLIM)[0])      # a surface of uniform field after the reading time
    ts = np.linspace(0.0, TLIM, 43)
    rows = []
    for t in ts:
        phi, pi, n = bg.sol(t)
        v, dv = pot(phi)
        h = np.sqrt((8.0*np.pi/3.0)*(0.5*pi*pi + v))
        eps1 = 4.0*np.pi*pi*pi/(h*h)
        d = (-3.0*h*pi - dv)/(h*pi)
        rows.append(dict(t=float(t), N=float(n), phi=float(phi), Pi=float(pi), H=float(h),
                         eps1=float(eps1), eps2=float(2.0*(d + eps1)), d=float(d),
                         lam_flow=float(d/(d + 3.0)), friction_over_force=float(3*h*pi/dv)))
    # response G_Pi(t) = dN_end/dPi at fixed phi, by a central difference
    tg = np.linspace(0.0, 2.6, 27)
    G = []
    for t in tg:
        phi, pi, n = bg.sol(t)
        e = 1e-5*abs(pi)
        G.append((n_end(phi, pi + e, t, phi_end) - n_end(phi, pi - e, t, phi_end))/(2*e))
    G = np.array(G)
    ht = np.array([np.sqrt((8.0*np.pi/3.0)*(0.5*bg.sol(t)[1]**2 + pot(bg.sol(t)[0])[0]))
                   for t in tg])
    nt = np.array([bg.sol(t)[2] for t in tg])
    pit = np.array([bg.sol(t)[1] for t in tg])
    dlnG = np.gradient(np.log(np.abs(G)), tg)/ht       # (dG/dt)/(H G)
    band = nt <= np.log(8.0)
    a_time = 0.5*float(np.trapz(-dlnG[band], nt[band])/(nt[band][-1] - nt[band][0]))
    # pi: Delta zeta = int f G dt with f = -sPi Pi1/Pi; for one mode kicked at t' with dPi,
    # Pi1(t) = R(t, t') dPi while the same kick lasts (duration 1/(sharpness H) = 0.2/H):
    # the kick acts on its own Pi1, half of it on average: Delta zeta = -(1/2) G dPi^2/Pi,
    # zeta = G dPi, so Delta zeta = -zeta^2/(2 Pi G) for equal modes; modes that entered
    # w e-folds earlier contribute with the decay R of their Pi1.
    selfc = -1.0/(2.0*pit*G)
    res = dict(deck=DECK, lam=LAM, vev=VEV, phi0=PHI0, pi0=PI0, tlim=TLIM, phi_end=phi_end,
               background=rows, t_G=tg.tolist(), N_G=nt.tolist(), G_Pi=G.tolist(),
               Pi_G=(pit*G).tolist(), dlnG_dN=dlnG.tolist(),
               delta_a_time_leading=a_time,
               pi_self_coefficient=selfc.tolist(),
               pi_self_coefficient_band_mean=float(np.mean(selfc[band])))
    with open(os.path.join(out, "kf_predict.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print("  t      N    eps1      eps2      d       lambda_flow  3HPi/V'")
    for r in rows[::3]:
        print("%5.2f %6.3f %.3e %+.3e %+.4f %+.4e %+.4f" % (
            r["t"], r["N"], r["eps1"], r["eps2"], r["d"], r["lam_flow"],
            r["friction_over_force"]))
    print("Pi G_Pi over the band:", np.array2string(pit[band]*G[band], precision=4))
    print("(dG/dt)/(H G) over the band:", np.array2string(dlnG[band], precision=4))
    print("leading-order Delta a_zeta of the member time: %.4e" % a_time)
    print("member pi: coefficient -1/(2 Pi G) of zeta^2 for modes of equal entry time, mean "
          "over the band %.4f" % res["pi_self_coefficient_band_mean"])


if __name__ == "__main__":
    main()
