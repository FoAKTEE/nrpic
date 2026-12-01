#!/usr/bin/env python3
"""Step (3) of tensor/audit_check: recompute the ten "ours" rows of tensor/spec/AUDIT.md section 3
from the run outputs, with a reader of this package (no code of repro/figs or python/nrpic used).

Dump layout NRSFDMP2 (coord/INTERFACES/scalar_field_2.md section 4): 8 bytes magic; int64 nmb,
nx1, nx2, nx3, nvar, cycle, nnoise; double time; nvar names of 16 bytes; per MeshBlock int64 level,
lx1, lx2, lx3, double x1min..x3max, then nvar arrays nx3 x nx2 x nx1 (x fastest). Records
`<base>.sf.con.hst`: [1] time [3] e-folds [4] <|H|/[H]> [7] <|M|/[M]>.

Writes rows.json and fig_rows.png into --out.
"""
import argparse
import json
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
SR_DIR = SCR + "/E-20261121-202935-31520bc/P256"     # P256v6 (same bits as RSF256 at N_f)
USR_DIR = SCR + "/E-20261123-021204-2f573ec"         # USF256
LADDER = SCR + "/E-20261123-020704-2b99463"          # C32S, C64S, C128S (card, release v0.6)
CL256S = SCR + "/E-20261123-090727-4b6e5a5"
FL128H = SCR + "/E-20261125-041742-71d74fb"
FL256H = SCR + "/E-20261125-115534-8414659"
TWO_PI_34 = (2 * math.pi) ** 0.75

# the audit's rows: (label, ours as quoted, P1 as read by the audit, order n)
AUDIT = [
    ("SR dphi/phi_b 68% at N_f", 2.88e-7, 1.0e-6, 1),
    ("SR dPi/Pi_b before entry", 1.5e-5, 0.6e-4, 1),
    ("SR R^NR 68% at N_f", 2.28e-5, 0.8e-4, 1),
    ("USR dphi/phi_b at N=2", 8.5e-6, 2e-5, 1),
    ("USR dK/K_b near N=1.8", 4.2e-7, 0.95e-6, 1),
    ("USR dPi/Pi_b late", 1.24e-2, 5e-2, 1),
    ("USR R^NR 68% late", 0.89, 3.4, 1),
    ("USR R^NR 100% band", 4.57, 18.0, 1),
    ("SR <|M|/[M]> plateau", 5e-6, 1.5e-5, 1),
    ("SR <|H|/[H]> plateau", 5e-13, 2e-11, 2),
]


class Dump:
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            magic = f.read(8)
            if magic != b"NRSFDMP2":
                raise ValueError("not NRSFDMP2: %r" % magic)
            nmb, nx1, nx2, nx3, nvar, cyc, nnoise = struct.unpack("<7q", f.read(56))
            self.time = struct.unpack("<d", f.read(8))[0]
            self.names = [f.read(16).rstrip(b"\0").decode() for _ in range(nvar)]
            self.head = f.tell()
        if nmb != 1:
            raise ValueError("reader handles one MeshBlock only, file has %d" % nmb)
        self.shape = (nx3, nx2, nx1)
        self.cycle = cyc
        self.nbytes = nx1 * nx2 * nx3 * 8

    def read(self, name):
        v = self.names.index(name)
        off = self.head + 80 + v * self.nbytes
        a = np.fromfile(self.path, dtype="<f8", count=self.nbytes // 8, offset=off)
        return a.reshape(self.shape)


def con_record(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            if line.startswith("#") or not line.strip():
                continue
            rows.append([float(x) for x in line.split()[:27]])
    a = np.array(rows)
    # one line per cycle, the last written wins
    _, idx = np.unique(a[:, 1][::-1], return_index=True)
    a = a[::-1][idx]
    return a[np.argsort(a[:, 1])]


def efolds_at(rec, t):
    return float(np.interp(t, rec[:, 0], rec[:, 2]))


def half68(x):
    p16, p84 = np.percentile(x, [15.865525393145708, 84.13447460685429])
    return 0.5 * (p84 - p16)


def contrast(f):
    m = f.mean()
    return (f - m) / abs(m)


def lap_e_from_gt(g, n):
    """lap E from the trace-free metric gt_ij = delta_ij + 2 (d_i d_j - delta_ij lap/3) E.
    In Fourier (d -> i k): hgt_ij = 2 (-k_i k_j + delta_ij k^2/3) E_k, so
    S = sum_ij k_i k_j hgt_ij = -(4/3) k^4 E_k and lap E = -k^2 E_k = +(3/4) S / k^2.
    g: dict comp -> real array (z, y, x); box 2 pi (dk = 1)."""
    k = np.fft.fftfreq(n, d=1.0 / n)
    kz = np.fft.rfftfreq(n, d=1.0 / n)
    kk = {"x": kz[None, None, :], "y": k[None, :, None], "z": k[:, None, None]}
    k2 = kk["x"] ** 2 + kk["y"] ** 2 + kk["z"] ** 2
    S = 0.0
    for comp, (a, b), w in (("gxx", "xx", 1), ("gyy", "yy", 1), ("gzz", "zz", 1),
                            ("gxy", "xy", 2), ("gxz", "xz", 2), ("gyz", "yz", 2)):
        gc = g(comp)
        if a == b:
            gc = gc - 1.0
        S = S + w * kk[a] * kk[b] * np.fft.rfftn(gc)
        del gc
    lapE = np.where(k2 > 0, 0.75 * S / np.where(k2 > 0, k2, 1.0), 0.0)
    return np.fft.irfftn(lapE, s=(n, n, n), axes=(0, 1, 2))


def selftest():
    """lap E recovered from a synthetic E field (spectral derivatives) to rounding."""
    n = 16
    rng = np.random.default_rng(7)
    E = rng.standard_normal((n, n, n))
    k = np.fft.fftfreq(n, d=1.0 / n)
    Ek = np.fft.fftn(E)
    KZ, KY, KX = np.meshgrid(k, k, k, indexing="ij")
    # band-limited test field (no Nyquist plane, as in the runs: k <= N/4)
    Ek[(np.abs(KX) >= n // 2) | (np.abs(KY) >= n // 2) | (np.abs(KZ) >= n // 2)] = 0.0
    kv = {"x": KX, "y": KY, "z": KZ}
    k2 = KX ** 2 + KY ** 2 + KZ ** 2
    g = {}
    for a, b in (("x", "x"), ("y", "y"), ("z", "z"), ("x", "y"), ("x", "z"), ("y", "z")):
        hk = 2 * (-kv[a] * kv[b] + (k2 / 3.0 if a == b else 0.0)) * Ek
        g["g" + a + b] = np.real(np.fft.ifftn(hk)) + (1.0 if a == b else 0.0)
    lap_true = np.real(np.fft.ifftn(-k2 * Ek))
    lap = lap_e_from_gt(lambda c: g[c], n)
    err = float(np.abs(lap - lap_true).max() / np.abs(lap_true).max())
    if err > 1e-12:
        raise SystemExit("selftest of lap E failed: %g" % err)
    return err


def r_nr(d):
    chi = d.read("chi")
    lnchi = np.log(chi)
    del chi
    psi0 = 0.5 * (lnchi - lnchi.mean())
    del lnchi
    psi = psi0 + lap_e_from_gt(d.read, d.shape[0]) / 3.0
    phi = d.read("phi")
    Pi = d.read("Pi")
    K = d.read("K")
    H = -K.mean() / 3.0
    c = H / Pi.mean()
    dphi = phi - phi.mean()
    del phi, Pi, K
    R = psi + c * dphi
    R0 = psi0 + c * dphi
    return R, half68(R0)


def plateau(rec, col, n0=0.75, n1=2.0):
    sel = (rec[:, 2] >= n0) & (rec[:, 2] <= n1)
    return float(np.median(rec[sel, col])), int(sel.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    res = {"rows": [], "detail": {}, "selftest_lapE_maxrel": selftest()}
    print("selftest lap E: %.2e" % res["selftest_lapE_maxrel"])
    sr_rec = con_record(SR_DIR + "/sr.sf.con.hst")
    usr_rec = con_record(USR_DIR + "/usr.sf.con.hst")

    # SR
    det = {}
    d = Dump(SR_DIR + "/sr.sf.00017.dump")
    det["sr17"] = {"t": d.time, "N": efolds_at(sr_rec, d.time)}
    det["sr17"]["dphi68"] = half68(contrast(d.read("phi")))
    det["sr17"]["dK68"] = half68(contrast(d.read("K")))
    R, r0 = r_nr(d)
    det["sr17"]["R68_noE"] = r0
    det["sr17"]["R68"] = half68(R)
    det["sr17"]["Rband"] = 0.5 * float(R.max() - R.min())
    det["sr17"]["Rmaxdev"] = float(np.abs(R - R.mean()).max())
    del R
    for i in (2, 4, 6):
        d = Dump(SR_DIR + "/sr.sf.%05d.dump" % i)
        det["sr%02d" % i] = {"t": d.time, "N": efolds_at(sr_rec, d.time),
                             "dPi68": half68(contrast(d.read("Pi")))}
    # USR
    for i in (6, 7, 8, 9, 10):
        d = Dump(USR_DIR + "/usr.sf.%05d.dump" % i)
        det["usr%02d" % i] = {"t": d.time, "N": efolds_at(usr_rec, d.time),
                              "dphi68": half68(contrast(d.read("phi"))),
                              "dK68": half68(contrast(d.read("K")))}
    d = Dump(USR_DIR + "/usr.sf.00040.dump")
    det["usr40"] = {"t": d.time, "N": efolds_at(usr_rec, d.time),
                    "dPi68": half68(contrast(d.read("Pi")))}
    R, r0 = r_nr(d)
    det["usr40"]["R68_noE"] = r0
    det["usr40"]["R68"] = half68(R)
    det["usr40"]["Rband"] = 0.5 * float(R.max() - R.min())
    det["usr40"]["Rmaxdev"] = float(np.abs(R - R.mean()).max())
    del R
    for key, v in det.items():
        print(key, {a: ("%.4g" % b) for a, b in v.items()})
        sys.stdout.flush()
    # constraint records
    recs = {"C32S": LADDER + "/C32S/sr.sf.con.hst", "C64S": LADDER + "/C64S/sr.sf.con.hst",
            "C128S": LADDER + "/C128S/sr.sf.con.hst", "CL256S": CL256S + "/sr.sf.con.hst"}
    for lab, base in (("FL128h", FL128H), ("FL256h", FL256H)):
        for root, _, files in os.walk(base):
            for fn in files:
                if fn.endswith(".sf.con.hst"):
                    recs[lab] = os.path.join(root, fn)
    plat = {}
    curves = {}
    for lab, p in recs.items():
        rec = con_record(p)
        h, nh = plateau(rec, 3)
        m, nm = plateau(rec, 6)
        plat[lab] = {"H": h, "M": m, "count": nh, "path": p}
        keep = rec[:, 2] <= 3.0
        curves[lab] = {"N": rec[keep, 2][::2].tolist(), "H": rec[keep, 3][::2].tolist(),
                       "M": rec[keep, 6][::2].tolist()}
        print(lab, "plateau H %.4g M %.4g over %d records" % (h, m, nh))
    det["plateaus"] = plat
    mine = [det["sr17"]["dphi68"], det["sr04"]["dPi68"], det["sr17"]["R68"],
            det["usr08"]["dphi68"], det["usr07"]["dK68"], det["usr40"]["dPi68"],
            det["usr40"]["R68"], det["usr40"]["Rband"],
            float(np.median([plat[x]["M"] for x in ("C64S", "C128S", "CL256S")])),
            float(np.median([plat[x]["H"] for x in ("C64S", "C128S", "CL256S")]))]
    for (lab, ours, p1, n), m in zip(AUDIT, mine):
        res["rows"].append({"row": lab, "ours_audit": ours, "mine": m, "mine_over_ours": m / ours,
                            "P1_read_by_audit": p1, "order": n,
                            "P1_over_mine_x_factor": p1 / (m * TWO_PI_34 ** n),
                            "P1_over_mine": p1 / m})
        print("%-28s ours %.3g mine %.4g (x%.3f)  P1/(mine 3.97^n) = %.3f" %
              (lab, ours, m, m / ours, p1 / (m * TWO_PI_34 ** n)))
    res["detail"] = det
    res["curves"] = curves
    with open(os.path.join(args.out, "rows.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    figure(res, os.path.join(args.out, "fig_rows"))


def figure(res, path):
    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    fig = plt.figure(figsize=(8, 3.6))
    ax1 = fig.add_axes([0.07, 0.14, 0.40, 0.80])
    ax2 = fig.add_axes([0.58, 0.14, 0.40, 0.80])
    rows = res["rows"]
    x = np.arange(1, len(rows) + 1)
    ax1.plot(x, [r["mine_over_ours"] for r in rows], "o", color=PAL["red"],
             label="mine / audit's ours")
    ax1.plot(x, [r["P1_over_mine"] for r in rows], "s", mfc="none", color=PAL["blue"],
             label="P1 (audit's reading) / mine")
    ax1.plot(x, [r["P1_over_mine_x_factor"] for r in rows], "s", color=PAL["blue"],
             label=r"P1 / (mine $\times 3.97^n$)")
    ax1.axhline(1.0, **figstyle.GUIDE)
    ax1.axhline(TWO_PI_34, color="k", lw=1.0, ls=":")
    ax1.axhline(TWO_PI_34 ** 2, color="k", lw=1.0, ls=":")
    ax1.set_yscale("log")
    ax1.set_xticks(x)
    ax1.set_xlabel("row of AUDIT.md section 3")
    ax1.set_ylabel("ratio")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    cols = {"C32S": PAL["yellow"], "C64S": PAL["green"] if "green" in PAL else "g",
            "C128S": PAL["blue"], "CL256S": PAL["red"], "FL128h": "0.5", "FL256h": "0.2"}
    for lab, c in res["curves"].items():
        ax2.plot(c["N"], c["H"], color=cols.get(lab, "k"), lw=1.2, label=lab)
    ax2.axvspan(0.75, 2.0, color="0.5", alpha=0.1)
    ax2.set_yscale("log")
    ax2.set_xlabel(r"$\mathcal{N}$")
    ax2.set_ylabel(r"$\langle|\mathcal{H}|/[\mathcal{H}]\rangle$ (SR, $k_{\max}/dk=8$)")
    ax2.legend(loc="upper right", frameon=False, fontsize=8, ncol=2)
    figstyle.save(fig, path)


if __name__ == "__main__":
    main()
