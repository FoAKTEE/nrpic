#!/usr/bin/env python3
"""Halo catalogue that sorts the friends-of-friends labels once (K3 of M8, batch 77).

population/scripts/analyze.py halo_catalog selects the members of each group with
np.nonzero(lab == h), a scan of all labels per halo: on 2^27 particles (M8, 256^3 at 8 per cell)
with thousands of groups of >= 100 particles it did not end one catalogue in 38 min
(B-20261203-030028-e16f186, stopped). Here the labels are sorted once with a STABLE argsort, so
the members of group h are order[start[h]:start[h+1]] in increasing particle index, the same
array np.nonzero(lab == h)[0] returns; every later line is analyze.halo_catalog's, so the
catalogue is the same to the bit. Timings of the friends-of-friends step and of the loop are
printed per catalogue.

    python3 halo_sorted.py test OUTDIR            planted catalogue: old and new routine compared
    python3 halo_sorted.py run [analyze_gr.py arguments]
        analyze_gr.py main() with analyze.halo_catalog replaced by halo_catalog_sorted

Predictions: g3/step2/JOURNAL.md, entry of 2026-12-05 (batch 77).
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "population", "scripts"))
import analyze as an                 # noqa: E402


def halo_catalog_sorted(x, p, m, tag, a, L, spacing):
    t0 = time.perf_counter()
    lab = an.fof(x, L, spacing)
    t1 = time.perf_counter()
    cnt = np.bincount(lab)
    order = np.argsort(lab, kind="stable")
    start = np.concatenate(([0], np.cumsum(cnt)))
    ids = np.nonzero(cnt >= an.NMIN)[0]
    out = []
    for h in ids:
        sel = order[start[h]:start[h + 1]]
        # from here on the body of analyze.halo_catalog, unchanged
        xs = an.unwrap_about(x[sel], x[sel[0]], L)
        ms = m[sel]
        M = ms.sum()
        xc = (ms[:, None]*xs).sum(0)/M
        r = np.sqrt(((xs - xc)**2).sum(1))
        o2 = np.argsort(r)
        cm = np.cumsum(ms[o2])
        rhalf = float(r[o2][np.searchsorted(cm, 0.5*M)])
        v = p[sel]/a
        vc = (ms[:, None]*v).sum(0)/M
        sig = float(np.sqrt((ms*((v - vc)**2).sum(1)).sum()/M))
        out.append({"N": int(len(sel)), "M": float(M), "x": np.mod(xc, L).tolist(),
                    "r_half": rhalf, "sigma_v": sig,
                    "GM_over_r_phys": float(M/(a*max(rhalf, 1e-12))),
                    "tags": tag[sel]})
    out.sort(key=lambda h: -h["M"])
    t2 = time.perf_counter()
    print(f"[halo_sorted] n={len(x)} groups>=NMIN={len(ids)} fof {t1 - t0:.1f} s, catalogue {t2 - t1:.1f} s",
          flush=True)
    return out, int((cnt >= 32).sum())


def planted(seed=7, n=48, L=8.0):
    """Uniform background (n^3 particles, Poisson) and five Gaussian clumps, one across a face."""
    rng = np.random.default_rng(seed)
    xb = rng.uniform(0, L, (n**3, 3))
    clumps = [(50, (1.0, 1.0, 1.0)), (150, (3.0, 5.0, 2.0)), (400, (6.0, 2.0, 6.5)),
              (1000, (2.0, 6.0, 5.0)), (3000, (7.98, 4.0, 0.03))]           # the last wraps two faces
    xs = [xb]
    for nc, c in clumps:
        xs.append(np.mod(np.array(c) + 0.02*rng.standard_normal((nc, 3)), L))
    x = np.concatenate(xs)
    p = 0.01*rng.standard_normal(x.shape)
    m = np.full(len(x), 1.0/len(x))
    tag = np.arange(len(x), dtype=np.int64)
    return x, p, m, tag, clumps, L/n


def test(out):
    os.makedirs(out, exist_ok=True)
    x, p, m, tag, clumps, spacing = planted()
    L, a = 8.0, 4.0
    t0 = time.perf_counter()
    old, n32o = an.halo_catalog(x, p, m, tag, a, L, spacing)
    t1 = time.perf_counter()
    new, n32n = halo_catalog_sorted(x, p, m, tag, a, L, spacing)
    t2 = time.perf_counter()
    same = (len(old) == len(new) and n32o == n32n and all(
        o["N"] == q["N"] and o["M"] == q["M"] and o["x"] == q["x"] and o["r_half"] == q["r_half"]
        and o["sigma_v"] == q["sigma_v"] and o["GM_over_r_phys"] == q["GM_over_r_phys"]
        and np.array_equal(o["tags"], q["tags"]) for o, q in zip(old, new)))
    # recovery of the planted clumps of >= NMIN particles
    nb = len(x) - sum(c[0] for c in clumps)
    rec = []
    for nc, c in clumps:
        if nc < an.NMIN:
            continue
        d = [np.linalg.norm(np.mod(np.array(h["x"]) - np.array(c) + L/2, L) - L/2) for h in new]
        j = int(np.argmin(d))
        h = new[j]
        planted_tags = set(range(nb + sum(cc[0] for cc in clumps[:clumps.index((nc, c))]),
                                 nb + sum(cc[0] for cc in clumps[:clumps.index((nc, c)) + 1])))
        frac_in = len(planted_tags & set(h["tags"].tolist()))/nc
        rec.append({"planted_N": nc, "found_N": h["N"], "dist": float(d[j]), "frac_planted_in_halo": frac_in})
    res = {"n_particles": int(len(x)), "n_halos_old": len(old), "n_halos_new": len(new),
           "n32_old": n32o, "n32_new": n32n, "identical": bool(same),
           "t_old_s": t1 - t0, "t_new_s": t2 - t1, "recovered": rec,
           "n_planted_ge_NMIN": sum(1 for c in clumps if c[0] >= an.NMIN)}
    print(json.dumps(res, indent=1), flush=True)
    json.dump(res, open(os.path.join(out, "halo_sorted_test.json"), "w"), indent=1)

    from nrpic import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.4))
    ax[0].plot(x[:nb:20, 0], x[:nb:20, 1], ",", c="0.7")
    for i, h in enumerate(new):
        xs = np.mod(x[h["tags"]], L)
        ax[0].plot(xs[:, 0], xs[:, 1], ".", ms=2, label=f"halo {i}: N = {h['N']}")
    for nc, c in clumps:
        ax[0].plot(c[0], c[1], "kx", ms=8)
        ax[0].annotate(str(nc), (c[0], c[1]), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax[0].set_xlim(0, L)
    ax[0].set_ylim(0, L)
    ax[0].set_xlabel("x")
    ax[0].set_ylabel("y")
    ax[0].set_title("planted clumps (x: centre, number planted)")
    ax[0].legend(fontsize=7, loc="lower left")
    No = [h["N"] for h in old]
    Nn = [h["N"] for h in new]
    ax[1].plot(range(len(No)), No, "o", ms=9, mfc="none", label="analyze.halo_catalog (scan per halo)")
    ax[1].plot(range(len(Nn)), Nn, "x", ms=7, label="halo_catalog_sorted (labels sorted once)")
    ax[1].set_yscale("log")
    ax[1].set_xlabel("halo rank")
    ax[1].set_ylabel("members N")
    ax[1].set_title(f"identical: {same}; {t1 - t0:.2f} s vs {t2 - t1:.2f} s")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "halo_sorted_test.png"), dpi=130)
    return 0 if same else 1


def run(argv):
    import analyze_gr as ag
    ag.an.halo_catalog = halo_catalog_sorted       # the Pool forks after this line
    sys.argv = ["analyze_gr.py"] + argv
    ag.main()
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "test":
        sys.exit(test(sys.argv[2]))
    sys.exit(run(sys.argv[2:]))
