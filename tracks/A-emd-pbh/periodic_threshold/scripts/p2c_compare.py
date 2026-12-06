#!/usr/bin/env python3
"""P2C-a (pcs cloud, 8 particles per root cell) against P2p (cic cloud, 8 ppc) at equal code time, batch 78
(periodic_threshold JOURNAL 2026-12-05 08:21 PST, prediction PC2; 2026-12-06 06:00 PST).

    p2c_compare.py --p2c A2X.json --p2p A2X.json --p0c A2X.json --p0k A2X.json --out DIR

All four inputs are rows of a2_invariant.py (P2C-a and P2p on the 128^3 lattice, P0C and P0K on the 64^3 lattice).
Per member the global min of the forward J is read per snapshot, the rows after the first J <= 0 dropped.
- relative difference at equal code time: P2C-a against P2p at P2p's snapshots (every 5), P0C against P0K at P0K's
  (every 2.5): the cloud's effect at 8 ppc and at 1 ppc;
- the LEAD: the code time by which a member is ahead of its partner at equal min J (the partner's ln J interpolated
  linearly in t between its snapshots), the same definition as spread_partial.py.
PC2 is judged AS WRITTEN at t = 10, 20, 30, 40: P2C-a below P2p by 0-35 per cent holds; above by more than 5 per cent
or below by more than 50 per cent at any of them refutes; anything else is a split.
Writes p2c_compare.json and fig_p2c_compare.png (style scripts/figstyle.py, a copy of python/nrpic/figstyle.py).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def rows(path):
    d = json.load(open(path))
    r = d["rows"]
    t = np.array([x["t"] for x in r])
    j = np.array([x["minJ_fwd"] for x in r])
    tau = np.array([x["tau_probe"] for x in r])
    bad = np.nonzero(j <= 0)[0]
    n = bad[0] if len(bad) else len(j)
    first = d.get("first", {}) or {}
    fwd = first.get("fwd")
    cross = None
    if fwd:
        cross = (fwd["last_positive"]["t"], fwd["first_nonpositive"]["t"])
    return dict(t=t[:n], j=j[:n], tau=tau[:n], cross=cross, t_last=float(t[-1]))


def lead(t, j, tref, jref):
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


def at_times(a, b):
    """a's rows at b's snapshot times (nearest within 0.05), relative difference (a - b) / b."""
    out_t, out_r = [], []
    for tb, jb in zip(b["t"], b["j"]):
        k = int(np.argmin(np.abs(a["t"] - tb)))
        if abs(a["t"][k] - tb) < 0.05 and tb <= a["t"][-1] + 1e-6:
            out_t.append(float(tb))
            out_r.append(float((a["j"][k] - jb) / jb))
    return out_t, out_r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--p2c", required=True)
    ap.add_argument("--p2p", required=True)
    ap.add_argument("--p0c", required=True)
    ap.add_argument("--p0k", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    M = {"P2C-a": rows(a.p2c), "P2p": rows(a.p2p), "P0C": rows(a.p0c), "P0K": rows(a.p0k)}
    res = {"inputs": vars(a), "members": {}, "relative_difference": {}, "lead": {}, "PC2": {}}
    for k, m in M.items():
        res["members"][k] = dict(t=m["t"].tolist(), minJ=m["j"].tolist(), tau_probe=m["tau"].tolist(),
                                 t_last_row=m["t_last"], first_crossing=m["cross"])
    for x, y in (("P2C-a", "P2p"), ("P0C", "P0K")):
        tt, rr = at_times(M[x], M[y])
        res["relative_difference"][f"{x}_vs_{y}"] = dict(t=tt, rel=rr)
        ld = lead(M[x]["t"], M[x]["j"], M[y]["t"], M[y]["j"])
        res["lead"][f"{x}_over_{y}"] = dict(t=M[x]["t"].tolist(), lead=[None if np.isnan(v) else float(v) for v in ld])
    # PC2 as written
    rd = res["relative_difference"]["P2C-a_vs_P2p"]
    verdicts = []
    for tc in (10, 20, 30, 40):
        k = [i for i, tv in enumerate(rd["t"]) if abs(tv - tc) < 0.1]
        if not k:
            res["PC2"][str(tc)] = dict(rel=None, verdict="not reached")
            verdicts.append("not reached")
            continue
        r = rd["rel"][k[0]]
        if -0.35 <= r <= 0.0:
            v = "holds"
        elif r > 0.05 or r < -0.50:
            v = "refuted"
        else:
            v = "split"
        res["PC2"][str(tc)] = dict(rel=r, verdict=v)
        verdicts.append(v)
    res["PC2"]["overall"] = ("REFUTED" if "refuted" in verdicts else
                             ("HOLDS" if all(v == "holds" for v in verdicts) else "SPLIT"))
    for k, v in res["relative_difference"].items():
        print(k, " ".join(f"{t:.1f}:{r*100:+.2f}%" for t, r in zip(v["t"], v["rel"]) if abs(t - round(t / 5) * 5) < 0.1))
    for k, v in res["lead"].items():
        print("lead", k, " ".join(f"{t:.1f}:{x:.2f}" for t, x in zip(v["t"], v["lead"])
                                  if x is not None and abs(t - round(t / 5) * 5) < 0.1))
    print("PC2", json.dumps(res["PC2"]))
    for k, m in M.items():
        print("first J<=0", k, m["cross"], "last row t", m["t_last"])
    json.dump(res, open(os.path.join(a.out, "p2c_compare.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        import figstyle
        figstyle.apply() if hasattr(figstyle, "apply") else None
    except Exception:
        pass
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.8))
    sty = {"P2p": ("s", "0.35", "P2p (cic, 8 ppc, 128$^3$ lattice)"),
           "P2C-a": ("^", "C3", "P2C-a (pcs, 8 ppc, 128$^3$)"),
           "P0K": ("v", "C2", "P0K (cic, 1 ppc, 64$^3$)"),
           "P0C": ("o", "C0", "P0C (pcs, 1 ppc, 64$^3$)")}
    for k, (mk, c, lab) in sty.items():
        m = M[k]
        ax[0].semilogy(m["t"], m["j"], marker=mk, ms=3.2, lw=1.1, color=c, label=lab)
        if m["cross"]:
            ax[0].axvspan(m["cross"][0], m["cross"][1], color=c, alpha=0.18, lw=0)
    ax[0].axvline(M["P2C-a"]["t_last"], color="C3", lw=0.8, ls=":")
    ax[0].axvspan(52.5, 62.5, ymin=0.0, ymax=0.06, color="C3", alpha=0.5, lw=0, label="PC1 window (52.5, 62.5]")
    ax[0].set_xlabel("code time t")
    ax[0].set_ylabel("min J over the lattice")
    ax[0].set_xlim(0, 95)
    ax[0].legend(fontsize=7, loc="lower left")
    ax[0].set_title(f"P2C-a cut by its wall at t = 46.99 (last snapshot {M['P2C-a']['t_last']:.1f}); "
                    "shaded: first J <= 0", fontsize=8)
    for k, c, mk in (("P2C-a_over_P2p", "C3", "^"), ("P0C_over_P0K", "C0", "o")):
        v = res["lead"][k]
        tt = np.array(v["t"])
        ll = np.array([np.nan if x is None else x for x in v["lead"]])
        ax[1].plot(tt, ll, marker=mk, ms=3.2, lw=1.1, color=c,
                   label=k.replace("_over_", " ahead of ") + (" (8 ppc)" if "P2" in k else " (1 ppc)"))
    ax[1].axhline(0, color="k", lw=0.6)
    ax[1].set_xlabel("code time t")
    ax[1].set_ylabel("lead at equal min J (code time)")
    ax[1].set_xlim(0, 95)
    ax[1].legend(fontsize=7, loc="upper left")
    ax[1].set_title("the cubic cloud's lead over the linear one; P2p interpolated between snapshots 5 apart",
                    fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_p2c_compare.png"), dpi=150)


if __name__ == "__main__":
    main()
