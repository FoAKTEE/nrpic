#!/usr/bin/env python3
"""Step 2 of the amended G3 order (../../../scope/SCOPE_G3.md section 14, A12): read the members
L1 (q0141), L4 (q0142) and M64a (q0143) against the predictions written before them
(../JOURNAL.md, entry 2026-12-01 09:20: L1-a..c, L4-a..b with A5's criterion, M64-a..b).

Band power: the step-1 reader (../../step01/scripts/read_step1.py: exact per-mode band |k| <= 8 k_f,
raw strain and the corrected strain of gw_diag's gauge piece, epochs bracketed by header time and
log-interpolated in a). Constraint level Mr: pop.cstat.hst column 16 (as
population/scripts/read_constraints.py).

    python3 read_step2.py OUT [--np 4]
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "g3", "step01", "scripts"))
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
import read_step1 as rs              # noqa: E402
from analyze_gr import read_hst      # noqa: E402
from nrpic import figstyle as fs     # noqa: E402  (read_step1 put python/ on the path)
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = rs.S
rs.DIRS.update({
    "L1": f"{S}/B-20261201-194222-e0cf0ae/bin",     # 0.014, 128^3, 8 ppc, volume lapse (q0141)
    "L4": f"{S}/B-20261202-052326-87fbdc4/bin",     # 0.028, 128^3, 1 ppc, volume lapse (q0142)
    "M64a": f"{S}/B-20261202-065800-c054938/bin",   # 0.014, 64^3, 8 ppc, conformal lapse (q0143)
    "gd8": f"{S}/B-20261128-034731-640f4f4/bin",    # 0.014, 128^3, 8 ppc, conformal lapse (q0107)
})
SAME = rs.SAME_EPOCHS            # 16, 25, 32, 49, 64, 100, 132
RREL = rs.RREL_EPOCHS            # 4 .. 66
DELTA_R_NG128 = {4.0: 0.009, 8.0: 0.009, 16.0: 0.004, 25.0: -0.017, 32.0: -0.026, 49.0: 0.009,
                 66.0: -0.024}   # A12 R1, B-20261201-141229-a17e8db
RL_1PPC = {16.0: 0.979, 25.0: 0.968, 32.0: 0.982, 49.0: 0.999, 64.0: 0.998, 100.0: 1.000,
           132.0: 1.000}         # A12 R4, B-20261201-135554-ff56904


def mr_at(run, a_list):
    c = read_hst([os.path.join(S, run, "pop.cstat.hst")])
    t = c[:, 0]
    out = {}
    for a in a_list:
        tt = rs.t_of(a)
        i = int(np.argmin(np.abs(t - tt)))
        if abs(t[i] - tt) < 0.15:
            out[a] = {"Mr": float(c[i, 15]), "Hr": float(c[i, 11]), "t": float(t[i])}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=4)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    D = rs.DIRS
    surv = {m: rs.survival(m) for m in ("L1", "L4", "M64a")}
    print(json.dumps(surv, indent=1), flush=True)
    plan, need = [], []
    # same-a ratios, corrected and raw: L1/gd8 (R_l at 8 ppc), L1'/gd1 (R_l at 1 ppc, again), M64a/gd1
    spairs = {"R_l 8ppc (L1/gd8)": ("L1", "gd8"), "R_l 1ppc (L1p/gd1)": ("L1p", "gd1"),
              "mesh 64/128 (M64a/gd1)": ("M64a", "gd1")}
    mesh_epochs = sorted(set(SAME) | {2*e for e in RREL if 2*e <= 132.0})   # the 0.014 member at 2a
    for e in sorted(set(SAME) | set(mesh_epochs)):
        for name, (m1, m0) in spairs.items():
            if e not in SAME and not name.startswith("mesh"):
                continue
            b1, b0 = rs.bracket(D[m1], rs.t_of(e)), rs.bracket(D[m0], rs.t_of(e))
            if b1 and b0:
                need.append(("same", name, e, b1, b0))
                plan += [(fn, True) for _, fn in b1 + b0]
    # R_rel pairs (raw): volume lapse L4(a)/L1'(2a); conformal S-a(a)/gd1(2a)
    rpairs = {"volume (L4/L1p)": ("L4", "L1p"), "conformal (Sa/gd1)": ("Sa", "gd1")}
    for e in RREL:
        for name, (m28, m14) in rpairs.items():
            b28, b14 = rs.bracket(D[m28], rs.t_of(e)), rs.bracket(D[m14], rs.t_of(2*e))
            if b28 and b14:
                need.append(("rrel", name, e, b28, b14))
                plan += [(fn, False) for _, fn in b28 + b14]
    rows = rs.measure(plan, args.np)
    res = {"survival": surv, "same": {}, "R_rel": {}}
    for kind, name, e, b1, b0 in need:
        r1 = [rows[fn] for _, fn in b1]
        r0 = [rows[fn] for _, fn in b0]
        if kind == "rrel":
            p28, p14 = rs.interp(r1, e, "raw_exact"), rs.interp(r0, 2*e, "raw_exact")
            res["R_rel"].setdefault(name, []).append({"a": e, "R_rel": float(np.sqrt(p28/p14)/4 - 1)})
        else:
            o = {"a": e}
            for key in ("raw_exact", "cor_exact"):
                o[key.split("_")[0]] = float(np.sqrt(rs.interp(r1, e, key)/rs.interp(r0, e, key)))
            res["same"].setdefault(name, []).append(o)
    res["Mr"] = {"L1": mr_at("B-20261201-194222-e0cf0ae", (49.0, 64.0, 100.0, 132.0, 132.25)),
                 "L4": mr_at("B-20261202-052326-87fbdc4", (16.0, 25.0, 32.0, 49.0, 66.0)),
                 "M64a": mr_at("B-20261202-065800-c054938", (49.0, 64.0, 100.0, 132.0, 132.25))}
    # verdicts
    v = {}
    v["L1-a"] = {"last_dump_a": surv["L1"]["last_dump_a"], "guard": surv["L1"]["guard_file"],
                 "holds": (surv["L1"]["last_dump_a"] or 0) >= 132 and not surv["L1"]["guard_file"]}
    r8 = {x["a"]: x for x in res["same"].get("R_l 8ppc (L1/gd8)", [])}
    r1 = {x["a"]: x for x in res["same"].get("R_l 1ppc (L1p/gd1)", [])}
    dl = {a: r8[a]["cor"] - r1[a]["cor"] for a in r8 if a in r1}
    v["L1-b"] = {"R_l_8ppc_cor": {a: r8[a]["cor"] for a in r8}, "R_l_1ppc_cor": {a: r1[a]["cor"] for a in r1},
                 "diff": dl, "holds": all(abs(x) <= 0.003 for x in dl.values()) if dl else None,
                 "refuted": any(abs(x) > 0.01 for x in dl.values()) if dl else None}
    mr132 = res["Mr"]["L1"].get(132.25, res["Mr"]["L1"].get(132.0, {})).get("Mr")
    v["L1-c"] = {"Mr_a132": mr132, "holds": (0.04 <= mr132 <= 0.10) if mr132 else None,
                 "refuted": (mr132 > 0.10) if mr132 else None}
    v["L4-a"] = {"last_dump_a": surv["L4"]["last_dump_a"], "guard": surv["L4"]["guard_file"],
                 "holds": (surv["L4"]["last_dump_a"] or 0) >= 66 and not surv["L4"]["guard_file"]}
    rv = {x["a"]: x["R_rel"] for x in res["R_rel"].get("volume (L4/L1p)", [])}
    rc_ = {x["a"]: x["R_rel"] for x in res["R_rel"].get("conformal (Sa/gd1)", [])}
    sd = {a: rv[a] - rc_[a] for a in rv if a in rc_}
    sd16 = {a: x for a, x in sd.items() if 16 <= a <= 66}
    v["L4-b"] = {"R_rel_volume": rv, "R_rel_conformal": rc_, "slicing_diff": sd,
                 "holds": all(abs(x) <= 0.015 for x in sd16.values()) if sd16 else None,
                 "refuted": any(abs(x) > 0.04 for x in sd16.values()) if sd16 else None}
    v["A5 slicing (diff < |Delta R|/3, ng 128)"] = {
        a: {"diff": sd[a], "third_DR": abs(DELTA_R_NG128[a])/3, "holds": abs(sd[a]) < abs(DELTA_R_NG128[a])/3}
        for a in sd16 if a in DELTA_R_NG128}
    v["M64-a"] = {"last_dump_t": surv["M64a"]["last_dump_t"], "guard": surv["M64a"]["guard_file"],
                  "holds": (surv["M64a"]["last_dump_t"] or 0) >= 21.9 and not surv["M64a"]["guard_file"]}
    mm = {x["a"]: x["raw"] for x in res["same"].get("mesh 64/128 (M64a/gd1)", [])}
    v["M64-b"] = {"raw_ratio": mm, "holds": all(0.90 <= x <= 1.10 for x in mm.values()) if mm else None,
                  "refuted": any(not (0.85 <= x <= 1.15) for a, x in mm.items() if a <= 64) if mm else None}
    res["verdict"] = v
    json.dump(res, open(os.path.join(args.out, "step2.json"), "w"), indent=1, default=str)
    print(json.dumps(v, indent=1, default=str))

    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    for name, mk in (("R_l 8ppc (L1/gd8)", "o-"), ("R_l 1ppc (L1p/gd1)", "s--")):
        rr = res["same"].get(name, [])
        ax[0].plot([x["a"] for x in rr], [x["cor"] for x in rr], mk, label=name + ", corrected")
    ax[0].plot(list(RL_1PPC), list(RL_1PPC.values()), "kx", ms=7, label="1 ppc, step 1 (A12 R4)")
    ax[0].axhspan(0.98, 1.02, color="0.9", label="L2 band")
    ax[0].axhline(1, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a")
    ax[0].set_ylabel(r"$R_l$ = volume / conformal lapse, $h_B$ at equal $a$")
    ax[0].legend(fontsize=7)
    ax[0].set_title("L1: the lapse leg at 8 ppc")
    for name, mk in (("volume (L4/L1p)", "o-"), ("conformal (Sa/gd1)", "s--")):
        rr = res["R_rel"].get(name, [])
        ax[1].plot([x["a"] for x in rr], [x["R_rel"] for x in rr], mk, label=r"$R_{\rm rel}$, " + name)
    if sd:
        ax[1].plot(sorted(sd), [sd[a] for a in sorted(sd)], "k^:", label="slicing difference")
    ax[1].plot(list(DELTA_R_NG128), [abs(x)/3 for x in DELTA_R_NG128.values()], "x", c="0.5",
               label=r"$|\Delta R|/3$ (A5 bound, ng 128)")
    ax[1].axhline(0, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[1].set_ylabel(r"$R_{\rm rel}$ (raw, exact band, 1 ppc)")
    ax[1].legend(fontsize=7)
    ax[1].set_title("L4: the slicing difference of R_rel")
    ax[2].plot(list(mm), list(mm.values()), "o-", label=r"$h_B(64^3, 8\,{\rm ppc})/h_B(128^3, 1\,{\rm ppc})$, raw")
    ax[2].axhspan(0.90, 1.10, color="0.9", label="M64-b band")
    ax[2].axhline(1, c="k", lw=0.6)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel("band-strain ratio at equal a")
    ax[2].legend(fontsize=7)
    ax[2].set_title("M64a: mesh change at 0.014")
    for x in ax:
        x.set_xlim(3.0, 150.0)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"step2.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
