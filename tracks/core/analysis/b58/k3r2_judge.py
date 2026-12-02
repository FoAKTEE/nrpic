#!/usr/bin/env python3
"""The second test that decides release core-v0.12 (decision 0068 item 3; prediction K3R2,
tracks/core/JOURNAL.md, batch 58, 06:49Z). Clause K3c of the card check q0145 failed as
written; the first rule of decision 0067 item 2 gave (b) and was ill-posed (0068 item 2).
A second rounding realisation K3R2 (time/cfl_number = 0.25 (1 - 1e-12), the other way from
K3R) and four criteria fixed before the run decide.

  k3r2_judge.py OUT --card CARD_CASE --cpu K3P2_CASE --rnd K3R_CASE --rnd2 K3R2_CASE --mf MF_DIR

CARD_CASE  k3_dq64 of q0145 (run core-20261202-042915-2bbc068)
K3P2_CASE  k3_dq64 of core-20261202-054234-383dbc3 (processor, cfl 0.25)
K3R_CASE   k3_dq64 of core-20261202-061856-69947f5 (processor, cfl 0.25 (1 + 1e-12))
K3R2_CASE  k3_dq64 of the second realisation (processor, cfl 0.25 (1 - 1e-12))
MF_DIR     tracks/core/analysis/multi_field of a checkout holding the branch's readers

Per field I = 1, 2 and shell s (all shells of the mode file up to nmax2 = 256), at the
second dump, with e_X the per-shell Q error of run X against the lockstep
(mf_card.q_reading, the reader of clause K3c, unchanged):
  dC  = e_C - e_P      dR = e_R - e_P      dR' = e_R2 - e_P
Criteria of decision 0068 item 3, exactly as written, for each field:
  (i)   median |dC| <= 3 median |dR'|
  (ii)  max |dC| <= 3 max(max |dR|, max |dR'|)
  (iii) card minus processor per mode below 1e-8 of the rms over all shells; evaluated in two
        readings, both required: (a) D_s = rms over the modes of shell s of |Q_C - Q_P| over
        the rms of |Q_P| over all modes (the reading of 0067's rule [2] and of 0068 item 1),
        max over s; (b) the largest single mode |Q_C - Q_P| over the same rms
  (iv)  max |dC| over the shells with |n| <= 6 below 1e-7
Release proceeds if all four hold for both fields. Writes OUT/k3r2.json, OUT/fig_k3r2.png.
"""
import argparse
import json
import os
import sys

import numpy as np

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_multi-field/examples"
DBOUND, NLOW, LOWBOUND, FACTOR = 1e-8, 6.0, 1e-7, 3.0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--card", required=True)
    p.add_argument("--cpu", required=True)
    p.add_argument("--rnd", required=True)
    p.add_argument("--rnd2", required=True)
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
            "R": first_two(a.rnd, "cpu_k3r"), "R2": first_two(a.rnd2, "cpu_k3r2")}
    m256 = os.path.join(EX, "mf_dq_modes_n256.txt")
    nroot, nmax2 = 64, 256

    qr = {k: mf_card.q_reading(d, nroot, nmax2, m256) for k, d in dirs.items()}
    kk = np.array(qr["P"]["kk"])

    # Q_I per mode at the second dump, as mf_card.q_reading builds it (as in k3r_judge.py)
    n, n2 = sf.mode_set(nmax2)
    n2s, _, _ = sm.read_mode_file(m256)
    n2s = n2s[n2s <= nmax2]
    sidx = mr.shell_index(n2, n2s)
    nsh = len(n2s)
    kap = mr.first_symbol(2.0*np.pi*n/nroot)
    khat = kap/np.linalg.norm(kap, axis=1)[:, None]
    pairs = (("gxx", 0, 0), ("gxy", 0, 1), ("gxz", 0, 2), ("gyy", 1, 1), ("gyz", 1, 2),
             ("gzz", 2, 2))
    kgrid = np.sqrt(n2s.astype(float))

    def qmodes(d):
        f = mr.dumps(d, "mfdq")[1]
        head, _, _, _, _ = sm.read_modes(f.replace(".dump", ".modes"))
        dump = sf.read_dump(f)
        fl = dump["fields"]
        psi = mr.coef(fl["chi"], n)/(2.0*fl["chi"].mean())
        for name, i, j in pairs:
            psi += 0.25*(1.0 if i == j else 2.0)*khat[:, i]*khat[:, j]*mr.coef(fl[name], n)
        q = [mr.coef(fl[name], n) + head["Pi_b"][fi]/head["H"]*psi
             for fi, name in enumerate(("phi", "phi2"))]
        return dict(time=float(dump["time"]), cycle=dump.get("cycle"), q=q)

    Q = {k: qmodes(d) for k, d in dirs.items()}

    def shell_rms(x):
        return np.array([np.sqrt(np.mean(np.abs(x[sidx == s])**2)) for s in range(nsh)])

    res = dict(inputs=vars(a), n_shells=nsh, n_modes=int(len(n2)),
               dump_time_2={k: Q[k]["time"] for k in Q},
               dump_cycle_2={k: (None if Q[k]["cycle"] is None else int(Q[k]["cycle"]))
                             for k in Q},
               per_field=[])
    allhold = True
    low = kk <= NLOW
    for fi in range(2):
        eC, eP, eR, eR2 = (np.array(qr[k]["shell"][fi]) for k in ("C", "P", "R", "R2"))
        dC, dR, dR2 = eC - eP, eR - eP, eR2 - eP
        aC, aR, aR2 = np.abs(dC), np.abs(dR), np.abs(dR2)
        qC, qP = Q["C"]["q"][fi], Q["P"]["q"][fi]
        rms_all = float(np.sqrt(np.mean(np.abs(qP)**2)))
        D_s = shell_rms(qC - qP)/rms_all
        mode_rel = np.abs(qC - qP)/rms_all
        D_R2 = shell_rms(Q["R2"]["q"][fi] - qP)/rms_all
        c1 = bool(np.median(aC) <= FACTOR*np.median(aR2))
        c2 = bool(aC.max() <= FACTOR*max(aR.max(), aR2.max()))
        c3a = bool(D_s.max() < DBOUND)
        c3b = bool(mode_rel.max() < DBOUND)
        c4 = bool(aC[low].max() < LOWBOUND)
        hold = c1 and c2 and c3a and c3b and c4
        allhold &= hold
        res["per_field"].append(dict(
            field=fi + 1, rms_all_Q=rms_all, n_low_shells=int(low.sum()),
            median_abs_dC=float(np.median(aC)), median_abs_dR=float(np.median(aR)),
            median_abs_dR2=float(np.median(aR2)),
            ratio_i=float(np.median(aC)/np.median(aR2)),
            max_abs_dC=float(aC.max()), max_abs_dC_n=float(kk[int(np.argmax(aC))]),
            max_abs_dR=float(aR.max()), max_abs_dR2=float(aR2.max()),
            ratio_ii=float(aC.max()/max(aR.max(), aR2.max())),
            D_s_max=float(D_s.max()), D_s_max_n=float(kk[int(np.argmax(D_s))]),
            mode_rel_max=float(mode_rel.max()),
            mode_rel_max_n=float(np.sqrt(n2[int(np.argmax(mode_rel))])),
            D_R2P_max=float(D_R2.max()),
            max_abs_dC_low=float(aC[low].max()), max_abs_dR2_low=float(aR2[low].max()),
            crit_i=c1, crit_ii=c2, crit_iii_shell_rms=c3a, crit_iii_single_mode=c3b,
            crit_iii=bool(c3a and c3b), crit_iv=c4, all_four=hold,
            per_shell=dict(n=kk.tolist(), dC=dC.tolist(), dR=dR.tolist(), dR2=dR2.tolist(),
                           D_s=D_s.tolist())))
    res["all_four_both_fields"] = bool(allhold)
    res["outcome"] = "release proceeds" if allhold else "held"
    with open(os.path.join(a.out, "k3r2.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    # figure: top row, the three |differences| per shell against |n| with criteria (ii) and
    # (iv); bottom left, cumulative distributions with the medians of criterion (i); bottom
    # right, criterion (iii) in both readings
    fig, ax = plt.subplots(2, 2, figsize=(9.0, 6.8), constrained_layout=True)
    for fi in range(2):
        r = res["per_field"][fi]
        ps = r["per_shell"]
        aC, aR, aR2 = (np.abs(np.array(ps[k])) for k in ("dC", "dR", "dR2"))
        a0 = ax[0, fi]
        a0.loglog(kk, np.maximum(aC, 1e-17), "o", ms=3, mfc="none", color="C0",
                  label=r"$|d_C|$ card $-$ K3P2")
        a0.loglog(kk, np.maximum(aR, 1e-17), "s", ms=3, mfc="none", color="C1",
                  label=r"$|d_R|$ K3R ($\times(1+10^{-12})$) $-$ K3P2")
        a0.loglog(kk, np.maximum(aR2, 1e-17), "^", ms=3, mfc="none", color="C2",
                  label=r"$|d_{R'}|$ K3R2 ($\times(1-10^{-12})$) $-$ K3P2")
        a0.axhline(FACTOR*max(aR.max(), aR2.max()), color="k", lw=0.8, ls="--",
                   label="(ii) bound: 3 max of the processor pair")
        a0.plot([kk.min(), NLOW], [LOWBOUND, LOWBOUND], color="C3", lw=1.0, ls=":",
                label=r"(iv) bound $10^{-7}$ at $|n|\leq 6$")
        a0.set_xlabel(r"$|n|$")
        a0.set_ylabel(rf"per-shell $|\Delta e|$ of $Q_{fi + 1}$, $t = 1.5217$")
        a0.set_title(rf"$Q_{fi + 1}$: (i) {r['crit_i']}, (ii) {r['crit_ii']}, "
                     rf"(iii) {r['crit_iii']}, (iv) {r['crit_iv']}", fontsize=8)
        a0.legend(fontsize=6, loc="lower right")
        a1 = ax[1, 0]
        for arr, col, ls, lab in ((aC, "C0", "-", "card"), (aR, "C1", "--", "K3R"),
                                  (aR2, "C2", ":", "K3R2")):
            s = np.sort(np.maximum(arr, 1e-17))
            a1.semilogx(s, np.arange(1, len(s) + 1)/len(s), color=col, ls=ls,
                        alpha=1.0 if fi == 0 else 0.55,
                        label=rf"$Q_{fi + 1}$ {lab}, median {np.median(arr):.2e}")
        a2 = ax[1, 1]
        a2.loglog(kk, np.array(ps["D_s"]), "o" if fi == 0 else "s", ms=3, mfc="none",
                  color=f"C{fi}", label=rf"$D_s$ (shell rms), $Q_{fi + 1}$; single-mode max "
                  rf"{r['mode_rel_max']:.2e}")
    ax[1, 0].set_xlabel(r"per-shell $|\Delta e|$ (all 214 shells)")
    ax[1, 0].set_ylabel("cumulative fraction of shells")
    ax[1, 0].legend(fontsize=5.5, loc="upper left")
    ax[1, 1].axhline(DBOUND, color="k", lw=0.8, ls="--", label=r"(iii) bound $10^{-8}$")
    ax[1, 1].set_xlabel(r"$|n|$")
    ax[1, 1].set_ylabel(r"$|Q_C-Q_P|$ / rms of $Q_P$ over all modes")
    ax[1, 1].set_ylim(top=6e-8)
    ax[1, 1].legend(fontsize=6, loc="upper right")
    mr.save(fig, a.out, "fig_k3r2")
    print(json.dumps({k: v for k, v in res.items() if k != "per_field"}, indent=1))
    for r in res["per_field"]:
        print(json.dumps({k: v for k, v in r.items() if k != "per_shell"}, indent=1))


if __name__ == "__main__":
    main()
