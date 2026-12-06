#!/usr/bin/env python3
"""future/round1 (Track E): the four-member reader of U1 (JOURNAL entry 9; decision 0089 item 3; batch 78).

Four 256^3 members of one deck, one seed, one mode file and one build that differ only in noise_mode_scale
s = +1, -1 (q0169/q0170) and +1/2, -1/2 (q0179/q0180). With h(s) = sum_k s^k h_k (h = gt - delta; noise_mode_scale
scales slice and sources together, coord/INTERFACES/scalar_field_2.md line 74):
    E  = (h(+1) + h(-1))/2 = h2 + h4,            O  = (h(+1) - h(-1))/2 = h1 + h3 + h5
    Eh = (h(+1/2) + h(-1/2))/2 = h2/4 + h4/16,   Oh = (h(+1/2) - h(-1/2))/2 = h1/2 + h3/8 + h5/32
    h1 = (8 Oh - O)/3,  h3 = (4/3)(O - 2 Oh),   h2 = (16 Eh - E)/3,  h4 = (4/3)(E - 4 Eh)   (up to h5, h6)
Per (|n|^2, class) shell, classes as in check256.py (axis, face, body, generic by the sorted |n_i|), the TT power
sum_ij |h^TT_ij|^2 of each, with the continuum projector (check256.tt_chunk, unit vectors n/|n|) and the stencil
projector of nghost 4 (the same function with unit vectors kappa/|kappa|, kappa_i = qh(2 pi n_i/N), tt_power.qh).
R_O = P(Oh)/P(O), R_E = P(Eh)/P(E) per class-shell (ratio of shell sums). The reading uses only the sub-cube
|n_i| <= nsub of the Fourier coefficients (FFT/N^3, check256.coefficients).

    u1read.py selftest OUT [--n 32]
    u1read.py read OUT --p1 D --m1 D --ph D --mh D [--nsub 40] [--check-dumps DIR ...]
    u1read.py judge OUT          (entry 9: (a), (P1), (K1)-(K3) as written; fig_u1read.png)

Self-test (written before any read of q0179/q0180): synthetic members g = delta + sum_k s^k h_k on N^3 with planted
random symmetric tensors h1..h4 (trace and longitudinal parts included, so the projector has work), written as
one-MeshBlock NRSFDMP2 dumps with two extra variables before the metric, read back through the same path as the runs.
S1: TT power of the recovered h1..h4 equals the planted ones on every class-shell (both projectors) within 1e-10.
S2: per vector, |TT(h_k rec) - TT(h_k planted)| <= 1e-10 max|TT(h_k planted)| on the shell.
S3: pure orders give R_O = 1/4 (h1 only) and 1/64 (h3 only), R_E = 1/16 (h2) and 1/256 (h4) on every class-shell.
S4: the two projectors give the same power on axis and body classes (1e-12) and differ on face/generic shells.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "check256", "scripts"))
sys.path.insert(0, os.path.join(TRK, "tensor", "check"))
import check256 as c2  # noqa: E402
import tt_power as tp  # noqa: E402

COMP = c2.COMP
LABELS = ["E", "O", "Eh", "Oh", "h1", "h2", "h3", "h4"]
T_LAST = 10.437508874065651


# ----------------------------------------------------------------------------- reading
def member_sub(path, nsub):
    """h_ij = g_ij - delta_ij of one dump, Fourier coefficients on the sub-cube |n_i| <= nsub ([z, y, x] order)."""
    head = c2.dump_header(path)
    n = head["nx"][0]
    kk = c2.modes(n)
    sel = np.nonzero(np.abs(kk) <= nsub)[0]
    out = {}
    for c in COMP:
        a = c2.read_var(head, "g" + c)
        if c in ("xx", "yy", "zz"):
            a = a - 1.0
        co = c2.coefficients(a)
        out[c] = np.ascontiguousarray(co[np.ix_(sel, sel, sel)])
        del a, co
    return head, out, kk[sel], n


def combos(p1, m1, ph, mh):
    E = {c: 0.5 * (p1[c] + m1[c]) for c in COMP}
    O = {c: 0.5 * (p1[c] - m1[c]) for c in COMP}
    Eh = {c: 0.5 * (ph[c] + mh[c]) for c in COMP}
    Oh = {c: 0.5 * (ph[c] - mh[c]) for c in COMP}
    h1 = {c: (8.0 * Oh[c] - O[c]) / 3.0 for c in COMP}
    h3 = {c: (4.0 / 3.0) * (O[c] - 2.0 * Oh[c]) for c in COMP}
    h2 = {c: (16.0 * Eh[c] - E[c]) / 3.0 for c in COMP}
    h4 = {c: (4.0 / 3.0) * (E[c] - 4.0 * Eh[c]) for c in COMP}
    return dict(E=E, O=O, Eh=Eh, Oh=Oh, h1=h1, h2=h2, h3=h3, h4=h4)


def unit_vectors(ksub, n, projector):
    nz, ny, nx = np.meshgrid(ksub, ksub, ksub, indexing="ij")
    if projector == "continuum":
        vz, vy, vx = nz.astype(float), ny.astype(float), nx.astype(float)
    else:
        th = 2.0 * math.pi / n
        vz, vy, vx = tp.qh(nz * th, 4), tp.qh(ny * th, 4), tp.qh(nx * th, 4)
    nrm = np.sqrt(vz * vz + vy * vy + vx * vx)
    nrm = np.where(nrm > 0, nrm, 1.0)
    return (vz / nrm, vy / nrm, vx / nrm), (nz, ny, nx)


def tables(fields, ksub, n, nmax2):
    """Per projector: TT parts of every label and rows per (n2, class) of the shell sums of their powers."""
    out = {}
    tts = {}
    for proj in ("continuum", "stencil"):
        (kz, ky, kx), (nz, ny, nx) = unit_vectors(ksub, n, proj)
        n2 = nz * nz + ny * ny + nx * nx
        cls = c2.class_of(nz, ny, nx)
        good = (n2 > 0) & (n2 <= nmax2)
        key = (4 * n2 + cls)[good]
        uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
        sums = {}
        tts[proj] = {}
        for lab, h in fields.items():
            tt = c2.tt_chunk(h, kz, ky, kx)
            p = c2.tensor_power(tt)
            sums[lab] = np.bincount(inv, weights=p[good], minlength=len(uk))
            tts[proj][lab] = tt
        # signed per-vector cosine of Oh against O (median per class-shell)
        if "O" in fields and "Oh" in fields:
            d = c2.tensor_dot(tts[proj]["O"], tts[proj]["Oh"]).real
            po, poh = c2.tensor_power(tts[proj]["O"]), c2.tensor_power(tts[proj]["Oh"])
            cs = (d / np.sqrt(np.where(po * poh > 0, po * poh, 1.0)))[good]
            order = np.argsort(inv, kind="stable")
            starts = np.r_[0, np.cumsum(cnt)[:-1]]
            cosmed = [float(np.median(cs[order][s:s + m])) for s, m in zip(starts, cnt)]
        else:
            cosmed = [None] * len(uk)
        rows = []
        for i, k in enumerate(uk):
            n2v, ci = divmod(int(k), 4)
            r = dict(n2=n2v, cls=c2.CLASSES[ci], count=int(cnt[i]), cos_OhO_med=cosmed[i])
            for lab in fields:
                r["P_" + lab] = float(sums[lab][i])
            rows.append(r)
        out[proj] = rows
    return out, tts


# ----------------------------------------------------------------------------- self-test
def selftest(a):
    rng = np.random.default_rng(20261206)
    n, nsub = a.n, a.n // 2 - 1
    nmax2 = nsub * nsub
    os.makedirs(a.out, exist_ok=True)
    names = ["phi", "Pi"] + ["g" + c for c in COMP]

    def rand_tensor(scale):
        return {c: scale * rng.normal(size=(n, n, n)) for c in COMP}

    def run_set(tag, planted):
        paths = {}
        for s in (1.0, -1.0, 0.5, -0.5):
            f = {"phi": rng.normal(size=(n, n, n)), "Pi": rng.normal(size=(n, n, n))}
            for c in COMP:
                v = sum((s ** k) * planted[k][c] for k in planted)
                f["g" + c] = v + (1.0 if c in ("xx", "yy", "zz") else 0.0)
            p = os.path.join(a.out, f"syn_{tag}_{s:+.1f}.dump")
            c2.write_dump(p, n, names, f, cycle=1702, t=T_LAST)
            paths[s] = p
        subs = {s: member_sub(p, nsub) for s, p in paths.items()}
        ksub = subs[1.0][2]
        F = combos(subs[1.0][1], subs[-1.0][1], subs[0.5][1], subs[-0.5][1])
        tab, tts = tables(F, ksub, n, nmax2)
        # planted, without the dump path
        sel = np.nonzero(np.abs(c2.modes(n)) <= nsub)[0]
        P = {}
        for k, h in planted.items():
            P[f"h{k}"] = {}
            for c in COMP:
                hh = h[c] - 0.0
                P[f"h{k}"][c] = np.ascontiguousarray(c2.coefficients(hh)[np.ix_(sel, sel, sel)])
        ptab, ptts = tables(P, ksub, n, nmax2)
        for p in paths.values():
            os.remove(p)
        return tab, tts, ptab, ptts, ksub

    res = {}
    full = {1: rand_tensor(1e-3), 2: rand_tensor(5e-4), 3: rand_tensor(2e-4), 4: rand_tensor(1e-4)}
    tab, tts, ptab, ptts, ksub = run_set("all", full)
    s1, s2 = 0.0, 0.0
    for proj in ("continuum", "stencil"):
        for k in (1, 2, 3, 4):
            lab = f"h{k}"
            got = np.array([r["P_" + lab] for r in tab[proj]])
            ref = np.array([r["P_" + lab] for r in ptab[proj]])
            s1 = max(s1, float(np.max(np.abs(got / ref - 1.0))))
            dif = c2.tensor_power({c: tts[proj][lab][c] - ptts[proj][lab][c] for c in COMP})
            s2 = max(s2, float(np.sqrt(dif.max() / c2.tensor_power(ptts[proj][lab]).max())))
    res["S1_recovered_power"] = dict(max_rel=s1, ok=s1 < 1e-10)
    res["S2_per_vector"] = dict(max_rel=s2, ok=s2 < 1e-10)
    # S4 projectors on axis/body and face/generic
    dab, dfg = 0.0, 0.0
    for rc, rs in zip(tab["continuum"], tab["stencil"]):
        assert (rc["n2"], rc["cls"]) == (rs["n2"], rs["cls"])
        d = abs(rs["P_O"] / rc["P_O"] - 1.0)
        if rc["cls"] in ("axis", "body"):
            dab = max(dab, d)
        else:
            dfg = max(dfg, d)
    res["S4_projectors"] = dict(axis_body_max_rel=dab, face_generic_max_rel=dfg, ok=(dab < 1e-12 and dfg > 1e-6))
    # S3 pure orders
    zero = {c: np.zeros((n, n, n)) for c in COMP}
    o1 = {1: full[1], 2: full[2], 3: zero, 4: zero}
    o3 = {1: zero, 2: zero, 3: full[3], 4: full[4]}
    s3 = {}
    keep = {}
    for tag, pl, ro, re_ in (("h1h2", o1, 0.25, 1.0 / 16), ("h3h4", o3, 1.0 / 64, 1.0 / 256)):
        t, _, _, _, _ = run_set(tag, pl)
        devs = []
        for proj in ("continuum", "stencil"):
            for r in t[proj]:
                devs.append(abs(r["P_Oh"] / r["P_O"] / ro - 1.0))
                devs.append(abs(r["P_Eh"] / r["P_E"] / re_ - 1.0))
        s3[tag] = float(max(devs))
        keep[tag] = t["continuum"]
    res["S3_pure_orders"] = dict(max_rel=s3, ok=max(s3.values()) < 1e-10)
    res["all_ok"] = all(v["ok"] for v in res.values() if isinstance(v, dict))
    res["n"], res["nsub"], res["n_class_shells"] = n, nsub, len(tab["continuum"])
    json.dump(res, open(os.path.join(a.out, "u1read_selftest.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))

    plt, fs = _style()
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.3))
    mk = dict(axis="^", face="s", body="D", generic="o")
    for k, col in zip((1, 2, 3, 4), ("C0", "C1", "C2", "C3")):
        lab = f"h{k}"
        x = [r["P_" + lab] for r in ptab["continuum"]]
        y = [r["P_" + lab] for r in tab["continuum"]]
        ax[0].loglog(x, y, ".", ms=3, color=col, label=f"$h_{k}$")
        ax[1].semilogy([math.sqrt(r["n2"]) for r in tab["continuum"]],
                       [abs(yy / xx - 1.0) + 1e-17 for xx, yy in zip(x, y)], ".", ms=3, color=col, label=f"$h_{k}$")
    lo, hi = ax[0].get_xlim()
    ax[0].plot([lo, hi], [lo, hi], color="0.6", lw=0.6)
    ax[0].set_xlabel("planted TT shell power")
    ax[0].set_ylabel("recovered from four dumps")
    ax[0].legend(frameon=False, fontsize=6)
    ax[1].axhline(1e-10, color="0.5", ls="--", lw=0.6)
    ax[1].set_xlabel(r"$|n|$")
    ax[1].set_ylabel("|recovered/planted - 1|")
    for tag, col, ro in (("h1h2", "C0", 0.25), ("h3h4", "C2", 1.0 / 64)):
        for r in keep[tag]:
            ax[2].plot(math.sqrt(r["n2"]), r["P_Oh"] / r["P_O"], mk[r["cls"]], ms=3, color=col, mfc="none")
        ax[2].axhline(ro, color=col, lw=0.6, ls="--")
    ax[2].set_yscale("log")
    ax[2].set_xlabel(r"$|n|$")
    ax[2].set_ylabel(r"$R_O = P(O_h)/P(O)$, pure orders")
    fig.suptitle(f"u1read self-test, {n}$^3$ (four members through NRSFDMP2): "
                 f"S1 {s1:.1e}, S2 {s2:.1e}, S3 {max(s3.values()):.1e}, all_ok={res['all_ok']}", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_u1read_selftest.png"), dpi=150)
    return 0 if res["all_ok"] else 1


# ----------------------------------------------------------------------------- the read
def dump_checks(dirs):
    out = []
    for d in dirs:
        rec = dict(dir=d, dumps=[])
        for i in range(5):
            p = os.path.join(d, f"usr.sf.{i:05d}.dump")
            h = c2.dump_header(p)
            rec["dumps"].append(dict(file=os.path.basename(p), nvar=h["nvar"], names=h["names"], time=h["time"],
                                     cycle=h["cycle"]))
        out.append(rec)
    return out


def read(a):
    os.makedirs(a.out, exist_ok=True)
    meta = dict(p1=a.p1, m1=a.m1, ph=a.ph, mh=a.mh, nsub=a.nsub)
    subs = {}
    for lab, p in (("p1", a.p1), ("m1", a.m1), ("ph", a.ph), ("mh", a.mh)):
        h, sub, ksub, n = member_sub(p, a.nsub)
        subs[lab] = sub
        meta[lab + "_time"], meta[lab + "_cycle"], meta[lab + "_names"] = h["time"], h["cycle"], h["names"]
    times = {meta[k + "_time"] for k in ("p1", "m1", "ph", "mh")}
    if len(times) != 1:
        raise SystemExit(f"members at different times: {times}")
    meta["N"] = n
    F = combos(subs["p1"], subs["m1"], subs["ph"], subs["mh"])
    tab, _ = tables(F, ksub, n, a.nsub * a.nsub)
    meta["dump_checks"] = dump_checks(a.check_dumps) if a.check_dumps else None
    json.dump(dict(meta=meta, rows=tab), open(os.path.join(a.out, "u1read.json"), "w"))
    print(json.dumps({k: v for k, v in meta.items() if k != "dump_checks"}, indent=1))


# ----------------------------------------------------------------------------- judge (entry 9 as written)
def judge(a):
    D = json.load(open(os.path.join(a.out, "u1read.json")))
    rc, rs = D["rows"]["continuum"], D["rows"]["stencil"]
    res = {}

    def RO(r):
        return r["P_Oh"] / r["P_O"]

    def RE(r):
        return r["P_Eh"] / r["P_E"]

    u1 = lambda r: r["n2"] <= 40 or (r["cls"] in ("axis", "body") and r["n2"] <= 1024)  # noqa: E731
    # (a)
    ok_a = True
    if D["meta"]["dump_checks"]:
        for rec in D["meta"]["dump_checks"]:
            ok_a &= len(rec["dumps"]) == 5 and all(d["nvar"] == 16 for d in rec["dumps"])
            ok_a &= rec["dumps"][-1]["time"] == T_LAST and rec["dumps"][-1]["cycle"] == 1702
    res["a"] = dict(verdict="HOLDS" if ok_a else "REFUTED", note="rc 0 of both members from batch.list.status")
    # (P1) on the U1 set, continuum projector (check256's); stencil reported
    for proj, rows in (("continuum", rc), ("stencil", rs)):
        U = [r for r in rows if u1(r)]
        ro = np.array([RO(r) for r in U])
        h31 = np.array([r["P_h3"] / r["P_h1"] for r in U])
        med = float(np.median(ro))
        frac = float(np.mean((ro >= 0.18) & (ro <= 0.35)))
        if 0.20 <= med <= 0.30 and frac >= 0.75 and np.median(h31) < 0.1:
            v = "HOLDS"
        elif 0.18 <= med <= 0.35:
            v = "NOT HELD, NOT REFUTED"
        else:
            v = "REFUTED"
        band = ("(i) first order" if 0.18 <= med <= 0.35 else "(ii) third order" if 0.010 <= med <= 0.025 else
                "(iii) even order" if 0.045 <= med <= 0.090 else "(iv) s-independent" if med > 0.6 else "mixture")
        res[f"P1_{proj}"] = dict(n_class_shells=len(U), RO_median=med, RO_min=float(ro.min()), RO_max=float(ro.max()),
                                 frac_in_0p18_0p35=frac, h3_over_h1_median=float(np.median(h31)),
                                 h3_over_h1_max=float(h31.max()), reading=band, verdict=v,
                                 by_class={c: dict(n=int(sum(1 for r in U if r["cls"] == c)),
                                                   RO_median=float(np.median([RO(r) for r in U if r["cls"] == c])))
                                           for c in c2.CLASSES if any(r["cls"] == c for r in U)})
    # (K1) face/generic 16 < |n| <= 32, stencil projector (pair256's for face/generic rows); continuum reported
    for proj, rows in (("stencil", rs), ("continuum", rc)):
        K = np.array([RO(r) for r in rows if r["cls"] in ("face", "generic") and 256 < r["n2"] <= 1024])
        med = float(np.median(K))
        res[f"K1_{proj}"] = dict(n=len(K), RO_median=med, p10=float(np.percentile(K, 10)),
                                 p90=float(np.percentile(K, 90)),
                                 verdict="HOLDS" if 0.23 <= med <= 0.27 else
                                 ("NOT HELD, NOT REFUTED" if 0.20 <= med <= 0.30 else "REFUTED"))
    # (K2) all classes 32 < |n| <= 40
    for proj, rows in (("continuum", rc), ("stencil", rs)):
        K = np.array([RO(r) for r in rows if 1024 < r["n2"] <= 1600])
        med = float(np.median(K))
        res[f"K2_{proj}"] = dict(n=len(K), RO_median=med, p10=float(np.percentile(K, 10)),
                                 p90=float(np.percentile(K, 90)),
                                 verdict="HOLDS" if 0.012 <= med <= 0.022 else
                                 ("NOT HELD, NOT REFUTED" if 0.008 <= med <= 0.035 else "REFUTED"))
    # (K3) R_E on |n|^2 <= 16 every class-shell in [0.058, 0.067]; median on face/generic 20 < |n| <= 32 in [0.055, 0.070]
    for proj, rows in (("continuum", rc), ("stencil", rs)):
        low = np.array([RE(r) for r in rows if r["n2"] <= 16])
        mid = np.array([RE(r) for r in rows if r["cls"] in ("face", "generic") and 400 < r["n2"] <= 1024])
        okl = bool(np.all((low >= 0.058) & (low <= 0.067)))
        okm = 0.055 <= float(np.median(mid)) <= 0.070
        res[f"K3_{proj}"] = dict(low_n=len(low), low_min=float(low.min()), low_max=float(low.max()),
                                 mid_n=len(mid), mid_median=float(np.median(mid)),
                                 verdict="HOLDS" if (okl and okm) else "REFUTED")
    json.dump(res, open(os.path.join(a.out, "u1read_judge.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))

    plt, fs = _style()
    fig, ax = plt.subplots(2, 2, figsize=(9.5, 6.6))
    ax = ax.ravel()
    mk = dict(axis="^", face="s", body="D", generic="o")
    col = dict(axis="C0", face="C1", body="C2", generic="C3")
    for cname in c2.CLASSES:
        S = [r for r in rc if r["cls"] == cname and r["n2"] <= 1600]
        n = np.sqrt([r["n2"] for r in S])
        inU = np.array([u1(r) for r in S])
        ro = np.array([RO(r) for r in S])
        ax[0].semilogy(n[inU], ro[inU], mk[cname], ms=3.5, color=col[cname], label=f"{cname} (U1)")
        ax[0].semilogy(n[~inU], ro[~inU], mk[cname], ms=2.0, color=col[cname], alpha=0.35, mfc="none")
        ax[1].semilogy(n, [RE(r) for r in S], mk[cname], ms=2.5, color=col[cname], label=cname)
        ax[2].loglog(n, [r["P_h3"] / r["P_h1"] for r in S], mk[cname], ms=2.5, color=col[cname], label=cname)
        ax[3].loglog(n, [r["P_O"] / r["count"] for r in S], mk[cname], ms=2.0, color=col[cname], label=f"O {cname}")
        ax[3].loglog(n, [r["P_E"] / r["count"] for r in S], ".", ms=1.5, color=col[cname], alpha=0.5)
    for y, ls, t in ((0.25, "--", "1/4"), (1 / 16, ":", "1/16"), (1 / 64, "-.", "1/64")):
        ax[0].axhline(y, color="k", lw=0.6, ls=ls)
        ax[0].text(41, y, t, fontsize=6, va="center")
    ax[0].axhspan(0.18, 0.35, color="0.9", zorder=0)
    for xv in (math.sqrt(40), 16, 32):
        ax[0].axvline(xv, color="0.7", lw=0.5)
    ax[0].set_xlabel(r"$|n|$")
    ax[0].set_ylabel(r"$R_O=P(O_{1/2})/P(O_1)$ (continuum TT)")
    ax[0].legend(frameon=False, fontsize=6)
    ax[1].axhline(1 / 16, color="k", lw=0.6, ls=":")
    ax[1].axhspan(0.058, 0.067, color="0.9", zorder=0)
    ax[1].set_xlabel(r"$|n|$")
    ax[1].set_ylabel(r"$R_E=P(E_{1/2})/P(E_1)$")
    ax[2].axhline(0.1, color="k", lw=0.6, ls="--")
    ax[2].set_xlabel(r"$|n|$")
    ax[2].set_ylabel(r"$P(h_3)/P(h_1)$ per class-shell")
    ax[3].set_xlabel(r"$|n|$")
    ax[3].set_ylabel(r"TT power per vector: $O$ (marks), $E$ (dots)")
    ax[3].legend(frameon=False, fontsize=5)
    p1 = res["P1_continuum"]
    fig.suptitle(f"U1 at 256$^3$, t = {D['meta']['p1_time']:.4f}: P1 {p1['verdict']} (median R_O {p1['RO_median']:.4f}),"
                 f" K1 {res['K1_stencil']['verdict']}, K2 {res['K2_continuum']['verdict']},"
                 f" K3 {res['K3_continuum']['verdict']}", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_u1read.png"), dpi=150)


def _style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
    import figstyle as fs
    if hasattr(fs, "use_style"):
        fs.use_style()
    return plt, fs


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("selftest")
    s.add_argument("out")
    s.add_argument("--n", type=int, default=32)
    r = sub.add_parser("read")
    r.add_argument("out")
    for k in ("p1", "m1", "ph", "mh"):
        r.add_argument("--" + k, required=True)
    r.add_argument("--nsub", type=int, default=40)
    r.add_argument("--check-dumps", nargs="*", default=None)
    j = sub.add_parser("judge")
    j.add_argument("out")
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(selftest(a))
    elif a.cmd == "read":
        read(a)
    else:
        judge(a)


if __name__ == "__main__":
    main()
