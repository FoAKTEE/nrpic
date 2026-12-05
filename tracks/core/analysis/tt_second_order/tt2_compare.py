"""The reference of python/nrpic/sf_tt2.py against a sign pair of runs (tests T1 to T8 of
JOURNAL-tt-second-order.md, entry 2).

    python3 tt2_compare.py <out> --runs <dir of tt2_runs.py> --pair US32 [--pair2 US32x2]
                           [--tmax T] [--every K] [--tag NAME]

--pair NAME: the members <NAME>P and <NAME>M of the run directory.  --pair2 DIR:NAME: a
second pair at twice the amplitude (members <NAME>P2, <NAME>M2 of DIR), for the amplitude
test T6.  The reference is built from the deck saved in the member's directory and the
arguments recorded in runs.json: deck, mode file and seed, nothing of the run's output.
Writes <tag>.json, <tag>.npz (coefficients at three times) and the figures
fig_tt2_<tag>_{time,scatter,shells}.png.
"""
import argparse
import glob
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import figstyle                # noqa: E402

SETS = {"Q4": (1, 16), "Q8": (17, 64), "Q16": (65, 256)}
ROUND = 3e-16      # rounding estimate per component of gt (journal entry 2, T3)
CONTROLS = {"full": ("ricci", "chi", "matter", "extrinsic"),
            "no_matter": ("ricci", "chi", "extrinsic"), "matter_only": ("matter",)}


def members(rundir, pair, suffix=""):
    out = []
    for sg in ("P", "M"):
        d = os.path.join(rundir, pair + sg + suffix)
        out.append(sorted(glob.glob(os.path.join(d, "*.sf.*.dump"))))
    return out


def model_of(rundir, name):
    rj = os.path.join(rundir, "runs.json")
    rec = [r for r in json.load(open(rj)) if r["name"] == name] if os.path.exists(rj) else []
    if rec:
        args = rec[0]["args"]
    else:      # the group is still running: the same overrides from the case name
        sys.path.insert(0, HERE)
        import tt2_runs
        args = tt2_runs.case_args(name)
    deck_path = os.path.join(rundir, name, name + ".athinput")
    deck = t2.read_deck(deck_path, args)
    m = t2.model_from_deck(deck)
    txt = open(deck_path).read()
    # H*/Mpl (for the estimate R10): from the deck's comment, else from a mode file's header
    for key in ("noise_tensor_mode_file", "noise_mode_file"):
        if ("scalar_field", key) in deck and os.path.exists(deck[("scalar_field", key)]):
            txt += open(deck[("scalar_field", key)]).readline()
    hstar = float(re.search(r"H\*/Mpl = ([0-9.eE+-]+)", txt).group(1))
    return m, hstar


def rms(c, mask):
    return float(np.sqrt((np.abs(c[..., mask])**2).mean()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--runs", required=True)
    ap.add_argument("--pair", required=True)
    ap.add_argument("--pair2", default=None)
    ap.add_argument("--tmax", type=float, default=1e9)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--suffix", default="", help="2: the members <pair>P2, <pair>M2 "
                    "(noise_mode_scale = +2, -2) as the pair")
    a = ap.parse_args()
    tag = a.tag or a.pair.lower()
    os.makedirs(a.out, exist_ok=True)
    model, hstar = model_of(a.runs, a.pair + "P" + a.suffix)
    scale = abs(model["mode_scale"])
    model["mode_scale"] = scale
    if model.get("tensor"):      # both sectors: the member P has both scales positive
        model["tensor"]["scale"] = abs(model["tensor"]["scale"])
    ref = t2.Reference(split=True, **model)
    nn, length = ref.nroot, ref.length
    pr = ref.proj
    masks = {k: (pr.n2 >= lo) & (pr.n2 <= hi) for k, (lo, hi) in SETS.items()}
    floor = ROUND/np.sqrt(nn**3)
    dp, dm = members(a.runs, a.pair, a.suffix)
    nd = min(len(dp), len(dm))
    d2p = d2m = None
    if a.pair2:
        dir2, name2 = a.pair2.split(":")
        d2p, d2m = members(dir2, name2, "2")
    res = dict(pair=a.pair + a.suffix, scale=scale, cells=nn, length=length, dt=ref.dt, modes=int(ref.n.shape[0]),
               hstar_planck=hstar, r10=(hstar/(2.0*np.pi))**4, floor_per_mode=floor,
               dumps=[])
    keep = {}
    t0 = time.time()
    for k in range(1, nd, a.every):
        head = sf.read_dump(dp[k])
        if head["time"] > a.tmax:
            break
        pm = t2.pair_tt(dp[k], dm[k], pr)
        snap = ref.run([int(head["cycle"])])[0]
        row = dict(time=pm["time"], cycle=int(head["cycle"]), a=snap["a"], H=snap["H"],
                   eps1=snap["eps1"], ref_time=snap["time"])
        ev, od = pm["even"], pm["odd"]
        # ---- T1: first order per mode of the kick set
        chib = 1.0/snap["a"]**2
        first = {}
        for name, pred in (("phi", snap["sc"][0]), ("Pi", snap["sc"][1]),
                           ("chi", chib*snap["sc"][2]),
                           ("K", snap["sc"][3] + 2.0*snap["sc"][4])):
            c, _ = sf.analyse(od[name], ref.n)
            first[name] = float(np.sqrt((np.abs(c - pred)**2).sum()/(np.abs(pred)**2).sum()))
        for s_, p in zip(("xx", "xy", "xz", "yy", "yz", "zz"), t2.PAIRS):
            for pre, arr, key in (("g", snap["g"], "g"), ("A", snap["at"], "At")):
                c, _ = sf.analyse(od[pre + s_], ref.n)
                first.setdefault(key + "_num", 0.0)
                first.setdefault(key + "_den", 0.0)
                first[key + "_num"] += float((np.abs(c - arr[p])**2).sum())
                first[key + "_den"] += float((np.abs(arr[p])**2).sum())
        for key in ("g", "At"):
            first[key] = float(np.sqrt(first.pop(key + "_num")/first.pop(key + "_den")))
        row["first"] = first
        # ---- T2: the leak (odd TT part of gt on the kick set)
        god6 = np.stack([od["g" + s_] for s_ in ("xx", "xy", "xz", "yy", "yz", "zz")])
        tm = st.tt_modes(god6, ref.n)
        lm = np.stack([tm["c_plus"], tm["c_cross"]])
        lp = ref.leak(snap)
        allm = np.ones(lm.shape[1], dtype=bool)
        row["leak"] = dict(zip(("rho", "ratio", "d"), map(float, t2.compare(lm, lp, allm))),
                           rms_meas=rms(lm, allm), rms_pred=rms(lp, allm))
        # ---- T3, T4: even TT part of gt and of At
        preds = {name: sum(snap["Xch"][t] for t in terms) for name, terms in CONTROLS.items()}
        row["even"], row["even_at"] = {}, {}
        for q, mk in masks.items():
            e = dict(rms_meas=rms(pm["g_even"], mk), rms_pred=rms(snap["X"], mk))
            for name, pred in preds.items():
                rho, ratio, d = t2.compare(pm["g_even"], pred, mk)
                e[name] = dict(rho=float(rho), ratio=float(ratio), d=float(d))
            row["even"][q] = e
            rho, ratio, d = t2.compare(pm["a_even"], snap["Y"], mk)
            row["even_at"][q] = dict(rho=float(rho), ratio=float(ratio), d=float(d),
                                     rms_meas=rms(pm["a_even"], mk))
        # ---- T7: power per shell
        sh, cnt, dl_m = pr.shell_power(pm["g_even"], length)
        _, _, dl_p = pr.shell_power(snap["X"], length)
        row["shells"] = dict(n2=sh.tolist(), meas=dl_m.tolist(), pred=dl_p.tolist())
        # ---- T8: gauge terms from the odd parts of the dump, and from the reference
        a_run = float(ev["chi"].mean()**-0.5)
        h_run = float(-ev["K"].mean()/3.0)
        g1 = t2.tensor_of(od, "g", demean=False)
        a1 = t2.tensor_of(od, "A", demean=False)
        u1 = od["chi"]/ev["chi"].mean()
        gt = t2.poisson_terms(g1, a1, u1, a_run, h_run, length)
        fl = ref.mesh_fields()
        shp = (3, 3, nn, nn, nn)
        gp = t2.poisson_terms(fl["g"].reshape(shp), fl["a"].reshape(shp),
                              fl["u"].reshape(nn, nn, nn), snap["a"], snap["H"], length)
        row["gauge"] = {}
        for q, mk in masks.items():
            g = dict(total=rms(gt["total"], mk), log=rms(gt["log"], mk), ss=rms(gt["ss"], mk),
                     st=rms(gt["st"], mk), tt=rms(gt["tt"], mk),
                     total_pred=rms(gp["total"], mk), x_meas=rms(pm["g_even"], mk))
            rho, ratio, d = t2.compare(pm["g_even"] + gt["total"], snap["X"] + gp["total"], mk)
            g["poisson"] = dict(rho=float(rho), ratio=float(ratio), d=float(d),
                                rms_meas=rms(pm["g_even"] + gt["total"], mk))
            row["gauge"][q] = g
        row["a_run"], row["H_run"] = a_run, h_run
        # ---- T6: amplitude pair
        if d2p is not None and k < min(len(d2p), len(d2m)):
            p2 = t2.pair_tt(d2p[k], d2m[k], pr)
            row["amp"] = {}
            for q, mk in masks.items():
                rho, ratio, d = t2.compare(p2["g_even"], pm["g_even"], mk)
                row["amp"][q] = dict(rho=float(rho), ratio=float(ratio),
                                     d4=float(t2.compare(p2["g_even"]/4.0, pm["g_even"],
                                                         mk)[2]))
            rho, ratio, d = t2.compare(p2["g_odd"], pm["g_odd"], masks["Q8"] | masks["Q4"])
            row["amp"]["odd_ratio"] = float(ratio)
        res["dumps"].append(row)
        keep[k] = (pm["time"], pm["g_even"], snap["X"])
        print(f"t {row['time']:.3f} first phi {first['phi']:.2e} g {first['g']:.2e} | leak d "
              f"{row['leak']['d']:.2e} | even Q4 rho {row['even']['Q4']['full']['rho']:.4f} "
              f"ratio {row['even']['Q4']['full']['ratio']:.4f} d "
              f"{row['even']['Q4']['full']['d']:.2e} | Q8 d {row['even']['Q8']['full']['d']:.2e}"
              f" | wall {time.time() - t0:.0f} s", flush=True)
    with open(os.path.join(a.out, tag + ".json"), "w") as fp:
        json.dump(res, fp, indent=1)
    ks = sorted(keep)
    pick = [ks[min(len(ks) - 1, i)] for i in (len(ks)//4, len(ks)//2, len(ks) - 1)]
    sel = masks["Q4"] | masks["Q8"]
    np.savez(os.path.join(a.out, tag + ".npz"), n2=pr.n2[sel],
             times=np.array([keep[k][0] for k in pick]),
             meas=np.stack([keep[k][1][:, sel] for k in pick]),
             pred=np.stack([keep[k][2][:, sel] for k in pick]))
    figures(a.out, tag, res, np.load(os.path.join(a.out, tag + ".npz")))


def figures(out, tag, res, z):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    d = res["dumps"]
    t = np.array([r["time"] for r in d])
    col = {"Q4": "C0", "Q8": "C1", "Q16": "C2"}
    lab = {"Q4": r"$|n|^2\leq 16$", "Q8": r"$16<|n|^2\leq 64$", "Q16": r"$64<|n|^2\leq 256$"}
    fig, axs = plt.subplots(2, 3, figsize=(11.5, 6.4))
    ax = axs[0, 0]
    for q in SETS:
        ax.semilogy(t, [r["even"][q]["rms_meas"] for r in d], "-", color=col[q], label=lab[q])
        ax.semilogy(t, [r["even"][q]["rms_pred"] for r in d], "k:", lw=1.0)
    ax.axhline(res["floor_per_mode"], color="0.6", ls="--", lw=0.8)
    ax.set_ylabel("rms even TT coefficient of $\\tilde\\gamma_{ij}$")
    ax.set_title(f"{res['pair']}, {res['cells']}$^3$: run (lines), reference (dots)", fontsize=9)
    ax.legend(fontsize=7)
    ax = axs[0, 1]
    for q in SETS:
        ax.plot(t, [r["even"][q]["full"]["ratio"] for r in d], "-", color=col[q], label=lab[q])
    ax.axhline(1.0, color="k", lw=0.5)
    ax.set_ylim(0.5, 1.5)
    ax.set_ylabel("amplitude ratio run/reference")
    ax = axs[0, 2]
    for q in SETS:
        ax.semilogy(t, [max(1.0 - r["even"][q]["full"]["rho"], 1e-16) for r in d], "-",
                    color=col[q], label=lab[q])
    ax.set_ylabel(r"$1-\rho$")
    ax = axs[1, 0]
    for q in ("Q4", "Q8"):
        ax.semilogy(t, [r["even"][q]["full"]["d"] for r in d], "-", color=col[q],
                    label=f"full, {lab[q]}")
        ax.semilogy(t, [r["even"][q]["matter_only"]["d"] for r in d], "--", color=col[q],
                    label="matter term only")
        ax.semilogy(t, [r["even"][q]["no_matter"]["d"] for r in d], ":", color=col[q],
                    label="matter term dropped")
    ax.set_ylabel("relative difference $d$")
    ax.legend(fontsize=6)
    ax = axs[1, 1]
    for name, c in (("phi", "C0"), ("chi", "C1"), ("K", "C2"), ("g", "C3"), ("At", "C4")):
        ax.semilogy(t, [r["first"][name] for r in d], "-", color=c, label=f"odd {name}")
    ax.semilogy(t, [r["leak"]["d"] for r in d], "k--", label="leak (odd TT)")
    ax.set_ylabel("first order: relative difference")
    ax.legend(fontsize=6, ncol=2)
    ax = axs[1, 2]
    for q in ("Q4", "Q8"):
        ax.semilogy(t, [r["gauge"][q]["total"]/r["gauge"][q]["x_meas"] for r in d], "-",
                    color=col[q], label=f"gauge terms/X, {lab[q]}")
        ax.semilogy(t, [r["gauge"][q]["total_pred"]/r["even"][q]["rms_pred"] for r in d], "k:",
                    lw=1.0)
        ax.semilogy(t, [r["gauge"][q]["poisson"]["d"] for r in d], "--", color=col[q],
                    label="$d$ of X(Poisson)")
    ax.set_ylabel("map to the Poisson gauge")
    ax.legend(fontsize=6)
    for ax in axs.ravel():
        ax.set_xlabel("$t$ [$1/H_*$]")
    fig.tight_layout()
    fig.savefig(os.path.join(out, f"fig_tt2_{tag}_time.png"), dpi=140)
    plt.close(fig)

    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.5))
    for i, ax in enumerate(axs):
        m, p = z["meas"][i].ravel(), z["pred"][i].ravel()
        lo4 = np.tile(z["n2"] <= 16, 2)
        for msk, c, l in ((~lo4, "C1", lab["Q8"]), (lo4, "C0", lab["Q4"])):
            ax.plot(p.real[msk], m.real[msk], ".", ms=1.5, color=c, label=l + ", Re")
            ax.plot(p.imag[msk], m.imag[msk], ".", ms=1.5, color=c, alpha=0.4)
        lim = np.abs(p).max()*1.05
        ax.plot([-lim, lim], [-lim, lim], "k-", lw=0.4)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_title(f"$t={z['times'][i]:.2f}$", fontsize=9)
        ax.set_xlabel("reference: even TT coefficient")
        ax.set_ylabel("run")
    axs[0].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(out, f"fig_tt2_{tag}_scatter.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.2, 3.8))
    n = len(d)
    for i, c in zip((n//4, n//2, n - 1), ("C0", "C1", "C3")):
        s = d[i]["shells"]
        k = np.sqrt(np.array(s["n2"]))
        ax.loglog(k, s["meas"], "o", ms=2.5, color=c, label=f"run, $t={d[i]['time']:.2f}$")
        ax.loglog(k, s["pred"], "-", lw=0.8, color=c)
    ax.axhspan(res["r10"], 10.0*res["r10"], color="0.85", label="Track E's estimate R10")
    ax.set_xlabel("$|n|$")
    ax.set_ylabel(r"$\Delta_{tt}$ of the even part (lines: reference)")
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(out, f"fig_tt2_{tag}_shells.png"), dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
