#!/usr/bin/env python3
"""Select the newest AthenaK .rst checkpoint in a run directory by mtime,
extract its exact simulation time from the binary header, and trim trailing
history/radprof/binary outputs strictly after t_rst.

Prints machine-readable lines to stdout:
  LATEST_RST=/path/to/rst/emri_disk.NNNNN.rst
  T_RST=12345.678900000
"""

import argparse
import math
import re
import struct
import sys
from pathlib import Path

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
import bin_convert  # noqa: E402


def parse_par_last_times(par_text: str) -> dict[str, float]:
    out: dict[str, float] = {}
    cur_blk = None
    for line in par_text.splitlines():
        s = line.strip()
        if s.startswith("<") and s.endswith(">"):
            cur_blk = s[1:-1].strip()
            continue
        if cur_blk and "=" in s and not s.startswith("#"):
            k, v = [p.strip() for p in s.split("=", 1)]
            if k == "last_time":
                try:
                    out[cur_blk] = float(v.split()[0])
                except ValueError:
                    pass
    return out


def extract_rst_time(rst_path: Path) -> tuple[float, float, int]:
    raw = rst_path.read_bytes()[:131072]
    marker = b"<par_end>\n"
    idx = raw.find(marker)
    if idx < 0:
        raise RuntimeError(f"Could not find <par_end> marker in {rst_path}")
    par_text = raw[:idx].decode("latin1", errors="ignore")
    last_times = parse_par_last_times(par_text)
    ref_t = last_times.get("output1", last_times.get("output4", None))

    off0 = idx + len(marker)
    buf = raw[off0 : off0 + 512]
    candidates = []
    for rel in range(0, len(buf) - 20, 4):
        t_val, dt_val, ncyc = struct.unpack_from("<ddi", buf, rel)
        if not (math.isfinite(t_val) and math.isfinite(dt_val)):
            continue
        if not (0.0 <= t_val < 1.0e9 and 1.0e-5 <= dt_val <= 1.0 and 0 <= ncyc < 2_000_000_000):
            continue
        # Constant-dt or near-constant-dt consistency check
        if ncyc == 0 and t_val == 0.0:
            score = 0.0
        elif ncyc > 0:
            rel_err = abs(t_val - ncyc * dt_val) / max(t_val, 1.0)
            if rel_err > 0.25:
                continue
            score = rel_err
        else:
            continue
        if ref_t is not None and ref_t > 0.0:
            if abs(t_val - ref_t) > max(500.0, 0.2 * ref_t):
                continue
            score += abs(t_val - ref_t) / max(ref_t, 1.0)
        candidates.append((score, rel, t_val, dt_val, ncyc))

    if not candidates:
        raise RuntimeError(
            f"Could not locate exact (time, dt, ncycle) in binary header of {rst_path} (ref_t={ref_t})"
        )
    candidates.sort(key=lambda x: x[0])
    _, _, t_val, dt_val, ncyc = candidates[0]
    return float(t_val), float(dt_val), int(ncyc)


def trim_hst(path: Path, t_cut: float, dry_run: bool = False) -> tuple[float | None, int]:
    if not path.exists():
        return None, 0
    kept = []
    last_t = None
    dropped = 0
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                kept.append(line)
                continue
            try:
                tv = float(s.split()[0])
            except ValueError:
                continue
            if tv <= t_cut:
                kept.append(line)
                last_t = tv
            else:
                dropped += 1
    if dropped > 0 and not dry_run:
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text("".join(kept))
        tmp.replace(path)
    return last_t, dropped


def trim_radprof(path: Path, t_cut: float, dry_run: bool = False) -> tuple[float | None, int]:
    if not path.exists():
        return None, 0
    kept = []
    keep_blk = True
    last_t = None
    dropped_blks = 0
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if s.startswith("# time="):
                tv = None
                for tok in s.split():
                    if tok.startswith("time="):
                        tv = float(tok.split("=", 1)[1])
                        break
                if tv is not None and tv <= t_cut:
                    keep_blk = True
                    last_t = tv
                    kept.append(line)
                else:
                    keep_blk = False
                    dropped_blks += 1
                continue
            if s.startswith("#") and last_t is None:
                kept.append(line)
                continue
            if keep_blk:
                kept.append(line)
    if dropped_blks > 0 and not dry_run:
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text("".join(kept))
        tmp.replace(path)
    return last_t, dropped_blks


def trim_bins(bin_dir: Path, t_cut: float, dry_run: bool = False) -> tuple[int, int]:
    if not bin_dir.exists():
        return 0, 0
    kept = 0
    removed = 0
    for pat in ("emri_disk.mhd_w.*.bin", "emri_disk.adm.*.bin"):
        for p in sorted(bin_dir.glob(pat)):
            try:
                d = bin_convert.read_binary(str(p))
                tv = float(d["time"])
            except Exception:
                tv = 1.0e30
            if tv > t_cut:
                if not dry_run:
                    p.unlink()
                removed += 1
            else:
                kept += 1
    return kept, removed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--print-rst-only", action="store_true")
    args = ap.parse_args()

    rdir = args.run_dir
    rst_dir = rdir / "rst"
    rsts = [p for p in rst_dir.glob("*.rst") if p.is_file() and p.stat().st_size > 4096] if rst_dir.exists() else []
    if not rsts:
        raise SystemExit(f"No valid .rst files found in {rst_dir}")

    # Pick newest by mtime (tie-break by filename)
    rsts.sort(key=lambda p: (p.stat().st_mtime, p.name))
    latest_rst = rsts[-1]
    t_rst, dt_rst, ncyc = extract_rst_time(latest_rst)
    t_cut = t_rst + 0.05

    tm, dm = trim_hst(rdir / "emri_disk.mhd.hst", t_cut, args.dry_run)
    tu, du = trim_hst(rdir / "emri_disk.user.hst", t_cut, args.dry_run)
    ts, ds = trim_hst(rdir / "emri_disk.sink_diag.hst", t_cut, args.dry_run)
    tr, dr = trim_radprof(rdir / "emri_disk.radprof.dat", t_cut, args.dry_run)
    nb_keep, nb_rem = trim_bins(rdir / "bin", t_cut, args.dry_run)

    print(
        f"[trim_to_latest_rst] {rdir.name}: rst={latest_rst.name} t_rst={t_rst:.6f} dt={dt_rst:g} cyc={ncyc} | "
        f"dropped hst=(mhd:{dm}, user:{du}, sink:{ds}) radprof_blks={dr} bins_rem={nb_rem} (kept={nb_keep})",
        file=sys.stderr,
    )
    if args.print_rst_only:
        print(str(latest_rst))
    else:
        print(f"LATEST_RST={latest_rst}")
        print(f"T_RST={t_rst:.9f}")


if __name__ == "__main__":
    main()
