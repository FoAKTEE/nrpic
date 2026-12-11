"""Run G: the NR members of the screened strata (run F, the reader's zeta of a dump) against the model fields
zeta = -2 ln(1 - zeta_g/2) of the same seeds (run D). Predictions P-CR-19 to 24 (JOURNAL entry 11).

    python compare_nr.py OUT --A <run A> --model <run D> --nr <run F> --pilot <results/pilot_peaks.txt>

Writes compare_nr.json and pilot_peaks_nr.txt: the pilot peaks selected on the NR fields by the rule of
analyse.pilot, each with member, dump, centre (index units of the dump's 128^3 array), rbar and r_m.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crit_lib as cl  # noqa: E402
import analyse as an  # noqa: E402

N = 128
CELL = N / cl.TWO_PI
SHOW = ("L1p", "A2_8", "B8", "S587_8", "A2", "T2_8")


def rows_of(mem, const):
    rows = []
    for m in mem:
        o = m["R3_b32"]
        row = dict(seed=int(m["seed"]), stratum=int(m["stratum"]), s_full=m["nu_max"], X=o["X"],
                   x=[float(v) % N for v in o["x"]], conv=bool(o["conv"]), rbar_edge=bool(o["rbar_edge"]),
                   rbar=o["rbar"], rsh8=o["rsh_m64"], rsh=o["rsh"], cm8=float(cl.c_of_cl(o["clm_m64"])),
                   A_rbar=o["A_rbar"], A_rsh=o["A_rsh"], A_rsh8=o["A_rsh_m64"], clm=o["clm"], clm8=o["clm_m64"],
                   qlin=o["qlin"], qlin8=o["qlin_m64"], cross8=bool(o["crossA_sh_0.4_m64"]),
                   cross=bool(o["crossA_sh_0.4"]), dump=rel(m.get("dump")))
        row["lam"] = {c: float(an.lam_c(o, c, const)) for c in an.CANDS}
        rows.append(row)
    return rows


def rel(path):
    """The dump's path from the root of the main checkout."""
    k = path.find("scratch/orch/") if path else -1
    return path[k:] if k >= 0 else path


def wrap(d):
    return (np.asarray(d) + N / 2) % N - N / 2


def binof(x):
    q = x / an.X_PROP
    for b, (lo, hi) in enumerate(zip(an.PILOT_BINS[:-1], an.PILOT_BINS[1:])):
        if lo <= q < hi:
            return b
    return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--A", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--nr", required=True)
    ap.add_argument("--pilot", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mp = json.load(open(os.path.join(a.A, "meanprofile.json")))
    const = mp["32code"]["R3"]["A_rsh"]["at_cross"]
    memM = json.load(open(os.path.join(a.model, "members_screen.json")))["members"]
    D = json.load(open(os.path.join(a.nr, "members_screen.json")))
    memN = D["members"]
    rm = {r["seed"]: r for r in rows_of(memM, const)}
    rn = rows_of(memN, const)
    res = dict(n=len(rn), dump=D["meta"].get("dump"))
    strata = sorted({r["stratum"] for r in rn})
    print(f"{len(rn)} NR members (dump {res['dump']}), {len(rm)} model members; strata {strata}; X_c = {an.X_PROP}")

    # ---------------------------------------------------------------- P-CR-19: the same field
    nr = {k: np.array([m["nr"][k] for m in memN]) for k in memN[0]["nr"]}
    res["P19"] = {k: [float(v.min()), float(v.max()), float(v.mean())] for k, v in nr.items()}
    ratio = nr["rms_nr"] / nr["rms_model"]
    print("\nP-CR-19 the same field (mesh as stored, no shift):")
    print(f"   correlation NR against model: {nr['corr'].min():.4f} to {nr['corr'].max():.4f}; against the Gaussian "
          f"field: {nr['corr_gauss'].min():.4f} to {nr['corr_gauss'].max():.4f}; on |n| <= 8: "
          f"{nr['corr8'].min():.4f} to {nr['corr8'].max():.4f}")
    print(f"   rms(NR)/rms(model): {ratio.min():.5f} to {ratio.max():.5f}; rms of the difference / rms: "
          f"{(nr['rms_diff'] / nr['rms_nr']).min():.4f} to {(nr['rms_diff'] / nr['rms_nr']).max():.4f}")
    print(f"   after a half-cell shift of the model field (+1/2 cell on each axis): correlation "
          f"{nr['corr_halfcell'].min():.6f} to {nr['corr_halfcell'].max():.6f}; rms of the difference / rms "
          f"{(nr['rms_diff_halfcell'] / nr['rms_nr']).min():.2e} to {(nr['rms_diff_halfcell'] / nr['rms_nr']).max():.2e}; "
          f"largest |difference| {nr['max_diff_halfcell'].min():.2e} to {nr['max_diff_halfcell'].max():.2e}; "
          f"|max(NR) - max(model)| up to {nr['max_diff_halfcell_at_peak'].max():.2e}")
    print(f"   dump time {nr['time'].min():.4f} to {nr['time'].max():.4f}; max zeta NR {nr['max_nr'].min():.3f} to "
          f"{nr['max_nr'].max():.3f}; model cells beyond the pole: {int(nr['trapped_model'].sum())}")

    # ---------------------------------------------------------------- P-CR-20: X, centre, radius
    d = np.array([wrap(np.array(r["x"]) - np.array(rm[r["seed"]]["x"])) for r in rn])
    dist = np.sqrt((d ** 2).sum(1))
    same = dist < 2.0
    dh = d + 0.5
    disth = np.sqrt((dh ** 2).sum(1))
    lx = np.array([np.log(r["X"] / rm[r["seed"]]["X"]) for r in rn])
    lr = np.array([np.log(r["rsh8"] / rm[r["seed"]]["rsh8"]) for r in rn])
    lb = np.array([np.log(r["rbar"] / rm[r["seed"]]["rbar"]) for r in rn])
    convb = np.array([r["conv"] and rm[r["seed"]]["conv"] for r in rn])
    res["P20"] = dict(same=int(same.sum()), n=len(rn), mean_d=d[same].mean(0).tolist(),
                      median_dist=float(np.median(dist[same])), median_dist_halfcell=float(np.median(disth[same])),
                      max_dist_halfcell=float(disth[same].max()), lnX_mean=float(lx[same].mean()),
                      lnX_sd=float(lx[same].std(ddof=1)), lnX_maxabs=float(np.abs(lx[same]).max()),
                      lnrm_mean=float(lr[same].mean()), lnrm_sd=float(lr[same].std(ddof=1)),
                      lnrm_maxabs=float(np.abs(lr[same]).max()), lnrbar_sd=float(lb[same].std(ddof=1)),
                      lnrbar_maxabs=float(np.abs(lb[same]).max()))
    p = res["P20"]
    print("\nP-CR-20 the main peak, NR against model:")
    print(f"   centres within 2 cells: {p['same']} of {p['n']}; mean displacement (NR - model, cells) "
          f"({p['mean_d'][0]:+.4f}, {p['mean_d'][1]:+.4f}, {p['mean_d'][2]:+.4f}); median distance "
          f"{p['median_dist']:.4f}; after adding the half cell: median {p['median_dist_halfcell']:.2e}, largest "
          f"{p['max_dist_halfcell']:.2e}")
    print(f"   ln(X_NR/X_model): mean {p['lnX_mean']:+.2e}, sd {p['lnX_sd']:.2e}, largest {p['lnX_maxabs']:.2e}; "
          f"ln(r_m ratio), r_m = r_sh(8): mean {p['lnrm_mean']:+.2e}, sd {p['lnrm_sd']:.2e}, largest "
          f"{p['lnrm_maxabs']:.2e}; ln(rbar ratio): sd {p['lnrbar_sd']:.2e}, largest {p['lnrbar_maxabs']:.2e}")
    cs = same & convb
    print(f"   the same, members converged in both ({int(cs.sum())}): ln X largest {np.abs(lx[cs]).max():.2e}; "
          f"ln r_m largest {np.abs(lr[cs]).max():.2e}; ln rbar largest {np.abs(lb[cs]).max():.2e}; distance after the "
          f"half cell largest {disth[cs].max():.2e}")
    strict = disth < 0.05
    res["P25a"] = dict(same_strict=int(strict.sum()), lnX_maxabs=float(np.abs(lx[strict]).max()),
                       lnX_mean=float(lx[strict].mean()), lnrbar_maxabs=float(np.abs(lb[strict]).max()),
                       lnrm_maxabs=float(np.abs(lr[strict]).max()))
    q = res["P25a"]
    print(f"   the same maximum (distance below 0.05 cell after the half cell): {q['same_strict']} of {len(rn)}; on those "
          f"ln X: mean {q['lnX_mean']:+.2e}, largest {q['lnX_maxabs']:.2e}; ln rbar largest {q['lnrbar_maxabs']:.2e}; "
          f"ln r_m largest {q['lnrm_maxabs']:.2e}")
    for r, dd, a_, b_ in zip(rn, disth, lx, lb):
        if 0.05 <= dd and np.sqrt(((wrap(np.array(r["x"]) - np.array(rm[r["seed"]]["x"]))) ** 2).sum()) < 2.0:
            print(f"   not the same point: s{r['stratum']:02d}_{r['seed']} distance {dd:.3f} cells, ln X {a_:+.2e}, ln rbar "
                  f"{b_:+.2e}, converged NR {r['conv']} model {rm[r['seed']]['conv']}")
    for nm_, mem in (("NR", memN), ("model", memM)):
        oo = [m["R3_b32"] for m in mem]
        if "X_single" in oo[0]:
            up = np.array([np.log(x["X"] / x["X_single"]) for x in oo])
            res["P25b_" + nm_] = dict(up=int((up > 1e-6).sum()), up_max=float(up.max()), down=int((up < -1e-6).sum()),
                                      distinct=int(sum(x["n_distinct"] > 1 for x in oo)),
                                      not_conv=int(sum(not x["conv"] for x in oo)),
                                      single_not_conv=int(sum(not x["conv_single"] for x in oo)))
            q = res["P25b_" + nm_]
            sec = np.array([x["X_second"] / x["X"] for x in oo if x.get("X_second")])
            print(f"   multi-start, {nm_}: X above the single start for {q['up']} members (largest {q['up_max']:.4f} in ln), "
                  f"below for {q['down']}; members with more than one maximum among the starts {q['distinct']} "
                  f"(runner-up at {sec.min() if sec.size else float('nan'):.3f} to {sec.max() if sec.size else float('nan'):.3f} "
                  f"of X); not converged {q['not_conv']} (single start: {q['single_not_conv']})")
    if (~same).any():
        for r, dd in zip(rn, dist):
            if dd >= 2.0:
                print(f"   another peak: s{r['stratum']:02d}_{r['seed']} distance {dd:.1f} cells, X NR {r['X']:.4f} "
                      f"model {rm[r['seed']]['X']:.4f}, converged NR {r['conv']} model {rm[r['seed']]['conv']}")
    print(f"   Newton search not converged: NR {sum(not r['conv'] for r in rn)}, model "
          f"{sum(not rm[r['seed']]['conv'] for r in rn)}")

    # ---------------------------------------------------------------- P-CR-21 / 22 / candidates by stratum
    print("\nP-CR-21 members with X >= X_c by stratum, NR (model):")
    res["P21"] = {}
    for st in strata:
        g = [r for r in rn if r["stratum"] == st]
        k = sum(r["X"] >= an.X_PROP for r in g)
        km = sum(rm[r["seed"]]["X"] >= an.X_PROP for r in g)
        res["P21"][st] = [int(k), int(km), len(g)]
        print(f"   s{st:02d}: {k} ({km}) of {len(g)}; X from {min(r['X'] for r in g):.4f} to {max(r['X'] for r in g):.4f}")
    print("\nP-CR-22 the areal average of C (reader's construction) at the member's own amplitude, by stratum:")
    res["P22"] = {}
    for st in strata:
        g = [r for r in rn if r["stratum"] == st]
        ab = np.array([r["A_rbar"] for r in g])
        ash = np.array([r["A_rsh"] for r in g])
        a8 = np.array([r["A_rsh8"] for r in g])
        k0 = sum(r["lam"]["K0"] <= 1 for r in g)
        res["P22"][st] = dict(mean_rbar=float(ab.mean()), sd_rbar=float(ab.std(ddof=1)), share_rbar=float((ab >= 0.4).mean()),
                              mean_rsh=float(ash.mean()), share_rsh=float((ash >= 0.4).mean()),
                              mean_rsh8=float(a8.mean()), share_rsh8=float((a8 >= 0.4).mean()), K0=int(k0), n=len(g),
                              X_mean=float(np.mean([r["X"] for r in g])))
        q = res["P22"][st]
        print(f"   s{st:02d} (mean X {q['X_mean']:.3f}): inside rbar mean {q['mean_rbar']:.4f} sd {q['sd_rbar']:.4f}, "
              f">= 2/5: {int(round(q['share_rbar'] * len(g)))} of {len(g)}; pipeline rule K0: {k0}; inside r_sh (all "
              f"modes) mean {q['mean_rsh']:.4f}, >= 2/5: {int(round(q['share_rsh'] * len(g)))}; inside r_sh(8) on "
              f"|n| <= 8 mean {q['mean_rsh8']:.4f}, >= 2/5: {int(round(q['share_rsh8'] * len(g)))}")
    X = np.array([r["X"] for r in rn])
    ab = np.array([r["A_rbar"] for r in rn])
    sl = np.polyfit(X, ab, 1)
    res["P22"]["slope_rbar_vs_X"] = float(sl[0])
    print(f"   all {len(rn)}: slope of the average inside rbar against X {sl[0]:+.3f}; mean {ab.mean():.4f}, sd "
          f"{ab.std(ddof=1):.4f}")
    use = ["K0", "A1", "A2", "A2_8", "B8", "S587_8", "L1p", "L1g", "T2_8"]
    print("\ncollapse (lambda_c <= 1) by stratum on the NR fields (model in brackets); decisions that differ:")
    res["cands"] = {}
    for c in use:
        cells = []
        for st in strata:
            g = [r for r in rn if r["stratum"] == st]
            cells.append(f"{sum(r['lam'][c] <= 1 for r in g)} ({sum(rm[r['seed']]['lam'][c] <= 1 for r in g)})")
        diff = sum((r["lam"][c] <= 1) != (rm[r["seed"]]["lam"][c] <= 1) for r in rn)
        okk = [r for r in rn if np.isfinite(r["lam"][c]) and np.isfinite(rm[r["seed"]]["lam"][c]) and c != "K0"]
        dl = np.array([np.log(r["lam"][c] / rm[r["seed"]]["lam"][c]) for r in okk]) if okk else np.zeros(1)
        res["cands"][c] = dict(cells=cells, differ=int(diff), max_dln=float(np.abs(dl).max()))
        print(f"   {c:7s} " + "  ".join(cells) + f"   differ {diff}; largest |d ln lambda_c| {np.abs(dl).max():.2e}")

    # ---------------------------------------------------------------- P-CR-23: the smooth candidates
    ok = np.array([r["cross8"] for r in rn])
    la = np.array([np.log(r["lam"]["A2_8"] / r["lam"]["L1p"]) for r in rn])
    xc = np.array([r["lam"]["A2_8"] * r["X"] for r in rn])
    res["P23"] = dict(sd=float(la.std(ddof=1)), mean=float(la.mean()), Xc_geo=float(np.exp(np.log(xc[ok]).mean())),
                      Xc_sd=float(np.log(xc[ok]).std(ddof=1)), no_cross=int((~ok).sum()))
    p = res["P23"]
    print(f"\nP-CR-23 ln[lambda_c(A2 on |n| <= 8)/lambda_c(L1)]: mean {p['mean']:+.4f}, sd {p['sd']:.4f}; X_c of A2 on "
          f"|n| <= 8: geometric mean {p['Xc_geo']:.4f}, sd of ln {p['Xc_sd']:.4f}; members without a first crossing: "
          f"{p['no_cross']}")
    for c in ("B8", "S587_8"):
        v = np.array([r["lam"][c] * r["X"] for r in rn])
        print(f"   X_c of {c}: geometric mean {np.exp(np.log(v).mean()):.4f}, sd of ln {np.log(v).std(ddof=1):.4f}")

    # ---------------------------------------------------------------- P-CR-24: the pilot peaks of entry 9 on NR
    byseed = {r["seed"]: r for r in rn}
    old = [ln.split() for ln in open(a.pilot) if ln.strip() and not ln.startswith("#")]
    print("\nP-CR-24 the pilot peaks of entry 9 (selected on the model field) on the NR field:")
    print("   stage  bin rule    member              X model  X NR     X/X_c  bin NR  centre NR (index units of the dump)"
          "   r_m NR cells  rbar NR cells")
    inside = samebin = 0
    res["P24"] = []
    for t in old:
        stage, b, rule, seed, st = t[0], int(t[1]), t[2], int(t[3]), int(t[4])
        r = byseed[seed]
        bn = binof(r["X"])
        if stage == "stage1":
            inside += bn >= 0
            samebin += bn == b
        res["P24"].append(dict(stage=stage, bin=b, rule=rule, seed=seed, stratum=st, X_model=float(t[5]), X_nr=r["X"],
                               bin_nr=bn, x=r["x"], rsh8=r["rsh8"], rbar=r["rbar"], dump=r["dump"]))
        print(f"   {stage} {b}   {rule:6s}  s{st:02d}_{seed}  {float(t[5]):.4f}   {r['X']:.4f}   {r['X'] / an.X_PROP:.3f}  "
              f"{bn:2d}      ({r['x'][0]:7.3f}, {r['x'][1]:7.3f}, {r['x'][2]:7.3f})          {r['rsh8'] * CELL:6.2f}        "
              f"{r['rbar'] * CELL:6.2f}")
    res["P24_count"] = dict(inside=int(inside), samebin=int(samebin))
    print(f"   first stage: inside X/X_c 0.85 to 1.15 on the NR field: {inside} of 16; in the same bin: {samebin} of 16")

    # ---------------------------------------------------------------- the pilot on the NR fields, same rule
    sel = an.pilot(rn)
    oldkey = {(t[0], int(t[3])) for t in old}
    res["pilot_nr"] = sel
    with open(os.path.join(a.out, "pilot_peaks_nr.txt"), "w") as fh:
        fh.write("# pilot peaks for the collapse leg, on the NR members themselves (criterion agent, run G).\n"
                 "# Field: the reader's zeta (collapse/nr_member_id.reader_zeta, box mean removed) of dump %s of the\n"
                 "# member. Construction: reader (angular mean of zeta about the centre). X = max over centre and radius\n"
                 "# of Cbar_l[zeta]; X_c = %.3f. Centre: the arg-max, in index units of the dump's 128^3 array (the\n"
                 "# convention of nr_member_id.recentre), periodic. r_m = radius of the largest C_l of the angular-mean\n"
                 "# profile restricted to |n| <= 8; rbar = arg-max radius of Cbar_l; both in cells of the 128^3 mesh\n"
                 "# (r/box = cells/128). lambda_c: predicted critical scale of zeta -> lambda zeta per candidate.\n"
                 "# Rule of selection: analyse.pilot (in each bin of X/X_c the extremes of ln[lam(A2,8)/lam(L1)] and of\n"
                 "# ln[lam(A2,full)/lam(A2,8)], in turn). Dump paths from the root of the main checkout.\n"
                 % (res["dump"], an.X_PROP))
        fh.write("# stage bin rule member X X/X_c cx cy cz r_m_cells rbar_cells r_m_over_box C(r_m) lam_L1 lam_A2_8 lam_B_8 "
                 "lam_S587_8 lam_A2_full lam_T2_8 dump\n")
        for stage in ("stage1", "stage2"):
            for r in sel[stage]:
                fh.write(f"{stage} {r['bin']} {r['rule']} s{r['stratum']:02d}_{r['seed']} {r['X']:.5f} "
                         f"{r['X'] / an.X_PROP:.4f} {r['x'][0]:.4f} {r['x'][1]:.4f} {r['x'][2]:.4f} "
                         f"{r['rsh8'] * CELL:.3f} {r['rbar'] * CELL:.3f} {r['rsh8'] / cl.TWO_PI:.5f} {r['cm8']:.4f} "
                         + " ".join(f"{r['lam'][c]:.4f}" for c in SHOW) + f" {r['dump']}\n")
    selm = an.pilot(list(rm.values()))
    for stage in ("stage1", "stage2"):
        place = sum(x["seed"] == y["seed"] for x, y in zip(sel[stage], selm[stage]))
        res["P25d_" + stage] = int(place)
        print(f"\nthe pilot rule on the NR fields against the same rule on the model fields of THIS comparison, {stage}: "
              f"the same member in {place} of {len(sel[stage])} places")
    for stage in ("stage1", "stage2"):
        new = [(stage, r["seed"]) for r in sel[stage]]
        print(f"\nPILOT on the NR fields, {stage}: {sum(k in oldkey for k in new)} of {len(new)} are the peaks of entry 9's "
              f"{stage}")
        print("   bin rule    member              X       X/X_c  centre (index units of the dump)   r_m    rbar   r_m/box "
              " C(r_m)  lam_c: L1    A2(8)  B(8)   S587(8) A2full T2(8)  in entry 9")
        for r in sel[stage]:
            print(f"   {r['bin']}   {r['rule']:6s}  s{r['stratum']:02d}_{r['seed']}  {r['X']:.4f}  {r['X'] / an.X_PROP:.3f}  "
                  f"({r['x'][0]:7.3f}, {r['x'][1]:7.3f}, {r['x'][2]:7.3f})      {r['rsh8'] * CELL:5.2f}  {r['rbar'] * CELL:5.2f}  "
                  f"{r['rsh8'] / cl.TWO_PI:.4f}   {r['cm8']:.3f}        "
                  + "  ".join(f"{r['lam'][c]:.3f}" for c in SHOW)
                  + f"   {'yes' if (stage, r['seed']) in oldkey else 'no'}   (bin holds {r['n_in_bin']})")
    json.dump(res, open(os.path.join(a.out, "compare_nr.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
