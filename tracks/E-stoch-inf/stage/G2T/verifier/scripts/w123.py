"""W1 (T1), W2 (T3, T4), W3 (T10) recomputed from the dumps of the checker's runs with the verifier's own readers.

Runs read (Track E's check, executable of core/noise-tensor, source = release core-v0.11 tree):
  A = E-20261201-144230-0d0a8e9 member T1 (64^3, tensor only, one cycle, dump_tensor)
  B = E-20261201-150553-0707bfd members P1, PM, PH, PMH, L3, L3m (32^3, tensor only, s = 1, -1, 1/2, -1/2, 1e-3, -1e-3)
  E = E-20261201-154454-2897314 member P0 (32^3, s = 0)
Usage: python3 w123.py OUTDIR      (writes w123.json and fig_w1.png, fig_w2.png, fig_w3.png)
"""
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib  # noqa: E402
import figstyle  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
RA = SCR + "/E-20261201-144230-0d0a8e9/T1"
RB = SCR + "/E-20261201-150553-0707bfd"
RE = SCR + "/E-20261201-154454-2897314"
MODEFILE = "/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/tensor/spec/modes/modes_tensor_sr_n64.txt"
SEED = 20261115
SHARP, SIGMA, NMAX2 = 5.0, 1.0, 64


def window(k, H, a, eps1, eps2):
    """W, W', W'' in background proper time (SPEC 5 written out by me: x = s ln(sigma a H/k))"""
    x = SHARP * np.log(SIGMA * a * H / k)
    W = 0.5 * (1 + np.tanh(x))
    sech2 = 1 / np.cosh(x) ** 2
    xd = SHARP * H * (1 - eps1)                      # dx/dtau, d ln(aH)/dtau = H (1 - eps1)
    # d/dtau [H (1 - eps1)] = -eps1 H^2 (1 - eps1) - H eps1' with eps1' = H eps1 eps2 (eps2 = dln eps1/dN)
    xdd = SHARP * (-eps1 * H ** 2 * (1 - eps1) - H ** 2 * eps1 * eps2)
    W1 = 0.5 * sech2 * xd
    W2 = 0.5 * sech2 * (xdd - 2 * np.tanh(x) * xd ** 2)
    return W, W1, W2


def draws(modes):
    return {n: (vlib.beta(SEED, n, 1), vlib.beta(SEED, n, 2)) for n in modes}


def tensor_field(coef, modes, N, L):
    """h_ij field from c^s_n: {n: (c+, cx)}"""
    T = [[None] * 3 for _ in range(3)]
    for a in range(3):
        for b in range(a, 3):
            T[a][b] = vlib.synth({n: vlib.polarisations(n, N)[0][a, b] * coef[n][0]
                                  + vlib.polarisations(n, N)[1][a, b] * coef[n][1] for n in modes}, N, L)
            T[b][a] = T[a][b]
    return T


def w1(res):
    d0 = vlib.read_dump(RA + "/sr.sf.00000.dump")
    N, L = d0["n"][0], d0["L"]
    hdr, rows = vlib.read_tmodes(RA + "/sr.sf.00000.tmodes")
    mf = vlib.read_modefile(MODEFILE)
    modes = vlib.hemisphere(NMAX2)
    B = draws(modes)
    H, a, e1, e2 = hdr["H"], hdr["a"], hdr["eps1"], hdr["eps2"]
    # window: mine against the record's columns W (7), W' (8)
    k = np.sqrt(rows[:, 0])
    W, W1, W2 = window(k, H, a, e1, e2)
    res["W1_window_rel"] = float(np.max(np.abs(W / rows[:, 7] - 1)))
    res["W1_dwindow_rel"] = float(np.max(np.abs(W1 / rows[:, 8] - 1)))
    wtab = {int(round(r[0])): (w, w1_, w2_) for r, w, w1_, w2_ in zip(rows, W, W1, W2)}
    srec = {int(round(r[0])): (r[5] + 1j * r[6]) for r in rows}
    hrec = {int(round(r[0])): (r[1] + 1j * r[2], r[3] + 1j * r[4]) for r in rows}
    res["W1_record_h_vs_modefile"] = float(max(abs(hrec[n2][0] - mf[n2][0]) / abs(mf[n2][0]) for n2 in hrec))
    # my S_h against the record
    sh_rel = []
    for n2, (w, w1_, w2_) in wtab.items():
        h, hp = mf[n2]
        S = h * w2_ + (2 * hp + 3 * H * h) * w1_
        sh_rel.append((n2, abs(S * L ** -1.5 - srec[n2]) / abs(srec[n2]), abs(srec[n2])))
    smax = max(s[2] for s in sh_rel)
    res["W1_Sh_rel_max_significant"] = float(max(s[1] for s in sh_rel if s[2] > 1e-8 * smax))
    res["W1_Sh_rel_max_all"] = float(max(s[1] for s in sh_rel))
    # second reading (after the first failed): the header's eps2 is -dln eps1/dN (sign checked against my own
    # background in v1lin.py); then eps1' = -H eps1 eps2_header
    _, W1b, W2b = window(k, H, a, e1, -e2)
    rel_b = []
    for r_, w1_, w2_ in zip(rows, W1b, W2b):
        n2 = int(round(r_[0]))
        h, hp = mf[n2]
        S = h * w2_ + (2 * hp + 3 * H * h) * w1_
        rel_b.append(abs(S * L ** -1.5 - srec[n2]) / abs(srec[n2]))
    res["W1_Sh_rel_max_eps2_flipped"] = float(max(rel_b))
    # slice synthesis
    n2of = lambda n: n[0] ** 2 + n[1] ** 2 + n[2] ** 2  # noqa: E731
    cH = {n: tuple(wtab[n2of(n)][0] * mf[n2of(n)][0] * B[n][s] for s in (0, 1)) for n in modes}
    cB = {n: tuple((wtab[n2of(n)][1] * mf[n2of(n)][0] + wtab[n2of(n)][0] * mf[n2of(n)][1]) * B[n][s]
                   for s in (0, 1)) for n in modes}
    Hf = tensor_field(cH, modes, N, L)
    Bf = tensor_field(cB, modes, N, L)
    G = np.empty((N, N, N, 3, 3))
    A = np.empty((N, N, N, 3, 3))
    for i in range(3):
        for j in range(3):
            G[..., i, j] = (i == j) + Hf[i][j]
            A[..., i, j] = -0.5 * Bf[i][j]
    det = np.linalg.det(G)
    G = G * det[..., None, None] ** (-1.0 / 3.0)
    Ginv = np.linalg.inv(G)
    trA = np.einsum("...ij,...ij->...", Ginv, A)
    A = A - G * trA[..., None, None] / 3.0
    out = {}
    hscale = np.sqrt(np.mean([np.mean(Hf[i][j] ** 2) for i in range(3) for j in range(3)]))
    for (i, j), gn, an in zip(vlib.COMP, vlib.GNAMES, vlib.ANAMES):
        dg = np.max(np.abs(d0["f"][gn] - G[..., i, j]))
        da = np.max(np.abs(d0["f"][an] - A[..., i, j]))
        out[gn] = dict(max_abs=float(dg), rel_rms_h=float(dg / hscale))
        out[an] = dict(max_abs=float(da), rel_rms=float(da / vlib.rms(A[..., i, j])))
    res["W1_slice"] = out
    # kick field T^h at dumps 0 and 1: synthesis from the record's S_h, and (dump 0) from my S_h
    kick = {}
    for idx in (0, 1):
        d = d0 if idx == 0 else vlib.read_dump(RA + "/sr.sf.00001.dump")
        hd, rw = vlib.read_tmodes(RA + "/sr.sf.%05d.tmodes" % idx)
        sr = {int(round(r[0])): (r[5] + 1j * r[6]) * L ** 1.5 for r in rw}
        cS = {n: (sr[n2of(n)] * B[n][0], sr[n2of(n)] * B[n][1]) for n in modes}
        Tf = tensor_field(cS, modes, N, L)
        errs = {}
        for (i, j), tn in zip(vlib.COMP[:5], vlib.TNAMES):
            errs[tn] = float(np.max(np.abs(d["f"][tn] - Tf[i][j])) / vlib.rms(Tf[i][j]))
        errs["zz_from_trace"] = float(np.max(np.abs(-d["f"]["Thxx"] - d["f"]["Thyy"] - Tf[2][2])) / vlib.rms(Tf[2][2]))
        kick["dump%d" % idx] = dict(time=d["time"], max_rel=max(errs.values()), per_comp=errs)
    res["W1_kick"] = kick
    return dict(d0=d0, G=G, A=A)


def load_series(path):
    files = sorted(glob.glob(path + "/sr.sf.*.dump"))
    return files


def w23(res):
    mem = {"P1": 1.0, "PM": -1.0, "PH": 0.5, "PMH": -0.5, "L3": 1e-3, "L3m": -1e-3}
    files = {m: load_series(RB + "/" + m) for m in mem}
    files["P0"] = load_series(RE + "/P0")
    nd = min(len(v) for v in files.values())
    res["W2_ndumps"] = nd
    rows = []
    var_rows = []
    modes = vlib.hemisphere(NMAX2)
    B = draws(modes)
    n2of = lambda n: n[0] ** 2 + n[1] ** 2 + n[2] ** 2  # noqa: E731
    for idx in range(nd):
        d = {m: vlib.read_dump(files[m][idx]) for m in files}
        t = d["P1"]["time"]
        N, L = d["P1"]["n"][0], d["P1"]["L"]
        dx = L / N
        times = {m: d[m]["time"] for m in d}
        assert max(abs(v - t) for v in times.values()) < 1e-12, times
        Mv = {m: np.stack([d[m]["f"]["Mx"], d[m]["f"]["My"], d[m]["f"]["Mz"]]) for m in d}
        Hv = {m: d[m]["f"]["H"] for m in d}

        def rmsv(x):
            return float(np.sqrt(np.mean(np.sum(x ** 2, axis=0)))) if x.ndim == 4 else vlib.rms(x)

        r = dict(t=t)
        for name, (p, q) in dict(s1=("P1", "PM"), sh=("PH", "PMH"), s3=("L3", "L3m")).items():
            r["OM_" + name] = rmsv((Mv[p] - Mv[q]) / 2)
            r["EM_" + name] = rmsv((Mv[p] + Mv[q]) / 2 - Mv["P0"])
            r["EMraw_" + name] = rmsv((Mv[p] + Mv[q]) / 2)
            r["OH_" + name] = rmsv((Hv[p] - Hv[q]) / 2)
            r["EH_" + name] = rmsv((Hv[p] + Hv[q]) / 2 - Hv["P0"])
            r["EHraw_" + name] = rmsv((Hv[p] + Hv[q]) / 2)
            # R_lin of the odd part of gt
            og = [(d[p]["f"][g] - d[q]["f"][g]) / 2 for g in ("gxx", "gyy", "gzz")]
            chib = float(np.mean(d[p]["f"]["chi"]))
            Rl = chib * vlib.r_lin_symbol([np.fft.fftn(x) for x in og], N, dx)
            OH = (Hv[p] - Hv[q]) / 2
            r["OHres_" + name] = vlib.rms(OH - Rl)
            r["OH_over_Rlin_fit_" + name] = float(np.sum(OH * Rl) / max(np.sum(Rl * Rl), 1e-300))
            # odd At: uncancelled gradient scale and centred divergence
            oA = [[None] * 3 for _ in range(3)]
            for (i, j), an in zip(vlib.COMP, vlib.ANAMES):
                oA[i][j] = oA[j][i] = (d[p]["f"][an] - d[q]["f"][an]) / 2
            scale = np.sqrt(np.mean(sum(vlib.dx1(oA[i][j], j, dx) ** 2 for i in range(3) for j in range(3))))
            div = np.stack([sum(vlib.dx1(oA[i][j], j, dx) for j in range(3)) for i in range(3)])
            r["qhA_" + name] = float(scale)
            r["divA_" + name] = rmsv(div)
        # T4 on P1
        f = d["P1"]["f"]
        G = np.empty((N, N, N, 3, 3))
        A = np.empty((N, N, N, 3, 3))
        for (i, j), gn, an in zip(vlib.COMP, vlib.GNAMES, vlib.ANAMES):
            G[..., i, j] = G[..., j, i] = f[gn]
            A[..., i, j] = A[..., j, i] = f[an]
        r["T4_det"] = float(np.max(np.abs(np.linalg.det(G) - 1)))
        r["T4_trace"] = float(np.max(np.abs(np.einsum("...ij,...ij->...", np.linalg.inv(G), A))) / np.max(np.abs(A)))
        og = [[None] * 3 for _ in range(3)]
        for (i, j), gn in zip(vlib.COMP, vlib.GNAMES):
            og[i][j] = og[j][i] = (d["P1"]["f"][gn] - d["PM"]["f"][gn]) / 2
        tt = vlib.tt_coeffs(og, L, modes, N)
        X = sum(x[2] for x in tt)
        C = [[vlib.coeffs(og[i][j], L) for j in range(3)] for i in range(3)]
        tot = sum(np.sum(np.abs(C[i][j]) ** 2) for i in range(3) for j in range(3)) / 2  # both hemispheres
        r["T4_TTfrac_modeset"] = float(sum(x[3] for x in tt) / X)
        r["T4_power_outside_modeset"] = float(1 - X / tot)
        rows.append(r)
        # W3 / T10 on P1: box variance of the trace-free gt - delta against the realisation's own sum
        tr = (f["gxx"] + f["gyy"] + f["gzz"]) / 3.0
        var = 0.0
        for (i, j), gn in zip(vlib.COMP, vlib.GNAMES):
            x = f[gn] - ((tr) if i == j else 0.0)
            var += (1 if i == j else 2) * np.mean(x ** 2)
        tmf = files["P1"][idx].replace(".dump", ".tmodes")
        hd, rw = vlib.read_tmodes(tmf)
        wh = {int(round(q[0])): q[7] * (q[1] + 1j * q[2]) for q in rw}
        own = 4 * L ** -3 * sum(abs(wh[n2of(n)]) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2) for n in modes)
        exp_ = 8 * L ** -3 * sum(abs(wh[n2of(n)]) ** 2 for n in modes)
        sd = 4 * L ** -3 * np.sqrt(2 * sum(abs(wh[n2of(n)]) ** 4 for n in modes))
        var_rows.append(dict(t=t, mesh=float(var), own=float(own), rel=float(var / own - 1), expectation=float(exp_),
                             sd=float(sd), z=float((own - exp_) / sd), lockstep_t=hd.get("lockstep_time", np.nan)))
    res["W2_rows"] = rows
    res["W3_rows"] = var_rows
    # criteria as written and as amended (TESTS.md T3, T4, A2-A4), evaluated here
    after0 = [r for r in rows if r["t"] > 0]
    res["T3i_as_written_max_rel"] = max(r["OM_s1"] / r["qhA_s1"] for r in rows)
    res["A2_max_ratio_OM_s1_over_s3"] = max(r["OM_s1"] / r["OM_s3"] for r in rows)
    res["A2_div_max_ratio_after0"] = max(r["divA_s1"] / r["divA_s3"] for r in after0)
    res["T3iii_as_written_fail_times"] = [r["t"] for r in rows if r["OHres_s1"] > 1e-3 * r["OH_s1"]]
    res["A3_fail_times"] = [r["t"] for r in rows if r["OHres_s1"] > 1e-3 * r["OH_s1"] + 2 * r["OHres_s3"]]
    for q in ("EM", "EH"):
        app = [r for r in after0 if r[q + "_sh"] > 10 * r[q + "_s3"]]
        rat = [r[q + "_sh"] / r[q + "_s1"] for r in app]
        res["A4_" + q] = dict(n_applicable=len(app), min=min(rat), max=max(rat),
                              fails=[(r["t"], r[q + "_sh"] / r[q + "_s1"], r[q + "_sh"] / r[q + "_s3"]) for r in app
                                     if not 0.24 <= r[q + "_sh"] / r[q + "_s1"] <= 0.26])
        raw = [r[q + "raw_sh"] / r[q + "raw_s1"] for r in after0]
        res["T3_" + q + "_without_s0_range"] = (min(raw), max(raw))
    res["T4_det_max"] = max(r["T4_det"] for r in rows)
    res["T4_trace_max"] = max(r["T4_trace"] for r in rows)
    res["T4_TT_min"] = min(r["T4_TTfrac_modeset"] for r in rows)
    res["T4_div_t0_rel"] = rows[0]["divA_s1"] / rows[0]["qhA_s1"]
    res["T4_div_t0_s3_rel"] = rows[0]["divA_s3"] / rows[0]["qhA_s3"]
    res["T4_div_max_rel_after0"] = max(r["divA_s1"] / r["qhA_s1"] for r in after0)
    late = [v for v in var_rows if v["t"] >= 0.25]
    res["T10_max_rel_continuum_sum"] = max(abs(v["rel"]) for v in late)
    res["T10_z_end"] = var_rows[-1]["z"]
    return rows, var_rows


def figures(out, res, rows, var_rows):
    figstyle.use_style()
    import matplotlib.pyplot as plt
    # W2
    t = np.array([r["t"] for r in rows])
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))
    for name, lab in (("s1", "s = 1"), ("sh", "s = 1/2"), ("s3", "s = 1e-3")):
        ax[0].semilogy(t, [r["OM_" + name] for r in rows], label="odd M, " + lab)
    ax[0].semilogy(t, [r["qhA_s1"] * 1e-12 for r in rows], "k--", lw=0.8, label=r"$10^{-12}$ rms(qh At), s = 1")
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("absolute rms")
    ax[0].legend(frameon=False, fontsize=6)
    ax[0].set_title("T3(i): odd part of M_i", fontsize=9)
    ax[1].semilogy(t, [r["OH_s1"] for r in rows], label="rms odd H, s = 1")
    ax[1].semilogy(t, [r["OHres_s1"] for r in rows], label=r"rms(odd H $-$ R$_{lin}$), s = 1")
    ax[1].semilogy(t, [r["OHres_s3"] for r in rows], label=r"same, s = 1e-3")
    ax[1].set_xlabel("t")
    ax[1].legend(frameon=False, fontsize=6)
    ax[1].set_title("T3(iii): odd H against the stencil residual", fontsize=9)
    for q, lab in (("EM", "M"), ("EH", "H")):
        rr = np.array([r[q + "_sh"] / r[q + "_s1"] for r in rows])
        ok = np.array([r[q + "_sh"] > 10 * r[q + "_s3"] for r in rows])
        ax[2].plot(t[ok], rr[ok], "o", ms=3, label=lab + " (s=0 subtracted, > 10 floors)")
        ax[2].plot(t[~ok], rr[~ok], "x", ms=3, label=lab + " (at or below 10 floors)")
    ax[2].axhspan(0.24, 0.26, color="0.85")
    ax[2].set_ylim(0, 1.2)
    ax[2].set_xlabel("t")
    ax[2].set_ylabel("E(1/2)/E(1)")
    ax[2].legend(frameon=False, fontsize=6)
    ax[2].set_title("T3(ii),(iv): even parts", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_w2.png"), dpi=150)
    # W3
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
    tv = [r["t"] for r in var_rows]
    ax[0].semilogy(tv, [abs(r["rel"]) + 1e-18 for r in var_rows], "o-", ms=3)
    ax[0].axhline(1e-4, color="k", ls="--", lw=0.8)
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("|mesh / own sum - 1|")
    ax[0].set_title("T10: box variance of gt (trace-free)", fontsize=9)
    ax[1].plot(tv, [r["z"] for r in var_rows], "o-", ms=3)
    ax[1].axhspan(-3, 3, color="0.9")
    ax[1].set_xlabel("t")
    ax[1].set_ylabel("z of the realisation")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_w3.png"), dpi=150)


def fig_w1(out, res, s):
    figstyle.use_style()
    import matplotlib.pyplot as plt
    d0, G, A = s["d0"], s["G"], s["A"]
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
    ax[0].plot(A[..., 0, 1].ravel()[::50], d0["f"]["Axy"].ravel()[::50], ".", ms=2)
    ax[0].set_xlabel("my synthesis At_xy (t = 0)")
    ax[0].set_ylabel("dump At_xy")
    ax[0].set_title("T1(a), member T1 of E-20261201-144230", fontsize=8)
    comps = vlib.ANAMES + vlib.GNAMES
    vals = [res["W1_slice"][c]["rel_rms"] if c in vlib.ANAMES else res["W1_slice"][c]["rel_rms_h"] for c in comps]
    vals += [res["W1_kick"]["dump0"]["max_rel"], res["W1_kick"]["dump1"]["max_rel"]]
    ax[1].semilogy(range(len(vals)), np.array(vals) + 1e-20, "o")
    ax[1].set_xticks(range(len(vals)))
    ax[1].set_xticklabels(comps + ["Th0", "Th1"], rotation=90, fontsize=6)
    ax[1].axhline(1e-12, color="k", ls="--", lw=0.8)
    ax[1].set_ylabel("max |diff| / rms")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_w1.png"), dpi=150)


def main(out):
    res = {}
    s = w1(res)
    fig_w1(out, res, s)
    del s
    rows, var_rows = w23(res)
    figures(out, res, rows, var_rows)
    with open(os.path.join(out, "w123.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if not k.endswith("rows")}, indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1])
