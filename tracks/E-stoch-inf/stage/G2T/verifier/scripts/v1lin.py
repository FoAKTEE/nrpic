"""The verifier's own linear reference for the quadratic (SR) deck (code units G = 1, time 1/H*, a* = 1, L = 2 pi).

Background: phi'' + 3 H phi' + m^2 phi = 0, H^2 = (8 pi/3)(phi'^2/2 + m^2 phi^2/2), (ln a)' = H, from phi0, pi0 of the
deck at t* = 0, integrated backwards to the Bunch-Davies start of each shell (k/aH = 200) and forwards.
Tensor shells: h'' + 3 H h' + (k/a)^2 h = 0, h = A sqrt2 v/a, v = e^(-ik eta)(1 - i aH/k)/sqrt(2k) at the start.
Scalar shells: R'' + (3 + e2) H R' + (k/a)^2 R = 0 with e2 = dln eps1/dN, R = A u/(a sqrt(2 eps1)), u as v.
A = H*/Mpl of the mode files' header (9.4869151038e-06). Lattice tensor field per wave vector n (JOURNAL entry 2,
interface 3.3): y'' + 3 H y' + (qq^2(n)/a^2) y = S_h = h W'' + (2 h' + 3 H h) W', y(0) = W h, y'(0) = (W h)'.
Usage (main): python3 v1lin.py OUTDIR  -> v1lin.json, fig_v1lin.png: (a) sign of the header's eps2, (b) mode
functions at t* against the two mode files, (c) T10 with the lattice sum on the dumps of P1 (E-20261201-150553-0707bfd).
"""
import glob
import json
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib  # noqa: E402

MASS = 1.82877655899024605e-01
PHI0 = -2.66679478988261254e+00
PI0 = 2.97300406808996935e-02
AMP = 9.4869151038e-06
SHARP, SIGMA = 5.0, 1.0
WT = "/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf"
TMODE = WT + "/tensor/spec/modes/modes_tensor_sr_n64.txt"
SMODE = WT + "/ladder/inputs/modes_n64.txt"
RB = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-150553-0707bfd"


def hubble(phi, pi):
    return np.sqrt(8 * np.pi / 3 * (0.5 * pi ** 2 + 0.5 * MASS ** 2 * phi ** 2))


def bg_rhs(t, y):
    phi, pi, lna = y[:3]
    H = hubble(phi, pi)
    return [pi, -3 * H * pi - MASS ** 2 * phi, H]


def bg_derived(phi, pi):
    H = hubble(phi, pi)
    e1 = 4 * np.pi * pi ** 2 / H ** 2
    acc = -3 * H * pi - MASS ** 2 * phi
    e2 = 2 * acc / (H * pi) + 2 * e1          # dln eps1/dN
    return H, e1, e2


def window(k, lna, H, e1, e2):
    x = SHARP * (np.log(SIGMA) + lna + np.log(H) - np.log(k))
    W = 0.5 * (1 + np.tanh(x))
    sech2 = 1 / np.cosh(x) ** 2
    xd = SHARP * H * (1 - e1)
    xdd = SHARP * (-e1 * H ** 2 * (1 - e1) - H ** 2 * e1 * e2)
    return W, 0.5 * sech2 * xd, 0.5 * sech2 * (xdd - 2 * np.tanh(x) * xd ** 2)


def start_time(k):
    """time (< 0) where k/(a H) = 200 on the background integrated backwards"""
    ev = lambda t, y: np.log(k / 200.0) - y[2] - np.log(hubble(y[0], y[1]))  # noqa: E731
    ev.terminal = True
    s = solve_ivp(bg_rhs, [0, -40], [PHI0, PI0, 0.0], events=ev, rtol=1e-12, atol=1e-14)
    return s.t_events[0][0], s.y_events[0][0]


def bd(k, phi, pi, lna, kind):
    a = np.exp(lna)
    H, e1, e2 = bg_derived(phi, pi)
    v = (1 - 1j * a * H / k) / np.sqrt(2 * k)
    vet = (-1j * k - a * H + 1j * a ** 2 * H ** 2 / k) / np.sqrt(2 * k)       # dv/deta
    vd = vet / a                                                                   # dv/dt
    if kind == "t":
        return AMP * np.sqrt(2) * v / a, AMP * np.sqrt(2) * (vd / a - H * v / a)
    z = a * np.sqrt(2 * e1)
    zd = z * H * (1 + e2 / 2)
    return AMP * v / z, AMP * (vd - zd / z * v) / z


def shell_solution(n2, t_out, lattice_qq2=()):
    """continuum h_q, h'_q, R_q, R'_q at t_out (>= 0) and, for each qq^2 in lattice_qq2, y, y' at t_out"""
    k = np.sqrt(n2)
    t0, y0 = start_time(k)
    ht, hdt = bd(k, *y0, "t")
    rs, rds = bd(k, *y0, "s")

    def rhs(t, Y):
        phi, pi, lna = Y[:3]
        H, e1, e2 = bg_derived(phi, pi)
        a2 = np.exp(2 * lna)
        out = list(bg_rhs(t, Y[:3]))
        h, hd, R, Rd = Y[3] + 1j * Y[4], Y[5] + 1j * Y[6], Y[7] + 1j * Y[8], Y[9] + 1j * Y[10]
        hdd = -3 * H * hd - k * k / a2 * h
        Rdd = -(3 + e2) * H * Rd - k * k / a2 * R
        out += [hd.real, hd.imag, hdd.real, hdd.imag, Rd.real, Rd.imag, Rdd.real, Rdd.imag]
        if len(Y) > 11:
            W, W1, W2 = window(k, lna, H, e1, e2)
            S = h * W2 + (2 * hd + 3 * H * h) * W1
            for j, qq2 in enumerate(lattice_qq2):
                b = 11 + 4 * j
                yv, yd = Y[b] + 1j * Y[b + 1], Y[b + 2] + 1j * Y[b + 3]
                ydd = -3 * H * yd - qq2 / a2 * yv + S
                out += [yd.real, yd.imag, ydd.real, ydd.imag]
        return out

    Y0 = [*y0, ht.real, ht.imag, hdt.real, hdt.imag, rs.real, rs.imag, rds.real, rds.imag]
    s1 = solve_ivp(rhs, [t0, 0.0], Y0, rtol=1e-11, atol=1e-30, method="DOP853")
    Y1 = list(s1.y[:, -1])
    phi, pi, lna = Y1[:3]
    H, e1, e2 = bg_derived(phi, pi)
    W, W1, W2 = window(k, lna, H, e1, e2)
    h0, hd0 = Y1[3] + 1j * Y1[4], Y1[5] + 1j * Y1[6]
    for qq2 in lattice_qq2:
        y = W * h0
        yd = W1 * h0 + W * hd0
        Y1 += [y.real, y.imag, yd.real, yd.imag]
    s2 = solve_ivp(rhs, [0.0, max(t_out)], Y1, rtol=1e-11, atol=1e-30, method="DOP853", t_eval=sorted(t_out),
                   dense_output=False)
    Ys = s2.y
    res = dict(t=s2.t, t0=t0, h=Ys[3] + 1j * Ys[4], hd=Ys[5] + 1j * Ys[6], R=Ys[7] + 1j * Ys[8],
               Rd=Ys[9] + 1j * Ys[10], lna=Ys[2], phi=Ys[0], pi=Ys[1],
               h_star=h0, hd_star=hd0, R_star=Y1[7] + 1j * Y1[8], Rd_star=Y1[9] + 1j * Y1[10])
    res["y"] = [Ys[11 + 4 * j] + 1j * Ys[12 + 4 * j] for j in range(len(lattice_qq2))]
    return res


def lattice_qq2(n, N, L):
    t = 2 * np.pi * np.asarray(n, float) / N
    return float(np.sum(vlib.second_symbol(t))) / (L / N) ** 2


def reference(times, N, L, nmax2=64):
    """per shell continuum solutions and per hemisphere mode the lattice y at `times`"""
    modes = vlib.hemisphere(nmax2)
    shells = sorted(set(n[0] ** 2 + n[1] ** 2 + n[2] ** 2 for n in modes))
    out = {}
    ymode = {}
    for n2 in shells:
        ms = [n for n in modes if n[0] ** 2 + n[1] ** 2 + n[2] ** 2 == n2]
        qq = sorted(set(round(lattice_qq2(n, N, L), 12) for n in ms))
        r = shell_solution(n2, times, qq)
        out[n2] = r
        for n in ms:
            j = qq.index(round(lattice_qq2(n, N, L), 12))
            ymode[n] = r["y"][j]
    return out, ymode


def main(outdir):
    res = {}
    # (a) eps2 sign
    H, e1, e2 = bg_derived(PHI0, PI0)
    hdr, _ = vlib.read_tmodes(RB + "/P1/sr.sf.00000.tmodes")
    res["a_H_mine"], res["a_H_header"] = float(H), hdr["H"]
    res["a_eps1_mine"], res["a_eps1_header"] = float(e1), hdr["eps1"]
    res["a_eps2_dlneps1dN_mine"], res["a_eps2_header"] = float(e2), hdr["eps2"]
    # (b) mode functions at t* and (c) T10 with the lattice sum on P1
    files = sorted(glob.glob(RB + "/P1/sr.sf.*.dump"))
    d0 = vlib.read_dump(files[0])
    N, L = d0["n"][0], d0["L"]
    times = []
    for f in files:
        with open(f, "rb") as fh:
            fh.seek(64)
            times.append(float(np.frombuffer(fh.read(8), "<f8")[0]))
    shells, ymode = reference(times, N, L)
    tm = vlib.read_modefile(TMODE)
    sm = vlib.read_modefile(SMODE)
    bt = []
    for n2, r in shells.items():
        bt.append(dict(n2=n2, h_abs=abs(r["h_star"]) / abs(tm[n2][0]) - 1,
                       h_ratio=abs(r["hd_star"] / r["h_star"] - tm[n2][1] / tm[n2][0]) / abs(tm[n2][1] / tm[n2][0]),
                       R_abs=abs(r["R_star"]) / abs(sm[n2][0]) - 1,
                       R_ratio=abs(r["Rd_star"] / r["R_star"] - sm[n2][1] / sm[n2][0]) / abs(sm[n2][1] / sm[n2][0])))
    res["b_max"] = {q: float(max(abs(x[q]) for x in bt)) for q in ("h_abs", "h_ratio", "R_abs", "R_ratio")}
    res["b_rows"] = bt
    modes = vlib.hemisphere(64)
    B = {n: (vlib.beta(20261115, n, 1), vlib.beta(20261115, n, 2)) for n in modes}
    rows = []
    for i, f in enumerate(files):
        d = vlib.read_dump(f)
        ff = d["f"]
        tr = (ff["gxx"] + ff["gyy"] + ff["gzz"]) / 3.0
        var = sum((1 if a == b else 2) * np.mean((ff[g] - (tr if a == b else 0.0)) ** 2)
                  for (a, b), g in zip(vlib.COMP, vlib.GNAMES))
        lat = 4 * L ** -3 * sum(abs(ymode[n][i]) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2) for n in modes)
        # continuum reference W h with my own mode functions and window
        cont = 0.0
        for n in modes:
            n2 = n[0] ** 2 + n[1] ** 2 + n[2] ** 2
            r = shells[n2]
            Hh, e1_, e2_ = bg_derived(r["phi"][i], r["pi"][i])
            W = window(np.sqrt(n2), r["lna"][i], Hh, e1_, e2_)[0]
            cont += 4 * L ** -3 * abs(W * r["h"][i]) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2)
        rows.append(dict(t=d["time"], mesh=float(var), lattice=float(lat), continuum=float(cont),
                         rel_lattice=float(var / lat - 1), rel_continuum=float(var / cont - 1)))
    res["c_rows"] = rows
    res["c_max_rel_lattice_after_0.25"] = max(abs(r["rel_lattice"]) for r in rows if r["t"] >= 0.25)
    res["c_max_rel_continuum_after_0.25"] = max(abs(r["rel_continuum"]) for r in rows if r["t"] >= 0.25)
    # frozen tensor and scalar power and r per shell at the last time (continuum, my modes)
    fr = []
    for n2, r in shells.items():
        k = np.sqrt(n2)
        Pt = 2 * k ** 3 / np.pi ** 2 * abs(r["h"][-1]) ** 2
        PR = k ** 3 / (2 * np.pi ** 2) * abs(r["R"][-1]) ** 2
        # eps1 at crossing k = aH: from the stored background at the crossing time (search on a fine grid)
        fr.append(dict(n2=n2, Pt=float(Pt), PR=float(PR), r=float(Pt / PR)))
    res["d_frozen"] = fr
    with open(os.path.join(outdir, "v1lin.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
    n2s = [x["n2"] for x in bt]
    for q, lab in (("h_abs", r"$|h|$"), ("h_ratio", r"$h'/h$"), ("R_abs", r"$|R|$"), ("R_ratio", r"$R'/R$")):
        ax[0].semilogy(n2s, [abs(x[q]) + 1e-18 for x in bt], ".", label=lab)
    ax[0].set_xlabel(r"$|n|^2$")
    ax[0].set_ylabel("rel. diff. to the mode file")
    ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("(b) own mode functions at t*", fontsize=9)
    ax[1].semilogy([r["t"] for r in rows], [abs(r["rel_lattice"]) + 1e-18 for r in rows], "o-", ms=3,
                   label="lattice sum (own y_n)")
    ax[1].semilogy([r["t"] for r in rows], [abs(r["rel_continuum"]) + 1e-18 for r in rows], "s-", ms=3,
                   label="continuum sum (own W h)")
    ax[1].axhline(1e-4, color="k", ls="--", lw=0.8)
    ax[1].set_xlabel("t")
    ax[1].set_ylabel("|mesh variance / sum - 1|")
    ax[1].legend(frameon=False, fontsize=7)
    ax[1].set_title("(c) T10 on P1 with own references", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "fig_v1lin.png"), dpi=150)
    print(json.dumps({k: v for k, v in res.items() if not k.endswith("rows") and k != "d_frozen"}, indent=1,
                     default=float))


if __name__ == "__main__":
    main(sys.argv[1])
