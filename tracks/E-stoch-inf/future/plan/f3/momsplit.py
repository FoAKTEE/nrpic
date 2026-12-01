"""F3, cheapest reading from existing dumps: the split of the momentum constraint per lattice shell.

Track E package future/plan, JOURNAL entry 1 (predictions F3-P1..P4). For every dump of the 64^3
paper-design runs M64S (quadratic, slow roll) and M64U (inflection, USR) of run
E-20261123-020704-2b99463 (release card build core-v0.6), per shell |n|^2 of the FFT grid:

  D_i = d_j At_ij            anisotropic term (dropped by the separate-universe / HJ constraint)
  I_i = -(2/3) d_i K         isotropic term
  S_i = s Pi d_i phi         matter momentum density (sign s fixed by the smaller residual)
  r_M   = sum|D|^2 / sum|I|^2                       (the F3 ratio)
  idn   = r_M / (1.5 sum At_ij At_ij* / sum |dK|^2)  (the linear scalar-mode identity, F3-P1)
  res   = sum|D + I - 8 pi S|^2 / sum|I|^2          (linear momentum constraint residual, F3-P4)
  resM  = sum|M_code|^2 / sum|I|^2                  (the code's own residual M_i of the dump)

with continuum (spectral) derivatives and, as a check, the sixth-order stencil wave number. At_ij is
the conformal trace-free extrinsic curvature of the dump; on a uniform chi the mixed-index physical
A^j_i equals it, so D_i + I_i = 8 pi S_i is the linear momentum constraint in these variables.
The box has L = 2 pi (k_f = 1), so k = |n|; a and H are those of the lockstep record (.modes).

usage: momsplit.py OUTDIR [--labels M64S M64U] [--every 1]
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../../../.."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic.scalar_field import read_dump, read_modes  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
RUNS = {"M64S": ("E-20261123-020704-2b99463", "M64S", "sr", 256),
        "M64U": ("E-20261123-020704-2b99463", "M64U", "usr", 256)}
AIJ = ["Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]


def stencil_k(n, N):
    kh = 2.0*np.pi*n/N
    return (1.5*np.sin(kh) - 0.3*np.sin(2*kh) + np.sin(3*kh)/30.0)*N/(2.0*np.pi)


def shell_sum(x2, n2flat, nmax2):
    return np.bincount(n2flat, weights=x2.ravel(), minlength=nmax2 + 1)


def analyse_dump(path, modes_path):
    d = read_dump(path)
    f = d["fields"]
    N = f["phi"].shape[0]
    hdr, _ = read_modes(modes_path)
    a, H = hdr["a"], hdr["H"]
    n1 = np.fft.fftfreq(N, d=1.0/N)
    nz = np.fft.rfftfreq(N, d=1.0/N)
    NX, NY, NZ = np.meshgrid(n1, n1, nz, indexing="ij")
    n2 = (NX**2 + NY**2 + NZ**2).round().astype(np.int64)
    # rfft weights: planes 0 < nz < N/2 stand for two modes
    w = np.full(nz.shape, 2.0)
    w[0] = 1.0
    if N % 2 == 0:
        w[-1] = 1.0
    W = np.broadcast_to(w, n2.shape)
    nmax2 = int(n2.max())
    fk = {}
    for name in ["phi", "Pi", "K"] + AIJ:
        x = f[name]
        fk[name] = np.fft.rfftn(x - x.mean())
    out = {"time": d["time"], "cycle": d["cycle"], "a": a, "H": H, "N_efold": float(np.log(a))}
    have_M = all(m in f for m in ("Mx", "My", "Mz"))
    for kind in ("cont", "sten"):
        if kind == "cont":
            kx, ky, kz = NX, NY, NZ
        else:
            kx, ky, kz = stencil_k(NX, N), stencil_k(NY, N), stencil_k(NZ, N)
        kv = (kx, ky, kz)
        A = {"xx": fk["Axx"], "xy": fk["Axy"], "xz": fk["Axz"], "yy": fk["Ayy"],
             "yz": fk["Ayz"], "zz": fk["Azz"]}
        Am = [[A["xx"], A["xy"], A["xz"]], [A["xy"], A["yy"], A["yz"]], [A["xz"], A["yz"], A["zz"]]]
        D = [1j*(kv[0]*Am[i][0] + kv[1]*Am[i][1] + kv[2]*Am[i][2]) for i in range(3)]
        I = [-(2.0/3.0)*1j*kv[i]*fk["K"] for i in range(3)]
        # matter momentum density in real space with the same derivative, then FFT
        phik = fk["phi"]
        dphi = [np.fft.irfftn(1j*kv[i]*phik, s=f["phi"].shape) for i in range(3)]
        Sk = [np.fft.rfftn(f["Pi"]*dphi[i]) for i in range(3)]
        sD = sum(np.abs(D[i])**2 for i in range(3))*W
        sI = sum(np.abs(I[i])**2 for i in range(3))*W
        res = {}
        for s in (+1.0, -1.0):
            r = sum(np.abs(D[i] + I[i] - 8*np.pi*s*Sk[i])**2 for i in range(3))*W
            res[s] = shell_sum(r, n2.ravel(), nmax2)
        PD = shell_sum(sD, n2.ravel(), nmax2)
        PI = shell_sum(sI, n2.ravel(), nmax2)
        out[kind] = {"PD": PD.tolist(), "PI": PI.tolist(), "res_p": res[1.0].tolist(),
                     "res_m": res[-1.0].tolist()}
    # identity of F3-P1 (continuum): P_Kt = sum At_ij At_ij* (off-diagonals twice), P_K = |dK|^2
    pkt = (np.abs(fk["Axx"])**2 + np.abs(fk["Ayy"])**2 + np.abs(fk["Azz"])**2
           + 2*(np.abs(fk["Axy"])**2 + np.abs(fk["Axz"])**2 + np.abs(fk["Ayz"])**2))*W
    pk = np.abs(fk["K"])**2*W
    out["PKt"] = shell_sum(pkt, n2.ravel(), nmax2).tolist()
    out["PK"] = shell_sum(pk, n2.ravel(), nmax2).tolist()
    if have_M:
        mk = sum(np.abs(np.fft.rfftn(f[m] - f[m].mean()))**2 for m in ("Mx", "My", "Mz"))*W
        out["PM"] = shell_sum(mk, n2.ravel(), nmax2).tolist()
    out["count"] = shell_sum(W.astype(float), n2.ravel(), nmax2).tolist()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--labels", nargs="+", default=["M64S", "M64U"])
    ap.add_argument("--every", type=int, default=1)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    for lab in args.labels:
        rid, sub, base, nmax2 = RUNS[lab]
        rdir = os.path.join(SCR, rid, sub)
        dumps = sorted(x for x in os.listdir(rdir) if x.startswith(base + ".sf.") and x.endswith(".dump"))
        recs = []
        for i, name in enumerate(dumps[::args.every]):
            p = os.path.join(rdir, name)
            rec = analyse_dump(p, p.replace(".dump", ".modes"))
            rec["dump"] = name
            recs.append(rec)
            print(f"{lab} {name} t={rec['time']:.4f} N={rec['N_efold']:.3f}", flush=True)
        with open(os.path.join(args.outdir, f"momsplit_{lab}.json"), "w") as fp:
            json.dump({"label": lab, "run": rid, "sub": sub, "nmax2": nmax2, "records": recs}, fp)


if __name__ == "__main__":
    main()
