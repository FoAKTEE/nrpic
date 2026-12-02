#!/usr/bin/env python3
"""Linear (Mukhanov-Sasaki) curvature spectrum of paper B's inflection potential over the whole k range.

Reuses the track's mode integration (`usr/scripts/usr_reference.py`: Bunch-Davies data `bunch_davies`, the MS
equation `ms_vector`, the potential of P1:409-413) with a background of this package that (i) can start earlier
than the reference's N0 (phi = -1.2), so that modes far below the box start inside the horizon, and (ii) runs to the
end of inflation (eps1 = 1). Units: k in a* H* (the box unit, |n| = k for L = 2 pi), N* where phi = phi_star of the
reference (usr_reference.json T1).

S1 (JOURNAL entry 2): with the reference's own initial condition (phi = -1.2, slow-roll velocity, N0 = 0) and its
procedure (Bunch-Davies at N0 for every shell n^2 <= 4096, to N_f = N* + 10), the spectrum must equal
usr/results/usr_spectrum_Nf.csv within 1e-6 and H* the reference's within 1e-10.

Usage: usr_linear.py OUTDIR  -> OUTDIR/usr_linear.json, OUTDIR/usr_linear_spectrum.csv, OUTDIR/fig_usr_linear.{pdf,png}
"""
import json
import os
import sys
import time

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TRK, "usr", "scripts"))
import usr_reference as U  # noqa: E402   (the track's mode integration and potential)
import figstyle as fs  # noqa: E402

REF_JSON = os.path.join(TRK, "usr", "results", "usr_reference.json")
REF_CSV = os.path.join(TRK, "usr", "results", "usr_spectrum_Nf.csv")


def V_and_dV(x):
    """P1:409 potential in Planck units, closed form (the transcription of usr_reference.code_potential)."""
    return U.code_potential(x, U.LAM, U.VEV)


class Bg:
    """Friedmann + Klein-Gordon in e-folds; state(n) as usr_reference.Background.state; n_star, h_star."""

    def __init__(self, phi_i, phi_star, n_max=200.0):
        v0, dv0 = V_and_dV(phi_i)

        def rhs(n, y):
            f, fn = y
            e1 = 0.5 * fn * fn
            v, dv = V_and_dV(f)
            h2 = v / (3.0 - e1)
            return [fn, -(3.0 - e1) * fn - dv / h2]

        def end(n, y):
            return 0.5 * y[1] * y[1] - 1.0
        end.terminal = True
        self.sol = solve_ivp(rhs, (0.0, n_max), [phi_i, -dv0 / v0], method="DOP853", rtol=1e-13,
                             atol=[1e-16, 1e-18], dense_output=True, events=end)
        self.n_end = float(self.sol.t[-1])
        from scipy.optimize import brentq
        ng = np.linspace(0.0, self.n_end, 20001)
        ph = self.sol.sol(ng)[0]
        i = int(np.argmax(ph >= phi_star))
        self.n_star = brentq(lambda n: self.sol.sol(n)[0] - phi_star, ng[i - 1], ng[i], xtol=1e-14)
        self.h_star = float(self.state(self.n_star)["H"])

    def state(self, n):
        f, fn = self.sol.sol(n)
        e1 = 0.5 * fn * fn
        v, dv = V_and_dV(f)
        h2 = v / (3.0 - e1)
        fnn = -(3.0 - e1) * fn - dv / h2
        return dict(phi=f, phiN=fn, phiNN=fnn, eps1=e1, eps2=-2.0 * fnn / fn, H=np.sqrt(h2))

    def lnaH(self, n):
        """ln(a H/(a* H*))."""
        return (n - self.n_star) + np.log(self.state(n)["H"] / self.h_star)


def delta_of(k_pl, r):
    return k_pl ** 3 * np.abs(r) ** 2 / (2.0 * np.pi ** 2)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    ref = json.load(open(REF_JSON))
    phi_star = ref["T1"]["phi_star"]
    res = {}

    # ---------------- S1: the reference's procedure with this background
    bgA = Bg(U.PHI0, phi_star)
    res["S1_bg"] = dict(n_star=bgA.n_star, n_star_ref=U.DN_STAR, h_star=bgA.h_star, h_star_ref=ref["T1"]["H_star"],
                        rel_h=bgA.h_star / ref["T1"]["H_star"] - 1.0, n_end_minus_nstar=bgA.n_end - bgA.n_star)
    csv = np.loadtxt(REF_CSV, delimiter=",")
    n2, kc, dref = csv[:, 0], csv[:, 1], csv[:, 4]
    kpl = kc * bgA.h_star
    # the reference starts at N = 0 with N* = 3: use this background's N* - 3 for the start
    nA0 = bgA.n_star - U.DN_STAR
    r0, rn0 = U.bunch_davies(bgA, kpl, nA0)
    rs, rns, _ = U.ms_vector(bgA, kpl, nA0, bgA.n_star, r0, rn0, [bgA.n_star])
    rf, _, _ = U.ms_vector(bgA, kpl, bgA.n_star, bgA.n_star + U.DN_SIM, rs[:, 0], rns[:, 0],
                           [bgA.n_star + U.DN_SIM])
    dA = delta_of(kpl, rf[:, 0])
    rel = dA / dref - 1.0
    res["S1"] = dict(nshells=int(n2.size), max_abs_rel=float(np.max(np.abs(rel))),
                     rms_rel=float(np.sqrt(np.mean(rel ** 2))), nstar_offset=float(bgA.n_star - U.DN_STAR))
    res["S1"]["pass"] = bool(res["S1"]["max_abs_rel"] <= 1e-6 and abs(res["S1_bg"]["rel_h"]) <= 1e-10)
    print("S1", json.dumps(res["S1"]), json.dumps(res["S1_bg"]), flush=True)

    # ---------------- the whole range: early start, Bunch-Davies at k/(aH) = 200 per batch, read when frozen
    bg = Bg(-1.8, phi_star)
    res["bg_wide"] = dict(phi_i=-1.8, n_star=bg.n_star, h_star=bg.h_star, rel_h_to_ref=bg.h_star / ref["T1"]["H_star"] - 1,
                          n_end_minus_nstar=bg.n_end - bg.n_star)
    print("bg", json.dumps(res["bg_wide"]), flush=True)
    nn = np.linspace(0.0, bg.n_end, 400001)
    lah = bg.lnaH(nn)                       # monotonic during inflation
    lnk = np.arange(np.log(0.05), np.log(3.0e4) + 1e-9, 0.01)
    kap = np.exp(lnk)
    n_cross = np.interp(lnk, lah, nn)
    keep = n_cross + 4.0 < bg.n_end
    kap, lnk, n_cross = kap[keep], lnk[keep], n_cross[keep]
    delta = np.zeros(kap.size)
    drift = np.zeros(kap.size)
    n_read = np.zeros(kap.size)
    batch = 25
    for i in range(0, kap.size, batch):
        kb = kap[i:i + batch]
        kp = kb * bg.h_star
        n_in = float(np.interp(np.log(kb[-1] / 200.0), lah, nn))
        if n_in < 0.0:
            raise RuntimeError(f"background starts too late for k = {kb[-1]}")
        n_out = min(bg.n_end - 0.5, max(bg.n_star + U.DN_SIM, float(n_cross[i + kb.size - 1]) + 7.0))
        r0, rn0 = U.bunch_davies(bg, kp, n_in)
        r, _, _ = U.ms_vector(bg, kp, n_in, n_out, r0, rn0, [n_out - 0.5, n_out])
        d = delta_of(kp[:, None], r)
        delta[i:i + kb.size] = d[:, 1]
        drift[i:i + kb.size] = np.log(d[:, 1] / d[:, 0])
        n_read[i:i + kb.size] = n_out
    # same procedure at the box shells for the comparison with S1's spectrum (initial-condition effect)
    sel = np.arange(0, n2.size, 1)
    kp_s = kc[sel] * bg.h_star
    ds = np.zeros(sel.size)
    for i in range(0, sel.size, 200):
        kb = kc[sel][i:i + 200]
        n_in = float(np.interp(np.log(kb[-1] / 200.0), lah, nn))
        r0, rn0 = U.bunch_davies(bg, kb * bg.h_star, n_in)
        r, _, _ = U.ms_vector(bg, kb * bg.h_star, n_in, bg.n_star + U.DN_SIM, r0, rn0, [bg.n_star + U.DN_SIM])
        ds[i:i + kb.size] = delta_of(kb * bg.h_star, r[:, 0])
    rel_ic = ds / dref - 1.0
    ip = int(np.argmax(delta))
    res["wide"] = dict(k_min=float(kap[0]), k_max=float(kap[-1]), dlnk=0.01, n=int(kap.size),
                       peak_k=float(kap[ip]), peak_delta=float(delta[ip]),
                       max_abs_drift_last_half_efold=float(np.max(np.abs(drift))),
                       box_shells_vs_reference_max_abs_rel=float(np.max(np.abs(rel_ic))),
                       box_shells_vs_reference_rms_rel=float(np.sqrt(np.mean(rel_ic ** 2))),
                       delta_at=dict((str(x), float(np.exp(np.interp(np.log(x), lnk, np.log(delta)))))
                                     for x in (1, 8, 16, 32, 64, 100, 200, 500, 1000)))
    res["wall_s"] = time.time() - t0
    with open(os.path.join(out, "usr_linear.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    with open(os.path.join(out, "usr_linear_spectrum.csv"), "w") as fp:
        fp.write("# k (a* H* units = |n| of the box), Delta_zeta linear MS (frozen), N_cross - N*, N_read - N*,"
                 " ln drift over the last half e-fold\n")
        for a, b, c, d, e in zip(kap, delta, n_cross - bg.n_star, n_read - bg.n_star, drift):
            fp.write(f"{a:.10e},{b:.10e},{c:.8f},{d:.8f},{e:.3e}\n")

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.3))
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.15, top=0.95, wspace=0.3)
    ax = axs[0]
    ax.plot(kap, delta, color=fs.PAL["red"], label="MS, this package (whole range)")
    ax.plot(kc, dref, color=fs.PAL["blue"], ls=":", lw=2.0, label="usr_spectrum_Nf.csv (box shells)")
    ax.axvspan(1, 64, color="0.5", alpha=0.12)
    ax.axvline(32, color="0.5", lw=0.8, ls="--")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"$k/(a_*H_*)$")
    ax.set_ylabel(r"$\Delta_\zeta(k)$")
    ax.legend(loc="lower right", fontsize=8)
    ax = axs[1]
    ax.plot(kc, np.abs(rel), color=fs.PAL["red"], label="S1: reference procedure, this background")
    ax.plot(kc[sel], np.abs(rel_ic), color=fs.PAL["yellow"], label="early start, BD at k/aH = 200")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel(r"$|\Delta/\Delta_{\rm ref}-1|$")
    ax.legend(loc="upper left", fontsize=8)
    fs.save(fig, os.path.join(out, "fig_usr_linear"))
    print(json.dumps(res["wide"], indent=1))


if __name__ == "__main__":
    main()
