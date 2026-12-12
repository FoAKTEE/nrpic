#!/usr/bin/env bash
# Test F5 of source item C1: restart exact on one rank.
#
#   t_f5.sh <outdir> <athena executable (serial)> <f3_wave_n32.nrcosmo2>
#
# The plane wave of F3 on (32, 8, 8) cells, 40 steps: run A in one piece (history every 0.1, binary
# dumps of the fluid and of the Z4c variables every 0.3, restart files every 0.7); run B restarted
# from A's restart file of cycle 18 and carried to the same cycle 40. Every file B writes must hold
# the bytes of A's file of the same name (after the embedded parameter dump), and every history line
# of B must stand in A's history file.
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; exe=${2:?exe}; f32=${3:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$out"; cd "$out"
python3 "$here/f3_prep.py" "$f32" "$out/w32.nrcosmo2" 8 > "$out/prep.txt" || exit 1
{ sed 's/^dt          = 1.0$/dt          = 0.1/' "$here/decks/f3_wave.athinput"; cat <<'DECK'

<output5>
file_type = bin
variable  = mhd_w
dt        = 0.3

<output6>
file_type = bin
variable  = z4c
dt        = 0.3

<output7>
file_type = rst
dt        = 0.7
DECK
} > "$out/f5.athinput"
fail=0
"$here/run_case.sh" "$out/A" "$exe" "$out/f5.athinput" job/basename=f5 time/nlim=40 problem/id_file="$out/w32.nrcosmo2" || fail=1
rst=$(ls "$out"/A/rst/f5.*.rst | sort | sed -n 2p)
mkdir -p "$out/B"
( cd "$out/B" && /usr/bin/time -v -o time.txt "$exe" -r "$rst" -d "$out/B" > athena.log 2>&1 < /dev/null ) || fail=1
python3 - "$out/A" "$out/B" "$rst" <<'PY' | tee "$out/f5.txt"
import os, sys
a, b, rst = sys.argv[1:4]
def split(d):
    i = d.find(b"<par_end>\n")
    return d[i + 10:] if i >= 0 else d
bad = n = same = 0
print("restarted from", os.path.relpath(rst, a))
for root, _, names in os.walk(b):
    for nm in sorted(names):
        if nm in ("athena.log", "time.txt"):
            continue
        rel = os.path.relpath(os.path.join(root, nm), b)
        pa = os.path.join(a, rel)
        n += 1
        if not os.path.exists(pa):
            print("MISSING in A:", rel); bad += 1; continue
        da, db = open(pa, "rb").read(), open(os.path.join(b, rel), "rb").read()
        if nm.endswith(".hst"):
            la = set(l for l in da.split(b"\n") if l and not l.startswith(b"#"))
            lb = [l for l in db.split(b"\n") if l and not l.startswith(b"#")]
            miss = [l for l in lb if l not in la]
            print("%-28s %d history lines of B, %d not in A" % (rel, len(lb), len(miss)))
            if miss or not lb: bad += 1
            else: same += 1
            continue
        if da == db or split(da) == split(db):
            same += 1
        else:
            ra, rb = split(da), split(db)
            k = sum(1 for x, y in zip(ra, rb) if x != y) if len(ra) == len(rb) else -1
            print("DIFFER %-28s %d of %d bytes after the dump (lengths %d, %d)" % (rel, k, len(ra), len(ra), len(rb)))
            bad += 1
print("F5: %d files of the restarted run, %d equal to the uninterrupted run's, %d not" % (n, same, bad))
sys.exit(1 if bad or n == 0 else 0)
PY
[[ ${PIPESTATUS[0]} -eq 0 ]] || fail=1
tail -2 "$out/B/athena.log" | cut -c1-200
exit $fail
