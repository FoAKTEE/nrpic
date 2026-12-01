"""Numbers of my linear tools to set beside those of Track E's reference
(tracks/E-stoch-inf/future/plan/mf/SPEC_MULTIFIELD.md, section 5; its code is not
imported): the late-time power of the massless spectator of problems/scalar/
mf_spectator.athinput over (H_k/2 pi)^2 with H_k at horizon crossing, against the
slow-roll value 1 + 2 eps_k (C - 1), C = 2 - ln 2 - gamma (E's MF3: -0.0054 at eps_k =
0.0096), and the Wronskian of the mode matrices of the two-field deck (E's MF1).

  python3 mf_compare.py <outdir>
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
PROB = os.path.join(REPO, "problems", "scalar")

from nrpic import sf_multi as sm      # noqa: E402

CASES = json.load(open(os.path.join(HERE, "cases.json")))


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {}
    c = CASES["spec"]
    pot = sm.Potential([("quadratic", dict(mass=c["mass"])), ("quadratic", dict(mass=0.0))])
    phi0, pi0 = [c["phi0"], 0.0], [c["pi0"], 0.0]
    n2s, u0, du0 = sm.read_mode_file(os.path.join(PROB, "mf_spectator_modes.txt"))
    bg = sm.background(pot, phi0, pi0, (0.0, 12.0), dense=True)
    tt = np.linspace(0.0, 12.0, 120001)
    yy = bg.sol(tt)
    hh = np.array([sm.hubble(pot, yy[:2, i], yy[2:4, i]) for i in range(0, len(tt), 100)])
    ah = np.exp(yy[4, ::100])*hh
    rows = []
    cc = 2.0 - np.log(2.0) - 0.5772156649015329
    for s in range(len(n2s)):
        k = np.sqrt(float(n2s[s]))
        if k < 1.5:      # crossing must lie inside the run (k = a H at t > 0)
            continue
        tk = float(np.interp(k, ah, tt[::100]))
        yk = bg.sol(tk)
        hk, ek, _ = sm.slow_roll(pot, yk[:2], yk[2:4])
        u, _, _ = sm.modes(pot, phi0, pi0, k*k, u0[s], du0[s], [tk + 6.0])
        p = np.abs(u[0, 1, 1])**2*k**3/(2.0*np.pi**2)/c["amp"]**2
        rows.append((int(n2s[s]), tk, ek, p/(hk/(2.0*np.pi))**2 - 1.0, 2.0*ek*(cc - 1.0)))
    rows = np.array(rows)
    res["spectator"] = dict(n2=rows[:, 0].tolist(), eps_k=rows[:, 2].tolist(),
                            power_over_hk=rows[:, 3].tolist(),
                            slow_roll=rows[:, 4].tolist(),
                            max_diff_from_slow_roll=float(np.abs(rows[:, 3] - rows[:, 4]).max()))
    # Wronskian matrix of the two-field deck at t = 0 and after 4.5 time units:
    # a^3 sum_I (u_I^a du_I^b* - du_I^a u_I^b*) = i amp^2 delta^ab
    d = CASES["dq"]
    potd = sm.Potential([("quadratic", dict(mass=d["mass"])),
                         ("quadratic", dict(mass=d["mass_2"]))])
    n2d, v0, dv0 = sm.read_mode_file(os.path.join(PROB, "mf_double_quadratic_modes.txt"))
    amp2 = CASES["amp"]**2
    worst = 0.0
    for s in (0, len(n2d)//2, len(n2d) - 1):
        k = np.sqrt(float(n2d[s]))
        u, du, b = sm.modes(potd, d["phi0"], d["pi0"], k*k, v0[s], dv0[s], [2.0, 4.5])
        for uu, dd, a3 in ((v0[s], dv0[s], 1.0), (u[0], du[0], np.exp(3.0*b[0, 4])),
                           (u[1], du[1], np.exp(3.0*b[1, 4]))):
            w = a3*(uu.T @ dd.conj() - dd.T @ uu.conj())/amp2
            worst = max(worst, float(np.abs(w - 1j*np.eye(2)).max()))
    res["wronskian_max_dev"] = worst
    with open(os.path.join(out, "results_compare.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(4.6, 3.3), constrained_layout=True)
    ax.plot(np.sqrt(rows[:, 0]), rows[:, 3], "o", ms=3, label="mode matrices (sf_multi.py)")
    ax.plot(np.sqrt(rows[:, 0]), rows[:, 4], "k-", lw=0.8,
            label=r"$2\epsilon_k (C - 1)$")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel(r"$P_\chi/(H_k/2\pi)^2 - 1$, six e-folds after crossing")
    ax.legend(fontsize=7)
    fig.savefig(os.path.join(out, "fig_compare_spectator.png"), dpi=150)
    print(json.dumps({k: v for k, v in res.items() if k != "spectator"}, indent=1))
    print("spectator: eps_k %.4f to %.4f, P/(H_k/2pi)^2 - 1 = %.5f to %.5f, slow roll %.5f "
          "to %.5f" % (rows[:, 2].min(), rows[:, 2].max(), rows[:, 3].min(), rows[:, 3].max(),
                       rows[:, 4].min(), rows[:, 4].max()))


if __name__ == "__main__":
    main()
