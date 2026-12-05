#!/usr/bin/env python3
"""Test T2 of JOURNAL-vacuum-slice.md: the solve of scalar_field_slice_solve.cpp against
its Python twin (nrpic.sf_vacuum.solve).

    t2_twin.py --none DIR --solved DIR [--label L] ... --out OUT

Each pair (--none, --solved; repeat for several cases) holds two members of vs_runs.py of
the same deck, without and with `<problem> slice_constraints = solved`, each with a dump
at cycle 0 (phi, Pi, chi, K, gt_ij, At_ij, H, Mx, My, Mz).  The twin starts from the
dump of the member without the option and must reproduce the dump of the member with it.
Reported per case: the clone of the constraints against the code's own H, M_i on both
dumps; the largest differences twin - code of chi, K, At_ij, relative to the rms of what
the solve changed; the iteration histories (twin, and the code's log); the size of the
momentum-constraint change of a Hamiltonian-only solve; the second-order K that the
alternative completion (scalar part of the momentum constraint into K) would carry.
Writes OUT/t2_twin.json and OUT/fig_t2_twin.{png,pdf}; exit status 1 if a criterion of
the journal fails.
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402
from nrpic import sf_vacuum as sv         # noqa: E402
from nrpic import figstyle as fs          # noqa: E402


def deck(rundir):
    d = {}
    blk = ""
    for line in open(os.path.join(rundir, "deck.athinput")):
        s = line.split("#")[0].strip()
        if s.startswith("<"):
            blk = s.strip("<>")
        elif "=" in s:
            k, v = s.split("=", 1)
            d[blk + "/" + k.strip()] = v.strip()
    return d


def potential_of(d, rundir):
    kind = d["scalar_field/potential"]
    p = dict(v_offset=float(d.get("scalar_field/v_offset", 0.0)))
    if kind == "table":
        p["table_file"] = os.path.join(rundir, d["scalar_field/table_file"])
    for k in ("mass", "lam", "v0", "mu", "vev"):
        key = "scalar_field/" + ("lambda" if k == "lam" else k)
        if key in d:
            p[k] = float(d[key])
    return sf.potential(kind, **p)[0]


def code_history(rundir):
    rows = []
    pat = re.compile(r"slice_constraints iteration (\d+): rms H (\S+)\s+rms M \(solvable "
                     r"part\) (\S+)\s+rest (\S+)\s+K_0 (\S+)\s+err (\S+)")
    for line in open(os.path.join(rundir, "athena.log")):
        m = pat.search(line)
        if m:
            rows.append(dict(it=int(m.group(1)), rms_h=float(m.group(2)),
                             rms_m=float(m.group(3)), rms_m_null=float(m.group(4)),
                             k0=float(m.group(5)), err=float(m.group(6))))
    return rows


def rms(x):
    return float(np.sqrt(np.mean(np.asarray(x)**2)))


def case(dn, ds, label):
    d = deck(dn)
    n = int(d["mesh/nx1"])
    h = float(d["mesh/x1max"])/n
    ng = int(d["mesh/nghost"])
    v = potential_of(d, dn)
    f0 = sf.read_dump(sorted(glob.glob(os.path.join(dn, "*.sf.00000.dump")))[0])["fields"]
    f1 = sf.read_dump(sorted(glob.glob(os.path.join(ds, "*.sf.00000.dump")))[0])["fields"]
    s0, s1 = sv.state_of_dump(f0), sv.state_of_dump(f1)
    out = dict(label=label, n=n, none=dn, solved=ds)
    # field content untouched by the option
    out["phi_identical"] = bool(np.array_equal(f0["phi"], f1["phi"]))
    out["pi_identical"] = bool(np.array_equal(f0["Pi"], f1["Pi"]))
    out["gt_identical"] = bool(np.array_equal(s0["gt"], s1["gt"]))
    dk = s1["K"] - s0["K"]
    out["k_shift"] = float(dk.mean())
    out["k_shift_spread"] = float(dk.max() - dk.min())
    # clone of the diagnostic against the code on both dumps
    for tag, st, f in (("none", s0, f0), ("solved", s1, f1)):
        ham, mom = sv.residuals(st, v, h, ng)
        mc = np.stack([f[c] for c in ("Mx", "My", "Mz")])
        out["clone_" + tag] = dict(dh=float(np.abs(ham - f["H"]).max()),
                                   dm=float(np.abs(mom - mc).max()),
                                   rms_h=rms(f["H"]), rms_m=float(np.sqrt((mc**2).sum(0).mean())),
                                   mean_m=[float(c.mean()) for c in mc],
                                   rms_m_null=float(np.sqrt((sv.null_part(mc, h, ng)**2).sum(0).mean())))
    # the twin from the member without the option
    tw, hist = sv.solve(s0, v, h, ng)
    chg_chi = rms(s1["chi"] - s0["chi"])
    chg_at = float(np.sqrt((k2.full(s1["at"] - s0["at"])**2).sum(axis=(0, 1)).mean()))
    out["changed"] = dict(rms_dchi=chg_chi, rms_dat=chg_at, rms_chi1=rms(s0["chi"] - 1.0),
                          rms_dk1=rms(s0["K"] - s0["K"].mean()))
    out["twin_minus_code"] = dict(
        chi=float(np.abs(tw["chi"] - s1["chi"]).max()),
        k=float(np.abs(tw["K"] - s1["K"]).max()),
        at=float(np.abs(tw["at"] - s1["at"]).max()))
    out["twin_rel"] = dict(chi=out["twin_minus_code"]["chi"]/chg_chi,
                           at=out["twin_minus_code"]["at"]/chg_at,
                           k=out["twin_minus_code"]["k"]/abs(out["k_shift"]))
    out["twin_history"] = hist
    out["code_history"] = code_history(ds)
    # Hamiltonian-only solve: how much of M it changes (third order)
    th, _ = sv.solve(s0, v, h, ng, momentum=False)
    m0 = sv.residuals(s0, v, h, ng)[1]
    mh = sv.residuals(th, v, h, ng)[1]
    out["h_only"] = dict(rms_m_before=float(np.sqrt((m0**2).sum(0).mean())),
                         rms_m_change=float(np.sqrt(((mh - m0)**2).sum(0).mean())))
    # the alternative completion: scalar (gradient) part of M2 into a second-order K
    kap = sv.first_symbol(n, h, ng)
    kk = (kap*kap).sum(axis=0)
    mk = np.stack([np.fft.fftn(c) for c in m0])
    lam = np.where(kk > 0.0, -1j*(kap*mk).sum(axis=0)/np.where(kk > 0.0, kk, 1.0), 0.0)
    k2nd = 1.5*np.fft.ifftn(lam).real
    out["alternative_k2"] = dict(rms=rms(k2nd), over_first_order=rms(k2nd)/out["changed"]["rms_dk1"])
    out["shell_dchi"] = shell_power(s1["chi"] - s0["chi"]).tolist()
    out["shell_chi1"] = shell_power(s0["chi"] - 1.0).tolist()
    return out


def shell_power(f):
    n = f.shape[0]
    fk = np.fft.fftn(f)/f.size
    m = np.fft.fftfreq(n, d=1.0/n).astype(int)
    n2 = m[:, None, None]**2 + m[None, :, None]**2 + m[None, None, :]**2
    return np.bincount(n2.ravel(), weights=(np.abs(fk)**2).ravel())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--none", action="append", required=True)
    ap.add_argument("--solved", action="append", required=True)
    ap.add_argument("--label", action="append", default=[])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = []
    for i, (dn, ds) in enumerate(zip(a.none, a.solved)):
        lab = a.label[i] if i < len(a.label) else os.path.basename(ds.rstrip("/"))
        res.append(case(dn, ds, lab))
    ok = True
    for r in res:
        # criteria of the journal (entry 3, T2): twin within 1e-13 (absolute: chi and K
        # are of order one) of the code; phi, Pi, gt_ij and the inhomogeneous part of K
        # untouched; clone of the diagnostic within rounding
        d = r["twin_minus_code"]
        c = (d["chi"] < 1e-13 and d["at"] < 1e-13 and d["k"] < 1e-13
             and r["phi_identical"] and r["pi_identical"]
             and r["gt_identical"] and r["k_shift_spread"] < 1e-14
             and r["clone_solved"]["dh"] < 1e-11 and r["clone_solved"]["dm"] < 1e-12)
        r["pass"] = bool(c)
        ok = ok and c
        print(r["label"], "PASS" if c else "FAIL", json.dumps(
            {k: r[k] for k in ("twin_rel", "twin_minus_code", "changed", "k_shift",
                               "k_shift_spread", "h_only", "alternative_k2",
                               "phi_identical", "pi_identical")}))
        print("   clone none", json.dumps(r["clone_none"]))
        print("   clone solved", json.dumps(r["clone_solved"]))
    with open(os.path.join(a.out, "t2_twin.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.15, top=0.96, wspace=0.26)
    cols = fs.series_colors(max(2, len(res)))
    for r, c in zip(res, cols):
        ht, hc = r["twin_history"], r["code_history"]
        ax[0].semilogy([q["it"] for q in hc], [q["rms_h"] for q in hc], "o-", color=c,
                       label=f"H, code, {r['label']}")
        ax[0].semilogy([q["it"] for q in ht], [q["rms_h"] for q in ht], "k+", ms=9)
        ax[0].semilogy([q["it"] for q in hc], [max(q["rms_m"], 1e-18) for q in hc], "s--",
                       color=c, label=f"M, code, {r['label']}")
        ax[0].semilogy([q["it"] for q in ht], [max(q["rms_m"], 1e-18) for q in ht], "kx", ms=7)
        p1, p0 = np.array(r["shell_dchi"]), np.array(r["shell_chi1"])
        n2 = np.arange(len(p1))
        s = p1 > 0
        ax[1].loglog(np.sqrt(n2[s]), np.sqrt(p1[s]), ".", color=c, ms=3,
                     label=f"change of chi, {r['label']}")
        s = p0 > 0
        ax[1].loglog(np.sqrt(n2[s]), np.sqrt(p0[s]), "x", color=c, ms=3, alpha=0.5,
                     label=f"chi - 1 before, {r['label']}")
    ax[0].set_xlabel("correction (black crosses: Python twin)")
    ax[0].set_ylabel("rms of the residual")
    ax[0].legend(fontsize=7)
    ax[1].set_xlabel(r"$|n|$")
    ax[1].set_ylabel("amplitude per shell")
    ax[1].legend(fontsize=7)
    fs.save(fig, os.path.join(a.out, "fig_t2_twin"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
