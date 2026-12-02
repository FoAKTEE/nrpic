#!/usr/bin/env python3
"""Tests T1-T10 of journal entry 1 (package future/f7): every estimator on maps with a known answer.

    test_estimators.py OUT --spec-dir <dir with b00i_zeta.npy> [--seeds 16] [--quick]

The 128^3 test spectrum is the shell power of saved G3 zeta maps (b000..b009 of a G3 reading run directory),
cut to |n|^2 <= 1024 (the injected band). Writes OUT/tests.json, OUT/tests_maps.npz, OUT/fig_f7_tests.{png,pdf}.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "python", "nrpic"))
import bispec as bs  # noqa: E402

EDGES128 = [1.0, 2.0, 3.0, 4.0, 5.5, 7.5, 10.0, 13.0, 17.5, 24.0, 32.0001]
SIG_T = 2.2e-3                 # sigma_g of T3 (eps = 0.0033 at f_NL = 2.5)
FNLS = [0.0, 2.5, 10.0, 50.0]
G3_SIG, G3_B = 0.494, 6.647e-3  # T5: the gate's sigma_lin and a_zeta


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def spectrum_table(spec_dir, N):
    g = bs.Grid(N)
    s_acc, m_acc, n = None, None, 0
    for i in range(10):
        p = os.path.join(spec_dir, f"b{i:03d}_zeta.npy")
        if not os.path.exists(p):
            continue
        z = np.load(p).astype(np.float64)
        F = bs.rfft(z)
        F[0, 0, 0] = 0.0
        s, m = g.shell_power(F)
        s_acc = s if s_acc is None else s_acc + s
        m_acc = m if m_acc is None else m_acc + m
        n += 1
    with np.errstate(invalid="ignore", divide="ignore"):
        tab = np.where(m_acc > 0, s_acc / m_acc, 0.0)
    tab[1025:] = 0.0
    tab[0] = 0.0
    return tab, n


# ------------------------------------------------------------------------------------------------ T1
def t1_bruteforce():
    N = 12
    edges = [1.0, 2.0, 3.0, 4.5, 6.0]
    sb = bs.ScalarBispectrum(N, edges)
    rng = np.random.default_rng(1)
    f = rng.standard_normal((N, N, N))
    B = sb.measure(f)
    F = np.fft.fftn(f)
    n1d = np.fft.fftfreq(N, 1.0 / N).astype(int)
    vecs = np.array([(a, b, c) for a in n1d for b in n1d for c in n1d])
    mag = np.sqrt((vecs ** 2).sum(1))
    idx = [np.where((mag >= lo) & (mag < hi))[0] for lo, hi in zip(edges[:-1], edges[1:])]

    def wrap(v):
        return ((v + N // 2) % N) - N // 2

    lut = {tuple(v): i for i, v in enumerate(vecs)}
    worst = 0.0
    out = {}
    for c in sb.cfg:
        tot, cnt = 0.0 + 0.0j, 0
        set3 = set(idx[c[2]].tolist())
        for i in idx[c[0]]:
            for j in idx[c[1]]:
                v3 = wrap(-(vecs[i] + vecs[j]))
                k = lut[tuple(v3)]
                if k in set3:
                    a, b_, cc = vecs[i] % N, vecs[j] % N, v3 % N
                    tot += F[a[2], a[1], a[0]] * F[b_[2], b_[1], b_[0]] * F[cc[2], cc[1], cc[0]]
                    cnt += 1
        ref = (tot / cnt).real
        rel = abs(B[c] - ref) / max(abs(ref), 1e-300)
        cntrel = abs(cnt - sb.ntri[c]) / cnt
        worst = max(worst, rel, cntrel)
        out[str(c)] = dict(fft=B[c], brute=ref, ntri_fft=sb.ntri[c], ntri_brute=cnt)
    return dict(worst_rel=worst, holds=bool(worst < 1e-8), configs=out)


# ------------------------------------------------------------------------------------------------ scalar
def measure_all(sb, f):
    B = sb.measure(f)
    bh = sb.b_hat(B)
    res = dict(bh=np.array([bh[c] for c in sb.cfg]))
    for name in ("all", "squeezed", "equilateral", "min>=13"):
        res[name] = sb.combine(bh, sb.subset(name))[0]
    res.update(bs.one_point(f))
    return res


def run_scalar(tab, seeds, quick):
    N = 128
    sb = bs.ScalarBispectrum(N, EDGES128)
    g0 = sb.g
    P = g0.power_from_table(tab)
    var = float(np.sum(P * g0.wt) / N ** 3)       # sigma^2 of g = sum_n P_d / N^3
    P_unit = P / var                               # unit variance
    out = dict(N=N, edges=EDGES128, configs=[list(c) for c in sb.cfg], sigma_table=math.sqrt(var))
    rec = {}
    sbs = {}
    for lab, sig in (("T", SIG_T), ("G3", G3_SIG)):
        s = bs.ScalarBispectrum.__new__(bs.ScalarBispectrum)
        s.__dict__.update(sb.__dict__)
        s.set_power(P_unit * sig ** 2)
        sbs[lab] = s
    out["sig_b_gauss_T"] = [sbs["T"].sig_b[c] for c in sb.cfg]
    out["sig_b_comb_gauss_T"] = sbs["T"].combine({c: 0.0 for c in sb.cfg}, sb.cfg)[1]
    out["sig_b_comb_gauss_G3"] = sbs["G3"].combine({c: 0.0 for c in sb.cfg}, sb.cfg)[1]
    for c in ("squeezed", "equilateral", "min>=13"):
        out[f"n_cfg_{c}"] = len(sb.subset(c))
    for s_i in range(seeds):
        rng = np.random.default_rng(20261202 + s_i)
        gu = bs.gaussian_field(g0, P_unit, rng)          # unit-variance Gaussian with the G3 shape
        t0 = time.time()
        for f in FNLS:
            b = 0.6 * f                            # b = (3/5) f_NL
            g = SIG_T * gu
            zp, zm = bs.local_map(g, b), bs.local_map(-g, b)
            rec.setdefault(f"T_f{f}_p", []).append(measure_all(sbs["T"], zp))
            rec.setdefault(f"T_f{f}_m", []).append(measure_all(sbs["T"], zm))
            rec.setdefault(f"T_f{f}_a", []).append(bs.pair_regression(zp, zm))
            if quick and f > 2.5:
                break
        g = G3_SIG * gu
        zp, zm = bs.local_map(g, G3_B), bs.local_map(-g, G3_B)
        rec.setdefault("G3_p", []).append(measure_all(sbs["G3"], zp))
        rec.setdefault("G3_m", []).append(measure_all(sbs["G3"], zm))
        rec.setdefault("G3_a", []).append(bs.pair_regression(zp, zm))
        # T7: gradient term, c chosen so that its skewness is that of f_NL = 10 at sigma_g = SIG_T
        g = SIG_T * gu
        cgrad = 0.6 * 10.0 / 3.0
        zp, zm = bs.gradient_map(g0, g, cgrad, 16.0), bs.gradient_map(g0, -g, cgrad, 16.0)
        rec.setdefault("GR_p", []).append(measure_all(sbs["T"], zp))
        rec.setdefault("GR_m", []).append(measure_all(sbs["T"], zm))
        log(f"seed {s_i} done in {time.time() - t0:.1f} s")
    return out, rec, sbs["T"]


def summarise(out, rec, sb):
    S = {}
    cfg = sb.cfg
    for key in sorted(k for k in rec if k.endswith("_p")):
        base = key[:-2]
        P, M = rec[base + "_p"], rec[base + "_m"]
        n = len(P)
        d = {}
        for name in ("all", "squeezed", "equilateral", "min>=13", "fnl_1pt"):
            up = np.array([r[name] for r in P])
            pr = 0.5 * (up + np.array([r[name] for r in M]))
            conv = (5.0 / 3.0) if name != "fnl_1pt" else 1.0
            d[name] = dict(unpaired_mean=float(conv * up.mean()), unpaired_se=float(conv * up.std(ddof=1) / math.sqrt(n)),
                           unpaired_sd=float(conv * up.std(ddof=1)),
                           paired_mean=float(conv * pr.mean()), paired_se=float(conv * pr.std(ddof=1) / math.sqrt(n)),
                           paired_sd=float(conv * pr.std(ddof=1)))
        bhP = np.array([r["bh"] for r in P])
        bhM = np.array([r["bh"] for r in M])
        bpair = 0.5 * (bhP + bhM)
        d["per_cfg_unpaired_mean"] = (5.0 / 3.0 * bhP.mean(0)).tolist()
        d["per_cfg_unpaired_sd"] = (5.0 / 3.0 * bhP.std(0, ddof=1)).tolist()
        d["per_cfg_paired_mean"] = (5.0 / 3.0 * bpair.mean(0)).tolist()
        d["per_cfg_paired_se"] = (5.0 / 3.0 * bpair.std(0, ddof=1) / math.sqrt(n)).tolist()
        # chi^2 of constancy (paired, errors from the scatter over maps)
        m, se = bpair.mean(0), bpair.std(0, ddof=1) / math.sqrt(n)
        if np.all(se > 0):
            w = 1.0 / se ** 2
        else:                  # f_NL = 0: the pair mean vanishes identically; use the unpaired scatter
            se = bhP.std(0, ddof=1) / math.sqrt(n)
            m = bhP.mean(0)
            w = 1.0 / se ** 2
        mc = np.sum(w * m) / np.sum(w)
        d["shape_chi2"] = float(np.sum((m - mc) ** 2 * w))
        d["shape_dof"] = int(len(cfg) - 1)
        d["shape_mean_fnl"] = float(5.0 / 3.0 * mc)
        if base + "_a" in rec:
            a = np.array(rec[base + "_a"])
            d["pair_regression_fnl"] = dict(mean=float(5.0 / 3.0 * a.mean()), se=float(5.0 / 3.0 * a.std(ddof=1) / math.sqrt(n)))
        # standard error against the number of boxes (unpaired and paired), combined "all"
        up = np.array([r["all"] for r in P]) * 5.0 / 3.0
        pr = 0.5 * (up + np.array([r["all"] for r in M]) * 5.0 / 3.0)
        nb = [k for k in (1, 2, 4, 8, 16, 32) if k <= n]
        d["nbox"] = nb
        d["nbox_unpaired"] = [[float(up[:k].mean()), float(up[:k].std(ddof=1) / math.sqrt(k)) if k > 1 else float("nan")] for k in nb]
        d["nbox_paired"] = [[float(pr[:k].mean()), float(pr[:k].std(ddof=1) / math.sqrt(k)) if k > 1 else float("nan")] for k in nb]
        S[base] = d
    # T2: null scatter per configuration against the Gaussian error
    P0 = np.array([r["bh"] for r in rec["T_f0.0_p"]])
    ratio = P0.std(0, ddof=1) / np.array(out["sig_b_gauss_T"])
    S["T2_ratio_per_cfg"] = ratio.tolist()
    S["T2_ratio_median"] = float(np.median(ratio))
    S["T2_ratio_q10_q90"] = [float(np.quantile(ratio, 0.1)), float(np.quantile(ratio, 0.9))]
    return S


# ------------------------------------------------------------------------------------------------ tensors
def t8_projector():
    N = 32
    g = bs.Grid(N)
    rng = np.random.default_rng(5)
    E = bs.rfft(rng.standard_normal((N, N, N)))
    E[0, 0, 0] = 0.0
    kk = g.kvec
    Hs = {}
    for (i, j) in bs.COMP:
        Hs[(i, j)] = -kk[i] * kk[j] * E + (g.k2 * E / 3.0 if i == j else 0.0)
    T = bs.tt_project_half(Hs, g.kvec)
    num = sum(np.sum(np.abs(T[c]) ** 2) for c in bs.COMP)
    den = sum(np.sum(np.abs(Hs[c]) ** 2) for c in bs.COMP)
    G = bs.gaussian_tt(g, np.ones_like(g.k2), rng)
    G2 = bs.tt_project_half(G, g.kvec)
    idem = math.sqrt(sum(np.sum(np.abs(G2[c] - G[c]) ** 2) for c in bs.COMP) / sum(np.sum(np.abs(G[c]) ** 2) for c in bs.COMP))
    # transversality and trace of the projected field
    tr = np.sqrt(np.sum(np.abs(G2[(0, 0)] + G2[(1, 1)] + G2[(2, 2)]) ** 2) / sum(np.sum(np.abs(G2[c]) ** 2) for c in bs.COMP))
    div = 0.0
    for i in range(3):
        s = sum(kk[j] * (G2[(i, j)] if (i, j) in G2 else G2[(j, i)]) for j in range(3))
        div += np.sum(np.abs(s) ** 2)
    div = math.sqrt(div / sum(np.sum(g.k2 * np.abs(G2[c]) ** 2) for c in bs.COMP))
    return dict(scalar_left=math.sqrt(num / den), idempotence=idem, trace=float(tr), divergence=float(div),
                holds=bool(math.sqrt(num / den) < 1e-12 and idem < 1e-12 and tr < 1e-12 and div < 1e-12))


def t9_mixed(seeds):
    N = 64
    edges = [1.0, 3.0, 5.5, 9.0, 16.0001]
    te = bs.TensorEstimators(N, edges)
    g = te.g
    Pz = np.where((g.k2 > 0) & (g.k2 <= 256), np.where(g.k2 > 0, g.k2, 1.0) ** -1.5, 0.0)
    Pt = Pz.copy()
    tmpl = te.zzh_template(Pz)
    tmax = max(abs(v) for v in tmpl.values())
    cfgs = [c for c in te.cfg_zzh if abs(tmpl[c]) > 1e-6 * tmax]    # drop collinear-only (degenerate) bins
    T = np.array([tmpl[c] for c in cfgs])
    rng0 = np.random.default_rng(77)
    z0 = bs.gaussian_field(g, Pz, rng0)
    q0 = bs.half_to_real(bs.planted_tt_quadratic_scalar(g, z0), N)
    h0 = bs.half_to_real(bs.gaussian_tt(g, Pt, rng0), N)
    rq = math.sqrt(sum(np.mean(q0[c] ** 2) for c in bs.COMP))
    rh = math.sqrt(sum(np.mean(h0[c] ** 2) for c in bs.COMP))
    c1 = 0.3 * rh / rq
    res = {0.0: [], c1: []}
    direct_lin = []
    for s in range(seeds):
        rng = np.random.default_rng(3000 + s)
        z = bs.gaussian_field(g, Pz, rng)
        Zh = bs.rfft(z)
        Gf = te.filt_grad(Zh)
        Q = bs.planted_tt_quadratic_scalar(g, z)
        HG = bs.gaussian_tt(g, Pt, rng)
        Qf = te.filt_tensor(Q)
        lin = te.zzh(Gf, Qf)
        direct_lin.append([lin[c] for c in cfgs])
        HGf = te.filt_tensor(HG)
        base = te.zzh(Gf, HGf)
        for cval in res:
            res[cval].append([base[c] + cval * lin[c] for c in cfgs])
    out = dict(N=N, edges=edges, c1=c1, ncfg=len(cfgs))
    lin = np.array(direct_lin)
    out["template_vs_mc_ratio"] = (lin.mean(0) / T).tolist()
    out["template_vs_mc_ratio_se"] = (lin.std(0, ddof=1) / math.sqrt(seeds) / np.abs(T)).tolist()
    # amplitude estimator: c_hat = sum S T / var / sum T^2 / var, var from the c = 0 scatter
    S0 = np.array(res[0.0])
    var = S0.var(0, ddof=1)
    for cval, arr in res.items():
        arr = np.array(arr)
        ch = (arr * T / var).sum(1) / (T * T / var).sum()
        out[f"c_{'0' if cval == 0 else 'c1'}"] = dict(true=cval, mean=float(ch.mean()), se=float(ch.std(ddof=1) / math.sqrt(seeds)),
                                                     per_map=ch.tolist())
    return out


def t10_hhh(seeds):
    N = 64
    edges = [1.0, 3.0, 5.5, 9.0, 16.0001]
    te = bs.TensorEstimators(N, edges)
    g = te.g
    Pt = np.where((g.k2 > 0) & (g.k2 <= 256), np.where(g.k2 > 0, g.k2, 1.0) ** -1.5, 0.0)
    cfgs = te.cfg_hhh
    rng0 = np.random.default_rng(91)
    h0 = bs.half_to_real(bs.gaussian_tt(g, Pt, rng0), N)
    q0 = bs.half_to_real(bs.matrix_square_tt(g, h0), N)
    rq = math.sqrt(sum(np.mean(q0[c] ** 2) for c in bs.COMP))
    rh = math.sqrt(sum(np.mean(h0[c] ** 2) for c in bs.COMP))
    c1 = 0.3 * rh / rq
    tmpl, meas = [], {0.0: [], c1: [], 2 * c1: []}
    for s in range(2 * seeds):
        rng = np.random.default_rng(5000 + s)
        Hh = bs.gaussian_tt(g, Pt, rng)
        Hr = bs.half_to_real(Hh, N)
        Qh = bs.matrix_square_tt(g, Hr)
        Hf, Qf = te.filt_tensor(Hh), te.filt_tensor(Qh)
        if s < seeds:          # set A: Monte-Carlo template of the linear response
            r = [te.hhh(Qf, Hf, Hf), te.hhh(Hf, Qf, Hf), te.hhh(Hf, Hf, Qf)]
            tmpl.append([r[0][c] + r[1][c] + r[2][c] for c in cfgs])
        else:                  # set B: planted maps
            for cval in meas:
                Ff = [{k: Hf[b][k] + cval * Qf[b][k] for k in bs.COMP} for b in range(len(Hf))]
                m = te.hhh(Ff)
                meas[cval].append([m[c] for c in cfgs])
    T = np.array(tmpl).mean(0)
    Tse = np.array(tmpl).std(0, ddof=1) / math.sqrt(seeds)
    keep = np.abs(T) > 1e-6 * np.abs(T).max()
    T, Tse = T[keep], Tse[keep]
    meas = {k: [list(np.array(v)[keep]) for v in vals] for k, vals in meas.items()}
    cfgs = [c for c, k in zip(cfgs, keep) if k]
    S0 = np.array(meas[0.0])
    var = S0.var(0, ddof=1)
    out = dict(N=N, edges=edges, c1=c1, ncfg=len(cfgs), template_rel_se_median=float(np.median(Tse / np.abs(T))))
    for cval, arr in meas.items():
        arr = np.array(arr)
        ch = (arr * T / var).sum(1) / (T * T / var).sum()
        key = "c_0" if cval == 0 else ("c_c1" if abs(cval - c1) < 1e-12 * c1 else "c_2c1")
        out[key] = dict(true=cval, mean=float(ch.mean()), se=float(ch.std(ddof=1) / math.sqrt(seeds)), per_map=ch.tolist())
    out["chi2_null"] = float(np.sum(S0.mean(0) ** 2 / (var / seeds)))
    return out


# ------------------------------------------------------------------------------------------------ figure
def figure(out_dir, res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    S = res["scalar"]
    fig, ax = plt.subplots(2, 2, figsize=(fs.FULL_WIDTH, 6.2))
    a = ax[0, 0]
    cols = {2.5: fs.PAL["blue"], 10.0: fs.PAL["red"], 50.0: fs.PAL["green"]}
    for f, col in cols.items():
        if f"T_f{f}" not in S:
            continue
        d = S[f"T_f{f}"]
        nb = np.array(d["nbox"])
        up = np.array(d["nbox_unpaired"])
        pr = np.array(d["nbox_paired"])
        a.errorbar(nb * 0.96, up[:, 0] / f - 1, yerr=up[:, 1] / f, fmt="o", color=col, ms=4, capsize=2,
                   label=rf"$f_{{\rm NL}}={f:g}$ single")
        a.errorbar(nb * 1.04, pr[:, 0] / f - 1, yerr=pr[:, 1] / f, fmt="s", color=col, mfc="white", ms=4, capsize=2,
                   label=rf"$f_{{\rm NL}}={f:g}$ pairs")
    a.axhline(0.0, **fs.GUIDE)
    a.set_xscale("log", base=2)
    a.set_xlabel("number of boxes (pairs)")
    a.set_ylabel(r"$\hat f_{\rm NL}/f_{\rm NL}-1$")
    a.set_title("(a) local maps: bias and standard error", fontsize=9)
    a.legend(fontsize=6, ncol=2)
    a = ax[0, 1]
    idx = np.arange(len(res["scalar_meta"]["configs"]))
    for key, col, lab, scale in (("T_f10.0" if "T_f10.0" in S else "T_f2.5", fs.PAL["red"], r"local, $f_{\rm NL}=10$", 10.0),
                                  ("G3", fs.PAL["blue"], r"local, G3 regime", 5.0 / 3.0 * G3_B),
                                  ("GR", fs.PAL["green"], r"gradient term", None)):
        d = S[key]
        m = np.array(d["per_cfg_paired_mean"])
        se = np.array(d["per_cfg_paired_se"])
        sc = scale if scale is not None else d["shape_mean_fnl"]
        a.errorbar(idx, m / sc, yerr=se / abs(sc), fmt="o", ms=2.5, color=col, capsize=0, elinewidth=0.8,
                   label=lab + rf" ($\chi^2$/dof = {d['shape_chi2'] / d['shape_dof']:.2g})")
    a.axhline(1.0, **fs.GUIDE)
    a.set_xlabel("configuration index (b1 <= b2 <= b3)")
    a.set_ylabel(r"$\hat f_{\rm NL}$(config) / reference")
    a.set_title("(b) shape: per-configuration local estimate (pairs)", fontsize=9)
    a.legend(fontsize=6)
    a = ax[1, 0]
    r = np.array(S["T2_ratio_per_cfg"])
    a.plot(idx, r, "o", ms=3, color=fs.PAL["blue"], label="null maps: scatter / Gaussian error")
    a.axhline(1.0, **fs.GUIDE)
    a.axhspan(0.8, 1.25, color="grey", alpha=0.15)
    a.set_xlabel("configuration index")
    a.set_ylabel("ratio")
    a.set_title(f"(c) T2 error model (median {S['T2_ratio_median']:.3f})", fontsize=9)
    a.legend(fontsize=6)
    a = ax[1, 1]
    t9, t10 = res["T9"], res["T10"]
    labels, vals, errs, trues = [], [], [], []
    for lab, d in (("mixed c=0", t9["c_0"]), ("mixed c=c1", t9["c_c1"]),
                   ("tensor c=0", t10["c_0"]), ("tensor c=c1", t10["c_c1"]), ("tensor c=2c1", t10["c_2c1"])):
        ref = t9["c1"] if lab.startswith("mixed") else t10["c1"]
        labels.append(lab)
        vals.append(d["mean"] / ref)
        errs.append(d["se"] / ref)
        trues.append(d["true"] / ref)
    x = np.arange(len(labels))
    a.errorbar(x, vals, yerr=errs, fmt="o", color=fs.PAL["red"], ms=4, capsize=2, label="recovered (16 maps)")
    a.plot(x, trues, "_", color="k", ms=14, mew=1.5, label="planted")
    a.set_xticks(x)
    a.set_xticklabels(labels, rotation=20, fontsize=7)
    a.set_ylabel(r"amplitude / $c_1$")
    a.set_title("(d) mixed (Heron template) and tensor (MC template)", fontsize=9)
    a.legend(fontsize=6)
    fig.tight_layout()
    fs.save(fig, os.path.join(out_dir, "fig_f7_tests"))


# ------------------------------------------------------------------------------------------------ follow-up (entry 2)
def t2b_null(tab, seed0, nseeds):
    N = 128
    sb = bs.ScalarBispectrum(N, EDGES128)
    g0 = sb.g
    P = g0.power_from_table(tab)
    var = float(np.sum(P * g0.wt) / N ** 3)
    sb.set_power(P / var * SIG_T ** 2)
    vals, ones = [], []
    for s_i in range(seed0, seed0 + nseeds):
        rng = np.random.default_rng(20261202 + s_i)
        g = SIG_T * bs.gaussian_field(g0, P / var, rng)
        r = measure_all(sb, g)
        vals.append(5.0 / 3.0 * r["all"])
        ones.append(r["fnl_1pt"])
    return np.array(vals), np.array(ones)


def t10b_scan(seeds):
    N = 64
    edges = [1.0, 3.0, 5.5, 9.0, 16.0001]
    te = bs.TensorEstimators(N, edges)
    g = te.g
    Pt = np.where((g.k2 > 0) & (g.k2 <= 256), np.where(g.k2 > 0, g.k2, 1.0) ** -1.5, 0.0)
    cfgs = te.cfg_hhh
    rng0 = np.random.default_rng(91)
    h0 = bs.half_to_real(bs.gaussian_tt(g, Pt, rng0), N)
    q0 = bs.half_to_real(bs.matrix_square_tt(g, h0), N)
    c1 = 0.3 * math.sqrt(sum(np.mean(h0[c] ** 2) for c in bs.COMP)) / math.sqrt(sum(np.mean(q0[c] ** 2) for c in bs.COMP))
    cs = [0.25, 0.5, 1.0, 2.0]
    tmpl, odd = [], {c: [] for c in cs}
    for s in range(2 * seeds):
        rng = np.random.default_rng(5000 + s)          # the seeds of T10: set A = template, set B = planted
        Hh = bs.gaussian_tt(g, Pt, rng)
        Qh = bs.matrix_square_tt(g, bs.half_to_real(Hh, N))
        Hf, Qf = te.filt_tensor(Hh), te.filt_tensor(Qh)
        if s < seeds:
            r = [te.hhh(Qf, Hf, Hf), te.hhh(Hf, Qf, Hf), te.hhh(Hf, Hf, Qf)]
            tmpl.append([r[0][c] + r[1][c] + r[2][c] for c in cfgs])
        else:
            for cm in cs:
                cval = cm * c1
                Fp = [{k: Hf[b][k] + cval * Qf[b][k] for k in bs.COMP} for b in range(len(Hf))]
                Fm = [{k: Hf[b][k] - cval * Qf[b][k] for k in bs.COMP} for b in range(len(Hf))]
                mp, mm = te.hhh(Fp), te.hhh(Fm)
                odd[cm].append([0.5 * (mp[c] - mm[c]) for c in cfgs])
    T = np.array(tmpl).mean(0)
    keep = np.abs(T) > 1e-6 * np.abs(T).max()
    T = T[keep]
    var = np.array(odd[1.0])[:, keep].var(0, ddof=1)
    out = dict(c1=c1, cs=cs)
    for cm in cs:
        arr = np.array(odd[cm])[:, keep]
        ch = (arr * T / var).sum(1) / (T * T / var).sum() / (cm * c1)
        out[str(cm)] = dict(response_over_c=float(ch.mean()), se=float(ch.std(ddof=1) / math.sqrt(seeds)))
    # one kappa from the four points: response/c = 1 + kappa (c/c1)^2, weighted least squares in two parameters
    x = np.array([cm ** 2 for cm in cs])
    y = np.array([out[str(cm)]["response_over_c"] for cm in cs])
    e = np.array([out[str(cm)]["se"] for cm in cs])
    A = np.vstack([np.ones_like(x), x]).T
    W = np.diag(1 / e ** 2)
    cov = np.linalg.inv(A.T @ W @ A)
    coef = cov @ A.T @ W @ y
    out["fit"] = dict(a0=float(coef[0]), kappa=float(coef[1]), a0_se=float(math.sqrt(cov[0, 0])),
                      kappa_se=float(math.sqrt(cov[1, 1])), chi2=float(np.sum(((A @ coef - y) / e) ** 2)), dof=len(cs) - 2)
    return out


def followup(a):
    res = {}
    tab = np.load(os.path.join(a.first_run, "spectrum_table.npy"))
    first = json.load(open(os.path.join(a.first_run, "tests.json")))
    log("T2b")
    v, o = t2b_null(tab, 16, 48)
    # the 16 first null maps: unpaired combined estimates are in the first run only as means; recompute them here
    v16, o16 = t2b_null(tab, 0, 16)
    allv = np.concatenate([v16, v])
    res["T2b"] = dict(new48=dict(mean=float(v.mean()), se=float(v.std(ddof=1) / math.sqrt(v.size))),
                      first16_recomputed=dict(mean=float(v16.mean()), se=float(v16.std(ddof=1) / 4.0)),
                      all64=dict(mean=float(allv.mean()), se=float(allv.std(ddof=1) / 8.0), sd=float(allv.std(ddof=1))),
                      onepoint_all64=dict(mean=float(np.concatenate([o16, o]).mean()),
                                          sd=float(np.concatenate([o16, o]).std(ddof=1))),
                      first_run_unpaired_mean=first["scalar"]["T_f0.0"]["all"]["unpaired_mean"])
    log("T2b", res["T2b"]["all64"])
    log("T9b")
    t9 = t9_mixed(64)
    d = (np.array(t9["c_c1"]["per_map"]) - np.array(t9["c_0"]["per_map"])) / t9["c1"]
    c0 = np.array(t9["c_0"]["per_map"]) / t9["c1"]
    res["T9b"] = dict(n_maps=64, planted_response=dict(mean=float(d.mean()), se=float(d.std(ddof=1) / 8.0)),
                      null=dict(mean=float(c0.mean()), se=float(c0.std(ddof=1) / 8.0)),
                      template_vs_mc_median=float(np.median(t9["template_vs_mc_ratio"])),
                      template_vs_mc=t9["template_vs_mc_ratio"], template_vs_mc_se=t9["template_vs_mc_ratio_se"])
    log("T9b", res["T9b"]["planted_response"])
    log("T10b")
    res["T10b"] = t10b_scan(16)
    log("T10b", res["T10b"]["fit"])
    json.dump(res, open(os.path.join(a.out, "followup.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.8))
    a0 = ax[0]
    a0.hist(allv, bins=16, color=fs.PAL["blue"], alpha=0.7, label="64 null maps")
    a0.axvline(0.0, **fs.GUIDE)
    a0.axvline(allv.mean(), color=fs.PAL["red"], lw=1.2, label=f"mean {allv.mean():.2f} +- {allv.std(ddof=1) / 8:.2f}")
    a0.set_xlabel(r"$\hat f_{\rm NL}$ (unpaired, Gaussian maps)")
    a0.set_ylabel("maps")
    a0.set_title("(a) T2b null", fontsize=9)
    a0.legend(fontsize=6)
    a1 = ax[1]
    r = np.array(res["T9b"]["template_vs_mc"])
    e = np.array(res["T9b"]["template_vs_mc_se"])
    a1.errorbar(np.arange(r.size), r, yerr=e, fmt="o", ms=3, color=fs.PAL["green"], capsize=0)
    a1.axhline(1.0, **fs.GUIDE)
    a1.set_ylim(0.5, 1.5)
    a1.set_xlabel("configuration index")
    a1.set_ylabel("MC mean / Heron template")
    a1.set_title(f"(b) T9b mixed, response {res['T9b']['planted_response']['mean']:.4f}"
                 f" +- {res['T9b']['planted_response']['se']:.4f}", fontsize=8)
    a2 = ax[2]
    cs = res["T10b"]["cs"]
    y = [res["T10b"][str(c)]["response_over_c"] for c in cs]
    e = [res["T10b"][str(c)]["se"] for c in cs]
    a2.errorbar(cs, y, yerr=e, fmt="o", color=fs.PAL["red"], capsize=2, label="odd part / c")
    f = res["T10b"]["fit"]
    xx = np.linspace(0, 2.1, 50)
    a2.plot(xx, f["a0"] + f["kappa"] * xx ** 2, **fs.GUIDE, label=rf"$1+\kappa c^2$, $\kappa$={f['kappa']:.3f}")
    a2.set_xlabel(r"$c/c_1$")
    a2.set_ylabel(r"response / ($c R_1$)")
    a2.set_title("(c) T10b tensor linearity", fontsize=9)
    a2.legend(fontsize=6)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_f7_followup"))
    log("done")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--spec-dir")
    ap.add_argument("--seeds", type=int, default=16)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--followup", action="store_true", help="T2b, T9b, T10b of journal entry 2")
    ap.add_argument("--first-run", help="output directory of the first test run (spectrum_table.npy, tests.json)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.followup:
        followup(a)
        return
    res = {}
    log("T1")
    res["T1"] = t1_bruteforce()
    log("T1", res["T1"]["worst_rel"])
    log("T8")
    res["T8"] = t8_projector()
    log("T8", res["T8"])
    log("T9")
    res["T9"] = t9_mixed(a.seeds)
    log("T9", res["T9"]["c_c1"]["mean"] / res["T9"]["c1"])
    log("T10")
    res["T10"] = t10_hhh(a.seeds)
    log("T10", res["T10"]["c_c1"]["mean"] / res["T10"]["c1"])
    tab, nmaps = spectrum_table(a.spec_dir, 128)
    np.save(os.path.join(a.out, "spectrum_table.npy"), tab)
    meta, rec, sbT = run_scalar(tab, a.seeds, a.quick)
    meta["spectrum_maps"] = nmaps
    res["scalar_meta"] = meta
    res["scalar"] = summarise(meta, rec, sbT)
    json.dump(res, open(os.path.join(a.out, "tests.json"), "w"), indent=1, default=float)
    figure(a.out, res)
    log("done")


if __name__ == "__main__":
    main()
