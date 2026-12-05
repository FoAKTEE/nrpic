"""The bracket of the family on the delta-N statistics (journal entry 6): one table and one
figure from the readings of kf_dn_read.py, one directory per member.

    python3 kf_dn_table.py <out> --member NAME=DIR [NAME=DIR ...] [--predict FILE]
                           [--bytes A=B ...]

Per member, at the reading time (the last dump, table map): paired differences member minus
"option absent" of the local coefficient a_zeta, the skewness, the variance (relative), the
excess kurtosis, the largest change of a tail count, and the first-order identity (odd
parts), as mean, standard error and the values per seed.  --predict: kf_predict.json, drawn
beside the measured change of a_zeta (member k has no leading-order prediction: zero).
--bytes A=B: two run directories whose dumps are compared value for value (D2).
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, os.path.join(HERE, "..", "kick_order2"))

from nrpic import figstyle as fs          # noqa: E402
import k2b_cases as kc                    # noqa: E402

KEYS = (("d_z_da", "Delta a_zeta"), ("d_z_dskew", "Delta skewness"),
        ("d_z_dvar_rel", "Delta variance (relative)"), ("d_z_dexkurt", "Delta excess kurtosis"),
        ("d_R_da", "Delta a_R"), ("map_part_da", "Delta (a_zeta + a_R)"),
        ("d_z_odd_rel", "odd zeta (relative)"), ("d_phi_odd_rel", "odd phi (relative)"),
        ("d_chi_odd_rel", "odd chi (relative)"), ("d_z_dE_rms_over_E", "rms change of even zeta"),
        ("d_z_local_frac", "local share of the change"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--member", nargs="+", required=True)
    ap.add_argument("--predict", default="")
    ap.add_argument("--bytes", nargs="*", default=[])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = dict(members={}, bytes={})
    for pair in a.bytes:
        x, y = pair.split("=")
        rows = kc.compare_fields(x, y)
        nid = sum(r["identical"] == r["nvar"] for r in rows)
        res["bytes"][pair] = dict(dumps=len(rows), identical=nid,
                                  max_abs=max([r["max_abs"] for r in rows] + [0.0]))
        print("bytes %s: %d of %d dumps with every field identical, largest |diff| %.3e" % (
            pair, nid, len(rows), res["bytes"][pair]["max_abs"]))
    for item in a.member:
        name, d = item.split("=")
        S = json.load(open(os.path.join(d, "dn_pairs.json")))
        D = S["dumps"][-1]
        m = dict(seeds=S["seeds"], t=D["t"], health=S["health"],
                 a_off=D["f_z_a"]["mean"], a_on=D["o_z_a"]["mean"],
                 skew_off=D["f_z_skew"]["mean"], var_off=D["f_z_var"]["mean"],
                 exkurt_off=D["f_z_exkurt"]["mean"], dtail_max_abs=D["dtail_max_abs"],
                 table_dev_max=D["table_dev_max"])
        for key, _ in KEYS:
            m[key] = {q: D[key][q] for q in ("mean", "sd", "se", "values")}
        # earlier dumps: the full map
        m["zf_da_by_dump"] = [(x["t"], x["d_zf_da"]["mean"]) for x in S["dumps"]]
        res["members"][name] = m
    pred = json.load(open(a.predict))["delta_a"] if a.predict else {}
    res["predict"] = pred
    with open(os.path.join(a.out, "kf_dn_table.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    names = list(res["members"])
    print("reading time t = %.3f; a_zeta(off) %.6e, skewness(off) %.6e, variance(off) %.6e" % (
        res["members"][names[0]]["t"], res["members"][names[0]]["a_off"],
        res["members"][names[0]]["skew_off"], res["members"][names[0]]["var_off"]))
    print("%-34s" % "member (seeds)" + "".join("%26s" % ("%s (%d)" % (n, len(res["members"][n]["seeds"])))
                                               for n in names))
    for key, lab in KEYS:
        print("%-34s" % lab + "".join("%26s" % ("%+.4e +- %.1e" % (
            res["members"][n][key]["mean"], res["members"][n][key]["se"]
            if np.isfinite(res["members"][n][key]["se"]) else 0.0)) for n in names))
    print("%-34s" % "largest change of a tail count" + "".join(
        "%26d" % res["members"][n]["dtail_max_abs"] for n in names))
    print("%-34s" % "Delta a_zeta / a_zeta(off)" + "".join(
        "%26.4e" % (res["members"][n]["d_z_da"]["mean"]/res["members"][n]["a_off"]) for n in names))
    print("%-34s" % "Delta skewness / skewness(off)" + "".join(
        "%26.4e" % (res["members"][n]["d_z_dskew"]["mean"]/res["members"][n]["skew_off"])
        for n in names))
    if pred:
        print("%-34s" % "leading-order prediction of Delta a" + "".join(
            "%26s" % ("%+.4e" % pred[n] if n in pred else "(none)") for n in names))

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    ax = axs[0]
    for i, n in enumerate(names):
        v = np.array(res["members"][n]["d_z_da"]["values"])
        col = fs.SERIES[i % len(fs.SERIES)]
        ax.plot(np.full(v.size, i) + np.linspace(-0.12, 0.12, v.size), np.abs(v), "o", ms=4,
                color=col, mfc=col if v.mean() > 0 else "none")
        if n in pred:
            ax.plot([i - 0.3, i + 0.3], [abs(pred[n])]*2, "-", color="0.3", lw=1.2)
    ax.set_yscale("log")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names)
    ax.axhline(res["members"][names[0]]["a_off"], **fs.THIN)
    ax.set_ylabel(r"$|\Delta a_\zeta|$ against option absent (filled: $>0$)")
    ax.set_title("(a) seeds (points), leading order (bars), $a_\\zeta$ (line)", loc="left",
                 fontsize=7)
    ax = axs[1]
    for i, n in enumerate(names):
        col = fs.SERIES[i % len(fs.SERIES)]
        m = res["members"][n]
        ax.plot(i, abs(m["d_z_dskew"]["mean"]/m["skew_off"]), "s", ms=5, color=col,
                label="skewness" if i == 0 else None)
        ax.plot(i, abs(m["d_z_dvar_rel"]["mean"]), "^", ms=5, color=col, mfc="none",
                label="variance" if i == 0 else None)
    ax.set_yscale("log")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names)
    ax.set_ylabel("relative change against option absent")
    ax.legend(fontsize=7, frameon=False)
    ax.set_title("(b)", loc="left", fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_kf_dn"))


if __name__ == "__main__":
    main()
