#!/usr/bin/env python3
"""Test (a) of JOURNAL-vacuum-slice.md entry 1: where the first-order violation of the
momentum constraint of the F6 form comes from.

    cause.py --pair1 DIR+,DIR- --pairh DIR+,DIR- [--ladder DIR16,DIR32[,DIR64]] --out OUT

--pair1, --pairh: run directories of the sign pairs at amplitude 1 and 1/2 (Track E's
members `largeNG_f6_p/_m`, `largeNG_f6_h_p/_h_m`, or members of vs_runs.py).  For every
dump the script rebuilds M_i with the clone of Z4c::ADMConstraints (nrpic.sf_kick2), splits
it and its three terms
    T_A = gamma^jk D_j A_ki (the rest), T_K = -(2/3) D_i K, T_S = -8 pi S_i = 8 pi Pi D_i phi
into the parts odd and even in the amplitude, and reports their rms, the amplitude ratios,
the power of the odd part per shell, and the odd part on wave vectors along an axis
against oblique ones.  --ladder: members of the fixed-band mesh ladder (records only).
Writes OUT/cause.json and OUT/fig_cause.{png,pdf}.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402
from nrpic import figstyle as fs          # noqa: E402

G6 = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz"]
A6 = ["Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]


def find(rundir, pat):
    f = sorted(glob.glob(os.path.join(rundir, pat)))
    if not f:
        raise RuntimeError(f"no {pat} in {rundir}")
    return f


def length_of(rundir):
    deck = glob.glob(os.path.join(rundir, "*.athinput"))
    if not deck:      # Track E's members: the deck is named in run_list.log; L is fixed
        return 3.910211222643392
    for line in open(deck[0]):
        if line.strip().startswith("x1max"):
            return float(line.split("=")[1])
    raise RuntimeError("no x1max")


def momentum_terms(f, h, ng=4):
    """M_i [3][N,N,N] and its terms (T_A, T_K, T_S) from the fields of a dump."""
    gt = [f[n] for n in G6]
    at = [f[n] for n in A6]
    s_d = np.stack([-f["Pi"]*k2.d1(f["phi"], a, h, ng) for a in range(3)])
    _, m, _ = k2.adm_constraints(gt, at, f["chi"], f["K"], 0.0, s_d, h, ng)
    t_s = -8.0*np.pi*s_d
    t_k = np.stack([-(2.0/3.0)*k2.d1(f["K"], a, h, ng) for a in range(3)])
    return m, m - t_k - t_s, t_k, t_s


def rms(v):
    return float(np.sqrt(np.mean(np.sum(np.asarray(v)**2, axis=0))))


def shells(v):
    """Power of a vector field per |n|^2: dict n2 -> sum |v_n|^2, and the transform."""
    n = v.shape[1]
    vk = np.stack([np.fft.fftn(c)/c.size for c in v])
    m = np.fft.fftfreq(n, d=1.0/n).astype(int)
    n2 = m[:, None, None]**2 + m[None, :, None]**2 + m[None, None, :]**2
    p = np.sum(np.abs(vk)**2, axis=0)
    out = np.bincount(n2.ravel(), weights=p.ravel())
    return out, vk, n2, m


def pair(dirs, label):
    dp, dm = dirs.split(",")
    lp, lm = find(dp, "*.sf.*.dump"), find(dm, "*.sf.*.dump")
    length = length_of(dp)
    con = sf.read_con_history(find(dp, "*.sf.con.hst")[0])
    rows = []
    keep = {}
    for fp_, fm_ in zip(lp, lm):
        a, b = sf.read_dump(fp_), sf.read_dump(fm_)
        if abs(a["time"] - b["time"]) > 1e-12:
            raise RuntimeError("dump times differ")
        n = a["fields"]["phi"].shape[0]
        h = length/n
        ta, tb = momentum_terms(a["fields"], h), momentum_terms(b["fields"], h)
        odd = [0.5*(x - y) for x, y in zip(ta, tb)]
        even = [0.5*(x + y) for x, y in zip(ta, tb)]
        l1 = float(np.mean(np.sqrt(np.sum(ta[0]**2, axis=0))))
        j = int(np.argmin(np.abs(con["time"] - a["time"])))
        row = dict(time=a["time"], n=n, m_l1=l1, m_l1_record=float(con["M_l1"][j]),
                   m_rms=rms(ta[0]), odd=rms(odd[0]), even=rms(even[0]),
                   odd_terms=[rms(x) for x in odd[1:]], even_terms=[rms(x) for x in even[1:]],
                   even_mean=[float(np.mean(c)) for c in even[0]])
        if "Mx" in a["fields"]:      # the code's own M_i, when the dump holds it
            mc = np.stack([a["fields"][c] for c in ("Mx", "My", "Mz")])
            row["clone_vs_code"] = rms(ta[0] - mc)/max(rms(mc), 1e-300)
        # shells of the odd part
        po, vk, n2, m = shells(odd[0])
        tot = po.sum()
        top = (n*n)//16          # |n| > N/4: k dx > pi/2
        row["odd_frac_above_quarter"] = float(po[top+1:].sum()/tot) if tot > 0 else 0.0
        # axis against oblique wave vectors: |M_odd(n)| over the largest odd term there
        big = np.zeros(n2.shape)
        for x in odd[1:]:
            big = np.maximum(big, np.sqrt(np.sum(np.abs(np.stack(
                [np.fft.fftn(c)/c.size for c in x]))**2, axis=0)))
        mo = np.sqrt(np.sum(np.abs(vk)**2, axis=0))
        mm = np.stack(np.meshgrid(m, m, m, indexing="ij"))
        nz = (mm != 0).sum(axis=0)
        sel = (n2 > top) & (big > 0) & (n2 <= (n//2 - 1)**2)
        axis = sel & (nz == 1)
        obl = sel & (nz >= 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(big > 0, mo/big, 0.0)
        row["axis_ratio_median"] = float(np.median(r[axis])) if axis.any() else None
        row["oblique_ratio_median"] = float(np.median(r[obl])) if obl.any() else None
        row["axis_ratio_max"] = float(r[axis].max()) if axis.any() else None
        rows.append(row)
        keep[round(a["time"], 3)] = (po, shells(even[0])[0], n)
    return dict(label=label, dirs=[dp, dm], rows=rows,
                con={k: con[k].tolist() for k in ("time", "M_ratio", "M_l1", "M_mag", "Pi")}), keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair1", required=True)
    ap.add_argument("--pairh", required=True)
    ap.add_argument("--ladder", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    p1, k1 = pair(a.pair1, "s = 1")
    ph, kh = pair(a.pairh, "s = 1/2")
    res = dict(pair1=p1, pairh=ph, scaling=[], ladder=[])
    for r1, rh in zip(p1["rows"], ph["rows"]):
        res["scaling"].append(dict(
            time=r1["time"], odd_ratio=r1["odd"]/rh["odd"] if rh["odd"] > 0 else None,
            even_ratio=r1["even"]/rh["even"] if rh["even"] > 0 else None,
            odd_share_1=r1["odd"]**2/(r1["odd"]**2 + r1["even"]**2),
            odd_share_h=rh["odd"]**2/(rh["odd"]**2 + rh["even"]**2),
            odd_over_linear_1=r1["odd"]/max(r1["odd_terms"]),
            odd_over_linear_h=rh["odd"]/max(rh["odd_terms"])))
    lad = []
    for d in [x for x in a.ladder.split(",") if x]:
        con = sf.read_con_history(find(d, "*.sf.con.hst")[0])
        t = con["time"]
        w = (t >= 0.2) & (t <= 3.0)
        n = None
        for line in open(find(d, "*.athinput")[0]):
            if line.strip().startswith("nx1") and n is None:
                n = int(line.split("=")[1])
        ent = dict(dir=d, n=n, max_ratio=float(con["M_ratio"][w].max()),
                   max_ratio_of_means=float((con["M_l1"][w]/con["M_mag"][w]).max()),
                   at=[dict(t=float(tt), ratio=float(np.interp(tt, t, con["M_ratio"])),
                            m_l1=float(np.interp(tt, t, con["M_l1"])))
                       for tt in (0.25, 0.5, 1.0, 2.0, 2.5)],
                   t0_ratio=float(con["M_ratio"][0]))
        lad.append((ent, t, con["M_ratio"]))
        res["ladder"].append(ent)
    for i in range(1, len(lad)):
        res["ladder"][i]["fall_from_coarser"] = res["ladder"][i-1]["max_ratio"]/res["ladder"][i]["max_ratio"]
    with open(os.path.join(a.out, "cause.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    # ------------------------------------------------------------------ figure
    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(fs.FULL_WIDTH, 6.0))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.97, wspace=0.26, hspace=0.24)
    b, r = fs.PAL["blue"], fs.PAL["red"]
    x = ax[0, 0]
    for p, c in ((p1, r), (ph, b)):
        t = np.array(p["con"]["time"])
        x.semilogy(t, p["con"]["M_l1"], color=c, label=r"$\langle|M|\rangle$, " + p["label"])
        x.semilogy(t, p["con"]["M_mag"], color=c, ls="--", label=r"$\langle[M]\rangle$, " + p["label"])
    x.set_xlim(0, 3.6)
    x.set_xlabel("t"); x.set_ylabel("box mean")
    x.legend(fontsize=8)
    x = ax[0, 1]
    for p, c in ((p1, r), (ph, b)):
        t = [q["time"] for q in p["rows"]]
        x.semilogy(t, [max(q["odd"], 1e-22) for q in p["rows"]], "o-", color=c, label="odd, " + p["label"])
        x.semilogy(t, [q["even"] for q in p["rows"]], "s--", color=c, label="even, " + p["label"])
        x.semilogy(t, [max(q["odd_terms"]) for q in p["rows"]], ":", color=c,
                   label="largest odd term, " + p["label"])
    x.set_xlabel("t"); x.set_ylabel(r"rms of $M_i$ parts")
    x.legend(fontsize=7)
    x = ax[1, 0]
    times = sorted(k1)
    for tt, c in zip(times[:3], (fs.PAL["yellow"], r, b)):
        po, pe, n = k1[tt]
        n2 = np.arange(len(po))
        s = po > 0
        x.semilogy(np.sqrt(n2[s]), po[s], ".", color=c, ms=3, label=f"odd, t = {tt:.2f}")
    po, pe, n = k1[times[0]]
    s = pe > 0
    x.semilogy(np.sqrt(np.arange(len(pe))[s]), pe[s], "x", color="grey", ms=3, label=f"even, t = {times[0]:.2f}")
    x.axvline(n/4.0, **fs.MASK_LINE)
    x.set_xlim(0, n/2)
    x.set_xlabel(r"$|n|$ (grey line: $k\,dx = \pi/2$)"); x.set_ylabel(r"power of $M_i$ per shell, s = 1")
    x.legend(fontsize=7)
    x = ax[1, 1]
    for (ent, t, ratio), c in zip(lad, (fs.PAL["yellow"], r, b)):
        x.semilogy(t, np.maximum(ratio, 1e-16), color=c, label=f"{ent['n']} cells")
    x.set_xlabel("t"); x.set_ylabel(r"$\langle|M|/[M]\rangle$, band $|n|\leq 6$, linear")
    if lad:
        x.legend(fontsize=8)
    fs.save(fig, os.path.join(a.out, "fig_cause"))
    for s in res["scaling"]:
        print(json.dumps(s))
    for e in res["ladder"]:
        print(json.dumps({k: v for k, v in e.items() if k != "at"}))


if __name__ == "__main__":
    main()
