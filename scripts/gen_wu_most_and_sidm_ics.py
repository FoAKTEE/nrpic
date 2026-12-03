#!/usr/bin/env python3
"""Deterministic IC generator for:
  - Suite 1: 8-GPU strong/weak/particle scaling (1e5 .. 2e6 particles)
  - Suite 2: Wu & Most (arXiv:2611.12831) WM-2, WM-3, WM-4a/b/c/d, WM-5 (1e5 .. 1e6)
  - Suite 3: 3D Randomized-IC Relativistic SIDM Collapse (SIDM-3D-A, yc=0.780 + 4 3D clumps)

Must be executed on a Slurm compute node (never on a login node).
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys
import time

REPO = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
sys.path.insert(0, str(REPO / "python"))
sys.path.insert(0, str(REPO / "problems" / "ic"))

import numpy as np  # noqa: E402
import make_ic  # noqa: E402
from nrpic import clumps as clm  # noqa: E402
from nrpic import io as nio  # noqa: E402
from nrpic import sampling  # noqa: E402
from nrpic import st_cluster as stc  # noqa: E402

DEFAULT_IC_DIR = Path(
    "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic/ic_cache"
)


def run_make_ic(out_dir: Path, prefix: str, args_list: list[str], force: bool = False) -> Path:
    nrp = out_dir / f"{prefix}.nrp"
    jsn = out_dir / f"{prefix}.json"
    if not force and nrp.exists() and jsn.exists():
        print(f"[skip] {prefix} already exists ({nrp.stat().st_size / 1e6:.1f} MB)", flush=True)
        return jsn
    t0 = time.time()
    full_args = args_list + ["--out", str(out_dir), "--prefix", prefix]
    print(f"[gen] make_ic {' '.join(full_args)}", flush=True)
    make_ic.main(full_args)
    dt = time.time() - t0
    print(f"[ok]  {prefix} in {dt:.2f}s ({nrp.stat().st_size / 1e6:.1f} MB)", flush=True)
    return jsn


def draw_clump_geometry(rng: np.random.Generator, k_clumps: int = 4) -> tuple[np.ndarray, np.ndarray]:
    """Draw K=4 3D clump centers in r in [1.8, 4.2] with pairwise sep >= 2.2 and zero COM."""
    for _attempt in range(10000):
        pts = []
        for _ in range(k_clumps):
            for _ in range(500):
                u_r = rng.uniform(1.8**3, 4.2**3) ** (1.0 / 3.0)
                mu = rng.uniform(-1.0, 1.0)
                phi = rng.uniform(0.0, 2.0 * math.pi)
                st = math.sqrt(max(0.0, 1.0 - mu * mu))
                cand = np.array([u_r * st * math.cos(phi), u_r * st * math.sin(phi), u_r * mu])
                if all(np.linalg.norm(cand - p) >= 2.2 for p in pts):
                    pts.append(cand)
                    break
            else:
                break
        if len(pts) == k_clumps:
            arr = np.stack(pts, axis=0)
            arr = arr - arr.mean(axis=0, keepdims=True)
            dists = [
                np.linalg.norm(arr[i] - arr[j])
                for i in range(k_clumps)
                for j in range(i + 1, k_clumps)
            ]
            if min(dists) >= 2.0:
                sigmas = rng.uniform(0.85, 1.35, size=k_clumps)
                return arr, sigmas
    raise RuntimeError("Failed to draw separated 3D clumps")


def generate_sidm_3d_ic(
    out_dir: Path,
    n_total: int,
    seed: int,
    mode: str = "time_sym_triaxial",
    yc: float = 0.780,
    m_base: float = 0.92,
    k_clumps: int = 4,
    dm_clump: float = 0.02,
    force: bool = False,
) -> Path:
    """Generate exact Hamiltonian-constraint-consistent 3D randomized SIDM IC (Sec. 3.2)."""
    tag_mode = "triax" if mode == "time_sym_triaxial" else "rot"
    prefix = f"sidm3d_yc0780_{tag_mode}_N{n_total}_s{seed}"
    nrp_path = out_dir / f"{prefix}.nrp"
    tab_path = out_dir / f"{prefix}.tab"
    jsn_path = out_dir / f"{prefix}.json"
    if not force and nrp_path.exists() and tab_path.exists() and jsn_path.exists():
        print(f"[skip] {prefix} already exists ({nrp_path.stat().st_size / 1e6:.1f} MB)", flush=True)
        return jsn_path

    t0 = time.time()
    rng = np.random.default_rng(seed)
    centers, sigmas = draw_clump_geometry(rng, k_clumps=k_clumps)

    # Base equilibrium cluster of ADM mass m_base = 0.92 (yc = 0.780)
    base_model = stc.STModel(yc, M=m_base)
    stc.write_table(base_model, str(tab_path), 4000, 1.5)

    n_clump = int(round(dm_clump * n_total))
    # Force even n_clump for exact antithetic pair zero-momentum symmetry
    if n_clump % 2 == 1:
        n_clump += 1
    n_env = n_total - k_clumps * n_clump
    if n_env % 2 == 1:
        n_env -= 1
        n_total = n_env + k_clumps * n_clump

    # Sample base cluster positions & isotropic equilibrium orthonormal momenta q_iso
    x_env, u_cov_iso, _m_iso, _sp_iso = sampling.sample_st(
        base_model, n_env, "stratified", seed + 17, 0.0, "uniform", 0.0, 0
    )
    r_env = np.linalg.norm(x_env, axis=1)
    psi_base_env = base_model.psi(r_env)
    q_env_iso = u_cov_iso / (psi_base_env[:, None] ** 2)
    w_env_iso = np.sqrt(1.0 + np.sum(q_env_iso * q_env_iso, axis=1))

    # Evaluate total conformal factor psi_tot(x) = psi_base(|x|) + sum_k u_gauss(|x - x_k|)
    def eval_psi_tot(pts: np.ndarray) -> np.ndarray:
        r = np.linalg.norm(pts, axis=1)
        psi = base_model.psi(r).copy()
        for k in range(k_clumps):
            dk = np.linalg.norm(pts - centers[k][None, :], axis=1)
            psi += clm.gaussian_u(dk, dm_clump, float(sigmas[k]))
        return psi

    # Apply 3D triaxial anisotropy or rotational + quadrupolar shear to orthonormal q
    d1 = float(rng.uniform(-0.12, 0.12))
    d2 = float(rng.uniform(-0.12, 0.12))
    triax_scales = np.array([1.0 + d1, 1.0 + d2, 1.0 - d1 - d2], dtype=np.float64)
    q_env = q_env_iso * triax_scales[None, :]

    if mode == "rotating_clumps":
        r_s = 4.0
        eps_rot = 0.06
        # Random rotation axis tilted from z so full 3D non-aligned Kerr spin forms
        n_rot = np.array([0.22, -0.18, 0.958749], dtype=np.float64)
        n_rot /= np.linalg.norm(n_rot)
        rot_kick = eps_rot * np.cross(n_rot[None, :], x_env) * (
            np.exp(-0.5 * (r_env / r_s) ** 2)[:, None] / r_s
        )
        q_env = q_env + rot_kick
    else:
        # Remove any tiny MC sample drift in orthonormal momentum while preserving triaxiality
        q_env = q_env - np.mean(q_env, axis=0, keepdims=True)

    psi_tot_env = eval_psi_tot(x_env)
    w_env = np.sqrt(1.0 + np.sum(q_env * q_env, axis=1))
    u_env = (psi_tot_env[:, None] ** 2) * q_env
    # Exact Hamiltonian constraint mass scaling: m_p * W_p = (M0_base / N_env) * W_iso * (psi_tot / psi_base)
    m_env = (base_model.M0 / float(n_env)) * (w_env_iso / w_env) * (psi_tot_env / psi_base_env)
    sp_env = np.zeros(n_env, dtype=np.int32)

    # Sample K=4 3D Gaussian overdense clumps
    v_c = math.sqrt(max(0.0, 1.0 - yc))
    sigma_v = 0.70 * v_c / math.sqrt(3.0)  # 1D thermal dispersion per axis
    x_list = [x_env]
    u_list = [u_env]
    m_list = [m_env]
    sp_list = [sp_env]
    clump_meta = []

    # Optional coherent clump orbital velocities summing to zero
    clump_bulk_v = np.zeros((k_clumps, 3), dtype=np.float64)
    if mode == "rotating_clumps":
        n_rot = np.array([0.22, -0.18, 0.958749], dtype=np.float64)
        n_rot /= np.linalg.norm(n_rot)
        for k in range(k_clumps):
            clump_bulk_v[k] = 0.08 * np.cross(n_rot, centers[k]) / max(np.linalg.norm(centers[k]), 1.0)
        clump_bulk_v -= clump_bulk_v.mean(axis=0, keepdims=True)

    for k in range(k_clumps):
        half = n_clump // 2
        sig_k = float(sigmas[k])
        # Antithetic displacements d and -d around centers[k]
        d_half = rng.normal(0.0, sig_k, size=(half, 3))
        d_k = np.concatenate([d_half, -d_half], axis=0)
        x_k = centers[k][None, :] + d_k
        psi_k = eval_psi_tot(x_k)

        q_th_half = rng.normal(0.0, sigma_v, size=(half, 3)) * triax_scales[None, :]
        if mode == "time_sym_triaxial":
            # Exact zero net momentum at identical pair positions? Even better: antithetic at same d
            # or symmetrized so sum m_p u_p == 0 to roundoff!
            q_k = np.concatenate([q_th_half, -q_th_half], axis=0)
        else:
            q_bulk = clump_bulk_v[k][None, :] / math.sqrt(
                max(1.0 - float(np.dot(clump_bulk_v[k], clump_bulk_v[k])), 0.2)
            )
            q_k = np.concatenate([q_th_half + q_bulk, -q_th_half + q_bulk], axis=0)

        w_k = np.sqrt(1.0 + np.sum(q_k * q_k, axis=1))
        u_k = (psi_k[:, None] ** 2) * q_k
        # Exact Hamiltonian constraint: m_p * W_p = (dm_clump / n_clump) * psi_tot(x_p)
        m_k = (dm_clump / float(n_clump)) * psi_k / w_k
        sp_k = np.full(n_clump, k + 1, dtype=np.int32)

        sum_mu_k = (m_k[:, None] * u_k).sum(axis=0)
        x_list.append(x_k)
        u_list.append(u_k)
        m_list.append(m_k)
        sp_list.append(sp_k)
        clump_meta.append({
            "index": k + 1,
            "mass": dm_clump,
            "sigma": sig_k,
            "center": [float(v) for v in centers[k]],
            "N": int(n_clump),
            "sum_m": float(m_k.sum()),
            "sum_m_u": [float(v) for v in sum_mu_k],
        })

    x_all = np.concatenate(x_list, axis=0)
    u_all = np.concatenate(u_list, axis=0)
    m_all = np.concatenate(m_list, axis=0)
    sp_all = np.concatenate(sp_list, axis=0)

    if mode == "time_sym_triaxial":
        # Remove residual O(1e-4) global linear momentum while keeping triaxial dispersion
        ubar = (m_all[:, None] * u_all).sum(axis=0) / m_all.sum()
        u_all = u_all - ubar[None, :]

    nio.write_nrp(str(nrp_path), x_all, u_all, m_all, sp_all)

    # Compute initial quadrupole inertia tensor & angular momentum diagnostics
    r_all = np.linalg.norm(x_all, axis=1)
    r50 = float(np.quantile(r_all, 0.50))
    ins50 = r_all <= r50
    xm = x_all[ins50]
    mm = m_all[ins50]
    imat = (mm[:, None, None] * (xm[:, :, None] * xm[:, None, :])).sum(axis=0)
    evals = np.sort(np.linalg.eigvalsh(imat))[::-1]
    ba_init = math.sqrt(max(evals[1], 0.0) / max(evals[0], 1e-30))
    ca_init = math.sqrt(max(evals[2], 0.0) / max(evals[0], 1e-30))
    j_vec = np.cross(x_all, m_all[:, None] * u_all).sum(axis=0)

    prob = {
        "pgen_name": "nrpic_cf",
        "ncomp": 1 + k_clumps,
        "comp0_type": "table",
        "comp0_file": str(tab_path),
        "lapse": "isotropic",
    }
    for k, cm in enumerate(clump_meta, start=1):
        prob[f"comp{k}_type"] = "gaussian"
        prob[f"comp{k}_mass"] = cm["mass"]
        prob[f"comp{k}_sigma"] = cm["sigma"]
        prob[f"comp{k}_x1"] = cm["center"][0]
        prob[f"comp{k}_x2"] = cm["center"][1]
        prob[f"comp{k}_x3"] = cm["center"][2]
        if mode == "rotating_clumps":
            prob[f"comp{k}_p1"] = cm["sum_m_u"][0]
            prob[f"comp{k}_p2"] = cm["sum_m_u"][1]
            prob[f"comp{k}_p3"] = cm["sum_m_u"][2]

    meta = {
        "prefix": prefix,
        "mode": mode,
        "seed": seed,
        "yc_base": yc,
        "M_base": m_base,
        "M_ADM_total": m_base + k_clumps * dm_clump,
        "N_total": int(len(m_all)),
        "N_env": int(n_env),
        "N_per_clump": int(n_clump),
        "sum_rest_mass": float(m_all.sum()),
        "r50_init": r50,
        "triaxial_scales": [float(v) for v in triax_scales],
        "axis_ratios_r50_init": {"b_over_a": ba_init, "c_over_a": ca_init},
        "J_init": [float(v) for v in j_vec],
        "J_mag_init": float(np.linalg.norm(j_vec)),
        "sum_m_u_total": [float(v) for v in (m_all[:, None] * u_all).sum(axis=0)],
        "clumps": clump_meta,
        "nrp_file": str(nrp_path),
        "tab_file": str(tab_path),
        "athenak_problem": prob,
    }
    jsn_path.write_text(json.dumps(meta, indent=2))
    dt = time.time() - t0
    print(
        f"[ok]  {prefix} in {dt:.2f}s (N={len(m_all)}, b/a={ba_init:.3f}, c/a={ca_init:.3f}, |J|={meta['J_mag_init']:.4f})",
        flush=True,
    )
    return jsn_path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_IC_DIR)
    ap.add_argument("--suite", choices=["all", "scaling", "wu_most", "sidm"], default="all")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.suite in ("all", "scaling"):
        sc_dir = args.out_dir / "scaling"
        sc_dir.mkdir(parents=True, exist_ok=True)
        for np_cnt in (100_000, 250_000, 500_000, 1_000_000, 2_000_000):
            run_make_ic(
                sc_dir,
                f"st_yc0819_mc_N{np_cnt}_s1",
                ["st", "--yc", "0.819", "--sampler", "mc", "--seed", "1", "--N", str(np_cnt)],
                force=args.force,
            )

    if args.suite in ("all", "wu_most"):
        wm_dir = args.out_dir / "wu_most"
        wm_dir.mkdir(parents=True, exist_ok=True)
        # WM-2 OS Collapse
        run_make_ic(
            wm_dir,
            "os_lat_N998592_sc",
            ["os", "--R0", "5.0", "--nlat", "124", "--sampler", "lattice", "--lattice-surface-correction"],
            force=args.force,
        )
        for np_cnt in (125_000, 1_000_000):
            run_make_ic(
                wm_dir,
                f"os_mc_N{np_cnt}_s1",
                ["os", "--R0", "5.0", "--N", str(np_cnt), "--sampler", "mc", "--seed", "1"],
                force=args.force,
            )

        # WM-3 Cold Prolate Spheroid (e = 0.9, b = 10 M)
        for np_cnt in (500_000, 1_000_000):
            run_make_ic(
                wm_dir,
                f"prolate_e0p9_b10_N{np_cnt}_s1",
                ["prolate", "--e", "0.9", "--b", "10.0", "--N", str(np_cnt), "--seed", "1"],
                force=args.force,
            )

        # WM-4a ST 5-Model Stability Scan (vpert = 0.01, stratified)
        for yc in (0.900, 0.819, 0.605, 0.500, 0.283):
            yc_tag = f"{yc:.3f}".replace(".", "p")
            for np_cnt in (250_000, 1_000_000):
                run_make_ic(
                    wm_dir,
                    f"st_yc{yc_tag}_strat_vp0p01_N{np_cnt}_s1",
                    [
                        "st", "--yc", f"{yc:.3f}", "--vpert", "0.01",
                        "--sampler", "stratified", "--seed", "1", "--N", str(np_cnt),
                    ],
                    force=args.force,
                )

        # WM-4b ST Migration (yc = 0.500, unperturbed stratified)
        for np_cnt in (500_000, 1_000_000):
            run_make_ic(
                wm_dir,
                f"st_yc0p500_mig_N{np_cnt}_s1",
                ["st", "--yc", "0.500", "--vpert", "0.0", "--sampler", "stratified", "--seed", "1", "--N", str(np_cnt)],
                force=args.force,
            )

        # WM-4c ST Reconfiguration (yc = 0.756, dpert = 0.10, stratified)
        for np_cnt in (500_000, 1_000_000):
            run_make_ic(
                wm_dir,
                f"st_yc0p756_reconfig_N{np_cnt}_s1",
                ["st", "--yc", "0.756", "--dpert", "0.10", "--sampler", "stratified", "--seed", "1", "--N", str(np_cnt)],
                force=args.force,
            )

        # WM-5 Jeans Binary Collapse & Merger inside Cluster
        for np_cnt in (500_000, 1_000_000):
            run_make_ic(
                wm_dir,
                f"jeans_N{np_cnt}_s1",
                ["jeans", "--N", str(np_cnt), "--seed", "1", "--clump-curvature"],
                force=args.force,
            )

    if args.suite in ("all", "sidm"):
        sidm_dir = args.out_dir / "sidm_3d"
        sidm_dir.mkdir(parents=True, exist_ok=True)
        for sd in (20261202, 20261203, 20261204):
            generate_sidm_3d_ic(sidm_dir, n_total=200_000, seed=sd, mode="time_sym_triaxial", force=args.force)
        generate_sidm_3d_ic(sidm_dir, n_total=1_000_000, seed=20261202, mode="time_sym_triaxial", force=args.force)
        generate_sidm_3d_ic(sidm_dir, n_total=200_000, seed=20261202, mode="rotating_clumps", force=args.force)
        generate_sidm_3d_ic(sidm_dir, n_total=1_000_000, seed=20261202, mode="rotating_clumps", force=args.force)

    print("=== ALL REQUESTED ICS GENERATED SUCCESSFULLY ===", flush=True)


if __name__ == "__main__":
    main()
