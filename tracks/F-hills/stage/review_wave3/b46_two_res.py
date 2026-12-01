#!/usr/bin/env python3
"""Two resolutions of the passage P1b (lead, batch 46): m/16 (A + A2) against m/12 (C + C2), both
to 200 M, beside the pair alone at m/16 (R16n + B + B2, to 140 M) and at m/12 (R12, to 21 M) and the
full Newtonian three-body orbit from the deck. Predictions C42 (JOURNAL batch 42) and B46 (batch 46).

Bodies: comp0 = m1, comp1 = m2, comp2 = M (P1's order); finders 0, 1, 2 in the same order.
Readings (coordinate quantities unless said otherwise):
- tracker distances m1-M, m2-M, m1-m2 (b11_cards joins; tracker_mode = ode);
- finder summaries (area masses sqrt(A/16 pi), all searches the summary accepted; finder grid of
  puncture_setup: ntheta 16, lmax 8, no polishing: core-v0.5 card build bc-ak05-gpu), and for the
  continuations with diagnostics the status files (found flag, reason, centre);
- "common surface of the pair": finders 0 and 1 both found with area mass above 0.2 (a member
  alone has 0.128), first time; also when their centres first agree to 1e-6 M; "common surface
  with M": finder 2's area mass above 1.10;
- history: H-norm2 / Volume (the volume mean of H^2) and its square root;
- two-body energy of the merged pair with M from the trackers (velocities from positions).
Output (--out): b46_two_res.json, fig_b46_two_res.png/.pdf.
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
import nrread as nr  # noqa: E402
import b11_cards as bc  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

DECK = os.path.join(WT, "tracks/F-hills/binary_conv/inputs/p1b_R16n.athinput")
COLS = ["cycle", "t", "found", "reason", "iters", "area", "mass", "rmean", "rmin", "hmean",
        "hmin_abs", "outside", "cx", "cy", "cz"]
STATUS_RUN = {"A": "A2", "C": "C2"}


def status(run, n):
    rows = []
    path = os.path.join(bc.RUNS[run], f"hills.horizon_status_{n}.txt")
    with open(path) as f:
        for line in f:
            s = line.split("#", 1)[0].strip()
            if not s:
                continue
            try:
                r = [float(v) for v in s.split()]
            except ValueError:
                continue
            if len(r) == len(COLS):
                rows.append(r)
    a = nr.keep_last_per_time(np.array(rows), col=1)
    return {c: a[:, i] for i, c in enumerate(COLS)}


def first(t, cond):
    k = np.where(cond)[0]
    return float(t[k[0]]) if len(k) else None


def distances(name, dt=0.05):
    tr = bc.trackers(name)
    keys = sorted(tr.keys())
    t, X, V = nr.common_times(tr, keys=keys, dt=dt)
    out = {"t": t, "X": X}
    if len(keys) >= 3:
        out["d0"] = np.linalg.norm(X[:, 0] - X[:, 2], axis=1)
        out["d1"] = np.linalg.norm(X[:, 1] - X[:, 2], axis=1)
    out["s01"] = np.linalg.norm(X[:, 0] - X[:, 1], axis=1)
    return out


def orbit_mean(t, s, width=20.0):
    """Mean of s over a sliding 20-M window. NOT an orbit average: the pair's Kepler period at
    a_b = 5, m_b = 0.25 is 2 pi (a^3/m)^(1/2) = 140 M (arithmetic); the window only smooths."""
    return np.array([s[np.abs(t - ti) <= width / 2].mean() for ti in t])


def at(t, y, T):
    return float(np.interp(T, t, y)) if t[0] <= T <= t[-1] else None


def run_block(name):
    D = distances(name)
    t = D["t"]
    hz = bc.horizons(name)
    h = bc.hst(name)
    st = {n: status(STATUS_RUN[name], n) for n in (0, 1, 2)}
    s0, s1, s2 = st[0], st[1], st[2]
    # common surface of the pair: finders 0 and 1 on one surface
    tt = np.intersect1d(np.round(s0["t"], 6), np.round(s1["t"], 6))
    i0 = np.searchsorted(np.round(s0["t"], 6), tt)
    i1 = np.searchsorted(np.round(s1["t"], 6), tt)
    c0 = np.stack([s0["cx"][i0], s0["cy"][i0], s0["cz"][i0]], 1)
    c1 = np.stack([s1["cx"][i1], s1["cy"][i1], s1["cz"][i1]], 1)
    # a member alone has area mass 0.128; a found surface above 0.2 encloses both members
    big = (s0["found"][i0] == 1) & (s0["mass"][i0] > 0.2) & (s1["found"][i1] == 1) & (s1["mass"][i1] > 0.2)
    sep = np.linalg.norm(c0 - c1, axis=1)
    same = big
    t_pair = first(tt, same)
    t_pair_f0 = first(s0["t"], (s0["found"] == 1) & (s0["mass"] > 0.2))
    t_pair_f1 = first(s1["t"], (s1["found"] == 1) & (s1["mass"] > 0.2))
    t_same_centre = first(tt, big & (sep < 1e-6))
    f2 = s2["found"] == 1
    t_M = first(s2["t"], f2 & (s2["mass"] > 1.10))
    res = {"t_end": float(t[-1]),
           "status_from": float(s0["t"][0]),
           "t_common_surface_pair": t_pair,
           "t_finder0_above_0.2": t_pair_f0, "t_finder1_above_0.2": t_pair_f1,
           "t_finders01_same_centre_1e-6": t_same_centre,
           "finders01_centre_sep_at_t_pair": (float(sep[np.searchsorted(tt, t_pair)]) if t_pair is not None else None),
           "t_last_separate_pair": (float(tt[~same & (tt < t_pair)][-1]) if t_pair is not None and
                                    np.any(~same & (tt < t_pair)) else None),
           "t_common_surface_with_M (finder 2 > 1.10)": t_M,
           "finder2_mass_max_found": float(s2["mass"][f2].max()),
           "finder2_mass_at_end": float(s2["mass"][-1]),
           "finder0_mass_at_end": float(s0["mass"][-1]), "finder1_mass_at_end": float(s1["mass"][-1]),
           "finder2_not_found_from_status": int(np.sum(~f2)), "n_status2": int(len(f2))}
    if t_pair is not None:
        k = (s0["t"] > t_pair + 5) & (s0["found"] == 1)
        res["pair_remnant_mass_median_after_tpair+5"] = float(np.median(s0["mass"][k]))
        res["pair_remnant_mass_range"] = [float(s0["mass"][k].min()), float(s0["mass"][k].max())]
    if t_M is not None:
        k = (s2["t"] > t_M + 5) & f2
        res["M_remnant_mass_median_after_tM+5"] = float(np.median(s2["mass"][k]))
    # pre-event masses (summaries, 3-10 M), heavy hole at 100 M
    for n in (0, 1, 2):
        d, _ = hz[n]
        k = (d["t"] >= 3) & (d["t"] <= 10)
        res[f"finder{n}_mass_median_3_10"] = float(np.median(d["mass"][k]))
    for key in ("d0", "d1", "s01"):
        y = D[key]
        k = t >= 100
        res[key] = {"min_after_100": float(y[k].min()), "t_min_after_100": float(t[k][np.argmin(y[k])]),
                    "at": {f"{T:g}": at(t, y, T) for T in (100, 120, 130, 135, 140, 150, 170, 186, 200)}}
    kk = t >= t[-1] - 30
    res["d1_slope_last30M"] = float(np.polyfit(t[kk], D["d1"][kk], 1)[0])
    res["d0_slope_last30M"] = float(np.polyfit(t[kk], D["d0"][kk], 1)[0])
    # orbit-averaged pair separation before the encounter
    sm = orbit_mean(t, D["s01"])
    res["s01_orbitmean_at"] = {f"{T:g}": at(t, sm, T) for T in (15, 40, 60, 80, 100, 120)}
    # history
    H = np.sqrt(h["H2"])
    # rows off the 0.5-M history schedule are the final outputs of chain segments cut by the wall
    # clock (driver.cpp Driver::Finalize); listed apart
    on = np.abs(h["time"] / 0.5 - np.round(h["time"] / 0.5)) < 1e-6
    res["H_rms_on_schedule"] = {"max": float(H[on].max()), "t_max": float(h["time"][on][np.argmax(H[on])]),
                                "max_after_20": float(H[on & (h["time"] > 20)].max())}
    res["H_rms_off_schedule_rows"] = [[float(a), float(b)] for a, b in zip(h["time"][~on], H[~on])]
    gaps = {}
    for n, tr in bc.trackers(name).items():
        dtt = np.diff(tr["t"])
        gaps[str(n)] = float(dtt.max())
    res["tracker_max_gap"] = gaps
    res["hst_max_gap"] = float(np.diff(h["time"]).max())
    res["H_rms"] = {"max": float(H.max()), "t_max": float(h["time"][np.argmax(H)]),
                    "at": {f"{T:g}": at(h["time"], H, T) for T in (20, 100, 140, 200)}}
    return D, st, h, res


def pair_alone(name):
    D = distances(name)
    t = D["t"]
    sm = orbit_mean(t, D["s01"])
    hz = bc.horizons(name)
    out = {"t_end": float(t[-1]), "s01_orbitmean_at": {f"{T:g}": at(t, sm, T) for T in
                                                       (15, 20, 40, 60, 80, 100, 120, 130)},
           "s01_min": float(D["s01"].min()), "s01_max_after_10": float(D["s01"][t > 10].max())}
    for n in (0, 1):
        d, _ = hz[n]
        out[f"finder{n}_mass_max"] = float(d["mass"].max())
        out[f"finder{n}_mass_at_end"] = float(d["mass"][-1])
    return D, sm, out


def merged_pair_energy(D, masses, t_from):
    """Two-body energy of the pair's barycentre with M after t_from (merged pair mass m0 + m1)."""
    t, X = D["t"], D["X"]
    k = t >= t_from
    mp = masses[0] + masses[1]
    xp = (masses[0] * X[:, 0] + masses[1] * X[:, 1]) / mp
    xM = X[:, 2]
    v = np.gradient(xp - xM, t, axis=0)
    r = np.linalg.norm(xp - xM, axis=1)
    mu = mp * masses[2] / (mp + masses[2])
    e = 0.5 * mu * np.sum(v ** 2, axis=1) - mp * masses[2] / r
    return t[k], r[k], e[k]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    res = {"note": "m/16 = A + A2, m/12 = C + C2; pair alone m/16 = R16n + B + B2, m/12 = R12"}
    blocks = {}
    for name in ("A", "C"):
        blocks[name] = run_block(name)
        res[name] = blocks[name][3]
    pa = {}
    for name in ("B", "R12"):
        pa[name] = pair_alone(name)
        res["pair_alone_" + name] = pa[name][2]
    # merged pair of C: energy with M
    DC = blocks["C"][0]
    masses = [res["C"][f"finder{n}_mass_median_3_10"] for n in (0, 1, 2)]
    if res["C"]["t_common_surface_pair"] is not None:
        tp, rp, ep = merged_pair_energy(DC, masses, res["C"]["t_common_surface_pair"] + 5)
        res["C"]["merged_pair_to_M"] = {"r_min": float(rp.min()), "r_max": float(rp.max()),
                                         "E_median": float(np.median(ep)), "E_range": [float(ep.min()), float(ep.max())]}
    # Newton
    m, x, p = lc.read_athinput(DECK)
    tN, Y = lc.newton_full(m, x, p, t_end=200.0, nout=4001)
    XN = Y[:, :9].reshape(-1, 3, 3)
    d0N = np.linalg.norm(XN[:, 0] - XN[:, 2], axis=1)
    d1N = np.linalg.norm(XN[:, 1] - XN[:, 2], axis=1)
    s01N = np.linalg.norm(XN[:, 0] - XN[:, 1], axis=1)
    res["newton"] = {"d0_min": float(d0N.min()), "t_d0_min": float(tN[np.argmin(d0N)]),
                     "d1_min": float(d1N.min()), "t_d1_min": float(tN[np.argmin(d1N)]),
                     "s01_min": float(s01N.min()), "t_s01_min": float(tN[np.argmin(s01N)]),
                     "d0_at_200": float(d0N[-1]), "d1_at_200": float(d1N[-1])}
    # two-resolution differences (m/12 minus m/16) of the G2 readings
    A, C = res["A"], res["C"]
    res["difference_m12_minus_m16"] = {
        "fate": {"m/16": "m1 merges with M (finder 2 > 1.10 at %s M); m2 recedes" % A["t_common_surface_with_M (finder 2 > 1.10)"],
                 "m/12": "m1 and m2 merge with each other (common surface at %s M); M captures nothing" % C["t_common_surface_pair"]},
        "s01_orbitmean_at_100": (C["s01_orbitmean_at"]["100"] - A["s01_orbitmean_at"]["100"]),
        "s01_orbitmean_at_120": (C["s01_orbitmean_at"]["120"] - A["s01_orbitmean_at"]["120"]),
        "d0_at_120": C["d0"]["at"]["120"] - A["d0"]["at"]["120"],
        "d1_at_120": C["d1"]["at"]["120"] - A["d1"]["at"]["120"],
        "heavy_hole_mass_3_10": C["finder2_mass_median_3_10"] - A["finder2_mass_median_3_10"],
        "member_masses_3_10": [C[f"finder{n}_mass_median_3_10"] - A[f"finder{n}_mass_median_3_10"] for n in (0, 1)],
        "H_rms_at_100": C["H_rms"]["at"]["100"] - A["H_rms"]["at"]["100"],
    }
    with open(os.path.join(o.out, "b46_two_res.json"), "w") as f:
        json.dump(res, f, indent=1)

    fs.use_style()
    fig, axs = plt.subplots(4, 1, figsize=(6.6, 10.4), sharex=True)
    cA, cC = fs.PAL["blue"], "#7B3FA0"
    DA = blocks["A"][0]
    ax = axs[0]
    ax.plot(DA["t"], DA["d0"], color=cA, lw=1.2, label="m/16: m1 to M")
    ax.plot(DA["t"], DA["d1"], color=cA, lw=0.8, alpha=0.6, label="m/16: m2 to M")
    ax.plot(DC["t"], DC["d0"], color=cC, lw=1.2, label="m/12: m1 to M")
    ax.plot(DC["t"], DC["d1"], color=cC, lw=0.8, alpha=0.6, label="m/12: m2 to M")
    ax.plot(tN, d0N, color="k", lw=0.8, ls="--", label="Newton: m1 to M")
    ax.plot(tN, d1N, color="0.5", lw=0.8, ls="--", label="Newton: m2 to M")
    ax.set_ylim(0, 35)
    ax.set_ylabel(r"distance to $M$ [$M$]")
    ax.legend(fontsize=6, ncol=3)
    ax = axs[1]
    ax.plot(DA["t"], DA["s01"], color=cA, lw=0.6, alpha=0.5)
    ax.plot(DC["t"], DC["s01"], color=cC, lw=0.6, alpha=0.5)
    ax.plot(DA["t"], orbit_mean(DA["t"], DA["s01"]), color=cA, lw=1.4, label="passage m/16 (20-M running mean)")
    ax.plot(DC["t"], orbit_mean(DC["t"], DC["s01"]), color=cC, lw=1.4, label="passage m/12 (20-M running mean)")
    for name, col, lab in (("B", fs.PAL["red"], "pair alone m/16"), ("R12", fs.PAL["orange"], "pair alone m/12")):
        D, sm, _ = pa[name]
        ax.plot(D["t"], sm, color=col, lw=1.2, ls="-.", label=lab + " (20-M running mean)")
    ax.plot(tN, s01N, color="k", lw=0.8, ls="--", label="Newton")
    ax.set_ylim(0, 12)
    ax.set_ylabel(r"$m_1$ to $m_2$ [$M$]")
    ax.legend(fontsize=6, ncol=2)
    ax = axs[2]
    for name, col in (("A", cA), ("C", cC)):
        st = blocks[name][1]
        lab = {"A": "m/16", "C": "m/12"}[name]
        for n, mk in ((0, "."), (1, "x"), (2, "+")):
            s = st[n]
            f = s["found"] == 1
            y = s["mass"][f] - (1.0 if n == 2 else 0.0)
            ax.plot(s["t"][f], y, mk, color=col, ms=1.5,
                    label=f"{lab} finder {n}" + (" (mass - 1)" if n == 2 else ""))
    ax.set_ylabel(r"area mass [$M$] (found, status files)")
    ax.legend(fontsize=6, ncol=3, markerscale=3)
    ax = axs[3]
    for name, col in (("A", cA), ("C", cC)):
        h = blocks[name][2]
        ax.semilogy(h["time"], np.sqrt(h["H2"]), color=col, lw=1.0,
                    label={"A": "m/16", "C": "m/12"}[name] + r": $\langle H^2\rangle^{1/2}$")
    ax.set_ylabel(r"$\langle H^2\rangle^{1/2}$")
    ax.set_xlabel(r"$t$ [$M$]")
    ax.legend(fontsize=7)
    for a in axs:
        a.set_xlim(0, 201)
    axs[0].set_title("P1b at two resolutions to 200 M (trackers are coordinate positions; finder grid ntheta 16, lmax 8)",
                     fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(o.out, "fig_b46_two_res"))
    print(json.dumps(res, indent=1)[:9000])


if __name__ == "__main__":
    main()
