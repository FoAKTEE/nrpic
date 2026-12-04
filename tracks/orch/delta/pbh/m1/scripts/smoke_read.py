#!/usr/bin/env python3
"""Reading of the card smoke members (m1/JOURNAL.md entry 3, predictions P-M1-8 to P-M1-10).

    python3 smoke_read.py OUT RESULTS_JSON MEMBERDIR [MEMBERDIR ...]

Per member directory (written by run_member.sh): exit status, wall time, peak card memory, cycles, the box
means against the lockstep background, the constraint record, and (128^3 whole members) the first-order
zeta_1 = -(1/2) ln(chi/<chi>) - (H/Pi)(phi - <phi>) of the last dump per wave vector against the shell
factors X_q of the build."""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "..", "python"))
from nrpic import scalar_field as sf  # noqa: E402


def main():
    out, rj = sys.argv[1:3]
    res_build = json.load(open(rj))
    rdir = os.path.dirname(rj)
    os.makedirs(out, exist_ok=True)
    res, curves = {}, {}
    for arg in sys.argv[3:]:           # MEMBERDIR or MEMBERDIR=label (label added to the key, e.g. a seed)
        d, _, label = arg.partition("=")
        base = os.path.basename(d.rstrip("/"))
        name = base + ("_" + label if label else "")
        tag, nn = base[1:].split("_n")
        nn = int(nn)
        case = res_build[tag]
        m = json.load(open(os.path.join(d, "member.json")))
        h = sf.read_history(os.path.join(d, "pbh.sf.hst"))
        c = sf.read_con_history(os.path.join(d, "pbh.sf.con.hst"))
        dumps = sorted(glob.glob(os.path.join(d, "pbh.sf.*.dump")))
        cyc = int(h["cycle"][-1])
        n_box = case["n_star"] - 0.5*np.log(h["chi"])
        n_lock = case["n_star"] + h["ln_a"]
        i_m = int(np.argmax(c["M_ratio"]))
        r = dict(exit_status=m["exit_status"], wall_s=m["wall_s"], card_hours=m["wall_s"]/3600.0,
                 peak_mem_mib=m["peak_mem_mib"], mem_before_mib=m["mem_before_mib"], cycles=cyc,
                 zone_cycles_per_s=m["zone_cycles_per_s"], t_end=float(h["time"][-1]), tlim=case["code"]["tlim"],
                 N_end_box=float(n_box[-1]), N_end_lockstep=float(n_lock[-1]), N_f=case["n_f"],
                 finite=bool(np.all(np.isfinite(h["phi"])) and np.all(np.isfinite(c["M_ratio"]))),
                 n_dumps=len(dumps), dump_bytes=int(sum(os.path.getsize(x) for x in dumps)),
                 H_ratio_max=float(np.max(c["H_ratio"])), M_ratio_max=float(c["M_ratio"][i_m]),
                 M_ratio_max_at_N=float(case["n_star"] + c["efolds"][i_m]) if "efolds" in c else None,
                 M_ratio_end=float(c["M_ratio"][-1]), rms_phi_end=float(h["rms_phi"][-1]))
        if cyc > 0 and m["wall_s"] > 0:
            r["s_per_cycle_wall"] = m["wall_s"]/cyc
            steps_full = case["decks"][str(nn)]["steps"]
            r["cycles_full"] = steps_full
            if m["zone_cycles_per_s"]:
                r["evolve_s_full_from_rate"] = nn**3*steps_full/m["zone_cycles_per_s"]
            r["card_hours_full_extrapolated"] = (m["wall_s"]/cyc*steps_full)/3600.0
        curves[name] = (case["n_star"] + c["efolds"], c["H_ratio"], c["M_ratio"])
        whole = abs(h["time"][-1] - case["code"]["tlim"]) < 1e-6*case["code"]["tlim"]
        r["whole"] = bool(whole)
        if whole and dumps:
            dd = sf.read_dump(dumps[-1])
            f = dd["fields"]
            hub, pi = -np.mean(f["K"])/3.0, np.mean(f["Pi"])
            z1 = -0.5*np.log(f["chi"]/np.mean(f["chi"])) - (hub/pi)*(f["phi"] - np.mean(f["phi"]))
            r["dump_time"] = float(dd["time"])
            r["zeta1_var"] = float(np.var(z1))
            r["zeta1_var_lattice_linear"] = case["gauss"][str(nn)]["var_zeta"]
            r["zeta1_skew"] = float(np.mean((z1 - z1.mean())**3)/np.var(z1)**1.5)
            r["zeta1_max_over_sigma"] = float((z1.max() - z1.mean())/np.std(z1))
            zk = np.fft.fftn(z1)/z1.size
            k1 = np.fft.fftfreq(nn, 1.0/nn).astype(int)
            n2 = (k1[:, None, None]**2 + k1[None, :, None]**2 + k1[None, None, :]**2)
            sh = np.load(os.path.join(rdir, f"shells_p{tag}.npz"))
            x2 = np.zeros(int(sh["n2"].max()) + 1)
            x2[sh["n2"]] = np.abs(sh["X_f"])**2
            nmax = nn//4
            sel = (n2 >= 1) & (n2 <= nmax*nmax)
            ratio = np.abs(zk[sel])**2*(2*np.pi)**3/x2[n2[sel]]
            nq = np.sqrt(n2[sel])
            r["ratio_le16"] = float(np.mean(ratio[nq <= 16]))
            r["ratio_le16_n"] = int(np.sum(nq <= 16))
            r["ratio_octaves"] = {f"{a}-{b}": float(np.mean(ratio[(nq > a) & (nq <= b)]))
                                  for a, b in ((0, 2), (2, 4), (4, 8), (8, 16), (16, 32), (32, 64)) if np.any((nq > a) & (nq <= b))}
            r["ratio_all"] = float(np.mean(ratio))
            r["ratio_le2_n"] = int(np.sum(nq <= 2))
            # the realisation-weighted variance against the linear lattice sum, and its expected scatter
            wgt = x2[n2[sel]]
            r["var_ratio_weighted"] = float(np.sum(ratio*wgt)/np.sum(wgt))
            r["var_ratio_expected_sd"] = float(np.sqrt(2*np.sum(wgt**2))/np.sum(wgt))
            # the code's own mode functions at the last dump against the build's shell factors (deterministic)
            mh, mt = sf.read_modes(dumps[-1].replace(".dump", ".modes"))
            mn2 = mt[:, 0].astype(int)
            rc = np.abs(mt[:, 1] + 1j*mt[:, 2])
            r["code_modes_max_rel"] = float(np.max(np.abs(rc/np.sqrt(x2[mn2]) - 1.0)))
        res[name] = r
        print(name, json.dumps({k: v for k, v in r.items()}, default=float), flush=True)
    json.dump(res, open(os.path.join(out, "smoke_read.json"), "w"), indent=1, default=float)
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"], fs.PAL["orange"], "k", "grey"]
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.5))
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.15, top=0.92, wspace=0.3)
    for (name, (n, hr, mr)), c in zip(curves.items(), cols):
        axs[0].semilogy(n, hr, color=c, label=name)
        axs[1].semilogy(n, mr, color=c)
    axs[0].set_ylabel(r"$\langle|\mathcal{H}|/[\mathcal{H}]\rangle$")
    axs[1].set_ylabel(r"$\langle|\mathcal{M}|/[\mathcal{M}]\rangle$")
    axs[0].legend(fontsize=7)
    names = [k for k, v in res.items() if "ratio_octaves" in v]
    for name, c in zip(names, cols):
        o = res[name]["ratio_octaves"]
        axs[2].plot(range(len(o)), list(o.values()), "o-", color=c, ms=3, label=name)
        axs[2].set_xticks(range(len(o)))
        axs[2].set_xticklabels(list(o.keys()), fontsize=8)
    axs[2].axhline(1.0, **fs.THIN)
    axs[2].set_xlabel(r"octave of $|n|$")
    axs[2].set_ylabel(r"mean $|c_n|^2/|X_q|^2$ of $\zeta_1$, last dump")
    for ax in axs[:2]:
        ax.set_xlabel(r"$N - N_{\rm in}$")
    fs.save(fig, os.path.join(out, "fig_smoke"))


if __name__ == "__main__":
    main()
