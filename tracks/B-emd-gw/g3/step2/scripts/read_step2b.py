#!/usr/bin/env python3
"""Step 2 of the amended G3 order (../../../scope/SCOPE_G3.md section 14, A12 R2, R3), second part:
read A2 (q0157), M64b, S2b, S2a (q0158) against the predictions written before them
(../JOURNAL.md, entry 2026-12-01 09:20: A2-a..c, M64-a for 0.028, M64-c, S2-a, S2-b).

Band power: the step-1 reader (../../step01/scripts/read_step1.py: exact per-mode band |k| <= 8 k_f,
raw strain, epochs bracketed by header time and log-interpolated in a), as read_step2.py.
R_rel(pair) = sqrt(P_0.028(a)/P_0.014(2a))/4 - 1 (raw exact band).
Delta R = R_rel^GR - R^{N,wave}(lin128) with the Newtonian wave references of seed 1
(B-20261201-141229-a17e8db) and seed 2 (B-20261202-093714-2f21ec1).

    python3 read_step2b.py OUT [--np 4]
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
B158 = f"{S}/B-20261202-174402-1199833"
rs.DIRS.update({
    "A2": f"{S}/B-20261202-173156-90320c8/bin",     # 0.028, 128^3, 8 ppc, conformal lapse (q0157)
    "M64b": f"{B158}/M64b/bin",                     # 0.028, 64^3, 8 ppc (q0158)
    "S2b": f"{B158}/S2b/bin",                       # 0.028, 128^3, 1 ppc, seed 2 (q0158)
    "S2a": f"{B158}/S2a/bin",                       # 0.014, 128^3, 1 ppc, seed 2 (q0158)
    "M64a": f"{S}/B-20261202-065800-c054938/bin",   # 0.014, 64^3, 8 ppc (q0143)
    "gd8": f"{S}/B-20261128-034731-640f4f4/bin",    # 0.014, 128^3, 8 ppc (q0107)
})
RREL = (4.0, 8.0, 16.0, 25.0, 32.0, 49.0, 66.0)
READ = (16.0, 25.0, 32.0, 49.0, 66.0)
SAME = (16.0, 25.0, 32.0, 49.0, 64.0, 100.0, 132.0)
WAVE1 = f"{S}/B-20261201-141229-a17e8db/own_wave.json"
WAVE2 = f"{S}/B-20261202-093714-2f21ec1/own_wave.json"


def survival(m):
    d = rs.DIRS[m]
    rows = rs.index(d)
    run = os.path.dirname(d)
    import glob
    return {"member": m, "last_dump_t": rows[-1][0] if rows else None,
            "last_dump_a": float(rs.rc.vlib.scale(rows[-1][0])) if rows else None,
            "n_dumps": len(rows), "guard_file": bool(glob.glob(os.path.join(run, "*guard*")))}


def mr_at(run_dir, a_list):
    c = read_hst([os.path.join(run_dir, "pop.cstat.hst")])
    t = c[:, 0]
    out = {}
    for a in a_list:
        tt = rs.t_of(a)
        i = int(np.argmin(np.abs(t - tt)))
        if abs(t[i] - tt) < 0.15:
            out[a] = {"Mr": float(c[i, 15]), "Hr": float(c[i, 11]), "t": float(t[i])}
    return out


def by_a(rows, key):
    return {float(r["a"]): r[key] for r in rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=4)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    D = rs.DIRS
    surv = {m: survival(m) for m in ("A2", "M64b", "S2b", "S2a")}
    print(json.dumps(surv, indent=1), flush=True)
    plan, need = [], []
    rpairs = {"128 1ppc s1 (Sa/gd1)": ("Sa", "gd1"), "128 8ppc s1 (A2/gd8)": ("A2", "gd8"),
              "64 8ppc s1 (M64b/M64a)": ("M64b", "M64a"), "128 1ppc s2 (S2b/S2a)": ("S2b", "S2a")}
    for e in RREL:
        for name, (m28, m14) in rpairs.items():
            b28, b14 = rs.bracket(D[m28], rs.t_of(e)), rs.bracket(D[m14], rs.t_of(2*e))
            if b28 and b14:
                need.append(("rrel", name, e, b28, b14))
                plan += [(fn, False) for _, fn in b28 + b14]
    spairs = {"particles 0.028 (A2/Sa)": ("A2", "Sa")}
    for e in SAME:
        for name, (m1, m0) in spairs.items():
            b1, b0 = rs.bracket(D[m1], rs.t_of(e)), rs.bracket(D[m0], rs.t_of(e))
            if b1 and b0:
                need.append(("same", name, e, b1, b0))
                plan += [(fn, False) for _, fn in b1 + b0]
    rows = rs.measure(plan, args.np)
    res = {"survival": surv, "R_rel": {}, "same": {}}
    for kind, name, e, b1, b0 in need:
        r1 = [rows[fn] for _, fn in b1]
        r0 = [rows[fn] for _, fn in b0]
        if kind == "rrel":
            p28, p14 = rs.interp(r1, e, "raw_exact"), rs.interp(r0, 2*e, "raw_exact")
            res["R_rel"].setdefault(name, []).append({"a": e, "R_rel": float(np.sqrt(p28/p14)/4 - 1)})
        else:
            res["same"].setdefault(name, []).append(
                {"a": e, "raw": float(np.sqrt(rs.interp(r1, e, "raw_exact")/rs.interp(r0, e, "raw_exact")))})
    res["Mr"] = {"A2": mr_at(f"{S}/B-20261202-173156-90320c8", (49.0, 64.0, 66.0, 100.0, 132.0, 132.25)),
                 "M64b": mr_at(f"{B158}/M64b", (49.0, 66.0, 132.0)),
                 "S2b": mr_at(f"{B158}/S2b", (49.0, 66.0, 132.0)),
                 "S2a": mr_at(f"{B158}/S2a", (66.0, 132.0, 132.25))}
    R = {k: by_a(v, "R_rel") for k, v in res["R_rel"].items()}
    w1, w2 = json.load(open(WAVE1)), json.load(open(WAVE2))
    n1, n2 = by_a(w1["variants"]["lin128"], "R"), by_a(w2["variants"]["lin128"], "R")
    s1 = R["128 1ppc s1 (Sa/gd1)"]
    v = {}
    v["A2-a"] = {"last_dump_a": surv["A2"]["last_dump_a"], "guard": surv["A2"]["guard_file"],
                 "holds": (surv["A2"]["last_dump_a"] or 0) >= 66 and not surv["A2"]["guard_file"]}
    pr = {x["a"]: x["raw"] for x in res["same"].get("particles 0.028 (A2/Sa)", [])}
    late = {a: x for a, x in pr.items() if a in (49.0, 64.0, 100.0, 132.0)}
    v["A2-b"] = {"ratio_raw": pr, "late": late,
                 "holds": all(0.99 <= x <= 1.01 for x in late.values()) if late else None,
                 "refuted": any(not (0.95 <= x <= 1.05) for x in late.values()) if late else None}
    a8 = R.get("128 8ppc s1 (A2/gd8)", {})
    dn = {a: a8[a] - s1[a] for a in a8 if a in s1 and 16 <= a <= 66}
    v["A2-c"] = {"R_rel_8ppc": a8, "diff_8_minus_1ppc": dn,
                 "holds": all(abs(x) <= 0.005 for x in dn.values()) if dn else None,
                 "refuted": any(abs(x) > 0.02 for x in dn.values()) if dn else None}
    v["M64-a(0.028)"] = {"last_dump_a": surv["M64b"]["last_dump_a"], "guard": surv["M64b"]["guard_file"],
                         "holds": (surv["M64b"]["last_dump_a"] or 0) >= 66 and not surv["M64b"]["guard_file"]}
    m64 = R.get("64 8ppc s1 (M64b/M64a)", {})
    dm = {a: m64[a] - s1[a] for a in m64 if a in s1 and 16 <= a <= 66}
    v["M64-c"] = {"R_rel_64": m64, "mesh_change": dm,
                  "holds": (all(abs(x) <= 0.02 for a, x in dm.items() if a <= 49)
                            and all(abs(x) <= 0.04 for a, x in dm.items() if a > 49)) if dm else None,
                  "refuted": any(abs(x) > 0.06 for a, x in dm.items() if a <= 49) if dm else None}
    v["S2-a"] = {"S2a_last_t": surv["S2a"]["last_dump_t"], "S2b_last_a": surv["S2b"]["last_dump_a"],
                 "guard": surv["S2a"]["guard_file"] or surv["S2b"]["guard_file"],
                 "holds": (surv["S2a"]["last_dump_t"] or 0) >= 21.9 and (surv["S2b"]["last_dump_a"] or 0) >= 66
                 and not (surv["S2a"]["guard_file"] or surv["S2b"]["guard_file"])}
    s2 = R.get("128 1ppc s2 (S2b/S2a)", {})
    drr = {a: s2[a] - s1[a] for a in s2 if a in s1 and a in READ}
    dR1 = {a: s1[a] - n1[a] for a in READ if a in s1}
    dR2 = {a: s2[a] - n2[a] for a in READ if a in s2}
    ddR = {a: dR2[a] - dR1[a] for a in dR2 if a in dR1}
    smaller = {a: abs(ddR[a]) < abs(drr[a]) for a in ddR if a in drr}
    factor2 = {a: abs(ddR[a]) <= abs(drr[a])/2 for a in ddR if a in drr and a >= 25}
    v["S2-b"] = {"R_rel_seed2": s2, "R_rel_seed1": s1, "R_rel_diff": drr, "R_N_seed1": n1, "R_N_seed2": n2,
                 "DeltaR_seed1": dR1, "DeltaR_seed2": dR2, "DeltaR_diff": ddR,
                 "first_part_Rrel_diff_in_0.01_0.07": {a: 0.01 <= abs(x) <= 0.07 for a, x in drr.items()},
                 "DeltaR_diff_smaller": smaller, "factor_two_at_a_ge_25": factor2,
                 "holds": (all(factor2.values()) if factor2 else None),
                 "refuted": (sum(not x for x in smaller.values()) > len(smaller)/2) if smaller else None,
                 "e_seed": {a: abs(x)/np.sqrt(2) for a, x in ddR.items()}}
    res["verdict"] = v
    json.dump(res, open(os.path.join(args.out, "step2b.json"), "w"), indent=1, default=str)
    print(json.dumps(v, indent=1, default=str))

    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    mk = {"128 1ppc s1 (Sa/gd1)": "ko-", "128 8ppc s1 (A2/gd8)": "s--", "64 8ppc s1 (M64b/M64a)": "^--",
          "128 1ppc s2 (S2b/S2a)": "d-."}
    for name, rr in R.items():
        A = sorted(rr)
        ax[0].plot(A, [rr[a] for a in A], mk.get(name, "o-"), label=r"$R_{\rm rel}^{\rm GR}$ " + name)
    ax[0].plot(sorted(n1), [n1[a] for a in sorted(n1)], "x:", c="0.4", label=r"$R^{N,\rm wave}$ seed 1, ng 128")
    ax[0].plot(sorted(n2), [n2[a] for a in sorted(n2)], "+:", c="0.6", label=r"$R^{N,\rm wave}$ seed 2, ng 128")
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R_{\rm rel}$ (raw, exact band)")
    ax[0].legend(fontsize=6.5)
    ax[0].set_title("pairs of step 2 (A2, M64b, seed 2)")
    for d, lab, m in ((dn, "particles: 8 - 1 ppc (A2-c)", "s-"), (dm, "mesh: 64 - 128 (M64-c)", "^-"),
                      (drr, r"seed: $R_{\rm rel}$(2) - (1)", "d-"), (ddR, r"seed: $\Delta R$(2) - (1)", "o-")):
        A = sorted(d)
        ax[1].plot(A, [abs(d[a]) for a in A], m, label=lab)
    ax[1].set_yscale("log")
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a (0.028 member)")
    ax[1].set_ylabel("size of the change")
    ax[1].legend(fontsize=7)
    ax[1].set_title(r"changes of $R_{\rm rel}$ and of $\Delta R$")
    A = sorted(pr)
    ax[2].plot(A, [pr[a] for a in A], "o-", label=r"$h_B$(A2, 8 ppc)/$h_B$(S-a, 1 ppc), 0.028")
    ax[2].axhspan(0.99, 1.01, color="0.88", label="A2-b band")
    ax[2].axhline(1, c="k", lw=0.6)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel("band-strain ratio at equal a")
    ax[2].legend(fontsize=7)
    ax[2].set_title("G3-1 at 0.028")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"step2b.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
