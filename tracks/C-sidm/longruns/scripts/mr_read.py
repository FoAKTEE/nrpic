#!/usr/bin/env python3
"""Reader of mr63.sh (batch 63; predictions OF60S3 and MR, JOURNAL 2026-12-02T12:32Z).

    python3 mr_read.py --run RUNDIR --out DIR [--tc 221.31] [--tH 230.0] [--inrun 1.000315246184450]

RUNDIR the output directory of the registered mr63.sh run. Reads
- F330/<case>/cc.horizon_status_0.txt (cases a, g32, g32n65): the last row (the one search of the
  one cycle): found (column 3), reason (4), area mass (7), and column 16 (rms(H) times area mass,
  written with trapped_tol) when present;
- adm/adm_shell.json (adm_shell.py): my shell estimators M_ADM(R), M_psi(R) at R = 25, 50, 100, 200 for
  the dumps t0 and t330;
- rec/t<T>/cc.adm_mass.txt (core's record, branch core/tracks-acf): rows `cycle time` then per sphere
  M_adm, M_psi, m_out for the spheres of mr63.sh (r = 5, 10, 25, 50, 100, 200).
Writes DIR/mr_read.json and DIR/fig_mr.png (four panels). Numbers only; verdicts in the journal.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "python"))
RADII = [5.0, 10.0, 25.0, 50.0, 100.0, 200.0]


def last_status(path):
    rows = [ln for ln in open(path) if ln.strip() and not ln.startswith("#")]
    if not rows:
        return None
    ln = rows[-1]
    words = ln.split("#")[0].split()
    why = ln.split("#", 1)[1].strip() if "#" in ln else ""
    d = dict(cycle=int(words[0]), time=float(words[1]), found=int(words[2]), reason=int(words[3]),
             iterations=int(words[4]), area_mass=float(words[6]), why=why, ncol=len(words))
    if len(words) >= 16:
        d["col16"] = float(words[15])
    return d


def read_record(path):
    rows = []
    for ln in open(path):
        if ln.startswith("#") or not ln.strip():
            continue
        rows.append([float(x) for x in ln.split()])
    return np.array(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tc", type=float, default=221.31)
    ap.add_argument("--tH", type=float, default=230.0)
    ap.add_argument("--inrun", type=float, default=1.000315246184450, help="in-run area mass at 330 M")
    a = ap.parse_args()
    res = dict(run=a.run, radii_record=RADII, finder={}, record={}, shells={})
    for case in ("a", "g32", "g32n65"):
        p = os.path.join(a.run, "F330", case, "cc.horizon_status_0.txt")
        res["finder"][case] = last_status(p) if os.path.exists(p) else None
    js = os.path.join(a.run, "adm", "adm_shell.json")
    if os.path.exists(js):
        sh = json.load(open(js))
        res["shells"]["radii"] = sh["radii"]
        for k, v in sh["cases"].items():
            if k.startswith("t"):
                res["shells"][k] = dict(time=v["time"], M_adm=v["M_adm"], M_psi=v["M_psi"],
                                        M_adm_inf=v.get("M_adm_inf"), M_psi_inf=v.get("M_psi_inf"))
    for f in sorted(glob.glob(os.path.join(a.run, "rec", "t*", "*.adm_mass.txt")),
                    key=lambda s: int(os.path.basename(os.path.dirname(s))[1:])):
        arr = read_record(f)
        if arr.size == 0:
            continue
        r = arr[-1]
        lab = os.path.basename(os.path.dirname(f))
        n = (len(r) - 2) // 3
        res["record"][lab] = dict(cycle=int(r[0]), time=float(r[1]), nrows=int(arr.shape[0]),
                                  M_adm=[float(r[2 + 3 * k]) for k in range(n)],
                                  M_psi=[float(r[3 + 3 * k]) for k in range(n)],
                                  m_out=[float(r[4 + 3 * k]) for k in range(n)])
    # comparisons at the shell radii
    cmp = {}
    for tl in ("t0", "t330"):
        if tl in res["record"] and tl in res["shells"]:
            rec, sh = res["record"][tl], res["shells"][tl]
            rows = []
            for i, R in enumerate(res["shells"]["radii"]):
                k = RADII.index(R)
                rows.append(dict(R=R, psi_record=rec["M_psi"][k], psi_shell=sh["M_psi"][i],
                                 dpsi=rec["M_psi"][k] - sh["M_psi"][i], adm_record=rec["M_adm"][k],
                                 adm_shell=sh["M_adm"][i], dadm=rec["M_adm"][k] - sh["M_adm"][i],
                                 adm_cf=(1 + 1 / (2 * R)) ** 3))
            cmp[tl] = rows
    res["compare"] = cmp
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "mr_read.json"), "w"), indent=1)
    print(json.dumps(dict(finder=res["finder"], compare=cmp), indent=1))
    for lab, v in res["record"].items():
        print(lab, "t=%.4f" % v["time"], "M_psi", ["%.6f" % x for x in v["M_psi"]],
              "M_adm", ["%.5f" % x for x in v["M_adm"]], "m_out", ["%.5g" % x for x in v["m_out"]])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        from nrpic import figstyle
        figstyle.use_style()
    except Exception as e:  # noqa: BLE001
        print("figstyle not applied:", e)
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    # (a) M_psi(r): record and shells at 0 and 330 M
    x = ax[0, 0]
    for tl, c in (("t0", "C0"), ("t330", "C3")):
        if tl in res["record"]:
            x.plot(RADII, np.array(res["record"][tl]["M_psi"]) - 1, "o-", color=c, label=f"record M_psi, {tl}")
        if tl in res["shells"]:
            x.plot(res["shells"]["radii"], np.array(res["shells"][tl]["M_psi"]) - 1, "s", mfc="none", color=c,
                   ms=9, label=f"my shells M_psi, {tl}")
    x.axhline(0, color="k", lw=0.6)
    x.set_xscale("log")
    x.set_yscale("symlog", linthresh=1e-5)
    x.set_xlabel("r / M")
    x.set_ylabel("M_psi / M_ADM(table) - 1")
    x.set_title("(a) conformal-factor mass on spheres")
    x.legend(fontsize=7)
    # (b) record M_psi vs time at r = 25, 50, 100, 200
    x = ax[0, 1]
    labs = list(res["record"].keys())
    ts = np.array([res["record"][k]["time"] for k in labs])
    for k, R in enumerate(RADII):
        if R < 25:
            continue
        x.plot(ts, [res["record"][l]["M_psi"][k] - 1 for l in labs], "o-", label=f"r = {R:g}")
    x.axvline(a.tc, color="k", ls=":", lw=0.8)
    x.axvline(a.tH, color="k", ls="--", lw=0.8)
    x.axhline(0, color="k", lw=0.6)
    x.set_yscale("symlog", linthresh=1e-4)
    x.set_xlabel("t / M (dotted t_c, dashed t_H)")
    x.set_ylabel("record M_psi - 1")
    x.set_title("(b) record through the collapse")
    x.legend(fontsize=7)
    # (c) m_out at r = 5, 10, and M_psi at r = 5, 10
    x = ax[1, 0]
    for k, R in enumerate(RADII[:2]):
        x.plot(ts, [res["record"][l]["m_out"][k] for l in labs], "o-", label=f"m_out(r = {R:g})")
        x.plot(ts, [res["record"][l]["M_psi"][k] for l in labs], "s--", mfc="none", label=f"M_psi(r = {R:g})")
    x.axvline(a.tc, color="k", ls=":", lw=0.8)
    x.axvline(a.tH, color="k", ls="--", lw=0.8)
    x.set_xlabel("t / M")
    x.set_ylabel("mass / M_ADM(table)")
    x.set_title("(c) inner spheres: rest mass outside, M_psi")
    x.legend(fontsize=7)
    # (d) finder at 330 M
    x = ax[1, 1]
    names, vals = [], []
    for case in ("a", "g32", "g32n65"):
        d = res["finder"].get(case)
        if d:
            names.append(f"{case}\nfound {d['found']} r{d['reason']}")
            vals.append(d["area_mass"])
    x.plot(range(len(vals)), vals, "o", ms=9)
    x.set_xticks(range(len(vals)))
    x.set_xticklabels(names, fontsize=8)
    x.axhline(a.inrun, color="C2", ls="--", label="in-run 330 M (ntheta 33)")
    if "t330" in res["shells"]:
        x.axhline(res["shells"]["t330"]["M_psi"][2], color="C3", ls=":", label="my shell M_psi(100), 330 M")
    if "t330" in res["record"]:
        x.axhline(res["record"]["t330"]["M_psi"][4], color="C4", ls="-.", label="record M_psi(100), 330 M")
    x.set_ylabel("area mass / M_ADM(table)")
    x.set_title("(d) offline horizon at 330 M")
    x.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_mr.png"), dpi=110)
    print("wrote", os.path.join(a.out, "fig_mr.png"))


if __name__ == "__main__":
    main()
