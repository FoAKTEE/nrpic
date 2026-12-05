"""Second-order residual of the momentum constraint left by the SCALAR kicks (Pi, Khat,
At_ij), prediction P5' of JOURNAL-kick-order2.md: a pair of scalar-only runs with
noise_mode_scale = +1 and -1 and a dump with the kick fields at every cycle.

    python3 k2_scalar.py <directory of k2_runs.py with SP and SM> <out directory> [P M]

(P, M: the names of the two members; SKP SKM for the pair with noise_kick_consistent.)

From the dumps: the state (gt, At, chi, K, phi, Pi) and the kick fields I_R, T_ij (noise0
to noise5) of every cycle, the kick factors of the .modes headers; the sources of the
constraint subsystem are the constraint operators of the diagnostic applied to the kick
increment (sf_kick2.adm_constraints, linear in At, K and the momentum density at fixed
metric), their even parts over the pair.  The subsystem is started from the even parts of
M and H (box mean removed) of dump 0 and stepped over two cycles at a time.
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, HERE)

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402
from nrpic import figstyle as fs          # noqa: E402
import k2_tensor as kt                    # noqa: E402


def kick_factors(fname):
    with open(fname) as fp:
        for line in fp:
            if line.startswith("# kick factors"):
                tok = line.split()
                return dict(pi=float(tok[tok.index("Pi") + 1]),
                            k=float(tok[tok.index("Khat") + 1]),
                            a=float(tok[tok.index("At") + 1]))
    raise ValueError(fname + ": no kick factors")


def sources(d, fac, h, ng):
    """(J_H, J_a[3]) of the kick of this dump's state, and the state's (M, H)."""
    f = d["fields"]
    gt, at, mm = kt.dump_fields(d)
    ir = f["noise0"]
    t6 = [f["noise1"], f["noise2"], f["noise3"], f["noise4"], f["noise5"],
          ir - f["noise1"] - f["noise4"]]
    s_a = np.stack([fac["a"]*((ir/3.0 if (a == b) else 0.0) - t6[n])
                    for n, (a, b) in enumerate(k2.PAIRS)])
    s_k = fac["k"]*ir
    s_pi = fac["pi"]*ir
    gm = k2.full(gt)
    gu = np.moveaxis(np.linalg.inv(np.moveaxis(gm, (0, 1), (-2, -1))), (-2, -1), (0, 1))
    tr = np.einsum("ab...,ab...->...", gu, k2.full(s_a))
    s_proj = s_a - gt*tr/3.0
    s_d = np.stack([-s_pi*k2.d1(f["phi"], a, h, ng) for a in range(3)])
    # the momentum operator is linear in (At, K, S_d) at fixed metric
    _, j_a, _ = k2.adm_constraints(gt, s_proj, f["chi"], s_k, 0.0, s_d, h, ng)
    at_uu = np.einsum("ac...,bd...,cd...->ab...", gu, gu, k2.full(at))
    j_h = ((4.0/3.0)*f["K"]*s_k - 2.0*np.einsum("ab...,ab...->...", at_uu, k2.full(s_proj))
           - 16.0*np.pi*f["Pi"]*s_pi)
    return j_h, j_a, mm, f["H"]


def main():
    runs, out = sys.argv[1:3]
    names = tuple(sys.argv[3:5]) if len(sys.argv) >= 5 else ("SP", "SM")
    os.makedirs(out, exist_ok=True)
    fs.use_style()
    import matplotlib.pyplot as plt
    ng = kt.DECK["nghost"]
    h = kt.DECK["length"]/kt.DECK["nroot"]
    data = {}
    for name in names:
        files = sorted(glob.glob(os.path.join(runs, name, "*.sf.?????.dump")))
        data[name] = [(sf.read_dump(f), kick_factors(f.replace(".dump", ".modes")))
                      for f in files]
    data = {"SP": data[names[0]], "SM": data[names[1]]}
    nc = min(len(data["SP"]), len(data["SM"]))
    if nc % 2 == 0:
        nc -= 1
    t = np.array([data["SP"][c][0]["time"] for c in range(nc)])
    jh, ja, me, he, kb, chib, modd = [], [], [], [], [], [], []
    for c in range(nc):
        (dp, fp_), (dm, fm_) = data["SP"][c], data["SM"][c]
        assert dp["cycle"] == dm["cycle"] and abs(dp["time"] - dm["time"]) < 1e-12
        jhp, jap, mp, hp = sources(dp, fp_, h, ng)
        jhm, jam, mm, hm = sources(dm, fm_, h, ng)
        jh.append(0.5*(jhp + jhm))
        ja.append(0.5*(jap + jam))
        me.append(0.5*(mp + mm))
        modd.append(0.5*(mp - mm))
        he.append(0.5*(hp + hm))
        kb.append(0.5*(dp["fields"]["K"].mean() + dm["fields"]["K"].mean()))
        chib.append(0.5*(dp["fields"]["chi"].mean() + dm["fields"]["chi"].mean()))
        if c == 0:
            jodd = float(np.sqrt(((0.5*(jap - jam))**2).sum(axis=0).mean()))
    n = kt.DECK["nroot"]

    def run(with_sources, couple=True):
        cs = k2.ConstraintSystem(n, h, ng, couple=couple)
        y0 = np.zeros((8, n, n, n), dtype=complex)
        y0[0] = np.fft.fftn(he[0] - he[0].mean())
        for a in range(3):
            y0[1 + a] = np.fft.fftn(me[0][a])
        outp = {}

        def record(j, y):
            outp[j] = np.stack([np.fft.ifftn(y[1 + a]).real for a in range(3)])

        def src(j):
            if not with_sources:
                return None
            return np.stack([np.fft.fftn(jh[j] - jh[j].mean())]
                            + [np.fft.fftn(ja[j][a]) for a in range(3)])

        cs.integrate(y0, t, lambda j: (kb[j], chib[j]), src, record)
        return outp

    pred = {"full": run(True), "no_kicks": run(False), "no_coupling": run(True, False)}
    rows = []
    for j in sorted(pred["full"]):
        row = dict(cycle=int(j), time=float(t[j]),
                   rms_meas=float(np.sqrt((me[j]**2).sum(axis=0).mean())),
                   rms_odd=float(np.sqrt((modd[j]**2).sum(axis=0).mean())),
                   rms_J=float(np.sqrt((ja[j]**2).sum(axis=0).mean())),
                   rms_JH=float(np.sqrt(((jh[j] - jh[j].mean())**2).mean())),
                   K_b=float(kb[j]), chi_b=float(chib[j]))
        for name, p in pred.items():
            c = k2.compare(p[j], me[j])
            row["corr_" + name], row["ratio_" + name], row["rel_" + name] = (
                c["corr"], c["ratio"], c["rel"])
        # the same without the box means (wave vector zero cannot be cancelled by a
        # correction of the periodic box), for the source-free variant
        dm = me[j] - me[j].mean(axis=(1, 2, 3), keepdims=True)
        dp_ = pred["no_kicks"][j] - pred["no_kicks"][j].mean(axis=(1, 2, 3), keepdims=True)
        c0 = k2.compare(dp_, dm)
        row["mean_meas"] = float(np.sqrt(sum(me[j][a].mean()**2 for a in range(3))))
        row["rms_meas_nomean"] = float(np.sqrt((dm**2).sum(axis=0).mean()))
        row["corr_no_kicks_nomean"], row["ratio_no_kicks_nomean"] = c0["corr"], c0["ratio"]
        rows.append(row)
    res = dict(rows=rows, J_odd_rms_cycle0=jodd, n_cycles=int(nc), runs=runs)
    with open(os.path.join(out, "k2_scalar.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print("odd (first-order) part of J_a at cycle 0: rms %.3e (even part %.3e)" % (
        jodd, rows[0]["rms_J"]))
    print("  time   rms M even  rms M odd  rms J_a    corr     ratio    rel   |"
          " no kicks: ratio corr | no coupling: ratio corr")
    for r in rows:
        print("%6.3f  %.3e  %.3e  %.3e  %7.5f  %6.4f  %.4f | %6.3f %6.3f | %6.3f %6.3f" % (
            r["time"], r["rms_meas"], r["rms_odd"], r["rms_J"], r["corr_full"],
            r["ratio_full"], r["rel_full"], r["ratio_no_kicks"], r["corr_no_kicks"],
            r["ratio_no_coupling"], r["corr_no_coupling"]))

    print("  time   |box mean of even M|  rms without mean  source-free reference without"
          " mean: ratio corr")
    for r in rows:
        print("%6.3f  %.3e  %.3e  %7.4f %7.4f" % (
            r["time"], r["mean_meas"], r["rms_meas_nomean"], r["ratio_no_kicks_nomean"],
            r["corr_no_kicks_nomean"]))
    tt = np.array([r["time"] for r in rows])
    fig, axs = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH*1.5, 3.4))
    ax = axs[0]
    ax.semilogy(tt, [r["rms_meas"] for r in rows], "o", color="k", ms=5,
                label="runs, even part of the pair")
    ax.semilogy(tt, [r["rms_meas"]*r["ratio_full"] for r in rows], "-", color=fs.PAL["blue"],
                label="derivation (kick sources)")
    ax.semilogy(tt, [r["rms_meas"]*r["ratio_no_kicks"] for r in rows], "--",
                color=fs.PAL["red"], label="slice only (no kick source)")
    ax.semilogy(tt, [r["rms_odd"] for r in rows], ":", color="grey",
                label="odd part of the pair")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms $M_a$, scalar sector alone")
    ax.legend(fontsize=7)
    ax = axs[1]
    ax.plot(tt, [r["ratio_full"] for r in rows], "o-", color=fs.PAL["blue"],
            label="rms derivation / rms runs")
    ax.plot(tt, [r["corr_full"] for r in rows], "s-", color=fs.PAL["red"],
            label="correlation, cell by cell")
    ax.axhline(1.0, **fs.MASK_LINE)
    ax.set_ylim(0.0, 1.5)
    ax.set_xlabel(r"$t$")
    ax.legend(fontsize=7)
    ax = axs[2]
    j = sorted(pred["full"])[-1]
    ax.plot(me[j].ravel()[::7], pred["full"][j].ravel()[::7], ".", ms=1.5,
            color=fs.PAL["blue"])
    lim = np.abs(me[j]).max()
    ax.plot([-lim, lim], [-lim, lim], **fs.THIN)
    ax.set_xlabel(r"even $M_a$ of the runs, $t = %.2f$" % t[j])
    ax.set_ylabel(r"$M_a$ of the derivation")
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_k2_scalar"))
    plt.close(fig)


if __name__ == "__main__":
    main()
