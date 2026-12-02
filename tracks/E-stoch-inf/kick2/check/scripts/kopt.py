#!/usr/bin/env python3
"""kick2/check parts 4 and 5: the option noise_kick_consistent on the published athena_cpu.

    kopt.py --runs DIR32 [--runs64 DIR64] --pred DIR_KPRED --out DIR

DIR32: run of inputs/runs32.list (members TRp TKp TRm TOp TOm TOmb TOl TRl TOpR SRp SRm SOp SOm);
DIR64: run of inputs/runs64.list (T64Rp T64Op S64Rp S64Rm S64Op S64Om), optional;
DIR_KPRED: run of kpred.py (Mpred_nosrc_cNNNNN.npy: the slice's residual propagated without kicks).
Claims B0-B8, S2, C64 of JOURNAL entry 3. Writes kopt.json and figures fig_opt_tensor.png, fig_opt_scalar.png.
"""
import argparse
import glob
import hashlib
import json
import os
import sys

import numpy as np

import k2lib as K

HERE = os.path.dirname(os.path.abspath(__file__))
L = 2.0 * np.pi
NM = ["xx", "xy", "xz", "yy", "yz", "zz"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def files(d):
    out = {}
    for p in sorted(glob.glob(os.path.join(d, "**", "*"), recursive=True)):
        if os.path.isfile(p):
            r = os.path.relpath(p, d)
            if r.endswith(".log"):
                continue
            out[r] = p
    return out


def bytes_cmp(a, b, only=None):
    fa, fb = files(a), files(b)
    common = sorted(set(fa) & set(fb))
    if only:
        common = [c for c in common if only(c)]
    same = [c for c in common if sha(fa[c]) == sha(fb[c])]
    return dict(common=len(common), identical=len(same), differ=[c for c in common if c not in same],
                only_a=sorted(set(fa) - set(fb)), only_b=sorted(set(fb) - set(fa)))


def dumps(d):
    return {K.read_dump(p, want=[])[1]: p for p in sorted(glob.glob(os.path.join(d, "*.sf.*.dump")))}


def load(d, c, want):
    return K.read_dump(dumps(d)[c], want=want)


def nomean(x):
    return x - x.mean(axis=tuple(range(1, x.ndim)) if x.ndim == 4 else None, keepdims=True)


def tt_part(T6):
    """TT part (stencil projector) of a symmetric tensor field given as 3x3 array of real fields"""
    N = T6.shape[-1]
    f = np.fft.fftfreq(N, 1.0 / N)
    q1 = K.sym1(f, N)
    q = np.array(np.meshgrid(q1, q1, q1, indexing="ij"))
    q2 = (q ** 2).sum(0)
    qh = q / np.sqrt(np.where(q2 > 0, q2, 1.0))
    X = np.array([[np.fft.fftn(T6[a, b]) for b in range(3)] for a in range(3)])
    P = np.eye(3)[:, :, None, None, None] - qh[:, None] * qh[None, :]
    PXP = np.einsum("ac...,cd...,db...->ab...", P, X, P)
    tr = np.einsum("ab...,ab...->...", P, X)
    XTT = PXP - 0.5 * P * tr[None, None]
    XTT[:, :, q2 == 0] = 0.0
    return np.array([[np.fft.ifftn(XTT[a, b]).real for b in range(3)] for a in range(3)])


def gt_minus_delta(f):
    G = np.empty((3, 3) + f["gxx"].shape)
    for (a, b), n in zip(K.COMP, NM):
        G[a, b] = G[b, a] = f["g" + n] - (1.0 if a == b else 0.0)
    return G


def shell_power(phi):
    N = phi.shape[0]
    F = np.abs(np.fft.fftn(phi)) ** 2
    f = np.fft.fftfreq(N, 1.0 / N)
    n2 = (f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2).astype(int)
    P = np.bincount(n2.ravel(), F.ravel())
    cnt = np.bincount(n2.ravel())
    m = (cnt > 0) & (np.arange(len(cnt)) > 0) & (np.arange(len(cnt)) <= 64)
    return P[m] / cnt[m]


WANT = ["phi", "Pi", "chi", "K", "H", "Mx", "My", "Mz"] + ["g" + n for n in NM] + ["A" + n for n in NM]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--runs64")
    ap.add_argument("--pred", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    R = lambda m: os.path.join(a.runs, m)  # noqa: E731
    res = {}
    # B0 bytes, option absent
    res["B0_TRp_vs_TKp"] = bytes_cmp(R("TRp"), R("TKp"))
    # B7 restart: files of TOpR against TOp (dumps after the restart, .modes, .tmodes)
    res["B7_TOpR_vs_TOp"] = bytes_cmp(R("TOpR"), R("TOp"), only=lambda c: c.endswith((".dump", "modes")))
    # B6 MeshBlocks, B1/B2/B3/B4/B5/B8 per dump time
    cyc = sorted(dumps(R("TRp")))
    rows = []
    for c in cyc:
        t, _, fR = load(R("TRp"), c, WANT)
        _, _, fRm = load(R("TRm"), c, WANT)
        _, _, fO = load(R("TOp"), c, WANT)
        _, _, fOm = load(R("TOm"), c, WANT)
        _, _, fB = load(R("TOmb"), c, WANT)
        _, _, fL = load(R("TOl"), c, WANT)
        _, _, fRL = load(R("TRl"), c, WANT)
        M = lambda f: np.array([f["Mx"], f["My"], f["Mz"]])  # noqa: E731
        pn = os.path.join(a.pred, "Mpred_nosrc_c%05d.npy" % c)
        Mref = np.load(pn) if os.path.exists(pn) else None
        r = dict(cycle=c, time=t)
        if Mref is not None:
            kR = nomean(M(fR) - Mref)
            r["B1_kick_part_ratio"] = K.rms(nomean(M(fO) - Mref)) / max(K.rms(kR), 1e-300)
            r["B8_kick_part_ratio_lattice"] = K.rms(nomean(M(fL) - Mref)) / max(K.rms(nomean(M(fRL) - Mref)), 1e-300)
            r["kick_part_rms_without"] = K.rms(kR)
            r["kick_part_rms_with"] = K.rms(nomean(M(fO) - Mref))
            r["slice_part_rms"] = K.rms(nomean(Mref))
        r["M_rms_without"], r["M_rms_with"] = K.rms(M(fR)), K.rms(M(fO))
        r["M_nomean_rms_without"], r["M_nomean_rms_with"] = K.rms(nomean(M(fR))), K.rms(nomean(M(fO)))
        mR, mO = M(fR).mean(axis=(1, 2, 3)), M(fO).mean(axis=(1, 2, 3))
        r["B2_mean_without"], r["B2_mean_with"] = mR.tolist(), mO.tolist()
        r["B2_mean_reldiff"] = float(np.max(np.abs(mO - mR)) / max(np.max(np.abs(mR)), 1e-300))
        dG = gt_minus_delta(fO) - gt_minus_delta(fR)
        evTT = tt_part(0.5 * (gt_minus_delta(fR) + gt_minus_delta(fRm)))
        oddTT = tt_part(0.5 * (gt_minus_delta(fR) - gt_minus_delta(fRm)))
        r["B3_TT_diff_rms"] = K.rms(tt_part(dG))
        r["B3_full_diff_rms"] = K.rms(dG)
        r["B3_even_TT_rms"] = K.rms(evTT)
        r["B3_odd_TT_rms"] = K.rms(oddTT)
        r["B3_TT_diff_over_evenTT"] = r["B3_TT_diff_rms"] / max(r["B3_even_TT_rms"], 1e-300)
        evTTO = tt_part(0.5 * (gt_minus_delta(fO) + gt_minus_delta(fOm)))
        r["B3_evenTT_pair_reldiff"] = K.rms(evTTO - evTT) / max(K.rms(evTT), 1e-300)
        oddTTO = tt_part(0.5 * (gt_minus_delta(fO) - gt_minus_delta(fOm)))
        r["B3_oddTT_pair_reldiff"] = K.rms(oddTTO - oddTT) / max(K.rms(oddTT), 1e-300)
        r["B4_Keven_rms_without"] = K.rms(nomean(fR["K"]))
        r["B4_Keven_rms_with"] = K.rms(nomean(fO["K"]))
        r["B4_ratio"] = r["B4_Keven_rms_with"] / max(r["B4_Keven_rms_without"], 1e-300)
        r["chi_rel_without"] = K.rms(fR["chi"] / fR["chi"].mean() - 1)
        r["chi_rel_with"] = K.rms(fO["chi"] / fO["chi"].mean() - 1)
        r["B5_M_odd_over_even_with"] = K.rms(0.5 * (M(fO) - M(fOm))) / max(K.rms(0.5 * (M(fO) + M(fOm))), 1e-300)
        r["B5_M_odd_over_even_without"] = K.rms(0.5 * (M(fR) - M(fRm))) / max(K.rms(0.5 * (M(fR) + M(fRm))), 1e-300)
        r["B6_M_reldiff"] = K.rms(M(fB) - M(fO)) / max(K.rms(M(fO)), 1e-300)
        r["B6_K_reldiff"] = K.rms(fB["K"] - fO["K"]) / max(K.rms(nomean(fO["K"])), 1e-300)
        r["B6_gt_reldiff"] = K.rms(gt_minus_delta(fB) - gt_minus_delta(fO)) / K.rms(gt_minus_delta(fO))
        r["B6_identical"] = bool(all(np.array_equal(fB[k], fO[k]) for k in WANT))
        rows.append(r)
        print("t=%.3f B1 %.4g B8 %.4g B2 %.2g B3 TTdiff/evenTT %.3g full/TT %.3g B4 %.3g B5 %.3g/%.3g B6 %.2g %s" % (
            t, r.get("B1_kick_part_ratio", np.nan), r.get("B8_kick_part_ratio_lattice", np.nan), r["B2_mean_reldiff"],
            r["B3_TT_diff_over_evenTT"], r["B3_full_diff_rms"] / max(r["B3_TT_diff_rms"], 1e-300), r["B4_ratio"],
            r["B5_M_odd_over_even_with"], r["B5_M_odd_over_even_without"], r["B6_M_reldiff"], r["B6_identical"]),
            flush=True)
    res["tensor_rows"] = rows

    # S2 scalar pairs with/without the option, at the common cycles
    def scalar_pair_rows(Rp, Rm, Op, Om, label):
        cR = set(dumps(Rp)) & set(dumps(Rm))
        cO = set(dumps(Op)) & set(dumps(Om))
        out = []
        for c in sorted(cR & cO):
            t, _, rp = load(Rp, c, WANT)
            _, _, rm = load(Rm, c, WANT)
            _, _, op = load(Op, c, WANT)
            _, _, om = load(Om, c, WANT)
            ev = lambda p, m, k: 0.5 * (p[k] + m[k])  # noqa: E731
            od = lambda p, m, k: 0.5 * (p[k] - m[k])  # noqa: E731
            M = lambda p, m: 0.5 * (np.array([p["Mx"], p["My"], p["Mz"]]) + np.array([m["Mx"], m["My"], m["Mz"]]))  # noqa: E731
            r = dict(cycle=c, time=t)
            for k in ["phi", "K", "chi", "Pi"]:
                eR, eO = nomean(ev(rp, rm, k)), nomean(ev(op, om, k))
                oR, oO = od(rp, rm, k), od(op, om, k)
                r["even_%s_rms_without" % k] = K.rms(eR)
                r["even_%s_change" % k] = K.rms(eO - eR) / max(K.rms(eR), 1e-300)
                r["odd_%s_change" % k] = K.rms(oO - oR) / max(K.rms(oR), 1e-300)
            pR, pO = shell_power(od(rp, rm, "phi")), shell_power(od(op, om, "phi"))
            r["odd_phi_shell_power_maxrel"] = float(np.max(np.abs(pO / pR - 1)))
            big = pR > 1e-3 * pR.max()      # shells whose window is open (power above 1e-3 of the largest)
            r["odd_phi_shell_power_maxrel_open"] = float(np.max(np.abs(pO[big] / pR[big] - 1)))
            r["odd_phi_power_total_rel"] = float(abs(pO.sum() / pR.sum() - 1))
            # zeta ~ -(1/2) (ln chi - <ln chi>) on the slice (geodesic slicing, a scale only, not the delta N reading):
            # rms of the second-order part over the square of the rms of the first-order part, with and without
            for tag, (p_, m_) in [("without", (rp, rm)), ("with", (op, om))]:
                lp, lm = np.log(p_["chi"]), np.log(m_["chi"])
                z2 = 0.5 * K.rms(nomean(0.5 * (lp + lm)))
                z1 = 0.5 * K.rms(0.5 * (lp - lm))
                r["zeta2_over_zeta1sq_%s" % tag] = z2 / z1 ** 2
            r["even_M_nomean_rms_without"] = K.rms(nomean(M(rp, rm)))
            r["even_M_nomean_rms_with"] = K.rms(nomean(M(op, om)))
            r["even_M_mean_without"] = M(rp, rm).mean(axis=(1, 2, 3)).tolist()
            r["even_M_mean_with"] = M(op, om).mean(axis=(1, 2, 3)).tolist()
            out.append(r)
            print("%s t=%.3f even phi change %.3g K %.3g chi %.3g | odd phi %.2g shellP %.2g open %.2g | even M nomean %.3g -> %.3g | z2/z1^2 %.3g -> %.3g" % (
                label, t, r["even_phi_change"], r["even_K_change"], r["even_chi_change"], r["odd_phi_change"],
                r["odd_phi_shell_power_maxrel"], r["odd_phi_shell_power_maxrel_open"], r["even_M_nomean_rms_without"],
                r["even_M_nomean_rms_with"], r["zeta2_over_zeta1sq_without"], r["zeta2_over_zeta1sq_with"]),
                flush=True)
        return out

    res["scalar32_rows"] = scalar_pair_rows(R("SRp"), R("SRm"), R("SOp"), R("SOm"), "S32")
    if a.runs64:
        R6 = lambda m: os.path.join(a.runs64, m)  # noqa: E731
        rows64 = []
        for c in sorted(set(dumps(R6("T64Rp"))) & set(dumps(R6("T64Op")))):
            t, _, fR = load(R6("T64Rp"), c, WANT)
            _, _, fO = load(R6("T64Op"), c, WANT)
            r = dict(cycle=c, time=t, Keven_without=K.rms(nomean(fR["K"])), Keven_with=K.rms(nomean(fO["K"])))
            r["ratio"] = r["Keven_with"] / max(r["Keven_without"], 1e-300)
            rows64.append(r)
            print("T64 t=%.3f even K ratio %.3g" % (t, r["ratio"]), flush=True)
        res["tensor64_rows"] = rows64
        if all(os.path.isdir(R6(m)) for m in ["S64Rp", "S64Rm", "S64Op", "S64Om"]):
            res["scalar64_rows"] = scalar_pair_rows(R6("S64Rp"), R6("S64Rm"), R6("S64Op"), R6("S64Om"), "S64")
    json.dump(res, open(os.path.join(a.out, "kopt.json"), "w"), indent=1)
    figures(res, a.out)


def figures(res, out):
    sys.path.insert(0, HERE)
    import figstyle as fs  # noqa: F401
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        fs.use_style()
    except Exception:
        pass
    rows = [r for r in res["tensor_rows"] if r["time"] > 0]
    t = [r["time"] for r in rows]
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
    ax[0].semilogy(t, [r["kick_part_rms_without"] for r in rows], "o-", label="kick part, option absent")
    ax[0].semilogy(t, [r["kick_part_rms_with"] for r in rows], "s-", label="kick part, option on")
    ax[0].semilogy(t, [r["slice_part_rms"] for r in rows], "^--", label="slice part (reference)")
    ax[0].semilogy(t, [np.max(np.abs(r["B2_mean_without"])) for r in rows], "x:", label="box mean, absent")
    ax[0].semilogy(t, [np.max(np.abs(r["B2_mean_with"])) for r in rows], "+:", label="box mean, on")
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("rms of M (k != 0) / |<M>|")
    ax[0].legend(fontsize=6)
    ax[0].set_title("(a) momentum constraint, tensor only, 32^3", fontsize=8)
    ax[1].semilogy(t, [r["B1_kick_part_ratio"] for r in rows], "o-", label="shells (B1)")
    ax[1].semilogy(t, [r["B8_kick_part_ratio_lattice"] for r in rows], "s-", label="lattice (B8)")
    ax[1].axhline(0.02, color="gray", lw=0.8, ls="--")
    ax[1].set_xlabel("t")
    ax[1].set_ylabel("kick part with / without option")
    ax[1].legend(fontsize=7)
    ax[1].set_title("(b) what the option leaves", fontsize=8)
    ax[2].semilogy(t, [r["B4_Keven_rms_without"] for r in rows], "o-", label="K - <K>, absent")
    ax[2].semilogy(t, [r["B4_Keven_rms_with"] for r in rows], "s-", label="K - <K>, on")
    ax[2].semilogy(t, [r["B3_TT_diff_rms"] for r in rows], "^-", label="TT[gt(on) - gt(absent)]")
    ax[2].semilogy(t, [r["B3_even_TT_rms"] for r in rows], "v--", label="even TT part of gt")
    t64 = res.get("tensor64_rows", [])
    if t64:
        ax[2].semilogy([r["time"] for r in t64 if r["time"] > 0], [r["Keven_with"] for r in t64 if r["time"] > 0],
                       "D", mfc="none", label="K - <K>, on, 64^3")
        ax[2].semilogy([r["time"] for r in t64 if r["time"] > 0], [r["Keven_without"] for r in t64 if r["time"] > 0],
                       "d", mfc="none", label="K - <K>, absent, 64^3")
    ax[2].set_xlabel("t")
    ax[2].legend(fontsize=6)
    ax[2].set_title("(c) second-order K and TT field", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_opt_tensor.png"), dpi=150)
    plt.close(fig)
    sr = [r for r in res["scalar32_rows"] if r["time"] > 0]
    if sr:
        fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
        ts = [r["time"] for r in sr]
        for k, mk in [("phi", "o-"), ("K", "s-"), ("chi", "^-")]:
            ax[0].semilogy(ts, [r["even_%s_change" % k] for r in sr], mk, label="even %s, 32^3" % k)
        for r6 in res.get("scalar64_rows", []):
            if r6["time"] > 0:
                ax[0].semilogy([r6["time"]], [r6["even_phi_change"]], "D", mfc="none", color="C0")
                ax[0].semilogy([r6["time"]], [r6["even_K_change"]], "D", mfc="none", color="C1")
        ax[0].semilogy(ts, [max(r["odd_phi_change"], 1e-16) for r in sr], "x:", label="odd phi (first order)")
        ax[0].set_xlabel("t")
        ax[0].set_ylabel("relative rms change, option on vs absent")
        ax[0].legend(fontsize=6)
        ax[0].set_title("(a) scalar pair: second-order fields move, first order does not", fontsize=7)
        ax[1].semilogy(ts, [r["even_M_nomean_rms_without"] for r in sr], "o-", label="even M (k != 0), absent")
        ax[1].semilogy(ts, [r["even_M_nomean_rms_with"] for r in sr], "s-", label="even M (k != 0), on")
        ax[1].semilogy(ts, [np.max(np.abs(r["even_M_mean_without"])) for r in sr], "x:", label="|box mean|, absent")
        ax[1].semilogy(ts, [np.max(np.abs(r["even_M_mean_with"])) for r in sr], "+:", label="|box mean|, on")
        ax[1].set_xlabel("t")
        ax[1].legend(fontsize=6)
        ax[1].set_title("(b) scalar pair: momentum constraint", fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_opt_scalar.png"), dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    main()
