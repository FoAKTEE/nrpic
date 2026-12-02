#!/usr/bin/env python3
"""Conditioning of the frozen power of a shell with respect to the mode's state at a given time
(route 3 of f4ref, the deck's table potential): how much the late power P(N* + 12) changes when, at
the time N, R_k is multiplied by (1 + eps) or eps R_k is added to dR_k/dN.

    dlnP/dlnR        = (P[R(1+eps)] / P - 1) / eps
    dlnP/d(R'/R)     = (P[R' + eps R] / P - 1) / eps

A large second number means that an absolute error of the mode's velocity made at that time (by the
step, the mesh, the kicks) is amplified in the final power: in Starobinsky's model the shells near the
dip (k << k0) come out of a cancellation between the constant and the growing parts of R through the
kink (JOURNAL entry 8).

    python3 sens.py OUTDIR
writes OUTDIR/sens.json and the figure fig_f4_sens (box R and box S decks of the 32^3 set)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f4ref as F  # noqa: E402

EPS = 1e-6
OFFSETS = (-0.5, -0.2, 0.3, 1.0, 2.0)      # N - N_kink at which the state is perturbed
LATE = 12.0                                 # P read at N* + LATE


def from_state(ref, kp, n0, y0, n1):
    """Background and mode from the state y0 at n0 to n1, segment by segment (the sharp kink split)."""
    y = np.array(y0, dtype=float)
    for a, b, s, br in ref.segs:
        if b <= n0:
            continue
        lo, hi = max(a, n0), min(b, n1)
        if hi <= lo:
            continue
        sol = ref._ivp(lambda n, yy: ref._rhs_mode(n, yy, kp, br), (lo, hi), y, method="DOP853",
                       rtol=ref.rtol*10, atol=1e-30, max_step=0.01 if not ref.sharp else np.inf)
        y = sol.y[:, -1]
        if hi >= n1:
            break
    return y[2] + 1j*y[3]


def table(case, shells):
    ref = F.MSReference(F.Potential("table", delta=case["delta_planck"]), phi_star=case["phi_star_planck"],
                        n_post=LATE + 2.0)
    n1 = ref.n_star + LATE
    k0 = ref.k_of_kappa(1.0)
    rows = []
    for q in shells:
        kc = np.sqrt(q)
        kp = kc*ref.h_star
        for off in OFFSETS:
            n0 = ref.n_kink + off
            if n0 <= ref.n_star:
                continue
            r, d = ref.mode(kc, [n0])
            st = ref.state(n0)
            y0 = [st["phi"], st["dphidn"], r[0].real, r[0].imag, d[0].real, d[0].imag]
            rf = from_state(ref, kp, n0, y0, n1)
            y = list(y0)
            y[2] *= 1 + EPS
            y[3] *= 1 + EPS
            rq = from_state(ref, kp, n0, y, n1)
            y = list(y0)
            y[4] += EPS*r[0].real
            y[5] += EPS*r[0].imag
            rp = from_state(ref, kp, n0, y, n1)
            rows.append(dict(n2=int(q), kap=float(kc/k0), n_minus_nkink=off,
                             dlnP_dlnR=float((abs(rq)**2/abs(rf)**2 - 1)/EPS),
                             dlnP_dvel=float((abs(rp)**2/abs(rf)**2 - 1)/EPS),
                             vel_over_R=float(abs(d[0])/abs(r[0]))))
            print(f"n2={q:3d} kap={kc/k0:.4f} N-Nk={off:+.1f}: dlnP/dlnR={rows[-1]['dlnP_dlnR']:+.3g} "
                  f"dlnP/d(R'/R)={rows[-1]['dlnP_dvel']:+.3g} |R'/R|={rows[-1]['vel_over_R']:.2e}", flush=True)
    return rows


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    inp = os.path.join(HERE, "..", "inputs")
    res = {}
    for name in ("R32b_w02_c05", "S32_w02_c05"):
        case = json.load(open(os.path.join(inp, name + ".json")))
        print(name, flush=True)
        res[name] = table(case, [1, 2, 3, 4, 9, 16, 36, 64])
    with open(os.path.join(out, "sens.json"), "w") as fp:
        json.dump(dict(eps=EPS, late=LATE, offsets=OFFSETS, rows=res), fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    fig = plt.figure(figsize=(fs.FULL_WIDTH, 3.4))
    ax = fig.add_axes([0.09, 0.15, 0.88, 0.68])
    cols = {-0.5: fs.PAL["blue"], -0.2: fs.PAL["red"], 0.3: fs.PAL["orange"], 1.0: fs.PAL["green"],
            2.0: fs.PAL["yellow"]}
    for name, mk in (("R32b_w02_c05", "o"), ("S32_w02_c05", "s")):
        rows = res[name]
        for off in OFFSETS:
            sel = [r for r in rows if r["n_minus_nkink"] == off]
            if not sel:
                continue
            ax.loglog([r["kap"] for r in sel], [abs(r["dlnP_dvel"]) for r in sel], mk + "-", ms=3,
                      color=cols[off], label=f"{'box R' if name[0] == 'R' else 'box S'}, N - N_kink = {off:+.1f}")
    ax.axvline(0.03834, **fs.MASK_LINE)
    ax.set_xlabel(r"$k/k_0$")
    ax.set_ylabel(r"$|d\ln P_{\rm late}/d(R'/R)|$")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=4, frameon=False, fontsize=7)
    fs.save(fig, os.path.join(out, "fig_f4_sens"))
    plt.close(fig)


if __name__ == "__main__":
    main()
