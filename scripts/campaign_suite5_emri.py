#!/usr/bin/env python3
"""Suite 5: 3D Covariant Variational EMRI Back-Reaction & Inspiral Accuracy Campaign
across 8x NVIDIA B200 GPUs on gb211.

Generates 8 parallel full-3+1 NR Schwarzschild EMRI (q = 10^-3, R0 = 6.25 M) runs
using emri_1000to1/gen_emri_run.py + post-injection of the new variational ITD,
Picard-GLRK, C^4 puncture/split-metric subtraction, regular-field KO, and Z4c subcell
options, paired with matched q = 0 pure-vacuum twins for exact Psi4 subtraction:
  1. E_var_itd_punc_z4c:  Variational B-spline ITD + Picard-GLRK + C^4 puncture + punc_ko_regular_only (Z4c)
  2. E_var_itd_punc_bssn: Variational B-spline ITD + Picard-GLRK + C^4 puncture + punc_ko_regular_only (BSSN)
  3. E_var_itd_nopunc_z4c: Variational B-spline ITD + Picard-GLRK without puncture subtraction (Z4c ablation)
  4. E_var_sph_z4c:       Spherical-Gaussian variational GR-PIC (variational_pic=true, Z4c reference)
  5. E_var_sph_bssn:      Spherical-Gaussian variational GR-PIC (variational_pic=true, BSSN reference)
  6. E_std_lagged_z4c:    Standard non-variational lagged/rigid-filter NRPIC (wu_most_std ablation, Z4c)
  7. E_vac_twin_z4c:      Matched q = 0 pure-vacuum twin (Z4c)
  8. E_vac_twin_bssn:     Matched q = 0 pure-vacuum twin (BSSN)

Harvests:
  - campaigns/data/suite5_emri_variational.json & .csv
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

THIS_DIR = Path(__file__).resolve().parent
REPO = THIS_DIR.parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))
sys.path.insert(0, str(REPO / "emri_1000to1"))

import numpy as np  # noqa: E402
from campaign_lib import (  # noqa: E402
    DATA_DIR,
    EXE_B200,
    MANIFESTS_DIR,
    MPIRUN_B200,
    RUNS_ROOT,
    SBATCH_DIR,
    parse_athena_log,
    parse_horizon_summary,
    parse_nrpic_hst,
    parse_numeric_table,
    write_json_and_csv,
)
from pn_2sf_reference import EMRIReferenceModel  # noqa: E402

SUITE_DIR = RUNS_ROOT / "suite5_emri"
GEN_EMRI = REPO / "emri_1000to1" / "gen_emri_run.py"
ANALYZE_EMRI = REPO / "emri_1000to1" / "analyze_emri_gw.py"
PYTHON_BIN = Path("/home/schmidt/ssci-haiyangw/venvs/viz/bin/python3")


def build_suite5_configs(tlim: float = 150.0, p_level: int = 6) -> list[dict]:
    return [
        {
            "name": "E1_var_itd_punc_z4c",
            "mode": "var_itd_punc",
            "formulation": "z4c",
            "q": 1.0e-3,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": "E7_vac_twin_z4c",
        },
        {
            "name": "E2_var_itd_punc_bssn",
            "mode": "var_itd_punc",
            "formulation": "bssn",
            "q": 1.0e-3,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": "E8_vac_twin_bssn",
        },
        {
            "name": "E3_var_itd_nopunc_z4c",
            "mode": "var_itd_nopunc",
            "formulation": "z4c",
            "q": 1.0e-3,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": "E7_vac_twin_z4c",
        },
        {
            "name": "E4_var_sph_z4c",
            "mode": "var_sph",
            "formulation": "z4c",
            "q": 1.0e-3,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": "E7_vac_twin_z4c",
        },
        {
            "name": "E5_var_sph_bssn",
            "mode": "var_sph",
            "formulation": "bssn",
            "q": 1.0e-3,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": "E8_vac_twin_bssn",
        },
        {
            "name": "E6_std_lagged_z4c",
            "mode": "wu_most_std",
            "formulation": "z4c",
            "q": 1.0e-3,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": "E7_vac_twin_z4c",
        },
        {
            "name": "E7_vac_twin_z4c",
            "mode": "vacuum",
            "formulation": "z4c",
            "q": 0.0,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": None,
        },
        {
            "name": "E8_vac_twin_bssn",
            "mode": "vacuum",
            "formulation": "bssn",
            "q": 0.0,
            "p_level": p_level,
            "tlim": tlim,
            "vac_twin": None,
        },
    ]


def _set_section_keys(txt: str, section: str, updates: dict[str, str]) -> str:
    import re
    hdr = f"<{section}>\n"
    i0 = txt.find(hdr)
    if i0 < 0:
        return txt
    body_start = i0 + len(hdr)
    m_next = re.search(r"\n<[a-zA-Z0-9_]+>", txt[body_start:])
    body_end = body_start + m_next.start() if m_next else len(txt)
    body = txt[body_start:body_end]
    for k, v in updates.items():
        pat = re.compile(rf"^{re.escape(k)}\s*=.*$", re.MULTILINE)
        if pat.search(body):
            body = pat.sub(f"{k:<24s}= {v}", body)
        else:
            body = f"{k:<24s}= {v}\n" + body
    return txt[:body_start] + body + txt[body_end:]


def patch_emri_deck(ath_path: Path, cfg: dict) -> None:
    """Inject formulation & variational ITD / C^4 puncture / regular-KO keys into generated .athinput."""
    txt = ath_path.read_text()
    mode = cfg["mode"]

    if mode == "var_itd_punc":
        txt = _set_section_keys(txt, "z4c", {"punc_ko_regular_only": "true"})
        txt = _set_section_keys(
            txt,
            "particles",
            {
                "pusher": "midpoint",
                "variational_pic": "false",
                "variational_itd": "true",
                "interp": "bspline_itd_pcs",
                "deposit_shape": "pcs",
                "nfilter": "0",
                "source_density": "true",
                "source_stage_lagrangian": "true",
                "picard_glrk": "true",
                "picard_sweeps": "3",
                "emri_puncture": "true",
                "emri_effective_source": "true",
                "emri_r_in": "0.8",
                "emri_r_out": "2.8",
                "emri_r_soft": "0.12",
            },
        )

    elif mode == "var_itd_nopunc":
        txt = _set_section_keys(
            txt,
            "particles",
            {
                "pusher": "midpoint",
                "variational_pic": "false",
                "variational_itd": "true",
                "interp": "bspline_itd_pcs",
                "deposit_shape": "pcs",
                "nfilter": "0",
                "source_density": "true",
                "source_stage_lagrangian": "true",
                "picard_glrk": "true",
                "picard_sweeps": "3",
                "emri_puncture": "false",
            },
        )

    elif mode == "wu_most_std":
        # Non-variational lagged/frozen-stage rigid-filter baseline (exposes Bugs 10a/10b!)
        txt = _set_section_keys(
            txt,
            "particles",
            {
                "pusher": "midpoint",
                "variational_pic": "false",
                "variational_itd": "false",
                "interp": "hermite",
                "deposit_shape": "tsc",
                "nfilter": "6",
                "source_density": "true",
                "source_stage_lagrangian": "false",
            },
        )

    ath_path.write_text(txt)


def generate_suite5(tlim: float = 150.0, p_level: int = 6) -> Path:
    SUITE_DIR.mkdir(parents=True, exist_ok=True)
    SBATCH_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    cfgs = build_suite5_configs(tlim=tlim, p_level=p_level)
    par_cmds: list[str] = []

    for idx, c in enumerate(cfgs):
        nm = c["name"]
        cmd = [
            str(PYTHON_BIN),
            str(GEN_EMRI),
            "--name", nm,
            "--out-root", str(SUITE_DIR),
            "--R0", "6.25",
            "--q", "1.0e-3",
            "--tlim", str(c["tlim"]),
            "--domain-half", "512.0",
            "--base-nx", "128",
            "--mb-nx", "16",
            "--max-nmb-per-rank", "2800",
            "--bh-level", "7",
            "--p-level", str(c["p_level"]),
            "--cfl", "0.35",
            "--ssl",
            "--wave-zone-boost",
            "--clump-momentum",
            "--source-mode", "stage_lagrangian",
            "--no-filter-metric-conservative",
            "--filter-densitized",
            "--id-residual", "code",
            "--id-puncture-radius", "1.5",
            "--id-tol", "1.0e-8",
            "--id-vector-tol", "1.0e-5",
            "--variational-pic",
        ]
        if c["formulation"] == "bssn":
            cmd.append("--bssn")
        if c["mode"] == "vacuum":
            cmd.append("--vacuum-twin")
        subprocess.run(cmd, check=True)
        rdir = SUITE_DIR / nm
        ath = rdir / f"{nm}.athinput"
        if not ath.exists():
            matches = list(rdir.glob("*.athinput"))
            if matches:
                ath = matches[0]
        patch_emri_deck(ath, c)
        (rdir / "suite5_config.json").write_text(json.dumps(c, indent=2))

        gid = idx % 8
        par_cmds.append(
            f'( if [[ ! -f "{rdir}/.done" ]]; then '
            f'echo "[GPU {gid}] Starting {nm}"; '
            f'SINGLE_GPU_ID={gid} "{MPIRUN_B200}" 1 "{rdir}" "{EXE_B200}" -i "{ath}" && touch "{rdir}/.done"; '
            f'fi ) &'
        )
    par_cmds.append("wait")

    sbatch_path = SBATCH_DIR / "suite5_emri_variational.sbatch"
    log_path = SUITE_DIR / "slurm_suite5_%j.log"
    sbatch_path.write_text(
        f"""#!/usr/bin/env bash
#SBATCH --job-name=var_s5_emri
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=8
#SBATCH --mem=512G
#SBATCH --gres=gpu:8
#SBATCH --time=03:00:00
#SBATCH --output={log_path}
#SBATCH --error={log_path}

set -euo pipefail
echo "=== Suite 5 3D Covariant Variational EMRI started on $(hostname -s) job=${{SLURM_JOB_ID}} ==="

{chr(10).join(par_cmds)}

echo "=== Suite 5 ALL RUNS COMPLETED ==="
"""
    )
    (MANIFESTS_DIR / "suite5_emri_manifest.json").write_text(json.dumps(cfgs, indent=2))
    print(f"Generated {len(cfgs)} Suite 5 EMRI configs -> {sbatch_path}")
    return sbatch_path


def harvest_suite5() -> None:
    cfgs = build_suite5_configs()
    ref = EMRIReferenceModel()
    rows: list[dict] = []
    time_series: dict[str, dict] = {}
    waveforms: dict[str, dict] = {}

    for c in cfgs:
        nm = c["name"]
        rdir = SUITE_DIR / nm
        if not rdir.exists():
            continue
        log_info = parse_athena_log(rdir / "stdout.log")
        rec: dict = {
            "name": nm,
            "mode": c["mode"],
            "formulation": c["formulation"],
            "q": c["q"],
            "completed": log_info["completed"],
            "wall_s": log_info.get("wall_s"),
            "final_time": log_info.get("final_time"),
        }

        # Find basename from run_meta.json or *.traj.bin
        tfiles = list(rdir.glob("*.traj.bin"))
        base = tfiles[0].name[: -len(".traj.bin")] if tfiles else nm

        # Parse Z4c constraint norms (.z4c.user.hst has C-norm2, H-norm2, M-norm2, Z-norm2, Theta-norm)
        zhst_p = rdir / f"{nm}.z4c.user.hst"
        if not zhst_p.exists():
            cands_z = list(rdir.glob("*.z4c.user.hst"))
            if cands_z:
                zhst_p = cands_z[0]
        if zhst_p.exists():
            zcols, zarr = parse_numeric_table(zhst_p)
            if zarr.size > 0:
                zarr = zarr[np.all(np.isfinite(zarr), axis=1)]
            if zarr.size > 0:
                zmap = {k: i for i, k in enumerate(zcols)}
                if "H-norm2" in zmap:
                    rec["norm_H_init"] = float(zarr[0, zmap["H-norm2"]])
                    rec["norm_H_end"] = float(zarr[-1, zmap["H-norm2"]])
                if "M-norm2" in zmap:
                    rec["norm_M_init"] = float(zarr[0, zmap["M-norm2"]])
                    rec["norm_M_end"] = float(zarr[-1, zmap["M-norm2"]])
                if "C-norm2" in zmap:
                    rec["norm_C_end"] = float(zarr[-1, zmap["C-norm2"]])
                if "Theta-norm" in zmap:
                    rec["norm_Theta_end"] = float(zarr[-1, zmap["Theta-norm"]])
                zstride = max(1, len(zarr) // 300)
                time_series.setdefault(nm, {}).update(
                    {
                        "z4c_time": zarr[::zstride, 0].tolist(),
                        "norm_H": zarr[::zstride, zmap.get("H-norm2", 3)].tolist(),
                        "norm_M": zarr[::zstride, zmap.get("M-norm2", 4)].tolist(),
                        "norm_Theta": zarr[::zstride, zmap.get("Theta-norm", 9)].tolist(),
                    }
                )

        # Parse NRPIC deposit conservation defect
        nhst = parse_nrpic_hst(rdir / f"{nm}.nrpic.hst")
        if nhst and "int_E" in nhst and "sum_mW" in nhst and len(nhst["time"]) > 0:
            rec["max_deposit_rel_defect"] = float(
                np.max(
                    np.abs(nhst["int_E"] - nhst["sum_mW"])
                    / np.maximum(np.abs(nhst["sum_mW"]), 1.0e-30)
                )
            )
            if "push_maxit" in nhst:
                rec["push_maxit"] = int(np.max(nhst["push_maxit"]))

        # Parse FastFlow SMBH apparent horizon summary
        ah0 = parse_horizon_summary(rdir, nm, 0)
        if ah0 and "M_chr" in ah0 and len(ah0["M_chr"]) > 0:
            m0_ah = float(ah0["M_chr"][0])
            mend_ah = float(ah0["M_chr"][-1])
            rec["M_AH_init"] = m0_ah
            rec["M_AH_end"] = mend_ah
            rec["max_rel_dM_AH"] = float(np.max(np.abs(ah0["M_chr"] - m0_ah)) / max(m0_ah, 1.0e-30))

        # Parse particle trajectory & compute orbital angular momentum decay dLz/dt vs 1SF
        if tfiles and c["q"] > 0.0:
            raw_b = tfiles[0].read_bytes()
            n_rec = len(raw_b) // 64
            traj = np.frombuffer(raw_b[: n_rec * 64], dtype="<f8").reshape(-1, 8)
            if len(traj) > 0:
                traj = traj[np.all(np.isfinite(traj), axis=1)]
            if len(traj) > 10:
                t = traj[:, 0]
                x, y = traj[:, 2], traj[:, 3]
                ux, uy = traj[:, 5], traj[:, 6]
                r_iso = np.sqrt(x * x + y * y)
                phi = np.unwrap(np.arctan2(y, x))
                Lz = x * uy - y * ux

                # Steady post-SSL window [65 M, t_end]
                mask = t >= min(65.0, 0.5 * float(t[-1]))
                if np.sum(mask) >= 8:
                    tw = t[mask]
                    lzw = Lz[mask]
                    phiw = phi[mask]
                    omega_mean = float(np.polyfit(tw, phiw, 1)[0])
                    r_omega = (1.0 + c["q"]) ** (1.0 / 3.0) / max(omega_mean ** (2.0 / 3.0), 1.0e-12)
                    dlz_dt = float(np.polyfit(tw, lzw, 1)[0])
                    dlnJ_1sf = float(ref.dlnJ_dt_1sf(r_omega, c["q"])) if hasattr(ref, "dlnJ_dt_1sf") else (
                        float(ref.initial_dr_dt(R0=r_omega, q=c["q"], model="1SF"))
                        * float(np.mean(lzw))
                        * (r_omega - 6.0)
                        / (2.0 * r_omega * max(r_omega - 3.0, 0.1) * float(np.mean(lzw)))
                    )
                    dlz_dt_1sf = dlnJ_1sf * float(np.mean(lzw))
                    rec["t_traj_end"] = float(t[-1])
                    rec["R_omega_mean"] = float(r_omega)
                    rec["Lz_init"] = float(Lz[0])
                    rec["Lz_end"] = float(Lz[-1])
                    rec["dLz_dt_num"] = dlz_dt
                    rec["dLz_dt_1sf"] = dlz_dt_1sf
                    rec["dLz_dt_over_1sf"] = dlz_dt / dlz_dt_1sf if abs(dlz_dt_1sf) > 1.0e-30 else None

                stride = max(1, len(t) // 300)
                time_series.setdefault(nm, {}).update(
                    {
                        "time": t[::stride].tolist(),
                        "r_iso": r_iso[::stride].tolist(),
                        "Lz": Lz[::stride].tolist(),
                        "phi": phi[::stride].tolist(),
                    }
                )

        # Direct rPsi4_22 waveform capture (col 5 = l=2, m=2 in rpsi4_{real,imag}_0038.txt)
        wf_dir = rdir / "waveforms"
        re38 = wf_dir / "rpsi4_real_0038.txt"
        im38 = wf_dir / "rpsi4_imag_0038.txt"
        if re38.exists() and im38.exists():
            _, wre = parse_numeric_table(re38)
            _, wim = parse_numeric_table(im38)
            if wre.size > 0 and wim.size > 0 and wre.shape[1] >= 6 and wim.shape[1] >= 6:
                n_w = min(len(wre), len(wim))
                wre = wre[:n_w]
                wim = wim[:n_w]
                wstride = max(1, n_w // 300)
                wf_entry: dict = {
                    "r_ext": 38.0,
                    "time": wre[::wstride, 0].tolist(),
                    "re_22": wre[::wstride, 5].tolist(),
                    "im_22": wim[::wstride, 5].tolist(),
                }
                if c.get("vac_twin"):
                    v_re38 = SUITE_DIR / c["vac_twin"] / "waveforms" / "rpsi4_real_0038.txt"
                    v_im38 = SUITE_DIR / c["vac_twin"] / "waveforms" / "rpsi4_imag_0038.txt"
                    if v_re38.exists() and v_im38.exists():
                        _, vwre = parse_numeric_table(v_re38)
                        _, vwim = parse_numeric_table(v_im38)
                        if vwre.size > 0 and vwim.size > 0 and vwre.shape[1] >= 6:
                            re_sub = wre[:, 5] - np.interp(wre[:, 0], vwre[:, 0], vwre[:, 5])
                            im_sub = wim[:, 5] - np.interp(wim[:, 0], vwim[:, 0], vwim[:, 5])
                            wf_entry["re_22_vacsub"] = re_sub[::wstride].tolist()
                            wf_entry["im_22_vacsub"] = im_sub[::wstride].tolist()
                waveforms[nm] = wf_entry

        # Invoke analyze_emri_gw.py (--run-dir, --fig-dir, --fig-prefix, --vac-dir) -> analysis_summary.json
        if wf_dir.exists() and any(wf_dir.iterdir()) and c["q"] > 0.0:
            vac_dir = SUITE_DIR / c["vac_twin"] if c.get("vac_twin") else None
            gw_json = rdir / "analysis_summary.json"
            cmd = [
                str(PYTHON_BIN),
                str(ANALYZE_EMRI),
                "--run-dir",
                str(rdir),
                "--fig-dir",
                str(rdir),
                "--fig-prefix",
                nm,
            ]
            if vac_dir and vac_dir.exists():
                cmd += ["--vac-dir", str(vac_dir)]
            res_gw = subprocess.run(cmd, capture_output=True, text=True)
            if res_gw.returncode == 0 and gw_json.exists():
                try:
                    gws = json.loads(gw_json.read_text())
                    for gk in (
                        "vac_subtracted",
                        "e_Omega",
                        "e_nr",
                        "abs_rPsi4_22_NR",
                        "abs_rPsi4_22_1SF",
                        "F_E_NR",
                        "F_E_1SF",
                        "F_E_2SF",
                        "F_J_NR",
                        "dphi22_end_1SF",
                        "dphi22_end_2SF",
                        "max_x_BH",
                    ):
                        if gk in gws:
                            val = gws[gk]
                            if isinstance(val, float) and not math.isfinite(val):
                                val = None
                            rec[gk] = val
                except Exception:
                    pass

        rows.append(rec)

    def _clean_json(obj):
        if isinstance(obj, float):
            return obj if math.isfinite(obj) else None
        if isinstance(obj, dict):
            return {k: _clean_json(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_clean_json(v) for v in obj]
        return obj

    rows = _clean_json(rows)
    time_series = _clean_json(time_series)
    waveforms = _clean_json(waveforms)

    write_json_and_csv(
        DATA_DIR / "suite5_emri_variational.json",
        DATA_DIR / "suite5_emri_variational.csv",
        {
            "suite": "suite5_emri_variational",
            "runs": rows,
            "time_series": time_series,
            "waveforms": waveforms,
        },
        rows,
    )
    print(f"Harvested {len(rows)} Suite 5 EMRI runs -> {DATA_DIR / 'suite5_emri_variational.json'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["generate", "harvest"])
    ap.add_argument("--tlim", type=float, default=160.0)
    ap.add_argument("--p-level", type=int, default=7)
    args = ap.parse_args()
    if args.action == "generate":
        generate_suite5(tlim=args.tlim, p_level=args.p_level)
    else:
        harvest_suite5()


if __name__ == "__main__":
    main()
