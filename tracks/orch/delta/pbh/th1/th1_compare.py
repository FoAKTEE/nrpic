#!/usr/bin/env python3
"""Linear theory against NR members, mode by mode and in the ensemble.

    th1_compare.py OUT LABEL DECK [block/key=value ...] -- MEMBERDIR [MEMBERDIR ...]

MEMBERDIR holds th1_modes.npz of th1_reduce.py (same deck and mesh; a member may differ
in seed and in noise_mode_scale, which rescales the prediction).  Writes
OUT/cmp_<LABEL>.npz (per field, time, bin) and OUT/cmp_<LABEL>.json (summary numbers).

Per field X in (phi, Pi, zetaS, K, zeta1, reader) and dump:
  ens      mean over members of the binned estimator Delta^2_hat, its standard error from
           the member scatter, the theory mean and the theory standard error;
  paired   with the member's own draws A_n, B_n the linear coefficient c_lin = Re(T) A +
           i Im(T) B is known: ratio = sum |c_NR|^2 / sum |c_lin|^2 per bin (free of
           sample variance) and resid = sqrt(sum |c_NR - c_lin|^2 / sum |c_lin|^2).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import th1_lib as tl   # noqa: E402

FIELDS = ("phi", "Pi", "zetaS", "K", "zeta1")


def main():
    i = sys.argv.index("--")
    out, label, deck = sys.argv[1:4]
    ov = sys.argv[4:i]
    mdirs = sys.argv[i+1:]
    os.makedirs(out, exist_ok=True)
    case = tl.case_from_deck(deck, ov)
    mem = []
    for d in mdirs:
        fn = os.path.join(d, "th1_modes.npz")
        if os.path.exists(fn):
            mem.append((d, np.load(fn)))
        else:
            print("no th1_modes.npz in", d)
    m0 = mem[0][1]
    times, n, n2 = m0["time"], m0["n"], m0["n2"]
    tr = tl.mesh_transfer(case, times, nmax2=int(n2.max()))
    assert np.array_equal(tr["n"], n)
    nt = times.size
    edges, ib = tl.shell_bins(n2)
    nb = edges.size - 1
    rt = m0["reader_time"]
    rd_idx = [int(np.argmin(np.abs(times - t))) for t in rt]
    rds = [tl.reader_derivatives(case, times[j]) for j in rd_idx]
    trd = np.array([tl.reader_transfer(tr, rd, j) for rd, j in zip(rds, rd_idx)])
    M = len(mem)
    res = {}
    names = FIELDS + (("reader",) if len(rt) else ())
    est = {k: np.zeros((M,) + ((nt,) if k != "reader" else (len(rt),)) + (nb,)) for k in names}
    num = {k: np.zeros_like(est[k]) for k in names}     # sum |c_NR - c_lin|^2
    den = {k: np.zeros_like(est[k]) for k in names}     # sum |c_lin|^2
    nrm = {k: np.zeros_like(est[k]) for k in names}     # sum |c_NR|^2
    moms = {k: [] for k in ("mom_phi", "mom_zetaS", "mom_zeta1", "reader_mom")}
    seeds, scales = [], []
    for im, (d, z) in enumerate(mem):
        assert np.allclose(z["time"], times, rtol=0, atol=1e-9), d
        seed, scale = int(z["seed"]), float(z["scale"])/case["scale"]
        seeds.append(seed)
        scales.append(float(z["scale"]))
        a, b = tl.draws(seed, n)
        hb, pib = -z["means"][:, 2]/3.0, z["means"][:, 1]
        for k in names:
            if k == "zeta1":
                cn = z["c_zetaS"] - (hb/pib)[:, None]*z["c_phi"]
                cl = scale*tl.realise(tr[k], a, b)
            elif k == "reader":
                cn = z["reader"]
                cl = scale*tl.realise(trd, a, b)
            else:
                cn = z["c_" + k]
                cl = scale*tl.realise(tr[k], a, b)
            est[k][im] = tl.binned_measure(np.abs(cn)**2, n2, ib, nb)/scale**2
            for arr, val in ((num, np.abs(cn - cl)**2), (den, np.abs(cl)**2), (nrm, np.abs(cn)**2)):
                arr[k][im] = np.array([np.bincount(ib, weights=row, minlength=nb)[:nb] for row in val])
        for k in moms:
            moms[k].append(z[k])
    summ = dict(label=label, deck=deck, overrides=ov, members=[os.path.basename(d) for d, _ in mem],
                seeds=seeds, scales=scales, times=[float(t) for t in times],
                efolds=[float(x) for x in tr["ln_a"]], nbins=int(nb),
                reader_times=[float(t) for t in rt],
                reader_N_phi_over_attractor=[float(rd["N_phi"]/rd["attractor"]) for rd in rds])
    save = dict(time=times, ln_a=tr["ln_a"], H=tr["H"], eps1=tr["eps1"], eps2=tr["eps2"],
                edges=edges, seeds=np.array(seeds), scales=np.array(scales),
                reader_time=rt)
    for k in names:
        t2 = np.abs(trd)**2 if k == "reader" else np.abs(tr[k])**2
        th = np.array([tl.binned_theory(row, n2, ib, nb) for row in t2])   # (time, 3, nb)
        cnt, thm, ths = th[0, 0], th[:, 1], th[:, 2]
        mean = est[k].mean(axis=0)
        sem = est[k].std(axis=0, ddof=1)/np.sqrt(M) if M > 1 else np.full_like(mean, np.nan)
        z = (mean - thm)/(ths/np.sqrt(M))
        ratio = nrm[k]/den[k]                      # (member, time, bin)
        resid = np.sqrt(num[k]/den[k])
        ratio_all = nrm[k].sum(axis=0)/den[k].sum(axis=0)
        resid_all = np.sqrt(num[k].sum(axis=0)/den[k].sum(axis=0))
        tot_ratio = nrm[k].sum(axis=(0, 2))/den[k].sum(axis=(0, 2))    # per time, all bins
        tot_resid = np.sqrt(num[k].sum(axis=(0, 2))/den[k].sum(axis=(0, 2)))
        save.update({f"{k}_ens_mean": mean, f"{k}_ens_sem": sem, f"{k}_th_mean": thm,
                     f"{k}_th_sd1": ths, f"{k}_z": z, f"{k}_ratio": ratio_all,
                     f"{k}_resid": resid_all, f"{k}_ratio_members": ratio,
                     f"{k}_resid_members": resid, f"{k}_tot_ratio": tot_ratio,
                     f"{k}_tot_resid": tot_resid, "count": cnt})
        zz = z[1:] if k != "reader" else z
        summ[k] = dict(
            chi2_per_dof=float(np.mean(zz**2)), max_abs_z=float(np.max(np.abs(zz))),
            frac_abs_z_gt_3=float(np.mean(np.abs(zz) > 3)), ndof=int(zz.size),
            paired_ratio_minus_1_max=float(np.max(np.abs(ratio_all[1 if k != "reader" else 0:] - 1))),
            paired_resid_max=float(np.max(resid_all[1 if k != "reader" else 0:])),
            tot_ratio=[float(x) for x in tot_ratio], tot_resid=[float(x) for x in tot_resid])
    for k in moms:
        save[k] = np.array(moms[k])
    np.savez(os.path.join(out, f"cmp_{label}.npz"), **save)
    json.dump(summ, open(os.path.join(out, f"cmp_{label}.json"), "w"), indent=1)
    print(label, "members", M, "dumps", nt, "bins", nb)
    for k in names:
        s = summ[k]
        print(f"  {k:7s} chi2/dof {s['chi2_per_dof']:.3f} max|z| {s['max_abs_z']:.2f} "
              f"paired |ratio-1| max {s['paired_ratio_minus_1_max']:.3e} resid max {s['paired_resid_max']:.3e} "
              f"tot resid last {s['tot_resid'][-1]:.3e}")


if __name__ == "__main__":
    main()
