#!/usr/bin/env python3
"""Ensemble measurement of P, B, f_NL and cumulants from reduced members (reduce_members.py).

    measure.py ENSDIR OUTPREFIX --model m0|m1 [--linear m1:<tag>] [--kp 4]

ENSDIR/members/*.npz -> OUTPREFIX.json (numbers) and OUTPREFIX.npz (curves for the figures).
Errors: member scatter / sqrt(M) (members are independent); for ratios of pooled moments the delete-one
jackknife. The triangle templates and the weights use the ensemble-mean spectrum of the SAME variable per
|n|^2 (validated: V4). delta phi is measured as zeta_phi = -(H/Pi) delta phi (box means of the member), so
that its f_NL is in the units of zeta."""
import argparse
import glob
import json
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # one thread per process: the
    os.environ[_v] = "1"                                                    # parallelism is the pool's
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import estimators as E  # noqa: E402


def stat(x):
    x = np.asarray(x, float)
    return x.mean(0), x.std(0, ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.full(x.shape[1:], np.nan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ens")
    ap.add_argument("outprefix")
    ap.add_argument("--model", required=True)
    ap.add_argument("--linear", default=None)
    ap.add_argument("--kp", type=float, default=None)
    ap.add_argument("--max-members", type=int, default=None)
    a = ap.parse_args()
    files = sorted(glob.glob(os.path.join(a.ens, "members", "*.npz")))
    files = [f for f in files if not f.endswith(".tmp.npz")]
    if a.max_members:
        files = files[:a.max_members]
    mem = [np.load(f, allow_pickle=False) for f in files]
    infos = [json.loads(str(m["info"])) for m in mem]
    nmem = len(mem)
    n = infos[0]["n"]
    kp = a.kp if a.kp else (8.0 if a.model == "m0" else 4.0)
    grid = C.grid_for(a.model, n)
    L3 = grid.box ** 3
    names = [str(x) for x in mem[0]["names"]]
    # scale of delta phi to zeta units, per member: -(H/Pi) with H = -K/3
    cphi = np.array([(i["means"]["K"] / 3.0) / i["means"]["Pi"] for i in infos])
    scale = {"zeta": np.ones(nmem), "zeta_S": np.ones(nmem), "dphi": cphi, "zeta_1": np.ones(nmem)}
    i_, j_, k_ = grid.tri.T
    ipk = int(np.argmin(np.abs(grid.neff - kp)))
    sel = {"peak": grid.select("range", lo=0.5 * kp, hi=2.0 * kp),
           "peak_equil_bin": (i_ == ipk) & (j_ == ipk) & (k_ == ipk),
           "all": grid.select("all"), "squeezed": grid.select("squeezed"), "folded": grid.select("folded"),
           "equil": grid.select("equil")}
    # squeezed and folded bins around the peak shell, for the table
    named_bins = {"equil_peak": (ipk, ipk, ipk)}
    lo = 0
    named_bins["squeezed_peak"] = (lo, ipk, ipk)
    half = int(np.argmin(np.abs(grid.neff - kp / 2.0)))
    named_bins["folded_peak"] = (half, half, ipk)
    tri_index = {tuple(t): q for q, t in enumerate(grid.tri)}
    out = dict(model=a.model, members=nmem, n=n, kp=kp, runs=[i["run"] for i in infos], shells_neff=grid.neff,
               shells_nmodes=grid.nmodes, sel_bins={s: int(m.sum()) for s, m in sel.items()}, variables={})
    curves = dict(neff=grid.neff, tri=grid.tri, ntri=grid.ntri)
    lin = None
    if a.linear and a.linear.startswith("modes:"):
        # the code's own linear mode functions at a dump (.modes record: n2, Re R, Im R, ...): P = |R|^2, L = 2 pi
        rows = np.loadtxt(a.linear[6:])
        lin = np.full(grid.nmax2 + 1, np.nan)
        ok = rows[:, 0] <= grid.nmax2
        lin[rows[ok, 0].astype(int)] = rows[ok, 1] ** 2 + rows[ok, 2] ** 2
    elif a.linear and a.linear.startswith("m1:"):
        lin = C.m1_linear_pfine(a.linear[3:], grid.nmax2)
    if lin is not None:
        curves["calp_linear"] = grid.calp(grid.power_shell(lin))
        linmod = grid.model(lin)
        out["sigma1_linear_gauss"] = {s: float(1 / np.sqrt(np.sum(linmod["t_local"][m] ** 2 / linmod["var"][m])))
                                      for s, m in sel.items()}
    for iv, nm in enumerate(names):
        sc = scale[nm]
        pf = np.array([m["pfine"][iv] for m in mem]) * sc[:, None] ** 2
        bs = np.array([m["bisum"][iv] for m in mem]) * sc[:, None] ** 3
        psh = np.array([grid.power_shell(p) for p in pf])
        pm, pe = stat(psh)
        calp, calpe = grid.calp(pm), grid.calp(pe)
        pmean = pf.mean(0)
        mod = grid.model(pmean)
        bhat = bs / (L3 * grid.ntri)
        bm, be = stat(bhat)
        fb = bhat / mod["t_local"]
        fm, fe = stat(fb)
        v = dict(calP=calp, calP_err=calpe, calP_peak_shell=[float(calp[ipk]), float(calpe[ipk])],
                 sigma2_band=float(np.nansum(grid.count_n2 * np.nan_to_num(pmean)) / L3))
        if lin is not None:
            pl = grid.power_shell(lin)
            v["P_over_linear"] = pm / pl
            v["P_over_linear_err"] = pe / pl
        chi2 = float(np.sum((bm / be) ** 2))
        v["B_chi2_null"] = [chi2, len(bm)]
        v["B_var_over_gauss_mean"] = float(np.mean(bhat.var(0, ddof=1) / mod["var"])) if nmem > 2 else None
        v["fnl_bins"] = {}
        for label, t in named_bins.items():
            q = tri_index.get(tuple(sorted(t)))
            if q is not None:
                v["fnl_bins"][label] = dict(shells=[float(grid.neff[x]) for x in sorted(t)], fnl=float(fm[q]),
                                            err=float(fe[q]),
                                            gauss_err=float(np.sqrt(mod["var"][q]) / abs(mod["t_local"][q]) / np.sqrt(nmem)))
        amps = {}
        for s, m in sel.items():
            al, s1 = E.template_amplitude(bhat, mod["t_local"], mod["var"], m)
            ae, s1e = E.template_amplitude(bhat, mod["t_equil"], mod["var"], m)
            amps[s] = dict(local=float(al.mean()), local_err=float(al.std(ddof=1) / np.sqrt(nmem)) if nmem > 1 else None,
                           local_gauss_err=float(s1 / np.sqrt(nmem)),
                           equil=float(ae.mean()), equil_err=float(ae.std(ddof=1) / np.sqrt(nmem)) if nmem > 1 else None,
                           equil_gauss_err=float(s1e / np.sqrt(nmem)))
            if m.sum() > 2:
                ja, cov = E.joint_amplitudes(bhat, np.array([mod["t_local"], mod["t_equil"]]), mod["var"], m)
                amps[s]["joint_local_equil"] = [ja.mean(0), ja.std(0, ddof=1) / np.sqrt(nmem),
                                                np.sqrt(np.diag(cov) / nmem)]
            if s == "peak":
                curves[f"fnl_peak_members_{nm}"] = al
        v["amplitudes"] = amps
        mom = np.array([m["mom"][iv] for m in mem]) * np.stack([sc ** 2, sc ** 3, sc ** 4], axis=1)
        v["cumulants"] = E.cumulant_ratios(mom)
        if nm in ("zeta", "zeta_S"):
            q = 0 if nm == "zeta" else 1
            v["cl_cumulants"] = [dict(r_kp=r, **E.cumulant_ratios(np.array([m["mom_cl"][q][ir] for m in mem])))
                                 for ir, r in enumerate(C.CL_RADII_KP)]
        out["variables"][nm] = v
        curves[f"calp_{nm}"], curves[f"calp_err_{nm}"] = calp, calpe
        curves[f"fnl_{nm}"], curves[f"fnl_err_{nm}"] = fm, fe
        curves[f"fnl_gauss_err_{nm}"] = np.sqrt(mod["var"]) / np.abs(mod["t_local"]) / np.sqrt(nmem)
        curves[f"pfine_{nm}"] = pmean
    # time evolution of the spectra (zeta_S, delta phi in zeta units, zeta_1) for members with all dumps
    nd = max(len(m["times"]) for m in mem)
    full = [q for q, m in enumerate(mem) if len(m["times"]) == nd]
    if nd > 2 and full:
        pt = np.array([[[grid.power_shell(mem[q]["pfine_t"][d][v_]) for v_ in range(3)] for d in range(nd)]
                       for q in full])                                    # [member, dump, var, shell]
        # delta phi in zeta units with the lockstep-free box ratio is not stored per dump: keep raw delta phi
        curves["t_times"] = mem[full[0]]["times"]
        curves["t_lna"] = mem[full[0]]["lna"]
        curves["t_calp"] = grid.calp(pt.mean(0))
        curves["t_calp_err"] = grid.calp(pt.std(0, ddof=1) / np.sqrt(len(full))) if len(full) > 1 else 0 * pt[0]
        out["time_members"] = len(full)
    # freezing and reader checks
    fr = np.array([[i["freeze"]["rms_diff"], i["freeze"]["rms_zeta"], i["freeze"]["max_abs_diff"],
                    i["freeze"]["dlna"]] for i in infos])
    pprev = np.array([grid.power_shell(m["pfine_zeta_prev"]) for m in mem])
    pz = np.array([grid.power_shell(m["pfine"][0]) for m in mem])
    out["freeze"] = dict(rms_diff_over_rms=float(np.mean(fr[:, 0] / fr[:, 1])), max_abs_diff=float(fr[:, 2].max()),
                         dlna=float(fr[0, 3]), P_ratio_last_over_prev=pz.mean(0) / pprev.mean(0))
    out["reader"] = dict(corr=float(np.mean([i["reader"]["corr"] for i in infos])),
                         w_rms_over_v_rms=float(np.mean([i["reader"]["w_rms_over_v_rms"] for i in infos])),
                         dn_bg=float(infos[0]["reader"]["dn_bg"]), dn_rms=float(np.mean([i["reader"]["dn_rms"] for i in infos])),
                         zeta_max=float(max(i["zeta_max"] for i in infos)), zeta_min=float(min(i["zeta_min"] for i in infos)))
    os.makedirs(os.path.dirname(os.path.abspath(a.outprefix)), exist_ok=True)
    json.dump(out, open(a.outprefix + ".json", "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
    np.savez(a.outprefix + ".npz", **curves)
    for nm in names:
        v = out["variables"][nm]
        print(f"{nm:7s} calP(peak shell) {v['calP_peak_shell'][0]:.4e} +- {v['calP_peak_shell'][1]:.1e}"
              f" | f_NL local peak {v['amplitudes']['peak']['local']:+.3f} +- {v['amplitudes']['peak']['local_err']:.3f}"
              f" (Gauss {v['amplitudes']['peak']['local_gauss_err']:.3f}) all {v['amplitudes']['all']['local']:+.3f}"
              f" +- {v['amplitudes']['all']['local_err']:.3f} | S3 {v['cumulants']['S3']:+.3f} +- {v['cumulants'].get('S3_err', float('nan')):.3f}"
              f" S4 {v['cumulants']['S4']:+.2f} +- {v['cumulants'].get('S4_err', float('nan')):.2f}")
    print("freeze", out["freeze"]["rms_diff_over_rms"], "reader", out["reader"])


if __name__ == "__main__":
    main()
