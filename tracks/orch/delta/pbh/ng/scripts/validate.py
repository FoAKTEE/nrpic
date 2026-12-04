#!/usr/bin/env python3
"""Validation of the estimators on synthetic lattice fields with the box's mode set (journal entry 3).

    validate.py OUT --case m1:1e-2 | m0like --fnl 0,0.4167,2.5 --members 256 --nproc 16 [--n 128] [--seed S]

Per member: one Gaussian field g with the case's spectrum on the case's mode set; for every f_NL of the list
zeta = g + (3/5) f (g^2 - <g^2>) from the SAME g; then P per |n|^2, the triangle sums, the moments of zeta and
of C_l at the radii of common.CL_RADII_KP. Writes OUT/validate_<case>.npz (per-member arrays) and
OUT/validate_<case>.json (bias and error against the input, the numbers of the predictions V1 to V6)."""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # one thread per process: the
    os.environ[_v] = "1"                                                    # parallelism is the pool's
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import estimators as E  # noqa: E402
import synthetic as S  # noqa: E402

G = {}


def setup(case, n):
    if case.startswith("m1:"):
        grid = C.grid_for("m1", n)
        pfine = C.m1_linear_pfine(case[3:])
        kp = 4.0
    else:
        grid = C.grid_for("m0", n)
        pfine = C.m0_like_pfine()
        kp = 8.0
    return grid, pfine, kp


def one(arg):
    seed, fnls, n = arg
    grid, pfine, kp = G["grid"], G["pfine"], G["kp"]
    ck = os.path.join(G["ckdir"], f"{seed}.npz") if G.get("ckdir") else None
    if ck and os.path.exists(ck):                       # resumable: a member already done by an earlier step
        d = np.load(ck)
        if list(d["fnl"]) == list(fnls):
            return [(d["pf"][i], d["bs"][i], d["mo"][i]) for i in range(len(fnls))]
    rng = np.random.default_rng(seed)
    g = S.gaussian_field(n, C.BOX, pfine, rng, n2=G["n2"])
    out = []
    for f in fnls:
        z = S.local_map(g, f)
        zk = grid.modes(z)
        mom = [E.moments(z)]
        for r in C.CL_RADII_KP:
            mom.append(E.moments(E.linear_filter_map(z, C.BOX, C.cl_kernel(r / kp))))
        out.append((grid.power_fine(zk), grid.bisum(zk), np.array(mom)))
    if ck:
        np.savez(ck + ".tmp.npz", fnl=np.array(fnls), pf=np.array([o[0] for o in out]),
                 bs=np.array([o[1] for o in out]), mo=np.array([o[2] for o in out]))
        os.replace(ck + ".tmp.npz", ck)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--case", default="m1:1e-2")
    ap.add_argument("--fnl", default="0,0.4167,2.5")
    ap.add_argument("--members", type=int, default=256)
    ap.add_argument("--nproc", type=int, default=16)
    ap.add_argument("--n", type=int, default=128)
    ap.add_argument("--seed", type=int, default=7001)
    ap.add_argument("--reanalyse", default=None, help="directory of an earlier run: redo the summary only")
    ap.add_argument("--ckdir", default=None, help="directory of per-member checkpoints (kept across lane hours)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fnls = [float(x) for x in a.fnl.split(",")]
    grid, pfine, kp = setup(a.case, a.n)
    G.update(grid=grid, pfine=pfine, kp=kp, n2=S.n2_grid(a.n))
    if a.ckdir:
        G["ckdir"] = os.path.join(a.ckdir, a.case.replace(":", "_") + f"_n{a.n}_s{a.seed}")
        os.makedirs(G["ckdir"], exist_ok=True)
    t0 = time.time()
    tag = a.case.replace(":", "_")
    if a.reanalyse:                                  # per-member arrays of an earlier registered run, new summary
        d = np.load(os.path.join(a.reanalyse, f"validate_{tag}.npz"))
        fnls, pf, bs, mo = list(d["fnl"]), d["pfine"], d["bisum"], d["mom"]
        a.members = pf.shape[1]
    else:
        with Pool(a.nproc) as pool:
            res = pool.map(one, [(a.seed + i, fnls, a.n) for i in range(a.members)], chunksize=1)
        pf = np.array([[r[i][0] for r in res] for i in range(len(fnls))])      # [fnl, member, n2]
        bs = np.array([[r[i][1] for r in res] for i in range(len(fnls))])      # [fnl, member, tri]
        mo = np.array([[r[i][2] for r in res] for i in range(len(fnls))])      # [fnl, member, 1 + radii, 3]
    np.savez(os.path.join(a.out, f"validate_{tag}.npz"), fnl=fnls, pfine=pf, bisum=bs, mom=mo, tri=grid.tri,
             ntri=grid.ntri, edges2=grid.edges2, p_input=pfine, neff=grid.neff, nmodes=grid.nmodes)
    js = analyse(grid, pfine, kp, fnls, pf, bs, mo)
    js["case"], js["members"], js["n"], js["seconds"] = a.case, a.members, a.n, time.time() - t0
    json.dump(js, open(os.path.join(a.out, f"validate_{tag}.json"), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
    print(json.dumps(js["summary"], indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)))
    print("sigma1", js["sigma1_local_unbinned"], js["sigma1_local_binned"], js["sigma1_equil_binned"], "seconds", js["seconds"])


def analyse(grid, pfine, kp, fnls, pf, bs, mo):
    nmem = pf.shape[1]
    L3 = grid.box ** 3
    true = grid.model(pfine)
    psh_true = grid.power_shell(pfine)
    sel = {"all": grid.select("all"), "equil": grid.select("equil"), "folded": grid.select("folded"),
           "squeezed": grid.select("squeezed"), "peak": grid.select("range", lo=0.5 * kp, hi=2.0 * kp)}
    i, j, k = grid.tri.T
    ipk = int(np.argmin(np.abs(grid.neff - kp)))
    t_peq = int(np.nonzero((i == ipk) & (j == ipk) & (k == ipk))[0][0])
    out = dict(fnl=fnls, shells_neff=grid.neff, shells_nmodes=grid.nmodes, ntri_bins=len(grid.tri),
               peak_shell=ipk, sel_counts={s: int(m.sum()) for s, m in sel.items()}, per_fnl=[])
    fu = E.fisher_local_unbinned(grid, pfine)
    out["sigma1_local_unbinned"] = 1 / np.sqrt(fu)
    out["sigma1_local_binned"] = {s: float(1 / np.sqrt(np.sum(true["t_local"][m] ** 2 / true["var"][m])))
                                  for s, m in sel.items()}
    out["sigma1_equil_binned"] = {s: float(1 / np.sqrt(np.sum(true["t_equil"][m] ** 2 / true["var"][m])))
                                  for s, m in sel.items()}
    summary = {}
    for q, f in enumerate(fnls):
        psh = np.array([grid.power_shell(p) for p in pf[q]])               # [member, shell]
        pm, pe = psh.mean(0), psh.std(0, ddof=1) / np.sqrt(nmem)
        # expected spectrum of the local field: P + 2 a^2 (P*P): from the measured mean of f = 0 this is not
        # available in closed form on the lattice; the bias is reported against the Gaussian input
        bhat = bs[q] / (L3 * grid.ntri)                                    # [member, tri]
        bm, be = bhat.mean(0), bhat.std(0, ddof=1) / np.sqrt(nmem)
        bvar = bhat.var(0, ddof=1)
        expect = f * true["t_local"]
        pull = (bm - expect) / be
        # f_NL per bin with the input spectrum and with the measured ensemble spectrum
        meas = grid.model(pf[q].mean(0))
        res = dict(fnl=f)
        res["P_ratio"] = pm / psh_true
        res["P_ratio_err"] = pe / psh_true
        res["P_scatter_over_gauss"] = psh.std(0, ddof=1) / psh_true / np.sqrt(2.0 / grid.nmodes)
        res["B_pull_mean"] = float(pull.mean())
        res["B_pull_rms"] = float(np.sqrt(np.mean(pull ** 2)))
        res["B_pull_max"] = float(np.abs(pull).max())
        res["B_var_ratio"] = bvar / true["var"]
        res["B_var_ratio_mean"] = float(np.mean(bvar / true["var"]))
        res["B_var_ratio_minmax"] = [float(np.min(bvar / true["var"])), float(np.max(bvar / true["var"]))]
        # correlation between bins: mean |r| of off-diagonal elements against the Gaussian expectation
        sub = bhat[:, :: max(1, bhat.shape[1] // 120)]
        cc = np.corrcoef(sub.T)
        off = cc[~np.eye(len(cc), dtype=bool)]
        res["B_offdiag_rms"] = float(np.sqrt(np.mean(off ** 2)))
        res["B_offdiag_rms_expected"] = float(1 / np.sqrt(nmem - 1))
        fb = bhat / true["t_local"]
        res["fnl_peak_equil_bin"] = [float(fb[:, t_peq].mean()), float(fb[:, t_peq].std(ddof=1) / np.sqrt(nmem)),
                                     float(fb[:, t_peq].std(ddof=1)),
                                     float(np.sqrt(true["var"][t_peq]) / true["t_local"][t_peq])]
        amps = {}
        for s, m in sel.items():
            for nm, mod in (("trueP", true), ("measP", meas)):
                am, s1 = E.template_amplitude(bhat, mod["t_local"], mod["var"], m)
                amps[f"local_{s}_{nm}"] = dict(mean=float(am.mean()), sem=float(am.std(ddof=1) / np.sqrt(nmem)),
                                               scatter=float(am.std(ddof=1)), sigma1_gauss=float(s1),
                                               bias_in_sem=float((am.mean() - f) / (am.std(ddof=1) / np.sqrt(nmem))))
            am, s1 = E.template_amplitude(bhat, true["t_equil"], true["var"], m)
            amps[f"equil_{s}_trueP"] = dict(mean=float(am.mean()), sem=float(am.std(ddof=1) / np.sqrt(nmem)),
                                            scatter=float(am.std(ddof=1)), sigma1_gauss=float(s1))
        ja, cov = E.joint_amplitudes(bhat, np.array([true["t_local"], true["t_equil"]]), true["var"])
        amps["joint_local_equil_all"] = dict(mean=ja.mean(0), sem=ja.std(0, ddof=1) / np.sqrt(nmem),
                                             sigma1_gauss=np.sqrt(np.diag(cov)),
                                             corr=float(cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])))
        res["amplitudes"] = amps
        # one-point statistics
        s2g = float(np.sum(grid.count_n2 * np.nan_to_num(pfine)) / L3)
        ex = S.local_onepoint_exact(s2g, f)
        cz = E.cumulant_ratios(mo[q][:, 0])
        res["zeta_cumulants"] = dict(measured=cz, exact=dict(sigma2=ex[0], S3=ex[1], S4=ex[2]))
        cl = []
        for ir, r in enumerate(C.CL_RADII_KP):
            var_t, k3_t = C.tree_cumulants(grid, pfine, f, C.cl_kernel(r / kp))
            cc_ = E.cumulant_ratios(mo[q][:, 1 + ir])
            cl.append(dict(r_kp=r, measured=cc_, tree=dict(sigma2=var_t, S3=k3_t / var_t ** 2)))
        res["cl_cumulants"] = cl
        var_t, k3_t = C.tree_cumulants(grid, pfine, f)
        res["zeta_tree"] = dict(sigma2=var_t, S3=k3_t / var_t ** 2)
        out["per_fnl"].append(res)
        a_all = amps["local_all_trueP"]
        summary[f"fnl={f}"] = dict(
            P_ratio_minmax=[float(res["P_ratio"].min()), float(res["P_ratio"].max())],
            P_max_pull=float(np.abs((res["P_ratio"] - 1) / res["P_ratio_err"]).max()),
            B_pull_rms=res["B_pull_rms"], B_var_ratio_mean=res["B_var_ratio_mean"],
            local_all=[a_all["mean"], a_all["sem"], a_all["scatter"], a_all["sigma1_gauss"]],
            local_all_measP=[amps["local_all_measP"]["mean"], amps["local_all_measP"]["sem"]],
            local_peak=[amps["local_peak_trueP"]["mean"], amps["local_peak_trueP"]["sem"],
                        amps["local_peak_trueP"]["scatter"], amps["local_peak_trueP"]["sigma1_gauss"]],
            peak_equil_bin=res["fnl_peak_equil_bin"],
            S3_zeta=[cz["S3"], cz.get("S3_err"), ex[1]], S4_zeta=[cz["S4"], cz.get("S4_err"), ex[2]],
            S3_cl=[[c["r_kp"], c["measured"]["S3"], c["measured"].get("S3_err"), c["tree"]["S3"]] for c in cl])
    out["summary"] = summary
    return out


if __name__ == "__main__":
    main()
