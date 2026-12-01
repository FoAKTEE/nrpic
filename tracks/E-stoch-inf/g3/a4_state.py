#!/usr/bin/env python3
"""A4 of SCOPE 4d.9 and the A8 record (lead of E-stoch-inf, batch 48; predictions g3/JOURNAL.md entry 22).

A4: the box's d phi and d Pi at N_f (final dump of each baseline member of pairs 0-127, box means removed),
mapped to the reference's units, against the (phi, varpi) state that ref_spec.py records for every path of the
lattice variant sigma = 0.01 at N_f (ref_inflection_samples.npz, columns 3 and 4; 'state_Nf' of the json).
Unit map (entry 22): phi_ref = S phi_code, varpi_ref = S H* Pi_code, S = sqrt(8 pi), H* from usr_reference.json.
Estimator (A5): per pair the mean of its two members' moments; mean and standard error over the pairs.

A8 record: rms(alpha - 1) at N_f of the K-driven members k000, k001, and H int (alpha - 1) dt per cell estimated
as (phi_k - phi_twin)/(dphi/dN) against the geodesic twin with the same seed and amplitude (first order).

Reads only phi, Pi (and alpha) from each dump by offset; the first member is checked bit for bit against
g3/zeta_verify/scripts/zv_lib.read_dump inside the run.

Usage: a4_state.py OUT --read DIR ... --ref DIR ... --pairs 0-127 [--workers 3]
                       [--kd KDIR:TWINDIR ...] [--hstar-json usr/results/usr_reference.json]
"""
import argparse
import json
import os
import struct
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zeta_verify", "scripts"))
from pairs_g3 import load_members, parse_pairs  # noqa: E402

S = float(np.sqrt(8.0 * np.pi))
DUMP = "usr.sf.00001.dump"
BLOCK = 100000


def read_vars(path, want):
    """Selected variables of a one-block NRSFDMP2 dump, read by offset (layout of zv_lib.read_dump)."""
    with open(path, "rb") as fh:
        head = fh.read(72)
        magic = head[:8].decode()
        if magic != "NRSFDMP2":
            raise ValueError(f"{path}: magic {magic!r}")
        nmb, nx1, nx2, nx3, nvar, cycle, nnoise = struct.unpack_from("<7q", head, 8)
        (time,) = struct.unpack_from("<d", head, 64)
        names = [fh.read(16).split(b"\0", 1)[0].decode() for _ in range(nvar)]
    if nmb != 1:
        raise ValueError(f"{path}: {nmb} blocks (one expected)")
    ncell = nx1 * nx2 * nx3
    off0 = 72 + 16 * nvar + 32 + 48
    if os.path.getsize(path) != off0 + 8 * nvar * ncell:
        raise ValueError(f"{path}: size does not match the header")
    out = {}
    for nm in want:
        v = names.index(nm)
        out[nm] = np.fromfile(path, dtype="<f8", count=ncell, offset=off0 + 8 * v * ncell).reshape(nx3, nx2, nx1)
    return out, dict(time=time, cycle=cycle, nx=(nx1, nx2, nx3), names=names)


def mom(x):
    c = x - x.mean()
    v = float(np.mean(c * c))
    return dict(mean=float(x.mean()), var=v, skew=float(np.mean(c ** 3) / v ** 1.5),
                exkurt=float(np.mean(c ** 4) / v ** 2 - 3.0))


def member(args):
    lab, path, hstar = args
    f, h = read_vars(path, ("phi", "Pi"))
    ph = S * f["phi"].astype(np.float64)
    w = S * hstar * f["Pi"].astype(np.float64)
    mp, mw = mom(ph), mom(w)
    cp, cw = ph - ph.mean(), w - w.mean()
    corr = float(np.mean(cp * cw) / np.sqrt(np.mean(cp * cp) * np.mean(cw * cw)))
    return lab, dict(path=path, time=h["time"], cycle=h["cycle"], phi=mp, varpi=mw, corr=corr)


def ref_state(ref_dirs):
    """Pooled reference state at N_f from the samples (block standard errors) and the json values."""
    blocks, js = [], []
    for d in ref_dirs:
        z = np.load(os.path.join(d, "ref_inflection_samples.npz"))["s0.01_lattice"]
        ph, w = z[:, 2], z[:, 3]
        ok = np.isfinite(ph) & np.isfinite(w)
        ph, w = ph[ok], w[ok]
        for b in range(ph.size // BLOCK):
            sl = slice(b * BLOCK, (b + 1) * BLOCK)
            p, q = mom(ph[sl]), mom(w[sl])
            cp, cq = ph[sl] - ph[sl].mean(), w[sl] - w[sl].mean()
            blocks.append(dict(phi_mean=p["mean"], phi_var=p["var"], phi_skew=p["skew"], phi_exkurt=p["exkurt"],
                               varpi_mean=q["mean"], varpi_var=q["var"], varpi_skew=q["skew"],
                               varpi_exkurt=q["exkurt"],
                               corr=float(np.mean(cp * cq) / np.sqrt(np.mean(cp * cp) * np.mean(cq * cq)))))
        for fn in os.listdir(d):
            if fn.startswith("ref_inflection") and fn.endswith(".json"):
                js.append(json.load(open(os.path.join(d, fn)))["s0.01_lattice"]["state_Nf"])
    out = {k: (float(np.mean([b[k] for b in blocks])),
               float(np.std([b[k] for b in blocks], ddof=1) / np.sqrt(len(blocks)))) for k in blocks[0]}
    out["n_blocks"], out["n_paths"] = len(blocks), len(blocks) * BLOCK
    out["json_state_Nf"] = js
    return out


def kd_record(kdir, twin, hstar, dphidN, sigma_lin):
    fk, hk = read_vars(os.path.join(kdir, DUMP), ("phi", "alpha"))
    ft, ht = read_vars(os.path.join(twin, DUMP), ("phi",))
    am1 = fk["alpha"] - 1.0
    dphi = S * (fk["phi"] - ft["phi"])                  # reference units
    dN = dphi / dphidN                                   # first order: H int (alpha - 1) dt per cell
    hist = np.loadtxt(os.path.join(kdir, "usr.sf.hst"))
    t, a = hist[:, 0], hist[:, 6]                        # [1]=time, [7]=<alpha>
    uni = float(np.trapezoid(a - 1.0, t))                    # code time unit 1/H*: H* int (<alpha> - 1) dt
    return dict(kdir=kdir, twin=twin, t_k=hk["time"], t_twin=ht["time"],
                rms_alpha_m1=float(np.sqrt(np.mean(am1 ** 2))), mean_alpha_m1=float(am1.mean()),
                rms_alpha_m1_nomean=float(np.std(am1)),
                rms_HintA_over_sigma=float(np.sqrt(np.mean(dN ** 2)) / sigma_lin),
                rms_HintA_nomean_over_sigma=float(np.std(dN) / sigma_lin),
                mean_HintA=float(dN.mean()), Hstar_int_mean_alpha_m1=uni,
                Hstar_int_mean_alpha_m1_over_sigma=uni / sigma_lin)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--read", action="append", required=True)
    ap.add_argument("--ref", action="append", required=True)
    ap.add_argument("--pairs", default="0-127")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--kd", action="append", default=[])
    ap.add_argument("--hstar-json", default=os.path.join(TRK, "usr", "results", "usr_reference.json"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    hstar = float(json.load(open(a.hstar_json))["T1"]["H_star"])
    mem = load_members(a.read)
    pairs = parse_pairs(a.pairs)
    jobs = []
    for i in pairs:
        for s in "pm":
            lab = f"{s}{i:03d}"
            jobs.append((lab, os.path.join(mem[lab]["run"], DUMP), hstar))
    # reader check: the first member bit for bit against zv_lib.read_dump
    import zv_lib
    full, _ = zv_lib.read_dump(jobs[0][1])
    part, _ = read_vars(jobs[0][1], ("phi", "Pi"))
    check = dict(member=jobs[0][0], phi_identical=bool(np.array_equal(full["phi"], part["phi"])),
                 Pi_identical=bool(np.array_equal(full["Pi"], part["Pi"])))
    del full
    print("reader check", check, flush=True)
    with Pool(a.workers) as pool:
        res = dict(pool.map(member, jobs, chunksize=4))
    json.dump(res, open(os.path.join(a.out, "members.json"), "w"), indent=1)
    ref = ref_state(a.ref)
    bg = json.load(open(os.path.join(a.ref[0], [f for f in os.listdir(a.ref[0])
                                                 if f.startswith("ref_inflection") and f.endswith(".json")][0])))
    bgNf = bg["background"]["N=13"]
    dphidN = float(bgNf["dphidN"])
    # per pair
    keys = [("phi", "var"), ("phi", "skew"), ("phi", "exkurt"), ("varpi", "var"), ("varpi", "skew"),
            ("varpi", "exkurt")]
    per = {f"{q}_{m}": np.array([(res[f"p{i:03d}"][q][m] + res[f"m{i:03d}"][q][m]) / 2 for i in pairs])
           for q, m in keys}
    per["corr"] = np.array([(res[f"p{i:03d}"]["corr"] + res[f"m{i:03d}"]["corr"]) / 2 for i in pairs])
    n = len(pairs)
    box = {k: (float(v.mean()), float(v.std(ddof=1) / np.sqrt(n))) for k, v in per.items()}
    cmp_ = {}
    for q in ("phi", "varpi"):
        bv, bs = box[f"{q}_var"]
        rv, rs = ref[f"{q}_var"]
        r = bv / rv - 1.0
        se = float(np.hypot(bs / rv, bv * rs / rv ** 2))
        cmp_[f"{q}_var_ratio_m1"] = (float(r), se, float(r / se))
        bk, bks = box[f"{q}_skew"]
        rk, rks = ref[f"{q}_skew"]
        se = float(np.hypot(bks, rks))
        cmp_[f"{q}_skew_diff"] = (float(bk - rk), se, float((bk - rk) / se))
    # map check (A4-0): box means per member against the reference means
    mphi = np.array([res[l]["phi"]["mean"] for l in sorted(res)])
    mvar = np.array([res[l]["varpi"]["mean"] for l in sorted(res)])
    cmp_["map_phi_mean_maxabs_minus_ref"] = float(np.max(np.abs(mphi - ref["phi_mean"][0])))
    cmp_["map_varpi_mean_maxrel_minus_ref"] = float(np.max(np.abs(mvar / ref["varpi_mean"][0] - 1.0)))
    cmp_["map_phi_mean_minus_background"] = (float(mphi.mean() - bgNf["phi"]), float(mphi.std()))
    cmp_["min_member_corr"] = float(min(res[l]["corr"] for l in res))
    cmp_["skew_varpi_entry4_below_0p005"] = bool(abs(box["varpi_skew"][0]) < 0.005)
    cmp_["skew_phi_entry4_below_0p005"] = bool(abs(box["phi_skew"][0]) < 0.005)
    sigma_lin = None
    for d in a.read:
        for fn in os.listdir(d):
            if fn.endswith(".json") and fn[0] in "pmb" and fn[1:-5].isdigit():
                sigma_lin = float(json.load(open(os.path.join(d, fn)))["sigma_lin"])
                break
        if sigma_lin:
            break
    kd = [kd_record(*s.split(":"), hstar, dphidN, sigma_lin) for s in a.kd]
    doc = dict(units=dict(S=S, Hstar=hstar, phi_ref="S phi_code", varpi_ref="S Hstar Pi_code"),
               reader_check=check, n_pairs=n, box=box, ref=ref, background_Nf=bgNf, compare=cmp_, a8=kd,
               sigma_lin=sigma_lin)
    json.dump(doc, open(os.path.join(a.out, "a4.json"), "w"), indent=1)
    np.savez(os.path.join(a.out, "a4_pairs.npz"), pairs=np.array(pairs), **per)
    figure(a.out, per, box, ref, mphi, mvar, bgNf, cmp_)
    print(json.dumps(dict(compare=cmp_, box=box, a8=kd), indent=1))


def figure(out, per, box, ref, mphi, mvar, bgNf, cmp_):
    sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.3))
    x = np.arange(per["phi_var"].size)
    for q, c, lab in (("phi", fs.SERIES[0], r"$\delta\phi$"), ("varpi", fs.SERIES[1], r"$\delta\varpi$")):
        ax[0].plot(x, per[f"{q}_var"] / ref[f"{q}_var"][0] - 1, ".", ms=3, color=c, label=lab)
        r, se, _ = cmp_[f"{q}_var_ratio_m1"]
        ax[0].axhspan(r - se, r + se, color=c, alpha=0.25, lw=0)
    ax[0].axhline(0.0, color="k", lw=0.6)
    ax[0].axhspan(0.00303 - 0.0006, 0.00303 + 0.0006, color="0.6", alpha=0.25, lw=0, label=r"(V): $\zeta$ excess")
    ax[0].set_xlabel("pair")
    ax[0].set_ylabel(r"var$_{\rm box}$/var$_{\rm ref}$ $-$ 1 (pair mean)")
    ax[0].legend(frameon=False, fontsize=7)
    names = [r"skew $\delta\phi$", r"skew $\delta\varpi$"]
    for j, q in enumerate(("phi", "varpi")):
        ax[1].errorbar([j - 0.08], [box[f"{q}_skew"][0]], yerr=[box[f"{q}_skew"][1]], fmt="o", color=fs.SERIES[0],
                       label="box (128 pairs)" if j == 0 else None)
        ax[1].errorbar([j + 0.08], [ref[f"{q}_skew"][0]], yerr=[ref[f"{q}_skew"][1]], fmt="s", color=fs.SERIES[2],
                       label=r"reference ($8\times10^6$)" if j == 0 else None)
    ax[1].set_xticks([0, 1])
    ax[1].set_xticklabels(names)
    ax[1].axhline(0.0, color="k", lw=0.6)
    ax[1].set_ylabel("skewness at $N_f$")
    ax[1].legend(frameon=False, fontsize=7)
    ax[2].plot((mphi - ref["phi_mean"][0]) / np.sqrt(ref["phi_var"][0]), ".", ms=3, color=fs.SERIES[0],
               label=r"$(\langle\phi\rangle - \bar\phi_{\rm ref})/{\rm sd}$")
    ax[2].plot(mvar / ref["varpi_mean"][0] - 1, ".", ms=3, color=fs.SERIES[1],
               label=r"$\langle\varpi\rangle/\bar\varpi_{\rm ref} - 1$")
    ax[2].axhline(0.0, color="k", lw=0.6)
    ax[2].set_xlabel("member")
    ax[2].set_ylabel("box means against the reference")
    ax[2].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"fig_a4_state.{ext}"), dpi=150)


if __name__ == "__main__":
    main()
