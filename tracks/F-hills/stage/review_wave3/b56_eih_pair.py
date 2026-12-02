#!/usr/bin/env python3
"""Batch 56, prediction P56-4 (tracks/F-hills/JOURNAL.md): the pair alone of P1/P1b from the deck's
data as a two-body problem, Newtonian and 1PN (EIH, tracks/F-hills/eih/eih.py accel), against the
NR pair alone at m/16 (R16n + B + B2) and m/12 (R12 + B12 = q0129, read while it runs).
Reference solution of ordinary differential equations (decision 0010); nothing here is a
simulation code.

Variants: law newton | eih; reading of the Bowen-York momenta 'velocity' (v = p/m) or 'canonical'
(EIH canonical momenta inverted, eih.velocities_from_momenta); masses 'bare' (0.125, the deck) or
'horizon' (0.1278, the members' area mass at t = 0, JOURNAL l. 213). Coordinates are taken as the
deck's (no map from puncture to harmonic coordinates: the spread over the variants stands for
that ambiguity, said in P56-4).
Output (--out): b56_eih_pair.json, fig_b56_eih_pair.{png,pdf}.
"""
import argparse
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.integrate import solve_ivp  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/eih"))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/nr_first/scripts"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import eih  # noqa: E402
import b11_cards as bc  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

DECK = os.path.join(WT, "tracks/F-hills/binary_conv/inputs/bin_m16.athinput")
bc.RUNS["B12"] = f"{bc.S}/F-20261201-132855-a0e2e04"
bc.CHAIN["R12x"] = ["R12", "B12"]
T_END = 140.0


def deck_state():
    txt = open(DECK).read()
    g = {k: float(v) for k, v in re.findall(r"^(comp[01]_\w+)\s*=\s*([-0-9.eE+]+)", txt, re.M)}
    x = np.array([[g[f"comp{c}_x{i}"] for i in (1, 2, 3)] for c in (0, 1)])
    p = np.array([[g[f"comp{c}_p{i}"] for i in (1, 2, 3)] for c in (0, 1)])
    m = np.array([g["comp0_mass"], g["comp1_mass"]])
    return x, p, m


def integrate(x0, v0, m, c2inv):
    def rhs(_t, y):
        x = y[:6].reshape(2, 3)
        v = y[6:].reshape(2, 3)
        a = eih.accel(x, v, m, c2inv=c2inv)
        return np.concatenate([v.ravel(), np.asarray(a).ravel()])
    t = np.arange(0.0, T_END + 1e-9, 0.05)
    s = solve_ivp(rhs, (0.0, T_END), np.concatenate([x0.ravel(), v0.ravel()]), method="DOP853",
                  t_eval=t, rtol=1e-11, atol=1e-13)
    x = s.y[:6].T.reshape(-1, 2, 3)
    d = x[:, 0] - x[:, 1]
    return s.t, np.linalg.norm(d, axis=1), np.unwrap(np.arctan2(d[:, 1], d[:, 0]))


def first_min(t, s, t0=5.0):
    k = np.where(t >= t0)[0]
    for j in k[1:-1]:
        if s[j] < s[j - 1] and s[j] <= s[j + 1]:
            return float(t[j]), float(s[j])
    j = k[np.argmin(s[k])]
    return float(t[j]), float(s[j])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    x0, p0, mb = deck_state()
    res = {"deck": os.path.relpath(DECK, WT), "x0": x0.tolist(), "p0": p0.tolist(), "m_bare": mb.tolist()}
    nr = {}
    for lab, name in (("NR m/16", "B"), ("NR m/12", "R12x")):
        t, s, ph, _ = bc.pair(bc.trackers(name), 0, 1)
        nr[lab] = (t, s, ph)
        res[lab] = {"first_min": first_min(t, s), "t_end": float(t[-1]),
                    "sep_at": {f"{T:g}": bc.at(t, s, T) for T in (20, 40, 60, 80, 100, 120, 140)}}
    ref_t, ref_s, ref_ph = nr["NR m/16"]
    var = {}
    for law, c2 in (("newton", 0.0), ("eih", 1.0)):
        for mlab, mval in (("bare", mb), ("horizon", np.array([0.1278, 0.1278]))):
            for reading in ("velocity", "canonical"):
                if law == "newton" and reading == "canonical":
                    continue
                if reading == "velocity":
                    v0 = p0 / mval[:, None]
                else:
                    v0 = eih.velocities_from_momenta(x0, p0, mval, c2inv=c2)
                t, s, ph = integrate(x0, np.asarray(v0), mval, c2)
                key = f"{law}/{mlab}/{reading}"
                var[key] = (t, s, ph)
                dph = {f"{T:g}": float(np.degrees(np.interp(T, t, ph) - np.interp(T, ref_t, ref_ph)))
                       for T in (20, 40, 60, 80, 100, 120) if T <= ref_t[-1]}
                res[key] = {"first_min": first_min(t, s), "sep_at": {f"{T:g}": float(np.interp(T, t, s))
                                                                    for T in (20, 40, 60, 80, 100, 120, 140)},
                            "dphi_vs_m16_deg": dph, "max_sep_after_60": float(np.max(s[t >= 60]))}
                print(key, res[key]["first_min"], flush=True)
    fs.use_style()
    fig, axs = plt.subplots(2, 1, figsize=(6.4, 6.2), sharex=True)
    axs[0].plot(ref_t, ref_s, color="k", lw=1.6, label="NR m/16 (R16n + B + B2)")
    axs[0].plot(nr["NR m/12"][0], nr["NR m/12"][1], color="k", ls="--", lw=1.4, label="NR m/12 (R12 + q0129)")
    cols = fs.series_colors(len(var))
    for c, (key, (t, s, ph)) in zip(cols, var.items()):
        ls = ":" if key.startswith("newton") else "-"
        axs[0].plot(t, s, color=c, ls=ls, lw=1.0, label=key)
        axs[1].plot(t, np.degrees(ph - np.interp(t, ref_t, ref_ph, right=np.nan)), color=c, ls=ls, lw=1.0)
    t12, _, ph12 = nr["NR m/12"]
    axs[1].plot(t12, np.degrees(ph12 - np.interp(t12, ref_t, ref_ph)), color="k", ls="--", lw=1.4)
    axs[1].axhline(0, color="0.6", lw=0.6)
    axs[0].set_ylabel(r"$|x_1 - x_2|$ [$M$]")
    axs[0].legend(fontsize=5.5, frameon=False, ncol=2)
    axs[1].set_ylabel(r"$\phi - \phi_{m/16}$ [deg]")
    axs[1].set_xlabel(r"$t$ [$M$]")
    axs[0].set_title("Pair alone from the deck's data: Newton and EIH against NR (coordinate)", fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(o.out, "fig_b56_eih_pair"))
    with open(os.path.join(o.out, "b56_eih_pair.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: v.get("first_min") for k, v in res.items() if isinstance(v, dict)}, indent=1))


if __name__ == "__main__":
    main()
