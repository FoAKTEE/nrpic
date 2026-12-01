#!/usr/bin/env python3
"""Own reader of the band strain for g3/scope_check2 (SCOPE_G3 A1, A2, A11, L1').

Everything here is mine except the definition of the "corrected" strain, which is the lead's
gauge piece (gw_diag gwdiag/gauge.py tt_strain_from_conformal) called as a definition.
- Dump parser: header lines (time, sizes, variable list, header offset), then per block
  10 int32 (index ranges, logical location, level), 6 location numbers, nvar x cells data.
- Band power: full complex FFT (numpy fftn, unnormalised) of the six h_ij = g~_ij - delta_ij;
  only modes with 1 <= rint(|n|) <= 8 are kept; per mode |P h P|^2 - |tr(P h)|^2/2 (the TT power,
  since Lambda h = P h P - P tr(P h)/2 and P is a rank-2 projector); sum / N^6 = box mean of
  h^TT_ij h^TT_ij in the band.
- Files' form: sum_n S_n/n^2, S_n = sum_shell p k^2 a/(32 pi rho_c), rho_c = 3/(8 pi);
  q = files' form / (c_f a band), c_f = k_f^2/(32 pi rho_c).
- An epoch a is read from the three dumps nearest in t to t(a) = 2 (sqrt(a) - 1): ln P quadratic in
  ln a through the three points (the lead: two dumps, linear).
Outputs own_band.json, own_band.png/pdf. Predictions: ../JOURNAL.md 2026-12-01 06:10.

    python3 own_band.py OUTDIR [--np 2]
"""
import argparse
import glob
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TRK, "gw_diag"))
import figstyle as fs                # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
DIRS = {"gd1": f"{S}/B-20261124-210431-6bf48af/bin", "Sa": f"{S}/B-20261201-123634-1957b7e/bin",
        "Sc": f"{S}/B-20261201-123636-e64750e/bin", "Sb": f"{S}/B-20261201-123637-2834ac3/bin",
        "L1p": f"{S}/B-20261201-123638-e75338d/bin", "zs1": f"{S}/B-20261123-014847-f295ab4/bin",
        "s028_zs": f"{S}/B-20261123-035002-bcc82bd/bin"}
L, NB = 8.0, 8
KF = 2*np.pi/L
RHO_C = 3.0/(8.0*np.pi)
CF = KF**2/(32*np.pi*RHO_C)
NAMES = ("z4c_gxx", "z4c_gxy", "z4c_gxz", "z4c_gyy", "z4c_gyz", "z4c_gzz")
IJ = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))
EPOCHS = (4.0, 8.0, 16.0, 25.0, 32.0, 49.0, 66.0)
SAME = (16.0, 25.0, 32.0, 49.0, 64.0, 100.0, 132.0)
LEAD = {"eta1": [-0.199, 0.021, 0.002, -0.059, -0.038, 0.179, 0.005],
        "eta2": [-0.199, 0.022, 0.002, -0.058, -0.038, 0.180, 0.004],
        "zero shift": [-0.199, 0.023, 0.004, -0.074],
        "R_l raw": [1.005, 0.965, 0.980, 1.002, 1.000, 1.001, 0.998],
        "R_l cor": [0.979, 0.968, 0.982, 0.999, 0.998, 1.000, 1.000]}
WAVE_LEAD = [-0.208, 0.013, -0.002, -0.035, -0.004, 0.164, 0.050]


def header(fn):
    with open(fn, "rb") as f:
        blob = f.read(8192)
    info, pos = {}, 0
    for line in blob.split(b"\n"):
        pos += len(line) + 1
        s = line.decode("latin-1").strip()
        key, _, val = s.partition("=")
        if s.startswith("variables:"):
            info["vars"] = s.split(":", 1)[1].split()
        elif key == "time":
            info["t"] = float(val)
        elif key == "size of location":
            info["ls"] = int(val)
        elif key == "size of variable":
            info["vs"] = int(val)
        elif key == "header offset":
            info["start"] = pos + int(val)
            return info
    raise ValueError(f"no header offset in {fn}")


def read_fields(fn):
    h = header(fn)
    nv, ls, vs = len(h["vars"]), h["ls"], h["vs"]
    data = np.fromfile(fn, dtype=np.uint8, offset=h["start"])
    ir = data[:24].view(np.int32)
    nx, ny, nz = ir[1] - ir[0] + 1, ir[3] - ir[2] + 1, ir[5] - ir[4] + 1
    cells = int(nx*ny*nz)
    blk = 40 + 6*ls + nv*cells*vs
    assert data.size % blk == 0
    dt = np.dtype(np.float64 if vs == 8 else np.float32)
    blocks = []
    for b in range(data.size//blk):
        o = b*blk
        hdr = data[o:o + 40].view(np.int32)
        assert hdr[9] == 0, "refined mesh"
        blocks.append((o + 40 + 6*ls, hdr[6:9].copy()))
    nb = np.max([bl[1] for bl in blocks], axis=0) + 1
    N = (int(nb[2]*nz), int(nb[1]*ny), int(nb[0]*nx))
    out = {}
    for name in NAMES:
        iv = h["vars"].index(name)
        arr = np.empty(N)
        for d0, lx in blocks:
            s = d0 + iv*cells*vs
            arr[lx[2]*nz:(lx[2] + 1)*nz, lx[1]*ny:(lx[1] + 1)*ny, lx[0]*nx:(lx[0] + 1)*nx] = \
                data[s:s + cells*vs].view(dt).reshape(nz, ny, nx)
        out[name] = arr
    return out, h["t"]


def band(hij, a):
    """hij: dict (i, j) -> real array [z, y, x]. Band power, files' form, q."""
    n = hij[0, 0].shape[0]
    f = np.fft.fftfreq(n, 1.0/n)
    NZ, NY, NX = np.meshgrid(f, f, f, indexing="ij")
    nn = np.sqrt(NX**2 + NY**2 + NZ**2)
    shell = np.rint(nn).astype(int)
    sel = (shell >= 1) & (shell <= NB)
    kv = np.stack([NX[sel], NY[sel], NZ[sel]], axis=1)            # (m, 3), x y z
    H = np.zeros((kv.shape[0], 3, 3), complex)
    for (i, j) in IJ:
        F = np.fft.fftn(hij[i, j])[sel]
        H[:, i, j] = F
        H[:, j, i] = F
    e = kv/np.linalg.norm(kv, axis=1)[:, None]
    P = np.eye(3)[None] - e[:, :, None]*e[:, None, :]
    PHP = P @ H @ P
    trPH = np.einsum("mii->m", P @ H)
    p = (np.abs(PHP)**2).sum(axis=(1, 2)) - 0.5*np.abs(trPH)**2
    p = p/float(n)**6
    k2 = (KF**2)*(kv**2).sum(1)
    sh = shell[sel]
    exact = float(p.sum())
    form = float(sum((p[sh == m]*k2[sh == m]).sum()*a/(32*np.pi*RHO_C)/m**2 for m in range(1, NB + 1)))
    return {"band": exact, "form": form, "q": form/(CF*a*exact) if exact > 0 else None}


def tests():
    """G-0: plane TT waves of known band power and shell weight."""
    n, A = 32, 1e-3
    x = (np.arange(n) + 0.5)*L/n
    Z, Y, X = np.meshgrid(x, x, x, indexing="ij")
    out = {}
    w = A*np.cos(2*KF*Z)                                      # axis mode of shell 2: q = 1
    h = {ij: np.zeros((n, n, n)) for ij in IJ}
    h[0, 0], h[1, 1] = w, -w
    r = band(h, 1.0)
    out["axis_shell2"] = {"band/A^2 - 1": r["band"]/A**2 - 1, "q - 1": r["q"] - 1}
    w = A*np.cos(KF*(X + Y))                                  # (1,1,0): shell 1, q = 2
    e1, e2 = np.array([0, 0, 1.0]), np.array([1.0, -1.0, 0])/np.sqrt(2)
    pol = np.outer(e1, e1) - np.outer(e2, e2)
    h = {(i, j): pol[i, j]*w for (i, j) in IJ}
    r = band(h, 1.0)
    out["oblique_shell1"] = {"band/A^2 - 1": r["band"]/A**2 - 1, "q - 2": r["q"] - 2}
    out["holds"] = bool(all(abs(v) < 1e-12 for d in out.values() if isinstance(d, dict) for v in d.values()))
    return out


_IDX = {}


def index(m):
    if m not in _IDX:
        rows = []
        for fn in sorted(glob.glob(os.path.join(DIRS[m], "pop.z4cd.*.bin"))):
            rows.append((header(fn)["t"], fn))
        _IDX[m] = sorted(rows)
    return _IDX[m]


def nearest3(m, a):
    t = 2*(np.sqrt(a) - 1)
    rows = index(m)
    tt = np.array([r[0] for r in rows])
    i = np.argsort(np.abs(tt - t))[:3]
    assert np.abs(tt[i] - t).max() < 0.6, (m, a)
    return [rows[j][1] for j in sorted(i)]


def job(arg):
    fn, corrected = arg
    g, t = read_fields(fn)
    a = (1 + t/2)**2
    raw = {ij: g[nm] - (1.0 if ij[0] == ij[1] else 0.0) for nm, ij in zip(NAMES, IJ)}
    r = {"file": fn, "t": t, "a": a, "raw": band(raw, a)}
    if corrected:
        from gwdiag import gauge
        from gwdiag.grid import Grid
        n = raw[0, 0].shape[0]
        gt = np.empty((3, 3, n, n, n))
        for (i, j), v in raw.items():
            gt[i, j] = v + (1.0 if i == j else 0.0)
            gt[j, i] = gt[i, j]
        s = gauge.tt_strain_from_conformal(gt, Grid((n, n, n), (L, L, L), (0.0, 0.0, 0.0)))
        r["cor"] = band({ij: s["corrected"][ij[0], ij[1]] for ij in IJ}, a)
    return r


def at(rows, a, kind, key="band"):
    la = np.log([r["a"] for r in rows])
    lp = np.log([r[kind][key] for r in rows])
    return float(np.exp(np.polyval(np.polyfit(la, lp, 2), np.log(a))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=2)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    res = {"tests": tests()}
    print("G-0", res["tests"], flush=True)
    pairs = {"eta1": ("Sa", "gd1", EPOCHS), "eta2": ("Sc", "Sb", EPOCHS),
             "zero shift": ("s028_zs", "zs1", EPOCHS[:4])}
    same = {"R_l": ("L1p", "gd1", True), "eta 0.014 (Sb/gd1)": ("Sb", "gd1", False)}
    plan, need = {}, []
    for name, (m28, m14, eps) in pairs.items():
        for e in eps:
            f28, f14 = nearest3(m28, e), nearest3(m14, 2*e)
            need.append(("rrel", name, e, f28, f14))
            for fn in f28 + f14:
                plan[fn] = plan.get(fn, False)
    for name, (m1, m0, cor) in same.items():
        for e in SAME:
            f1, f0 = nearest3(m1, e), nearest3(m0, e)
            need.append(("same", name, e, f1, f0))
            for fn in f1 + f0:
                plan[fn] = plan.get(fn, False) or cor
    jobs = sorted(plan.items(), key=lambda x: -x[1])           # corrected (slow) first
    print(f"{len(jobs)} dumps, {sum(c for _, c in jobs)} with the corrected strain", flush=True)
    with Pool(args.np) as p:
        rows = {r["file"]: r for r in p.imap_unordered(job, jobs)}
    res["R_rel"], res["same"], res["q"] = {}, {}, {}
    for kind, name, e, f1, f0 in need:
        r1, r0 = [rows[f] for f in f1], [rows[f] for f in f0]
        if kind == "rrel":
            P28, P14 = at(r1, e, "raw"), at(r0, 2*e, "raw")
            F28, F14 = at(r1, e, "raw", "form"), at(r0, 2*e, "raw", "form")
            res["R_rel"].setdefault(name, []).append({
                "a": e, "R": float(np.sqrt(P28/P14)/4 - 1),
                "R_files_form": float(np.sqrt(F28/F14)/4 - 1),
                "R_form_over_cf_a": float(np.sqrt((F28/(CF*e))/(F14/(CF*2*e)))/4 - 1),
                "q28": F28/(CF*e*P28), "q14_2a": F14/(CF*2*e*P14)})
        else:
            row = {"a": e, "raw": float(np.sqrt(at(r1, e, "raw")/at(r0, e, "raw")))}
            if "cor" in r1[0] and "cor" in r0[0]:
                row["cor"] = float(np.sqrt(at(r1, e, "cor")/at(r0, e, "cor")))
            res["same"].setdefault(name, []).append(row)
    # verdicts
    v = {}
    e1 = [x["R"] for x in res["R_rel"]["eta1"]]
    e2 = [x["R"] for x in res["R_rel"]["eta2"]]
    v["G-a own - lead (eta1)"] = [a - b for a, b in zip(e1, LEAD["eta1"])]
    v["G-a holds"] = all(abs(x) <= 0.003 for x in v["G-a own - lead (eta1)"])
    v["G-a refuted"] = any(abs(x) > 0.01 for x in v["G-a own - lead (eta1)"])
    v["G-b eta2 - eta1"] = [b - a for a, b in zip(e1, e2)]
    v["G-b holds"] = all(abs(x) <= 0.003 for x in v["G-b eta2 - eta1"])
    v["zero shift own - lead"] = [x["R"] - y for x, y in zip(res["R_rel"]["zero shift"], LEAD["zero shift"])]
    rl = res["same"]["R_l"]
    v["G-c raw own - lead"] = [x["raw"] - y for x, y in zip(rl, LEAD["R_l raw"])]
    v["G-c cor own - lead"] = [x.get("cor", np.nan) - y for x, y in zip(rl, LEAD["R_l cor"])]
    v["G-c holds"] = all(abs(x) <= 0.003 for x in v["G-c raw own - lead"] + v["G-c cor own - lead"])
    v["G-c refuted"] = any(abs(x) > 0.01 for x in v["G-c raw own - lead"] + v["G-c cor own - lead"])
    qd = [x["q28"]/x["q14_2a"] - 1 for x in res["R_rel"]["eta1"]]
    rd = [x["R_form_over_cf_a"] - x["R"] for x in res["R_rel"]["eta1"]]
    v["G-d q28/q14 - 1 (eta1)"] = qd
    v["G-d R(form/cf a) - R(exact) (eta1)"] = rd
    v["G-d holds"] = max(abs(x) for x in qd) >= 0.03 and max(abs(x) for x in rd) >= 0.02
    v["G-d refuted"] = max(abs(x) for x in qd) < 0.03 and max(abs(x) for x in rd) < 0.02
    v["Delta R vs lead's R^{N,wave} (own eta1)"] = [a - b for a, b in zip(e1, WAVE_LEAD)]
    res["verdict"] = v
    json.dump(res, open(os.path.join(args.out, "own_band.json"), "w"), indent=1, default=float)
    print(json.dumps(v, indent=1, default=float), flush=True)
    # figure
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    for name, mk in (("eta1", "o-"), ("eta2", "s--"), ("zero shift", "d-.")):
        rr = res["R_rel"][name]
        ax[0].plot([x["a"] for x in rr], [x["R"] for x in rr], mk, label=f"own, {name}")
    ax[0].plot(EPOCHS, LEAD["eta1"], "kx", ms=8, label=r"lead, $\eta$ = 1")
    ax[0].plot(EPOCHS, WAVE_LEAD, ":", c="0.5", label=r"$R^{N,\rm wave}$ (lead)")
    rr = res["R_rel"]["eta1"]
    ax[0].plot([x["a"] for x in rr], [x["R_form_over_cf_a"] for x in rr], "v:", c="0.3",
               label=r"$\eta$ = 1, files' form / $(c_f a)$")
    ax[0].axhline(0, c="k", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a (0.028 member; 0.014 at 2a)")
    ax[0].set_ylabel(r"$R_{\rm rel}$ (raw band, 1 ppc)")
    ax[0].set_title("A1, A2: own band reader")
    ax[0].legend(fontsize=7)
    ax[1].plot(EPOCHS, v["G-b eta2 - eta1"], "o-", label=r"$R(\eta=2) - R(\eta=1)$, own")
    ax[1].plot(EPOCHS, v["G-a own - lead (eta1)"], "s--", label=r"own - lead, $\eta$ = 1")
    ax[1].plot(EPOCHS, qd, "^:", label=r"$q_{0.028}(a)/q_{0.014}(2a) - 1$")
    ax[1].axhline(0, c="k", lw=0.6)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel("difference")
    ax[1].set_title("eta leg, reader agreement, shell weight")
    ax[1].legend(fontsize=7)
    for key, mk in (("raw", "o-"), ("cor", "s--")):
        ax[2].plot([x["a"] for x in rl], [x.get(key, np.nan) for x in rl], mk, label=f"R_l own, {key}")
    ax[2].plot(SAME, LEAD["R_l cor"], "kx", ms=8, label="R_l lead, cor")
    sb = res["same"]["eta 0.014 (Sb/gd1)"]
    ax[2].plot([x["a"] for x in sb], [x["raw"] for x in sb], "^:", label=r"$\eta$ 2/1 at 0.014, raw")
    ax[2].axhspan(0.98, 1.02, color="0.92", label="L2 band")
    ax[2].axhline(1, c="k", lw=0.6)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel(r"$h_B$ ratio at equal $a$")
    ax[2].set_title("lapse leg (L1'/gd1)")
    ax[2].legend(fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"own_band.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
