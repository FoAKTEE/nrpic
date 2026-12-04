#!/usr/bin/env bash
# Smoke test S0 and the stops of source item C1 (tracks/core/JOURNAL-delta-c1.md, entry 2).
#
#   t_stops.sh <outdir> <athena executable>
#
# Each case runs in <outdir>/<case>; the table <outdir>/stops.txt holds, per case, the exit status, the
# expected one, and the first line after "FATAL ERROR" of the log. Exit 0 if every case ends as expected.
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; exe=${2:?exe}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd "$here/../../../.." && pwd)
deck=$repo/problems/cosmo/flrw_radiation.athinput
mkdir -p "$out"; cd "$out"
: > stops.txt
fail=0

# input files
python3 "$here/write_flrw_nrcosmo2.py" "$out/flrw32.nrcosmo2" 32 1.0 > /dev/null
python3 - "$out" <<'PY'
import struct, sys, math
out = sys.argv[1]
n = 32; ncell = n**3
# NRCOSMO1 of the homogeneous universe (9 arrays)
with open(out + "/flrw32.nrcosmo1", "wb") as f:
    f.write(b"NRCOSMO1"); f.write(struct.pack("qqq", n, n, n))
    for v in [1.0, -3.0, 1.0] + [0.0]*6:
        f.write(struct.pack("d", v)*ncell)
# the draft's count: a twentieth array behind the nineteen
b = open(out + "/flrw32.nrcosmo2", "rb").read()
open(out + "/flrw32_20arrays.nrcosmo2", "wb").write(b + struct.pack("d", 0.0)*ncell)
# a truncated file (18 arrays)
open(out + "/flrw32_18arrays.nrcosmo2", "wb").write(b[:32 + 18*8*ncell])
# 48 cells: not the root mesh times a power of two
n = 48; ncell = n**3
rho = 3.0/(8.0*math.pi)
with open(out + "/flrw48.nrcosmo2", "wb") as f:
    f.write(b"NRCOSMO2"); f.write(struct.pack("qqq", n, n, n))
    for v in [1.0, -3.0, 1.0] + [0.0]*6 + [1.0, 0.0, 0.0, 1.0, 0.0, 1.0] + [rho, 0.0, 0.0, 0.0]:
        f.write(struct.pack("d", v)*ncell)
# rho not positive in one cell
bb = bytearray(b); off = 32 + 15*8*32**3 + 8*1234
bb[off:off+8] = struct.pack("d", -1.0)
open(out + "/flrw32_negrho.nrcosmo2", "wb").write(bytes(bb))
# one particle at rest (NRPIC001) for the particles-with-fluid stop
with open(out + "/one.nrp", "wb") as f:
    f.write(b"NRPIC001"); f.write(struct.pack("q", 1))
    f.write(struct.pack("7d", 0.5, 0.5, 0.5, 0.0, 0.0, 0.0, 1.0e-6)); f.write(struct.pack("i", 0))
PY

# decks.  The command line can change a parameter of the input file but not add one, so
# the keys the cases set are written into copies of the deck: full.athinput (the fluid
# keys at their defaults and id_file), nofluid.athinput (without <mhd> and <coord>, with
# id_file), withparticles.athinput (with the <particles> block of the dust deck).
awk -v f="$out/none" '{print} /^<problem>/{print "id_file = " f; print "fluid_any_gamma = false";
     print "fluid_tracer = 1.1936620731892150e-09"}' "$deck" > "$out/full.athinput"
awk '/^<mhd>/||/^<coord>/{skip=1; next} /^</{skip=0} !skip' "$deck" \
  | awk -v f="$out/none" '{print} /^<problem>/{print "id_file = " f}' > "$out/nofluid.athinput"
{ cat "$deck"; echo; awk '/^<particles>/{p=1} /^<problem>/{p=0} p' "$repo/problems/cosmo/flrw.athinput"; } \
  > "$out/withparticles.athinput"
fdeck=$out/full.athinput

run() {  # name expected-status deck args...
  local name=$1 want=$2 dk=$3; shift 3
  mkdir -p "$out/$name"
  ( cd "$out/$name" && "$exe" -i "$dk" "$@" -d "$out/$name" > athena.log 2>&1 < /dev/null )
  local rc=$?
  local msg
  msg=$(grep -A1 "FATAL ERROR" "$out/$name/athena.log" | sed -n 2p | cut -c1-150)
  local ok=ok; [[ $rc -eq $want ]] || { ok=UNEXPECTED; fail=1; }
  printf '%-22s status %3d expected %3d %-10s %s\n' "$name" "$rc" "$want" "$ok" "$msg" | tee -a stops.txt
}

run smoke          0 "$deck" time/nlim=20
run file           0 "$fdeck" time/nlim=20 problem/id=file problem/id_file="$out/flrw32.nrcosmo2"
run file_finer     0 "$fdeck" time/nlim=4 mesh/nx1=16 mesh/nx2=16 mesh/nx3=16 problem/id=file problem/id_file="$out/flrw32.nrcosmo2"
run any_gamma      0 "$fdeck" time/nlim=4 mhd/gamma=1.4 problem/fluid_any_gamma=true
run nrcosmo2_nomhd 1 "$out/nofluid.athinput" problem/user_hist=false problem/id=file problem/id_file="$out/flrw32.nrcosmo2"
run nrcosmo1_mhd   1 "$fdeck" problem/id=file problem/id_file="$out/flrw32.nrcosmo1"
run gamma          1 "$fdeck" mhd/gamma=1.4
run particles      1 "$out/withparticles.athinput" particles/particle_file="$out/one.nrp"
run rk4            1 "$fdeck" time/integrator=rk4
run arrays20       1 "$fdeck" problem/id=file problem/id_file="$out/flrw32_20arrays.nrcosmo2"
run arrays18       1 "$fdeck" problem/id=file problem/id_file="$out/flrw32_18arrays.nrcosmo2"
run cells48        1 "$fdeck" problem/id=file problem/id_file="$out/flrw48.nrcosmo2"
run negrho         1 "$fdeck" problem/id=file problem/id_file="$out/flrw32_negrho.nrcosmo2"
run tracer_large   1 "$fdeck" problem/fluid_tracer=1.0
run nofluid_flrw   0 "$out/nofluid.athinput" problem/user_hist=false time/nlim=4
run nofluid_file1  0 "$out/nofluid.athinput" problem/user_hist=false time/nlim=4 problem/id=file problem/id_file="$out/flrw32.nrcosmo1"

echo "---- smoke: fluid line, first history records" | tee -a stops.txt
grep -h "NRPIC:" "$out/smoke/athena.log" | tee -a stops.txt
for f in "$out"/smoke/*.hst; do echo "$(basename "$f")"; grep -v '^# Athena' "$f" | head -3 | cut -c1-400; done | tee -a stops.txt
[[ $fail -eq 0 ]] && echo "S0: every case ended as expected" | tee -a stops.txt
exit $fail
