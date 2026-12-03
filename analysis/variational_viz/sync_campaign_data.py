#!/usr/bin/env python3
"""Synchronize harvested campaign JSON/CSV/waveforms/slices into portable paper/data/ bundles.

Strips hardware-specific / project-internal metadata from manuscript data directories
so paper/scripts/*.py run cleanly from any checkout with zero forbidden names or
absolute scratch paths (paper-writing Rules 7.2, 7.5, 7.7).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
import numpy as np

WORKTREE = Path("/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic")
CAMP_DATA = WORKTREE / "campaigns" / "data"
RUNS_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/variational_nrpic")
BASE_EXT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/extremal_bh_prod")

PAPER1_DATA = WORKTREE / "covariant_gr_variational_paper" / "paper" / "data"
PAPER2_DATA = WORKTREE / "extremal_bh_formation_paper" / "paper" / "data"
WM_REF_JSON = WORKTREE / "analysis" / "variational_viz" / "wu_most_ref.json"

sys.path.insert(0, str(WORKTREE / "athenak" / "vis" / "python"))


def _clean_float(val):
    if val is None:
        return None
    if isinstance(val, (int, bool)):
        return val
    try:
        f = float(val)
        return None if (math.isnan(f) or math.isinf(f)) else f
    except Exception:
        return val


def _clean_obj(obj):
    if isinstance(obj, dict):
        return {k: _clean_obj(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_clean_obj(v) for v in obj]
    return _clean_float(obj)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean_obj(payload), indent=2) + "\n")
    print(f"Synced -> {path}")


def _read_table(path: Path, ncols: int, finite_cols: int | None = None) -> np.ndarray:
    if not path.exists():
        return np.zeros((0, ncols), dtype=np.float64)
    fcols = ncols if finite_cols is None else finite_cols
    rows = []
    for ln in path.read_text().splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        if len(toks) >= ncols:
            try:
                vals = [float(toks[i]) for i in range(ncols)]
                if all(math.isfinite(vals[i]) for i in range(fcols)):
                    rows.append(vals)
            except Exception:
                continue
    return np.asarray(rows, dtype=np.float64) if rows else np.zeros((0, ncols), dtype=np.float64)


def _stride_indices(n: int, max_pts: int = 320) -> np.ndarray:
    if n <= max_pts:
        return np.arange(n, dtype=int)
    idx = np.unique(np.concatenate([np.arange(0, n, max(1, n // max_pts)), [n - 1]]))
    return idx


def sync_suite1() -> bool:
    src = CAMP_DATA / "suite1_gpu_scaling.json"
    if not src.exists():
        return False
    raw = json.loads(src.read_text())
    runs = raw.get("runs", [])

    ref_rate = None
    for r in runs:
        if r.get("mode") == "wu_most_std" and r.get("np") == 100_000 and r.get("ngpu") == 8:
            if r.get("particle_steps_per_s"):
                ref_rate = float(r["particle_steps_per_s"])
                break
    if ref_rate is None:
        rates = [float(r["particle_steps_per_s"]) for r in runs if r.get("particle_steps_per_s")]
        ref_rate = min(rates) if rates else 1.0

    sanitized_runs = []
    for r in runs:
        rate = r.get("particle_steps_per_s")
        sanitized_runs.append({
            "kind": r.get("kind"),
            "mode": r.get("mode"),
            "n_ranks": r.get("ngpu"),
            "n_particles": r.get("np"),
            "n_blocks": r.get("nmb"),
            "cycles": r.get("cycles"),
            "completed": r.get("completed"),
            "speedup": r.get("speedup"),
            "parallel_efficiency": r.get("parallel_efficiency"),
            "weak_efficiency": r.get("weak_efficiency"),
            "scaled_speedup": r.get("scaled_speedup"),
            "rel_particle_throughput": (float(rate) / ref_rate) if rate else None,
            "rel_step_cost": (ref_rate / float(rate)) if (rate and float(rate) > 0) else None,
        })

    parity_raw = raw.get("mpi_parity", {})
    parity_clean = {}
    for k, v in parity_raw.items():
        if not isinstance(v, dict) or not v.get("valid"):
            continue
        parity_clean[k] = {
            "n_common_steps": v.get("n_common_steps"),
            "max_rel_diff_sum_m": v.get("max_rel_diff_sum_m"),
            "max_rel_diff_sum_mW": v.get("max_rel_diff_sum_mW"),
            "max_rel_diff_int_E": v.get("max_rel_diff_int_E"),
            "max_rel_diff_alpha_probe": v.get("max_rel_diff_alpha_probe"),
            "rank8_conservation_rel_defect": v.get("g8_conservation_identity_rel_defect"),
            "max_traj_pos_diff": v.get("max_traj_pos_diff"),
            "max_traj_mom_diff": v.get("max_traj_mom_diff"),
            "max_snap_pos_diff": v.get("max_snap_pos_diff"),
        }

    write_json(PAPER1_DATA / "scaling_summary.json", {
        "runs": sanitized_runs,
        "mpi_parity": parity_clean,
    })
    return True


def sync_suite2() -> bool:
    src = CAMP_DATA / "suite2_wu_most_repro.json"
    if not src.exists():
        return False
    raw = json.loads(src.read_text())
    abl_src = CAMP_DATA / "suite2_var_ablation.json"
    abl = json.loads(abl_src.read_text()) if abl_src.exists() else {"pairs": raw.get("ablation_pairs", [])}
    wm_ref = json.loads(WM_REF_JSON.read_text()) if WM_REF_JSON.exists() else {}

    drop_keys = {"wall_s", "ngpu", "slurm_job", "gpu_node", "node", "elapsed_s"}
    clean_runs = [{k: v for k, v in r.items() if k not in drop_keys} for r in raw.get("runs", [])]

    write_json(PAPER1_DATA / "wu_most_summary.json", {
        "runs": clean_runs,
        "time_series": raw.get("time_series", {}),
        "ablation_pairs": abl.get("pairs", []),
        "reference": wm_ref,
    })
    return True


def sync_suite3() -> bool:
    src = CAMP_DATA / "suite3_sidm_3d.json"
    if not src.exists():
        return False
    raw = json.loads(src.read_text())
    clean_runs = []
    for r in raw.get("runs", []):
        cr = {k: v for k, v in r.items() if k not in ("wall_s",)}
        clean_runs.append(cr)
    write_json(PAPER1_DATA / "sidm_3d_summary.json", {
        "runs": clean_runs,
        "time_series": raw.get("time_series", {}),
    })
    return True


def _rasterize_maxwell_slice(bin_path: Path, half_width: float = 8.0, npix: int = 360):
    """Rasterize equatorial x3=0 Maxwell Ex, Ey, Ez onto a uniform grid."""
    import bin_convert

    fd = bin_convert.read_binary(str(bin_path))
    coords = np.linspace(-half_width, half_width, npix)
    ex_c = np.zeros((npix, npix), dtype=np.float64)
    ey_c = np.zeros((npix, npix), dtype=np.float64)
    ez_c = np.zeros((npix, npix), dtype=np.float64)

    geoms = fd["mb_geometry"]
    order = np.argsort([-(g[1] - g[0]) for g in geoms])
    for b in order:
        xmin, xmax, ymin, ymax = geoms[b][0], geoms[b][1], geoms[b][2], geoms[b][3]
        if xmax < -half_width or xmin > half_width or ymax < -half_width or ymin > half_width:
            continue
        bx = fd["mb_data"]["maxwell_Ex"][b][0]
        by = fd["mb_data"]["maxwell_Ey"][b][0]
        bz = fd["mb_data"]["maxwell_Ez"][b][0]
        ny_b, nx_b = bx.shape
        dx1 = (xmax - xmin) / nx_b
        dx2 = (ymax - ymin) / ny_b
        x1i = xmin + 0.5 * dx1
        x2i = ymin + 0.5 * dx2
        ix = np.where((coords >= xmin) & (coords <= xmax))[0]
        iy = np.where((coords >= ymin) & (coords <= ymax))[0]
        if len(ix) == 0 or len(iy) == 0:
            continue
        ii = np.clip(np.round((coords[ix] - x1i) / dx1).astype(int), 0, nx_b - 1)
        jj = np.clip(np.round((coords[iy] - x2i) / dx2).astype(int), 0, ny_b - 1)
        ex_c[np.ix_(iy, ix)] = bx[np.ix_(jj, ii)]
        ey_c[np.ix_(iy, ix)] = by[np.ix_(jj, ii)]
        ez_c[np.ix_(iy, ix)] = bz[np.ix_(jj, ii)]

    xx, yy = np.meshgrid(coords, coords)
    rr2 = xx * xx + yy * yy
    emag = np.sqrt(ex_c * ex_c + ey_c * ey_c + ez_c * ez_c)
    r2_emag = rr2 * emag
    u_e = (ex_c * ex_c + ey_c * ey_c + ez_c * ez_c) / (8.0 * np.pi)
    return float(fd["time"]), r2_emag.astype(np.float32), u_e.astype(np.float32)


def _rasterize_scalar_slice(bin_path: Path, var_name: str, half_width: float = 8.0, npix: int = 360):
    """Rasterize a single scalar equatorial x3=0 variable onto a uniform grid."""
    import bin_convert

    fd = bin_convert.read_binary(str(bin_path))
    coords = np.linspace(-half_width, half_width, npix)
    canvas = np.full((npix, npix), 1.0e-8, dtype=np.float64)

    geoms = fd["mb_geometry"]
    arrs = fd["mb_data"][var_name]
    order = np.argsort([-(g[1] - g[0]) for g in geoms])
    for b in order:
        xmin, xmax, ymin, ymax = geoms[b][0], geoms[b][1], geoms[b][2], geoms[b][3]
        if xmax < -half_width or xmin > half_width or ymax < -half_width or ymin > half_width:
            continue
        blk = arrs[b][0]
        ny_b, nx_b = blk.shape
        dx1 = (xmax - xmin) / nx_b
        dx2 = (ymax - ymin) / ny_b
        x1i = xmin + 0.5 * dx1
        x2i = ymin + 0.5 * dx2
        ix = np.where((coords >= xmin) & (coords <= xmax))[0]
        iy = np.where((coords >= ymin) & (coords <= ymax))[0]
        if len(ix) == 0 or len(iy) == 0:
            continue
        ii = np.clip(np.round((coords[ix] - x1i) / dx1).astype(int), 0, nx_b - 1)
        jj = np.clip(np.round((coords[iy] - x2i) / dx2).astype(int), 0, ny_b - 1)
        canvas[np.ix_(iy, ix)] = blk[np.ix_(jj, ii)]
    return float(fd["time"]), canvas.astype(np.float32)


def sync_baseline_emv_portable() -> bool:
    """Export portable time series for baseline extremal runs so Paper 2 needs zero scratch paths."""
    if not BASE_EXT_ROOT.exists():
        return False
    target_runs = [
        "R1_coarse", "A4_q095", "R3_fine", "R4_np_high", "G1_mixed_slicing",
        "A0_q000", "A1_q050", "A2_q075", "A3_q090", "A5_q098", "A6_q0995",
        "A7_q100_mp", "A8_q100_boost",
        "B2_q103_shed", "B2_q110_shed", "B2_q120_shed", "B2_q140_disp",
    ]
    ext_ts = {}
    hem_ts = {}
    for nm in target_runs:
        rdir = BASE_EXT_ROOT / nm
        if not rdir.exists():
            continue
        arr = _read_table(rdir / f"{nm}.extremal.hst", 20, finite_cols=20)
        if len(arr) > 0:
            idx = _stride_indices(len(arr), 260)
            q_em = arr[:, 8]
            q0 = max(abs(q_em[0]), 1e-30)
            dq_rel = np.abs(q_em - q_em[0]) / q0 if abs(q_em[0]) > 1e-15 else np.zeros_like(q_em)
            ext_ts[nm] = {
                "time": arr[idx, 1].tolist(),
                "E_B": arr[idx, 10].tolist(),
                "rms_divE": arr[idx, 13].tolist(),
                "max_divB": arr[idx, 14].tolist(),
                "rms_H": arr[idx, 15].tolist(),
                "alpha_min": arr[idx, 18].tolist(),
                "rel_dQ_em": dq_rel[idx].tolist(),
            }
        hem = _read_table(rdir / f"{nm}.horizon_em_0.txt", 18, finite_cols=18)
        if len(hem) > 0:
            idx = _stride_indices(len(hem), 240)
            hem_ts[nm] = {
                "time": hem[idx, 1].tolist(),
                "R_areal": hem[idx, 3].tolist(),
                "M_irr": hem[idx, 4].tolist(),
                "Q_AH": hem[idx, 5].tolist(),
                "M_CR": hem[idx, 8].tolist(),
                "chi_Q": hem[idx, 9].tolist(),
                "chi_S": hem[idx, 10].tolist(),
                "chi_KN": hem[idx, 11].tolist(),
                "eps_ext": hem[idx, 12].tolist(),
                "alpha_mean": hem[idx, 13].tolist(),
                "alpha_min": hem[idx, 14].tolist(),
                "meanradius": hem[idx, 15].tolist(),
            }

    write_json(PAPER2_DATA / "baseline_ts.json", {
        "extremal_ts": ext_ts,
        "horizon_ts": hem_ts,
    })
    return True


def sync_suite4() -> bool:
    src = CAMP_DATA / "suite4_dec_gpg_extremal.json"
    if not src.exists():
        return False
    raw = json.loads(src.read_text())
    drop_keys = {"wall_s", "ngpu", "slurm_job", "gpu_node", "node", "elapsed_s"}
    runs = [{k: v for k, v in r.items() if k not in drop_keys} for r in raw.get("runs", [])]

    s4_dir = RUNS_ROOT / "suite4_dec_gpg"
    ext_ts = {}
    maxwell_ts = {}
    horizon_ts = {}
    waveform_ts = {}

    for r in runs:
        nm = r.get("name", "")
        rdir = s4_dir / nm

        # Full clean .extremal.hst (check cols 0..19 only so non-AH runs keep all rows;
        # cut off any trailing blowup rows where rms_H > 1e2 or alpha_min outside [-1, 2])
        ext = _read_table(rdir / f"{nm}.extremal.hst", 20, finite_cols=20)
        if len(ext) > 0:
            ok_mask = (ext[:, 15] < 1.0e2) & (ext[:, 18] > -1.0) & (ext[:, 18] < 2.0)
            bad_idx = np.where(~ok_mask)[0]
            if len(bad_idx) > 0:
                ext = ext[: bad_idx[0]]
            if len(ext) > 0:
                idx = _stride_indices(len(ext), 280)
                q_em = ext[:, 8]
                q0 = max(abs(q_em[0]), 1e-30)
                dq_rel = np.abs(q_em - q_em[0]) / q0 if abs(q_em[0]) > 1e-15 else np.zeros_like(q_em)
                ext_ts[nm] = {
                    "time": ext[idx, 1].tolist(),
                    "Q_em": q_em[idx].tolist(),
                    "rel_dQ_em": dq_rel[idx].tolist(),
                    "E_E": ext[idx, 9].tolist(),
                    "E_B": ext[idx, 10].tolist(),
                    "max_divE": ext[idx, 12].tolist(),
                    "rms_divE": ext[idx, 13].tolist(),
                    "max_divB": ext[idx, 14].tolist(),
                    "rms_H": ext[idx, 15].tolist(),
                    "alpha_min": ext[idx, 18].tolist(),
                }

        # .maxwell.hst for D_ablation, R_convergence, L7..L9, B2, C2
        mx = _read_table(rdir / f"{nm}.maxwell.hst", 12, finite_cols=12)
        if len(mx) > 0:
            # Cut off any nonphysical blowup
            ok_m = (mx[:, 5] < 1.0e4) & (mx[:, 6] < 1.0e4)
            bad_m = np.where(~ok_m)[0]
            if len(bad_m) > 0:
                mx = mx[: bad_m[0]]
            if len(mx) > 0:
                idx = _stride_indices(len(mx), 280)
                q_tot = mx[:, 11]
                q0 = max(abs(q_tot[0]), 1e-30)
                dq_tot = np.abs(q_tot - q_tot[0]) / q0 if abs(q_tot[0]) > 1e-15 else np.zeros_like(q_tot)
                maxwell_ts[nm] = {
                    "time": mx[idx, 0].tolist(),
                    "max_divE": mx[idx, 4].tolist(),
                    "rms_divE": mx[idx, 5].tolist(),
                    "max_divB": mx[idx, 6].tolist(),
                    "rms_divB": mx[idx, 7].tolist(),
                    "rel_dQ_tot": dq_tot[idx].tolist(),
                }

        # .horizon_em_0.txt
        hem = _read_table(rdir / f"{nm}.horizon_em_0.txt", 18, finite_cols=18)
        if len(hem) > 0:
            # Keep finite physical horizon rows
            ok_h = (hem[:, 3] > 0.0) & (hem[:, 3] < 20.0) & (hem[:, 8] > 0.0) & (hem[:, 8] < 20.0)
            bad_h = np.where(~ok_h)[0]
            if len(bad_h) > 0:
                hem = hem[: bad_h[0]]
            if len(hem) > 0:
                idx = _stride_indices(len(hem), 260)
                horizon_ts[nm] = {
                    "time": hem[idx, 1].tolist(),
                    "R_areal": hem[idx, 3].tolist(),
                    "M_irr": hem[idx, 4].tolist(),
                    "Q_AH": hem[idx, 5].tolist(),
                    "M_CR": hem[idx, 8].tolist(),
                    "chi_Q": hem[idx, 9].tolist(),
                    "chi_S": hem[idx, 10].tolist(),
                    "chi_KN": hem[idx, 11].tolist(),
                    "eps_ext": hem[idx, 12].tolist(),
                    "alpha_mean": hem[idx, 13].tolist(),
                    "alpha_min": hem[idx, 14].tolist(),
                    "meanradius": hem[idx, 15].tolist(),
                }

        # waveforms
        wf = _read_table(rdir / "waveforms" / "rpsi4_real_0020.txt", 5, finite_cols=5)
        if len(wf) > 0:
            idx = _stride_indices(len(wf), 350)
            waveform_ts[nm] = {
                "time": wf[idx, 0].tolist(),
                "re_psi4_20": wf[idx, 3].tolist(),
            }

    payload = {
        "runs": runs,
        "time_series": ext_ts,
        "maxwell_ts": maxwell_ts,
        "horizon_ts": horizon_ts,
        "waveform_ts": waveform_ts,
    }
    write_json(PAPER1_DATA / "dec_gpg_3d_summary.json", payload)
    write_json(PAPER2_DATA / "dec_gpg_summary.json", payload)

    # Pre-rasterize portable 2D equatorial slices for Paper 2 Figure 4 (zero scratch paths in paper scripts!)
    half_w = 8.0
    npix = 360
    coords = np.linspace(-half_w, half_w, npix).astype(np.float32)
    npz_dict = {"coords": coords, "half_width": np.array(half_w, dtype=np.float32)}

    # Suite 4 DEC+GPG B2_dec_q115_shed equatorial slices (t = 0, 5, 10, 20 M)
    b2_dec_dir = s4_dir / "B2_dec_q115_shed" / "bin"
    dec_tags = ["00000", "00001", "00002", "00004"]
    dec_times, dec_r2e, dec_ue = [], [], []
    for tag in dec_tags:
        bp = b2_dec_dir / f"B2_dec_q115_shed.maxwell.{tag}.bin"
        if bp.exists():
            tv, r2e, ue = _rasterize_maxwell_slice(bp, half_width=half_w, npix=npix)
            dec_times.append(tv)
            dec_r2e.append(r2e)
            dec_ue.append(ue)
    if dec_times:
        npz_dict["dec_times"] = np.asarray(dec_times, dtype=np.float32)
        npz_dict["dec_r2E"] = np.stack(dec_r2e, axis=0)
        npz_dict["dec_uE"] = np.stack(dec_ue, axis=0)

    # Also rasterize baseline B2_q110_shed tmunu_E slices as backup/portable copy
    b2_base_dir = BASE_EXT_ROOT / "B2_q110_shed" / "bin"
    base_tags = ["00000", "00001", "00002", "00004"]
    base_times, base_tmunu = [], []
    for tag in base_tags:
        bp = b2_base_dir / f"B2_q110_shed.tmunu.{tag}.bin"
        if bp.exists():
            tv, img = _rasterize_scalar_slice(bp, "tmunu_E", half_width=half_w, npix=npix)
            base_times.append(tv)
            base_tmunu.append(img)
    if base_times:
        npz_dict["base_times"] = np.asarray(base_times, dtype=np.float32)
        npz_dict["base_tmunu_E"] = np.stack(base_tmunu, axis=0)

    npz_path = PAPER2_DATA / "b2_slices.npz"
    np.savez_compressed(npz_path, **npz_dict)
    print(f"Synced -> {npz_path} (keys={list(npz_dict.keys())})")

    sync_baseline_emv_portable()
    return True


def sync_suite5() -> bool:
    src = CAMP_DATA / "suite5_emri_variational.json"
    if not src.exists():
        return False
    raw = json.loads(src.read_text())
    drop_keys = {"wall_s", "ngpu", "slurm_job", "gpu_node", "node", "elapsed_s"}
    clean_runs = [{k: v for k, v in r.items() if k not in drop_keys} for r in raw.get("runs", [])]

    write_json(PAPER1_DATA / "emri_3d_summary.json", {
        "runs": clean_runs,
        "time_series": raw.get("time_series", {}),
        "waveforms": raw.get("waveforms", {}),
    })
    return True


def main() -> None:
    results = {
        "suite1": sync_suite1(),
        "suite2": sync_suite2(),
        "suite3": sync_suite3(),
        "suite4": sync_suite4(),
        "suite5": sync_suite5(),
    }
    print("Sync status:", json.dumps(results))


if __name__ == "__main__":
    main()
