#!/usr/bin/env python3
"""Batch 56, prediction P56-5 (tracks/F-hills/JOURNAL.md), PHASE_PLAN option (c), first pass:
the three-body state each NR passage reached at t_ref (trackers: coordinate positions and
velocities of m1, m2, M) continued in Newtonian gravity and at 1PN (EIH) to 200 M; fates by the
proxies of b46_newton_phase.fate ('pair<1', 'm1->M', 'm2->M', member energies with M at 200 M),
compared with each run's own NR fate under the same proxies. Reference solutions of ordinary
differential equations (decision 0010).
Runs: A + A2 (m/16) and C + C2 (m/12), joined by b11_cards. Masses: 'bare' (deck: 0.125, 0.125, 1)
or 'horizon' (0.1278, 0.1278, 1.0043: area masses near t = 0 and 110 M, JOURNAL l. 213, batch 46).
Output (--out): b56_state_continue.json, fig_b56_state_continue.{png,pdf}.
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.integrate import solve_ivp  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/eih"))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/stage/G0/checks"))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/nr_first/scripts"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import eih  # noqa: E402
import b11_cards as bc  # noqa: E402
import b46_newton_phase as nph  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

T_END = 200.0
T_REFS = (40.0, 60.0, 80.0, 100.0, 120.0)
MASSES = {"bare": np.array([0.125, 0.125, 1.0]), "horizon": np.array([0.1278, 0.1278, 1.0043])}
NR_FATE = {"A": "m1->M", "C": "pair<1"}  # common horizon m1 + M at 137.5 M (A); members at 137.75 M (C)
MESH = {"A": "m/16 (A + A2)", "C": "m/12 (C + C2)"}


def state_at(tr, T):
    x = np.array([[np.interp(T, tr[n]["t"], tr[n]["x"][:, c]) for c in range(3)] for n in (0, 1, 2)])
    v = np.array([[np.interp(T, tr[n]["t"], tr[n]["v"][:, c]) for c in range(3)] for n in (0, 1, 2)])
    return x, v


def integrate(x0, v0, m, c2inv, t0):
    def rhs(_t, y):
        x = y[:9].reshape(3, 3)
        v = y[9:].reshape(3, 3)
        return np.concatenate([v.ravel(), np.asarray(eih.accel(x, v, m, c2inv=c2inv)).ravel()])

    def close(_t, y):
        x = y[:9].reshape(3, 3)
        return min(np.linalg.norm(x[0] - x[1]) - 0.3, np.linalg.norm(x[0] - x[2]) - 0.5,
                   np.linalg.norm(x[1] - x[2]) - 0.5)
    close.terminal = True
    t = np.arange(t0, T_END + 1e-9, 0.1)
    t = t[t <= T_END]
    s = solve_ivp(rhs, (t0, T_END), np.concatenate([x0.ravel(), v0.ravel()]), method="DOP853",
                  t_eval=t, rtol=1e-11, atol=1e-13, events=close)
    return s.t, s.y.T


def nr_series(tr):
    t = tr[0]["t"]
    X = np.stack([np.stack([np.interp(t, tr[n]["t"], tr[n]["x"][:, c]) for c in range(3)], 1) for n in (0, 1, 2)], 1)
    return t, np.linalg.norm(X[:, 0] - X[:, 1], axis=1), np.linalg.norm(X[:, 0] - X[:, 2], axis=1), \
        np.linalg.norm(X[:, 1] - X[:, 2], axis=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    res = {"nr_fate": NR_FATE, "rows": []}
    curves = {}
    for run in ("A", "C"):
        tr = bc.trackers(run)
        tn, s01n, d0n, d1n = nr_series(tr)
        curves[run] = {"nr": (tn, s01n, d0n, d1n)}
        for T in T_REFS:
            x0, v0 = state_at(tr, T)
            for law, c2 in (("newton", 0.0), ("eih", 1.0)):
                for mlab, m in MASSES.items():
                    t, Y = integrate(x0, v0, m, c2, T)
                    f = nph.fate(t, Y, m)
                    X = Y[:, :9].reshape(-1, 3, 3)
                    s01 = np.linalg.norm(X[:, 0] - X[:, 1], axis=1)
                    k = t <= T + 10.0
                    dev10 = float(np.max(np.abs(s01[k] - np.interp(t[k], tn, s01n))))
                    row = {"run": run, "t_ref": T, "law": law, "mass": mlab, "fate": f["fate"],
                           "agrees_with_own_nr": f["fate"] == NR_FATE[run], "t_end": float(t[-1]),
                           "s01_min": f["s01_min"], "t_s01_min": f["t_s01_min"], "d0_min": f["d0_min"],
                           "d1_min": f["d1_min"], "max_dev_s01_first10M": dev10}
                    res["rows"].append(row)
                    print(run, T, law, mlab, f["fate"], round(dev10, 3), flush=True)
                    if mlab == "bare":
                        curves[run][(T, law)] = (t, s01)
    # P56-5b: A and C agree at t_ref = 40 for each law and mass
    res["P56-5b"] = {f"{law}/{ml}": [r["fate"] for r in res["rows"] if r["t_ref"] == 40.0 and r["law"] == law
                                      and r["mass"] == ml] for law in ("newton", "eih") for ml in MASSES}
    with open(os.path.join(o.out, "b56_state_continue.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    fs.use_style()
    fig, axs = plt.subplots(2, 2, figsize=(7.6, 6.0), sharex=True)
    cols = fs.series_colors(len(T_REFS))
    for j, run in enumerate(("A", "C")):
        tn, s01n, _, _ = curves[run]["nr"]
        for i, law in enumerate(("newton", "eih")):
            ax = axs[i, j]
            ax.plot(tn, s01n, color="k", lw=1.6, label=f"NR {MESH[run]}")
            for c, T in zip(cols, T_REFS):
                t, s01 = curves[run][(T, law)]
                ax.plot(t, s01, color=c, lw=1.0, label=f"{law} from {T:g} M")
            ax.axhline(1.0, color="0.6", lw=0.6, ls=":")
            ax.set_ylim(0, 8)
            ax.set_title(f"{MESH[run]}: {law} continued (bare masses)", fontsize=8)
            if j == 0:
                ax.set_ylabel(r"$|x_1 - x_2|$ [$M$]")
            if i == 1:
                ax.set_xlabel(r"$t$ [$M$]")
            ax.legend(fontsize=5.5, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(o.out, "fig_b56_state_continue"))
    print(json.dumps(res["P56-5b"], indent=1))


if __name__ == "__main__":
    main()
