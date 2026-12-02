#!/usr/bin/env python3
"""DL1-DL2 and condition (a) of threshold_ball JOURNAL entry 23, from the rt2a_judge.json of a registered reader run.

    dl_judge.py --judge RUN/rt2a_judge.json --out DIR [--ref B-F] [--leg DL]

DL1: the outer region part (13 to the faces) in units of the whole-box ||16 pi E|| of t = 0 at every region row of
     t = 40-48: max, and the number of rows above 0.016 and above 0.024.
DL2: first and persistent find (within 0.5 of the reference); area mass at the first find on both members
     (column 7 of <base>.horizon_status_0.txt, the deck grid); inner part (horizon to 4.25) in box-E(0) units at
     the rows of t = 40-46, ratio leg/ref (within 10 per cent).
(a): the exterior ratio as written at the detection row, and every normalisation of the reader at that row and
     over the rows after the horizon has excised the matter (t >= 46.75): total and parts, box-E(t) and box-E(0).
Writes DIR/dl_judge.json and DIR/fig_dl_judge.{pdf,png}.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def first_find_mass(rd):
    f = sorted(glob.glob(os.path.join(rd, "*.horizon_status_0.txt")))[0]
    for line in open(f):
        if line.startswith("#") or not line.strip():
            continue
        v = line.split("#")[0].split()
        if int(float(v[2])) == 1:
            return float(v[1]), float(v[6]), float(v[5])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref", default="B-F")
    ap.add_argument("--leg", default="DL")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = json.load(open(a.judge))["members"]
    R, L = d[a.ref], d[a.leg]
    out = {}

    def rows(m, lo, hi):
        return [r for r in m["region"] if lo - 1e-9 <= r["t"] <= hi + 1e-9]

    # DL1
    lr = rows(L, 40.0, 48.0)
    rr = rows(R, 40.0, 48.0)
    ol = np.array([r["outer_boxE_0"] for r in lr])
    orf = np.array([r["outer_boxE_0"] for r in rr])
    out["DL1"] = dict(n_rows=len(lr), leg_max=float(ol.max()), leg_min=float(ol.min()),
                      rows_above_0p016=int((ol > 0.016).sum()), rows_above_0p024=int((ol > 0.024).sum()),
                      ref_max=float(orf.max()), ref_min=float(orf.min()),
                      ratio_ref_over_leg_min=float((orf / ol).min()), ratio_ref_over_leg_max=float((orf / ol).max()))
    print("DL1: %d rows t = 40-48: leg outer/Ebox0 %.5f .. %.5f (rows > 0.016: %d, > 0.024: %d); ref %.5f .. %.5f;"
          " ref/leg %.2f .. %.2f" % (len(lr), ol.min(), ol.max(), out["DL1"]["rows_above_0p016"],
                                    out["DL1"]["rows_above_0p024"], orf.min(), orf.max(),
                                    out["DL1"]["ratio_ref_over_leg_min"], out["DL1"]["ratio_ref_over_leg_max"]))
    # DL2
    fr, fl = first_find_mass(R["run"]), first_find_mass(L["run"])
    il = {round(r["t"], 6): r["inner_boxE_0"] for r in rows(L, 40.0, 46.0)}
    ir = {round(r["t"], 6): r["inner_boxE_0"] for r in rows(R, 40.0, 46.0)}
    common = sorted(set(il) & set(ir))
    rat = np.array([il[t] / ir[t] for t in common])
    out["DL2"] = dict(ref_first=R["first_found_t"], leg_first=L["first_found_t"], ref_persistent=R["persistent_from_t"],
                      leg_persistent=L["persistent_from_t"], ref_first_find=fr, leg_first_find=fl,
                      mass_rel_diff=(fl[1] / fr[1] - 1.0) if (fr and fl) else None,
                      inner_ratio_min=float(rat.min()), inner_ratio_max=float(rat.max()), n_inner=len(common))
    print("DL2: first find ref %.4f leg %.4f; persistent ref %.4f leg %.4f; area mass at first find ref %.6f leg %.6f"
          " (rel %.2e); inner/Ebox0 leg/ref over %d rows t = 40-46: %.4f .. %.4f" % (
              R["first_found_t"], L["first_found_t"], R["persistent_from_t"], L["persistent_from_t"], fr[1], fl[1],
              out["DL2"]["mass_rel_diff"], len(common), rat.min(), rat.max()))
    # (a)
    keys = ["total", "inner", "middle", "outer", "total_boxE_t", "inner_boxE_t", "outer_boxE_t", "total_boxE_0",
            "inner_boxE_0", "middle_boxE_0", "outer_boxE_0"]
    out["a"] = {}
    for name, m in ((a.ref, R), (a.leg, L)):
        det = m["detection_row"]
        late = rows(m, 46.75, 51.0)
        span = {k: [float(min(r[k] for r in late)), float(max(r[k] for r in late))] for k in keys}
        out["a"][name] = dict(detection={k: det[k] for k in keys + ["t"]}, after_excision=span,
                              line_at_detection=m["line_at_detection"])
        print("(a) %s detection t = %.3f: as written %.4f (inner %.4f mid %.4f outer %.4f); /Ebox(t) %.5f; /Ebox(0) %.5f"
              " (inner %.5f outer %.5f); x line outside finder %.4f" % (
                  name, det["t"], det["total"], det["inner"], det["middle"], det["outer"], det["total_boxE_t"],
                  det["total_boxE_0"], det["inner_boxE_0"], det["outer_boxE_0"], m["line_at_detection"]["ratio"]))
        print("    after excision t = 46.75-51: as written %.4f .. %.4f; /Ebox(t) %.4f .. %.4f; /Ebox(0) %.5f .. %.5f"
              " (inner %.5f .. %.5f, outer %.5f .. %.5f)" % (
                  *span["total"], *span["total_boxE_t"], *span["total_boxE_0"], *span["inner_boxE_0"],
                  *span["outer_boxE_0"]))
    json.dump(out, open(os.path.join(a.out, "dl_judge.json"), "w"), indent=1, default=float)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(HERE, "..", "..", "note", "scripts"))
    import figstyle as fs
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.6))
    for name, m, c in ((a.ref + " (faces 32)", R, fs.PAL["blue"]), (a.leg + " (faces 64)", L, fs.PAL["red"])):
        rg = [r for r in m["region"] if r["t"] >= 38.0]
        t = [r["t"] for r in rg]
        ax[0].semilogy(t, [r["outer_boxE_0"] for r in rg], color=c, label=name)
        ax[1].semilogy(t, [r["inner_boxE_0"] for r in rg], color=c, label=name)
        ax[2].semilogy(t, [r["total"] for r in rg], color=c, label=name + " as written")
        ax[2].semilogy(t, [r["total_boxE_0"] for r in rg], color=c, ls="--", label=name + " /Ebox(0)")
    ax[0].axhline(0.016, color="0.5", lw=0.6, ls=":")
    ax[0].axhline(0.024, color="0.5", lw=0.6, ls="-.")
    ax[0].set_title("outer part (13 to faces) / Ebox(0)", fontsize=7)
    ax[1].set_title("inner part (horizon to 4.25) / Ebox(0)", fontsize=7)
    ax[2].axhline(0.1, color="k", lw=0.6, ls=":")
    ax[2].set_title("exterior ratio: as written and /Ebox(0)", fontsize=7)
    for x in ax:
        x.axvline(L["persistent_from_t"], color="0.6", lw=0.5)
        x.set_xlabel("t / M")
        x.legend(fontsize=5.5, frameon=False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(a.out, "fig_dl_judge." + ext), dpi=200)


if __name__ == "__main__":
    main()
