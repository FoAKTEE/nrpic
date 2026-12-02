#!/usr/bin/env python3
"""Reading of run_a.sh (JOURNAL-defects.md entries 1, 2): exit statuses, the step residual of
<Pi> and Pi_b against the free decay (flat decks; functions of analysis/flat_defect/flat_read.py),
bytes of Z0 against Z1, old against new on the table decks, item B.

  read_a.py <run dir of run_a.sh> <outdir>
"""
import filecmp
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "python"))
sys.path.insert(0, str(HERE.parent / "flat_defect"))
from nrpic import figstyle             # noqa: E402
figstyle.use_style()
import matplotlib                      # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt        # noqa: E402


def read_hst(path):
    names, rows = None, []
    for line in open(path):
        if line.startswith("#"):
            if "[1]=" in line:
                names = [tok.split("=", 1)[1] for tok in line[1:].split()
                         if tok.startswith("[") and "=" in tok]
            continue
        p = line.split()
        if p:
            rows.append([float(x) for x in p])
    a = np.array(rows)
    return {n: a[:, i] for i, n in enumerate(names)} if names else a


def same_files(da, db):
    """(identical, differing, only in one) over every file but the log"""
    fa = {str(p.relative_to(da)) for p in Path(da).rglob("*") if p.is_file()}
    fb = {str(p.relative_to(db)) for p in Path(db).rglob("*") if p.is_file()}
    fa.discard("athena.log"); fb.discard("athena.log")
    both = sorted(fa & fb)
    same = [f for f in both if filecmp.cmp(os.path.join(da, f), os.path.join(db, f), False)]
    return same, [f for f in both if f not in same], sorted(fa ^ fb)


def residual(h):
    """per-step residual of <Pi> against one RK4 step of the free decay d_t Pi = alpha K Pi"""
    key = lambda *c: next(k for k in h if any(k == x for x in c))     # noqa: E731
    t = h[key("time")]
    pi = h[key("<Pi>", "Pi_mean", "pi_mean", "<pi>")]
    kk = h[key("<K>", "K_mean", "trK_mean", "<trK>")]
    al = h[key("<alpha>", "alpha_mean", "<lapse>")] if any(
        k in h for k in ("<alpha>", "alpha_mean", "<lapse>")) else np.ones_like(t)
    dt = np.diff(t)
    z = 0.5*(al[:-1]*kk[:-1] + al[1:]*kk[1:])*dt
    amp = 1 + z + z*z/2 + z**3/6 + z**4/24
    return t, pi, pi[1:] - amp*pi[:-1]


def main():
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rc = {}
    for line in open(run / "rc.txt"):
        name, r = line.split()
        rc[name] = int(r.split("=")[1])
    res = {"rc": rc}
    hst = {}
    for name in ("new_Z0", "new_Z1", "new_K0", "new_K1", "old_Z0", "old_K0"):
        f = sorted((run / name).glob("*.sf.hst"))
        if f:
            hst[name] = read_hst(f[0])
    res["hst_columns"] = list(hst["new_Z0"].keys())
    flat = {}
    for name, h in hst.items():
        try:
            t, pi, r = residual(h)
        except StopIteration:
            flat[name] = "columns not found"
            continue
        fin = np.isfinite(pi)
        flat[name] = dict(rows=int(len(t)), t_end=float(t[-1]), finite=bool(np.all(fin)),
                          rms_residual=float(np.sqrt(np.mean(r[np.isfinite(r)]**2))),
                          max_residual=float(np.max(np.abs(r[np.isfinite(r)]))),
                          sign_changes=int(np.count_nonzero(np.diff(np.sign(pi[fin])))),
                          pi0=float(pi[0]), pi_end=float(pi[fin][-1]))
    res["flat"] = flat
    s, d, o = same_files(run / "new_Z0", run / "new_Z1")
    res["Z0_vs_Z1_new"] = dict(identical=len(s), differing=d, only_one=o)
    for a, b, key in (("new_Wq", "old_Wq", "wave_quartic_old_vs_new"),
                      ("new_Wtab", "old_Wtab", "wave_table_old_vs_new"),
                      ("new_M", "old_M", "two_fields_table_old_vs_new"),
                      ("new_Bpcs", "acf_Bpcs", "B_pcs_shape_new_vs_tracks_acf")):
        s, d, o = same_files(run / a, run / b)
        res[key] = dict(identical=len(s), differing=d, only_one=o)
    # how far the table runs moved: histories
    moved = {}
    for a, b, key in (("new_Wtab", "old_Wtab", "wave_table"), ("new_M", "old_M", "two_fields")):
        fa = sorted((run / a).glob("*.sf.hst"))
        fb = sorted((run / b).glob("*.sf.hst"))
        if fa and fb:
            ha, hb = read_hst(fa[0]), read_hst(fb[0])
            n = min(len(next(iter(ha.values()))), len(next(iter(hb.values()))))
            moved[key] = {k: float(np.max(np.abs(ha[k][:n] - hb[k][:n]))
                                   / max(np.max(np.abs(hb[k][:n])), 1e-300))
                          for k in ha if k in hb and k != "time"}
    res["moved_relative_max"] = moved
    # table against the closed form (same build): the interpolation error of the table
    fa = sorted((run / "new_Wtab").glob("*.sf.hst"))
    fb = sorted((run / "new_Wq").glob("*.sf.hst"))
    if fa and fb:
        ha, hb = read_hst(fa[0]), read_hst(fb[0])
        res["wave_table_vs_quartic_new"] = {k: float(np.max(np.abs(ha[k] - hb[k])))
                                            for k in ha if k in hb and k != "time"}
    logs = {}
    for name in ("new_N0", "old_N0", "new_P0", "old_P0", "new_Bcic", "old_K0", "new_K0"):
        lg = run / name / "athena.log"
        txt = lg.read_text(errors="replace") if lg.exists() else ""
        keep = [ln for ln in txt.splitlines() if any(
            w in ln for w in ("guard", "FATAL", "lockstep", "reason", "deposit_cap_spread",
                              "Terminating", "Segmentation", "entry "))]
        logs[name] = keep[:12]
        res.setdefault("guard_file", {})[name] = (run / name).glob("*.guard.txt").__next__().name \
            if list((run / name).glob("*.guard.txt")) else None
    res["log_lines"] = logs

    # figure: <Pi>(t) relative to the free decay and the step residual, old and new
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1))
    for name, col, lab in (("old_Z0", "C3", "core-v0.12, flat table"),
                           ("new_Z0", "k", "new, flat table"),
                           ("new_Z1", "C0", "new, zero table + v_offset"),
                           ("new_K0", "C2", "new, kicks on")):
        if name not in hst or isinstance(flat.get(name), str):
            continue
        t, pi, r = residual(hst[name])
        ls = "--" if name == "new_Z1" else "-"
        axs[0].plot(t, pi/pi[0], ls, color=col, lw=1.0, label=lab)
        axs[1].semilogy(t[1:], np.abs(r) + 1e-40, ls, color=col, lw=0.8, label=lab)
    axs[0].set_xlabel("$t$"); axs[0].set_ylabel(r"$\langle\Pi\rangle/\langle\Pi\rangle_0$")
    axs[0].legend(fontsize=6)
    axs[1].set_xlabel("$t$")
    axs[1].set_ylabel(r"step residual of $\langle\Pi\rangle$ against the free decay")
    fig.tight_layout()
    fig.savefig(out / "fig_defects_a.png", dpi=200)
    fig.savefig(out / "fig_defects_a.pdf")
    (out / "read_a.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "hst_columns"}, indent=1))


if __name__ == "__main__":
    main()
