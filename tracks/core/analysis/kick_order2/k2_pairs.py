"""Pairs of tensor-only runs with noise_tensor_scale = +1 and -1 (predictions P4 and P8 of
JOURNAL-kick-order2.md): the even (second-order) part of the transverse-traceless field
with and without the Z4c constraint damping, and the even part of the Hamiltonian
diagnostic against the reference.

    python3 k2_pairs.py <U32TO directory> <directory of k2_runs.py> <out directory>

Pairs: (U32TO, K0M) with damp_kappa1 = 0 and (K1P, K1M) with damp_kappa1 = 1.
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
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402
from nrpic import figstyle as fs          # noqa: E402
import k2_tensor as kt                    # noqa: E402

TMAX = 6.1


def load(rundir):
    out = {}
    for f in sorted(glob.glob(os.path.join(rundir, "*.sf.?????.dump"))):
        d = sf.read_dump(f)
        if d["time"] <= TMAX:
            out[d["cycle"]] = d
    return out


def tt_coeff(fields, n):
    r = st.tt_modes(fields, n)
    return np.concatenate([r["c_plus"], r["c_cross"]]), r


def main():
    u32to, runs, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    fs.use_style()
    import matplotlib.pyplot as plt
    pairs = {"k0": (load(u32to), load(os.path.join(runs, "K0M"))),
             "k1": (load(os.path.join(runs, "K1P")), load(os.path.join(runs, "K1M")))}
    cycles = sorted(set(pairs["k0"][0]) & set(pairs["k0"][1]) & set(pairs["k1"][0])
                    & set(pairs["k1"][1]))
    n64, _ = sf.mode_set(64)
    n225, _ = sf.mode_set(225)
    h = kt.DECK["length"]/kt.DECK["nroot"]

    # reference H (and M) of the member without damping, at the dump times
    t_out = [pairs["k0"][0][c]["time"] for c in cycles]
    t_nodes, _ = kt.nodes(t_out, 0.01)
    v, dv = sf.potential("inflection", lam=kt.DECK["lam"], vev=kt.DECK["vev"])
    tf = k2.TensorField(v, dv, kt.DECK["phi0"], kt.DECK["pi0"], kt.MODES, kt.DECK["seed"],
                        kt.DECK["nroot"], kt.DECK["length"], kt.DECK["nmax2"], t_nodes)
    pred = k2.predict_momentum(tf, t_out)

    rows = []
    for c in cycles:
        row = dict(cycle=int(c), time=pairs["k0"][0][c]["time"])
        ev = {}
        for key, (dp, dm) in pairs.items():
            gp, ap, mp = kt.dump_fields(dp[c])
            gm, am, mm = kt.dump_fields(dm[c])
            ge = 0.5*(gp + gm)
            for comp in (0, 3, 5):
                ge[comp] -= 1.0
            go = 0.5*(gp - gm)
            ce, re_ = tt_coeff(ge, n64)
            ce2, _ = tt_coeff(ge, n225)
            co, _ = tt_coeff(go, n64)
            ae, _ = tt_coeff(0.5*(ap + am), n64)
            ev[key] = dict(ce=ce, ce2=ce2, ae=ae, m_even=0.5*(mp + mm), m_odd=0.5*(mp - mm),
                           h_even=0.5*(dp[c]["fields"]["H"] + dm[c]["fields"]["H"]))
            row[f"tt_even_rms_{key}"] = float(np.sqrt((np.abs(ce)**2).sum()))
            row[f"tt_odd_rms_{key}"] = float(np.sqrt((np.abs(co)**2).sum()))
            row[f"even_rest_frac_{key}"] = float(re_["rest"].sum()/max(re_["total"].sum(),
                                                                       1e-300))
            row[f"M_even_rms_{key}"] = float(np.sqrt((ev[key]["m_even"]**2).sum(axis=0).mean()))
            row[f"M_odd_rms_{key}"] = float(np.sqrt((ev[key]["m_odd"]**2).sum(axis=0).mean()))
            row[f"H_even_rms_{key}"] = float(np.sqrt((ev[key]["h_even"]**2).mean()))
        for name, k in (("tt64", "ce"), ("tt225", "ce2"), ("att64", "ae")):
            a, b = ev["k1"][k], ev["k0"][k]
            row[f"rel_{name}"] = float(np.sqrt((np.abs(a - b)**2).sum()/(np.abs(b)**2).sum()))
        row["M_ratio_k1_k0"] = row["M_even_rms_k1"]/row["M_even_rms_k0"]
        row["M_rel_k1_k0"] = k2.compare(ev["k1"]["m_even"], ev["k0"]["m_even"])["rel"]
        # P8: even H of the pair without damping against the reference
        p = pred[row["time"]]
        cmp_h = k2.compare(p["H"], ev["k0"]["h_even"])
        row["H_corr"], row["H_ratio"], row["H_rel"] = cmp_h["corr"], cmp_h["ratio"], cmp_h["rel"]
        row["H_pred_rms"] = float(np.sqrt((p["H"]**2).mean()))
        # the same with the box means removed (added after the first run, core-20261202-
        # 061334-e67d32b: the even part of the diagnostic is dominated by the uniform
        # violation of the homogeneous background, 2e-7, which is not second order in the
        # tensor amplitude and has no gradient)
        he = ev["k0"]["h_even"] - ev["k0"]["h_even"].mean()
        hp_ = p["H"] - p["H"].mean()
        cmp_h0 = k2.compare(hp_, he)
        row["H0_corr"], row["H0_ratio"], row["H0_rel"] = (cmp_h0["corr"], cmp_h0["ratio"],
                                                          cmp_h0["rel"])
        row["H0_meas_rms"] = float(np.sqrt((he**2).mean()))
        row["H_even_mean"] = float(ev["k0"]["h_even"].mean())
        cmp_m = k2.compare(p["M"], ev["k0"]["m_even"])
        row["Meven_corr"], row["Meven_ratio"], row["Meven_rel"] = (
            cmp_m["corr"], cmp_m["ratio"], cmp_m["rel"])
        rows.append(row)
    with open(os.path.join(out, "k2_pairs.json"), "w") as fp:
        json.dump(dict(rows=rows, h=h), fp, indent=1)

    print("  time  TTeven(k0)  TTodd(k0)  rel TT64   rel TT225  rel AtTT   M k1/k0  rel M   |"
          " H even: meas  pred  corr  ratio | M even vs ref: corr ratio rel")
    for r in rows:
        print("   H even without its mean: t %.3f mean %.3e rms %.3e corr %.4f ratio %.4f"
              " rel %.3f" % (r["time"], r["H_even_mean"], r["H0_meas_rms"], r["H0_corr"],
                             r["H0_ratio"], r["H0_rel"]))
    for r in rows:
        print("%6.3f  %.3e  %.3e  %.2e  %.2e  %.2e  %7.3f  %.3f | %.3e %.3e %6.3f %6.3f |"
              " %.5f %.4f %.4f" % (
                  r["time"], r["tt_even_rms_k0"], r["tt_odd_rms_k0"], r["rel_tt64"],
                  r["rel_tt225"], r["rel_att64"], r["M_ratio_k1_k0"], r["M_rel_k1_k0"],
                  r["H_even_rms_k0"], r["H_pred_rms"], r["H_corr"], r["H_ratio"],
                  r["Meven_corr"], r["Meven_ratio"], r["Meven_rel"]))

    t = np.array([r["time"] for r in rows])
    fig, axs = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH*1.5, 3.4))
    ax = axs[0]
    ax.semilogy(t, [r["rel_tt64"] for r in rows], "o-", color=fs.PAL["blue"],
                label=r"even TT part of $\tilde\gamma_{ij}$, $|n|^2 \leq 64$")
    ax.semilogy(t, [r["rel_tt225"] for r in rows], "s--", color=fs.PAL["green"],
                label=r"the same, $|n|^2 \leq 225$")
    ax.semilogy(t, [r["M_rel_k1_k0"] for r in rows], "^-", color=fs.PAL["red"],
                label=r"$M_a$ (even part)")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms difference, $\kappa_1 = 1$ against $\kappa_1 = 0$, over rms")
    ax.legend(fontsize=7)
    ax = axs[1]
    ax.semilogy(t, [r["tt_odd_rms_k0"] for r in rows], "-", color="k",
                label="odd (first order)")
    ax.semilogy(t, [r["tt_even_rms_k0"] for r in rows], "o-", color=fs.PAL["blue"],
                label=r"even (second order), $\kappa_1 = 0$")
    ax.semilogy(t, [r["tt_even_rms_k1"] for r in rows], "x", color=fs.PAL["red"],
                label=r"even, $\kappa_1 = 1$")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"TT amplitude of $\tilde\gamma_{ij} - \delta_{ij}$, $|n|^2 \leq 64$")
    ax.legend(fontsize=7)
    ax = axs[2]
    ax.semilogy(t, [r["H_even_rms_k0"] for r in rows], "x", color="grey",
                label="even part of the diagnostic")
    ax.semilogy(t, [r["H0_meas_rms"] for r in rows], "o", color="k",
                label="the same without its box mean")
    ax.semilogy(t, [r["H_pred_rms"] for r in rows], "-", color=fs.PAL["blue"],
                label="derivation")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"rms $H$ (second order)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_k2_pairs"))
    plt.close(fig)


if __name__ == "__main__":
    main()
