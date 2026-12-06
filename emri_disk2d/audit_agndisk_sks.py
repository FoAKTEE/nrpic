#!/usr/bin/env python3
"""Comprehensive health, thermal, torque, migration, and Killing-balance audit
for the 8-GPU 200-orbit SKS-2017 AGN-disk EMRI campaign (agndisk_sks_lr200).
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path
import numpy as np

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
DEFAULT_STUDY_DIR = Path(
    "/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/agndisk_sks_lr200"
)

sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
import bin_convert  # noqa: E402

H_OVER_R_DEFAULT = 0.07


def gamma0_ttw(q: float, r_orb: float, h_over_r: float = H_OVER_R_DEFAULT) -> float:
    return ((q / h_over_r) ** 2) * r_orb


def read_table_safe(path: Path, ncols: int) -> np.ndarray | None:
    if not path.exists():
        return None
    rows = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < ncols:
                continue
            try:
                vals = [float(x) for x in parts[:ncols]]
            except ValueError:
                continue
            if all(math.isfinite(v) for v in vals):
                rows.append(vals)
    if not rows:
        return None
    arr = np.asarray(rows, dtype=np.float64)
    order = np.argsort(arr[:, 0], kind="mergesort")
    arr = arr[order]
    keep = np.ones(len(arr), dtype=bool)
    keep[:-1] = np.diff(arr[:, 0]) > 0.0
    return arr[keep]


def parse_radprof_blocks(path: Path) -> list[tuple[float, np.ndarray]]:
    if not path.exists():
        return []
    by_key: dict[float, tuple[float, np.ndarray]] = {}
    cur_orb = None
    cur_rows = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("# time="):
                if cur_rows and cur_orb is not None:
                    by_key[round(cur_orb, 3)] = (cur_orb, np.asarray(cur_rows, dtype=np.float64))
                cur_rows = []
                cur_orb = None
                for tok in s.split():
                    if tok.startswith("orb="):
                        try:
                            cur_orb = float(tok.split("=", 1)[1])
                        except ValueError:
                            cur_orb = None
                continue
            if s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < 16:
                continue
            try:
                vals = [float(x) for x in parts[:17]]
                if len(vals) == 16:
                    vals.append(0.0)
            except ValueError:
                continue
            if all(math.isfinite(v) for v in vals):
                cur_rows.append(vals)
    if cur_rows and cur_orb is not None:
        by_key[round(cur_orb, 3)] = (cur_orb, np.asarray(cur_rows, dtype=np.float64))
    return [by_key[k] for k in sorted(by_key)]


def parse_stdout(path: Path) -> dict:
    res = {
        "elapsed_s": None,
        "cycle": None,
        "time": None,
        "c2p_errs": 0,
        "picard_unconv": 0,
        "nan_lines": 0,
        "terminated_tlim": False,
        "terminated_wall": False,
    }
    if not path.exists():
        return res
    pat_diag = re.compile(
        r"elapsed=([0-9eE.+\-]+)\s+cycle=(\d+)\s+time=([0-9eE.+\-]+)"
    )
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if "An error occurred during the primitive solve" in line:
                res["c2p_errs"] += 1
            if "PICARD_UNCONVERGED" in line:
                res["picard_unconv"] += 1
            if "nan" in line.lower():
                res["nan_lines"] += 1
            if "Terminating on time limit" in line:
                res["terminated_tlim"] = True
            if "Terminating on wall clock limit" in line:
                res["terminated_wall"] = True
            m = pat_diag.search(line)
            if m:
                res["elapsed_s"] = float(m.group(1))
                res["cycle"] = int(m.group(2))
                res["time"] = float(m.group(3))
    return res


def parse_gpumem(path: Path) -> dict:
    res = {"vram_mib": None, "gpu_util_pct": None, "timestamp": None}
    if not path.exists():
        return res
    last_line = None
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if s and not s.startswith("#") and not s.lower().startswith("timestamp"):
                last_line = s
    if not last_line:
        return res
    parts = [p.strip() for p in last_line.split(",")]
    if len(parts) >= 4:
        res["timestamp"] = parts[0]
        try:
            res["vram_mib"] = float(parts[2].split()[0])
            res["gpu_util_pct"] = float(parts[3].split()[0])
        except ValueError:
            pass
    return res


def load_latest_bin(case_dir: Path) -> tuple[dict | None, Path | None]:
    bin_dir = case_dir / "bin"
    if not bin_dir.exists():
        return None, None
    files = sorted(bin_dir.glob("emri_disk.mhd_w.*.bin"))
    for p in reversed(files):
        try:
            if p.stat().st_size < 1024:
                continue
            data = bin_convert.read_binary(str(p))
            if "mb_data" in data and "dens" in data["mb_data"] and data.get("n_mbs", 0) > 0:
                return data, p
        except Exception:
            continue
    return None, None


def bh2_pos(uarr: np.ndarray | None, t_snap: float, q: float, r_orb: float) -> tuple[float, float]:
    if uarr is not None and len(uarr) >= 2:
        t_hst = uarr[:, 0]
        if t_hst[0] <= t_snap <= t_hst[-1]:
            return (
                float(np.interp(t_snap, t_hst, uarr[:, 19])),
                float(np.interp(t_snap, t_hst, uarr[:, 20])),
            )
    r2 = r_orb / (1.0 + q)
    phi = (r_orb ** (-1.5)) * t_snap
    return r2 * math.cos(phi), r2 * math.sin(phi)


def stats_med_p10_p90(x: np.ndarray) -> dict:
    p10, p50, p90 = np.percentile(x, [10.0, 50.0, 90.0])
    return {"med": float(p50), "p10": float(p10), "p90": float(p90)}


def audit_case(c: dict, manifest: dict) -> dict:
    cdir = Path(c["dir"])
    cname = c["name"]
    q = float(c["q"])
    Q = float(c["Q"])
    r_orb = float(c.get("r_orb", manifest.get("r_orb", 10.0)))
    t_orb = float(c.get("t_orb", 2.0 * math.pi * (r_orb ** 1.5)))
    omega_orb = float(c.get("omega_orb", r_orb ** (-1.5)))
    norbits = float(c.get("norbits", manifest.get("norbits", 200.0)))
    h_over_r = float(manifest.get("h_over_r", H_OVER_R_DEFAULT))
    r_hill = float(c["r_hill"])
    mdot0 = float(c["mdot0_target"])
    g0 = gamma0_ttw(q, r_orb, h_over_r)

    done = (cdir / ".done").exists()
    nbin = len(list((cdir / "bin").glob("emri_disk.mhd_w.*.bin"))) if (cdir / "bin").exists() else 0
    nrst = len(list((cdir / "rst").glob("*.rst"))) if (cdir / "rst").exists() else 0
    st = parse_stdout(cdir / "stdout.log")
    gm = parse_gpumem(cdir / "gpumem.csv")

    orb_stdout = (st["time"] / t_orb) if st["time"] is not None else 0.0
    if st["elapsed_s"] and st["elapsed_s"] > 0.0 and orb_stdout > 0.0:
        orb_per_hr = orb_stdout / (st["elapsed_s"] / 3600.0)
        eta_hr = 0.0 if done else max(0.0, (norbits - orb_stdout) / orb_per_hr)
    else:
        orb_per_hr = None
        eta_hr = None

    uarr = read_table_safe(cdir / "emri_disk.user.hst", 22)
    sarr = read_table_safe(cdir / "emri_disk.sink_diag.hst", 22)
    rblks = parse_radprof_blocks(cdir / "emri_disk.radprof.dat")

    out: dict = {
        "name": cname,
        "gpu": int(c["gpu_id"]),
        "Q": Q,
        "q": q,
        "alpha": float(c.get("alpha_eff", 0.1)),
        "r_orb": r_orb,
        "t_orb": t_orb,
        "norbits_target": norbits,
        "done": done,
        "nbin": nbin,
        "nrst": nrst,
        "n_radprof": len(rblks),
        "stdout": st,
        "gpumem": gm,
        "orb_stdout": orb_stdout,
        "orb_per_hr": orb_per_hr,
        "eta_hr": eta_hr,
        "gamma0": g0,
        "mdot0": mdot0,
    }

    # History & steady-state physics
    if sarr is not None and len(sarr) >= 2:
        sorbs = sarr[:, 0] / t_orb
        tmax = float(sorbs[-1])
        t_win_start = max(20.0, 0.5 * tmax) if tmax >= 40.0 else 0.5 * tmax
        smask = sorbs >= t_win_start
        if not np.any(smask):
            smask = np.ones(len(sorbs), dtype=bool)

        m1 = sarr[smask, 2]
        m2 = sarr[smask, 3]
        m2_grav = sarr[smask, 21]
        f2 = m2 / np.maximum(m1 + m2, 1e-30)

        t_grav_tot = sarr[smask, 4]
        t_grav_cut = sarr[smask, 5]
        t_newt_cut = sarr[smask, 7]
        t_acc_exc_gr = sarr[smask, 11]
        t_acc_spin_gr = sarr[smask, 12]
        t_acc_exc_newt = sarr[smask, 14]

        t_tot_gr = t_grav_cut + t_acc_exc_gr
        t_tot_newt = t_newt_cut + t_acc_exc_newt

        # Exact Schwarzschild (a1 = 0) circular-orbit migration law
        m1_bh = 1.0 / (1.0 + q)
        m2_bh = q / (1.0 + q)
        dl2_dr_gr = math.sqrt(m1_bh) * (r_orb - 6.0 * m1_bh) / (2.0 * ((r_orb - 3.0 * m1_bh) ** 1.5))
        dl2_dr_newt = 0.5 * math.sqrt(m1_bh / r_orb)
        gr_amp = dl2_dr_newt / dl2_dr_gr

        t_tot_gr_med = float(np.median(t_tot_gr))
        t_tot_newt_med = float(np.median(t_tot_newt))
        rdot_gr = t_tot_gr_med / (m2_bh * dl2_dr_gr)
        rdot_newt = t_tot_newt_med / (m2_bh * dl2_dr_newt)
        tmig_gr_orb = (r_orb / (abs(rdot_gr) * t_orb)) if abs(rdot_gr) > 1e-30 else None
        tmig_newt_orb = (r_orb / (abs(rdot_newt) * t_orb)) if abs(rdot_newt) > 1e-30 else None
        rdot_gr_over_r0 = gr_amp * (t_tot_gr_med / g0)
        rdot_newt_over_r0 = t_tot_newt_med / g0
        mig_gr_over_newt = (rdot_gr_over_r0 / rdot_newt_over_r0) if abs(rdot_newt_over_r0) > 1e-6 else None

        phys = {
            "orb_hst": tmax,
            "win_start_orb": float(t_win_start),
            "Mdot1_over_M0": stats_med_p10_p90(m1 / mdot0),
            "Mdot2_over_M0": stats_med_p10_p90(m2 / mdot0),
            "Mdot2_grav_over_Mdot2": stats_med_p10_p90(m2_grav / np.maximum(m2, 1e-30)),
            "f2": stats_med_p10_p90(f2),
            "T_grav_tot_G0": stats_med_p10_p90(t_grav_tot / g0),
            "T_grav_cut_G0": stats_med_p10_p90(t_grav_cut / g0),
            "T_newt_cut_G0": stats_med_p10_p90(t_newt_cut / g0),
            "dT_gr_minus_newt_G0": stats_med_p10_p90((t_grav_cut - t_newt_cut) / g0),
            "T_acc_exc_gr_G0": stats_med_p10_p90(t_acc_exc_gr / g0),
            "T_acc_exc_newt_G0": stats_med_p10_p90(t_acc_exc_newt / g0),
            "T_acc_spin_gr_G0": stats_med_p10_p90(t_acc_spin_gr / g0),
            "T_tot_gr_G0": stats_med_p10_p90(t_tot_gr / g0),
            "T_tot_newt_G0": stats_med_p10_p90(t_tot_newt / g0),
            "dl2_dr_gr": dl2_dr_gr,
            "dl2_dr_newt": dl2_dr_newt,
            "gr_amp": gr_amp,
            "rdot_gr": rdot_gr,
            "tmig_gr_orb": tmig_gr_orb,
            "rdot_newt": rdot_newt,
            "tmig_newt_orb": tmig_newt_orb,
            "rdot_gr_over_r0": rdot_gr_over_r0,
            "rdot_newt_over_r0": rdot_newt_over_r0,
            "mig_gr_over_newt": mig_gr_over_newt,
        }

        if uarr is not None and len(uarr) >= 2:
            uorbs = uarr[:, 0] / t_orb
            umask = uorbs >= t_win_start
            if not np.any(umask):
                umask = np.ones(len(uorbs), dtype=bool)
            phys["Mdot_out_over_M0"] = stats_med_p10_p90(uarr[umask, 21] / mdot0)
            out["W_max"] = float(np.max(uarr[:, 16]))
            out["flr_max"] = int(np.max(uarr[:, 17]))
            out["rho_max"] = float(np.max(uarr[:, 15]))
            out["nmb_latest"] = int(round(float(uarr[-1, 18])))
            p_grav = uarr[umask, 13]
            t_grav_u = uarr[umask, 8]
            valid_p = np.abs(p_grav) > 1.0e-10
            if np.any(valid_p):
                circ_err = float(
                    np.max(np.abs(p_grav[valid_p] - omega_orb * t_grav_u[valid_p]) / np.abs(p_grav[valid_p]))
                )
            else:
                circ_err = None
            out["circ_err_max"] = circ_err
        out["physics"] = phys

    # Thermal cleanliness on latest mhd_w.*.bin
    snap, snap_path = load_latest_bin(cdir)
    if snap is not None:
        t_snap = float(snap["time"])
        x2, y2 = bh2_pos(uarr, t_snap, q, r_orb)
        geom = snap["mb_geometry"]
        dens_list = snap["mb_data"]["dens"]
        press_list = snap["mb_data"]["press"]
        s_keys = [k for k in ("s_00", "s_01", "s_02", "s_03") if k in snap["mb_data"]]
        n_disk = 0
        n_core = 0
        cold_disk = 0
        cold_core = 0
        hot_disk = 0
        disk_max_tij = 0.0
        for mb in range(int(snap["n_mbs"])):
            x0, x1, y0, y1, _, _ = geom[mb]
            dens = np.asarray(dens_list[mb][0], dtype=np.float64)
            press = np.asarray(press_list[mb][0], dtype=np.float64)
            ny, nx = dens.shape
            dx = (x1 - x0) / nx
            dy = (y1 - y0) / ny
            xc = x0 + (np.arange(nx, dtype=np.float64) + 0.5) * dx
            yc = y0 + (np.arange(ny, dtype=np.float64) + 0.5) * dy
            xx, yy = np.meshgrid(xc, yc)
            rr = np.hypot(xx, yy)
            r2 = np.hypot(xx - x2, yy - y2)
            if s_keys:
                outer_m = rr > 2.5
                if np.any(outer_m):
                    for sk in s_keys:
                        sv = np.asarray(snap["mb_data"][sk][mb][0], dtype=np.float64)
                        mx = float(np.max(np.abs(sv[outer_m])))
                        if mx > disk_max_tij:
                            disk_max_tij = mx
            active = (rr >= 2.2) & (rr <= 95.0)
            if not np.any(active):
                continue
            t_eq = (h_over_r ** 2) / np.sqrt(rr * rr + 1.0)
            temp = press / np.maximum(dens, 1.0e-30)
            disk_m = active & (r2 > 0.5 * r_hill)
            core_m = active & (r2 <= 0.5 * r_hill)
            n_disk += int(np.count_nonzero(disk_m))
            n_core += int(np.count_nonzero(core_m))
            cold_disk += int(np.count_nonzero(disk_m & (temp < 0.05 * t_eq)))
            cold_core += int(np.count_nonzero(core_m & (temp < 0.05 * t_eq)))
            hot_disk += int(np.count_nonzero(disk_m & (temp > 5.0 * t_eq)))
        out["thermal"] = {
            "snap_file": snap_path.name if snap_path else None,
            "snap_orb": t_snap / t_orb,
            "n_disk_cells": n_disk,
            "n_core_cells": n_core,
            "cold_disk_count": cold_disk,
            "cold_disk_frac": (cold_disk / n_disk) if n_disk > 0 else 0.0,
            "cold_core_count": cold_core,
            "hot_disk_count": hot_disk,
            "hot_disk_frac": (hot_disk / n_disk) if n_disk > 0 else 0.0,
            "disk_max_Tij": disk_max_tij,
        }

    # Radial Killing angular momentum balance from emri_disk.radprof.dat
    if rblks:
        tmax_r = rblks[-1][0]
        use_blks = [b for o, b in rblks if o >= max(1.0, 0.5 * tmax_r)]
        if not use_blks:
            use_blks = [rblks[-1][1]]
        prof = np.mean(np.stack(use_blks, axis=0), axis=0)
        r_mid = prof[:, 0]
        j0 = mdot0 * (r_orb ** 2) * omega_orb
        j_net = (prof[:, 4] + prof[:, 6] - prof[:, 12] - prof[:, 14] - prof[:, 16]) / j0
        rmask = (r_mid >= 0.4 * r_orb) & (r_mid <= 3.0 * r_orb)
        rmask_ex = rmask & (np.abs(r_mid - r_orb) >= 1.5 * r_hill)
        rmask_in = (r_mid >= 0.4 * r_orb) & (r_mid <= 1.3 * r_orb)
        jn_sel = j_net[rmask]
        jn_ex = j_net[rmask_ex] if np.any(rmask_ex) else jn_sel
        jn_in = j_net[rmask_in] if np.any(rmask_in) else jn_sel
        p25, p50, p75 = np.percentile(jn_sel, [25.0, 50.0, 75.0])
        pi25, pi50, pi75 = np.percentile(jn_in, [25.0, 50.0, 75.0])
        j_cool_3 = float(-np.interp(3.0 * r_orb, r_mid, prof[:, 16]) / j0)
        mdot_15 = float(np.interp(1.5 * r_orb, r_mid, prof[:, 3]) / mdot0)
        mdot_05 = float(np.interp(0.5 * r_orb, r_mid, prof[:, 3]) / mdot0)
        out["radprof"] = {
            "n_blocks_used": len(use_blks),
            "tmax_orb": float(tmax_r),
            "J_net_med": float(p50),
            "J_net_iqr": float(p75 - p25),
            "J_net_std": float(np.std(jn_sel)),
            "J_net_ptp": float(np.ptp(jn_sel)),
            "J_net_med_ex": float(np.median(jn_ex)),
            "J_net_std_ex": float(np.std(jn_ex)),
            "J_net_in_med": float(pi50),
            "J_net_in_iqr": float(pi75 - pi25),
            "J_net_in_std": float(np.std(jn_in)),
            "J_cool_3rorb": j_cool_3,
            "Mdot_in_15rorb_over_M0": mdot_15,
            "Mdot_in_05rorb_over_M0": mdot_05,
            "Mdot_step_over_M0": mdot_15 - mdot_05,
        }

    return out


def fmt_val(v, fmt="{:.3f}", default="—") -> str:
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return default
    return fmt.format(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study-dir", type=Path, default=DEFAULT_STUDY_DIR)
    ap.add_argument("--out-json", type=Path, default=None)
    args = ap.parse_args()

    study_dir = args.study_dir
    out_json = args.out_json if args.out_json is not None else (study_dir / "agndisk_sks_lr200_summary.json")

    manifest = json.loads((study_dir / "manifest.json").read_text())
    results = [audit_case(c, manifest) for c in manifest["cases"]]

    summary = {
        "wave": manifest.get("wave"),
        "study_dir": str(study_dir),
        "cases": results,
    }
    out_json.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote audit JSON: {out_json}\n")

    print("### Table 1: Health, Progress & Thermal Cleanliness")
    print("| GPU | Case | State | Orb / 200 | Rate (orb/h) | ETA (h) | bin/rst/rp | GPU% / MiB | c2p/pic/nan/flr | W_max | max|T_ij| | cold_disk | cold_core | hot_disk | circ_err |")
    print("|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in results:
        st = r["stdout"]
        gm = r["gpumem"]
        th = r.get("thermal", {})
        state = "DONE" if r["done"] else "RUN"
        errs = f"{st['c2p_errs']}/{st['picard_unconv']}/{st['nan_lines']}/{r.get('flr_max', '-')}"
        gpu_s = f"{fmt_val(gm.get('gpu_util_pct'), '{:.0f}')}%/{fmt_val(gm.get('vram_mib'), '{:.0f}')}"
        cd_s = f"{th.get('cold_disk_count', '-') } ({100.0*th.get('cold_disk_frac', 0.0):.3f}%)" if th else "—"
        hd_s = f"{100.0*th.get('hot_disk_frac', 0.0):.3f}%" if th else "—"
        print(
            f"| {r['gpu']} | `{r['name']}` | {state} | {r['orb_stdout']:.2f} | "
            f"{fmt_val(r['orb_per_hr'], '{:.2f}')} | {fmt_val(r['eta_hr'], '{:.2f}')} | "
            f"{r['nbin']}/{r['nrst']}/{r['n_radprof']} | {gpu_s} | {errs} | "
            f"{fmt_val(r.get('W_max'), '{:.3f}')} | {fmt_val(th.get('disk_max_Tij'), '{:.2e}')} | "
            f"{cd_s} | {th.get('cold_core_count', '—')} | "
            f"{hd_s} | {fmt_val(r.get('circ_err_max'), '{:.2e}')} |"
        )

    print("\n### Table 2: Steady-State Accretion, Torques, Migration & Killing Balance")
    print("| Case | Mdot1/M0 | Mdot2/M0 | f2 | Mdot2g/M2 | T_grav_cut/G0 [p10,p90] | T_newt_cut/G0 | dT_acc_GR/G0 | rdot_GR/r0 (Newt) | J_net[0.4-1.3r0] med±std | J_cool(3r0) | dMdot/M0 vs M2/M0 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in results:
        p = r.get("physics", {})
        rp = r.get("radprof", {})
        if not p:
            print(f"| `{r['name']}` | — | — | — | — | — | — | — | — | — | — | — |")
            continue
        tg = p["T_grav_cut_G0"]
        tn = p["T_newt_cut_G0"]
        ta = p["T_acc_exc_gr_G0"]
        mig_s = f"{p['rdot_gr_over_r0']:+.3f} ({p['rdot_newt_over_r0']:+.3f})"
        jn_s = f"{rp['J_net_in_med']:+.3f}±{rp['J_net_in_std']:.3f}" if rp else "—"
        jc_s = f"{rp['J_cool_3rorb']:+.3f}" if rp else "—"
        dm_s = f"{rp['Mdot_step_over_M0']:.2f} vs {p['Mdot2_over_M0']['med']:.2f}" if rp else "—"
        print(
            f"| `{r['name']}` | {p['Mdot1_over_M0']['med']:.2f} | {p['Mdot2_over_M0']['med']:.2f} | "
            f"{p['f2']['med']:.3f} | {p['Mdot2_grav_over_Mdot2']['med']:.4f} | "
            f"{tg['med']:+.3f} [{tg['p10']:+.3f},{tg['p90']:+.3f}] | {tn['med']:+.3f} | "
            f"{ta['med']:+.4f} | {mig_s} | {jn_s} | {jc_s} | {dm_s} |"
        )


if __name__ == "__main__":
    main()
