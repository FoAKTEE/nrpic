#!/usr/bin/env python3
"""The test that decides release core-v0.12 (decision 0067 item 2; prediction K3R,
tracks/core/JOURNAL.md, batch 57, 06:18Z): clause K3c of the card check q0145 failed as
written (per-shell Q error, card minus processor, up to 2.66e-4 against 1e-6 at the top
shells). A second processor run K3R, changed only at rounding (time/cfl_number changed by
1e-12 relative), measures the processor build's own rounding spread per shell.

  k3r_judge.py OUT --card CARD_CASE --cpu K3P2_CASE --rnd K3R_CASE --mf MF_DIR

CARD_CASE  k3_dq64 of q0145 (run core-20261202-042915-2bbc068)
K3P2_CASE  k3_dq64 of core-20261202-054234-383dbc3 (processor, dumps at t = 0, 1.5217)
K3R_CASE   k3_dq64 of the rounding run (processor, cfl 0.25 (1 + 1e-12))
MF_DIR     tracks/core/analysis/multi_field of a checkout holding the branch's readers

Quantities at the second dump, per field I and shell s (fixed in prediction K3R):
  e_X     per-shell Q error of run X against the lockstep (mf_card.q_reading)
  dC      |e_C - e_P|   (the number of the failed clause)
  dR      |e_R - e_P|   (the processor's own rounding spread)
  dCR     |e_C - e_R|
  D_s     rms over the modes of shell s of |Q_C - Q_P|, over the rms of |Q_P| over the modes
          of all shells (per mode both)
Rule (0067 item 2): (a) if [1] dR >= dC/3 in every shell and field with dC > 1e-6, and [2]
D_s < 1e-8 in every shell and field; otherwise (b).
Writes OUT/k3r.json and OUT/fig_k3r.png.
"""
import argparse
import json
import os
import sys

import numpy as np

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_multi-field/examples"
BOUND, THIRD, DBOUND = 1e-6, 1.0/3.0, 1e-8


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--card", required=True)
    p.add_argument("--cpu", required=True)
    p.add_argument("--rnd", required=True)
    p.add_argument("--mf", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sys.path.insert(0, a.mf)
    import mf_card                                   # noqa: E402
    import mf_read as mr                             # noqa: E402
    from mf_read import sf, sm, plt                  # noqa: E402

    def first_two(src, name):
        dst = os.path.join(a.out, name)
        os.makedirs(dst, exist_ok=True)
        for i in (0, 1):
            for ext in ("dump", "modes"):
                nm = f"mfdq.sf.{i:05d}.{ext}"
                if not os.path.exists(os.path.join(dst, nm)):
                    os.symlink(os.path.join(src, nm), os.path.join(dst, nm))
        return dst

    dirs = {"C": first_two(a.card, "card"), "P": first_two(a.cpu, "cpu_k3p2"),
            "R": first_two(a.rnd, "cpu_k3r")}
    m256 = os.path.join(EX, "mf_dq_modes_n256.txt")
    nroot, nmax2 = 64, 256

    # e per shell, the branch's reader unchanged
    qr = {k: mf_card.q_reading(d, nroot, nmax2, m256) for k, d in dirs.items()}
    kk = np.array(qr["P"]["kk"])

    # Q_I per mode at the second dump, as mf_card.q_reading builds it
    n, n2 = sf.mode_set(nmax2)
    n2s, _, _ = sm.read_mode_file(m256)
    n2s = n2s[n2s <= nmax2]
    sidx = mr.shell_index(n2, n2s)
    nsh = len(n2s)
    kap = mr.first_symbol(2.0*np.pi*n/nroot)
    khat = kap/np.linalg.norm(kap, axis=1)[:, None]
    pairs = (("gxx", 0, 0), ("gxy", 0, 1), ("gxz", 0, 2), ("gyy", 1, 1), ("gyz", 1, 2),
             ("gzz", 2, 2))
    alpha = sm.amplitudes(20261115, n, 2)
    kgrid = np.sqrt(n2s.astype(float))

    def qmodes(d):
        f = mr.dumps(d, "mfdq")[1]
        head, _, ul, _, _ = sm.read_modes(f.replace(".dump", ".modes"))
        dump = sf.read_dump(f)
        fl = dump["fields"]
        psi = mr.coef(fl["chi"], n)/(2.0*fl["chi"].mean())
        for name, i, j in pairs:
            psi += 0.25*(1.0 if i == j else 2.0)*khat[:, i]*khat[:, j]*mr.coef(fl[name], n)
        w = sm.window(kgrid, head["a"], head["H"], head["eps1"], head["eps2"])[0]
        q, lin = [], []
        for fi, name in enumerate(("phi", "phi2")):
            q.append(mr.coef(fl[name], n) + head["Pi_b"][fi]/head["H"]*psi)
            lin.append(mr.NORM*np.einsum("qa,aq->q", (w[:, None, None]*ul)[sidx, fi, :],
                                         alpha))
        return dict(time=dump["time"], lockstep=head["lockstep"], q=q, lin=lin, fields=fl)

    Q = {k: qmodes(d) for k, d in dirs.items()}

    def shell_rms(x):
        return np.array([np.sqrt(np.mean(np.abs(x[sidx == s])**2)) for s in range(nsh)])

    def realspace(x, y, v):
        return float(np.std(Q[x]["fields"][v] - Q[y]["fields"][v])/np.std(Q[y]["fields"][v]))

    res = dict(inputs=vars(a), n_shells=nsh, n_modes=int(len(n2)),
               times={k: [float(t) for t in qr[k]["times"]] for k in qr},
               dump_time_2={k: float(Q[k]["time"]) for k in Q},
               fields_realspace={pair: {v: realspace(pair[0], pair[1], v)
                                        for v in ("phi", "phi2")}
                                 for pair in ("CP", "RP", "CR")},
               per_field=[])
    cond1_all, cond2_all = True, True
    for fi in range(2):
        eC, eP, eR = (np.array(qr[k]["shell"][fi]) for k in "CPR")
        dC, dR, dCR = np.abs(eC - eP), np.abs(eR - eP), np.abs(eC - eR)
        qC, qP, qR = Q["C"]["q"][fi], Q["P"]["q"][fi], Q["R"]["q"][fi]
        lin = Q["P"]["lin"][fi]
        rms_all = float(np.sqrt(np.mean(np.abs(qP)**2)))
        D_CP = shell_rms(qC - qP)/rms_all
        D_RP = shell_rms(qR - qP)/rms_all
        D_CR = shell_rms(qC - qR)/rms_all
        lin_all = float(np.sqrt(np.mean(np.abs(lin)**2)))
        D_alt = dC*shell_rms(lin)/lin_all            # the other reading, recorded
        over = dC > BOUND
        ratio = np.where(dC > 0, dR/np.where(dC > 0, dC, 1.0), np.inf)
        bad1 = over & (dR < THIRD*dC)
        bad2 = D_CP >= DBOUND
        c1 = bool(not bad1.any())
        c2 = bool(not bad2.any())
        cond1_all &= c1
        cond2_all &= c2
        res["per_field"].append(dict(
            field=fi + 1, rms_all_Q=rms_all, n_over=int(over.sum()),
            first_n_over=float(kk[over].min()) if over.any() else None,
            dC_max=float(dC.max()), dR_max=float(dR.max()), dCR_max=float(dCR.max()),
            dR_over_dC_over={"min": float(ratio[over].min()) if over.any() else None,
                             "median": float(np.median(ratio[over])) if over.any() else None,
                             "max": float(ratio[over].max()) if over.any() else None},
            n_over_below_third=int(bad1.sum()),
            shells_below_third=[dict(n=float(kk[s]), nmodes=int((sidx == s).sum()),
                                     dC=float(dC[s]), dR=float(dR[s]),
                                     ratio=float(ratio[s]))
                                for s in np.where(bad1)[0]],
            cond1=c1,
            D_CP_max=float(D_CP.max()), D_CP_max_n=float(kk[int(np.argmax(D_CP))]),
            D_CP_max_over=float(D_CP[over].max()) if over.any() else None,
            D_CP_median=float(np.median(D_CP)),
            D_RP_max=float(D_RP.max()), D_RP_median=float(np.median(D_RP)),
            D_CR_max=float(D_CR.max()),
            D_alt_max=float(D_alt.max()),
            n_D_CP_over=int(bad2.sum()), cond2=c2,
            per_shell=dict(n=kk.tolist(), eC=eC.tolist(), eP=eP.tolist(), eR=eR.tolist(),
                           D_CP=D_CP.tolist(), D_RP=D_RP.tolist())))
    res["cond1"] = bool(cond1_all)
    res["cond2"] = bool(cond2_all)
    res["outcome"] = "a" if (cond1_all and cond2_all) else "b"
    with open(os.path.join(a.out, "k3r.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    # figure: top, the three differences against |n| per field; bottom, the two conditions
    fig, ax = plt.subplots(2, 2, figsize=(9.0, 6.6), constrained_layout=True)
    for fi in range(2):
        r = res["per_field"][fi]["per_shell"]
        eC, eP, eR = (np.array(r[k]) for k in ("eC", "eP", "eR"))
        dC, dR, dCR = np.abs(eC - eP), np.abs(eR - eP), np.abs(eC - eR)
        a0 = ax[0, fi]
        a0.loglog(kk, np.maximum(dC, 1e-17), "o", ms=3, mfc="none", color="C0",
                  label="card $-$ processor (K3P2)")
        a0.loglog(kk, np.maximum(dR, 1e-17), "s", ms=3, mfc="none", color="C1",
                  label="processor K3R $-$ K3P2 (step $\\times(1+10^{-12})$)")
        a0.loglog(kk, np.maximum(dCR, 1e-17), "x", ms=3, color="C2",
                  label="card $-$ processor K3R")
        a0.axhline(BOUND, color="k", lw=0.8, ls="--", label="bound of K3c, $10^{-6}$")
        a0.set_xlabel(r"$|n|$")
        a0.set_ylabel(rf"$|\Delta e_{{Q_{fi + 1}}}|$ per shell, $t = 1.5217$")
        a0.legend(fontsize=6, loc="upper left")
        a1 = ax[1, 0]
        over = dC > BOUND
        a1.semilogy(kk[over], (dR/np.where(dC > 0, dC, 1.0))[over],
                    "o" if fi == 0 else "s", ms=3, mfc="none", color=f"C{fi}",
                    label=rf"$Q_{fi + 1}$, shells with card $-$ processor $>10^{{-6}}$")
        a2 = ax[1, 1]
        a2.loglog(kk, np.array(r["D_CP"]), "o" if fi == 0 else "s", ms=3, mfc="none",
                  color=f"C{fi}", label=rf"$D_s$ card $-$ processor, $Q_{fi + 1}$")
        a2.loglog(kk, np.array(r["D_RP"]), "." , ms=3, color=f"C{fi + 2}",
                  label=rf"$D_s$ K3R $-$ K3P2, $Q_{fi + 1}$")
    ax[1, 0].axhline(THIRD, color="k", lw=0.8, ls="--", label="1/3 (rule [1])")
    ax[1, 0].set_xlabel(r"$|n|$")
    ax[1, 0].set_ylabel(r"$|e_R-e_P|\,/\,|e_C-e_P|$")
    ax[1, 0].legend(fontsize=6)
    ax[1, 1].axhline(DBOUND, color="k", lw=0.8, ls="--", label=r"$10^{-8}$ (rule [2])")
    ax[1, 1].set_xlabel(r"$|n|$")
    ax[1, 1].set_ylabel(r"$D_s$: shell rms of $\Delta Q$ / rms of $Q$ over all shells")
    ax[1, 1].legend(fontsize=6)
    mr.save(fig, a.out, "fig_k3r")
    print(json.dumps({k: v for k, v in res.items() if k != "per_field"}, indent=1))
    for r in res["per_field"]:
        print(json.dumps({k: v for k, v in r.items() if k != "per_shell"}, indent=1))


if __name__ == "__main__":
    main()
