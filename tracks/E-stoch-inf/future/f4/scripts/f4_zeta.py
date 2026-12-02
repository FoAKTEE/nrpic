#!/usr/bin/env python3
"""F4-c pipeline on the processor runs: the delta-N map of zeta on STOLAS's end surface
phi = -1.87e-2 Mpl (2405.10692v2:L745, L545-546) from the last dump, with the table potential of
the deck, and its one-point sigma against the realisation's own linear sigma.

Per cell (the construction of g3/zeta_verify/scripts/analyse_pairs.py L1-L8, L103-L113):
y = -3 Pi/K, Delta N = e-folds of the homogeneous Friedmann-Klein-Gordon universe from (phi, y)
to phi_e (g3/zeta_verify/scripts/zv_lib.py efolds_to_surface, longdouble RK4 in N),
zeta = -1/2 ln(chi/<chi>) + Delta N - <Delta N>.  The potential enters only through
L = dln V/dphi; `TablePot` is the twin of the code's table interpolation (cubic Hermite through
V, V' at the nodes, the end tangents beyond: athenak/src/scalar_field/scalar_field.hpp L66-104),
vectorised, in code units, read from the deck's table file.

sigma_lin,own: the one-point sigma of the realisation's own linear field at the dump,
sqrt(sum_hemisphere 2 |c_lin|^2) with c_lin = L^-3/2 W R_k alpha_n (f4_read.py).

    python3 f4_zeta.py --run RUNDIR --names S32_w02_c025,... --out OUTDIR [--decks name:json,...]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../../../python")))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../g3/zeta_verify/scripts")))
import f4ref as F  # noqa: E402
import f4_read as R  # noqa: E402
import zv_lib as Z  # noqa: E402
from nrpic import scalar_field as sf  # noqa: E402

LD = np.longdouble


class TablePot:
    """V, V', V'', V''' of the code's table interpolation (code units) and L = V'/V with L', L''."""

    def __init__(self, fname):
        d = np.loadtxt(fname)
        self.p, self.v, self.d = d[:, 0], d[:, 1], d[:, 2]
        self.h = (self.p[-1] - self.p[0])/(self.p.size - 1)
        self.n = self.p.size

    def _eval(self, phi):
        x = np.asarray(phi)
        dt = LD if x.dtype == LD else np.float64
        p0, h = dt(self.p[0]), dt(self.h)
        s = (x - p0)/h
        lo = s <= 0
        hi = s >= self.n - 1
        n = np.clip(np.floor(s).astype(np.int64), 0, self.n - 2)
        t = s - n
        f0, f1 = self.v[n].astype(dt), self.v[n + 1].astype(dt)
        d0, d1 = h*self.d[n].astype(dt), h*self.d[n + 1].astype(dt)
        t2, t3 = t*t, t*t*t
        V = (2*t3 - 3*t2 + 1)*f0 + (t3 - 2*t2 + t)*d0 + (-2*t3 + 3*t2)*f1 + (t3 - t2)*d1
        V1 = ((6*t2 - 6*t)*f0 + (3*t2 - 4*t + 1)*d0 + (-6*t2 + 6*t)*f1 + (3*t2 - 2*t)*d1)/h
        V2 = ((12*t - 6)*f0 + (6*t - 4)*d0 + (-12*t + 6)*f1 + (6*t - 2)*d1)/(h*h)
        V3 = (12*f0 + 6*d0 - 12*f1 + 6*d1)/(h*h*h)
        # beyond the table: the end tangents (linear V)
        Vlo = dt(self.v[0]) + dt(self.d[0])*(x - p0)
        Vhi = dt(self.v[-1]) + dt(self.d[-1])*(x - dt(self.p[-1]))
        V = np.where(lo, Vlo, np.where(hi, Vhi, V))
        V1 = np.where(lo, dt(self.d[0]), np.where(hi, dt(self.d[-1]), V1))
        V2 = np.where(lo | hi, dt(0), V2)
        V3 = np.where(lo | hi, dt(0), V3)
        return V, V1, V2, V3

    def V(self, phi):
        return self._eval(phi)[0]

    def dV(self, phi):
        return self._eval(phi)[1]

    def L(self, phi):
        V, V1, V2, V3 = self._eval(phi)
        L0 = V1/V
        L1 = V2/V - L0*L0
        L2 = V3/V - 3*V2*V1/(V*V) + 2*L0**3
        return L0, L1, L2



def run_dir(runs, name):
    """The directory <run>/<name> among the comma-separated run directories."""
    for r in runs.split(","):
        d = os.path.join(r, name)
        if os.path.isdir(d):
            return d
    raise FileNotFoundError(name)

def zeta_map(dump, pot, phi_e, h=0.01):
    d = sf.read_dump(dump)
    f = d["fields"]
    phi = f["phi"].astype(LD)
    y = -3*f["Pi"].astype(LD)/f["K"].astype(LD)
    dN = Z.efolds_to_surface(pot, phi.ravel(), y.ravel(), LD(phi_e), LD(h)).reshape(phi.shape)
    psi = -0.5*np.log(f["chi"]/f["chi"].mean())
    return psi + np.asarray(dN - dN.mean(), dtype=float), f, d["time"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--names", required=True)
    ap.add_argument("--inputs", default=os.path.join(HERE, "..", "inputs"))
    ap.add_argument("--decks", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--h", type=float, default=0.01)
    ap.add_argument("--dump-index", type=int, default=-1,
                    help="which dump of each run (python index into the sorted list; -1: the last)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    decks = dict(x.split(":") for x in a.decks.split(",")) if a.decks else {}
    phi_e = F.PHI_END/F.SQ8PI
    res = {}
    for name in a.names.split(","):
        case = json.load(open(os.path.join(a.inputs, decks.get(name, name) + ".json")))
        pot = TablePot(case["table"])
        # check of the twin against f4ref's table potential (Planck units) at a few phi
        ref = F.Potential("table", delta=case["delta_planck"])
        hs = case["h_star"]
        chk = max(abs(float(pot.dV(np.float64(p/F.SQ8PI)))/(ref.dv(p)/(F.SQ8PI*hs*hs)) - 1)
                  for p in (-0.0187, -1e-4, 0.0, 2e-4, 0.0193))
        dumps = sorted(glob.glob(os.path.join(run_dir(a.run, name), "f4.sf.*.dump")))
        last = dumps[a.dump_index]
        zeta, f, t = zeta_map(last, pot, phi_e, a.h)
        # realisation's own linear sigma and R^NR sigma at the same dump
        n, n2 = sf.mode_set(case["nmax2"])
        alpha = sf.mode_alpha(case["seed"], 0, 0, n)
        hdr, mn2, mr, _ = R.read_modes(last[:-len(".dump")] + ".modes")
        idx = np.searchsorted(mn2, n2)
        wk = R.window(np.sqrt(n2.astype(float)), hdr["a"], hdr["H"])
        clin = R.L**-1.5*wk*mr[idx]*alpha
        sig_lin = float(np.sqrt(np.sum(2*np.abs(clin)**2)))
        # the same realisation's linear field frozen (f4ref, the deck's table potential, N* + 9):
        # delta N carries every cell to the end surface, so it is compared with the late R_k
        refm = F.MSReference(F.Potential("table", delta=case["delta_planck"]),
                             phi_star=case["phi_star_planck"])
        sh = np.unique(n2)
        rl = np.array([refm.mode(np.sqrt(q), [refm.n_star + 9.0])[0][0]*refm.h_star**1.5 for q in sh])
        clate = R.L**-1.5*rl[np.searchsorted(sh, n2)]*alpha
        sig_late = float(np.sqrt(np.sum(2*np.abs(clate)**2)))
        cz, _ = sf.analyse(zeta, n)
        # zeta restricted to the injected modes (the band of the linear field) and in full
        sig_z_band = float(np.sqrt(np.sum(2*np.abs(cz)**2)))
        # power outside the injected modes (second order and aliasing), relative to the variance
        zf = np.fft.fftn(zeta)/zeta.size
        zf[0, 0, 0] = 0.0
        var_all = float(np.sum(np.abs(zf)**2))
        oob = (var_all - sig_z_band**2)/var_all
        sig_z = float(zeta.std())
        skew = float(np.mean((zeta - zeta.mean())**3)/zeta.std()**3)
        res[name] = dict(time=t, dump=os.path.basename(last), table_twin_check=chk,
                         sigma_zeta_deltaN=sig_z, sigma_zeta_deltaN_band=sig_z_band,
                         sigma_lin_own=sig_lin, ratio=sig_z/sig_lin, ratio_band=sig_z_band/sig_lin,
                         sigma_lin_own_late=sig_late, ratio_late=sig_z/sig_late,
                         ratio_band_late=sig_z_band/sig_late,
                         skewness=skew, ncell=int(zeta.size), out_of_band_fraction=oob)
        print(name, json.dumps(res[name]))
        np.save(os.path.join(a.out, f"zeta_{name}.npy"), zeta.astype(np.float32))
    with open(os.path.join(a.out, "f4_zeta.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    figure(res, a.out)


def figure(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    fig = plt.figure(figsize=(fs.COLUMN_WIDTH*1.6, 3.2))
    ax = fig.add_axes([0.14, 0.15, 0.82, 0.78])
    cols = [fs.PAL["red"], fs.PAL["blue"], fs.PAL["green"], fs.PAL["orange"], fs.PAL["yellow"]]
    for c, name in zip(cols, res):
        z = np.load(os.path.join(out, f"zeta_{name}.npy")).ravel()
        s = z.std()
        hist, edges = np.histogram(z/s, bins=60, range=(-5, 5), density=True)
        ax.semilogy(0.5*(edges[1:] + edges[:-1]), hist, color=c, label=f"{name}: sigma {s:.4f}")
    x = np.linspace(-5, 5, 200)
    ax.semilogy(x, np.exp(-0.5*x*x)/np.sqrt(2*np.pi), **fs.GUIDE)
    ax.set_xlabel(r"$\zeta/\sigma_\zeta$ (delta N on $\phi = -1.87\times10^{-2}$)")
    ax.set_ylabel("PDF")
    ax.set_ylim(1e-5, 1)
    ax.legend(loc="lower center", frameon=False, fontsize=7)
    fs.save(fig, os.path.join(out, "fig_f4_zeta"))
    plt.close(fig)


if __name__ == "__main__":
    main()
