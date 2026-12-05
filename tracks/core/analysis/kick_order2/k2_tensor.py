"""Second-order residual of the momentum constraint of a tensor-only run, predicted from
the derivation of tracks/core/interfaces/kick_second_order.md and compared cell by cell
with the dumps of the run (predictions P1, P2, P2b, P2c of JOURNAL-kick-order2.md, and P3
with --kappa1).

    python3 k2_tensor.py <run directory with usr.sf.NNNNN.dump> <out directory>
            [--kappa1 K] [--tmax T] [--dt DT] [--tag NAME]

The reference uses the deck's parameters, the tensor mode file and the keys of the
amplitudes; from a dump it reads only Mx, My, Mz (the field to be predicted) and, for the
check of the clone of the diagnostic, the state variables.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402
from nrpic import figstyle as fs          # noqa: E402

# the deck tracks/core/analysis/kick_order2/inputs/usr_tensor.athinput (Track E's
# inflection deck) with the overrides of member U32TO of run E-20261201-211309-cf82fa8
DECK = dict(lam=5.33317648526340374e+05, vev=3.94952857597418439e-02,
            phi0=-1.64328188347202975e-01, pi0=3.23658652791244811e-02,
            seed=20261115, nroot=32, length=2.0*np.pi, nmax2=64, sigma=1.0, sharpness=5.0,
            nghost=4)
MODES = os.path.join(HERE, "inputs", "modes_tensor_usr_n64.txt")


def nodes(t_out, dt_max):
    """Time nodes from 0 through the output times: every interval between two outputs is
    cut into an even number of equal parts no longer than dt_max/2."""
    t = [0.0]
    idx = {}
    for a, b in zip([0.0] + list(t_out[:-1]), t_out):
        if b <= a:
            idx[b] = len(t) - 1
            continue
        m = 2*int(np.ceil((b - a)/dt_max))
        t.extend(list(a + (b - a)*np.arange(1, m + 1)/m))
        idx[b] = len(t) - 1
    return np.array(t), idx


def dump_fields(d):
    f = d["fields"]
    gt = np.stack([f[n] for n in ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")])
    at = np.stack([f[n] for n in ("Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz")])
    mm = np.stack([f["Mx"], f["My"], f["Mz"]])
    return gt, at, mm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rundir")
    ap.add_argument("out")
    ap.add_argument("--kappa1", type=float, default=0.0)
    ap.add_argument("--kappa2", type=float, default=0.0)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--tmax", type=float, default=6.6)
    ap.add_argument("--dt", type=float, default=0.01)
    ap.add_argument("--tag", default="u32to")
    ap.add_argument("--no-controls", action="store_true")
    ap.add_argument("--predict-only", action="store_true",
                    help="no dumps are read: the times of --times, rms of the prediction")
    ap.add_argument("--times", default="")
    ap.add_argument("--demean", action="store_true",
                    help="compare without the box mean of M_a (wave vector zero: the part"
                         " that no correction of a periodic box can cancel)")
    ap.add_argument("--nmax2", type=int, default=DECK["nmax2"])
    ap.add_argument("--no-kicks", action="store_true",
                    help="the run has noise_kick_tensor = false: the main prediction has no"
                         " kick source")
    # kick-order2b (2026-12-02): other meshes and mode files, and the fields for k2_shells.py
    ap.add_argument("--nroot", type=int, default=DECK["nroot"],
                    help="cells per direction of the run (the reference is synthesised on it)")
    ap.add_argument("--modes", default=MODES, help="tensor mode file of the run")
    ap.add_argument("--save-fields", action="store_true",
                    help="write M of the run and of the main prediction at every dump to"
                         " fields_<tag>.npz")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    fs.use_style()
    import matplotlib.pyplot as plt

    h = DECK["length"]/args.nroot
    v, dv = sf.potential("inflection", lam=DECK["lam"], vev=DECK["vev"])
    if args.predict_only:
        t_out = [float(x) for x in args.times.split(",")]
        dumps = []
    else:
        files = sorted(glob.glob(os.path.join(args.rundir, "*.sf.?????.dump")))
        dumps = [sf.read_dump(f) for f in files]
        dumps = [d for d in dumps if d["time"] <= args.tmax]
        t_out = [d["time"] for d in dumps]
    t_nodes, _ = nodes(t_out, args.dt)
    tf = k2.TensorField(v, dv, DECK["phi0"], DECK["pi0"], args.modes, DECK["seed"],
                        args.nroot, DECK["length"], args.nmax2, t_nodes,
                        sigma=DECK["sigma"], sharpness=DECK["sharpness"], scale=args.scale,
                        nghost=DECK["nghost"])
    res = dict(deck=DECK, kappa1=args.kappa1, kappa2=args.kappa2, scale=args.scale,
               dt=args.dt, rundir=args.rundir, n_nodes=int(len(t_nodes)),
               nmax2=args.nmax2, no_kicks=bool(args.no_kicks), nroot=args.nroot,
               modes=args.modes)

    # ---- prediction with the full system, and the controls
    variants = {"full": dict(kicks=not args.no_kicks)}
    if not args.no_controls and not args.predict_only and not args.no_kicks:
        variants.update({"no_kicks": dict(kicks=False), "no_coupling": dict(couple=False),
                         "no_slice": dict(slice_part=False)})
    pred = {name: k2.predict_momentum(tf, t_out, kappa1=args.kappa1, kappa2=args.kappa2, **kw)
            for name, kw in variants.items()}
    rows = []
    for t in t_out:
        row = dict(time=t)
        for name in variants:
            p = pred[name][t]
            row["rms_" + name] = float(np.sqrt((p["M"]**2).sum(axis=0).mean()))
        row["rms_H_full"] = float(np.sqrt((pred["full"][t]["H"]**2).mean()))
        row["rms_Theta_full"] = float(np.sqrt((pred["full"][t]["Theta"]**2).mean()))
        row["rms_Lam_full"] = float(np.sqrt((pred["full"][t]["Lam"]**2).sum(axis=0).mean()))
        rows.append(row)

    if args.predict_only:
        res["rows"] = rows
        with open(os.path.join(args.out, f"k2_{args.tag}.json"), "w") as fp:
            json.dump(res, fp, indent=1)
        for r in rows:
            print("t = %7.4f  rms M (pred) = %.4e  rms H = %.3e  rms Theta = %.3e" % (
                r["time"], r["rms_full"], r["rms_H_full"], r["rms_Theta_full"]))
        return

    # ---- P1: the slice, discrete and continuum form of Q; the clone of the diagnostic
    d0 = dumps[0]
    _, _, m0 = dump_fields(d0)
    hh, aa, _ = tf.fields(0)
    q_mesh = k2.momentum_quadratic(hh, aa, h, DECK["nghost"], "mesh")
    q_cont = k2.momentum_quadratic(hh, aa, h, DECK["nghost"], "continuum")
    res["P1_mesh"] = k2.compare(q_mesh, m0)
    res["P1_continuum"] = k2.compare(q_cont, m0)
    res["P1_rms_meas"] = float(np.sqrt((m0**2).sum(axis=0).mean()))
    # the synthesised slice against the dump's fields (first order), for the record
    gt0, at0, _ = dump_fields(d0)
    gs, as_ = tf.slice_metric(0)
    res["slice_gt_maxdiff"] = float(np.abs(gs - gt0).max())
    res["slice_At_reldiff"] = float(np.sqrt(((as_ - at0)**2).sum()/(at0**2).sum()))
    clone = []
    for d in dumps:
        f = d["fields"]
        gt, at, mm = dump_fields(d)
        s_d = np.stack([-f["Pi"]*k2.d1(f["phi"], a, h, DECK["nghost"]) for a in range(3)])
        hc, mc, _ = k2.adm_constraints(gt, at, f["chi"], f["K"], f["E"], s_d, h,
                                       DECK["nghost"])
        c = k2.compare(mc, mm)
        c["time"] = d["time"]
        c["H_rel"] = float(np.sqrt(((hc - f["H"])**2).mean()/(f["H"]**2).mean()))
        clone.append(c)
    res["clone"] = clone

    # ---- P2: every dump
    for row, d in zip(rows, dumps):
        _, _, mm = dump_fields(d)
        row["mean_meas"] = float(np.sqrt(sum(mm[a].mean()**2 for a in range(3))))
        if args.demean:
            mm = mm - mm.mean(axis=(1, 2, 3), keepdims=True)
        row["rms_meas"] = float(np.sqrt((mm**2).sum(axis=0).mean()))
        for name in variants:
            pm_ = pred[name][d["time"]]["M"]
            if args.demean:
                pm_ = pm_ - pm_.mean(axis=(1, 2, 3), keepdims=True)
                row["rms_" + name] = float(np.sqrt((pm_**2).sum(axis=0).mean()))
            c = k2.compare(pm_, mm)
            row["corr_" + name], row["ratio_" + name], row["rel_" + name] = \
                c["corr"], c["ratio"], c["rel"]
        row["rms_H_meas"] = float(np.sqrt((d["fields"]["H"]**2).mean()))
    res["rows"] = rows
    with open(os.path.join(args.out, f"k2_{args.tag}.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    if args.save_fields:
        np.savez_compressed(os.path.join(args.out, f"fields_{args.tag}.npz"),
                            times=np.array(t_out),
                            run=np.stack([dump_fields(d)[2] for d in dumps]),
                            pred=np.stack([pred["full"][t]["M"] for t in t_out]))

    print("P1 mesh form     :", res["P1_mesh"])
    print("P1 continuum form:", res["P1_continuum"])
    print("slice: max |gt - gt_dump| = %.2e, rel At = %.2e" % (
        res["slice_gt_maxdiff"], res["slice_At_reldiff"]))
    print("clone of the diagnostic on the dump's own fields: rel M %.2e to %.2e" % (
        min(c["rel"] for c in clone), max(c["rel"] for c in clone)))
    print("   time   rms meas   rms pred   corr     ratio    rel   | no kicks: ratio corr |"
          " no coupling: ratio corr | no slice: ratio")
    for r in rows:
        extra = ""
        if "ratio_no_kicks" in r:
            extra = " | %7.3f %6.3f | %7.3f %6.3f | %7.3f" % (
                r["ratio_no_kicks"], r["corr_no_kicks"], r["ratio_no_coupling"],
                r["corr_no_coupling"], r["ratio_no_slice"])
        print("%7.4f  %.3e  %.3e  %7.5f  %6.4f  %.4f%s" % (
            r["time"], r["rms_meas"], r["rms_full"], r["corr_full"], r["ratio_full"],
            r["rel_full"], extra))

    # ---- figures
    t = np.array([r["time"] for r in rows])
    fig, axs = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH*1.5, 3.4))
    ax = axs[0]
    ax.semilogy(t, [r["rms_meas"] for r in rows], "o", color="k", ms=5, label="run (dumps)")
    ax.semilogy(t, [r["rms_full"] for r in rows], "-", color=fs.PAL["blue"],
                label="derivation")
    if "rms_no_kicks" in rows[0]:
        ax.semilogy(t, [r["rms_no_kicks"] for r in rows], "--", color=fs.PAL["red"],
                    label="slice only (no kick source)")
        ax.semilogy(t, [r["rms_no_coupling"] for r in rows], ":", color=fs.PAL["green"],
                    label=r"only $K_b M_a$ (no coupling)")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms $M_a$")
    ax.legend(fontsize=8)
    ax = axs[1]
    ax.plot(t, [r["ratio_full"] for r in rows], "o-", color=fs.PAL["blue"],
            label="rms derivation / rms run")
    ax.plot(t, [r["corr_full"] for r in rows], "s-", color=fs.PAL["red"],
            label="correlation, cell by cell")
    ax.axhline(1.0, **fs.MASK_LINE)
    ax.set_ylim(0.0, 1.5)
    ax.set_xlabel(r"$t$")
    ax.legend(fontsize=8)
    ax = axs[2]
    ax.semilogy(t, [r["rel_full"] for r in rows], "o-", color=fs.PAL["blue"])
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms(derivation $-$ run)/rms(run)")
    fig.tight_layout()
    fs.save(fig, os.path.join(args.out, f"fig_k2_{args.tag}_time"))
    plt.close(fig)

    # maps and scatter at the slice and near the maximum
    imax = int(np.argmax([r["rms_meas"] for r in rows]))
    picks = [0, imax]
    fig, axs = plt.subplots(2, 3, figsize=(fs.FULL_WIDTH*1.25, 6.4))
    for row_i, i in enumerate(picks):
        d = dumps[i]
        _, _, mm = dump_fields(d)
        pm = q_mesh if i == 0 else pred["full"][d["time"]]["M"]
        vmax = np.abs(mm[0][:, :, 0]).max()
        for col, (fld, title) in enumerate(((mm[0], "run"), (pm[0], "derivation"))):
            im = axs[row_i, col].imshow(fld[:, :, 0].T, origin="lower", cmap="RdBu_r",
                                        vmin=-vmax, vmax=vmax)
            axs[row_i, col].set_title(r"$M_x$, %s, $t = %.2f$, $z$ = first plane"
                                      % (title, d["time"]), fontsize=9)
            fig.colorbar(im, ax=axs[row_i, col], shrink=0.8)
        ax = axs[row_i, 2]
        ax.plot(mm.ravel()[::7], pm.ravel()[::7], ".", ms=1.5, color=fs.PAL["blue"])
        lim = np.abs(mm).max()
        ax.plot([-lim, lim], [-lim, lim], **fs.THIN)
        ax.set_xlabel(r"$M_a$ of the run (every 7th value)")
        ax.set_ylabel(r"$M_a$ of the derivation")
    fig.tight_layout()
    fs.save(fig, os.path.join(args.out, f"fig_k2_{args.tag}_maps"))
    plt.close(fig)


if __name__ == "__main__":
    main()
