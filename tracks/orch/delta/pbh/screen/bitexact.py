#!/usr/bin/env python
"""Test S1: the draws the screen uses are the draws the released code made (JOURNAL.md entry 1, P-S1).

    bitexact.py OUT [--exe-cpu E] [--exe-gpu E] [--deck D] [--seeds a,b,c] [--device cpu|cuda]

The code does not write its amplitudes (the `.modes` record holds the SHELL factors, not the draws), so they are
read back from the fields of the initial slice of real runs of the deck, one per seed, build and window setting:

    c^phi_n = Re(f_n) A_n + i Im(f_n) B_n,     c^Pi_n = Re(p_n) A_n + i Im(p_n) B_n          (noise_draws.md (1))

with c^phi, c^Pi the Fourier coefficients of the dump of cycle 0 (python/nrpic/scalar_field.py analyse) and f, p
the slice's transfer functions of delta phi and delta Pi (python/nrpic/sf_tt2_mean.py Transfer, the reference
core's test T2 used). Two complex equations per wave vector give A_n and B_n:

    det = Re f Im p - Re p Im f,   A = (c^phi Im p - c^Pi Im f)/det,   B = (c^Pi Re f - c^phi Re p)/(i det).

Compared: A, B with weights.draws_twin (the twin); nu_x of the recovered amplitudes with nu_x of the twin and of
the batched route of screen.py; s and its cell. Controls that must fail at order one: the twin of seed + 1, and
the twin with the two degrees of freedom exchanged. Runs with `slice_window = false` carry every mode at full
size; runs of the deck as it is (`true`) carry the high shells suppressed by the window, and are judged shell by
shell. Writes bitexact.json and prints a table.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import screen as sc                               # noqa: E402  (sets the paths)
import weights as wt                              # noqa: E402
from nrpic import scalar_field as sf              # noqa: E402
from nrpic import sf_tt2 as t2                    # noqa: E402
from nrpic import sf_tt2_mean as tm               # noqa: E402

REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
if not os.path.isdir(os.path.join(REPO, ".work")):       # a worktree: the builds are in the main checkout
    REPO = os.path.dirname(os.path.abspath(subprocess.run(
        ["git", "-C", REPO, "rev-parse", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()))


def run_code(exe, deck, modefile, out, seed, window, gpu):
    os.makedirs(out, exist_ok=True)
    over = [f"job/rng_seed={seed}", "time/nlim=1", f"problem/slice_window={'true' if window else 'false'}",
            f"scalar_field/noise_mode_file={modefile}"]
    env = dict(os.environ, OMP_NUM_THREADS="1")
    if not gpu:
        env["CUDA_VISIBLE_DEVICES"] = ""
    with open(os.path.join(out, "athena.log"), "w") as fp:
        rc = subprocess.run([exe, "-i", deck] + over, cwd=out, stdout=fp, stderr=subprocess.STDOUT, env=env).returncode
    if rc != 0:
        raise RuntimeError(f"{exe} exit {rc} in {out}")
    return over


def recover(run_dir, deck, over, modefile):
    d = sf.read_dump(os.path.join(run_dir, "usr.sf.00000.dump"))
    if d["cycle"] != 0 or d["time"] != 0.0:
        raise RuntimeError("not the dump of the initial slice")
    model, kicks = tm.model_from_deck(t2.read_deck(deck, over), modefile)
    tr = tm.Transfer("R", kicks, **model)
    f, p = tr.state[3][0], tr.state[3][1]
    cphi, _ = sf.analyse(d["fields"]["phi"], tr.n)
    cpi, _ = sf.analyse(d["fields"]["Pi"], tr.n)
    det = f.real * p.imag - p.real * f.imag
    amp_a = (cphi * p.imag - cpi * f.imag) / det
    amp_b = (cpi * f.real - cphi * p.real) / (1j * det)
    cond = (np.abs(f) * np.abs(p)) / np.abs(det)
    # core's T2 form as well: the coefficients themselves against the prediction with the twin's draws
    return tr.n, amp_a, amp_b, dict(f=f, p=p, cphi=cphi, cpi=cpi, cond=cond)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--deck", default=os.path.join(REPO, "problems/scalar/usr_stochastic_draws.athinput"))
    ap.add_argument("--exe-cpu", default=os.path.join(REPO, ".work/build_cpu_v13/src/athena"))
    ap.add_argument("--exe-gpu", default="")
    ap.add_argument("--seeds", default="20261115,7,4294967301,10000000000123,18446744073709551557")
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    seeds = [int(s) for s in a.seeds.split(",")]
    S = sc.setup(a.deck)
    modefile = S["mode_file"]
    bt = sc.Batched(S, a.device)
    builds = [("cpu", a.exe_cpu, False)] + ([("gpu", a.exe_gpu, True)] if a.exe_gpu else [])
    rows = []
    for build, exe, gpu in builds:
        for window in (False, True):
            for seed in seeds:
                name = f"{build}_{'win' if window else 'nowin'}_{seed}"
                rd = os.path.join(a.out, name)
                over = run_code(exe, a.deck, modefile, rd, seed, window, gpu)
                n, amp_a, amp_b, x = recover(rd, a.deck, over, modefile)
                if not np.array_equal(n, S["n"]):
                    raise ArithmeticError("mode set of the reference differs from make_shift.mode_set")
                ta, tb = wt.draws_twin(seed, n, sc.REPO_PY)
                ta1, tb1 = wt.draws_twin(seed + 1 if seed + 1 < 2**64 else seed - 1, n, sc.REPO_PY)
                err = np.maximum(np.abs(amp_a - ta), np.abs(amp_b - tb))
                shells = np.unique(S["n2"])
                err_shell = np.array([err[S["n2"] == q].max() for q in shells])
                pred_phi = x["f"].real * ta + 1j * x["f"].imag * tb
                pred_pi = x["p"].real * ta + 1j * x["p"].imag * tb
                nu_rec = wt.nu_field(amp_a, amp_b, n, S["a_n"], S["b_n"], S["ngrid"])
                nu_twin = sc.nu_reference(seed, S)
                nu_bat = bt.nu(np.array([seed], dtype=np.uint64)).cpu().numpy()[0]
                z = bt.normals(np.array([seed], dtype=np.uint64))[0]
                zt = np.stack([ta.real, ta.imag, tb.real, tb.imag], axis=1) * np.sqrt(2.0)
                rows.append(dict(
                    name=name, build=build, window=window, seed=seed,
                    err_amp=float(err.max()), err_amp_low=float(err[S["n2"] <= 4].max()),
                    err_amp_shell=[float(v) for v in err_shell], cond_max=float(x["cond"].max()),
                    err_wrong_seed=float(np.maximum(np.abs(amp_a - ta1), np.abs(amp_b - tb1)).max()),
                    err_swapped=float(np.maximum(np.abs(amp_a - tb), np.abs(amp_b - ta)).max()),
                    t2_phi=float(np.abs(x["cphi"] - pred_phi).max() / np.abs(pred_phi).max()),
                    t2_pi=float(np.abs(x["cpi"] - pred_pi).max() / np.abs(pred_pi).max()),
                    dnu_recovered_twin=float(np.abs(nu_rec - nu_twin).max()),
                    dnu_batched_twin=float(np.abs(nu_bat - nu_twin).max()),
                    batched_normals_ulp_equal=bool(np.abs(z - zt).max() <= 4e-16 * np.abs(zt).max()),
                    s_recovered=float(nu_rec.max()), s_twin=float(nu_twin.max()),
                    cell_recovered=int(nu_rec.argmax()), cell_twin=int(nu_twin.argmax()),
                    smin_recovered=float(-nu_rec.min()), smin_twin=float(-nu_twin.min())))
                r = rows[-1]
                print(f"{name:42s} |dA,dB| {r['err_amp']:.2e} (shells n2<=4: {r['err_amp_low']:.2e})  wrong seed "
                      f"{r['err_wrong_seed']:.2f}  swapped {r['err_swapped']:.2f}  T2 {r['t2_phi']:.1e} {r['t2_pi']:.1e}  "
                      f"|dnu| {r['dnu_recovered_twin']:.2e}  batched {r['dnu_batched_twin']:.1e}  s {r['s_recovered']:.12f} "
                      f"{r['s_twin']:.12f} cell {r['cell_recovered']} {r['cell_twin']}", flush=True)
    # bytes of the two builds' slices against each other (recorded, no criterion)
    cross = []
    if len(builds) == 2:
        for window in (False, True):
            for seed in seeds:
                w = "win" if window else "nowin"
                fa = sf.read_dump(os.path.join(a.out, f"cpu_{w}_{seed}", "usr.sf.00000.dump"))["fields"]
                fb = sf.read_dump(os.path.join(a.out, f"gpu_{w}_{seed}", "usr.sf.00000.dump"))["fields"]
                cross.append(dict(window=window, seed=seed, max_rel_phi=float(
                    np.abs(fa["phi"] - fb["phi"]).max() / np.abs(fa["phi"] - fa["phi"].mean()).max())))
    json.dump(dict(setup=sc.meta_of(S), rows=rows, cpu_gpu=cross, shells=[int(v) for v in np.unique(S["n2"])]),
              open(os.path.join(a.out, "bitexact.json"), "w"), indent=1)
    nowin = [r for r in rows if not r["window"]]
    win = [r for r in rows if r["window"]]
    ok_a = all(r["err_amp"] < 1e-8 for r in nowin)
    ok_b = all(r["err_wrong_seed"] > 1.0 and r["err_swapped"] > 1.0 for r in rows)
    ok_c = all(r["dnu_recovered_twin"] < 1e-8 and r["cell_recovered"] == r["cell_twin"] for r in nowin)
    ok_d = all(r["dnu_batched_twin"] < 1e-11 for r in rows)
    ok_e = all(r["err_amp_low"] < 1e-8 for r in win)
    print(f"P-S1 (a) amplitudes, window off, < 1e-8: {'HOLDS' if ok_a else 'FAILS'} (max {max(r['err_amp'] for r in nowin):.2e})")
    print(f"P-S1 (b) controls fail at order one: {'HOLDS' if ok_b else 'FAILS'}")
    print(f"P-S1 (c) nu of the recovered amplitudes, window off, < 1e-8, same cell: {'HOLDS' if ok_c else 'FAILS'} "
          f"(max {max(r['dnu_recovered_twin'] for r in nowin):.2e})")
    print(f"P-S1 (d) batched route against the twin < 1e-11: {'HOLDS' if ok_d else 'FAILS'}")
    print(f"P-S1 (e) deck as it is, shells n2 <= 4, < 1e-8: {'HOLDS' if ok_e else 'FAILS'} "
          f"(max {max(r['err_amp_low'] for r in win):.2e}; all shells {max(r['err_amp'] for r in win):.2e})")
    sys.exit(0 if (ok_a and ok_b and ok_c and ok_d and ok_e) else 1)


if __name__ == "__main__":
    main()
