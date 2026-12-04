#!/usr/bin/env python3
"""Side-by-side comparison of the independent read (check256.py, continuum TT projector) with
the lead's read of the same 256^3 sign pair (pair256.py, stencil TT projector), class-shell by
class-shell. Reads only JSON outputs of registered runs.

    compare_lead.py --mine <check256.json> --lead <pair256.json> --judge <pair256_judge.json> --out DIR
"""
import argparse
import json
import os
import sys

import numpy as np

LEAD_CLS = {"axis": "axis", "diag": "body", "face": "face", "generic": "generic"}
VOL = (2*np.pi)**3     # the lead's class-shell power is VOL times the mean per vector (found in run
                       # E-20261204-135159-f4b8aac: lead/mine = VOL/count on every class-shell)


def pv_mine(r, key, cnt="count"):
    return r[key]/r[cnt]


def pv_lead(l, key):
    return l[key]/VOL


def lead_rows(d):
    rows = {}
    for lc, mc in LEAD_CLS.items():
        p = d["pair"][lc]
        for n2, c, pe, po, x in zip(p["n2"], p["count"], p["PE"], p["PO"], p["X"]):
            rows.setdefault((int(n2), mc), {}).update(count=int(c), PE=pe, PO=po, X=x)
        r = d["ref"][lc]
        for n2, c, pr in zip(r["n2"], r["count"], r["P"]):
            rows.setdefault((int(n2), mc), {}).update(count_ref=int(c), Pref=pr)
    return rows


def main():
    ap = argparse.ArgumentParser()
    for k in ("mine", "lead", "judge", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mine = {(r["n2"], r["cls"]): r for r in json.load(open(a.mine))["rows"]}
    L = lead_rows(json.load(open(a.lead)))
    J = json.load(open(a.judge))
    res = {}
    keys = sorted(k for k in L if k in mine and "PE" in L[k] and mine[k].get("count", 0) > 0)
    # counts per class-shell must agree
    res["count_mismatch"] = sum(1 for k in keys if L[k]["count"] != mine[k]["count"])
    res["n_common_class_shells"] = len(keys)
    # (1) normalisation on |n|^2 <= 16
    low = [k for k in keys if k[0] <= 16]
    fE = np.array([pv_lead(L[k], "PE")/pv_mine(mine[k], "tt_E") for k in low])
    fR = np.array([pv_lead(L[k], "Pref")/pv_mine(mine[k], "tt_one", "count128") for k in low
                   if "Pref" in L[k]])
    fO = np.array([pv_lead(L[k], "PO")/pv_mine(mine[k], "tt_O") for k in low])
    res["norm_E_low"] = dict(median=float(np.median(fE)), maxdev=float(np.abs(fE/np.median(fE) - 1).max()))
    res["norm_ref_low"] = dict(median=float(np.median(fR)), maxdev=float(np.abs(fR/np.median(fR) - 1).max()))
    res["norm_O_low"] = dict(median=float(np.median(fO)), maxdev=float(np.abs(fO/np.median(fO) - 1).max()))
    # (2) (c) and (d)
    cm = {f"{k[0]}:{k[1]}": mine[k]["tt_E"]/mine[k]["tt_one"] - 1 for k in keys if k[0] <= 4}
    cl = {f"{n2}:{LEAD_CLS[c]}": v for c, n2, v in J["c"]["shells"]}
    res["c"] = {k: dict(mine=cm[k], lead=cl[k], diff=cm[k] - cl[k]) for k in cm}
    fg = [k for k in keys if k[1] in ("face", "generic")]
    first_m = next((k for k in fg if mine[k]["tt_O"] > mine[k]["tt_E"]), None)
    first_l = next((k for k in fg if L[k]["PO"] > L[k]["PE"]), None)
    res["d"] = dict(mine=first_m, lead_from_json=first_l, lead_judge=J["d"]["first_O_gt_E"])
    for lim, nm in ((1024, "lt"), (1025, "le")):
        sel = [k for k in fg if k[0] < lim]
        res[f"d_count_{nm}_1024"] = dict(
            n_fg=len(sel), mine_O_gt_E=sum(1 for k in sel if mine[k]["tt_O"] > mine[k]["tt_E"]),
            lead_O_gt_E=sum(1 for k in sel if L[k]["PO"] > L[k]["PE"]))
    res["d_lead_judge_count"] = [J["d"]["n_O_gt_E_below_32"], J["d"]["n_fg_below_32"]]
    # (3) (b) per class-shell under both projectors
    band = [k for k in fg if 256 < k[0] <= 1024]
    rb_m = np.array([mine[k]["tt_one"]/mine[k]["tt_O"] for k in band])
    rb_l = np.array([L[k]["Pref"]/L[k]["PO"] for k in band])
    res["b"] = dict(n=len(band),
                    mine=dict(min=float(rb_m.min()), median=float(np.median(rb_m)), max=float(rb_m.max())),
                    lead_from_json=dict(min=float(rb_l.min()), median=float(np.median(rb_l)),
                                        max=float(rb_l.max())),
                    lead_judge=dict(min=J["b"]["ratio_min"], median=J["b"]["ratio_median"],
                                    max=J["b"]["ratio_max"], band=J["b"]["ratio_band"]),
                    lead_over_mine_ratio=dict(min=float((rb_l/rb_m).min()),
                                              median=float(np.median(rb_l/rb_m)),
                                              max=float((rb_l/rb_m).max())),
                    at_940=dict(mine=float(mine[(940, "generic")]["tt_one"]/mine[(940, "generic")]["tt_O"]),
                                lead=float(L[(940, "generic")]["Pref"]/L[(940, "generic")]["PO"])))
    # projector dependence per quantity on the band (normalised by the low-shell factors)
    res["band_projector"] = {}
    for nm, lk, mk, f in (("E", "PE", "tt_E", res["norm_E_low"]["median"]),
                          ("O", "PO", "tt_O", res["norm_O_low"]["median"]),
                          ("ref", "Pref", "tt_one", res["norm_ref_low"]["median"])):
        cn = "count128" if mk == "tt_one" else "count"
        q = np.array([pv_lead(L[k], lk)/pv_mine(mine[k], mk, cn)/f for k in band])
        res["band_projector"][nm] = dict(min=float(q.min()), median=float(np.median(q)),
                                         max=float(q.max()))
    # (5) axis/body E256/TT128 to n2 <= 1024
    for cls in ("axis", "body"):
        sel = [k for k in keys if k[1] == cls and k[0] <= 1024 and "Pref" in L[k]]
        qm = np.array([mine[k]["tt_E"]/mine[k]["tt_one"] for k in sel])
        ql = np.array([L[k]["PE"]/L[k]["Pref"] for k in sel])
        res[f"EoverTT128_{cls}"] = dict(n=len(sel), mine=[float(qm.min()), float(qm.max())],
                                        lead_from_json=[float(ql.min()), float(ql.max())],
                                        maxabs_diff=float(np.abs(qm - ql).max()))
    # lead's extras recomputed from its own JSON
    pp = [(L[k]["PE"] + L[k]["PO"] + 2*L[k]["X"])/L[k]["Pref"] for k in keys if k[0] <= 1024 and "Pref" in L[k]]
    res["lead_extra"] = dict(judge=J.get("extra"), Pplus_over_ref_median_from_json=float(np.median(pp)))
    # E bump: per-vector E on face/generic vs axis/body, |n| bins, both projectors
    bump = []
    for lo in range(10, 40, 2):
        row = dict(lo=lo)
        for grp, cl in (("fg", ("face", "generic")), ("ab", ("axis", "body"))):
            sel = [k for k in keys if k[1] in cl and lo**2 < k[0] <= (lo + 2)**2]
            if sel:
                row[grp + "_mine"] = float(np.median([pv_mine(mine[k], "tt_E") for k in sel]))
                row[grp + "_lead"] = float(np.median([pv_lead(L[k], "PE") for k in sel])
                                           / res["norm_E_low"]["median"])
        bump.append(row)
    res["E_per_vector_bins"] = bump
    # the lead's open question (entry 8): is E on face/generic 20 < |n| <= 32 induced or a leak?
    # a second-order stencil leak would differ between meshes by orders of magnitude, so E256
    # against the 128^3 amplitude-pair second-order part B128 answers it
    for grp, cl in (("fg", ("face", "generic")), ("ab", ("axis", "body"))):
        for lo, hi in ((0, 10), (10, 20), (20, 32), (32, 50)):
            sel = [k for k in keys if k[1] in cl and lo**2 < k[0] <= hi**2 and mine[k].get("tt_B", 0) > 0]
            q = np.array([mine[k]["tt_E"]/mine[k]["tt_B"] for k in sel])
            if len(q):
                res[f"E256_over_B128_{grp}_{lo}_{hi}"] = dict(
                    n=len(q), median=float(np.median(q)), p10=float(np.percentile(q, 10)),
                    p90=float(np.percentile(q, 90)), min=float(q.min()), max=float(q.max()))
    # outliers of E per vector on face/generic 20 < |n| <= 32 against the median of their 2-wide bin
    outl = []
    for lo in range(20, 32, 2):
        sel = [k for k in fg if lo**2 < k[0] <= (lo + 2)**2]
        med = np.median([pv_mine(mine[k], "tt_E") for k in sel])
        outl += [pv_mine(mine[k], "tt_E")/med for k in sel]
    outl = np.array(outl)
    res["E_fg_20_32_over_bin_median"] = dict(n=len(outl), max=float(outl.max()), min=float(outl.min()),
                                             n_above_3=int((outl > 3).sum()),
                                             n_above_2=int((outl > 2).sum()))
    # like-for-like crossover at 128^3: first face/generic class-shell with A128 > B128
    first128 = next((k for k in fg if mine[k].get("tt_A", 0) > mine[k].get("tt_B", np.inf)), None)
    res["first_A128_gt_B128_face_generic"] = None if first128 is None else dict(
        n2=first128[0], cls=first128[1], absn=float(np.sqrt(first128[0])))
    with open(os.path.join(a.out, "compare_lead.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o))
    print(json.dumps(res, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o)))
    figure(mine, L, keys, res, os.path.join(a.out, "fig_compare_lead"))


def figure(mine, L, keys, res, path):
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(here, "..", "..", "..", "..", "..", "..", "python"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.6))
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.15, top=0.9, wspace=0.3)
    sel = [k for k in keys if k[0] <= 4096 and "Pref" in L[k]]
    x = np.sqrt([k[0] for k in sel])
    fg = np.array([k[1] in ("face", "generic") for k in sel])
    ax = axs[0]
    for nm, lk, mk, col in (("E", "PE", "tt_E", fs.PAL["blue"]), ("O", "PO", "tt_O", fs.PAL["red"]),
                            ("TT128", "Pref", "tt_one", fs.PAL["yellow"])):
        f = res[{"E": "norm_E_low", "O": "norm_O_low", "TT128": "norm_ref_low"}[nm]]["median"]
        cn = "count128" if mk == "tt_one" else "count"
        q = np.array([pv_lead(L[k], lk)/pv_mine(mine[k], mk, cn)/f for k in sel])
        ax.semilogy(x[fg], q[fg], "o", ms=2, color=col, alpha=0.5, label=nm + " (face/generic)")
        ax.semilogy(x[~fg], q[~fg], "^", ms=3, color="k", alpha=0.6,
                    label="axis/body (all three)" if nm == "E" else None)
    ax.axhline(1, **fs.REF_LINE)
    ax.set_xlabel("|n|")
    ax.set_ylabel("lead (stencil) / mine (continuum)")
    ax.set_title("projector dependence, normalised at |n|^2<=16", fontsize=10)
    ax.legend(loc="lower left", fontsize=7)
    ax = axs[1]
    band = [k for k in keys if 256 < k[0] <= 1024 and k[1] in ("face", "generic")]
    xb = np.sqrt([k[0] for k in band])
    ax.semilogy(xb, [mine[k]["tt_one"]/mine[k]["tt_O"] for k in band], "o", ms=2.5,
                color=fs.PAL["red"], alpha=0.6, label="mine (continuum projector)")
    ax.semilogy(xb, [L[k]["Pref"]/L[k]["PO"] for k in band], "s", ms=2.5, color=fs.PAL["blue"],
                alpha=0.6, label="lead (stencil projector)")
    ax.axhline(30, **fs.GUIDE)
    ax.axhline(10, **fs.THIN)
    ax.set_xlabel("|n|")
    ax.set_ylabel(r"TT$_{128}$ / O$_{256}$ per class-shell")
    ax.set_title("(b) on the band, both readers", fontsize=10)
    ax.legend(loc="lower left", fontsize=8)
    ax = axs[2]
    b = res["E_per_vector_bins"]
    xs = [r["lo"] + 1 for r in b]
    for grp, mk, lab in (("fg", "o", "face/generic"), ("ab", "^", "axis/body")):
        ax.semilogy(xs, [r.get(grp + "_mine", np.nan) for r in b], mk + "-", ms=4, color=fs.PAL["red"],
                    label=lab + ", mine")
        ax.semilogy(xs, [r.get(grp + "_lead", np.nan) for r in b], mk + "--", ms=4,
                    color=fs.PAL["blue"], label=lab + ", lead (normalised)")
    ax.axvline(32, **fs.MASK_LINE)
    ax.set_xlabel("|n| (bin centre)")
    ax.set_ylabel("median E per vector")
    ax.set_title("E on face/generic vs axis/body", fontsize=10)
    ax.legend(loc="lower left", fontsize=7)
    fs.save(fig, path)


if __name__ == "__main__":
    main()
