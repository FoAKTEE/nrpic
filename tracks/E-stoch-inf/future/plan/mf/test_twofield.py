"""Tests and figure of the two-field linear reference (twofield_ref.py); predictions JOURNAL entry 3.

    python3 tracks/E-stoch-inf/future/plan/mf/test_twofield.py OUTDIR

Cases (G = 1 units, Mpl^2 = 1/(8 pi)):
 S  inflaton V = m^2 phi^2/2 (m = 1, phi0 = 3) and a massless spectator chi (chi_b = 0, Pi_chi = 0):
    decoupled; P_chichi -> (H_k/2 pi)^2 (1 + O(eps)); P_phichi = 0; P_R equal to the single-field
    Mukhanov-Sasaki result of an independent integration.
 T  double quadratic V = (m1^2 phi^2 + m2^2 chi^2)/2, m2/m1 = 9, phi0 = chi0 = 2.2: the heavy field rolls
    first, the trajectory turns near N = 30, R grows on super-Hubble scales from the entropy mode; the
    final P_R against the slow-roll delta-N value (H_*/2 pi)^2 (16 pi^2)(phi_*^2 + chi_*^2)
    (N = 2 pi (phi^2 + chi^2) at leading order in slow roll).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import twofield_ref as T  # noqa: E402


def quad2(m1, m2):
    V = lambda p: 0.5*(m1**2*p[0]**2 + m2**2*p[1]**2)
    dV = lambda p: np.array([m1**2*p[0], m2**2*p[1]])
    d2V = lambda p: np.diag([m1**2, m2**2])
    return T.Model(V, dV, d2V, 2)


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    res = {"tests": []}

    def check(name, ok, value, want):
        res["tests"].append({"name": name, "pass": bool(ok), "value": value, "want": want})
        print(("PASS " if ok else "FAIL ") + f"{name}: {value} (want {want})", flush=True)

    # ---------------- case S: inflaton + massless spectator
    mS = quad2(1.0, 0.0)
    p0 = np.array([3.0, 0.0])
    pi0 = np.array([-mS.dV(p0)[0]/(3*mS.hubble(p0, np.zeros(2))), 0.0])   # slow-roll start
    bg = mS.background(p0, pi0, 80.0)
    Nc = 5.0                       # crossing of the test mode
    yc = bg.sol(Nc)
    Hc = mS.hubble(yc[:2], yc[2:])
    k = math.exp(Nc)*Hc            # a = e^N
    N0 = Nc - math.log(200.0)
    N0 = max(N0, 0.0)
    y0 = bg.sol(N0)
    Nout = np.linspace(N0 + 0.01, Nc + 12, 120)
    st = mS.modes(k, y0, N0, Nout[-1], Nout)
    spS = [T.spectra(k, s, mS) for s in st]
    PRs = np.array([s["PR"] for s in spS])
    Pcc = np.array([s["PIJ"][1, 1].real for s in spS])
    Ppc = np.array([abs(s["PIJ"][0, 1]) for s in spS])
    Ppp = np.array([s["PIJ"][0, 0].real for s in spS])
    wdev = max(s["wronskian_dev"] for s in spS)
    wrelS = max(s["wronskian_rel"] for s in spS)
    wdev_early = max(s["wronskian_dev"] for s, N in zip(spS, Nout) if N <= Nc + 1)
    m1 = T.Model(lambda p: 0.5*p[0]**2, lambda p: np.array([p[0]]), lambda p: np.array([[1.0]]), 1)
    PR1 = T.single_field_R(m1, k, np.array([y0[0], y0[2]]), N0, Nout[-1], Nout)
    eps_c = 4*math.pi*yc[2]**2/Hc**2
    ratio_cc = Pcc[-1]/(Hc/(2*math.pi))**2
    late = Nout > Nc + 3
    # MF1 as first written (absolute deviation < 1e-7 at all times) FAILED in run
    # E-20261201-145534-0ee1eea: after crossing W is the difference of terms of size a^3 |u||du|,
    # which grows like a^3, so the absolute test measures round-off of those terms. Amended
    # 2026-12-01 (JOURNAL entry 4): relative to the size of the cancelling terms at all times, and
    # absolute up to one e-fold after crossing.
    check("MF1 (as written) Wronskian absolute < 1e-7 at all times (case S)", wdev < 1e-7, wdev, "<1e-7 [failed as written]")
    check("MF1a Wronskian relative to its terms < 1e-8 (case S)", wrelS < 1e-8, wrelS, "<1e-8")
    check("MF1b Wronskian absolute < 1e-7 up to N_k + 1 (case S)", wdev_early < 1e-7, wdev_early, "<1e-7")
    check("MF2 P_R two-field = single-field MS after crossing", float(np.max(np.abs(PRs[late]/PR1[late] - 1))) < 1e-6,
          float(np.max(np.abs(PRs[late]/PR1[late] - 1))), "<1e-6")
    check("MF3 massless spectator P_chichi/(H_k/2pi)^2 - 1 within 5 eps_k", abs(ratio_cc - 1) < 5*eps_c,
          {"ratio-1": ratio_cc - 1, "eps_k": eps_c}, "|.| < 5 eps_k")
    check("MF3 cross spectrum phi-chi zero", float(np.max(Ppc/np.sqrt(Ppp*Pcc))) < 1e-12,
          float(np.max(Ppc/np.sqrt(Ppp*Pcc))), "<1e-12")
    res["S"] = {"k": k, "Nc": Nc, "Hc": Hc, "eps_c": eps_c, "N": Nout.tolist(), "PR": PRs.tolist(),
                "PR_single": PR1.tolist(), "Pchichi": Pcc.tolist(), "wronskian_dev": wdev}

    # ---------------- case T: double quadratic with a turn
    mT = quad2(1.0, 9.0)
    p0 = np.array([2.2, 2.2])
    H0 = mT.hubble(p0, np.zeros(2))
    pi0 = -mT.dV(p0)/(3*H0)
    bg = mT.background(p0, pi0, 120.0)
    Nend = float(bg.t[-1])
    Nc = 5.0
    yc = bg.sol(Nc)
    Hc = mT.hubble(yc[:2], yc[2:])
    k = math.exp(Nc)*Hc
    N0 = max(Nc - math.log(200.0), 0.0)
    y0 = bg.sol(N0)
    Nout = np.linspace(N0 + 0.01, Nend - 1e-6, 400)
    st = mT.modes(k, y0, N0, Nout[-1], Nout)
    spT = [T.spectra(k, s, mT) for s in st]
    PRt = np.array([s["PR"] for s in spT])
    PSt = np.array([s["PS"] for s in spT])
    wdevT = max(s["wronskian_dev"] for s in spT)
    wrelT = max(s["wronskian_rel"] for s in spT)
    wdevT_early = max(s["wronskian_dev"] for s, N in zip(spT, Nout) if N <= Nc + 1)
    PdN = (Hc/(2*math.pi))**2*16*math.pi**2*(yc[0]**2 + yc[1]**2)
    # turn rate: angle of the background velocity
    ang = []
    for N in Nout:
        yy = bg.sol(N)
        ang.append(math.atan2(yy[3], yy[2]))
    check("MF1 (as written) Wronskian absolute < 1e-7 at all times (case T)", wdevT < 1e-7, wdevT, "<1e-7 [failed as written]")
    check("MF1a Wronskian relative to its terms < 1e-8 (case T)", wrelT < 1e-8, wrelT, "<1e-8")
    check("MF1b Wronskian absolute < 1e-7 up to N_k + 1 (case T)", wdevT_early < 1e-7, wdevT_early, "<1e-7")
    check("MF4 double quadratic: final P_R / delta-N within 5 per cent", abs(PRt[-1]/PdN - 1) < 0.05,
          float(PRt[-1]/PdN - 1), "|.|<0.05")
    i5 = np.argmin(np.abs(Nout - (Nc + 5)))
    check("MF4 R grows on super-Hubble scales through the turn (P_R end / P_R(N_c+5) > 2)",
          PRt[-1]/PRt[i5] > 2, float(PRt[-1]/PRt[i5]), ">2")
    # kick factors reduce to the single-field code's for n = 1
    pi1, H1 = 0.0297300406808996935, 1.0
    kf = T.kick_factors([pi1], H1)
    eps1 = 4*math.pi*pi1**2/H1**2
    # code: Khat += -eps1 I_R, I_Q = (Pi/H) I_R -> c_K I_Q = -4 pi Pi/H (Pi/H) I_R = -eps1 I_R
    check("MF5 n = 1 kick factors equal the release's (Khat, At, Pi)",
          abs(kf["c_K"][0]*pi1/H1 + eps1) < 1e-15 and abs(kf["c_A"][0]*pi1/H1 - eps1) < 1e-15,
          {"c_K*Pi/H": kf["c_K"][0]*pi1/H1, "-eps1": -eps1}, "equal")
    res["T"] = {"k": k, "Nc": Nc, "Hc": Hc, "Nend": Nend, "PdN": PdN, "N": Nout.tolist(), "PR": PRt.tolist(),
                "PS": PSt.tolist(), "angle": ang, "wronskian_dev": wdevT, "final_ratio": float(PRt[-1]/PdN)}
    with open(os.path.join(outdir, "mf_ref.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    cols = figstyle.series_colors(4)
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.3))
    ax = axs[0]
    NS = np.array(res["S"]["N"])
    ax.semilogy(NS - res["S"]["Nc"], np.array(res["S"]["Pchichi"])/(res["S"]["Hc"]/(2*math.pi))**2, color=cols[0],
                label=r"$P_{\chi\chi}/(H_k/2\pi)^2$")
    ax.semilogy(NS - res["S"]["Nc"], np.array(res["S"]["PR"])/np.array(res["S"]["PR"])[-1], color=cols[1],
                label=r"$P_\mathcal{R}/P_\mathcal{R}(\mathrm{end})$")
    ax.axhline(1, color="0.5", lw=0.7)
    ax.set_xlabel(r"$N-N_k$")
    ax.set_title("(a) inflaton + massless spectator", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    ax.semilogy(NS - res["S"]["Nc"], np.abs(np.array(res["S"]["PR"])/np.array(res["S"]["PR_single"]) - 1) + 1e-17,
                color=cols[2])
    ax.set_xlabel(r"$N-N_k$")
    ax.set_ylabel(r"$|P_\mathcal{R}^{2\,\rm field}/P_\mathcal{R}^{1\,\rm field}-1|$")
    ax.set_title("(b) single-field limit", fontsize=9)
    ax = axs[2]
    NT = np.array(res["T"]["N"])
    ax.semilogy(NT, np.array(res["T"]["PR"])/res["T"]["PdN"], color=cols[0], label=r"$P_\mathcal{R}/P^{\delta N}$")
    ax.semilogy(NT, np.array(res["T"]["PS"])/res["T"]["PdN"], color=cols[1], label=r"$P_s/P^{\delta N}$")
    ax.axhline(1, color="0.5", lw=0.7)
    ax2 = ax.twinx()
    ax2.plot(NT, np.degrees(np.unwrap(res["T"]["angle"])), color=cols[3], lw=0.8)
    ax2.set_ylabel("direction of motion (deg)", fontsize=7)
    ax.set_xlabel(r"$N$")
    ax.set_title("(c) double quadratic, $m_2/m_1=9$", fontsize=9)
    ax.set_ylim(1e-4, 1e1)
    ax.legend(fontsize=6, frameon=False, loc="lower left")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_mf_ref"))
    nfail = sum(1 for t in res["tests"] if not t["pass"] and "[failed as written]" not in t["want"])
    print(f"{len(res['tests']) - nfail} of {len(res['tests'])} tests pass")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
