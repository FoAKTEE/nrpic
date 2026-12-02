#!/usr/bin/env python3
"""Judgement of the card check q0145 of candidate core-v0.12 (several scalar fields) by the
clauses rewritten under decision 0063 item 2 (tracks/core/JOURNAL.md, batch 52, 21:16Z;
rules of judgement fixed in prediction KC, batch 55, 05:37Z).

  mf_card_judge.py OUT --card CARD_RUN --cpu CPU_RUN --k3p K3P_CASE --mf MF_DIR

CARD_RUN  run directory of q0145 (cases k1_ds32, k2_dq32t, k3_dq64, k4_dq128, k5_dq64p/m)
CPU_RUN   run directory of the branch's processor battery (groups a, c, e)
K3P_CASE  case directory of a processor run of k3_dq64 whose second dump is at the card's
          cycle (K3P2, tlim = 1.55; K3P to tlim = 1.5 dumps at t = 1.5, not at the card's 1.5217)
MF_DIR    tracks/core/analysis/multi_field of a checkout holding the branch's readers

First runs the branch's own reader mf_card.py unchanged (into OUT/mf_card; a failure there
is recorded, not hidden), then the card-against-processor clauses K1c, K1r, K2, K3c, K4c,
and records K3/K4/K5 (not judged). Writes OUT/judge.json and OUT/fig_kc.png.
"""
import argparse
import glob
import json
import os
import sys
import traceback

import numpy as np

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_multi-field/examples"


def finite_table(fname):
    rows = [ln.split() for ln in open(fname) if ln.strip() and not ln.startswith("#")]
    vals = np.array([float(x) for r in rows for x in r])
    return len(rows), bool(np.all(np.isfinite(vals)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--card", required=True)
    p.add_argument("--cpu", required=True)
    p.add_argument("--k3p", required=True)
    p.add_argument("--mf", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sys.path.insert(0, a.mf)
    import mf_card                                   # noqa: E402
    import mf_read as mr                             # noqa: E402
    from mf_read import sf, sm, plt                  # noqa: E402

    res = {"inputs": vars(a)}

    # 0. the branch's reader as written
    try:
        argv = sys.argv
        sys.argv = ["mf_card.py", os.path.join(a.out, "mf_card"), "--card", a.card,
                    "--cpu", a.cpu]
        mf_card.main()
        res["mf_card"] = "ran"
    except Exception:                                # noqa: BLE001
        res["mf_card"] = "FAILED: " + traceback.format_exc()
        print(res["mf_card"])
    finally:
        sys.argv = argv

    def field_diff(fa, fb, names=("phi", "phi2")):
        A, B = sf.read_dump(fa), sf.read_dump(fb)
        return dict(time_card=A["time"], time_cpu=B["time"],
                    **{v: float(np.std(A["fields"][v] - B["fields"][v])
                                / np.std(B["fields"][v])) for v in names})

    # K1c, K1r
    fc = mr.dumps(os.path.join(a.card, "k1_ds32"), "mfds")
    fp = mr.dumps(os.path.join(a.cpu, "a", "ds"), "mfds")
    rows = [field_diff(x, y) for x, y in zip(fc, fp)]
    last = rows[-1]
    k1c = max(last["phi"], last["phi2"])
    link = os.path.join(a.out, "k1card", "a")
    os.makedirs(link, exist_ok=True)
    if not os.path.exists(os.path.join(link, "ds")):
        os.symlink(os.path.join(a.card, "k1_ds32"), os.path.join(link, "ds"))
    d1, d2 = os.path.join(a.out, "t2_card"), os.path.join(a.out, "t2_cpu")
    os.makedirs(d1, exist_ok=True)
    os.makedirs(d2, exist_ok=True)
    t2c = mr.t2(os.path.join(a.out, "k1card"), d1)
    t2p = mr.t2(a.cpu, d2)
    e_lat_diff = [float(np.max(np.abs(np.array(t2c["e_lat"][f]) - np.array(t2p["e_lat"][f]))))
                  for f in range(2)]
    lock_diff = float(np.max(np.abs(np.array(t2c["lock_err"]) - np.array(t2p["lock_err"]))))
    res["K1"] = dict(ndump_card=len(fc), ndump_cpu=len(fp), field_rows=rows,
                     K1c_value=k1c, K1c_bound=1e-6, K1c_expected=1e-9,
                     K1c_held=bool(k1c <= 1e-6 and abs(last["time_card"] - last["time_cpu"]) < 1e-9),
                     e_lat_max_card=[float(max(x)) for x in t2c["e_lat"]],
                     e_lat_max_cpu=[float(max(x)) for x in t2p["e_lat"]],
                     lock_max_card=float(max(t2c["lock_err"])),
                     lock_max_cpu=float(max(t2p["lock_err"])),
                     K1r_e_lat_absdiff=e_lat_diff, K1r_lock_absdiff=lock_diff,
                     K1r_held=bool(max(e_lat_diff + [lock_diff]) <= 1e-6))

    # K2
    mfile = os.path.join(EX, "mf_double_quadratic_modes.txt")
    qc = mf_card.q_reading(os.path.join(a.card, "k2_dq32t"), 32, 36, mfile)
    qp = mf_card.q_reading(os.path.join(a.cpu, "e", "tboth"), 32, 36, mfile)
    fc = mr.dumps(os.path.join(a.card, "k2_dq32t"), "mfdq")
    fp = mr.dumps(os.path.join(a.cpu, "e", "tboth"), "mfdq")
    rel_q = [[abs(c - q)/q for c, q in zip(qc["e_q"][f][1:], qp["e_q"][f][1:])]
             for f in range(2)]
    frows = [field_diff(x, y) for x, y in zip(fc, fp)]
    fmax = max(max(r["phi"], r["phi2"]) for r in frows)
    mrel = []
    for x, y in zip(fc, fp):
        mc = sm.read_modes(x.replace(".dump", ".modes"))[2]
        mp = sm.read_modes(y.replace(".dump", ".modes"))[2]
        mrel.append(float(np.abs(mc - mp).max()/np.abs(mp).max()))
    times_eq = bool(np.allclose(qc["times"], qp["times"], rtol=0, atol=1e-9))
    res["K2"] = dict(ndump_card=len(fc), ndump_cpu=len(fp), times=qc["times"],
                     times_equal=times_eq, e_q_card=qc["e_q"], e_q_cpu=qp["e_q"],
                     rel_q_diff=rel_q, rel_q_diff_max=float(max(max(r) for r in rel_q)),
                     t0_e_q_card=[qc["e_q"][f][0] for f in range(2)],
                     t0_e_q_cpu=[qp["e_q"][f][0] for f in range(2)],
                     field_rows=frows, field_max=fmax, modes_rel=mrel,
                     modes_rel_max=float(max(mrel)),
                     held=bool(times_eq and len(fc) == len(fp)
                               and max(max(r) for r in rel_q) <= 0.2
                               and fmax <= 1e-8 and max(mrel) <= 1e-12))

    # K3c: the first two dumps of each side (t = 0 and the first cycle past 1.5) read on
    # their own (a processor run to a later tlim writes a third dump; batch 55, K3P2)
    def first_two(src, name):
        dst = os.path.join(a.out, name)
        os.makedirs(dst, exist_ok=True)
        for i in (0, 1):
            for ext in ("dump", "modes"):
                nm = f"mfdq.sf.{i:05d}.{ext}"
                if not os.path.exists(os.path.join(dst, nm)):
                    os.symlink(os.path.join(src, nm), os.path.join(dst, nm))
        return dst
    k3dir = first_two(os.path.join(a.card, "k3_dq64"), "k3_card_first_two")
    k3pdir = first_two(a.k3p, "k3_cpu_first_two")
    m256 = os.path.join(EX, "mf_dq_modes_n256.txt")
    qd = mf_card.q_reading(k3dir, 64, 256, m256)
    qk = mf_card.q_reading(k3pdir, 64, 256, m256)
    frows3 = [field_diff(x, y) for x, y in zip(mr.dumps(k3dir, "mfdq"), mr.dumps(k3pdir, "mfdq"))]
    sdiff = [float(np.max(np.abs(np.array(qd["shell"][f]) - np.array(qk["shell"][f]))))
             for f in range(2)]
    f3 = max(max(r["phi"], r["phi2"]) for r in frows3)
    times3 = bool(np.allclose(qd["times"], qk["times"], rtol=0, atol=1e-9))
    res["K3c"] = dict(times_card=qd["times"], times_cpu=qk["times"], times_equal=times3,
                      field_rows=frows3, field_max=f3, shell_absdiff=sdiff,
                      e_q_card=qd["e_q"], e_q_cpu=qk["e_q"],
                      held=bool(times3 and len(frows3) == 2 and f3 <= 1e-6
                                and max(sdiff) <= 1e-6))

    # K4c
    k4 = os.path.join(a.card, "k4_dq128")
    f4 = mr.dumps(k4, "mfdq")
    data_bytes = 12*128**3*8
    drows = []
    for f in f4:
        d = sf.read_dump(f)
        fin = all(bool(np.all(np.isfinite(d["fields"][v]))) for v in d["names"])
        hd, _, ul, du, src = sm.read_modes(f.replace(".dump", ".modes"))
        mfin = bool(all(np.all(np.isfinite(x)) for x in (ul, du, src)))
        size = os.path.getsize(f)
        drows.append(dict(file=os.path.basename(f), time=d["time"], nvar=len(d["names"]),
                          names=d["names"], finite=fin, modes_finite=mfin, size=size,
                          header=size - data_bytes))
    hst = finite_table(os.path.join(k4, "mfdq.sf.hst"))
    con = finite_table(os.path.join(k4, "mfdq.sf.con.hst"))
    logs = sorted(glob.glob(os.path.join(k4, "athena.2*.log")))
    logtxt = open(logs[-1]).read() if logs else ""
    status = open(os.path.join(a.card, "batch.list.status")).read()
    rc0 = any(ln.endswith("k4_dq128") and "rc=0" in ln for ln in status.splitlines())
    ended = "Terminating on time limit" in logtxt and "time=4.500000e+00" in logtxt
    res["K4c"] = dict(dumps=drows, hst_rows=hst[0], hst_finite=hst[1], con_rows=con[0],
                      con_finite=con[1], rc0=rc0, ended_at_tlim=ended, data_bytes=data_bytes,
                      held=bool(rc0 and ended and len(drows) == 4 and hst[1] and con[1]
                                and all(r["finite"] and r["modes_finite"] and r["nvar"] == 12
                                        and 0 < r["header"] < 65536 for r in drows)))

    # recorded, not judged: K3/K4 per shell at t = 4.5 and K5 (from the branch's reader)
    rc = os.path.join(a.out, "mf_card", "results_card.json")
    if os.path.exists(rc):
        r = json.load(open(rc))
        res["recorded"] = {k: r[k] for k in ("k3", "k4", "k5") if k in r}

    judged = ["K1c_held", "K1r_held"]
    verdict = {"K1c": res["K1"]["K1c_held"], "K1r": res["K1"]["K1r_held"],
               "K2": res["K2"]["held"], "K3c": res["K3c"]["held"], "K4c": res["K4c"]["held"]}
    res["verdict"] = verdict
    res["all_held"] = bool(all(verdict.values()))
    del judged
    with open(os.path.join(a.out, "judge.json"), "w") as fp_:
        json.dump(res, fp_, indent=1)

    # figure: each judged number over its bound, and the per-shell errors of K3c
    labels = [r"K1c $\phi_I$", r"K1r $e_{\rm lat,1}$", r"K1r $e_{\rm lat,2}$", r"K1r lock",
              r"K2 $Q$ rel.", r"K2 $\phi_I$", r"K2 modes", r"K3c $\phi_I$", r"K3c shells"]
    vals = [k1c/1e-6, e_lat_diff[0]/1e-6, e_lat_diff[1]/1e-6, lock_diff/1e-6,
            res["K2"]["rel_q_diff_max"]/0.2, fmax/1e-8, max(mrel)/1e-12, f3/1e-6,
            max(sdiff)/1e-6]
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6), constrained_layout=True)
    y = np.arange(len(vals))
    ax[0].barh(y, [max(v, 1e-12) for v in vals], color="C0")
    ax[0].set_xscale("log")
    ax[0].axvline(1.0, color="k", lw=0.8, ls="--")
    ax[0].set_yticks(y)
    ax[0].set_yticklabels(labels, fontsize=7)
    ax[0].invert_yaxis()
    ax[0].set_xlabel("card against processor / bound of the clause")
    kk = np.array(qd["kk"])
    for f in range(2):
        ax[1].loglog(kk, qk["shell"][f], "o" if f == 0 else "s", ms=3, mfc="none",
                     label=rf"processor $Q_{f+1}$")
        ax[1].loglog(kk, qd["shell"][f], "x" if f == 0 else "+", ms=4,
                     label=rf"card $Q_{f+1}$")
        dd = np.abs(np.array(qd["shell"][f]) - np.array(qk["shell"][f]))
        ax[1].loglog(kk, np.maximum(dd, 1e-17), ".", ms=3,
                     label=rf"$|$card $-$ processor$|$, $Q_{f+1}$")
    ax[1].axhline(1e-6, color="k", lw=0.8, ls="--")
    ax[1].set_xlabel(r"$|n|$")
    ax[1].set_ylabel(rf"$Q_I$ error per shell, $64^3$, $t={qd['times'][-1]:.4f}$ (card)")
    ax[1].legend(fontsize=6)
    mr.save(fig, a.out, "fig_kc")
    print(json.dumps({"verdict": verdict, "all_held": res["all_held"],
                      "K1": {k: v for k, v in res["K1"].items() if k != "field_rows"},
                      "K2": {k: res["K2"][k] for k in ("rel_q_diff_max", "field_max",
                                                        "modes_rel_max", "times_equal",
                                                        "t0_e_q_card", "t0_e_q_cpu")},
                      "K3c": {k: res["K3c"][k] for k in ("field_max", "shell_absdiff",
                                                         "times_equal")},
                      "K4c": {k: v for k, v in res["K4c"].items() if k != "dumps"},
                      "K4c_dumps": [(r["file"], r["time"], r["nvar"], r["header"])
                                    for r in res["K4c"]["dumps"]]}, indent=1))


if __name__ == "__main__":
    main()
