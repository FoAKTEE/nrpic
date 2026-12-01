#!/usr/bin/env python3
"""K4 (g3/amend entry 14): build identity of release core-v0.10 on the G-8 deck.

The G-8 deck g3g8.athinput for two cycles with the core-v0.10 processor build, every output
compared byte for byte with S-G8 (core-v0.8, run D-20261128-020622-50e2cb6), which K3 (entry 12)
found identical to core-v0.9. Same files, same rule as K3 of m6_smoke.py (a difference confined
to the parameter block is reported separately).

    k4_v10.py [--out DIR]       (DIR defaults to $NRPIC_RUN_DIR)

Output: DIR/k4_v10.json and the run directory DIR/g3g8_v10/.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m6_smoke as m6  # noqa: E402  (COMPARE, SG8, sha, par_split, first_search)

EXE = "/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    a = ap.parse_args()
    out = Path(a.out)
    d = out / "g3g8_v10"
    d.mkdir(parents=True, exist_ok=True)
    env = {"OMP_NUM_THREADS": "1", "PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp")}
    with open(d / "run.log", "w") as log:
        rc = subprocess.run([EXE, "-i", str(m6.DECKS / "g3g8.athinput"), "-d", str(d), "time/nlim=2"],
                            cwd=d, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    rows = []
    for rel in m6.COMPARE:
        p8, p10 = m6.SG8 / rel, d / rel
        if not p10.exists():
            rows.append(dict(file=rel, identical=False, missing_v10=True))
            continue
        same = m6.sha(p8) == m6.sha(p10)
        row = dict(file=rel, identical=same, size_v08=p8.stat().st_size, size_v10=p10.stat().st_size)
        if not same:
            k8, h8 = m6.par_split(p8)
            k10, h10 = m6.par_split(p10)
            if k8 is not None and k10 is not None:
                row["identical_after_parameters"] = m6.sha(p8, k8) == m6.sha(p10, k10)
                row["parameter_lines_only_v08"] = sorted(set(h8) - set(h10))[:40]
                row["parameter_lines_only_v10"] = sorted(set(h10) - set(h8))[:40]
        rows.append(row)
    J = dict(executable=EXE, exe_sha256=m6.sha(EXE), returncode=rc, reference=str(m6.SG8),
             first_search=m6.first_search(d, "g3g8"), files=rows,
             all_identical=all(r["identical"] for r in rows),
             all_identical_after_parameters=all(r["identical"] or r.get("identical_after_parameters", False)
                                                for r in rows))
    with open(out / "k4_v10.json", "w") as f:
        json.dump(J, f, indent=1)
    print(json.dumps({k: J[k] for k in ("returncode", "first_search", "all_identical",
                                        "all_identical_after_parameters")}, indent=1))
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
