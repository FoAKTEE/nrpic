#!/usr/bin/env python3
"""Batch 46, prediction N46 (tracks/F-hills/JOURNAL.md): how sensitive is the fate of the passage
P1b (q = 4, a_b = 5, r_p = 9.8, D = 1.23) to the binary's orbital phase, in the full Newtonian
three-body problem from the deck (bare masses, deck state; lead_checks.newton_full, DOP853,
rtol 1e-12)? And how large is the phase difference of the pair between the NR meshes m/12 (C + C2)
and m/16 (A + A2) before the encounter?

The binary's internal state is rotated about its barycentre by delta (relative position and
relative velocity, about the z axis); barycentre position and velocity, and M, are unchanged.
Fates by 200 M (Newtonian point masses do not merge; proxies, labelled as such):
  'pair<1'   : members closer than 1.0 M at some time (merger proxy; NR members' area radii 0.25 M)
  'm1->M', 'm2->M' : member within 1.5 M of M (capture proxy; M's area radius 2 M, coordinate ~1)
  otherwise at 200 M: each member's two-body energy with M, 'b' bound / 'u' unbound, as 'm1u m2b'.
NR pair phase: angle of the m1 - m2 vector from the trackers (coordinate quantity), unwrapped.
Output (--out): b46_newton_phase.json, fig_b46_newton_phase.{png,pdf}.
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/stage/G0/checks"))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/nr_first/scripts"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import lead_checks as lc  # noqa: E402
import b11_cards as bc  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

DECK = os.path.join(WT, "tracks/F-hills/binary_conv/inputs/p1b_R16n.athinput")


def rotate_pair(m, x, p, delta):
    v = p / m[:, None]
    mb = m[0] + m[1]
    xc = (m[0] * x[0] + m[1] * x[1]) / mb
    vc = (m[0] * v[0] + m[1] * v[1]) / mb
    c, s = np.cos(delta), np.sin(delta)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    x2, v2 = x.copy(), v.copy()
    for i in (0, 1):
        x2[i] = xc + R @ (x[i] - xc)
        v2[i] = vc + R @ (v[i] - vc)
    return x2, v2 * m[:, None]


def fate(t, Y, m):
    X = Y[:, :9].reshape(-1, 3, 3)
    V = Y[:, 9:].reshape(-1, 3, 3)
    s01 = np.linalg.norm(X[:, 0] - X[:, 1], axis=1)
    d = [np.linalg.norm(X[:, i] - X[:, 2], axis=1) for i in (0, 1)]
    out = {"s01_min": float(s01.min()), "t_s01_min": float(t[np.argmin(s01)]),
           "d0_min": float(d[0].min()), "d1_min": float(d[1].min())}
    E = []
    for i in (0, 1):
        mu = m[i] * m[2] / (m[i] + m[2])
        dv = V[-1, i] - V[-1, 2]
        E.append(float(mu * 0.5 * dv @ dv - m[i] * m[2] / d[i][-1]))
    out["E_end"] = E
    if s01.min() < 1.0:
        lab = "pair<1"
    elif d[0].min() < 1.5:
        lab = "m1->M"
    elif d[1].min() < 1.5:
        lab = "m2->M"
    else:
        lab = f"m1{'b' if E[0] < 0 else 'u'} m2{'b' if E[1] < 0 else 'u'}"
    out["fate"] = lab
    return out


def nr_phase(name):
    tr = bc.trackers(name)
    t, s, ph, _ = bc.pair(tr, 0, 1)
    return t, s, ph


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    ap.add_argument("--coarse", type=float, default=3.0, help="step of the full scan [deg]")
    ap.add_argument("--fine", type=float, default=0.5, help="step of the scan within +-15 deg [deg]")
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    m, x, p = lc.read_athinput(DECK)
    deltas = sorted(set(np.round(np.arange(-180, 180, o.coarse), 6)) |
                    set(np.round(np.arange(-15, 15 + 1e-9, o.fine), 6)))
    rows = []
    for dd in deltas:
        x2, p2 = rotate_pair(m, x, p, np.radians(dd))
        t, Y = lc.newton_full(m, x2, p2, t_end=200.0, nout=2001)
        f = fate(t, Y, m)
        f["delta_deg"] = float(dd)
        rows.append(f)
    fates = sorted({r["fate"] for r in rows})
    res = {"deck": DECK, "n": len(rows), "fates": fates, "rows": rows,
           "fate_at_0": next(r["fate"] for r in rows if r["delta_deg"] == 0.0)}
    # fate intervals within +-15 deg
    near = [r for r in rows if abs(r["delta_deg"]) <= 15]
    changes = [(a["delta_deg"], b["delta_deg"], a["fate"], b["fate"]) for a, b in zip(near[:-1], near[1:])
               if a["fate"] != b["fate"]]
    res["fate_changes_within_15deg"] = changes
    res["fraction_by_fate_full_circle"] = {fl: sum(r["fate"] == fl for r in rows if (r["delta_deg"] % o.coarse) == 0)
                                           / max(1, sum((r["delta_deg"] % o.coarse) == 0 for r in rows)) for fl in fates}
    # NR phase difference between the meshes
    tA, sA, phA = nr_phase("A")
    tC, sC, phC = nr_phase("C")
    tt = np.arange(5.0, 130.0, 0.5)
    dph = np.degrees(np.interp(tt, tC, phC) - np.interp(tt, tA, phA))
    res["nr_phase_m12_minus_m16_deg"] = {f"{T:g}": float(np.interp(T, tt, dph)) for T in (20, 40, 60, 80, 100, 120)}
    with open(os.path.join(o.out, "b46_newton_phase.json"), "w") as f:
        json.dump(res, f, indent=1)

    fs.use_style()
    fig, axs = plt.subplots(2, 1, figsize=(6.6, 6.2))
    cols = {fl: c for fl, c in zip(fates, [fs.PAL["blue"], fs.PAL["red"], fs.PAL["orange"], "#7B3FA0", "k",
                                           "0.5", "#2a9d8f", "#e9c46a"])}
    for ax, lim in ((axs[0], 180), (axs[1], 15)):
        for fl in fates:
            dd = [r["delta_deg"] for r in rows if r["fate"] == fl and abs(r["delta_deg"]) <= lim]
            sm = [r["s01_min"] for r in rows if r["fate"] == fl and abs(r["delta_deg"]) <= lim]
            ax.plot(dd, sm, "o", ms=3, color=cols[fl], label=fl)
        ax.axvline(0, color="0.5", lw=0.6, ls=":")
        ax.set_yscale("log")
        ax.set_ylabel(r"min $|x_1 - x_2|$ to 200 M [$M$]")
        ax.set_xlim(-lim, lim)
    axs[0].legend(fontsize=6, ncol=3, title="Newtonian fate by 200 M (proxies)", title_fontsize=6)
    axs[1].set_xlabel(r"rotation $\delta$ of the binary's phase [deg] (0 = deck)")
    for T, v in res["nr_phase_m12_minus_m16_deg"].items():
        if T in ("60", "100"):
            axs[1].axvline(v, color="#7B3FA0", lw=0.8, ls="--")
            axs[1].text(v, axs[1].get_ylim()[1] * 0.6, f"NR m/12-m/16\nat {T} M", fontsize=5, color="#7B3FA0")
    axs[0].set_title("P1b in Newtonian three-body: fate against the binary phase", fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(o.out, "fig_b46_newton_phase"))
    print(json.dumps({k: res[k] for k in res if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
