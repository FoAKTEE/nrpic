#!/usr/bin/env python3
"""Partial reading of the spread pair q0165 (periodic_threshold JOURNAL 2026-12-02 18:59 PST, PJ1/PJ2): both members were
cut by their wall limit before the first J inversion, so min J over the lattice is compared at equal code time.

    spread_partial.py --p0s A2X.json --p0c A2X.json --p0l A2X.json --out DIR

For each member the global min of the forward J (a2_invariant.py rows) is read per snapshot. Relative difference at
equal code time against a reference member, and the LEAD: the code time by which a member is ahead of the reference at
equal J (the reference's ln J interpolated linearly in t between its snapshots). Writes spread_partial.json and
fig_spread_partial.png (style python/nrpic/figstyle.py, copied as scripts/figstyle.py).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def rows(path):
    r = json.load(open(path))["rows"]
    t = np.array([x["t"] for x in r])
    j = np.array([x["minJ_fwd"] for x in r])
    tau = np.array([x["tau_probe"] for x in r])
    # batch 74: keep the rows BEFORE the first J <= 0 only (P0L's J returns above zero at t = 130 after its inversion;
    # keeping that row made a spurious lead of 18.55 at t = 80 in run A-20261203-221746-24f56f6)
    bad = np.nonzero(j <= 0)[0]
    n = bad[0] if len(bad) else len(j)
    return t[:n], j[:n], tau[:n]


def lead(t, j, tref, jref):
    """Code time by which (t, j) is ahead of the reference at equal J; nan outside the reference's range."""
    lr = np.log(jref)
    out = []
    for ti, ji in zip(t, j):
        y = np.log(ji)
        k = np.nonzero((lr[:-1] >= y) & (lr[1:] <= y))[0]
        if len(k) == 0:
            out.append(np.nan)
            continue
        k = k[0]
        f = (lr[k] - y) / (lr[k] - lr[k + 1]) if lr[k] != lr[k + 1] else 0.0
        out.append(tref[k] + f * (tref[k + 1] - tref[k]) - ti)
    return np.array(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--p0s", required=True)
    ap.add_argument("--p0c", required=True)
    ap.add_argument("--p0l", required=True)
    ap.add_argument("--out", required=True)
    # batch 77: the --p0s slot may hold another member read against P0C and P0L (P0K, q0175); its name and legend label
    ap.add_argument("--s-name", default="P0S")
    ap.add_argument("--s-label", default="P0S (pcs shape)")
    a = ap.parse_args()
    SN = a.s_name
    os.makedirs(a.out, exist_ok=True)
    S, C, L = rows(a.p0s), rows(a.p0c), rows(a.p0l)
    res = {"members": {}, "relative_difference": {}, "lead": {}}
    for name, (t, j, tau) in ((SN, S), ("P0C", C), ("P0L", L)):
        res["members"][name] = dict(t=t.tolist(), minJ=j.tolist(), tau_probe=tau.tolist(), t_last=float(t[-1]))
    # equal code time: P0S against P0C (same snapshot times within 1e-3), P0C against P0L at P0L's snapshots
    n = min(len(S[0]), len(C[0]))
    assert np.allclose(S[0][:n], C[0][:n], atol=5e-3)
    res["relative_difference"][SN + "_vs_P0C"] = dict(t=S[0][:n].tolist(), rel=((S[1][:n] - C[1][:n]) / C[1][:n]).tolist())
    idx = [int(np.argmin(np.abs(C[0] - tl))) for tl in L[0] if tl <= C[0][-1] + 1e-6]
    res["relative_difference"]["P0C_vs_P0L"] = dict(
        t=[float(L[0][i]) for i in range(len(idx))],
        rel=[float((C[1][k] - L[1][i]) / L[1][i]) for i, k in enumerate(idx)])
    # batch 77: the S member against P0L at P0L's snapshots as well (PK1's refutation clause)
    idx_s = [int(np.argmin(np.abs(S[0] - tl))) for tl in L[0] if tl <= S[0][-1] + 1e-6]
    res["relative_difference"][SN + "_vs_P0L"] = dict(
        t=[float(L[0][i]) for i in range(len(idx_s))],
        rel=[float((S[1][k] - L[1][i]) / L[1][i]) for i, k in enumerate(idx_s)])
    lsc = lead(S[0], S[1], C[0], C[1])
    lcl = lead(C[0], C[1], L[0], L[1])
    lsl = lead(S[0], S[1], L[0], L[1])
    res["lead"][SN + "_over_P0C"] = dict(t=S[0].tolist(), lead=[None if np.isnan(x) else float(x) for x in lsc])
    res["lead"]["P0C_over_P0L"] = dict(t=C[0].tolist(), lead=[None if np.isnan(x) else float(x) for x in lcl])
    res["lead"][SN + "_over_P0L"] = dict(t=S[0].tolist(), lead=[None if np.isnan(x) else float(x) for x in lsl])
    for k, v in res["relative_difference"].items():
        print(k, " ".join(f"{t:.1f}:{r*100:+.2f}%" for t, r in zip(v["t"], v["rel"]) if abs(t - round(t / 10) * 10) < 0.1))
    for k, v in res["lead"].items():
        print("lead", k, " ".join(f"{t:.1f}:{x:.2f}" for t, x in zip(v["t"], v["lead"]) if x is not None and abs(t - round(t / 5) * 5) < 0.1))
    json.dump(res, open(os.path.join(a.out, "spread_partial.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        import figstyle
        figstyle.apply() if hasattr(figstyle, "apply") else None
    except Exception:
        pass
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6))
    for name, (t, j, _), m, c in (("P0L (cic uniform, v0.6)", L, "s", "0.4"), ("P0C (pcs uniform)", C, "o", "C0"),
                                  (a.s_label, S, "^", "C3")):
        ax[0].semilogy(t, j, marker=m, ms=3.5, lw=1.2, color=c, label=name)
    if SN == "P0S":
        ax[0].axvline(32.27, color="C3", lw=0.8, ls=":")
    ax[0].axvline(53.30, color="C0", lw=0.8, ls=":")
    ax[0].axvspan(80, 90, color="0.85", lw=0, label="P0L first J<=0 in (80, 90]")
    if C[0][-1] > 60:   # batch 74: P0C joined with its continuation q0172
        ax[0].axvspan(C[0][-1], C[0][-1] + 2.5, color="C0", alpha=0.25, lw=0,
                      label=f"P0C first J<=0 in ({C[0][-1]:.1f}, {C[0][-1] + 2.5:.1f}]")
    ax[0].set_xlabel("code time t")
    ax[0].set_ylabel("min J over the 64^3 lattice")
    ax[0].set_xlim(0, 95)
    ax[0].legend(fontsize=7, loc="lower left")
    # batch 77: the title said "P0S cut at t = 32.27" also for the joined P0S (defect recorded in batch 75)
    s_join = (SN == "P0S" and S[0][-1] > 40)
    ax[0].set_title("q0165 cut at t = 32.27 (P0S), 53.30 (P0C)" if C[0][-1] <= 60 else
                    ("P0S joined at 32.27 (q0174); P0C joined at 53.30 (q0172)" if s_join else
                     f"{SN} one part; P0C joined at 53.30 (q0172)"), fontsize=9)
    for k, c, m in ((SN + "_over_P0C", "C3", "^"), ("P0C_over_P0L", "C0", "o"), (SN + "_over_P0L", "C1", "v")):
        v = res["lead"][k]
        tt = np.array(v["t"])
        ll = np.array([np.nan if x is None else x for x in v["lead"]])
        ax[1].plot(tt, ll, marker=m, ms=3.5, lw=1.2, color=c, label=k.replace("_over_", " ahead of "))
    ax[1].axhline(0, color="k", lw=0.6)
    ax[1].set_xlabel("code time t")
    ax[1].set_ylabel("lead at equal min J (code time)")
    ax[1].legend(fontsize=7, loc="upper left")
    ax[1].set_title("lead; P0L interpolated between snapshots 10 apart", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_spread_partial.png"), dpi=150)


if __name__ == "__main__":
    main()
