"""Test R2 of JOURNAL-tt2-ensemble.md: the seed mean of the measured even-part TT power
of sign pairs against the ensemble-mean reference, with the per-seed synthesis from the
same pair responses, the eight-seed scatter, the controls and the measured leak of u2.

    python3 ens_read.py <out> --mean DIR --tag sr32p --deck SR32 --members D1,D2,...
                        [--cycles 20,40,60]

--mean: output of ens_mean.py (<tag>.npz, <tag>.json).  Each member directory holds
<deck>P/, <deck>M/ (dumps every five cycles) and runs.json.  Writes r2_<tag>.json and
fig_r2_<tag>.png.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402


def member(mdir, deck):
    rj = json.load(open(os.path.join(mdir, "runs.json")))
    rec = [r for r in rj if r["name"] == deck + "P"][0]
    dk = t2.read_deck(os.path.join(mdir, deck + "P", deck + "P.athinput"), rec["args"])
    dumps = [sorted(glob.glob(os.path.join(mdir, deck + sg, "*.sf.*.dump")))
             for sg in ("P", "M")]
    return int(dk[("job", "rng_seed")]), dk, dumps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--mean", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--deck", required=True)
    ap.add_argument("--members", required=True)
    ap.add_argument("--cycles", default="20,40,60")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cycles = [int(c) for c in a.cycles.split(",")]
    mj = json.load(open(os.path.join(a.mean, a.tag + ".json")))
    mz = np.load(os.path.join(a.mean, a.tag + ".npz"))
    mem = [member(d, a.deck) for d in a.members.split(",")]
    seeds = [m[0] for m in mem]
    assert len(set(seeds)) == len(seeds), "a seed twice"
    model, kicks = tm.model_from_deck(mem[0][1])
    nn = model["nroot"]
    hist = tm.background_history(tm.Transfer("R", kicks, **model), max(cycles))
    mr = tm.MeanReference.from_tables(mz, nn, model["length"], mj["dofs"],
                                      nghost=model["nghost"], history=hist)
    proj = t2.Projector(nn, model["nghost"], "stencil")
    idx = np.ravel_multi_index((mr.qvec % nn).T, (nn, nn, nn))
    sh = mr.shells()
    ns = len(seeds)
    res = dict(deck=a.deck, seeds=seeds, shells=sh.tolist(), mean_json=mj["deck"], rows=[])
    # the even conformal factor of every dump up to the last cycle, for the leak
    kmax = max(cycles)//5
    u2 = np.zeros((ns, kmax + 1, mr.qvec.shape[0]), dtype=complex)
    xm_all = {}
    for i, (seed, _, dumps) in enumerate(mem):
        for k in range(kmax + 1):
            pt = t2.pair_tt(dumps[0][k], dumps[1][k], proj)
            assert abs(pt["time"] - hist[5*k, 0]) < 1e-9, (pt["time"], hist[5*k, 0])
            chi = pt["even"]["chi"]
            u2[i, k] = (np.fft.fftn(chi)/chi.size).ravel()[idx]/hist[5*k, 4]/mr.phase_q
            if 5*k in cycles:
                xm_all[(i, 5*k)] = pt["g_even"][:, idx].T/mr.phase_q[:, None]
    tdump = hist[::5, 0][:kmax + 1]
    leak = np.stack([mr.leak_response(tdump, u2[i]) for i in range(ns)])   # (ns, nt, nq, 2)
    for c in cycles:
        row = [r for r in mj["cycles"] if r["cycle"] == c][0]
        zv = mz[f"Z_code_{c}"]
        mean = np.array(row["mean"]["code"])
        var = np.array(row["var_gauss"]["code"]) + np.array(row["var_conn"]["code"])
        se = np.sqrt(var/ns)
        em, es, dd = [], [], []
        for i, seed in enumerate(seeds):
            xm = xm_all[(i, c)]
            xs = mr.realise(zv, mr.draws(seed))
            em.append(mr.shell_estimate(xm))
            es.append(mr.shell_estimate(xs))
            dd.append(float(np.sqrt((np.abs(xm - xs)**2).sum()/(np.abs(xs)**2).sum())))
        em, es = np.array(em), np.array(es)
        sm = em.mean(axis=0)
        z = (sm - mean)/se
        half = np.array(row["mean"]["control_half"])
        coh = np.array(row["mean"]["control_coherent"])
        z_half = (sm - half)/(0.5*se)
        z_coh = (sm - coh)/(se*coh/mean)
        svar = em.var(axis=0, ddof=1)
        lk = leak[:, c//5]                                          # (ns, nq, 2)
        xs_rms = np.sqrt(mr.shell_estimate(np.stack([xm_all[(i, c)] for i in range(ns)])
                                           ).mean(axis=0))
        lk_rms = np.sqrt(mr.shell_estimate(lk).mean(axis=0))
        out = dict(cycle=c, time=row["time"], mean=mean.tolist(), sd_exact=np.sqrt(var).tolist(),
                   sd_gauss=row["sd_gauss"]["code"], seed_mean=sm.tolist(), z=z.tolist(),
                   within3=int((np.abs(z) <= 3.0).sum()), nshell=int(sh.size),
                   within3_half=int((np.abs(z_half) <= 3.0).sum()),
                   within3_coherent=int((np.abs(z_coh) <= 3.0).sum()),
                   half_over_mean=(half/mean).tolist(), coherent_over_mean=(coh/mean).tolist(),
                   seed_var_over_exact=(svar/var).tolist(),
                   seed_var_over_gauss=(svar/np.array(row["var_gauss"]["code"])).tolist(),
                   d_synthesis=dd, synth_mean_over_measured=(es.mean(axis=0)/sm).tolist(),
                   per_seed=em.tolist(), leak_factor=row["leak_factor"],
                   leak_rms_over_x_rms=(lk_rms/xs_rms).tolist())
        res["rows"].append(out)
        print(f"cycle {c} t = {row['time']:.3f}: within 3 se on {out['within3']} of "
              f"{sh.size} shells; largest |z| {np.abs(z).max():.2f}; controls: half "
              f"{out['within3_half']}, coherent {out['within3_coherent']}; seed variance "
              f"over exact, shell mean {np.mean(svar/var):.2f} (over Gaussian "
              f"{np.mean(out['seed_var_over_gauss']):.2f}); d(measured, synthesis) "
              f"{min(dd):.1e} to {max(dd):.1e}; synthesised over measured seed mean "
              f"{min(out['synth_mean_over_measured']):.5f} to "
              f"{max(out['synth_mean_over_measured']):.5f}; leak over X (rms) at most "
              f"{max(out['leak_rms_over_x_rms']):.1e}")
        for j, n2 in enumerate(sh):
            print(f"   n2 {n2:3d} mean {mean[j]:.4e} seeds {sm[j]:.4e} ratio {sm[j]/mean[j]:.3f}"
                  f" se/mean {se[j]/mean[j]:.3f} z {z[j]:+.2f} coherent/mean "
                  f"{coh[j]/mean[j]:.2f}")
    with open(os.path.join(a.out, f"r2_{a.tag}.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    # ---- figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    nc = len(cycles)
    fig, ax = plt.subplots(2, nc, figsize=(3.6*nc, 6.0), squeeze=False)
    x = np.arange(sh.size)
    for j, r in enumerate(res["rows"]):
        mean = np.array(r["mean"])
        se = np.array(r["sd_exact"])/np.sqrt(ns)
        ps = np.array(r["per_seed"])
        for i in range(ns):
            ax[0, j].plot(x, ps[i]/mean, ".", color="0.7", ms=3, zorder=1)
        ax[0, j].errorbar(x, np.array(r["seed_mean"])/mean, yerr=3.0*se/mean, fmt="o", ms=3.5,
                          capsize=2, label=f"mean of {ns} seeds, bars 3 s.e. (E.7)")
        ax[0, j].plot(x, np.array(r["half_over_mean"]), "v", ms=3,
                      label="control: one pairing dropped")
        ax[0, j].plot(x, np.minimum(np.array(r["coherent_over_mean"]), 4.0), "^", ms=3,
                      label="control: disconnected kept (capped at 4)")
        ax[0, j].axhline(1.0, color="k", lw=0.5)
        ax[0, j].set_ylim(0.0, 4.2)
        ax[0, j].set_title(f"{a.deck}, $t = {r['time']:.2f}$: {r['within3']} of "
                           f"{r['nshell']} within 3 s.e.", fontsize=9)
        ax[0, j].set_xticks(x)
        ax[0, j].set_xticklabels(sh, fontsize=6)
        ax[0, j].set_ylabel(r"$\Delta_{tt}$ / ensemble-mean reference")
        ax[1, j].plot(x, r["seed_var_over_exact"], "o", ms=3.5, label="seed variance / exact (E.7)")
        ax[1, j].plot(x, r["seed_var_over_gauss"], "x", ms=4,
                      label="seed variance / Gaussian part")
        ax[1, j].plot(x, np.abs(r["z"]), "s", ms=3, label="$|z|$ of the seed mean")
        ax[1, j].axhline(1.0, color="k", lw=0.5)
        ax[1, j].axhline(3.0, color="k", lw=0.5, ls=":")
        ax[1, j].set_yscale("log")
        ax[1, j].set_xticks(x)
        ax[1, j].set_xticklabels(sh, fontsize=6)
        ax[1, j].set_xlabel("$|n|^2$")
    ax[0, 0].legend(fontsize=6, loc="upper right")
    ax[1, 0].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, f"fig_r2_{a.tag}.png"), dpi=150)


if __name__ == "__main__":
    main()
