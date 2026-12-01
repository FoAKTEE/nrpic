#!/usr/bin/env python3
"""Steps 0 and 1 of the amended G3 order (../../scope/SCOPE_G3.md section 13, A10), read in the
exact per-mode band power |k| <= 8 k_f (A1). Predictions: ../JOURNAL.md, 2026-12-01 04:47.

Band power of one dump: stage/G2/gate_review/review_check2.measure_arrays (the second G2
review's reader: the fresh verifier's vlib.read_mesh and flat TT projector, raw strain
g~_ij - delta_ij and, if asked, the "corrected" strain of gw_diag's gauge piece). An epoch a is
read from the two dumps whose header times bracket t(a) = 2 (sqrt(a) - 1), log-interpolated in a
(the procedure of ../../scope_check/scripts/exact_rrel.py).

    python3 read_step1.py test  OUT [--np 2]   # RE-R: synthetic members through the same pipeline
    python3 read_step1.py n6    OUT [--np 2]   # N6: band power at t = 0 and a <= 4
    python3 read_step1.py step1 OUT [--np 2]   # A2 (shift leg), L2/L3 (lapse leg), survival
"""
import argparse
import glob
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "stage", "G2", "gate_review"))
import review_check2 as rc           # noqa: E402
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
DIRS = {
    "gd1": f"{S}/B-20261124-210431-6bf48af/bin",          # 0.014, eta 1, conformal lapse (partner)
    "Sa": f"{S}/B-20261201-123634-1957b7e/bin",           # 0.028, eta 1, driver from t = 0 (q0118)
    "Sc": f"{S}/B-20261201-123636-e64750e/bin",           # 0.028, eta 2 (q0119)
    "Sb": f"{S}/B-20261201-123637-2834ac3/bin",           # 0.014, eta 2 (q0120)
    "L1p": f"{S}/B-20261201-123638-e75338d/bin",          # 0.014, eta 1, volume lapse (q0121)
    "zs1": f"{S}/B-20261123-014847-f295ab4/bin",          # 0.014, zero shift
    "s028_zs": f"{S}/B-20261123-035002-bcc82bd/bin",      # 0.028, zero shift (to a = 25)
}
RREL_EPOCHS = (4.0, 8.0, 16.0, 25.0, 32.0, 49.0, 66.0)
SAME_EPOCHS = (16.0, 25.0, 32.0, 49.0, 64.0, 100.0, 132.0)
R_S = {49.0: 0.983, 64.0: 0.947, 100.0: 0.768, 132.0: 0.591}    # A1, B-20261129-085800-8eb4cc6


def t_of(a):
    return 2.0*(np.sqrt(a) - 1.0)


_IDX = {}


def index(d):
    """[(header time, file)] of a dump directory, sorted by time."""
    if d not in _IDX:
        rows = []
        for fn in sorted(glob.glob(os.path.join(d, "pop.z4cd.*.bin"))):
            try:
                rows.append((rc.vlib.read_mesh_header(fn)["time"], fn))
            except Exception:                      # a dump being written
                pass
        _IDX[d] = sorted(rows)
    return _IDX[d]


def bracket(d, t):
    rows = index(d)
    for th, fn in rows:
        if abs(th - t) < 1e-6:
            return [(th, fn)]
    lo = [x for x in rows if x[0] < t]
    hi = [x for x in rows if x[0] > t]
    if not lo or not hi:
        return None
    return [lo[-1], hi[0]]


def job(args):
    fn, corrected = args
    d, h = rc.vlib.read_mesh(fn, rc.G6)
    a = float(rc.vlib.scale(h["time"]))
    r = rc.measure_arrays(d, a, corrected=corrected)
    r.update({"file": fn, "t": float(h["time"]), "a": a})
    return r


def interp(rows, a, key):
    if len(rows) == 1:
        return rows[0][key]
    r0, r1 = sorted(rows, key=lambda r: r["a"])
    w = (np.log(a) - np.log(r0["a"]))/(np.log(r1["a"]) - np.log(r0["a"]))
    return float(np.exp((1 - w)*np.log(r0[key]) + w*np.log(r1[key])))


def measure(plan, npr):
    """plan: list of (file, corrected). Returns file -> row (corrected wins if asked twice)."""
    want = {}
    for fn, c in plan:
        want[fn] = want.get(fn, False) or c
    jobs = sorted(want.items())
    print(f"{len(jobs)} dumps ({sum(c for _, c in jobs)} with the corrected strain)", flush=True)
    with Pool(npr) as p:
        rows = p.map(job, jobs)
    return {r["file"]: r for r in rows}


# ------------------------------------------------------------------------------- RE-R
AMP = [1.0]     # --amp: overall factor of the synthetic strain (RE-R1': float64 cancellation in 1 + h)


def synth_job(args):
    fn_base, sigma, t, G, fac, amp0 = args
    d, h = rc.vlib.read_mesh(fn_base, rc.G6)
    a = float(rc.vlib.scale(t))
    amp = amp0*fac*sigma**2*G(sigma*a)
    g = {nm: (1.0 if nm in ("z4c_gxx", "z4c_gyy", "z4c_gzz") else 0.0) + amp*(d[nm] - (1.0 if nm in ("z4c_gxx", "z4c_gyy", "z4c_gzz") else 0.0))
         for nm in rc.G6}
    r = rc.measure_arrays(g, a, corrected=False)
    return {"t": t, "a": a, "raw_exact": r["raw_exact"]}


def G_pow(x):
    return x**1.3


def G_curved(x):
    return x**1.3*(1.0 + 50.0*x)


def run_test(out, npr):
    base = [fn for th, fn in index(DIRS["gd1"]) if abs(th - 8.0) < 0.2][0]
    times = [th for th, fn in index(DIRS["gd1"])]
    s14, s28 = 0.012343020531983813, 0.024686041063967625
    cases = {"RE-R1 power law": (G_pow, 1.0), "RE-R2 0.028 x 1.10": (G_pow, 1.10),
             "RE-R3 not a power law": (G_curved, 1.0)}
    res = {"base_dump": base, "amp": AMP[0], "cases": {}}
    for name, (G, fac) in cases.items():
        jobs = []
        for e in RREL_EPOCHS:
            for sig, aa, f in ((s28, e, fac), (s14, 2*e, 1.0)):
                t = t_of(aa)
                lo = max(x for x in times if x < t)
                hi = min(x for x in times if x > t)
                jobs += [(base, sig, lo, G, f, AMP[0]), (base, sig, hi, G, f, AMP[0])]
        uniq = list({(j[1], j[2], j[4]): j for j in jobs}.values())
        with Pool(npr) as p:
            rows = p.map(synth_job, uniq)
        byk = {(j[1], j[2], j[4]): r for j, r in zip(uniq, rows)}
        ep = []
        for e in RREL_EPOCHS:
            vals = []
            for sig, aa, f in ((s28, e, fac), (s14, 2*e, 1.0)):
                t = t_of(aa)
                lo = max(x for x in times if x < t)
                hi = min(x for x in times if x > t)
                vals.append(interp([byk[(sig, lo, f)], byk[(sig, hi, f)]], aa, "raw_exact"))
            R = float(np.sqrt(vals[0]/vals[1])/4 - 1)
            ep.append({"a": e, "R_rel": R})
            print(name, e, R, flush=True)
        res["cases"][name] = ep
    r1 = max(abs(x["R_rel"]) for x in res["cases"]["RE-R1 power law"])
    r2 = max(abs(x["R_rel"] - 0.10) for x in res["cases"]["RE-R2 0.028 x 1.10"])
    r3 = max(abs(x["R_rel"]) for x in res["cases"]["RE-R3 not a power law"])
    res["verdict"] = {"RE-R1 max|R|": r1, "RE-R1 holds": r1 < 1e-12,
                      "RE-R2 max|R-0.1|": r2, "RE-R2 holds": r2 < 1e-12,
                      "RE-R3 max|R|": r3, "RE-R3 holds": r3 < 1e-3, "RE-R3 refuted": r3 > 1e-2}
    json.dump(res, open(os.path.join(out, "re_r.json"), "w"), indent=1)
    print(json.dumps(res["verdict"], indent=1))
    fs.use_style()
    fig, ax = plt.subplots(figsize=(6, 4))
    for (name, ep), mk in zip(res["cases"].items(), ("o", "s", "^")):
        y = [abs(x["R_rel"] - (0.10 if "1.10" in name else 0.0)) for x in ep]
        ax.semilogy([x["a"] for x in ep], np.maximum(y, 1e-17), mk + "-", label=name)
    ax.axhline(1e-12, c="k", lw=0.6, ls=":")
    ax.axhline(1e-3, c="grey", lw=0.6, ls="--")
    ax.set_xscale("log")
    ax.set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax.set_ylabel(r"$|R_{\rm rel} - R_{\rm expected}|$")
    ax.set_title("RE-R: synthetic similar pair through the step-1 reader")
    ax.legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"re_r.{ext}"), dpi=130)


# --------------------------------------------------------------------------------- N6
def run_n6(out, npr):
    pairs = {"zero shift": ("zs1", "s028_zs")}
    st = os.path.join(os.path.dirname(DIRS["Sa"]), "chain", "STATUS")
    if index(DIRS["Sa"]) and os.path.exists(st) and open(st).read().strip() == "DONE":
        pairs["Gamma driver (gd1, S-a)"] = ("gd1", "Sa")
    plan, sel = [], {}
    for name, (m14, m28) in pairs.items():
        for m in (m14, m28):
            sel[m] = [(th, fn) for th, fn in index(DIRS[m]) if th <= 2.0 + 1e-3]
            plan += [(fn, False) for th, fn in sel[m]]
    rows = measure(plan, npr)
    res = {"pairs": {}}
    for name, (m14, m28) in pairs.items():
        a14 = {round(th, 3): rows[fn]["raw_exact"] for th, fn in sel[m14]}
        a28 = {round(th, 3): rows[fn]["raw_exact"] for th, fn in sel[m28]}
        common = sorted(set(a14) & set(a28))
        res["pairs"][name] = [{"t": t, "a": float(rc.vlib.scale(t)), "P14": a14[t], "P28": a28[t],
                               "ratio": (a28[t]/a14[t] if a14[t] > 0 else None)} for t in common]
        for r in res["pairs"][name]:
            print(name, r, flush=True)
    v = {}
    for name, rr in res["pairs"].items():
        z = [r for r in rr if r["t"] == 0.0]
        later = [r["ratio"] for r in rr if r["t"] > 0.1 and r["ratio"] is not None]
        v[name] = {"P_t0": [z[0]["P14"], z[0]["P28"]] if z else None,
                   "N6a_holds": bool(z and max(z[0]["P14"], z[0]["P28"]) < 1e-24),
                   "N6a_refuted": bool(z and max(z[0]["P14"], z[0]["P28"]) > 1e-20),
                   "ratio_min": min(later), "ratio_max": max(later),
                   "N6b_holds": bool(all(12 <= x <= 20 for x in later)),
                   "first_order_window_3_6": bool(all(3 <= x <= 6 for x in later))}
    res["verdict"] = v
    json.dump(res, open(os.path.join(out, "n6.json"), "w"), indent=1)
    print(json.dumps(v, indent=1))
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for name, rr in res["pairs"].items():
        t = [r["t"] for r in rr if r["t"] > 0]
        ax[0].semilogy(t, [r["P14"] for r in rr if r["t"] > 0], "o-", label=f"0.014, {name}")
        ax[0].semilogy(t, [r["P28"] for r in rr if r["t"] > 0], "s--", label=f"0.028, {name}")
        ax[1].plot([r["a"] for r in rr if r["t"] > 0], [r["ratio"] for r in rr if r["t"] > 0], "o-", label=name)
    ax[0].set_xlabel("t")
    ax[0].set_ylabel(r"band power $h_B^2$ (raw, exact, $|k| \leq 8k_f$)")
    ax[0].legend(fontsize=8)
    ax[0].set_title("N6: early band power (t = 0 not drawn: zero)")
    ax[1].axhspan(12, 20, color="0.9", label="second order (12-20)")
    ax[1].axhspan(3, 6, color="#f3d9d9", label="first-order leak (3-6)")
    ax[1].axhline(16, c="k", lw=0.6)
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"$P(0.028)/P(0.014)$ at equal $a$")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"n6.{ext}"), dpi=130)


# ------------------------------------------------------------------------------ step 1
def survival(m):
    d = DIRS[m]
    rows = index(d)
    run = os.path.dirname(d)
    st = os.path.join(run, "chain", "STATUS")
    return {"member": m, "last_dump_t": rows[-1][0] if rows else None,
            "last_dump_a": float(rc.vlib.scale(rows[-1][0])) if rows else None,
            "n_dumps": len(rows), "guard_file": bool(glob.glob(os.path.join(run, "*guard*"))),
            "chain_status": open(st).read().strip() if os.path.exists(st) else None}


def run_step1(out, npr):
    surv = {m: survival(m) for m in ("Sa", "Sc", "Sb", "L1p", "gd1")}
    print(json.dumps(surv, indent=1), flush=True)
    def closed(m):                     # a chain still RUNNING (or without STATUS) is not read
        st = os.path.join(os.path.dirname(DIRS[m]), "chain", "STATUS")
        if not os.path.isdir(os.path.dirname(st)):
            return True
        return os.path.exists(st) and open(st).read().strip() in ("DONE", "FAILED")
    avail = {m: bool(index(DIRS[m])) and closed(m) for m in DIRS}
    print("members read:", sorted(m for m in avail if avail[m]), flush=True)
    plan, need = [], []
    # R_rel pairs (raw): (0.028 member at a, 0.014 member at 2a)
    rpairs = {"eta1": ("Sa", "gd1"), "eta2": ("Sc", "Sb"), "zero shift": ("s028_zs", "zs1"),
              "old (zs to 25, driver from t=8)": None}
    for e in RREL_EPOCHS:
        for name, pr in rpairs.items():
            if pr is None or not (avail[pr[0]] and avail[pr[1]]):
                continue
            b28, b14 = bracket(DIRS[pr[0]], t_of(e)), bracket(DIRS[pr[1]], t_of(2*e))
            if b28 and b14:
                need.append(("rrel", name, e, b28, b14))
                plan += [(fn, False) for _, fn in b28 + b14]
    # same-a ratios (raw and corrected): lapse leg, eta leg at 0.014 and 0.028
    spairs = {"R_l (L1'/gd1)": ("L1p", "gd1"), "eta2/eta1 at 0.014 (Sb/gd1)": ("Sb", "gd1"),
              "eta2/eta1 at 0.028 (Sc/Sa)": ("Sc", "Sa")}
    for e in SAME_EPOCHS:
        for name, (m1, m0) in spairs.items():
            if not (avail[m1] and avail[m0]):
                continue
            b1, b0 = bracket(DIRS[m1], t_of(e)), bracket(DIRS[m0], t_of(e))
            if b1 and b0:
                need.append(("same", name, e, b1, b0))
                plan += [(fn, True) for _, fn in b1 + b0]
    rows = measure(plan, npr)
    res = {"survival": surv, "R_rel": {}, "same": {}}
    for kind, name, e, b1, b0 in need:
        r1 = [rows[fn] for _, fn in b1]
        r0 = [rows[fn] for _, fn in b0]
        if kind == "rrel":
            p28, p14 = interp(r1, e, "raw_exact"), interp(r0, 2*e, "raw_exact")
            res["R_rel"].setdefault(name, []).append({"a": e, "R_rel": float(np.sqrt(p28/p14)/4 - 1),
                                                      "P28": p28, "P14_2a": p14})
        else:
            out_row = {"a": e}
            for key in ("raw_exact", "cor_exact"):
                out_row[key.split("_")[0]] = float(np.sqrt(interp(r1, e, key)/interp(r0, e, key)))
            res["same"].setdefault(name, []).append(out_row)
    # judgements
    v = {}
    e1 = {x["a"]: x["R_rel"] for x in res["R_rel"].get("eta1", [])}
    e2 = {x["a"]: x["R_rel"] for x in res["R_rel"].get("eta2", [])}
    com = sorted(set(e1) & set(e2))
    res["dR_eta"] = [{"a": a, "R_eta1": e1[a], "R_eta2": e2[a], "diff": e2[a] - e1[a]} for a in com]
    early = [abs(x["diff"]) for x in res["dR_eta"] if 16 <= x["a"] <= 32]
    late = [abs(x["diff"]) for x in res["dR_eta"] if 49 <= x["a"] <= 66]
    v["A2_first_part"] = {"max_abs_diff_a16_32": max(early) if early else None,
                          "holds": (max(early) <= 0.05) if early else None}
    v["A2_second_part"] = {"abs_diff_a49_66": late, "holds": (min(late) >= 0.06) if late else None}
    rl = {x["a"]: x for x in res["same"].get("R_l (L1'/gd1)", [])}
    l2 = [rl[a]["cor"] for a in rl if a <= 49]
    v["L2"] = {"R_l_cor_a_le_49": {a: rl[a]["cor"] for a in rl if a <= 49},
               "R_l_raw_a_le_49": {a: rl[a]["raw"] for a in rl if a <= 49},
               "holds": all(0.98 <= x <= 1.02 for x in l2) if l2 else None,
               "refuted": any(abs(x - 1) > 0.05 for x in l2) if l2 else None}
    l3 = {a: (abs(rl[a]["cor"] - 1), abs(R_S[a] - 1)) for a in (100.0, 132.0) if a in rl}
    v["L3"] = {"|R_l-1|, |R_s-1|": l3,
               "holds": all(x <= 0.5*y for x, y in l3.values()) if len(l3) == 2 else None,
               "refuted": all(x >= y for x, y in l3.values()) if len(l3) == 2 else None}
    eb = {x["a"]: x for x in res["same"].get("eta2/eta1 at 0.014 (Sb/gd1)", [])}
    v["eta_side_reading"] = {a: (abs(eb[a]["cor"] - 1), abs(R_S[a] - 1)) for a in (64.0, 100.0, 132.0) if a in eb}
    v["survival"] = {"Sa_a_ge_66": (surv["Sa"]["last_dump_a"] or 0) >= 66,
                     "Sc_a_ge_66": (surv["Sc"]["last_dump_a"] or 0) >= 66,
                     "Sb_t_end": surv["Sb"]["last_dump_t"], "L1p_t_end": surv["L1p"]["last_dump_t"]}
    res["verdict"] = v
    json.dump(res, open(os.path.join(out, "step1.json"), "w"), indent=1)
    print(json.dumps(res["R_rel"], indent=1))
    print(json.dumps(res["same"], indent=1))
    print(json.dumps(v, indent=1, default=str))
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    old = {16.0: -0.003, 25.0: 0.026, 32.0: -0.025, 49.0: 0.179, 66.0: 0.023}
    ax[0].plot(list(old), list(old.values()), "x", c="0.4", ms=8, label="batch 45 (zs to 25, driver from t = 8)")
    newt = {4.0: -0.002, 8.0: -0.003, 16.0: -0.010, 25.0: -0.001, 32.0: 0.005, 49.0: 0.012, 66.0: 0.011}
    ax[0].plot(list(newt), list(newt.values()), "k:", label=r"$R^N_{\rm rel}$ (quasi-static Newtonian pair)")
    for name, mk, lab in (("eta1", "o-", r"$\eta$ = 1"), ("eta2", "s--", r"$\eta$ = 2"),
                          ("zero shift", "d-.", "zero shift (zs1, s028_zs)")):
        rr = res["R_rel"].get(name, [])
        ax[0].plot([x["a"] for x in rr], [x["R_rel"] for x in rr], mk, label=lab)
    wv = {4.0: -0.208, 8.0: 0.013, 16.0: -0.002, 25.0: -0.035, 32.0: -0.004, 49.0: 0.164, 66.0: 0.050}
    ax[0].plot(list(wv), list(wv.values()), "--", c="0.5", label=r"$R^{N,\rm wave}$ (B-20261201-124716-b4fcace)")
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R_{\rm rel}$ (raw, exact band, 1 ppc)")
    ax[0].legend(fontsize=7)
    ax[0].set_title("A2: the similarity in two shift gauges")
    d = res["dR_eta"]
    ax[1].plot([x["a"] for x in d], [x["diff"] for x in d], "o-", c=fs.PAL["red"] if hasattr(fs, "PAL") else None)
    ax[1].axhspan(-0.05, 0.05, xmax=0.62, color="0.9", label=r"A2 first part: $|\Delta| \leq 0.05$ at $a \leq 32$")
    ax[1].axhline(0, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"$R_{\rm rel}(\eta=2) - R_{\rm rel}(\eta=1)$")
    ax[1].legend(fontsize=7)
    ax[1].set_title("A2: eta difference of R_rel")
    for name, mk in (("R_l (L1'/gd1)", "o-"), ("eta2/eta1 at 0.014 (Sb/gd1)", "s--"), ("eta2/eta1 at 0.028 (Sc/Sa)", "^:")):
        rr = res["same"].get(name, [])
        ax[2].plot([x["a"] for x in rr], [x["cor"] for x in rr], mk, label=name + ", corrected")
    ax[2].plot(list(R_S), list(R_S.values()), "kx", ms=8, label=r"$R_s$ (eta 1 / zero shift, A1)")
    ax[2].axhspan(0.98, 1.02, color="0.9", label="L2 band 0.98-1.02")
    ax[2].axhline(1, c="k", lw=0.6)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel(r"$h_B$ ratio at equal $a$")
    ax[2].legend(fontsize=7)
    ax[2].set_title("L2, L3: lapse leg; eta leg at equal a")
    for x in ax:                       # members not yet run leave a panel empty: fix the range
        x.set_xlim(3.0, 150.0)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"step1.{ext}"), dpi=130)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("test", "n6", "step1"))
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=2)
    ap.add_argument("--amp", type=float, default=1.0)
    args = ap.parse_args()
    AMP[0] = args.amp
    os.makedirs(args.out, exist_ok=True)
    {"test": run_test, "n6": run_n6, "step1": run_step1}[args.mode](args.out, args.np)


if __name__ == "__main__":
    main()
