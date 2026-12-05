"""Tests Q0, Q2, Q3, Q4, Q5 (odd parts), Q6 of JOURNAL-kick-order2.md, entry 6: runs with
<scalar_field> noise_kick_consistent = true against the runs without it.

    python3 k2_option.py <U32TO dir> <dir of K0M> <dir of N0P CKP CKM [SKP SKM]> <dir of SP SM> <out>

Q0: sha256 of the dumps of N0P (new executable, option absent) against U32TO's.
Q2, Q3, Q4: pairs (CKP, CKM) and (U32TO, K0M): odd and even TT coefficients of gt_ij,
even part of K and of chi (box mean removed), even part of M.
Q5, Q6: pairs (SKP, SKM) and (SP, SM): odd parts of phi and K, even part of phi.
"""
import glob
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, HERE)

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import figstyle as fs          # noqa: E402
import k2_tensor as kt                    # noqa: E402


def load(rundir, tmax=6.1):
    out = {}
    for f in sorted(glob.glob(os.path.join(rundir, "*.sf.?????.dump"))):
        d = sf.read_dump(f)
        if d["time"] <= tmax:
            out[d["cycle"]] = d
    return out


def sha(path):
    hh = hashlib.sha256()
    with open(path, "rb") as fp:
        for blk in iter(lambda: fp.read(1 << 20), b""):
            hh.update(blk)
    return hh.hexdigest()


def rel(a, b):
    return float(np.sqrt((np.abs(a - b)**2).sum()/max((np.abs(b)**2).sum(), 1e-300)))


def demean(x):
    return x - x.mean()


def main():
    u32to, k0dir, kdir, sdir, out = sys.argv[1:6]
    os.makedirs(out, exist_ok=True)
    fs.use_style()
    import matplotlib.pyplot as plt
    res = {}

    # Q0
    q0 = []
    for f in sorted(glob.glob(os.path.join(kdir, "N0P", "*.sf.?????.dump"))):
        g = os.path.join(u32to, os.path.basename(f))
        q0.append(dict(file=os.path.basename(f), same=bool(os.path.exists(g)
                                                           and sha(f) == sha(g))))
    res["Q0"] = dict(files=len(q0), identical=sum(x["same"] for x in q0),
                     differ=[x["file"] for x in q0 if not x["same"]])
    print("Q0: %d of %d dumps of N0P have the bytes of U32TO; differ: %s" % (
        res["Q0"]["identical"], res["Q0"]["files"], res["Q0"]["differ"]))

    # Q2, Q3, Q4
    pairs = {"off": (load(u32to), load(os.path.join(k0dir, "K0M"))),
             "on": (load(os.path.join(kdir, "CKP")), load(os.path.join(kdir, "CKM")))}
    cycles = sorted(set.intersection(*[set(d) for p in pairs.values() for d in p]))
    n64, _ = sf.mode_set(64)
    # the slice's residual propagated without source (reference), to split what the
    # option leaves into the slice's part and a remainder of the kicks
    from nrpic import sf_kick2 as k2
    t_out = [pairs["off"][0][c]["time"] for c in cycles]
    t_nodes, _ = kt.nodes(t_out, 0.01)
    v, dv = sf.potential("inflection", lam=kt.DECK["lam"], vev=kt.DECK["vev"])
    tf = k2.TensorField(v, dv, kt.DECK["phi0"], kt.DECK["pi0"], kt.MODES, kt.DECK["seed"],
                        kt.DECK["nroot"], kt.DECK["length"], kt.DECK["nmax2"], t_nodes)
    pslice = k2.predict_momentum(tf, t_out, kicks=False)
    rows = []
    for c in cycles:
        row = dict(cycle=int(c), time=pairs["off"][0][c]["time"])
        ev = {}
        for key, (dp, dm) in pairs.items():
            gp, _, mp = kt.dump_fields(dp[c])
            gm, _, mm = kt.dump_fields(dm[c])
            ge = 0.5*(gp + gm)
            for comp in (0, 3, 5):
                ge[comp] -= 1.0
            go = 0.5*(gp - gm)
            te = st.tt_modes(ge, n64)
            to = st.tt_modes(go, n64)
            fp_, fm_ = dp[c]["fields"], dm[c]["fields"]
            ev[key] = dict(tte=np.concatenate([te["c_plus"], te["c_cross"]]),
                           tto=np.concatenate([to["c_plus"], to["c_cross"]]),
                           ke=demean(0.5*(fp_["K"] + fm_["K"])),
                           ce=demean(0.5*(fp_["chi"] + fm_["chi"]))/fp_["chi"].mean(),
                           me=0.5*(mp + mm))
        # kick part with and without the option: (M - slice part); their correlation and
        # ratio say how much of the kick's residual the option leaves
        ms = pslice[row["time"]]["M"]
        kon, koff = ev["on"]["me"] - ms, ev["off"]["me"] - ms
        cmpk = k2.compare(kon, koff)
        row["kick_left_corr"], row["kick_left_ratio"] = cmpk["corr"], cmpk["ratio"]
        row["rel_tt_odd"] = rel(ev["on"]["tto"], ev["off"]["tto"])
        row["rel_tt_even"] = rel(ev["on"]["tte"], ev["off"]["tte"])
        row["rel_K_even"] = rel(ev["on"]["ke"], ev["off"]["ke"])
        row["rel_chi_even"] = rel(ev["on"]["ce"], ev["off"]["ce"])
        for key in ("on", "off"):
            row["rms_M_" + key] = float(np.sqrt((ev[key]["me"]**2).sum(axis=0).mean()))
            row["rms_K_even_" + key] = float(np.sqrt((ev[key]["ke"]**2).mean()))
            row["rms_chi_even_" + key] = float(np.sqrt((ev[key]["ce"]**2).mean()))
            row["tt_even_" + key] = float(np.sqrt((np.abs(ev[key]["tte"])**2).sum()))
        rows.append(row)
    res["tensor"] = rows
    print("  time   M off      M on       ratio    TT odd rel  TT even rel  K even rel"
          "  chi even rel  rms K even off/on        rms chi even off/on")
    for r in rows:
        print("   kick part left by the option: t %.3f ratio %.4f correlation %+.4f" % (
            r["time"], r["kick_left_ratio"], r["kick_left_corr"]))
    for r in rows:
        print("%6.3f  %.3e  %.3e  %.2e  %.2e    %.2e     %.3f       %.3f      "
              "%.2e %.2e  %.2e %.2e" % (
                  r["time"], r["rms_M_off"], r["rms_M_on"], r["rms_M_on"]/r["rms_M_off"],
                  r["rel_tt_odd"], r["rel_tt_even"], r["rel_K_even"], r["rel_chi_even"],
                  r["rms_K_even_off"], r["rms_K_even_on"], r["rms_chi_even_off"],
                  r["rms_chi_even_on"]))

    # Q5 (odd parts), Q6: the scalar pairs, if they exist
    srows = []
    if os.path.isdir(os.path.join(kdir, "SKP")):
        sp = {"off": (load(os.path.join(sdir, "SP")), load(os.path.join(sdir, "SM"))),
              "on": (load(os.path.join(kdir, "SKP")), load(os.path.join(kdir, "SKM")))}
        cyc = sorted(set.intersection(*[set(d) for p in sp.values() for d in p]))
        for c in cyc[::2]:
            row = dict(cycle=int(c), time=sp["off"][0][c]["time"])
            ev = {}
            for key, (dp, dm) in sp.items():
                fp_, fm_ = dp[c]["fields"], dm[c]["fields"]
                ev[key] = {v + s: 0.5*(fp_[v] + sg*fm_[v])
                           for v in ("phi", "K", "chi", "Pi")
                           for s, sg in (("e", 1.0), ("o", -1.0))}
                _, _, mp = kt.dump_fields(dp[c])
                _, _, mm = kt.dump_fields(dm[c])
                row["rms_M_even_" + key] = float(np.sqrt(((0.5*(mp + mm))**2).sum(axis=0)
                                                         .mean()))
            for v in ("phi", "K"):
                row["rel_%s_odd" % v] = rel(ev["on"][v + "o"], ev["off"][v + "o"])
            for v in ("phi", "K", "chi"):
                row["rel_%s_even" % v] = rel(demean(ev["on"][v + "e"]),
                                             demean(ev["off"][v + "e"]))
                row["rms_%s_even_off" % v] = float(np.sqrt((demean(ev["off"][v + "e"])**2)
                                                           .mean()))
            srows.append(row)
        print("scalar pair:  time  M even off  M even on   phi odd rel  K odd rel   phi even"
              " rel  K even rel  chi even rel")
        for r in srows:
            print("            %6.3f  %.3e   %.3e   %.2e     %.2e    %.3e   %.3e   %.3e" % (
                r["time"], r["rms_M_even_off"], r["rms_M_even_on"], r["rel_phi_odd"],
                r["rel_K_odd"], r["rel_phi_even"], r["rel_K_even"], r["rel_chi_even"]))
    res["scalar"] = srows
    with open(os.path.join(out, "k2_option.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    t = np.array([r["time"] for r in rows])
    fig, axs = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH*1.5, 3.4))
    ax = axs[0]
    ax.semilogy(t, [r["rms_M_off"] for r in rows], "o-", color="k", label="without the option")
    ax.semilogy(t, [r["rms_M_on"] for r in rows], "s-", color=fs.PAL["blue"],
                label="noise_kick_consistent")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms $M_a$, tensor only")
    ax.legend(fontsize=7)
    ax = axs[1]
    ax.semilogy(t[1:], [r["rel_tt_odd"] for r in rows[1:]], "o-", color=fs.PAL["blue"],
                label="TT of gt, odd (first order)")
    ax.semilogy(t[1:], [r["rel_tt_even"] for r in rows[1:]], "s-", color=fs.PAL["red"],
                label="TT of gt, even (second order)")
    ax.semilogy(t[1:], [r["rel_K_even"] for r in rows[1:]], "^-", color=fs.PAL["green"],
                label=r"$K - \langle K\rangle$, even")
    ax.semilogy(t[1:], [r["rel_chi_even"] for r in rows[1:]], "v-", color=fs.PAL["yellow"],
                label=r"$\chi/\langle\chi\rangle$, even")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel("rel. rms change by the option")
    ax.legend(fontsize=7)
    ax = axs[2]
    if srows:
        ts = np.array([r["time"] for r in srows])
        ax.semilogy(ts, [r["rms_M_even_off"] for r in srows], "o-", color="k",
                    label="scalar pair, without")
        ax.semilogy(ts, [r["rms_M_even_on"] for r in srows], "s-", color=fs.PAL["blue"],
                    label="scalar pair, with the option")
        ax.set_ylabel(r"rms even $M_a$, scalar only")
        ax.legend(fontsize=7)
    ax.set_xlabel(r"$t$")
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_k2_option"))
    plt.close(fig)


if __name__ == "__main__":
    main()
