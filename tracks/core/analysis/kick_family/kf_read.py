"""Readings of the member tests of the item kick-family (tracks/core/JOURNAL-kick-family.md,
entry 2), from the run directories of kf_runs.py.

    python3 kf_read.py <out> --runs DIR [DIR ...] [--only bytes,pairs,tensor]

bytes  : B_true_P against B_old_P (the existing member on the executable of
         core/kick-order2) and against B_k_P (the value k), RB_<m> against RA_<m> (restart),
         M8_<m> against RA_<m> (eight MeshBlocks against one), value for value;
pairs  : the pairs of signs B_<m>_P, B_<m>_M of every member and N_P, N_M (option absent).
         Per dump: even part of M without and of its box mean, even part of H without its
         mean, odd parts (first order) against the member true, the transverse-traceless
         part of the even gt_ij against the member true, the even parts of K, chi, phi, Pi
         (second-order scalars) against the member true, box means against the plain pair;
tensor : T_<m>_P, T_<m>_M (tensor sector alone): even K, chi and the rms of M without its
         box mean, member against member.
Writes kf_read.json and fig_kf_members.{png,pdf}.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, os.path.join(HERE, "..", "kick_order2"))

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import figstyle as fs          # noqa: E402
import k2b_cases as kc                    # noqa: E402

MEMBERS = ("true", "pi", "flow", "time")
LENGTH = 2.0*np.pi
SCAL = ("K", "chi", "phi", "Pi")


def have(runs, name):
    try:
        return kc.find(runs, name)
    except FileNotFoundError:
        return None


def do_bytes(runs, res):
    out = {}
    pairs = [("B_true_P", "B_old_P"), ("B_true_P", "B_k_P")]
    for m in MEMBERS:
        pairs += [("RA_" + m, "RB_" + m), ("RA_" + m, "M8_" + m)]
    for a, b in pairs:
        da, db = have(runs, a), have(runs, b)
        if da is None or db is None:
            continue
        rows = kc.compare_fields(da, db)
        txt = kc.compare_text(da, db, ["*.modes", "*.tmodes"])
        nid = sum(r["identical"] == r["nvar"] for r in rows)
        mx = max([r["max_abs"] for r in rows] + [0.0])
        out[a + "__" + b] = dict(dumps=len(rows), identical=nid, max_abs=mx,
                                 text=len(txt), text_identical=sum(t["identical"] for t in txt))
        print("%-10s against %-10s: %d of %d dumps with every field identical; largest "
              "|diff| %.3e; mode files identical %d of %d" % (
                  a, b, nid, len(rows), mx, sum(t["identical"] for t in txt), len(txt)))
    res["bytes"] = out


def pair(dp, dm):
    """Per dump: even and odd parts of every field of the pair."""
    rows = []
    for fp_, fm_ in zip(kc.dumps(dp), kc.dumps(dm)):
        p, m = sf.read_dump(fp_), sf.read_dump(fm_)
        assert p["cycle"] == m["cycle"]
        ev = {k: 0.5*(p["fields"][k] + m["fields"][k]) for k in p["fields"]}
        od = {k: 0.5*(p["fields"][k] - m["fields"][k]) for k in p["fields"]}
        rows.append(dict(time=p["time"], even=ev, odd=od))
    return rows


def nomean(a):
    return a - a.mean()


def vrms(f, pre="M", demean=True):
    v = np.stack([f[pre + c] for c in "xyz"])
    if demean:
        v = v - v.mean(axis=(1, 2, 3), keepdims=True)
    return float(np.sqrt((v**2).sum(axis=0).mean()))


def vmean(f, pre="M"):
    return [float(f[pre + c].mean()) for c in "xyz"]


def tt_var(f):
    """Variance of the transverse-traceless part of the tensor field gxx .. gzz of f."""
    g = np.stack([f[n] for n in ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")])
    return float(st.tt_power(g, LENGTH)["var_tt"])


def rel(a, b):
    d = float(np.sqrt(((a - b)**2).mean()))
    n = float(np.sqrt((b**2).mean()))
    return d/n if n > 0 else 0.0


def do_pairs(runs, res):
    P = {}
    for m in MEMBERS:
        dp, dm = have(runs, "B_%s_P" % m), have(runs, "B_%s_M" % m)
        if dp and dm:
            P[m] = pair(dp, dm)
    dp, dm = have(runs, "N_P"), have(runs, "N_M")
    if dp and dm:
        P["absent"] = pair(dp, dm)
    ref = P["true"]
    rows = []
    for j, r0 in enumerate(ref):
        row = dict(time=r0["time"], members={})
        for m, series in P.items():
            r = series[j]
            assert abs(r["time"] - r0["time"]) < 1e-9
            ev, od = r["even"], r["odd"]
            d = dict(M_even_nomean=vrms(ev), M_even_mean=vmean(ev),
                     H_even_nomean=float(nomean(ev["H"]).std()))
            # first order: odd parts against the member true
            for q in ("phi", "Pi", "gxy", "K", "chi"):
                d["odd_%s_rel" % q] = rel(od[q], r0["odd"][q])
            mo = np.stack([od["M" + c] for c in "xyz"])
            mr = np.stack([r0["odd"]["M" + c] for c in "xyz"])
            d["odd_M_rel"] = rel(mo, mr)
            # transverse-traceless second order: TT part of the difference of the even gt
            diff = {n: ev[n] - r0["even"][n] for n in ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")}
            gt_even = {n: ev[n] - (1.0 if n in ("gxx", "gyy", "gzz") else 0.0)
                       for n in diff}
            vtt = tt_var(gt_even)
            d["tt_even_var"] = vtt
            d["tt_diff_over_tt"] = float(np.sqrt(tt_var(diff)/vtt)) if vtt > 0 else 0.0
            full = float(np.sqrt(sum((1.0 if n[1] == n[2] else 2.0)*(diff[n]**2).mean()
                                     for n in diff)))
            d["gt_diff_rms"] = full
            # second-order scalars
            for q in SCAL:
                e, e0 = nomean(ev[q]), nomean(r0["even"][q])
                d["even_%s_rms" % q] = float(e.std())
                d["even_%s_rel_true" % q] = rel(e, e0)
                d["mean_%s" % q] = float(ev[q].mean())
            row["members"][m] = d
        if "absent" in row["members"]:
            for m in row["members"]:
                for q in SCAL:
                    row["members"][m]["dmean_%s" % q] = (row["members"][m]["mean_%s" % q]
                                                         - row["members"]["absent"]["mean_%s" % q])
        rows.append(row)
    res["pairs"] = rows
    names = list(P)
    print("even M without box mean (rms):")
    print("  time  " + "  ".join("%10s" % m for m in names))
    for r in rows:
        print("%6.3f  " % r["time"] + "  ".join(
            "%10.3e" % r["members"][m]["M_even_nomean"] for m in names))
    print("box mean of the even M (largest component, signed):")
    for r in rows:
        print("%6.3f  " % r["time"] + "  ".join("%+10.4e" % max(
            r["members"][m]["M_even_mean"], key=abs) for m in names))
    print("even H without mean (rms):")
    for r in rows:
        print("%6.3f  " % r["time"] + "  ".join(
            "%10.3e" % r["members"][m]["H_even_nomean"] for m in names))
    print("first order against true: largest over phi, Pi, gxy, K, chi of the relative "
          "change of the odd part; odd M")
    for r in rows:
        print("%6.3f  " % r["time"] + "  ".join("%9.1e/%8.1e" % (
            max(r["members"][m]["odd_%s_rel" % q] for q in ("phi", "Pi", "gxy", "K", "chi")),
            r["members"][m]["odd_M_rel"]) for m in names if m != "true"))
    print("TT part of (even gt - even gt of true) over the TT part of the even gt; rms of "
          "the whole difference")
    for r in rows:
        print("%6.3f  " % r["time"] + "  ".join("%9.1e/%8.1e" % (
            r["members"][m]["tt_diff_over_tt"], r["members"][m]["gt_diff_rms"])
            for m in names if m != "true"))
    for q in SCAL:
        print("even %s without mean: rms of true, then rms(member - true)/rms(true)" % q)
        for r in rows:
            print("%6.3f  %10.3e  " % (r["time"], r["members"]["true"]["even_%s_rms" % q])
                  + "  ".join("%10.3e" % r["members"][m]["even_%s_rel_true" % q]
                              for m in names if m != "true"))
    if "absent" in P:
        for q in SCAL:
            print("box mean of even %s minus that of the pair without the option" % q)
            for r in rows:
                print("%6.3f  " % r["time"] + "  ".join(
                    "%+10.3e" % r["members"][m]["dmean_%s" % q] for m in names if m != "absent"))
    return names


def do_tensor(runs, res):
    T = {}
    for m in MEMBERS:
        dp, dm = have(runs, "T_%s_P" % m), have(runs, "T_%s_M" % m)
        if dp and dm:
            T[m] = pair(dp, dm)
    if "true" not in T:
        return
    rows = []
    for j, r0 in enumerate(T["true"]):
        row = dict(time=r0["time"], members={})
        for m, series in T.items():
            ev = series[j]["even"]
            row["members"][m] = dict(
                M_even_nomean=vrms(ev), H_even_nomean=float(nomean(ev["H"]).std()),
                even_K_rms=float(nomean(ev["K"]).std()),
                even_Pi_rms=float(nomean(ev["Pi"]).std()),
                even_K_rel_true=rel(nomean(ev["K"]), nomean(r0["even"]["K"])),
                even_chi_rel_true=rel(nomean(ev["chi"]), nomean(r0["even"]["chi"])))
        rows.append(row)
    res["tensor"] = rows
    names = list(T)
    print("tensor sector alone: even M without mean | even K without mean | even Pi without "
          "mean, per member " + " ".join(names))
    for r in rows:
        print("%6.3f  " % r["time"] + " | ".join("  ".join(
            "%9.3e" % r["members"][m][q] for m in names)
            for q in ("M_even_nomean", "even_K_rms", "even_Pi_rms")))


def figure(res, out):
    rows = res.get("pairs")
    if not rows:
        return
    fs.use_style()
    import matplotlib.pyplot as plt
    names = list(rows[0]["members"])
    t = [r["time"] for r in rows]
    fig, axs = plt.subplots(2, 2, figsize=(7.0, 5.4))
    col = {"true": "C0", "pi": "C1", "flow": "C2", "time": "C3", "absent": "0.5"}
    mk = {"true": "o", "pi": "s", "flow": "^", "time": "v", "absent": "x"}
    for m in names:
        axs[0, 0].semilogy(t, [r["members"][m]["M_even_nomean"] for r in rows], mk[m] + "-",
                           color=col[m], ms=3, lw=0.9, label=("k (true)" if m == "true" else m))
        axs[0, 1].semilogy(t, [r["members"][m]["H_even_nomean"] for r in rows], mk[m] + "-",
                           color=col[m], ms=3, lw=0.9)
    axs[0, 0].set_ylabel("rms even $M_a$, no box mean")
    axs[0, 1].set_ylabel("rms even $H$, no mean")
    axs[0, 0].legend(fontsize=6, ncol=2)
    for m in names:
        if m in ("true", "absent"):
            continue
        for q, ls in (("K", "-"), ("phi", "--"), ("chi", ":")):
            axs[1, 0].semilogy(t[1:], [r["members"][m]["even_%s_rel_true" % q] for r in rows[1:]],
                               ls, color=col[m], lw=0.9,
                               label="%s: %s" % (m, q) if True else None)
        axs[1, 1].semilogy(t[1:], [max(r["members"][m]["odd_%s_rel" % q]
                                       for q in ("phi", "Pi", "gxy", "K", "chi"))
                                   for r in rows[1:]], "-", color=col[m], lw=0.9,
                           label="%s: first order" % m)
        axs[1, 1].semilogy(t[1:], [max(r["members"][m]["tt_diff_over_tt"], 1e-20)
                                   for r in rows[1:]], "--", color=col[m], lw=0.9,
                           label="%s: even TT" % m)
    axs[1, 0].set_ylabel("even part: rms(member $-$ k)/rms(k)")
    axs[1, 0].legend(fontsize=5, ncol=3)
    axs[1, 1].set_ylabel("relative change against k")
    axs[1, 1].legend(fontsize=5, ncol=2)
    for ax in axs.ravel():
        ax.set_xlabel("$t$")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, "fig_kf_members." + ext), dpi=200)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--only", default="bytes,pairs,tensor")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    todo = a.only.split(",")
    if "bytes" in todo:
        do_bytes(a.runs, res)
    if "pairs" in todo:
        do_pairs(a.runs, res)
    if "tensor" in todo:
        do_tensor(a.runs, res)
    with open(os.path.join(a.out, "kf_read.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    figure(res, a.out)


if __name__ == "__main__":
    main()
