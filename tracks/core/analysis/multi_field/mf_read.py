"""Reading of the multi-field tests T1 to T9 (tracks/core/JOURNAL-multi-field.md, entry
2) from the cases of mf_runs.py.  Writes <outdir>/results_<tests>.json and the figures
<outdir>/fig_t*.png.

  python3 mf_read.py <outdir> --runs <run directory of mf_runs.py> [--runs2 <run
      directory of the groups f, s, g>] t1 t2 ...
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
PROB = os.path.join(REPO, "problems", "scalar")

import matplotlib                          # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt            # noqa: E402
from nrpic import figstyle                 # noqa: E402
from nrpic import scalar_field as sf       # noqa: E402
from nrpic import sf_multi as sm           # noqa: E402

figstyle.use_style()
CASES = json.load(open(os.path.join(HERE, "cases.json")))
AMP = CASES["amp"]
LEN = 2.0*np.pi
NORM = LEN**-1.5


def dumps(d, base):
    return sorted(glob.glob(os.path.join(d, base + ".sf.?????.dump")))


def shell_index(n2, n2_shell):
    idx = {int(q): s for s, q in enumerate(n2_shell)}
    return np.array([idx[int(q)] for q in n2])


def first_symbol(kh):
    return 1.5*np.sin(kh) - 0.3*np.sin(2.0*kh) + np.sin(3.0*kh)/30.0


def second_symbol(kh):
    return 49.0/18.0 - 3.0*np.cos(kh) + 0.3*np.cos(2.0*kh) - np.cos(3.0*kh)/45.0


def coef(field, n):
    return sf.analyse(field - field.mean(), n)[0]


def rel(a, b):
    return float(np.sqrt(np.sum(np.abs(a - b)**2)/np.sum(np.abs(b)**2)))


def shell_corr(c1, c2, sidx, nshell):
    out = np.zeros(nshell)
    cnt = np.zeros(nshell, int)
    for s in range(nshell):
        m = sidx == s
        cnt[s] = m.sum()
        out[s] = np.real(np.sum(c1[m]*np.conj(c2[m]))) / \
            np.sqrt(np.sum(np.abs(c1[m])**2)*np.sum(np.abs(c2[m])**2))
    return out, cnt


def save(fig, out, name):
    fig.savefig(os.path.join(out, name + ".png"), dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------------- T1 wave
def t1(runs, out):
    res = {}
    k = 2.0*np.pi*np.array([1.0, 1.0, 0.0])
    om = [np.sqrt(k @ k + 25.0), np.sqrt(k @ k + 9.0)]
    amp = [1.0, 0.5]
    err = {}
    for nn in (8, 16):
        d = sf.read_dump(dumps(os.path.join(runs, "w", f"w2_{nn}"), "mfkg")[-1])
        x = (np.arange(nn) + 0.5)/nn
        ph = k[0]*x[:, None, None] + k[1]*x[None, :, None] + 0.0*x[None, None, :]
        err[nn] = []
        for f, name in enumerate(("phi", "phi2")):
            ex = amp[f]*np.cos(ph - om[f]*d["time"])
            err[nn].append(float(np.abs(d["fields"][name] - ex).max()/amp[f]))
    res["time"] = d["time"]
    res["err8"], res["err16"] = err[8], err[16]
    res["ratio"] = [err[8][f]/err[16][f] for f in range(2)]
    res["order"] = [float(np.log2(r)) for r in res["ratio"]]
    one = sf.read_dump(dumps(os.path.join(runs, "w", "w1_16"), "kg")[-1])
    two = sf.read_dump(dumps(os.path.join(runs, "w", "w2_16"), "mfkg")[-1])
    res["field1_vs_single"] = float(np.abs(one["fields"]["phi"] - two["fields"]["phi"]).max())
    res["field1_identical_bits"] = bool(np.array_equal(one["fields"]["phi"],
                                                       two["fields"]["phi"])
                                        and np.array_equal(one["fields"]["Pi"],
                                                           two["fields"]["Pi"]))
    fig, ax = plt.subplots(figsize=(4.2, 3.4), constrained_layout=True)
    for f, lab in enumerate((r"field 1, $m = 5$", r"field 2, $m = 3$")):
        ax.loglog([8, 16], [err[8][f], err[16][f]], "o-", label=lab)
    ax.loglog([8, 16], [err[8][0], err[8][0]/64.0], "k:", label=r"$N^{-6}$")
    ax.set_xlabel("cells per side")
    ax.set_ylabel(r"max error of $\phi_I$ / amplitude at $t = 0.5$")
    ax.legend()
    save(fig, out, "fig_t1_wave")
    return res


# ------------------------------------------------------------ T2, T3 de Sitter fields
def desitter_case(runs, out, case, pot, exact, tag, nf=2, group="a", base="mfds",
                  mfile=None):
    d = os.path.join(runs, group, case)
    files = dumps(d, base)
    names = ["phi"] + [f"phi{f+1}" for f in range(1, nf)]
    zero = [0.0]*nf
    n, n2 = sf.mode_set(36)
    if mfile is None:
        mfile = "mf_desitter_modes.txt" if case == "ds" else "mf_desitter_mix_modes.txt"
    n2s, u0, du0 = sm.read_mode_file(os.path.join(PROB, mfile))
    sidx = shell_index(n2, n2s)
    alpha = sm.amplitudes(20261201, n, nf)
    nroot = 32
    h = LEN/nroot
    k2lat = second_symbol(2.0*np.pi*n/nroot).sum(axis=1)/h**2
    kcont = np.sqrt(n2s.astype(float))
    recs = [sm.read_modes(f.replace(".dump", ".modes")) for f in files]
    dd = [sf.read_dump(f) for f in files]
    times = np.array([r[0]["lockstep"] for r in recs])
    # lattice response per distinct k2 of the mesh operator (time 0 is the start value)
    keys = np.round(k2lat, 10)
    uniq, inv = np.unique(keys, return_inverse=True)
    resp = np.zeros((len(uniq), len(times), nf, nf), complex)
    wu = np.zeros_like(resp)
    for j in range(len(uniq)):
        q = int(np.where(inv == j)[0][0])
        s = sidx[q]
        te = times[1:] if times[0] == 0.0 else times
        p, _, w = sm.lattice_response(pot, zero, zero, kcont[s], uniq[j],
                                      u0[s], du0[s], te)
        if times[0] == 0.0:
            w0 = sm.window(kcont[s], 1.0, 1.0, 0.0, 0.0)[0]
            resp[j, 0] = w0*u0[s]
            wu[j, 0] = w0*u0[s]
            resp[j, 1:], wu[j, 1:] = p, w
        else:
            resp[j], wu[j] = p, w
    res = dict(times=times.tolist(), lock_err=[], e_lat=[[] for _ in range(nf)],
               e_cont=[[] for _ in range(nf)], r_mesh=[], r_lin=[], rho=[], cross_err=[],
               rho_pairs_last={})
    ratio_last = None
    for it, (rec, dump) in enumerate(zip(recs, dd)):
        head, _, ul, _, _ = rec
        a = head["a"]
        ue = exact(kcont, a)
        res["lock_err"].append(float(np.max(np.sqrt(np.sum(np.abs(ul - ue)**2, axis=(1, 2))
                                                    / np.sum(np.abs(ue)**2, axis=(1, 2))))))
        w = sm.window(kcont, a, head["H"], head["eps1"], head["eps2"])[0]
        c_mesh = [coef(dump["fields"][nm], n) for nm in names]
        c_lat, c_cont = [], []
        for f in range(nf):
            c_lat.append(NORM*np.einsum("qa,aq->q", resp[inv, it, f, :], alpha))
            c_cont.append(NORM*np.einsum("qa,aq->q", (w[:, None, None]*ul)[sidx, f, :],
                                         alpha))
            res["e_lat"][f].append(rel(c_mesh[f], c_lat[f]))
            res["e_cont"][f].append(rel(c_mesh[f], c_cont[f]))
        rm, cnt = shell_corr(c_mesh[0], c_mesh[1], sidx, len(n2s))
        rl, _ = shell_corr(c_lat[0], c_lat[1], sidx, len(n2s))
        f1, f2 = (w[:, None]*ul[:, 0, :]), (w[:, None]*ul[:, 1, :])
        rho = np.real(np.sum(f1*np.conj(f2), axis=1)) / \
            np.sqrt(np.sum(np.abs(f1)**2, axis=1)*np.sum(np.abs(f2)**2, axis=1))
        res["r_mesh"].append(rm.tolist())
        res["r_lin"].append(rl.tolist())
        res["rho"].append(rho.tolist())
        worst = 0.0
        for fa in range(nf):
            for fb in range(fa + 1, nf):
                cm = np.array([np.sum(c_mesh[fa][sidx == s]*np.conj(c_mesh[fb][sidx == s]))
                               for s in range(len(n2s))])
                cl = np.array([np.sum(c_lat[fa][sidx == s]*np.conj(c_lat[fb][sidx == s]))
                               for s in range(len(n2s))])
                pn = np.array([np.sqrt(np.sum(np.abs(c_lat[fa][sidx == s])**2)
                                       * np.sum(np.abs(c_lat[fb][sidx == s])**2))
                               for s in range(len(n2s))])
                worst = max(worst, float(np.max(np.abs(cm - cl)/pn)))
                if it == len(recs) - 1:
                    ga, gb = (w[:, None]*ul[:, fa, :]), (w[:, None]*ul[:, fb, :])
                    rr = np.real(np.sum(ga*np.conj(gb), axis=1)) / \
                        np.sqrt(np.sum(np.abs(ga)**2, axis=1)*np.sum(np.abs(gb)**2, axis=1))
                    res["rho_pairs_last"][f"{fa+1}{fb+1}"] = [float(rr.min()), float(rr.max())]
        res["cross_err"].append(worst)
        if it == len(recs) - 1:
            pm = [np.array([np.sum(np.abs(c_mesh[f][sidx == s])**2)
                            for s in range(len(n2s))]) for f in range(nf)]
            pc = [np.array([np.sum(np.abs(c_cont[f][sidx == s])**2)
                            for s in range(len(n2s))]) for f in range(nf)]
            ratio_last = [pm[f]/pc[f] - 1.0 for f in range(nf)]
            late = times[it] >= np.log(kcont) + 2.0
            res["power_ratio_low"] = [float(np.abs(ratio_last[f][(kcont <= 3.0) & late]).max())
                                      for f in range(nf)]
            res["power_ratio_all"] = [float(np.abs(ratio_last[f][late]).max())
                                      for f in range(nf)]
            res["count"] = cnt.tolist()
            big = cnt >= 12
            res["frac_within_3sigma"] = float(np.mean(np.abs(rm[big]) < 3.0/np.sqrt(cnt[big])))
            res["r_mesh_last"] = rm.tolist()
            res["rho_last"] = rho.tolist()
            res["massless_power_over_H2pi"] = float(
                np.abs(ul[0, 0, 0])**2*kcont[0]**3/(2.0*np.pi**2)/(AMP/(2.0*np.pi))**2) \
                if case == "ds" else None
            if f"noise{nf}" in dump["fields"]:
                res["max_abs_J_fields"] = float(max(np.abs(dump["fields"][f"noise{c}"]).max()
                                                    for c in range(nf, nf + 6)))
    fig, ax = plt.subplots(2, 2, figsize=(8.4, 6.4), constrained_layout=True)
    ax[0, 0].semilogy(times, np.maximum(res["lock_err"], 1e-16), "k-o", ms=3,
                      label="lockstep vs exact")
    for f in range(nf):
        ax[0, 0].semilogy(times, res["e_lat"][f], "-s", ms=3,
                          label=rf"mesh vs lattice response, $\phi_{f+1}$")
        ax[0, 0].semilogy(times, res["e_cont"][f], "--^", ms=3,
                          label=rf"mesh vs continuum $W u a$, $\phi_{f+1}$")
    ax[0, 0].set_xlabel(r"$t$ [$1/H$]")
    ax[0, 0].set_ylabel("relative difference")
    ax[0, 0].legend(fontsize=6)
    for f in range(nf):
        ax[0, 1].plot(kcont, ratio_last[f], "o", ms=3, label=rf"$\phi_{f+1}$")
    ax[0, 1].axhline(0.0, color="k", lw=0.5)
    ax[0, 1].set_xlabel(r"$|n|$")
    ax[0, 1].set_ylabel(r"shell power, mesh / $|W u a|^2 - 1$ (last dump)")
    ax[0, 1].legend()
    cnt = np.array(res["count"])
    ax[1, 0].plot(kcont, res["r_mesh_last"], "o", ms=3, label="mesh")
    ax[1, 0].plot(kcont, res["r_lin"][-1], "x", ms=4, label="linear field of the realisation")
    ax[1, 0].plot(kcont, res["rho_last"], "k-", lw=0.8, label="expectation (mode matrix)")
    ax[1, 0].fill_between(kcont, -3.0/np.sqrt(cnt), 3.0/np.sqrt(cnt), color="0.85",
                          label=r"$\pm 3/\sqrt{\rm count}$")
    ax[1, 0].set_xlabel(r"$|n|$")
    ax[1, 0].set_ylabel(r"correlation of $\phi_1$ and $\phi_2$ per shell (last dump)")
    ax[1, 0].legend(fontsize=6)
    rho = np.array(res["rho"])
    rmesh = np.array(res["r_mesh"])
    for s in (0, 3, 10):
        ax[1, 1].plot(times, rho[:, s], "-", label=rf"expectation, $|n|^2 = {n2s[s]}$")
        ax[1, 1].plot(times, rmesh[:, s], "o", ms=3, color=ax[1, 1].lines[-1].get_color())
    ax[1, 1].set_xlabel(r"$t$ [$1/H$]")
    ax[1, 1].set_ylabel("correlation (points: mesh)")
    ax[1, 1].legend(fontsize=6)
    save(fig, out, "fig_" + tag)
    return res


def t2(runs, out):
    pot = sm.Potential([("quadratic", dict(mass=0.0, v_offset=CASES["v_offset"])),
                        ("quadratic", dict(mass=0.5))])

    def exact(k, a):
        u = np.zeros((len(k), 2, 2), complex)
        for f, m in enumerate((0.0, 0.5)):
            u[:, f, f] = AMP*sm.desitter_mode(k, a, 1.0, m*m)[0]
        return u
    return desitter_case(runs, out, "ds", pot, exact, "t2_desitter")


def t3(runs, out):
    c = CASES["dsm"]
    pot = sm.Potential([("quadratic", dict(mass=c["mass"], v_offset=CASES["v_offset"])),
                        ("quadratic", dict(mass=c["mass_2"]))], vint="bilinear",
                       g={(1, 2): c["g12"]})
    mm = np.array([[c["mass"]**2, c["g12"]], [c["g12"], c["mass_2"]**2]])
    w, o = np.linalg.eigh(mm)

    def exact(k, a):
        u = np.zeros((len(k), 2, 2), complex)
        for e in range(2):
            v = sm.desitter_mode(k, a, 1.0, w[e])[0]
            u += AMP*v[:, None, None]*np.outer(o[:, e], o[:, e])[None]
        return u
    res = desitter_case(runs, out, "dsm", pot, exact, "t3_coupling")
    # my SciPy integration of the coupled system against the exact form
    n2s, u0, du0 = sm.read_mode_file(os.path.join(PROB, "mf_desitter_mix_modes.txt"))
    te = np.array([1.0, 2.0, 3.0, 4.5])
    worst = 0.0
    for s in (0, len(n2s)//2, len(n2s) - 1):
        k = np.sqrt(float(n2s[s]))
        us, _, bg = sm.modes(pot, [0.0, 0.0], [0.0, 0.0], k*k, u0[s], du0[s], te)
        for it in range(len(te)):
            ue = exact(np.array([k]), np.exp(bg[it, 4]))[0]
            worst = max(worst, float(np.abs(us[it] - ue).max()/np.abs(ue).max()))
    res["scipy_vs_exact"] = worst
    return res


# ----------------------------------------------------------- T4 spectator, reduction
def t4(runs, out):
    base = os.path.join(runs, "b")
    fa = dumps(os.path.join(base, "A"), "sr")
    fb, fc, fd = (dumps(os.path.join(base, x), "mfsp") for x in "BCD")
    nd = min(len(fa), len(fb), len(fc), len(fd))
    n, n2 = sf.mode_set(64)
    n2s, _, _ = sm.read_mode_file(os.path.join(PROB, "mf_spectator_modes.txt"))
    sidx = shell_index(n2, n2s)
    kk = np.sqrt(n2s.astype(float))
    alpha = sm.amplitudes(20261115, n, 2)
    res = dict(times=[], red_phi=[], red_pi=[], so={v: [] for v in ("phi", "Pi", "K", "chi")},
               so_abs={v: [] for v in ("phi", "Pi", "K", "chi")},
               so_big={v: [] for v in ("phi", "Pi", "K", "chi")},
               e_num=[], spec_cont=[], spec_lat=[], bits_modes=True, bits_I1=True,
               bits_J=True, time_equal=True)
    # runs with the spectator scales 100 and 200 (journal entry 5), if they exist
    gdir = os.path.join(runs2 or runs, "g")
    f100, f200 = (dumps(os.path.join(gdir, x), "mfsp") for x in ("sp100", "sp200"))
    have_big = len(f100) >= nd and len(f200) >= nd
    # lattice response of the spectator (field 2, no background momentum)
    pot = sm.Potential([("quadratic", dict(mass=CASES["spec"]["mass"])),
                        ("quadratic", dict(mass=0.0))])
    _, u0, du0 = sm.read_mode_file(os.path.join(PROB, "mf_spectator_modes.txt"))
    k2lat = second_symbol(2.0*np.pi*n/32.0).sum(axis=1)/(LEN/32.0)**2
    uniq, inv = np.unique(np.round(k2lat, 10), return_inverse=True)
    tdump = [sm.read_modes(f.replace(".dump", ".modes"))[0]["lockstep"] for f in fc[:nd]]
    resp = np.zeros((len(uniq), nd), complex)
    ph0 = [CASES["spec"]["phi0"], 0.0]
    pi0 = [CASES["spec"]["pi0"], 0.0]
    for j in range(len(uniq)):
        sj = sidx[int(np.where(inv == j)[0][0])]
        pj, _, _ = sm.lattice_response(pot, ph0, pi0, kk[sj], uniq[j], u0[sj], du0[sj],
                                       tdump[1:])
        h0, e10, e20 = sm.slow_roll(pot, np.array(ph0), np.array(pi0))
        resp[j, 0] = sm.window(kk[sj], 1.0, h0, e10, e20)[0]*u0[sj, 1, 1]
        resp[j, 1:] = pj[:, 1, 1]
    for it in range(nd):
        da, db, dc, dd_ = (sf.read_dump(f[it]) for f in (fa, fb, fc, fd))
        res["times"].append(db["time"])
        res["time_equal"] &= (da["time"] == db["time"] == dc["time"] == dd_["time"])
        A, B, C, D = (x["fields"] for x in (da, db, dc, dd_))
        res["red_phi"].append(float(np.std(B["phi"] - A["phi"])/np.std(A["phi"])))
        res["red_pi"].append(float(np.std(B["Pi"] - A["Pi"])/np.std(A["Pi"])))
        for v in res["so"]:
            dcb = np.sqrt(np.mean((C[v] - B[v])**2))
            ddb = np.sqrt(np.mean((D[v] - B[v])**2))
            res["so"][v].append(float(ddb/dcb) if dcb > 0 else float("nan"))
            res["so_abs"][v].append(float(dcb))
        if have_big:
            G1, G2 = (sf.read_dump(f[it])["fields"] for f in (f100, f200))
            for v in res["so_big"]:
                d1 = np.sqrt(np.mean((G1[v] - B[v])**2))
                d2 = np.sqrt(np.mean((G2[v] - B[v])**2))
                res["so_big"][v].append(float(d2/d1) if d1 > 0 else float("nan"))
        num = np.sqrt(np.mean((C["phi"] - B["phi"])**2))/np.sqrt(np.mean(B["phi"]**2))
        res["e_num"].append(float(num/(10.0*np.var(C["phi2"]))) if it > 0 else 0.0)
        res["bits_I1"] &= bool(np.array_equal(B["noise0"], C["noise0"])
                               and np.array_equal(B["noise0"], D["noise0"]))
        res["bits_J"] &= bool(np.array_equal(B["noise2"], C["noise2"])
                              and np.array_equal(B["noise2"], D["noise2"]))
        mb, mc, md = (sm.read_modes(f[it].replace(".dump", ".modes")) for f in (fb, fc, fd))
        res["bits_modes"] &= bool(np.array_equal(mb[2][:, 0, 0], mc[2][:, 0, 0])
                                  and np.array_equal(mb[2][:, 0, 0], md[2][:, 0, 0])
                                  and np.array_equal(mb[3][:, 0, 0], mc[3][:, 0, 0]))
        head, _, ul, _, _ = mc
        w = sm.window(kk, head["a"], head["H"], head["eps1"], head["eps2"])[0]
        c_mesh = coef(C["phi2"], n)
        c_cont = NORM*(w*ul[:, 1, 1])[sidx]*alpha[1]
        res["spec_cont"].append(rel(c_mesh, c_cont))
        c_lat = NORM*resp[inv, it]*alpha[1]
        res["spec_lat"].append(rel(c_mesh, c_lat))
        if it == nd - 1:
            pm = np.array([np.sum(np.abs(c_mesh[sidx == s])**2) for s in range(len(n2s))])
            pc = np.array([np.sum(np.abs(c_cont[sidx == s])**2) for s in range(len(n2s))])
            pl = np.array([np.sum(np.abs(c_lat[sidx == s])**2) for s in range(len(n2s))])
            ratio = pm/pc - 1.0
            ratio_lat = pm/pl - 1.0
            res["power_ratio_lattice_all"] = float(np.abs(ratio_lat).max())
            late = dc["time"] >= np.log(kk) + 2.0
            res["power_ratio_low"] = float(np.abs(ratio[(kk <= 4.0) & late]).max())
            res["power_ratio_all"] = float(np.abs(ratio[late]).max())
            r, cnt = shell_corr(coef(C["phi"], n), c_mesh, sidx, len(n2s))
            big = cnt >= 12
            res["frac_within_3sigma"] = float(np.mean(np.abs(r[big]) < 3.0/np.sqrt(cnt[big])))
            res["rms_dchi"] = float(np.std(C["phi2"]))
            # E's M7: one-point variance of the mesh spectator against the sum over the
            # shells of its own linear field (Parseval: sum over both partners of a mode)
            res["m7_var_ratio"] = float(np.var(C["phi2"])/(2.0*np.sum(np.abs(c_cont)**2)))
            res["m7_modes"] = int(len(c_cont))
    t = np.array(res["times"])
    fig, ax = plt.subplots(2, 2, figsize=(8.4, 6.4), constrained_layout=True)
    ax[0, 0].semilogy(t[1:], res["red_phi"][1:], "o-", ms=3, label=r"$\phi$")
    ax[0, 0].semilogy(t[1:], res["red_pi"][1:], "s-", ms=3, label=r"$\Pi$")
    ax[0, 0].semilogy(t[:1], [max(res["red_phi"][0], 1e-17)], "o", ms=3, color="k")
    ax[0, 0].set_xlabel(r"$t$ [$1/H_*$]")
    ax[0, 0].set_ylabel("two fields (spectator off) vs single field,\nrms difference / rms "
                        "perturbation")
    ax[0, 0].legend()
    for v, mk in zip(res["so"], "os^v"):
        ln, = ax[0, 1].plot(t[1:], res["so"][v][1:], mk + ":", ms=3, mfc="none",
                            label=v + ", scales 2 / 1")
        if have_big:
            ax[0, 1].plot(t[1:], res["so_big"][v][1:], mk + "-", ms=3,
                          color=ln.get_color(), label=v + ", scales 200 / 100")
    ax[0, 1].axhline(4.0, color="k", lw=0.5)
    ax[0, 1].set_xlabel(r"$t$ [$1/H_*$]")
    ax[0, 1].set_ylabel("ratio of the rms differences from the run\nwithout spectator "
                        "perturbation")
    ax[0, 1].legend(fontsize=5, ncol=2)
    ax[1, 0].plot(kk, ratio, "o", ms=3, label=r"continuum $W u a$")
    ax[1, 0].plot(kk, ratio_lat, "x", ms=4, label="lattice response")
    ax[1, 0].legend(fontsize=6)
    ax[1, 0].axhline(0.0, color="k", lw=0.5)
    ax[1, 0].set_xlabel(r"$|n|$")
    ax[1, 0].set_ylabel(r"spectator shell power, mesh / $|W u a|^2 - 1$ (last dump)")
    ax[1, 1].plot(kk, r, "o", ms=3)
    ax[1, 1].fill_between(kk, -3.0/np.sqrt(cnt), 3.0/np.sqrt(cnt), color="0.85")
    ax[1, 1].set_xlabel(r"$|n|$")
    ax[1, 1].set_ylabel(r"correlation of $\delta\phi_1$ and $\phi_2$ per shell (last dump)")
    save(fig, out, "fig_t4_spectator")
    return res


# --------------------------------------------------------- T5 two rolling fields: Q
def dq_potential():
    c = CASES["dq"]
    return sm.Potential([("quadratic", dict(mass=c["mass"])),
                         ("quadratic", dict(mass=c["mass_2"]))])


def t5(runs, out):
    d = os.path.join(runs, "c", "p")
    files = dumps(d, "mfdq")
    n, n2 = sf.mode_set(36)
    n2s, u0, du0 = sm.read_mode_file(os.path.join(PROB, "mf_double_quadratic_modes.txt"))
    sidx = shell_index(n2, n2s)
    kk = np.sqrt(n2s.astype(float))
    alpha = sm.amplitudes(20261115, n, 2)
    kap = first_symbol(2.0*np.pi*n/32.0)
    khat = kap/np.linalg.norm(kap, axis=1)[:, None]
    pot = dq_potential()
    c = CASES["dq"]
    recs = [sm.read_modes(f.replace(".dump", ".modes")) for f in files]
    times = np.array([r[0]["lockstep"] for r in recs])
    # my SciPy integration of the mode matrices, with the full mass matrix and with the
    # off-diagonal elements removed
    te = times[1:]
    full = np.zeros((len(n2s), len(te), 2, 2), complex)
    diag = np.zeros_like(full)
    keep = sm.mass_matrix
    for s in range(len(n2s)):
        full[s] = sm.modes(pot, c["phi0"], c["pi0"], kk[s]**2, u0[s], du0[s], te)[0]
    sm.mass_matrix = lambda p, a, b: np.diag(np.diag(keep(p, a, b)))
    for s in range(len(n2s)):
        diag[s] = sm.modes(pot, c["phi0"], c["pi0"], kk[s]**2, u0[s], du0[s], te)[0]
    sm.mass_matrix = keep
    res = dict(times=times.tolist(), e_q=[[], []], e_phi=[[], []], lock_vs_scipy=[],
               lock_vs_diag=[], r_mesh=[], r_lin=[])
    pairs = (("gxx", 0, 0), ("gxy", 0, 1), ("gxz", 0, 2), ("gyy", 1, 1), ("gyz", 1, 2),
             ("gzz", 2, 2))
    for it, f in enumerate(files):
        head, _, ul, _, _ = recs[it]
        fl = sf.read_dump(f)["fields"]
        chib = fl["chi"].mean()
        psi = coef(fl["chi"], n)/(2.0*chib)
        for name, a, b in pairs:
            g = coef(fl[name], n)
            psi += 0.25*(1.0 if a == b else 2.0)*khat[:, a]*khat[:, b]*g
        w = sm.window(kk, head["a"], head["H"], head["eps1"], head["eps2"])[0]
        cq, cl = [], []
        for fi, name in enumerate(("phi", "phi2")):
            dphi = coef(fl[name], n)
            q = dphi + head["Pi_b"][fi]/head["H"]*psi
            lin = NORM*np.einsum("qa,aq->q", (w[:, None, None]*ul)[sidx, fi, :], alpha)
            res["e_q"][fi].append(rel(q, lin))
            res["e_phi"][fi].append(rel(dphi, lin))
            cq.append(q)
            cl.append(lin)
        res["r_mesh"].append(shell_corr(cq[0], cq[1], sidx, len(n2s))[0].tolist())
        res["r_lin"].append(shell_corr(cl[0], cl[1], sidx, len(n2s))[0].tolist())
        if it > 0:
            nrm = np.sqrt(np.sum(np.abs(full[:, it-1])**2, axis=(1, 2)))
            res["lock_vs_scipy"].append(float(np.max(np.sqrt(np.sum(
                np.abs(ul - full[:, it-1])**2, axis=(1, 2)))/nrm)))
            res["lock_vs_diag"].append(float(np.max(np.sqrt(np.sum(
                np.abs(ul - diag[:, it-1])**2, axis=(1, 2)))/nrm)))
    late = times >= 1.0
    res["e_q_max_late"] = [float(np.max(np.array(res["e_q"][f])[late])) for f in range(2)]
    res["offdiag_over_diag_last"] = float(np.max(np.abs(recs[-1][2][:, 0, 1])
                                                 / np.abs(recs[-1][2][:, 0, 0])))
    fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.5), constrained_layout=True)
    for f in range(2):
        ax[0].semilogy(times, res["e_q"][f], "o-", ms=3,
                       label=rf"$Q_{f+1}$ (with $\psi$)")
        ax[0].semilogy(times, res["e_phi"][f], "x--", ms=3,
                       label=rf"$\delta\phi_{f+1}$ alone")
    ax[0].set_xlabel(r"$t$ [$1/H_0$]")
    ax[0].set_ylabel(r"mesh vs $L^{-3/2} W \sum_\alpha u_I^\alpha a^\alpha$, rms over modes")
    ax[0].legend(fontsize=6)
    ax[1].semilogy(times[1:], res["lock_vs_scipy"], "o-", ms=3, label="lockstep vs SciPy")
    ax[1].semilogy(times[1:], res["lock_vs_diag"], "s--", ms=3,
                   label=r"lockstep vs SciPy with $M_{12} = 0$")
    ax[1].set_xlabel(r"$t$ [$1/H_0$]")
    ax[1].set_ylabel("max over shells, relative")
    ax[1].legend(fontsize=6)
    ax[2].plot(kk, res["r_mesh"][-1], "o", ms=3, label="mesh $Q_1$, $Q_2$")
    ax[2].plot(kk, res["r_lin"][-1], "x", ms=4, label="linear field of the realisation")
    ax[2].set_xlabel(r"$|n|$")
    ax[2].set_ylabel("correlation per shell (last dump)")
    ax[2].legend(fontsize=6)
    save(fig, out, "fig_t5_two_fields")
    return res


# ------------------------------------------------------------------ T6 constraints
def grad_rms(f):
    nn = f.shape[0]
    k = 2.0*np.pi*np.fft.fftfreq(nn, d=LEN/nn)
    fh = np.fft.fftn(f)
    g2 = 0.0
    for ax_, kv in enumerate(np.meshgrid(k, k, k, indexing="ij")):
        g2 = g2 + np.abs(np.fft.ifftn(1j*kv*fh))**2
    return float(np.sqrt(np.mean(g2)))


def odd_even(dp, dm):
    """odd parts of H and M of a pair of runs with opposite mode scales, relative to the
    sizes of their first-order terms, and the rms of H and |M| of the first run"""
    P, M = sf.read_dump(dp)["fields"], sf.read_dump(dm)["fields"]
    dk = 0.5*(P["K"] - M["K"])
    hb = -P["K"].mean()/3.0
    s_h = 4.0*hb*np.sqrt(np.mean(dk**2))
    s_m = (2.0/3.0)*grad_rms(dk)
    odd_h = np.sqrt(np.mean((0.5*(P["H"] - M["H"]))**2))
    odd_m = np.sqrt(np.mean(sum((0.5*(P[c] - M[c]))**2 for c in ("Mx", "My", "Mz"))))
    return float(odd_h/s_h), float(odd_m/s_m)


def rms_hm(f):
    F = sf.read_dump(f)["fields"]
    return (float(np.sqrt(np.mean(F["H"]**2))),
            float(np.sqrt(np.mean(F["Mx"]**2 + F["My"]**2 + F["Mz"]**2))))


def even_rms(fa, fb):
    """rms of the even parts (X(s) + X(-s))/2 of H - <H> and of M_i, and the rms of
    the even part of H - <H> over the first-order size 4 H rms(dK)"""
    A, B = sf.read_dump(fa)["fields"], sf.read_dump(fb)["fields"]
    eh = 0.5*(A["H"] + B["H"])
    eh = eh - eh.mean()
    em = sum((0.5*(A[c] + B[c]))**2 for c in ("Mx", "My", "Mz"))
    dk = 0.5*(A["K"] - B["K"])
    s_h = 4.0*(-A["K"].mean()/3.0)*np.sqrt(np.mean(dk**2))
    return (float(np.sqrt(np.mean(eh**2))), float(np.sqrt(np.mean(em))),
            float(np.sqrt(np.mean(eh**2))/s_h))


def t6(runs, out):
    base = os.path.join(runs, "c")
    fp, fm, fh = (dumps(os.path.join(base, x), "mfdq") for x in ("p", "m", "h"))
    res = dict(times=[], odd_h=[], odd_m=[], even_h=[], even_m=[])
    for a, b, c in zip(fp, fm, fh):
        res["times"].append(sf.read_dump(a)["time"])
        oh, om = odd_even(a, b)
        res["odd_h"].append(oh)
        res["odd_m"].append(om)
        (h1, m1), (h2, m2) = rms_hm(a), rms_hm(c)
        res["even_h"].append(h2/h1)
        res["even_m"].append(m2/m1)
    fnp, fnm = (dumps(os.path.join(base, x), "mfdq") for x in ("nok_p", "nok_m"))
    res["nok_times"] = [sf.read_dump(a)["time"] for a in fnp]
    nok = [odd_even(a, b) for a, b in zip(fnp, fnm)]
    res["nok_odd_h"] = [x[0] for x in nok]
    res["nok_odd_m"] = [x[1] for x in nok]
    cp, cm = (dumps(os.path.join(base, x), "mfdq") for x in ("cont_p", "cont_m"))
    res["cont_odd_h"], res["cont_odd_m"] = odd_even(cp[0], cm[0])
    # journal entry 5: even parts with the fourth run, and the single-field control
    gdir = os.path.join(runs2 or runs, "g")
    fhm = dumps(os.path.join(gdir, "hm"), "mfdq")
    res["even4_h"], res["even4_m"], res["even_h_over_first"] = [], [], []
    for a, b, c, d in zip(fp, fm, fh, fhm):
        e1, eh_ = even_rms(a, b), even_rms(c, d)
        res["even4_h"].append(eh_[0]/e1[0] if e1[0] > 0 else float("nan"))
        res["even4_m"].append(eh_[1]/e1[1] if e1[1] > 0 else float("nan"))
        res["even_h_over_first"].append(e1[2])
    sp_, sm_ = (dumps(os.path.join(gdir, x), "sr") for x in ("sr_p", "sr_m"))
    res["single_times"] = [sf.read_dump(a)["time"] for a in sp_]
    one = [odd_even(a, b) for a, b in zip(sp_, sm_)]
    res["single_odd_h"] = [x[0] for x in one]
    res["single_odd_m"] = [x[1] for x in one]
    t = np.array(res["times"])
    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.5), constrained_layout=True)
    ax[0].semilogy(t, np.maximum(res["odd_h"], 1e-17), "o-", ms=3, label=r"$H$, sources as derived")
    ax[0].semilogy(t, np.maximum(res["odd_m"], 1e-17), "s-", ms=3, label=r"$M_i$, sources as derived")
    ax[0].semilogy(res["nok_times"], np.maximum(res["nok_odd_h"], 1e-17), "o--", ms=3,
                   label=r"$H$, without the kick of $\hat K$")
    ax[0].semilogy(res["nok_times"], np.maximum(res["nok_odd_m"], 1e-17), "s--", ms=3,
                   label=r"$M_i$, without the kick of $\hat K$")
    ax[0].semilogy([0.0], [res["cont_odd_h"]], "k*", ms=8,
                   label=r"$H$ at $t = 0$, continuum $k^2$ in the slice")
    if res["single_times"]:
        ax[0].semilogy(res["single_times"], np.maximum(res["single_odd_h"], 1e-17), "o:",
                       ms=3, mfc="none", color="k", label=r"$H$, single field (release path)")
        ax[0].semilogy(res["single_times"], np.maximum(res["single_odd_m"], 1e-17), "s:",
                       ms=3, mfc="none", color="0.5",
                       label=r"$M_i$, single field (release path)")
    ax[0].set_xlabel(r"$t$ [$1/H_0$]")
    ax[0].set_ylabel("odd part / size of the first-order terms")
    ax[0].legend(fontsize=6)
    ax[1].plot(t, res["even_h"], "o:", ms=3, mfc="none", label=r"rms $H$ of one run")
    ax[1].plot(t, res["even_m"], "s:", ms=3, mfc="none", label=r"rms $|M|$ of one run")
    if res["even4_h"]:
        tt = t[:len(res["even4_h"])]
        ax[1].plot(tt, res["even4_h"], "o-", ms=3, label=r"even part of $H - \langle H\rangle$")
        ax[1].plot(tt, res["even4_m"], "s-", ms=3, label=r"even part of $M_i$")
    ax[1].axhline(0.25, color="k", lw=0.5)
    ax[1].set_xlabel(r"$t$ [$1/H_0$]")
    ax[1].set_ylabel("mode scale 1/2 over mode scale 1")
    ax[1].legend()
    save(fig, out, "fig_t6_constraints")
    return res


# ------------------------------------------------------------------ T7 step series
def t7(runs, out):
    base = os.path.join(runs, "d")
    F = [sf.read_dump(dumps(os.path.join(base, x), "mfdq")[-1]) for x in
         ("cfl1", "cfl2", "cfl4")]
    res = dict(times=[x["time"] for x in F], order={}, d12={}, d24={})
    for v in ("phi", "Pi", "phi2", "Pi2", "K", "chi"):
        a, b, c = (x["fields"][v] for x in F)
        d1 = np.sqrt(np.mean(((a - a.mean()) - (b - b.mean()))**2))
        d2 = np.sqrt(np.mean(((b - b.mean()) - (c - c.mean()))**2))
        res["d12"][v], res["d24"][v] = float(d1), float(d2)
        res["order"][v] = float(np.log2(d1/d2))
        m1, m2 = abs(a.mean() - b.mean()), abs(b.mean() - c.mean())
        res["order"][v + "_mean"] = float(np.log2(m1/m2)) if m2 > 0 else float("nan")
    fig, ax = plt.subplots(figsize=(4.6, 3.4), constrained_layout=True)
    names = ["phi", "Pi", "phi2", "Pi2", "K", "chi"]
    ax.plot(range(6), [res["order"][v] for v in names], "o", label="perturbation")
    ax.plot(range(6), [res["order"][v + "_mean"] for v in names], "s", mfc="none",
            label="box mean")
    ax.axhline(4.0, color="k", lw=0.5)
    ax.set_xticks(range(6))
    ax.set_xticklabels([r"$\phi_1$", r"$\Pi_1$", r"$\phi_2$", r"$\Pi_2$", r"$K$", r"$\chi$"])
    ax.set_ylabel("order in the step (cfl 0.25, 0.125, 0.0625)")
    ax.set_ylim(0.0, 6.0)
    ax.legend()
    save(fig, out, "fig_t7_step")
    return res


# -------------------------------------------------------- T8 restart, T9 tensor sector
def same(a, b):
    return open(a, "rb").read() == open(b, "rb").read()


def t8(runs, out):
    full, cont = os.path.join(runs, "e", "full"), os.path.join(runs, "e", "cont")
    res = dict(files=[], identical=0, different=[], hst={})
    for f in sorted(os.listdir(cont)):
        if f.endswith((".dump", ".modes", ".tmodes")):
            res["files"].append(f)
            if os.path.exists(os.path.join(full, f)) and same(os.path.join(full, f),
                                                              os.path.join(cont, f)):
                res["identical"] += 1
            else:
                res["different"].append(f)
        elif f.endswith(".hst"):
            a = [x for x in open(os.path.join(full, f)) if not x.startswith("#")]
            b = [x for x in open(os.path.join(cont, f)) if not x.startswith("#")]
            res["hst"][f] = dict(records=len(b), identical=bool(len(b) > 0 and a[-len(b):] == b))
    fig, ax = plt.subplots(figsize=(4.6, 3.0), constrained_layout=True)
    h1 = np.loadtxt(os.path.join(full, "mfdq.sf.hst"))
    h2 = np.loadtxt(os.path.join(cont, "mfdq.sf.hst"))
    ax.plot(h1[:, 0], h1[:, 23], "-", label="uninterrupted")
    ax.plot(h2[:, 0], h2[:, 23], "o", ms=3, mfc="none", label="continued from $t = 0.5$")
    ax.set_xlabel(r"$t$ [$1/H_0$]")
    ax.set_ylabel(r"rms$(\phi_2 - \langle\phi_2\rangle)$")
    ax.legend()
    save(fig, out, "fig_t8_restart")
    return res


def t9(runs, out):
    e = os.path.join(runs, "e")
    h = np.loadtxt(os.path.join(e, "tonly", "mfdq.sf.tens.hst"))
    res = dict(times=h[:, 0].tolist())
    res["g_ratio_max"] = float(np.max(np.abs(h[1:, 2]/h[1:, 4] - 1.0)))
    res["a_ratio_max"] = float(np.max(np.abs(h[1:, 3]/h[1:, 5] - 1.0)))
    res["g_ratio_t0"] = float(h[0, 2]/h[0, 4] - 1.0)
    ft, fb = dumps(os.path.join(e, "tonly"), "mfdq"), dumps(os.path.join(e, "tboth"), "mfdq")
    fp = dumps(os.path.join(runs, "c", "p"), "mfdq")
    res["tmodes_identical"] = all(same(a.replace(".dump", ".tmodes"),
                                       b.replace(".dump", ".tmodes"))
                                  for a, b in zip(ft, fb))
    res["modes_identical"] = all(same(a.replace(".dump", ".modes"),
                                      b.replace(".dump", ".modes"))
                                 for a, b in zip(fb, fp))
    res["n_dumps"] = [len(ft), len(fb), len(fp)]
    dphi = [[], []]
    tt = []
    for a, b in zip(fb, fp):
        A, B = sf.read_dump(a), sf.read_dump(b)
        tt.append(A["time"])
        for f, name in enumerate(("phi", "phi2")):
            dphi[f].append(float(np.sqrt(np.mean((A["fields"][name] - B["fields"][name])**2))
                                 / np.std(B["fields"][name])))
    res["phi_diff"] = dphi
    res["phi_diff_max"] = [float(max(x)) for x in dphi]
    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.4), constrained_layout=True)
    ax[0].semilogy(h[1:, 0], np.abs(h[1:, 2]/h[1:, 4] - 1.0), "-",
                   label=r"$\langle\tilde\gamma^{TF}_{ij}\tilde\gamma^{TF}_{ij}\rangle$")
    ax[0].semilogy(h[1:, 0], np.abs(h[1:, 3]/h[1:, 5] - 1.0), "--",
                   label=r"$\langle\tilde A_{ij}\tilde A_{ij}\rangle$")
    ax[0].set_xlabel(r"$t$ [$1/H_0$]")
    ax[0].set_ylabel("|mesh / linear sum of the realisation - 1|\n(tensor only, two-field "
                     "background)")
    ax[0].legend()
    for f in range(2):
        ax[1].semilogy(tt[1:], np.maximum(dphi[f][1:], 1e-17), "o-", ms=3,
                       label=rf"$\phi_{f+1}$")
    ax[1].set_xlabel(r"$t$ [$1/H_0$]")
    ax[1].set_ylabel("tensor on vs off: rms difference / rms perturbation")
    ax[1].legend()
    save(fig, out, "fig_t9_tensor")
    return res


# ------------------------------------------- T10 potentials, T11 level 1, T12 stops
def t10(runs, out):
    from scipy.integrate import solve_ivp
    base = os.path.join(runs, "f")
    specs = dict(quad=(None, 0.0), bil=("bilinear", 4.0), biq=("biquadratic", 3.0),
                 tab=(None, 0.0))
    res = {}
    fig, ax = plt.subplots(figsize=(4.8, 3.4), constrained_layout=True)
    for case, (vint, g) in specs.items():
        pot = sm.Potential([("quadratic", dict(mass=5.0)), ("quadratic", dict(mass=3.0))],
                           vint=vint, g={(1, 2): g})
        d = sf.read_dump(dumps(os.path.join(base, case), "mfkg")[-1])
        sol = solve_ivp(lambda t, y: np.concatenate([y[2:], -pot.dv(y[:2])]),
                        (0.0, d["time"]), [1.0, 0.5, 0.0, 0.0], method="DOP853",
                        rtol=1e-12, atol=1e-14, dense_output=True)
        ref = sol.y[:, -1]
        got = np.array([d["fields"][v].mean() for v in ("phi", "phi2", "Pi", "Pi2")])
        scale = np.array([1.0, 1.0, 5.0, 5.0])
        res[case] = dict(time=d["time"], mesh=got.tolist(), scipy=ref.tolist(),
                         err=float(np.max(np.abs(got - ref)/scale)),
                         spread=float(max(np.ptp(d["fields"][v])
                                          for v in ("phi", "phi2", "Pi", "Pi2"))))
        tt = np.linspace(0.0, d["time"], 400)
        ln, = ax.plot(tt, sol.sol(tt)[1], "-", lw=0.8, label=case)
        ax.plot([d["time"]], [got[1]], "o", ms=4, color=ln.get_color())
    a, b = (sf.read_dump(dumps(os.path.join(base, c), "mfkg")[-1])["fields"]
            for c in ("tab", "quad"))
    res["table_vs_closed"] = float(max(np.abs(a[v] - b[v]).max()
                                       for v in ("phi", "phi2", "Pi", "Pi2")))
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"$\phi_2$ (line: SciPy, point: mesh mean at the end)")
    ax.legend(fontsize=6)
    save(fig, out, "fig_t10_potentials")
    return res


def t11(runs, out):
    base = os.path.join(runs, "f")
    f0, f1 = (dumps(os.path.join(base, c), "mfdq") for c in ("lev0", "lev1"))
    res = dict(times=[], diff={v: [] for v in ("phi", "Pi", "phi2", "Pi2")})
    for a, b in zip(f0, f1):
        A, B = sf.read_dump(a), sf.read_dump(b)
        res["times"].append(A["time"])
        for v in res["diff"]:
            res["diff"][v].append(float(np.sqrt(np.mean((A["fields"][v] - B["fields"][v])**2))
                                        / np.std(A["fields"][v])))
    res["max"] = {v: float(max(x)) for v, x in res["diff"].items()}
    fig, ax = plt.subplots(figsize=(4.6, 3.3), constrained_layout=True)
    for v, x in res["diff"].items():
        ax.semilogy(res["times"][1:], np.maximum(x[1:], 1e-17), "o-", ms=3, label=v)
    ax.set_xlabel(r"$t$ [$1/H_0$]")
    ax.set_ylabel("level 1 vs level 0: rms difference / rms perturbation")
    ax.legend(fontsize=6)
    save(fig, out, "fig_t11_level1")
    return res


def t12(runs, out):
    res = {}
    info = json.load(open(glob.glob(os.path.join(runs, "runs_*s*.json"))[0]))
    status = {os.path.basename(r["dir"]): r["status"] for r in info["results"]
              if os.sep + "s" + os.sep in r["dir"]}
    for case in ("bc", "level2", "power", "plane"):
        log = open(os.path.join(runs, "s", case, "athena.log")).read()
        i = log.find("### FATAL")
        res[case] = dict(status=status.get(case),
                         message=" ".join(log[i:].split())[:220] if i >= 0 else None)
    return res


# ------------------------------------------------------------ T13 through the turn
def t13(runs, out):
    d = os.path.join(runs, "m", "turn")
    files = dumps(d, "mfdq")
    n, n2 = sf.mode_set(36)
    n2s, u0, du0 = sm.read_mode_file(os.path.join(PROB, "mf_double_quadratic_modes.txt"))
    sidx = shell_index(n2, n2s)
    kk = np.sqrt(n2s.astype(float))
    ns = len(n2s)
    alpha = sm.amplitudes(20261115, n, 2)
    kap = first_symbol(2.0*np.pi*n/32.0)
    khat = kap/np.linalg.norm(kap, axis=1)[:, None]
    pot = dq_potential()
    c = CASES["dq"]
    pairs = (("gxx", 0, 0), ("gxy", 0, 1), ("gxz", 0, 2), ("gyy", 1, 1), ("gyz", 1, 2),
             ("gzz", 2, 2))
    res = dict(times=[], e_q=[[], []], pr_mesh=[], pr_lin=[], pr_exp=[], turn=[],
               lock_vs_scipy=[])
    recs = [sm.read_modes(f.replace(".dump", ".modes")) for f in files]
    times = np.array([r[0]["lockstep"] for r in recs])
    full = np.zeros((ns, len(times) - 1, 2, 2), complex)
    for s in range(ns):
        full[s] = sm.modes(pot, c["phi0"], c["pi0"], kk[s]**2, u0[s], du0[s], times[1:])[0]
    for it, f in enumerate(files):
        head, _, ul, _, _ = recs[it]
        fl = sf.read_dump(f)["fields"]
        psi = coef(fl["chi"], n)/(2.0*fl["chi"].mean())
        for name, a, b in pairs:
            psi += 0.25*(1.0 if a == b else 2.0)*khat[:, a]*khat[:, b]*coef(fl[name], n)
        w = sm.window(kk, head["a"], head["H"], head["eps1"], head["eps2"])[0]
        pib, hub = head["Pi_b"], head["H"]
        p2 = float(np.dot(pib, pib))
        phib = head["phi_b"]
        dpi = -3.0*hub*pib - pot.dv(phib)
        perp = dpi - pib*np.dot(pib, dpi)/p2
        res["turn"].append(float(np.linalg.norm(perp)/(hub*np.sqrt(p2))))
        rm = np.zeros(len(n), complex)
        rl = np.zeros(len(n), complex)
        for fi, name in enumerate(("phi", "phi2")):
            q = coef(fl[name], n) + pib[fi]/hub*psi
            lin = NORM*np.einsum("qa,aq->q", (w[:, None, None]*ul)[sidx, fi, :], alpha)
            res["e_q"][fi].append(rel(q, lin))
            rm += hub*pib[fi]*q/p2
            rl += hub*pib[fi]*lin/p2
        res["times"].append(float(times[it]))
        res["pr_mesh"].append([float(np.sum(np.abs(rm[sidx == s])**2)) for s in range(ns)])
        res["pr_lin"].append([float(np.sum(np.abs(rl[sidx == s])**2)) for s in range(ns)])
        rexp = hub*np.einsum("i,sia->sa", pib, w[:, None, None]*ul)/p2
        # expectation of |R_n|^2 of one wave vector (field normalisation L^(-3/2))
        res["pr_exp"].append((NORM**2*np.sum(np.abs(rexp)**2, axis=1)).tolist())
        if it > 0:
            nrm = np.sqrt(np.sum(np.abs(full[:, it-1])**2, axis=(1, 2)))
            res["lock_vs_scipy"].append(float(np.max(np.sqrt(np.sum(
                np.abs(ul - full[:, it-1])**2, axis=(1, 2)))/nrm)))
    pm, pl, pe = (np.array(res[k]) for k in ("pr_mesh", "pr_lin", "pr_exp"))
    t = np.array(res["times"])
    late = t >= 3.4
    i0 = int(np.argmax(late))
    res["pr_ratio_max"] = float(np.max(np.abs(pm[late]/pl[late] - 1.0)))
    gm, gl = pm[-1]/pm[i0], pl[-1]/pl[i0]
    res["growth_from"] = float(t[i0])
    res["growth_mesh"] = gm.tolist()
    res["growth_lin"] = gl.tolist()
    res["growth_expectation"] = (pe[-1]/pe[i0]).tolist()
    res["growth_diff_max"] = float(np.max(np.abs(gm/gl - 1.0)))
    res["e_q_max"] = [float(max(x)) for x in res["e_q"]]
    res["lock_vs_scipy_max"] = float(max(res["lock_vs_scipy"]))
    res["turn_max"] = float(max(res["turn"]))
    fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.5), constrained_layout=True)
    for s, col in ((0, "C0"), (ns//2, "C1"), (ns - 1, "C2")):
        ax[0].semilogy(t[1:], pe[1:, s], "-", color=col, lw=0.8,
                       label=rf"$|n|^2 = {n2s[s]}$, expectation")
        ax[0].semilogy(t[1:], pm[1:, s]/np.sum(sidx == s), "o", ms=2.5, color=col,
                       label="mesh, mean over the shell")
    ax[0].set_xlabel(r"$t$ [$1/H_0$]")
    ax[0].set_ylabel(r"$|{\cal R}|^2$ per mode (code units)")
    ax[0].legend(fontsize=5)
    ax0b = ax[0].twinx()
    ax0b.plot(t, res["turn"], "k:", lw=0.8)
    ax0b.set_ylabel(r"turn rate / $H$ (dotted)")
    ax[1].semilogy(t[1:], np.max(np.abs(pm[1:]/pl[1:] - 1.0), axis=1), "o-", ms=3,
                   label=r"shell power of ${\cal R}$, mesh / linear $-$ 1, worst shell")
    for f in range(2):
        ax[1].semilogy(t[1:], res["e_q"][f][1:], "s--", ms=3,
                       label=rf"$Q_{f+1}$, rms over modes")
    ax[1].semilogy(t[1:], res["lock_vs_scipy"], "k:", label="lockstep vs SciPy")
    ax[1].set_xlabel(r"$t$ [$1/H_0$]")
    ax[1].set_ylabel("relative difference")
    ax[1].legend(fontsize=5)
    ax[2].plot(kk, gl, "x", ms=5, label="linear field of the realisation")
    ax[2].plot(kk, gm, "o", ms=3, mfc="none", label="mesh")
    ax[2].plot(kk, pe[-1]/pe[i0], "k-", lw=0.6, label="expectation")
    ax[2].set_xlabel(r"$|n|$")
    ax[2].set_ylabel(rf"growth of the shell power of ${{\cal R}}$, $t = {t[i0]:.1f}$ to {t[-1]:.1f}")
    ax[2].legend(fontsize=6)
    save(fig, out, "fig_t13_turn")
    return res


# ----------------------------- T9 again with the lattice mode equation, T12 plane again
def t14(runs, out):
    h = np.loadtxt(os.path.join(runs, "h", "tlat", "mfdq.sf.tens.hst"))
    sel = h[:, 0] >= 0.2
    g = np.abs(h[sel, 2]/h[sel, 4] - 1.0)
    a = np.abs(h[sel, 3]/h[sel, 5] - 1.0)
    res = dict(g_ratio_max=float(g.max()), a_ratio_max=float(a.max()),
               a_ratio_max_time=float(h[sel, 0][np.argmax(a)]), a_ratio_last=float(a[-1]),
               records=int(len(h)))
    log = open(os.path.join(runs, "s2", "plane", "athena.log")).read()
    i = log.find("### FATAL")
    res["plane_message"] = " ".join(log[i:].split())[:220] if i >= 0 else None
    fig, ax = plt.subplots(figsize=(4.6, 3.3), constrained_layout=True)
    ax.semilogy(h[sel, 0], g, "-", label=r"$\langle\tilde\gamma^{TF}\tilde\gamma^{TF}\rangle$")
    ax.semilogy(h[sel, 0], a, "--", label=r"$\langle\tilde A\tilde A\rangle$")
    ax.set_xlabel(r"$t$ [$1/H_0$]")
    ax.set_ylabel("|mesh / linear sum - 1|, lattice mode equation")
    ax.legend()
    save(fig, out, "fig_t14_tensor_lattice")
    return res


# -------------------------------------------- T15 three mixed fields, four free fields
def t15(runs, out):
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_cases",
                                                  os.path.join(HERE, "make_cases.py"))
    mc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mc)
    res = {}
    g3 = {k: v for k, v in mc.G3.items()}
    pot3 = sm.Potential([("quadratic", dict(mass=mc.M3[0], v_offset=CASES["v_offset"])),
                         ("quadratic", dict(mass=mc.M3[1])),
                         ("quadratic", dict(mass=mc.M3[2]))], vint="bilinear", g=g3)
    w3, o3 = np.linalg.eigh(mc.mass_matrix3())

    def exact3(k, a):
        u = np.zeros((len(k), 3, 3), complex)
        for e in range(3):
            v = sm.desitter_mode(k, a, 1.0, w3[e])[0]
            u += AMP*v[:, None, None]*np.outer(o3[:, e], o3[:, e])[None]
        return u
    res["ds3"] = desitter_case(runs, out, "ds3", pot3, exact3, "t15_three_fields", nf=3,
                               group="n", base="mfds3", mfile="mf_desitter3_modes.txt")
    pot4 = sm.Potential([("quadratic", dict(mass=mc.M4[0], v_offset=CASES["v_offset"]))]
                        + [("quadratic", dict(mass=m)) for m in mc.M4[1:]])

    def exact4(k, a):
        u = np.zeros((len(k), 4, 4), complex)
        for f, m in enumerate(mc.M4):
            u[:, f, f] = AMP*sm.desitter_mode(k, a, 1.0, m*m)[0]
        return u
    res["ds4"] = desitter_case(runs, out, "ds4", pot4, exact4, "t15_four_fields", nf=4,
                               group="n", base="mfds4", mfile="mf_desitter4_modes.txt")
    return res


# ------------------------------------- T16 three rolling fields coupled through gravity
def t16(runs, out):
    c = CASES["tq"]
    nf = 3
    names = ("phi", "phi2", "phi3")
    pot = sm.Potential([("quadratic", dict(mass=m)) for m in c["masses"]])
    base = os.path.join(runs, "q3")
    files = dumps(os.path.join(base, "p"), "mftq")
    fminus = dumps(os.path.join(base, "m"), "mftq")
    n, n2 = sf.mode_set(36)
    n2s, u0, du0 = sm.read_mode_file(os.path.join(PROB, "mf_triple_quadratic_modes.txt"))
    sidx = shell_index(n2, n2s)
    kk = np.sqrt(n2s.astype(float))
    alpha = sm.amplitudes(20261115, n, nf)
    kap = first_symbol(2.0*np.pi*n/32.0)
    khat = kap/np.linalg.norm(kap, axis=1)[:, None]
    recs = [sm.read_modes(f.replace(".dump", ".modes")) for f in files]
    times = np.array([r[0]["lockstep"] for r in recs])
    te = times[1:]
    full = np.zeros((len(n2s), len(te), nf, nf), complex)
    diag = np.zeros_like(full)
    keep = sm.mass_matrix
    for s in range(len(n2s)):
        full[s] = sm.modes(pot, c["phi0"], c["pi0"], kk[s]**2, u0[s], du0[s], te)[0]
    sm.mass_matrix = lambda p, a, b: np.diag(np.diag(keep(p, a, b)))
    for s in range(len(n2s)):
        diag[s] = sm.modes(pot, c["phi0"], c["pi0"], kk[s]**2, u0[s], du0[s], te)[0]
    sm.mass_matrix = keep
    res = dict(times=times.tolist(), e_q=[[] for _ in range(nf)],
               e_phi=[[] for _ in range(nf)], lock_vs_scipy=[], lock_vs_diag=[],
               odd_h=[], odd_m=[], pr_ratio=[])
    pairs = (("gxx", 0, 0), ("gxy", 0, 1), ("gxz", 0, 2), ("gyy", 1, 1), ("gyz", 1, 2),
             ("gzz", 2, 2))
    for it, f in enumerate(files):
        head, _, ul, _, _ = recs[it]
        fl = sf.read_dump(f)["fields"]
        chib = fl["chi"].mean()
        psi = coef(fl["chi"], n)/(2.0*chib)
        for name, a, b in pairs:
            g = coef(fl[name], n)
            psi += 0.25*(1.0 if a == b else 2.0)*khat[:, a]*khat[:, b]*g
        w = sm.window(kk, head["a"], head["H"], head["eps1"], head["eps2"])[0]
        pib = np.array(head["Pi_b"])
        rm = np.zeros(len(n), complex)
        rl = np.zeros(len(n), complex)
        for fi, name in enumerate(names):
            dphi = coef(fl[name], n)
            q = dphi + pib[fi]/head["H"]*psi
            lin = NORM*np.einsum("qa,aq->q", (w[:, None, None]*ul)[sidx, fi, :], alpha)
            res["e_q"][fi].append(rel(q, lin))
            res["e_phi"][fi].append(rel(dphi, lin))
            rm += pib[fi]*q
            rl += pib[fi]*lin
        pm = np.array([np.sum(np.abs(rm[sidx == s])**2) for s in range(len(n2s))])
        pl = np.array([np.sum(np.abs(rl[sidx == s])**2) for s in range(len(n2s))])
        res["pr_ratio"].append(float(np.max(np.abs(pm/pl - 1.0))))
        if it > 0:
            nrm = np.sqrt(np.sum(np.abs(full[:, it-1])**2, axis=(1, 2)))
            res["lock_vs_scipy"].append(float(np.max(np.sqrt(np.sum(
                np.abs(ul - full[:, it-1])**2, axis=(1, 2)))/nrm)))
            res["lock_vs_diag"].append(float(np.max(np.sqrt(np.sum(
                np.abs(ul - diag[:, it-1])**2, axis=(1, 2)))/nrm)))
    for a, b in zip(files, fminus):
        oh, om = odd_even(a, b)
        res["odd_h"].append(oh)
        res["odd_m"].append(om)
    late = times >= 1.0
    res["e_q_max"] = [float(np.max(res["e_q"][f])) for f in range(nf)]
    res["e_q_first"] = [float(res["e_q"][f][0]) for f in range(nf)]
    res["e_phi_max_late"] = [float(np.max(np.array(res["e_phi"][f])[late]))
                             for f in range(nf)]
    last = recs[-1][2]
    res["offdiag_over_diag_last"] = [
        float(np.max(np.abs(last[:, i, j])/np.abs(last[:, i, i])))
        for i, j in ((0, 1), (0, 2), (1, 2))]
    res["Pi_b_last"] = [float(x) for x in recs[-1][0]["Pi_b"]]
    fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.5), constrained_layout=True)
    for f in range(nf):
        ax[0].semilogy(times, res["e_q"][f], "o-", ms=3,
                       label=rf"$Q_{f+1}$ (with $\psi$)")
        ax[0].semilogy(times, res["e_phi"][f], "x--", ms=3,
                       label=rf"$\delta\phi_{f+1}$ alone")
    ax[0].set_xlabel(r"$t$ [$1/H_0$]")
    ax[0].set_ylabel(r"mesh vs $L^{-3/2} W \sum_\alpha u_I^\alpha a^\alpha$, rms over modes")
    ax[0].legend(fontsize=6)
    ax[1].semilogy(times[1:], res["lock_vs_scipy"], "o-", ms=3, label="lockstep vs SciPy")
    ax[1].semilogy(times[1:], res["lock_vs_diag"], "s--", ms=3,
                   label=r"lockstep vs SciPy with $M_{I \neq J} = 0$")
    ax[1].set_xlabel(r"$t$ [$1/H_0$]")
    ax[1].set_ylabel("max over shells, relative")
    ax[1].legend(fontsize=6)
    t2 = times[:len(res["odd_h"])]
    ax[2].semilogy(t2, np.maximum(res["odd_h"], 1e-17), "o-", ms=3, label=r"$H$")
    ax[2].semilogy(t2, np.maximum(res["odd_m"], 1e-17), "s-", ms=3, label=r"$M_i$")
    ax[2].set_xlabel(r"$t$ [$1/H_0$]")
    ax[2].set_ylabel("odd part / size of the first-order terms")
    ax[2].legend()
    save(fig, out, "fig_t16_three_rolling")
    return res


# -------------------------------------------------- T17 stop on a refined mesh
def t17(runs, out):
    info = json.load(open(os.path.join(runs, "runs_s3.json")))
    res = {}
    for r in info["results"]:
        case = os.path.basename(r["dir"])
        log = open(os.path.join(r["dir"], "athena.log")).read()
        i = log.find("### FATAL")
        res[case] = dict(status=r["status"],
                         message=" ".join(log[i:].split())[:260] if i >= 0 else None,
                         outputs=sorted(f for f in os.listdir(r["dir"])
                                        if f not in ("athena.log",)
                                        and not f.endswith(".athinput")))
    return res


runs2 = None


def main():
    global runs2
    out = sys.argv[1]
    runs = sys.argv[sys.argv.index("--runs") + 1]
    if "--runs2" in sys.argv:      # run directory of the groups f, s, g
        runs2 = sys.argv[sys.argv.index("--runs2") + 1]
    tests = [a for a in sys.argv[2:] if a in ("t1", "t2", "t3", "t4", "t5", "t6", "t7",
                                             "t8", "t9", "t10", "t11", "t12", "t13", "t14", "t15", "t16", "t17")]
    os.makedirs(out, exist_ok=True)
    table = dict(t1=t1, t2=t2, t3=t3, t4=t4, t5=t5, t6=t6, t7=t7, t8=t8, t9=t9, t10=t10,
                 t11=t11, t12=t12, t13=t13, t14=t14, t15=t15, t16=t16, t17=t17)
    res = {}
    for t in tests:
        res[t] = table[t](runs2 if t in ("t10", "t11", "t12") else runs, out)
        short = {k: v for k, v in res[t].items()
                 if not isinstance(v, (list, dict)) or len(json.dumps(v)) < 400}
        print(t, json.dumps(short, indent=1))
    with open(os.path.join(out, "results_" + "_".join(tests) + ".json"), "w") as fp:
        json.dump(res, fp, indent=1)


if __name__ == "__main__":
    main()
