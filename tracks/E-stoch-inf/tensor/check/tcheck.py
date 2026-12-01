#!/usr/bin/env python3
"""Track E's independent check of core's tensor stochastic sources (tensor/spec/TESTS.md T0-T10; stage/G2T).

Helper tensor/check of E-stoch-inf, 2026-12-01. Uses only Track E's own code: the dump reader of
`ladder/scripts/ladder_lib.py`, the Philox re-implementation `noise/ref/philox_ref.py` (written from rng.md),
the TT reader `tensor/check/tt_power.py` (polarisation rule by cross products, A1-A8), and the reference of
`tensor/spec/ref/tensor_ref.py` (background, window, mode solver, stencil symbols). Nothing of core's
python/nrpic/ is imported.

Conventions (SPEC 4.3, 6.2, 8): fields indexed [ix, iy, iz] (the dump readers give [z, y, x]); cell centres
x - x0 = (j + 1/2) dx; c_ij(n) = coefficient of the hemisphere sum h_ij(x) = L^(-3/2) sum_H 2 Re[c_ij e^{ik.(x-x0)}].

    tcheck.py t0   OUT --a DIR --b DIR [--a2 DIR --b2 DIR ...]    byte comparison of common output files
    tcheck.py t1   OUT --run DIR                                    slice and kick against own synthesis
    tcheck.py lin  OUT --runs DIR... --labels L...                  per-mode linear reference (T2, T6, T10)
    tcheck.py con  OUT --runs ...                                   constraints (T3), algebraic (T4)
    tcheck.py sc   OUT --A DIR --B DIR --C DIR                      scalar + tensor against scalar only (T5)
    tcheck.py tt   OUT --runs DIR... --labels L...                  TT power of gt in scalar-only runs (item 3)
"""
import argparse
import glob
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(TRK, "ladder", "scripts"))
sys.path.insert(0, os.path.join(TRK, "noise", "ref"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TRK, "tensor", "spec", "ref"))
import ladder_lib as ll  # noqa: E402
from philox_ref import mode_alpha  # noqa: E402
import tt_power as tp  # noqa: E402
import tensor_ref as tr  # noqa: E402

L = 2.0 * math.pi
SEED = 20261115
NMAX2 = 64
MODEFILE = os.path.join(TRK, "tensor", "spec", "modes", "modes_tensor_sr_n64.txt")
COMP = tp.COMP
NAMES_G = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz"]
NAMES_A = ["Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]
NAMES_T = ["Thxx", "Thxy", "Thxz", "Thyy", "Thyz"]
DECK = dict(mass=1.82877655899024605e-01, phi0=-2.66679478988261254e+00, pi0=2.97300406808996935e-02)


# ------------------------------------------------------------------ background and window at t* (algebraic)
def background0():
    m2 = DECK["mass"] ** 2
    phi, pi = DECK["phi0"], DECK["pi0"]
    V, dV = 0.5 * m2 * phi * phi, m2 * phi
    H0 = math.sqrt(8.0 * math.pi / 3.0 * (0.5 * pi * pi + V))
    phiN = pi / H0
    e1 = 4.0 * math.pi * phiN * phiN
    H2 = 8.0 * math.pi * V / (3.0 - e1)
    phiNN = -(3.0 - e1) * phiN - dV / H2
    return H0, e1, -2.0 * phiNN / phiN


def window(k, H, e1, e2, a=1.0, s=5.0, sigma=1.0):
    # cancellation-free form (W = 1/(1 + e^{-2x}), sech^2 = 4 W (1 - W)): 0.5 (1 + tanh x) loses
    # 1e-16/W of relative precision where W is small (6e-8 at |n| = 8, first debug pass of T1)
    x = s * np.log(sigma * a * H / k)
    E = np.exp(-2.0 * x)
    W = 1.0 / (1.0 + E)
    Wc = E / (1.0 + E)
    th = (1.0 - E) / (1.0 + E)
    sech2 = 4.0 * W * Wc
    Wd = 0.5 * s * sech2 * H * (1.0 - e1)
    Wdd = 0.5 * s * sech2 * (-2.0 * s * th * H * H * (1.0 - e1) ** 2 + H * H * e1 * (e2 - 1.0 + e1))
    return W, Wd, Wdd


def read_modefile(path=MODEFILE):
    rows = np.loadtxt(path, comments="#")
    return {int(r[0]): (complex(r[1], r[2]), complex(r[3], r[4])) for r in rows}


# ------------------------------------------------------------------ modes, draws, polarisations, placement
def hemi(nmax2=NMAX2):
    return tp.hemisphere_list(nmax2)


def draws(nlist):
    return mode_alpha(SEED, 1, 0, nlist), mode_alpha(SEED, 2, 0, nlist)


def eps(nlist, N, ng=4, projector="stencil"):
    return tp.eps_tensors(tp.kappa_of_list(nlist, N, L, projector, ng), nlist)


def half_cell_phase(nlist, N):
    """e^{i k.(dx/2)(1,1,1)}: the cell centres sit half a cell above x0."""
    dx = L / N
    k = 2.0 * math.pi * nlist / L
    return np.exp(1j * (k.sum(axis=1)) * 0.5 * dx)


def place(N, nlist, C):
    """Real fields h_ij[ix,iy,iz] = L^-1.5 sum_H 2 Re[C_ij(n) e^{i k.(x - x0)}] by inverse FFT."""
    ph = half_cell_phase(nlist, N)
    Hh = tp.synth(N, L, nlist, C * ph[:, None, None])
    out = {}
    for (i, j) in COMP:
        out[(i, j)] = np.real(np.fft.ifftn(Hh[i, j])) * N ** 3 / L ** 1.5
    return out


def direct(N, nlist, C, pts):
    """Same sum by brute force at integer cells pts (P,3) (test of `place`)."""
    dx = L / N
    x = (pts + 0.5) * dx
    ph = np.exp(1j * (x @ (2.0 * math.pi * nlist.T / L)))
    return L ** -1.5 * 2.0 * np.real(np.einsum("pm,mij->pij", ph, C))


def coeffs(f6, nlist):
    """c_ij(n) at hemisphere vectors from real fields (inverse of `place`)."""
    N = next(iter(f6.values())).shape[0]
    ph = half_cell_phase(nlist, N)
    idx = tuple(nlist[:, d] % N for d in range(3))
    C = np.zeros((len(nlist), 3, 3), complex)
    for (i, j), f in f6.items():
        F = np.fft.fftn(f)[idx] * L ** 1.5 / N ** 3 / ph
        C[:, i, j] = F
        C[:, j, i] = F
    return C


# ------------------------------------------------------------------ dumps
def read6(path, names, minus_delta=False):
    h, f = ll.read_dump(path, names)
    out = {}
    for c, nm in zip(COMP, names):
        a = np.transpose(f[nm], (2, 1, 0)).copy()
        if minus_delta and c[0] == c[1]:
            a -= 1.0
        out[c] = a
    return h, out


def read_fields(path, names):
    h, f = ll.read_dump(path, names)
    return h, {nm: np.transpose(f[nm], (2, 1, 0)).copy() for nm in names}


def dumps(run):
    return sorted(glob.glob(os.path.join(run, "sr.sf.*.dump")))


def rms6(f6):
    return math.sqrt(sum((1.0 if i == j else 2.0) * np.mean(f6[(i, j)] ** 2) for (i, j) in COMP))


def read_tmodes(path):
    hdr = {}
    rows = []
    with open(path) as fh:
        for line in fh:
            if line.startswith("#"):
                w = line[1:].split()
                for a, b in zip(w[::1], w[1:]):
                    pass
                toks = line[1:].replace("lockstep time", "lockstep_time").replace("mode equation", "mode_equation")
                toks = toks.replace("kick factor At", "kick_factor").split()
                for i in range(0, len(toks) - 1):
                    try:
                        hdr[toks[i]] = float(toks[i + 1])
                    except ValueError:
                        if toks[i] == "mode_equation":
                            hdr[toks[i]] = toks[i + 1]
                continue
            rows.append([float(v) for v in line.split()])
    return hdr, np.array(rows)


# ------------------------------------------------------------------ T0 / T7: bytes
def sha(path):
    hsh = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            hsh.update(b)
    return hsh.hexdigest()


def data_files(d):
    out = {}
    for p in sorted(glob.glob(os.path.join(d, "**", "*"), recursive=True)):
        if os.path.isfile(p):
            rel = os.path.relpath(p, d)
            if rel.endswith((".log", ".athinput")) or rel.startswith("."):
                continue
            out[rel] = p
    return out


def compare_dirs(a, b, skip_rst_header=True):
    fa, fb = data_files(a), data_files(b)
    common = sorted(set(fa) & set(fb))
    res = dict(only_a=sorted(set(fa) - set(fb)), only_b=sorted(set(fb) - set(fa)), identical=[], differ=[])
    for rel in common:
        if sha(fa[rel]) == sha(fb[rel]):
            res["identical"].append(rel)
        else:
            res["differ"].append(rel)
    return res


def cmd_t0(a):
    out = {}
    for name, x, y in a.pairs:
        out[name] = compare_dirs(x, y)
        r = out[name]
        print(name, "common identical", len(r["identical"]), "differ", r["differ"], "only_a", r["only_a"],
              "only_b", r["only_b"])
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "bytes.json"), "w"), indent=1)


def cmd_t7(a):
    """Restart: files of the continued run R against the straight run S (dumps, .modes, .tmodes by bytes; the
    data lines of each history file of R against the lines of S with the same time and cycle)."""
    res = dict(identical=[], differ=[], missing_in_straight=[], hist={})
    fr = data_files(a.restarted)
    fs_ = data_files(a.straight)
    for rel, p in fr.items():
        if rel.startswith("rst") or rel.endswith(".hst"):
            continue
        if rel not in fs_:
            res["missing_in_straight"].append(rel)
        elif sha(p) == sha(fs_[rel]):
            res["identical"].append(rel)
        else:
            res["differ"].append(rel)
    for rel, p in fr.items():
        if not rel.endswith(".hst") or rel not in fs_:
            continue
        lr = [ln for ln in open(p).read().splitlines() if ln and not ln.startswith("#")]
        ls = [ln for ln in open(fs_[rel]).read().splitlines() if ln and not ln.startswith("#")]
        keys = {tuple(ln.split()[:2]): ln for ln in ls}
        same = sum(1 for ln in lr if keys.get(tuple(ln.split()[:2])) == ln)
        res["hist"][rel] = dict(lines_restarted=len(lr), identical_lines=same,
                                first_time=lr[0].split()[0] if lr else None)
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "t7.json"), "w"), indent=1)
    print("identical", len(res["identical"]), "differ", res["differ"], "missing", res["missing_in_straight"])
    print(json.dumps(res["hist"], indent=1))


# ------------------------------------------------------------------ T1: slice and kick
def synth_slice(N, nlist, bp, bx, ep, ex, scale=1.0, mf=None):
    """gt_ij, At_ij of SPEC 8 / core 3.5 (tensor only: chi = 1, scalar At = 0)."""
    mf = read_modefile() if mf is None else mf
    H0, e1, e2 = background0()
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    h = np.array([mf[int(q)][0] for q in n2]) * scale
    hd = np.array([mf[int(q)][1] for q in n2]) * scale
    W, Wd, Wdd = window(k, H0, e1, e2)
    pol = ep * bp[:, None, None] + ex * bx[:, None, None]
    Hf = place(N, nlist, (W * h)[:, None, None] * pol)
    Bf = place(N, nlist, (Wd * h + W * hd)[:, None, None] * pol)
    Sh = h * Wdd + (2.0 * hd + 3.0 * H0 * h) * Wd
    Tf = place(N, nlist, Sh[:, None, None] * pol)
    # gt = (delta + H) det^-1/3 ; At = -(1/2) B, trace w.r.t. gt removed
    g = np.zeros((3, 3) + Hf[(0, 0)].shape)
    A = np.zeros_like(g)
    for (i, j) in COMP:
        g[i, j] = g[j, i] = (1.0 if i == j else 0.0) + Hf[(i, j)]
        A[i, j] = A[j, i] = -0.5 * Bf[(i, j)]
    det = (g[0, 0] * (g[1, 1] * g[2, 2] - g[1, 2] ** 2) - g[0, 1] * (g[0, 1] * g[2, 2] - g[1, 2] * g[0, 2])
           + g[0, 2] * (g[0, 1] * g[1, 2] - g[1, 1] * g[0, 2]))
    g = g * det ** (-1.0 / 3.0)
    gi = np.linalg.inv(np.moveaxis(g, (0, 1), (-2, -1)))
    trA = np.einsum("...ij,ij...->...", gi, A)
    A = A - g * trA / 3.0
    gt = {c: g[c] for c in COMP}
    At = {c: A[c] for c in COMP}
    return gt, At, Tf, dict(W=W, Wd=Wd, Wdd=Wdd, h=h, hd=hd, Sh=Sh, H0=H0, e1=e1, e2=e2)


def cmd_t1(a):
    import figstyle as fs
    import matplotlib.pyplot as plt
    res = {}
    nlist = hemi()
    bp, bx = draws(nlist)
    ds = dumps(a.run)
    hdr0, g0 = read6(ds[0], NAMES_G)
    N = g0[(0, 0)].shape[0]
    ep, ex = eps(nlist, N)
    gt, At, Tf, ref = synth_slice(N, nlist, bp, bx, ep, ex)
    res["modes"] = int(len(nlist))
    # placement test against the direct sum
    rng = np.random.default_rng(1)
    pts = rng.integers(0, N, size=(64, 3))
    pol = ep * bp[:, None, None] + ex * bx[:, None, None]
    Cw = (ref["W"] * ref["h"])[:, None, None] * pol
    dsum = direct(N, nlist, Cw, pts)
    fpl = place(N, nlist, Cw)
    worst = max(np.max(np.abs(fpl[c][pts[:, 0], pts[:, 1], pts[:, 2]] - dsum[:, c[0], c[1]])) for c in COMP)
    res["place_vs_direct_over_rms"] = float(worst / rms6(fpl))
    # (a) slice
    _, A0 = read6(ds[0], NAMES_A)
    hmd = {c: g0[c] - (1.0 if c[0] == c[1] else 0.0) for c in COMP}
    mine_hmd = {c: gt[c] - (1.0 if c[0] == c[1] else 0.0) for c in COMP}
    rg = rms6(mine_hmd)
    ra = rms6(At)
    res["t0_time"] = hdr0["time"]
    res["rms_gt_minus_delta"] = rg
    res["rms_At"] = ra
    res["gt_maxdiff_abs"] = {f"{i}{j}": float(np.max(np.abs(g0[(i, j)] - gt[(i, j)]))) for (i, j) in COMP}
    res["gt_maxdiff_over_rms"] = {k_: v / rg for k_, v in res["gt_maxdiff_abs"].items()}
    res["At_maxdiff_over_rms"] = {f"{i}{j}": float(np.max(np.abs(A0[(i, j)] - At[(i, j)])) / ra) for (i, j) in COMP}
    # (b) kick field: record next to each dump; synthesis from the record's S_h and from my algebraic S_h
    kick = []
    for d in ds:
        hd_, T5 = read_fields(d, NAMES_T)
        tm = d.replace(".dump", ".tmodes")
        th, rows = read_tmodes(tm)
        n2 = (nlist * nlist).sum(1)
        src = {int(r[0]): complex(r[5], r[6]) for r in rows}     # S_h L^-3/2
        Shr = np.array([src[int(q)] for q in n2]) * L ** 1.5
        Trec = place(N, nlist, Shr[:, None, None] * pol)
        T6 = {(0, 0): T5["Thxx"], (0, 1): T5["Thxy"], (0, 2): T5["Thxz"], (1, 1): T5["Thyy"], (1, 2): T5["Thyz"],
              (2, 2): -T5["Thxx"] - T5["Thyy"]}
        rt = rms6(Trec)
        ent = dict(dump=os.path.basename(d), time=hd_["time"], lockstep_time=th.get("lockstep_time"),
                   rms_T_dump=rms6(T6), rms_T_record=rt,
                   T_vs_record_maxdiff_over_rms=float(max(np.max(np.abs(T6[c] - Trec[c])) for c in COMP) / max(rt, 1e-300)),
                   Thzz_trace_of_record_maxdiff=float(np.max(np.abs(Trec[(2, 2)] + Trec[(0, 0)] + Trec[(1, 1)])) / max(rt, 1e-300)))
        if abs(th.get("lockstep_time", 1.0)) < 1e-14:
            rT = rms6(Tf)
            ent["T_vs_mine_maxdiff_over_rms"] = float(max(np.max(np.abs(T6[c] - Tf[c])) for c in COMP) / rT)
            # record columns at t = 0 against my algebraic values
            q2 = rows[:, 0].astype(int)
            kq = np.sqrt(q2.astype(float))
            mf = read_modefile()
            W, Wd, Wdd = window(kq, ref["H0"], ref["e1"], ref["e2"])
            hq = np.array([mf[q][0] for q in q2])
            hdq = np.array([mf[q][1] for q in q2])
            Shq = hq * Wdd + (2 * hdq + 3 * ref["H0"] * hq) * Wd
            ent["record_h_maxrel"] = float(np.max(np.abs(rows[:, 1] + 1j * rows[:, 2] - hq) / np.abs(hq)))
            ent["record_dh_maxrel"] = float(np.max(np.abs(rows[:, 3] + 1j * rows[:, 4] - hdq) / np.abs(hdq)))
            ent["record_S_maxrel"] = float(np.max(np.abs((rows[:, 5] + 1j * rows[:, 6]) * L ** 1.5 - Shq) / np.abs(Shq)))
            ent["record_W_maxrel"] = float(np.max(np.abs(rows[:, 7] - W) / W))
            ent["record_Wd_maxrel"] = float(np.max(np.abs(rows[:, 8] - Wd) / Wd))
            ent["record_H"] = th.get("H")
            ent["mine_H0_e1_e2"] = [ref["H0"], ref["e1"], ref["e2"]]
            ent["record_e1_e2"] = [th.get("eps1"), th.get("eps2")]
        kick.append(ent)
    res["kick"] = kick
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "t1.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
    # figure: slice of At_xy and T_xy, code vs mine, and the difference histogram
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.5))
    iz = 0
    ax[0].imshow(A0[(0, 1)][:, :, iz].T, origin="lower", cmap="RdBu_r")
    ax[0].set_title(r"code $\tilde A_{xy}$, $t=0$", fontsize=8)
    ax[1].imshow((A0[(0, 1)] - At[(0, 1)])[:, :, iz].T / ra, origin="lower", cmap="RdBu_r")
    ax[1].set_title(r"(code $-$ mine)/rms", fontsize=8)
    labels, vals = [], []
    for key, d in (("gt-1 (abs/rms)", res["gt_maxdiff_over_rms"]), ("At", res["At_maxdiff_over_rms"])):
        labels.append(key)
        vals.append(max(d.values()))
    labels.append("T^h vs record")
    vals.append(max(e["T_vs_record_maxdiff_over_rms"] for e in kick))
    if "T_vs_mine_maxdiff_over_rms" in kick[0]:
        labels.append("T^h vs mine")
        vals.append(kick[0]["T_vs_mine_maxdiff_over_rms"])
    ax[2].bar(range(len(vals)), np.maximum(vals, 1e-18), color=fs.PAL["blue"])
    ax[2].set_yscale("log")
    ax[2].axhline(1e-12, **fs.GUIDE)
    ax[2].set_xticks(range(len(vals)))
    ax[2].set_xticklabels(labels, rotation=30, fontsize=6)
    ax[2].set_ylabel("max diff / rms")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_t1"))
    plt.close(fig)


# ------------------------------------------------------------------ linear reference per wave vector
class LinRef:
    """Per wave-vector first-order (g, A) system started from the mode file at t* (tensor_ref background/window).

    g' = -2A, A' = (1/2)(q2/a^2) g - 3 H A - (1/2) S_h in proper time; q2 = qq^2(n) (lattice) or k^2 (continuum);
    S_h from the continuum mode function of the shell (h started from the mode file at N = 0)."""

    def __init__(self, case="sr", rtol=1e-11):
        from scipy.integrate import solve_ivp
        self.solve_ivp = solve_ivp
        self.bg = tr.Background(case)
        self.mf = read_modefile()
        self.rtol = rtol
        self.cache = {}

    def run(self, n2, q2, Nout, nosource=False):
        # the output times belong to the key: runs with another step have other dump times (a cache keyed on the
        # wave vector alone returned the first run's times for the second; found in analysis E-20261201-154509-34e6881)
        key = (int(n2), round(float(q2), 13), bool(nosource), tuple(np.round(np.asarray(Nout, float), 12)))
        if key in self.cache:
            return self.cache[key]
        k = math.sqrt(n2)
        h0, hd0 = self.mf[int(n2)]
        H0 = self.bg.fast(0.0)[0]
        hN0 = hd0 / H0
        W, Wd, _ = tr.window_fast(k, 0.0, self.bg)
        g0 = W * h0
        A0 = -0.5 * (Wd * h0 + W * hd0)
        bg = self.bg

        def f(N, y):
            h = y[0] + 1j * y[1]
            hN = y[2] + 1j * y[3]
            g = y[4] + 1j * y[5]
            A = y[6] + 1j * y[7]
            H, e1, _e2 = bg.fast(N)
            a2 = math.exp(2 * N)
            hNN = -(3 - e1) * hN - k * k / (a2 * H * H) * h
            hd = H * hN
            Wv, Wdv, Wddv = tr.window_fast(k, N, bg)
            Sh = 0.0 if nosource else h * Wddv + (2 * hd + 3 * H * h) * Wdv
            gN = -2 * A / H
            AN = (0.5 * q2 / a2 * g - 3 * H * A - 0.5 * Sh) / H
            return [hN.real, hN.imag, hNN.real, hNN.imag, gN.real, gN.imag, AN.real, AN.imag]

        y0 = [h0.real, h0.imag, hN0.real, hN0.imag, g0.real, g0.imag, A0.real, A0.imag]
        sol = self.solve_ivp(f, (0.0, float(Nout[-1])), y0, method="DOP853", rtol=self.rtol,
                             atol=1e-14 * abs(h0), t_eval=Nout)
        g = sol.y[4] + 1j * sol.y[5]
        A = sol.y[6] + 1j * sol.y[7]
        h = sol.y[0] + 1j * sol.y[1]
        self.cache[key] = (g, A, h)
        return g, A, h


def lattice_q2(nlist, N, ng=4):
    dx = L / N
    k = 2.0 * math.pi * nlist / L
    return (tr.qq2_symbol(k * dx, ng) / dx ** 2).sum(axis=1)


def mesh_tt(run, nlist, ng=4, projector="stencil", every=1, tmax=None):
    """Per dump: c^+_n, c^x_n of gt - delta (and of At) with the run's own eps; non-TT fraction of the field."""
    ds = dumps(run)[::every]
    out = []
    for d in ds:
        h, g6 = read6(d, NAMES_G, minus_delta=True)
        if tmax is not None and h["time"] > tmax + 1e-9:
            break
        _, a6 = read6(d, NAMES_A)
        N = g6[(0, 0)].shape[0]
        ep, ex = eps(nlist, N, ng, projector)
        Cg = coeffs(g6, nlist)
        Ca = coeffs(a6, nlist)
        cp = 0.5 * np.einsum("mij,mij->m", ep, Cg)
        cx = 0.5 * np.einsum("mij,mij->m", ex, Cg)
        ap = 0.5 * np.einsum("mij,mij->m", ep, Ca)
        ax_ = 0.5 * np.einsum("mij,mij->m", ex, Ca)
        out.append(dict(time=h["time"], cycle=h["cycle"], cp=cp, cx=cx, ap=ap, ax=ax_, N=N))
    return out


def cmd_lin(a):
    """T2 (scale given), T6 (Courant series), T10 (box variance): per-mode comparison with LinRef."""
    import figstyle as fs
    import matplotlib.pyplot as plt
    nlist = hemi()
    n2 = (nlist * nlist).sum(1)
    bp, bx = draws(nlist)
    ref = LinRef()
    res = {}
    series = {}
    for run, lab, scale in zip(a.runs, a.labels, a.scales):
        tt = mesh_tt(run, nlist, ng=a.nghost, tmax=a.tmax)
        N = tt[0]["N"]
        times = np.array([e["time"] for e in tt])
        Ne = ref.bg.N_of_t(times)
        Ne[0] = 0.0
        q2lat = lattice_q2(nlist, N, a.nghost)
        glat = np.zeros((len(nlist), len(times)), complex)
        gcon = np.zeros_like(glat)
        for m in range(len(nlist)):
            glat[m] = ref.run(n2[m], q2lat[m], Ne, a.nosource)[0]
            gcon[m] = ref.run(n2[m], float(n2[m]), Ne, a.nosource)[0]
        e_lat, e_con, e_lat_low, var_mesh, var_own, var_lat, var_con, var_exp = [], [], [], [], [], [], [], []
        low = n2 <= 16
        for it, ent in enumerate(tt):
            cm = np.concatenate([ent["cp"], ent["cx"]])
            rl = np.concatenate([bp * glat[:, it], bx * glat[:, it]]) * scale
            rc = np.concatenate([bp * gcon[:, it], bx * gcon[:, it]]) * scale
            lowm = np.concatenate([low, low])
            e_lat.append(float(np.sqrt(np.mean(np.abs(cm - rl) ** 2) / np.mean(np.abs(rl) ** 2))))
            e_con.append(float(np.sqrt(np.mean(np.abs(cm - rc) ** 2) / np.mean(np.abs(rc) ** 2))))
            e_lat_low.append(float(np.sqrt(np.mean(np.abs(cm - rl)[lowm] ** 2) / np.mean(np.abs(rl)[lowm] ** 2))))
            # box variances <h_ij h_ij> = 4 L^-3 sum_H (|c+|^2 + |cx|^2) (TT part only)
            var_mesh.append(float(4.0 / L ** 3 * np.sum(np.abs(ent["cp"]) ** 2 + np.abs(ent["cx"]) ** 2)))
            var_lat.append(float(4.0 / L ** 3 * np.sum(np.abs(glat[:, it] * scale) ** 2 * (np.abs(bp) ** 2 + np.abs(bx) ** 2))))
            var_con.append(float(4.0 / L ** 3 * np.sum(np.abs(gcon[:, it] * scale) ** 2 * (np.abs(bp) ** 2 + np.abs(bx) ** 2))))
            var_exp.append(float(8.0 / L ** 3 * np.sum(np.abs(gcon[:, it] * scale) ** 2)))
        # sampling sd of the realisation's variance about the expectation: Var = sum_H 2 w_m^2 per polarisation
        w = 4.0 / L ** 3 * np.abs(gcon[:, -1] * scale) ** 2
        sd_last = float(np.sqrt(2.0 * np.sum(w ** 2)))
        res[lab] = dict(times=times.tolist(), e_lat=e_lat, e_con=e_con, e_lat_low16=e_lat_low,
                        var_mesh=var_mesh, var_own_lat=var_lat, var_own_con=var_con, var_expect=var_exp,
                        sd_expect_last=sd_last, N=N, scale=scale)
        series[lab] = (times, tt)
        print(lab, "N", N, "e_lat max", max(e_lat), "end", e_lat[-1], "e_con end", e_con[-1],
              "var mesh/own_lat-1 end", var_mesh[-1] / var_lat[-1] - 1, "(own-exp)/sd", (var_con[-1] - var_exp[-1]) / sd_last)
    # pairwise differences for step convergence (same times required)
    if a.conv:
        labs = a.conv
        tt3 = [series[l][1] for l in labs]
        tcommon = sorted(set(round(e["time"], 9) for e in tt3[0]) & set(round(e["time"], 9) for e in tt3[1])
                         & (set(round(e["time"], 9) for e in tt3[2]) if len(tt3) > 2 else set(round(e["time"], 9) for e in tt3[1])))
        conv = []
        for t in tcommon:
            cs = []
            for tt_ in tt3:
                e = [x for x in tt_ if abs(x["time"] - t) < 1e-9][0]
                cs.append(np.concatenate([e["cp"], e["cx"]]))
            d01 = float(np.sqrt(np.mean(np.abs(cs[0] - cs[1]) ** 2)))
            row = dict(time=t, d01=d01)
            if len(cs) > 2:
                d12 = float(np.sqrt(np.mean(np.abs(cs[1] - cs[2]) ** 2)))
                row.update(d12=d12, ratio=d01 / d12 if d12 > 0 else None)
            conv.append(row)
        res["conv"] = conv
        print("conv", conv[-3:])
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "lin.json"), "w"), indent=1)
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.6))
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["yellow"], "k", "0.5", "g"]
    for c, lab in zip(cols, a.labels):
        r = res[lab]
        ax[0].semilogy(r["times"], np.maximum(r["e_lat"], 1e-18), "-", color=c, label=lab + " lattice ref")
        ax[0].semilogy(r["times"], np.maximum(r["e_con"], 1e-18), ":", color=c)
        ax[1].plot(r["times"], np.array(r["var_mesh"]) / np.array(r["var_own_lat"]) - 1.0, "-", color=c, label=lab)
        ax[2].plot(r["times"], np.array(r["var_mesh"]) / r["scale"] ** 2, "-", color=c, label=lab + " mesh")
        ax[2].plot(r["times"], np.array(r["var_expect"]) / r["scale"] ** 2, "--", color=c, lw=0.8)
    ax[0].axhline(1e-4, **fs.GUIDE)
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("e (solid lattice ref, dotted continuum)")
    ax[0].legend(fontsize=5.5, frameon=False)
    ax[1].set_xlabel("t")
    ax[1].set_ylabel(r"$\langle h h\rangle_{\rm mesh}/\mathrm{own}-1$")
    ax[2].set_xlabel("t")
    ax[2].set_ylabel(r"$\langle h_{ij}h_{ij}\rangle$/scale$^2$ (dashed: expectation)")
    ax[2].set_yscale("log")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_lin"))
    plt.close(fig)


# ------------------------------------------------------------------ T3, T4: constraints and algebraic conditions
def stencil_residual(g6, chi_b, N, ng=4):
    """chi_b IFFT[ sum_a (qh_a^2 - qq_a^2) (gt_aa - 1)(n) ] (SPEC 6.3; core 8)."""
    n1 = np.fft.fftfreq(N, d=1.0 / N)
    dx = L / N
    th = 2.0 * math.pi * n1 / L * dx
    qh2 = (tr.qh_symbol(th, ng) / dx) ** 2
    qq2 = tr.qq2_symbol(th, ng) / dx ** 2
    d1 = qh2 - qq2
    out = np.zeros((N, N, N), complex)
    for a_ in range(3):
        F = np.fft.fftn(g6[(a_, a_)])
        shp = [1, 1, 1]
        shp[a_] = N
        out += d1.reshape(shp) * F
    return chi_b * np.real(np.fft.ifftn(out))


def qh_At_rms(a6, N, ng=4):
    n1 = np.fft.fftfreq(N, d=1.0 / N)
    dx = L / N
    qh = tr.qh_symbol(2.0 * math.pi * n1 / L * dx, ng) / dx
    tot = 0.0
    for (i, j) in COMP:
        F = np.fft.fftn(a6[(i, j)])
        k2 = qh[:, None, None] ** 2 + qh[None, :, None] ** 2 + qh[None, None, :] ** 2
        tot += (1.0 if i == j else 2.0) * np.sum(np.abs(F) ** 2 * k2) / N ** 6
    return math.sqrt(tot)


def centred_div(a6, N, ng=4):
    """D_j A_ij with the centred first-difference symbol i qh (spectral form of the stencil)."""
    n1 = np.fft.fftfreq(N, d=1.0 / N)
    dx = L / N
    qh = tr.qh_symbol(2.0 * math.pi * n1 / L * dx, ng) / dx
    Q = [qh[:, None, None], qh[None, :, None], qh[None, None, :]]
    A = {}
    for (i, j) in COMP:
        A[(i, j)] = A[(j, i)] = np.fft.fftn(a6[(i, j)])
    return [np.real(np.fft.ifftn(sum(1j * Q[j] * A[(i, j)] for j in range(3)))) for i in range(3)]


def cmd_con(a):
    import figstyle as fs
    import matplotlib.pyplot as plt
    runs = dict(zip(a.labels, a.runs))
    scales = dict(zip(a.labels, a.scales))
    res = {}

    def load(lab, d):
        h, f = read_fields(d, ["H", "Mx", "My", "Mz", "chi"])
        _, g6 = read6(d, NAMES_G, minus_delta=True)
        _, a6 = read6(d, NAMES_A)
        return h, f, g6, a6

    dz = dumps(a.zero) if a.zero else None

    def pair(lp, lm, tag):
        dp, dm = dumps(runs[lp]), dumps(runs[lm])
        s = scales[lp]
        rows = []
        for idx, (x, y) in enumerate(zip(dp, dm)):
            hp, fp, gp, ap = load(lp, x)
            hm, fm, gm, am = load(lm, y)
            if abs(hp["time"] - hm["time"]) > 1e-12:
                continue
            N = gp[(0, 0)].shape[0]
            OH = 0.5 * (fp["H"] - fm["H"])
            EH = 0.5 * (fp["H"] + fm["H"])
            OM = [0.5 * (fp[c] - fm[c]) for c in ("Mx", "My", "Mz")]
            EM = [0.5 * (fp[c] + fm[c]) for c in ("Mx", "My", "Mz")]
            if dz is not None:
                # subtract the s = 0 run (the constraint violation of the homogeneous evolution, even in s)
                hz, fz = read_fields(dz[idx], ["H", "Mx", "My", "Mz"])
                if abs(hz["time"] - hp["time"]) > 1e-12:
                    raise ValueError("zero run dump times differ")
                EH = EH - fz["H"]
                EM = [e - fz[c] for e, c in zip(EM, ("Mx", "My", "Mz"))]
            og = {c: 0.5 * (gp[c] - gm[c]) for c in COMP}
            oa = {c: 0.5 * (ap[c] - am[c]) for c in COMP}
            chib = 0.5 * (np.mean(fp["chi"]) + np.mean(fm["chi"]))
            Rlin = stencil_residual(og, chib, N)
            qa = qh_At_rms(oa, N)
            rmsOH = float(np.sqrt(np.mean(OH ** 2)))
            row = dict(time=hp["time"], rms_OH=rmsOH, rms_Rlin=float(np.sqrt(np.mean(Rlin ** 2))),
                       OH_minus_Rlin_over_rmsOH=float(np.sqrt(np.mean((OH - Rlin) ** 2)) / max(rmsOH, 1e-300)),
                       OH_plus_Rlin_over_rmsOH=float(np.sqrt(np.mean((OH + Rlin) ** 2)) / max(rmsOH, 1e-300)),
                       rms_EH=float(np.sqrt(np.mean(EH ** 2))),
                       rms_OM=float(np.sqrt(np.mean(sum(m ** 2 for m in OM)))),
                       rms_EM=float(np.sqrt(np.mean(sum(m ** 2 for m in EM)))),
                       rms_qhAt_odd=qa, rms_At_odd=rms6(oa), dx=L / N, scale=s)
            row["OM_over_qhAt"] = row["rms_OM"] / qa if qa > 0 else None
            row["OM_over_At_dx"] = row["rms_OM"] / (row["rms_At_odd"] / (L / N))
            # T4: odd part of gt: its non-TT fraction; centred divergence of odd At
            div = centred_div(oa, N)
            row["div_odd_At_over_qhAt"] = float(np.sqrt(np.mean(sum(d ** 2 for d in div)))) / qa
            K, _ = tp.kappa_grid(N, L, "stencil", 4)
            Hc = tp.to_coeffs(og, L)
            T = tp.tt_project(Hc, K)
            row["nonTT_fraction_odd_gt"] = float(tp.box_variance(Hc - T, L) / tp.box_variance(Hc, L))
            rows.append(row)
        res[tag] = rows
        print(tag, json.dumps(rows[-1]))

    for tag, lp, lm in a.pairs:
        pair(lp, lm, tag)
    # even-part scaling between two pairs (s and s/2)
    if a.even:
        t1, t2 = a.even
        rr = []
        for x, y in zip(res[t1], res[t2]):
            if abs(x["time"] - y["time"]) > 1e-12:
                continue
            rr.append(dict(time=x["time"], EH_ratio=y["rms_EH"] / x["rms_EH"] if x["rms_EH"] > 0 else None,
                           EM_ratio=y["rms_EM"] / x["rms_EM"] if x["rms_EM"] > 0 else None))
        res["even_ratio"] = rr
    # T4 algebraic: det and trace for single runs
    alg = {}
    for lab in a.alg or []:
        mx_det, mx_tr = 0.0, 0.0
        for d in dumps(runs[lab]):
            _, g6 = read6(d, NAMES_G)
            _, a6 = read6(d, NAMES_A)
            g = np.zeros((3, 3) + g6[(0, 0)].shape)
            A = np.zeros_like(g)
            for (i, j) in COMP:
                g[i, j] = g[j, i] = g6[(i, j)]
                A[i, j] = A[j, i] = a6[(i, j)]
            gm = np.moveaxis(g, (0, 1), (-2, -1))
            det = np.linalg.det(gm)
            gi = np.linalg.inv(gm)
            trA = np.einsum("...ij,ij...->...", gi, A)
            mx_det = max(mx_det, float(np.max(np.abs(det - 1.0))))
            mx_tr = max(mx_tr, float(np.max(np.abs(trA)) / np.max(np.abs(A))))
        alg[lab] = dict(max_abs_det_minus_1=mx_det, max_trace_over_maxA=mx_tr)
        print("alg", lab, alg[lab])
    res["alg"] = alg
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "con.json"), "w"), indent=1)
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.6))
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["yellow"], "k", "0.5", "g", "c", "m"]
    for c, (tag, lp, lm) in zip(cols, a.pairs):
        r = res[tag]
        t = [x["time"] for x in r]
        ax[0].semilogy(t, [max(x["OM_over_qhAt"] or 1e-30, 1e-30) for x in r], "-", color=c, label=tag)
        ax[1].semilogy(t, [max(x["OH_minus_Rlin_over_rmsOH"], 1e-30) for x in r], "-", color=c, label=tag)
    if "even_ratio" in res:
        t = [x["time"] for x in res["even_ratio"]]
        ax[2].plot(t, [x["EH_ratio"] for x in res["even_ratio"]], "-", color=fs.PAL["blue"], label="E[H](s/2)/E[H](s)")
        ax[2].plot(t, [x["EM_ratio"] for x in res["even_ratio"]], "--", color=fs.PAL["red"], label="E[M](s/2)/E[M](s)")
        ax[2].axhspan(0.24, 0.26, color="0.9")
        ax[2].set_ylim(0.0, 0.5)
        ax[2].legend(fontsize=6, frameon=False)
    ax[0].set_ylabel(r"rms $O[M]$ / rms$(q_h \tilde A)$")
    ax[1].set_ylabel(r"rms$(O[H]-R_{\rm lin})$/rms $O[H]$")
    for x in ax:
        x.set_xlabel("t")
    ax[0].legend(fontsize=5.5, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_con"))
    plt.close(fig)


# ------------------------------------------------------------------ T5: scalar + tensor vs scalar only
def cmd_sc(a):
    import figstyle as fs
    import matplotlib.pyplot as plt
    res = dict(t0={}, noise_identical=[], R=[])
    dA, dB, dC = dumps(a.A), dumps(a.B), dumps(a.C)
    names0 = ["phi", "Pi", "chi", "K"]
    _, fa = read_fields(dA[0], names0)
    _, fb = read_fields(dB[0], names0)
    res["t0"] = {n: bool(np.array_equal(fa[n], fb[n])) for n in names0}
    noisen = [f"noise{i}" for i in range(6)]
    for x, y in zip(dA, dB):
        _, na = read_fields(x, noisen)
        _, nb = read_fields(y, noisen)
        res["noise_identical"].append(bool(all(np.array_equal(na[n], nb[n]) for n in noisen)))
    # R^NR per mode by ladder_lib.curvature (Track E's reader), odd/even parts in the tensor amplitude
    hdrA = ll.read_header(dA[0])
    N = hdrA["nx"][0]
    modes = ll.Modes(N, NMAX2)
    for x, y, z in zip(dA, dB, dC):
        out = []
        for d in (x, y, z):
            h, f = ll.read_dump(d, ll.CURV_VARS)
            out.append((h, ll.curvature(modes, f)[0]))
        RA, RB, RC = out[0][1], out[1][1], out[2][1]
        nA = float(np.sqrt(np.mean(np.abs(RA) ** 2)))
        res["R"].append(dict(time=out[0][0]["time"], rel_change=float(np.sqrt(np.mean(np.abs(RB - RA) ** 2))) / nA,
                             odd_part=float(np.sqrt(np.mean(np.abs(0.5 * (RB - RC)) ** 2))) / nA,
                             even_part=float(np.sqrt(np.mean(np.abs(0.5 * (RB + RC) - RA) ** 2))) / nA))
    # shell spectra at the last dump (shells with more than 10 hemisphere modes)
    q2 = modes.n2
    u, inv, cnt = np.unique(q2, return_inverse=True, return_counts=True)
    sA = np.bincount(inv, weights=np.abs(RA) ** 2) / cnt
    sB = np.bincount(inv, weights=np.abs(RB) ** 2) / cnt
    sel = cnt > 10
    res["shell_last"] = dict(n2=u[sel].tolist(), ratio_minus_1=(sB[sel] / sA[sel] - 1).tolist(), count=cnt[sel].tolist())
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "t5.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "R"}, indent=1)[:3000])
    print("R last", res["R"][-1])
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH * 0.75, 2.5))
    t = [r["time"] for r in res["R"]]
    ax[0].semilogy(t, [max(r["rel_change"], 1e-30) for r in res["R"]], "-", color=fs.PAL["blue"], label="rms(R_B-R_A)/rms R_A")
    ax[0].semilogy(t, [max(r["even_part"], 1e-30) for r in res["R"]], "--", color=fs.PAL["red"], label="even part")
    ax[0].axhline(1e-4, **fs.GUIDE)
    ax[0].legend(fontsize=6, frameon=False)
    ax[0].set_xlabel("t")
    if res["shell_last"]:
        ax[1].plot(np.sqrt(res["shell_last"]["n2"]), res["shell_last"]["ratio_minus_1"], "o", ms=3, color=fs.PAL["blue"])
        ax[1].axhline(0, **fs.GUIDE)
        ax[1].set_xlabel("|n|")
        ax[1].set_ylabel(r"$\Delta_B[R]/\Delta_A[R]-1$ (last dump)")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_t5"))
    plt.close(fig)


# ------------------------------------------------------------------ T9(b), (c): both sectors against the scalar-only twin
def cmd_t9(a):
    """Constraint records of a run with both sectors (T) against its scalar-only twin (S): ratios of <|H|/[H]> and
    <|M|/[M]> (columns 3 and 6 of .sf.con.hst, zero-based) after N = nmin; per dump, H_T - H_S against the stencil
    residual of gt_T - gt_S (the first-order term of the diagonal second differences, SPEC 6.3); R^NR shell spectra
    of the last dump (T9(b))."""
    import figstyle as fs
    import matplotlib.pyplot as plt
    base = a.base
    cT = np.loadtxt(os.path.join(a.T, base + ".sf.con.hst"))
    cS = np.loadtxt(os.path.join(a.S, base + ".sf.con.hst"))
    n = min(len(cT), len(cS))
    cT, cS = cT[:n], cS[:n]
    sel = cT[:, 2] >= a.nmin
    rH = cT[sel, 3] / cS[sel, 3]
    rM = cT[sel, 6] / cS[sel, 6]
    res = dict(records=int(sel.sum()), H_ratio_max=float(rH.max()), H_ratio_min=float(rH.min()),
               M_ratio_max=float(rM.max()), M_ratio_min=float(rM.min()),
               N_at_H_max=float(cT[sel, 2][np.argmax(rH)]), N_at_M_max=float(cT[sel, 2][np.argmax(rM)]))
    rows = []
    dT, dS = sorted(glob.glob(os.path.join(a.T, base + ".sf.*.dump"))), sorted(glob.glob(os.path.join(a.S, base + ".sf.*.dump")))
    for x, y in zip(dT, dS):
        hT, fT = read_fields(x, ["H", "chi"])
        hS, fS = read_fields(y, ["H", "chi"])
        _, gT = read6(x, NAMES_G)
        _, gS = read6(y, NAMES_G)
        N = gT[(0, 0)].shape[0]
        dg = {c: gT[c] - gS[c] for c in COMP}
        D = fT["H"] - fS["H"]
        R = stencil_residual(dg, float(np.mean(fT["chi"])), N, a.nghost)
        rD = float(np.sqrt(np.mean(D ** 2)))
        rows.append(dict(time=hT["time"], rms_dH=rD, rms_Rlin=float(np.sqrt(np.mean(R ** 2))),
                         rms_H_S=float(np.sqrt(np.mean(fS["H"] ** 2))),
                         dH_minus_Rlin_over_dH=float(np.sqrt(np.mean((D - R) ** 2)) / max(rD, 1e-300))))
    res["dumps"] = rows
    # T9(b): R^NR shell spectra of the last dump
    hdr = ll.read_header(dT[-1])
    modes = ll.Modes(hdr["nx"][0], a.nmax2)
    RT = ll.curvature(modes, ll.read_dump(dT[-1], ll.CURV_VARS)[1])[0]
    RS = ll.curvature(modes, ll.read_dump(dS[-1], ll.CURV_VARS)[1])[0]
    u, inv, cnt = np.unique(modes.n2, return_inverse=True, return_counts=True)
    sT = np.bincount(inv, weights=np.abs(RT) ** 2) / cnt
    sS = np.bincount(inv, weights=np.abs(RS) ** 2) / cnt
    m = cnt > 10
    res["R_shell_ratio_minus_1_max"] = float(np.max(np.abs(sT[m] / sS[m] - 1)))
    res["R_rms_rel_change"] = float(np.sqrt(np.mean(np.abs(RT - RS) ** 2) / np.mean(np.abs(RS) ** 2)))
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "t9.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "dumps"}, indent=1))
    for r in rows:
        print(r)
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH * 0.8, 2.6))
    N_ = cT[:, 2]
    ax[0].semilogy(N_, cT[:, 3], "-", color=fs.PAL["red"], label=r"$\langle|H|/[H]\rangle$ both sectors")
    ax[0].semilogy(N_, cS[:, 3], "--", color=fs.PAL["red"], label="scalar only")
    ax[0].semilogy(N_, cT[:, 6], "-", color=fs.PAL["blue"], label=r"$\langle|M|/[M]\rangle$ both sectors")
    ax[0].semilogy(N_, cS[:, 6], "--", color=fs.PAL["blue"], label="scalar only")
    ax[0].set_xlabel("N - N*")
    ax[0].legend(fontsize=5.5, frameon=False)
    ax[1].plot(N_[sel], rH, "-", color=fs.PAL["red"], label="H ratio")
    ax[1].plot(N_[sel], rM, "-", color=fs.PAL["blue"], label="M ratio")
    ax[1].axhline(1.5, **fs.GUIDE)
    ax[1].set_yscale("log")
    ax[1].set_xlabel("N - N*")
    ax[1].set_ylabel("both sectors / scalar only")
    ax[1].legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_t9"))
    plt.close(fig)


# ------------------------------------------------------------------ item (3): TT part of scalar-only runs
def cmd_tt(a):
    import figstyle as fs
    import matplotlib.pyplot as plt
    res = {}
    for run, lab in zip(a.runs, a.labels):
        rows = []
        for d in dumps(run):
            h, g6 = read6(d, NAMES_G, minus_delta=True)
            N = g6[(0, 0)].shape[0]
            Hc = tp.to_coeffs(g6, L)
            row = dict(time=h["time"], box_all=tp.box_variance(Hc, L))
            for proj in ("stencil", "continuum"):
                K, _ = tp.kappa_grid(N, L, proj, 4)
                T = tp.tt_project(Hc, K)
                row["box_tt_" + proj] = tp.box_variance(T, L)
                sp = tp.shell_power(T, N, L, nmax2=NMAX2)
                row["Delta_tt_" + proj] = sp["Delta"].tolist()
                row["n2"] = sp["n2"].tolist()
            rows.append(row)
        res[lab] = rows
        print(lab, "N", N, "last", rows[-1]["time"], rows[-1]["box_tt_stencil"] / rows[-1]["box_all"])
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "tt.json"), "w"), indent=1)
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH * 0.8, 2.6))
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["yellow"], "k"]
    for c, lab in zip(cols, a.labels):
        r = res[lab]
        t = [x["time"] for x in r]
        ax[0].semilogy(t, [x["box_tt_stencil"] for x in r], "-", color=c, label=lab)
        ax[0].semilogy(t, [x["box_tt_continuum"] for x in r], ":", color=c)
        ax[1].loglog(np.sqrt(r[-1]["n2"]), np.maximum(r[-1]["Delta_tt_stencil"], 1e-40), "o-", ms=2, color=c, label=lab)
    ax[0].set_xlabel("t")
    ax[0].set_ylabel(r"TT box variance of $\tilde\gamma-\delta$")
    ax[0].legend(fontsize=6, frameon=False)
    ax[1].set_xlabel("|n|")
    ax[1].set_ylabel(r"$\Delta[h^{TT}]$ at the last dump")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_tt_scalar"))
    plt.close(fig)


def cmd_predict(a):
    """Numbers of the predictions from Track E's reference alone (no run output read)."""
    import figstyle as fs
    import matplotlib.pyplot as plt
    nlist = hemi()
    n2 = (nlist * nlist).sum(1)
    bp, bx = draws(nlist)
    ref = LinRef()
    times = np.arange(0.0, 8.5 + 1e-9, 0.25)
    Ne = ref.bg.N_of_t(times)
    Ne[0] = 0.0
    res = dict(times=times.tolist(), N_of_t=Ne.tolist(), modes=int(len(nlist)))
    gcon = np.zeros((len(nlist), len(times)), complex)
    for m in range(len(nlist)):
        gcon[m] = ref.run(n2[m], float(n2[m]), Ne)[0]
    w2 = np.abs(bp) ** 2 + np.abs(bx) ** 2
    res["var_own_con"] = (4.0 / L ** 3 * np.sum(np.abs(gcon) ** 2 * w2[:, None], axis=0)).tolist()
    res["var_expect"] = (8.0 / L ** 3 * np.sum(np.abs(gcon) ** 2, axis=0)).tolist()
    res["sd_expect"] = np.sqrt(2.0 * np.sum((4.0 / L ** 3 * np.abs(gcon) ** 2) ** 2, axis=0)).tolist()
    for N in a.meshes:
        q2 = lattice_q2(nlist, N)
        glat = np.zeros_like(gcon)
        for m in range(len(nlist)):
            glat[m] = ref.run(n2[m], q2[m], Ne)[0]
        both = np.concatenate([bp[:, None] * glat, bx[:, None] * glat])
        bothc = np.concatenate([bp[:, None] * gcon, bx[:, None] * gcon])
        e_lat_vs_con = np.sqrt(np.mean(np.abs(both - bothc) ** 2, axis=0) / np.mean(np.abs(bothc) ** 2, axis=0))
        low = np.concatenate([n2 <= 16, n2 <= 16])
        e_low = np.sqrt(np.mean(np.abs(both - bothc)[low] ** 2, axis=0) / np.mean(np.abs(bothc)[low] ** 2, axis=0))
        var_lat = 4.0 / L ** 3 * np.sum(np.abs(glat) ** 2 * w2[:, None], axis=0)
        frozen = np.abs(glat[:, -1]) / np.abs(gcon[:, -1]) - 1.0
        res[f"N{N}"] = dict(e_lat_vs_con=e_lat_vs_con.tolist(), e_lat_vs_con_low16=e_low.tolist(),
                            var_own_lat=var_lat.tolist(),
                            frozen_rel_max=float(np.max(np.abs(frozen))), frozen_rel_rms=float(np.sqrt(np.mean(frozen ** 2))),
                            q2_over_k2_min=float(np.min(q2 / n2)), dx=L / N)
        print(f"N{N}: e(lat vs con) end {e_lat_vs_con[-1]:.3e} (low16 {e_low[-1]:.3e}); frozen max {res[f'N{N}']['frozen_rel_max']:.3e}"
              f"; var_own_lat/var_own_con-1 end {var_lat[-1] / res['var_own_con'][-1] - 1:.3e}")
    vo, ve, sd = res["var_own_con"][-1], res["var_expect"][-1], res["sd_expect"][-1]
    print(f"T10: own {vo:.4e} expect {ve:.4e} sd {sd:.3e} ({sd / ve * 100:.1f} %) z = {(vo - ve) / sd:.2f}")
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "predict.json"), "w"), indent=1)
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH * 0.8, 2.6))
    for N, c in zip(a.meshes, [fs.PAL["blue"], fs.PAL["red"], fs.PAL["yellow"]]):
        r = res[f"N{N}"]
        ax[0].semilogy(times, np.maximum(r["e_lat_vs_con"], 1e-18), "-", color=c, label=f"{N}$^3$ all")
        ax[0].semilogy(times, np.maximum(r["e_lat_vs_con_low16"], 1e-18), ":", color=c, label=f"{N}$^3$ $|n|^2\\leq16$")
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("rms |lattice - continuum| / rms")
    ax[0].legend(fontsize=6, frameon=False)
    ax[1].semilogy(times, res["var_own_con"], "-", color=fs.PAL["blue"], label="realisation (own sum)")
    ax[1].semilogy(times, res["var_expect"], "--", color="k", label="expectation")
    ax[1].fill_between(times, np.array(res["var_expect"]) - 3 * np.array(res["sd_expect"]),
                       np.array(res["var_expect"]) + 3 * np.array(res["sd_expect"]), color="0.85")
    ax[1].set_xlabel("t")
    ax[1].set_ylabel(r"$\langle h_{ij}h_{ij}\rangle$")
    ax[1].legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_predict"))
    plt.close(fig)


def cmd_amend(a):
    """The proposed amended T3/T4 criteria evaluated on a `con` output with pairs s1 (s = 1), sh (1/2), m3 (1e-3)."""
    c = json.load(open(a.con))
    s1, sh, m3 = c["s1"], c["sh"], c["m3"]
    er = c.get("even_ratio", [])
    rows = []
    for i, (x, y, z) in enumerate(zip(s1, sh, m3)):
        FM = z["rms_OM"]
        FH = z["OH_minus_Rlin_over_rmsOH"] * z["rms_OH"]
        RH = x["OH_minus_Rlin_over_rmsOH"] * x["rms_OH"]
        FD = z["div_odd_At_over_qhAt"] * z["rms_qhAt_odd"]
        D1 = x["div_odd_At_over_qhAt"] * x["rms_qhAt_odd"]
        row = dict(time=x["time"],
                   A2_OM_over_floor=x["rms_OM"] / FM, A2_div_over_floor=D1 / FD,
                   A3_H_remainder=RH, A3_bound=1e-3 * x["rms_OH"] + 2 * FH, A3_holds=bool(RH <= 1e-3 * x["rms_OH"] + 2 * FH),
                   floor_EH=z["rms_EH"], floor_EM=z["rms_EM"])
        if i < len(er):
            e = er[i]
            EHh, EMh = y["rms_EH"], y["rms_EM"]
            row.update(A4_EH_ratio=e["EH_ratio"], A4_EH_applies=bool(EHh > 10 * z["rms_EH"]),
                       A4_EM_ratio=e["EM_ratio"], A4_EM_applies=bool(EMh > 10 * z["rms_EM"]))
            row["A4_EH_holds"] = (not row["A4_EH_applies"]) or (0.24 <= e["EH_ratio"] <= 0.26)
            row["A4_EM_holds"] = (not row["A4_EM_applies"]) or (0.24 <= e["EM_ratio"] <= 0.26)
        rows.append(row)
    summ = dict(A2_OM_max_over_floor=max(r["A2_OM_over_floor"] for r in rows),
                A2_div_max_over_floor=max(r["A2_div_over_floor"] for r in rows),
                A3_all_hold=all(r["A3_holds"] for r in rows),
                A4_EH_all_hold=all(r.get("A4_EH_holds", True) for r in rows),
                A4_EM_all_hold=all(r.get("A4_EM_holds", True) for r in rows),
                A4_EH_dumps_applied=sum(1 for r in rows if r.get("A4_EH_applies")),
                A4_EM_dumps_applied=sum(1 for r in rows if r.get("A4_EM_applies")))
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(summary=summ, rows=rows), open(os.path.join(a.out, "amend.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))
    for r in rows[::3]:
        print({k: (round(v, 4) if isinstance(v, float) and abs(v) > 1e-3 else v) for k, v in r.items()})


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("amend")
    p.add_argument("out")
    p.add_argument("--con", required=True)
    p = sub.add_parser("predict")
    p.add_argument("out")
    p.add_argument("--meshes", nargs="+", type=int, default=[32, 64])
    p = sub.add_parser("t0")
    p.add_argument("out")
    p.add_argument("--pair", nargs=3, action="append", dest="pairs", metavar=("NAME", "A", "B"))
    p = sub.add_parser("t1")
    p.add_argument("out")
    p.add_argument("--run", required=True)
    p = sub.add_parser("t7")
    p.add_argument("out")
    p.add_argument("--straight", required=True)
    p.add_argument("--restarted", required=True)
    p = sub.add_parser("lin")
    p.add_argument("out")
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--labels", nargs="+", required=True)
    p.add_argument("--scales", nargs="+", type=float, required=True)
    p.add_argument("--conv", nargs="+")
    p.add_argument("--tmax", type=float)
    p.add_argument("--nghost", type=int, default=4)
    p.add_argument("--nosource", action="store_true", help="reference without the kick (noise_kick_tensor = false)")
    p = sub.add_parser("con")
    p.add_argument("out")
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--labels", nargs="+", required=True)
    p.add_argument("--scales", nargs="+", type=float, required=True)
    p.add_argument("--pair", nargs=3, action="append", dest="pairs", metavar=("TAG", "PLUS", "MINUS"))
    p.add_argument("--even", nargs=2)
    p.add_argument("--alg", nargs="+")
    p.add_argument("--zero", help="the s = 0 run whose H and M are subtracted from the even parts")
    p = sub.add_parser("sc")
    p.add_argument("out")
    p.add_argument("--A", required=True)
    p.add_argument("--B", required=True)
    p.add_argument("--C", required=True)
    p = sub.add_parser("t9")
    p.add_argument("out")
    p.add_argument("--T", required=True)
    p.add_argument("--S", required=True)
    p.add_argument("--base", default="usr")
    p.add_argument("--nmin", type=float, default=0.5)
    p.add_argument("--nmax2", type=int, default=64)
    p.add_argument("--nghost", type=int, default=4)
    p = sub.add_parser("tt")
    p.add_argument("out")
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--labels", nargs="+", required=True)
    a = ap.parse_args()
    dict(amend=cmd_amend, predict=cmd_predict, t0=cmd_t0, t1=cmd_t1, t7=cmd_t7, t9=cmd_t9, lin=cmd_lin, con=cmd_con, sc=cmd_sc, tt=cmd_tt)[a.cmd](a)


if __name__ == "__main__":
    main()
