"""Reading of the card check of branch core/multi-field (tracks/core/analysis/
multi_field/card.list; predictions K1 to K4 of tracks/core/JOURNAL-multi-field.md).

  python3 mf_card.py <outdir> --card <run directory of the card batch> --cpu <run
      directory of mf_runs.py on processors (groups a, c, e)>

K1 k1_ds32   two spectators in de Sitter space: mesh against the lattice response as on
             the processor (mf_read.t2 on the card run), and card against processor.
K2 k2_dq32t  two rolling fields with the tensor sector: Q against the lockstep, card
             against processor (fields and records).
K3, K4       the same deck at 64^3 and 128^3 with the shells up to 256 and the lean dump:
             Q against the lockstep per shell, and the fall of the difference with the
             mesh for the shells |n| <= 6.
"""
import json
import os
import sys

import numpy as np

import mf_read as mr
from mf_read import sf, sm, plt

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_multi-field/examples"


def q_reading(d, nroot, nmax2, mode_file, base="mfdq", seed=20261115):
    """rms over the modes of Q_I(mesh) - L^(-3/2) W u a (lockstep of the same dump) over
    the rms of the latter, per dump and field, and at the last dump per shell"""
    files = mr.dumps(d, base)
    n, n2 = sf.mode_set(nmax2)
    n2s, _, _ = sm.read_mode_file(mode_file)
    n2s = n2s[n2s <= nmax2]
    sidx = mr.shell_index(n2, n2s)
    kk = np.sqrt(n2s.astype(float))
    alpha = sm.amplitudes(seed, n, 2)
    kap = mr.first_symbol(2.0*np.pi*n/nroot)
    khat = kap/np.linalg.norm(kap, axis=1)[:, None]
    pairs = (("gxx", 0, 0), ("gxy", 0, 1), ("gxz", 0, 2), ("gyy", 1, 1), ("gyz", 1, 2),
             ("gzz", 2, 2))
    out = dict(times=[], e_q=[[], []], shell=None, kk=kk.tolist())
    for f in files:
        head, n2r, ul, _, _ = sm.read_modes(f.replace(".dump", ".modes"))
        fl = sf.read_dump(f)["fields"]
        psi = mr.coef(fl["chi"], n)/(2.0*fl["chi"].mean())
        for name, a, b in pairs:
            psi += 0.25*(1.0 if a == b else 2.0)*khat[:, a]*khat[:, b]*mr.coef(fl[name], n)
        w = sm.window(kk, head["a"], head["H"], head["eps1"], head["eps2"])[0]
        out["times"].append(head["lockstep"])
        per_shell = []
        for fi, name in enumerate(("phi", "phi2")):
            q = mr.coef(fl[name], n) + head["Pi_b"][fi]/head["H"]*psi
            lin = mr.NORM*np.einsum("qa,aq->q", (w[:, None, None]*ul)[sidx, fi, :], alpha)
            out["e_q"][fi].append(mr.rel(q, lin))
            per_shell.append([mr.rel(q[sidx == s], lin[sidx == s]) for s in range(len(n2s))])
        out["shell"] = per_shell
    return out


def main():
    out = sys.argv[1]
    card = sys.argv[sys.argv.index("--card") + 1]
    cpu = sys.argv[sys.argv.index("--cpu") + 1]
    os.makedirs(out, exist_ok=True)
    res = {}

    # K1: the reader of T2 on the card run (it expects <runs>/a/ds)
    link = os.path.join(out, "k1", "a")
    os.makedirs(link, exist_ok=True)
    if not os.path.exists(os.path.join(link, "ds")):
        os.symlink(os.path.join(card, "k1_ds32"), os.path.join(link, "ds"))
    t2 = mr.t2(os.path.join(out, "k1"), out)
    os.replace(os.path.join(out, "fig_t2_desitter.png"), os.path.join(out, "fig_k1_desitter.png"))
    fc = mr.dumps(os.path.join(card, "k1_ds32"), "mfds")
    fp = mr.dumps(os.path.join(cpu, "a", "ds"), "mfds")
    A, B = sf.read_dump(fc[-1]), sf.read_dump(fp[-1])
    res["k1"] = dict(e_lat_max=[float(max(x)) for x in t2["e_lat"]],
                     lock_err_max=float(max(t2["lock_err"])),
                     time_card=A["time"], time_cpu=B["time"],
                     card_vs_cpu={v: float(np.std(A["fields"][v] - B["fields"][v])
                                           / np.std(B["fields"][v])) for v in ("phi", "phi2")})

    # K2: Q on the card at 32^3 with the tensor sector, and against the processor run
    q32c = q_reading(os.path.join(card, "k2_dq32t"), 32, 36,
                     os.path.join(EX, "mf_double_quadratic_modes.txt"))
    q32p = q_reading(os.path.join(cpu, "e", "tboth"), 32, 36,
                     os.path.join(EX, "mf_double_quadratic_modes.txt"))
    fc = mr.dumps(os.path.join(card, "k2_dq32t"), "mfdq")
    fp = mr.dumps(os.path.join(cpu, "e", "tboth"), "mfdq")
    A, B = sf.read_dump(fc[-1]), sf.read_dump(fp[-1])
    mc, mp = (sm.read_modes(f[-1].replace(".dump", ".modes")) for f in (fc, fp))
    res["k2"] = dict(e_q_card=[float(max(x[1:])) for x in q32c["e_q"]],
                     e_q_cpu=[float(max(x[1:])) for x in q32p["e_q"]],
                     card_vs_cpu={v: float(np.std(A["fields"][v] - B["fields"][v])
                                           / np.std(B["fields"][v])) for v in ("phi", "phi2")},
                     modes_card_vs_cpu=float(np.abs(mc[2] - mp[2]).max()/np.abs(mp[2]).max()))

    # K3, K4: 64^3 and 128^3 with the shells up to 256
    mfile = os.path.join(EX, "mf_dq_modes_n256.txt")
    q64 = q_reading(os.path.join(card, "k3_dq64"), 64, 256, mfile)
    q128 = q_reading(os.path.join(card, "k4_dq128"), 128, 256, mfile)
    kk = np.array(q64["kk"])
    low = kk <= 6.0
    res["k3"] = dict(times=q64["times"], e_q=q64["e_q"],
                     e_low=[float(np.max(np.array(q64["shell"][f])[low])) for f in range(2)])
    res["k4"] = dict(times=q128["times"], e_q=q128["e_q"],
                     e_low=[float(np.max(np.array(q128["shell"][f])[low])) for f in range(2)],
                     fall_low=[float(np.median(np.array(q64["shell"][f])[low]
                                               / np.array(q128["shell"][f])[low]))
                               for f in range(2)],
                     dump_bytes=os.path.getsize(mr.dumps(os.path.join(card, "k4_dq128"),
                                                         "mfdq")[-1]))
    # K5: odd parts of the constraints at 64^3 against 32^3 (processor, group c)
    c64p, c64m = (mr.dumps(os.path.join(card, x), "mfdq") for x in ("k5_dq64p", "k5_dq64m"))
    c32p, c32m = (mr.dumps(os.path.join(cpu, "c", x), "mfdq") for x in ("p", "m"))
    o64 = [mr.odd_even(a, b) for a, b in zip(c64p, c64m)]
    o32 = [mr.odd_even(a, b) for a, b in zip(c32p, c32m)]
    t64 = [sf.read_dump(a)["time"] for a in c64p]
    t32 = [sf.read_dump(a)["time"] for a in c32p]
    sel64 = [i for i, t in enumerate(t64) if 2.4 <= t <= 3.1]
    sel32 = [i for i, t in enumerate(t32) if 2.4 <= t <= 3.1]
    res["k5"] = dict(times64=t64, odd_h64=[x[0] for x in o64], odd_m64=[x[1] for x in o64],
                     fall_h=float(max(o32[i][0] for i in sel32)/max(o64[i][0] for i in sel64)),
                     fall_m=float(max(o32[i][1] for i in sel32)/max(o64[i][1] for i in sel64)))
    fig, ax = plt.subplots(figsize=(4.6, 3.4), constrained_layout=True)
    ax.semilogy(t32, [x[0] for x in o32], "o:", ms=3, mfc="none", label=r"$H$, $32^3$ (processor)")
    ax.semilogy(t32, [x[1] for x in o32], "s:", ms=3, mfc="none", label=r"$M_i$, $32^3$ (processor)")
    ax.semilogy(t64, [x[0] for x in o64], "o-", ms=3, label=r"$H$, $64^3$ (card)")
    ax.semilogy(t64, [x[1] for x in o64], "s-", ms=3, label=r"$M_i$, $64^3$ (card)")
    ax.set_xlabel(r"$t$ [$1/H_0$]")
    ax.set_ylabel("odd part / size of the first-order terms")
    ax.legend(fontsize=6)
    mr.save(fig, out, "fig_k5_odd")

    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.5), constrained_layout=True)
    for f in range(2):
        ax[0].semilogy(q32c["times"], q32c["e_q"][f], "o-", ms=3, label=rf"card $32^3$, $Q_{f+1}$")
        ax[0].semilogy(q32p["times"], q32p["e_q"][f], "x:", ms=4,
                       label=rf"processor $32^3$, $Q_{f+1}$")
        ax[1].loglog(kk, q64["shell"][f], "s", ms=3, mfc="none", label=rf"$64^3$, $Q_{f+1}$")
        ax[1].loglog(kk, q128["shell"][f], "o", ms=3, label=rf"$128^3$, $Q_{f+1}$")
    ax[0].set_xlabel(r"$t$ [$1/H_0$]")
    ax[0].set_ylabel(r"$Q_I$ on the mesh vs lockstep, rms over modes")
    ax[0].legend(fontsize=6)
    ax[1].set_xlabel(r"$|n|$")
    ax[1].set_ylabel("the same per shell, last dump")
    ax[1].legend(fontsize=6)
    mr.save(fig, out, "fig_k_card")
    with open(os.path.join(out, "results_card.json"), "w") as fp_:
        json.dump(res, fp_, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
