"""future/round2 (Track E, batch 52): the decomposition of the momentum record of the inflection deck with both
sectors (criterion A10 of tensor/spec/TESTS.md) for the 128^3 card members of entry E-t128-mech (q0150):
USR128S (scalar only), USR128T (s = 1), USR128Tm (s = -1), USR128Tq (s = 1/2), USR128TO (tensor only).
Generated from the G2T verifier's reader stage/G2T/verifier/scripts/u3.py by renaming its members (U32S, U32T,
U32Tm, U32Th, U32TO -> the names above); the computation is the verifier's, unchanged; its helpers (vlib, figstyle)
are imported from the verifier's directory. Usage: python3 mech.py RUNDIR OUTDIR
"""

import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "stage", "G2T", "verifier", "scripts"))
import vlib  # noqa: E402
import figstyle  # noqa: E402


def record(path):
    a = vlib.read_table(path)
    return dict(t=a[:, 0], cyc=a[:, 1].astype(int), N=a[:, 2], H=a[:, 3], M=a[:, 6], Hmean=a[:, 9], Mmean=a[:, 10],
                absM=a[:, 12])


def ratio(rec_a, rec_b, key):
    n = min(len(rec_a["t"]), len(rec_b["t"]))
    assert np.allclose(rec_a["t"][:n], rec_b["t"][:n], rtol=0, atol=1e-9)
    return rec_a["t"][:n], rec_a["N"][:n], rec_a[key][:n] / rec_b[key][:n]


def dumps(rundir, m):
    return sorted(glob.glob(os.path.join(rundir, m, "usr.sf.*.dump")))


def mvec(d):
    return np.stack([d["f"]["Mx"], d["f"]["My"], d["f"]["Mz"]])


def rmsv(x):
    return float(np.sqrt(np.mean(np.sum(x ** 2, axis=0))))


def main(rundir, out):
    mem = ["USR128S", "USR128T", "USR128Tm", "USR128Tq", "USR128TO", "U32TL", "U32Sd", "U32Td", "U64S", "U64T", "U64S2", "U64T2"]
    have = [m for m in mem if os.path.exists(os.path.join(rundir, m, "usr.sf.con.hst"))]
    rec = {m: record(os.path.join(rundir, m, "usr.sf.con.hst")) for m in have}
    res = dict(members=have)
    pairs = dict(T=("USR128T", "USR128S"), Tm=("USR128Tm", "USR128S"), Th=("USR128Tq", "USR128S"), TL=("U32TL", "USR128S"),
                 Td=("U32Td", "U32Sd"), T64=("U64T", "U64S"), T64n256=("U64T2", "U64S2"))
    recr = {}
    for name, (a, b) in pairs.items():
        if a in rec and b in rec:
            for key in ("M", "H"):
                t, N, r = ratio(rec[a], rec[b], key)
                late = t > 0.5 * (1 if True else 0)
                sel = N > 0.5
                i = int(np.argmax(np.where(sel, r, -np.inf)))
                recr[name + "_" + key] = dict(max=float(r[i]), t_at_max=float(t[i]), N_at_max=float(N[i]),
                                              end=float(r[-1]), t_end=float(t[-1]))
    res["record_ratios"] = recr
    # the release processor build against the branch build of the checker's run F (same decks at 32^3)
    ckF = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-153133-f431df9"
    ident = {}
    for m in ("USR128S", "USR128T"):
        a = os.path.join(rundir, m, "usr.sf.con.hst")
        b = os.path.join(ckF, m, "usr.sf.con.hst")
        if os.path.exists(a) and os.path.exists(b):
            ident[m] = open(a, "rb").read() == open(b, "rb").read()
    res["release_equals_branch_records"] = ident
    # step pair at the dumps that fall on the same time (cycle k at dt and 2k at dt/2): rms dM of both
    pr = {}
    if all(m in have for m in ("USR128T", "USR128S", "U32Td", "U32Sd")):
        fT = {m: dumps(rundir, m) for m in ("USR128T", "USR128S", "U32Td", "U32Sd")}
        tTd = []
        for f in fT["U32Td"]:
            with open(f, "rb") as fh:
                fh.seek(64)
                tTd.append(float(np.frombuffer(fh.read(8), "<f8")[0]))
        rows_s = []
        for i, f in enumerate(fT["USR128T"]):
            dT = vlib.read_dump(f)
            j = int(np.argmin(np.abs(np.array(tTd) - dT["time"])))
            if abs(tTd[j] - dT["time"]) > 1e-9 or dT["time"] == 0.0:
                continue
            a = rmsv(mvec(dT) - mvec(vlib.read_dump(fT["USR128S"][i])))
            b = rmsv(mvec(vlib.read_dump(fT["U32Td"][j])) - mvec(vlib.read_dump(fT["U32Sd"][j])))
            rows_s.append(dict(t=dT["time"], dM_dt=a, dM_halfdt=b, ratio=b / a))
        pr["step_fields"] = rows_s
    if all(m in rec for m in ("U32Sd", "U64S")):
        S32, S64 = rec["U32Sd"]["absM"], rec["U64S"]["absM"]
        n = min(len(S32), len(S64))
        sel = (rec["U64S"]["t"][:n] > 2.0)
        pr["mesh_scalar_absM_32_over_64_after_t2"] = dict(min=float(np.min(S32[:n][sel] / S64[:n][sel])),
                                                          max=float(np.max(S32[:n][sel] / S64[:n][sel])))
    res["pairs"] = pr
    # absolute record levels
    lev = {}
    for m in have:
        r = rec[m]
        sel = r["N"] > 0.5
        lev[m] = dict(M_max=float(np.max(r["M"][sel])), M_end=float(r["M"][-1]), H_max=float(np.max(r["H"][sel])))
    res["record_levels"] = lev
    # field decomposition at the dumps of the 32^3 members
    fl = []
    if all(m in have for m in ("USR128S", "USR128T", "USR128Tm", "USR128Tq", "USR128TO")):
        files = {m: dumps(rundir, m) for m in ("USR128S", "USR128T", "USR128Tm", "USR128Tq", "USR128TO", "U32TL")
                 if m in have}
        nd = min(len(v) for v in files.values())
        for i in range(nd):
            d = {m: vlib.read_dump(files[m][i]) for m in files}
            t = d["USR128S"]["time"]
            assert max(abs(x["time"] - t) for x in d.values()) < 1e-9
            M = {m: mvec(d[m]) for m in d}
            Mmag = d["USR128T"]["f"].get("Mmag")  # absent in the 128^3 decks (dump_magnitudes = false)
            dM1, dMm, dMh = M["USR128T"] - M["USR128S"], M["USR128Tm"] - M["USR128S"], M["USR128Tq"] - M["USR128S"]
            even = (dM1 + dMm) / 2
            odd = (dM1 - dMm) / 2
            N, L = d["USR128TO"]["n"][0], d["USR128TO"]["L"]
            dx = L / N
            A = [[None] * 3 for _ in range(3)]
            for (a, b), an in zip(vlib.COMP, vlib.ANAMES):
                A[a][b] = A[b][a] = d["USR128TO"]["f"][an]
            qhA = float(np.sqrt(np.mean(sum(vlib.dx1(A[a][b], b, dx) ** 2 for a in range(3) for b in range(3)))))
            row = dict(t=t, rms_MS=rmsv(M["USR128S"]), rms_dM1=rmsv(dM1), rms_dMm=rmsv(dMm), rms_dMh=rmsv(dMh),
                       rms_even=rmsv(even), rms_odd=rmsv(odd), rms_MTO=rmsv(M["USR128TO"]),
                       half_over_one=rmsv(dMh) / max(rmsv(dM1), 1e-300),
                       even_half_pred=rmsv(even / 4 + odd / 2), mean_Mmag=(float(np.mean(Mmag)) if Mmag is not None else None), qhA_TO=qhA,
                       corr_even_TO=float(np.sum(even * M["USR128TO"]) / np.sqrt(np.sum(even ** 2) * np.sum(M["USR128TO"] ** 2))))
            if "U32TL" in M:
                row["rms_dML"] = rmsv(M["U32TL"] - M["USR128S"])
            fl.append(row)
    res["fields32"] = fl
    # mesh pair and step pair at equal times: U64T-U64S against U32Td-U32Sd (both dt = 0.0245)
    mp = []
    if all(m in have for m in ("U64S", "U64T", "U32Sd", "U32Td")):
        f64 = {m: dumps(rundir, m) for m in ("U64S", "U64T", "U32Sd", "U32Td")}
        nd = min(len(v) for v in f64.values())
        for i in range(nd):
            d = {m: vlib.read_dump(f64[m][i]) for m in f64}
            t = d["U64S"]["time"]
            if abs(d["U32Sd"]["time"] - t) > 1e-9:
                continue
            mp.append(dict(t=t, dM64=rmsv(mvec(d["U64T"]) - mvec(d["U64S"])), MS64=rmsv(mvec(d["U64S"])),
                           dM32=rmsv(mvec(d["U32Td"]) - mvec(d["U32Sd"])), MS32=rmsv(mvec(d["U32Sd"]))))
    res["mesh_pair"] = mp
    np_ = []
    if all(m in have for m in ("U64S2", "U64T2")):
        f2 = {m: dumps(rundir, m) for m in ("U64S2", "U64T2", "U64S", "U64T")}
        nd = min(len(v) for v in f2.values())
        for i in range(nd):
            d = {m: vlib.read_dump(f2[m][i]) for m in f2}
            np_.append(dict(t=d["U64S2"]["time"], dM256=rmsv(mvec(d["U64T2"]) - mvec(d["U64S2"])),
                            MS256=rmsv(mvec(d["U64S2"])), dM64=rmsv(mvec(d["U64T"]) - mvec(d["U64S"])),
                            MS64=rmsv(mvec(d["U64S"]))))
    res["modeset_pair"] = np_
    with open(os.path.join(out, "mech.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    # figures
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))
    for name, lab in (("T", "128$^3$ s=1"), ("Tm", "s=-1"), ("Th", "s=1/2"), ("TL", "lattice"), ("Td", "half step"),
                      ("T64", "64$^3$"), ("T64n256", "64$^3$, nmax2 256")):
        a, b = pairs[name]
        if a in rec and b in rec:
            t, N, r = ratio(rec[a], rec[b], "M")
            ax[0].plot(N, r, lw=1, label=lab)
    ax[0].set_xlabel("N (e-folds)")
    ax[0].set_ylabel(r"$\langle|M|/[M]\rangle$ / scalar-only twin")
    ax[0].legend(frameon=False, fontsize=6)
    ax[0].set_title("momentum record, inflection deck", fontsize=9)
    if fl:
        t = [r["t"] for r in fl]
        ax[1].semilogy(t, [r["rms_MS"] for r in fl], "k-", label="M, scalar only")
        ax[1].semilogy(t, [r["rms_even"] for r in fl], "o-", ms=3, label="even part of dM (tensor$^2$)")
        ax[1].semilogy(t, [r["rms_odd"] for r in fl], "s-", ms=3, label="odd part of dM (scalar x tensor)")
        ax[1].semilogy(t, [r["rms_MTO"] for r in fl], "^-", ms=3, label="M, tensor only")
        ax[1].set_xlabel("t")
        ax[1].set_ylabel("rms |M| (absolute)")
        ax[1].legend(frameon=False, fontsize=6)
        ax[1].set_title("32$^3$: decomposition in the tensor amplitude", fontsize=9)
        ax[2].plot(t, [r["half_over_one"] for r in fl], "o-", ms=3, label="rms dM(1/2) / rms dM(1)")
        ax[2].axhline(0.25, color="k", ls="--", lw=0.8)
        ax[2].axhline(0.5, color="k", ls=":", lw=0.8)
        ax[2].set_ylim(0, 1)
        ax[2].set_xlabel("t")
        ax[2].legend(frameon=False, fontsize=7)
        ax[2].set_title("amplitude halved (0.25: quadratic, 0.5: linear)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_mech.png"), dpi=150)
    if mp or np_:
        fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
        if mp:
            t = [r["t"] for r in mp]
            ax[0].semilogy(t, [r["dM32"] for r in mp], "o-", ms=3, label="dM, 32$^3$ (half step)")
            ax[0].semilogy(t, [r["dM64"] for r in mp], "s-", ms=3, label="dM, 64$^3$")
            ax[0].semilogy(t, [r["MS32"] for r in mp], "k:", label="M scalar only, 32$^3$")
            ax[0].semilogy(t, [r["MS64"] for r in mp], "k--", label="M scalar only, 64$^3$")
            ax[0].set_xlabel("t")
            ax[0].legend(frameon=False, fontsize=6)
            ax[0].set_title("mesh pair, nmax2 = 64", fontsize=9)
        if np_:
            t = [r["t"] for r in np_]
            ax[1].semilogy(t, [r["dM64"] for r in np_], "o-", ms=3, label="dM, nmax2 64")
            ax[1].semilogy(t, [r["dM256"] for r in np_], "s-", ms=3, label="dM, nmax2 256")
            ax[1].semilogy(t, [r["MS64"] for r in np_], "k:", label="M scalar only, nmax2 64")
            ax[1].semilogy(t, [r["MS256"] for r in np_], "k--", label="M scalar only, nmax2 256")
            ax[1].set_xlabel("t")
            ax[1].legend(frameon=False, fontsize=6)
            ax[1].set_title("mode-set pair, 64$^3$", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_mech_mesh.png"), dpi=150)
    print(json.dumps(dict(record_ratios=recr, pairs=pr, ident=ident), indent=1, default=float))
    for r in fl:
        print("t %.2f MS %.2e dM1 %.2e even %.2e odd %.2e TO %.2e half/one %.3f qhA_TO %.2e corr %.3f dML/dM1 %.3f" % (
            r["t"], r["rms_MS"], r["rms_dM1"], r["rms_even"], r["rms_odd"], r["rms_MTO"], r["half_over_one"],
            r["qhA_TO"], r["corr_even_TO"], r.get("rms_dML", np.nan) / r["rms_dM1"]))
    for r in mp:
        print("mesh t %.2f dM32 %.2e dM64 %.2e MS32 %.2e MS64 %.2e" % (r["t"], r["dM32"], r["dM64"], r["MS32"], r["MS64"]))
    for r in np_:
        print("modes t %.2f dM64 %.2e dM256 %.2e MS64 %.2e MS256 %.2e" % (r["t"], r["dM64"], r["dM256"], r["MS64"], r["MS256"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
