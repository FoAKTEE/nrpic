"""Test of the path NR member -> NRCOSMO2 (collapse/JOURNAL.md entry 11, P-M1 to P-M5).

    python3 member_test.py OUT [--dump FILE] [--deck FILE] [--workers 16]
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PBH = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.abspath(os.path.join(PBH, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(PBH, "analysis"))
import radiation_id as rid          # noqa: E402
import nrcosmo2 as nc               # noqa: E402
import nr_member_id as nm           # noqa: E402
import compaction as cp             # noqa: E402
import peaks as pk                  # noqa: E402

PI = np.pi
DUMP = "/work/hdd/bfvt/hwang57/nrpic/scratch/orch/orch-20261204-135738-3535433/p1e-2_n128/pbh.sf.00007.dump"
DECK = os.path.join(PBH, "m1", "inputs", "pbh_caseI_p1e-2_n128.athinput")
OVR = ["scalar_field/table_file=" + os.path.join(PBH, "m1", "inputs", "p1e-2", "table_caseI_p1e-2.txt"),
       "scalar_field/noise_mode_file=" + os.path.join(PBH, "m1", "inputs", "p1e-2", "modes_caseI_p1e-2_n1024.txt")]


def compaction_from_data(d, L, radii):
    """C(r) about the origin of the file mesh from E and psi (as check_id.compaction_from_data, with the
    exact spectral angular means of analysis/compaction.Spectrum)."""
    m = d["psi"].shape[0]
    c = [m / 2 - 0.5] * 3                       # the origin in index units of a cell-centred mesh
    sd = cp.Spectrum(d["E"] / d["rho_b"] - 1.0, L).profile(c, radii[1:])
    sz = cp.Spectrum(2.0 * np.log(d["psi"]), L).profile(c, radii[1:])
    db = np.r_[sd.zbar[0], sd.zbar]
    zb = np.r_[sz.zbar[0], sz.zbar]
    rdz = np.r_[0.0, sz.rdzeta]
    R = radii * np.exp(zb)
    g = db * R * R * np.exp(zb) * (1.0 + rdz)
    h = radii[1] - radii[0]
    cum = np.zeros_like(g)
    cum[1:] = np.cumsum(0.5 * h * (g[1:] + g[:-1]))
    cum[2::2] = np.cumsum(h * (g[0:-2:2] + 4 * g[1:-1:2] + g[2::2]) / 3.0)
    out = np.zeros_like(g)
    out[1:] = 2.0 * d["H"] ** 2 * cum[1:] / R[1:]
    return out


def cons(d, workers, fd=True):
    n, L = d["psi"].shape[0], d["L"]
    c = rid.constraints(d, rid.Spectral(n, L, workers))
    r = dict(n=n, ham_rel=c["ham_rel"], mom_rel=c["mom_rel"], ham_max_rel=c["ham_max_rel"],
             min_E_over_rhob=float(d["E"].min() / d["rho_b"]), max_E_over_rhob=float(d["E"].max() / d["rho_b"]),
             rms_delta=float((d["E"] / d["rho_b"]).std()), max_abs_h=float(np.abs(d["h"]).max()),
             max_S_over_E=float(np.sqrt(d["S2"]).max() / d["E"].min()), min_det=float(d["det_h"].min()),
             max_W_minus_1=float(d["W"].max() - 1.0), finite=bool(np.isfinite(d["rho"]).all() and np.isfinite(d["u"]).all()))
    del c
    if fd:
        c = rid.constraints(d, rid.FiniteDifference(n, L, 4))
        r["fd4_ham_rel"], r["fd4_mom_rel"] = c["ham_rel"], c["mom_rel"]
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--dump", default=DUMP)
    ap.add_argument("--deck", default=DECK)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--file-mesh", type=int, default=256)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    jf = os.path.join(a.out, "member_test.json")
    t0 = time.time()
    zeta, z1, info = nm.reader_zeta(a.dump, a.deck, OVR)
    n = zeta.shape[0]
    sp = nm.shell_power(zeta)
    sp1 = nm.shell_power(z1)
    res["reader"] = dict(info, n=n, rms=float(zeta.std()), max=float(zeta.max()), min=float(zeta.min()),
                         rms_diff_from_zeta1=float((zeta - z1).std()), max_zeta1=float(z1.max()),
                         var_above_32=float(sp[33:].sum()), var_above_48=float(sp[49:].sum()),
                         var_above_16=float(sp[17:].sum()), var_above_8=float(sp[9:].sum()),
                         zeta1_var_above_32=float(sp1[33:].sum()), seconds=time.time() - t0,
                         shell_power=[float(v) for v in sp[:66]])
    print("reader", json.dumps({k: v for k, v in res["reader"].items() if k != "shell_power"}), flush=True)
    # the test peak: largest Cbar_l (the production choice belongs to the criterion agent)
    box = 1.0
    spec = cp.Spectrum(zeta, box)
    found = pk.find_peaks(spec)
    cand = sorted(found["peaks"], key=lambda c: c["cbl"], reverse=True)
    keys = ("cbl", "r_m", "r_shell", "cl_shell", "c_shell", "cbar_nl", "q", "type", "cl_max", "zbar_rm")
    res["peaks"] = dict(n_peaks=len(cand), n_edge=len(found["edge"]), n_removed=len(found["removed"]),
                        top=[dict({k: (float(c[k]) if c.get(k) is not None else None) for k in keys}, x=[float(v) for v in c["x"]])
                             for c in cand[:5]])
    p0 = cand[0]
    r_m_box = float(p0["r_shell"] if p0.get("r_shell") else p0["r_m"])       # shell maximum of C_l
    res["peak"] = dict(x=[float(v) for v in p0["x"]], r_m_over_box=r_m_box, box_over_rm=1.0 / r_m_box,
                       r_m_cells=r_m_box * n, rm_from="r_shell" if p0.get("r_shell") else "r_m")
    print("peak", json.dumps(res["peak"]), json.dumps(res["peaks"]["top"][0]), flush=True)
    json.dump(res, open(jf, "w"), indent=1)
    rr = np.linspace(0.0, 2.0, 81)
    ref = spec.profile(p0["x"], rr[1:] * r_m_box)
    c_reader = np.r_[0.0, ref.c]
    curves = {"r": rr, "reader": c_reader}
    for tag, kw in (("early", dict(x_kmax=0.3)), ("late", dict(x_m=0.1))):
        job = nm.plan(1.0 / r_m_box, 32, **kw)
        r = dict(job)
        L, r_m = job["L"], job["r_m"]
        for m in (n, a.file_mesh):
            zf = nm.recentre(zeta, m, p0["x"], workers=a.workers)
            if m == n:
                r["recentre_peak_value"] = float(zf[m // 2 - 1:m // 2 + 1, m // 2 - 1:m // 2 + 1, m // 2 - 1:m // 2 + 1].mean())
                r["recentre_rms"] = float(zf.std())
            d = rid.radiation_id(zf, L, 1.0, order="full", workers=a.workers)
            r[f"n{m}"] = cons(d, a.workers)
            if m == n:
                cd = compaction_from_data(d, L, rr * r_m)
                curves[tag] = cd
                sel = rr <= 1.5
                fine = np.linspace(0.5, 1.6, 1101)
                from scipy.interpolate import CubicSpline
                r["compaction"] = dict(max_dev_over_cmax=float(np.abs(cd - c_reader)[sel].max() / c_reader.max()),
                                       dev_at_rm=float(cd[40] - c_reader[40]), c_reader_at_rm=float(c_reader[40]),
                                       c_reader_max=float(c_reader.max()),
                                       r_of_max_data=float(fine[np.argmax(CubicSpline(rr, cd)(fine))]),
                                       r_of_max_reader=float(fine[np.argmax(CubicSpline(rr, c_reader)(fine))]))
            else:
                fn = os.path.join(a.out, f"member_p1e-2_peak0_{tag}_n{m}.nrcosmo2")
                nc.write_data(fn, d)
                s1 = nc.sha256(fn)
                if tag == "early":
                    d2 = rid.radiation_id(nm.recentre(zeta, m, p0["x"], workers=a.workers), L, 1.0, order="full", workers=a.workers)
                    fn2 = os.path.join(a.out, f"member_p1e-2_peak0_{tag}_n{m}_again.nrcosmo2")
                    nc.write_data(fn2, d2)
                    r["sha_again_equal"] = bool(nc.sha256(fn2) == s1)
                    del d2
                    lev = nm.static_levels(L, n, 32, 3)
                    r["levels"] = [dict(level=l, half_width=h, half_width_over_rm=h / r_m, spacing=s, cells_per_rm=r_m / s) for l, h, s in lev]
                    txt = nm.deck_text(os.path.join(HERE, "..", "decks", "f6_peak.athinput"), L, n, 32, lev, os.path.basename(fn),
                                       "peak0", 6.0 * r_m, 0.3 * r_m, 0.8 * r_m)
                    open(os.path.join(a.out, "member_p1e-2_peak0.athinput"), "w").write(
                        "# GENERATED by collapse/scripts/member_test.py from decks/f6_peak.athinput: box, root mesh, levels,\n"
                        "# file and times are those of this member peak; the header comments below describe F6, not this run.\n" + txt)
                r["file"], r["sha256"] = os.path.basename(fn), s1
            del d, zf
            print(tag, m, json.dumps(r[f"n{m}"]), flush=True)
        res[tag] = r
        print(tag, json.dumps({k: v for k, v in r.items() if not k.startswith("n1") and not k.startswith("n2")}), flush=True)
        json.dump(res, open(jf, "w"), indent=1)
    np.savez(os.path.join(a.out, "member_curves.npz"), **curves)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
        ax[0].semilogy(np.arange(1, 65), np.array(res["reader"]["shell_power"])[1:65], "C0-", label="reader's zeta")
        ax[0].semilogy(np.arange(1, 65), sp1[1:65], "C1--", lw=0.8, label="zeta_1 (first order)")
        ax[0].axvline(32, color="k", lw=0.5, ls=":")
        ax[0].set_xlabel("|n|")
        ax[0].set_ylabel("fraction of the variance per shell")
        ax[0].set_ylim(1e-18, 1)
        ax[0].legend(fontsize=7)
        ax[1].plot(rr, c_reader, "k-", label="reader: C_l - (3/8) C_l^2 from the angular mean of zeta")
        ax[1].plot(rr, curves["early"], "C0.", ms=3, label=f"data, 1/(H r_m) = {res['early']['x_m']:.4f}")
        ax[1].plot(rr, curves["late"], "C3.", ms=3, label="data, 1/(H r_m) = 0.1")
        ax[1].set_xlabel("r / r_m")
        ax[1].set_ylabel("compaction about the test peak")
        ax[1].legend(fontsize=7)
        ax[2].semilogy(rr[1:], np.abs(curves["early"] - c_reader)[1:], "C0-", label="early")
        ax[2].semilogy(rr[1:], np.abs(curves["late"] - c_reader)[1:], "C3-", label="late")
        ax[2].set_xlabel("r / r_m")
        ax[2].set_ylabel("|C(data) - C(reader)|")
        ax[2].legend(fontsize=7)
        fig.suptitle("M1 member p1e-2, 128^3: reader's zeta -> radiation-era data, test peak (largest Cbar_l)", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(a.out, "fig_member.png"), dpi=140)
    except Exception as exc:
        print("no figure:", exc)
    with open(os.path.join(a.out, "SHA256SUMS"), "w") as f:
        for name in sorted(os.listdir(a.out)):
            if name.endswith(".nrcosmo2"):
                f.write(f"{nc.sha256(os.path.join(a.out, name))}  {name}\n")
    json.dump(res, open(jf, "w"), indent=1)


if __name__ == "__main__":
    main()
