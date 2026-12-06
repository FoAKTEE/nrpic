#!/usr/bin/env python3
"""Check 2 (and the measured parts of 3b, 3c) of future/vacuum_slice_check (JOURNAL entry 1,
C2b-C2e, C3b, C3c): the cycle-0 dumps of run E-20261206-144314-d1e7135 (core_vacuum-slice
athena_cpu, F6 deck, 32 and 64 cells, slice_constraints none/solved, noise_draws
pair/independent) evaluated with my own constraint evaluation (adm_eval.py, order-6 stencils;
the potential by my own cubic Hermite of the table plus v_offset).

Per (N, draws): identity of phi, Pi, gt_ij between off and solved; K_s - K_o (mean, spread);
chi and At_ij changes; my H and M_i of both slices against the code's own dumped H, M_i (a cross
check of my operator choice, not the evaluation); M split in Fourier space into the box mean,
the seven Nyquist corners and the rest; the box mean against D3 (-8 pi <S_a> plus the geometric
term -(1/2)<sqrt(g) pi^bc D_a g_bc>); the measured shift of <K> against the prediction from the
off dump (-(3/(4<K>)) <H_off>) and from the mode file (predict_k0, run E-20261206-144520-d919d9c)."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adm_eval as A  # noqa: E402
import figstyle  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
RUN = f"{SCR}/E-20261206-144314-d1e7135"
PRED = f"{SCR}/E-20261206-144520-d919d9c/predict_k0.json"
EX = "/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice/examples"


def fourier_split(M):
    """Box mean, the seven Nyquist corners and the rest (rms over cells) of a list of 3 fields."""
    n = M[0].shape[0]
    h = n//2
    corners = [(i, j, k) for i in (0, h) for j in (0, h) for k in (0, h) if (i, j, k) != (0, 0, 0)]
    out = dict(mean=[], corner_max=[], rest_rms=[], total_rms=[])
    for m in M:
        c = np.fft.fftn(m)/m.size
        out["mean"].append(float(c[0, 0, 0].real))
        out["corner_max"].append(float(max(abs(c[x]) for x in corners)))
        p = np.abs(c)**2
        tot = p.sum()
        rest = tot - p[0, 0, 0] - sum(p[x] for x in corners)
        out["rest_rms"].append(float(np.sqrt(max(rest, 0.0))))
        out["total_rms"].append(float(np.sqrt(tot)))
    return out


def geometric_mean_term(F, h):
    """-(1/2) <sqrt(g) pi^bc D_a g_bc> and 8 pi <sqrt(g) Pi D_a phi>, <sqrt(g) M_a> needs M."""
    ops = A.Ops(h)
    chi = F["chi"]
    g = [F[n]/chi for n in A.GT]
    Kd = [(F[a] + F[n]*F["K"]/3.0)/chi for a, n in zip(A.AT, A.GT)]
    gu, det = A.inv3(g)
    sq = np.sqrt(det)
    GU = lambda a, b: gu[A.IDX[(a, b)]]       # noqa: E731
    KD = lambda a, b: Kd[A.IDX[(a, b)]]       # noqa: E731
    trK = sum(GU(i, j)*KD(i, j) for i in range(3) for j in range(3))
    piu = {}
    for (b, c) in A.PAIRS:
        kbc = sum(GU(b, i)*GU(c, j)*KD(i, j) for i in range(3) for j in range(3))
        piu[(b, c)] = kbc - GU(b, c)*trK
        piu[(c, b)] = piu[(b, c)]
    geo, mat = [], []
    for a in range(3):
        dg = [ops.d1(g[n], a) for n in range(6)]
        s = 0.0
        for b in range(3):
            for c in range(3):
                s = s + piu[(b, c)]*dg[A.IDX[(b, c)]]
        geo.append(float(np.mean(-0.5*sq*s)))
        mat.append(float(np.mean(8*np.pi*sq*F["Pi"]*ops.d1(F["phi"], a))))
    return geo, mat, sq


def shell_power(fields):
    n = fields[0].shape[0]
    f = np.fft.fftfreq(n, d=1.0/n)
    X, Y, Z = np.meshgrid(f, f, f, indexing="ij")
    nb = np.rint(np.sqrt(X**2 + Y**2 + Z**2)).astype(int)
    P = sum(np.abs(np.fft.fftn(x)/x.size)**2 for x in fields)
    return np.bincount(nb.ravel(), weights=P.ravel())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--figdir", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    deck = A.deck_params(os.path.join(EX, "f6_largeNG_n32.athinput"))
    L = float(deck["mesh/x1max"])
    voff = float(deck["scalar_field/v_offset"])
    tab = A.read_table(os.path.join(EX, "table_largeNG_h.txt"))
    Vfun = lambda phi: A.table_V(phi, tab, voff)   # noqa: E731
    pred = json.load(open(PRED))
    res = {}
    spectra = {}
    for N in (32, 64):
        h = L/N
        for dr in ("pair", "independent"):
            key = f"N{N}_{dr}"
            Do = A.read_dump(os.path.join(RUN, f"N{N}_none_{dr}", "sigw.sf.00000.dump"))["fields"]
            Ds = A.read_dump(os.path.join(RUN, f"N{N}_solved_{dr}", "sigw.sf.00000.dump"))["fields"]
            r = {}
            r["identical"] = {v: bool(np.array_equal(Do[v], Ds[v])) for v in ("phi", "Pi") + A.GT}
            dK = Ds["K"] - Do["K"]
            r["dK_mean"] = float(dK.mean())
            r["dK_spread"] = float(dK.max() - dK.min())
            r["K_off_mean"] = float(Do["K"].mean())
            r["dchi_rms"] = float(np.sqrt(np.mean((Ds["chi"] - Do["chi"])**2)))
            r["dchi_mean"] = float((Ds["chi"] - Do["chi"]).mean())
            r["chi_mean_off"] = float(Do["chi"].mean())
            r["chi_mean_solved"] = float(Ds["chi"].mean())
            r["At_off_max"] = float(max(np.abs(Do[n]).max() for n in A.AT))
            r["At_solved_rms"] = float(np.sqrt(np.mean(sum(Ds[n]**2 for n in A.AT))))
            for tag, F in (("off", Do), ("solved", Ds)):
                H, M, P = A.dump_constraints(F, h, Vfun, parts=True)
                Hs, Ms = A.dump_constraints(F, h, Vfun, op="spectral")
                q = {}
                q["H_rms"] = float(np.sqrt(np.mean(H**2)))
                q["H_mean"] = float(H.mean())
                q["H_max"] = float(np.abs(H).max())
                q["H_scale_mean_abs_terms"] = float(np.mean(np.abs(P["R"]) + np.abs(P["K2"]) + np.abs(P["E16"])))
                q["H_spectral_rms"] = float(np.sqrt(np.mean(Hs**2)))
                q["H_vs_code_max"] = float(np.abs(H - F["H"]).max())
                q["M_vs_code_max"] = float(max(np.abs(M[i] - F["M" + "xyz"[i]]).max() for i in range(3)))
                q["M_code_rms"] = float(np.sqrt(np.mean(sum(F["M" + "xyz"[i]]**2 for i in range(3)))))
                q["H_code_rms"] = float(np.sqrt(np.mean(F["H"]**2)))
                q["M_split"] = fourier_split(M)
                q["Mspec_split"] = fourier_split(Ms)
                q["matter_term_rms"] = float(np.sqrt(np.mean(sum(P["S8"][i]**2 for i in range(3)))))
                geo, mat, sq = geometric_mean_term(F, h)
                q["mean_sqrtg_M"] = [float(np.mean(sq*M[i])) for i in range(3)]
                q["mean_M"] = [float(np.mean(M[i])) for i in range(3)]
                q["D3_geo"] = geo
                q["D3_matter"] = mat
                q["D3_sum"] = [geo[i] + mat[i] for i in range(3)]
                q["mean_8piPiDphi_unweighted"] = [float(np.mean(-P["S8"][i])) for i in range(3)]
                r[tag] = q
                spectra[(N, dr, tag, "H")] = shell_power([H])
                spectra[(N, dr, tag, "M")] = shell_power(M)
            r["dK0_pred_from_off_dump"] = -3.0/(4.0*r["K_off_mean"])*r["off"]["H_mean"]
            r["dK0_pred_mode_file_expectation"] = pred[str(N)]["expectation"]["dK0"]
            r["dK0_pred_mode_file_pair"] = pred[str(N)]["realisation_pair"]["dK0"]
            res[key] = r
            print(key, json.dumps({k: v for k, v in r.items() if k not in ("off", "solved")}), flush=True)
            for tag in ("off", "solved"):
                q = r[tag]
                print(f"  {tag}: H rms {q['H_rms']:.3e} mean {q['H_mean']:.3e} (terms {q['H_scale_mean_abs_terms']:.3f}) "
                      f"spectral {q['H_spectral_rms']:.3e} | vs code H {q['H_vs_code_max']:.2e} M {q['M_vs_code_max']:.2e} | "
                      f"M total {q['M_split']['total_rms']} mean {q['M_split']['mean']} corners {q['M_split']['corner_max']} "
                      f"rest {q['M_split']['rest_rms']} | <sqrt g M> {q['mean_sqrtg_M']} D3 {q['D3_sum']} "
                      f"(geo {q['D3_geo']}, matter {q['D3_matter']}) unweighted 8piPiDphi {q['mean_8piPiDphi_unweighted']}",
                      flush=True)
    json.dump(res, open(os.path.join(a.out, "check_solve.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(11.0, 3.3))
    for ax, what in zip(axs[:2], ("H", "M")):
        for (N, dr), c in (((32, "pair"), "C0"), ((64, "pair"), "C1"), ((32, "independent"), "C2"), ((64, "independent"), "C3")):
            for tag, ls in (("off", "-"), ("solved", "--")):
                s = spectra[(N, dr, tag, what)]
                ax.semilogy(np.arange(len(s)), np.sqrt(np.maximum(s, 1e-60)), ls, color=c, lw=1,
                            label=f"{N} {dr} {tag}" if what == "H" else None)
        ax.set_xlabel("shell |n| (0: box mean)")
        ax.set_ylabel(f"amplitude of {what} per shell")
        ax.set_title(f"{what}: today's slice (solid) and solved (dashed)")
    axs[0].legend(frameon=False, fontsize=6, ncol=2)
    ax = axs[2]
    xs = []
    for i, (N, dr) in enumerate(((32, "pair"), (32, "independent"), (64, "pair"), (64, "independent"))):
        r = res[f"N{N}_{dr}"]
        ax.plot(i, -r["dK_mean"], "ko", label="measured <K_s>-<K_o>" if i == 0 else None)
        ax.plot(i, -r["dK0_pred_from_off_dump"], "bx", ms=8, label="-(3/4K)<H_off> (dump)" if i == 0 else None)
        ax.plot(i, -r["dK0_pred_mode_file_expectation"], "r_", ms=14, label="mode file, expectation" if i == 0 else None)
        if dr == "pair":
            ax.plot(i, -r["dK0_pred_mode_file_pair"], "g+", ms=10, label="mode file, pair draws" if i == 0 else None)
        xs.append(f"{N}\n{dr}")
    ax.set_yscale("log")
    ax.set_xticks(range(4))
    ax.set_xticklabels(xs, fontsize=7)
    ax.set_ylabel(r"$-\Delta K_0$")
    ax.set_title("shift of the mean expansion")
    ax.legend(frameon=False, fontsize=6)
    fig.tight_layout()
    for d in (a.figdir, a.out):
        fig.savefig(os.path.join(d, "fig_check2_solve.png"), dpi=150)


if __name__ == "__main__":
    main()
