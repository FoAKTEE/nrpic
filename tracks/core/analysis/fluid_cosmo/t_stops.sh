#!/usr/bin/env bash
# Smoke test S0 and the stops of source item C1 (tracks/core/JOURNAL-delta-c1.md, entries 2 and 13).
#
#   t_stops.sh <outdir> <athena executable>
#
# Each case runs in <outdir>/<case>; the table <outdir>/stops.txt holds, per case, the exit status, the
# expected one, and the first line after "FATAL ERROR" of the log; the cases of entry 13 (runm) also
# name a text the log must hold (the stop's own message, or the warning of a passing case). Exit 0 if
# every case ends as expected.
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
# entry 13: files whose file cells pass the reader's own check (psi, rho > 0) but not the checks of
# every MeshBlock cell or of the tracer
n = 32; ncell = n**3
def put(name, arr, idx, val):
    bb = bytearray(b); off = 32 + arr*8*ncell + 8*idx
    bb[off:off+8] = struct.pack("d", val)
    open(out + "/" + name, "wb").write(bytes(bb))
put("flrw32_lowrho.nrcosmo2", 15, 1234, 0.01*rho)        # rho/rho_ref = 0.01 < s^4 for s = 1/2
put("flrw32_detneg.nrcosmo2", 14, 1234, -1.0)            # gt_zz = -1: det(gt) = -1
put("flrw32_alpha0.nrcosmo2", 2, 1234, 0.0)              # alpha = 0
put("flrw32_nan.nrcosmo2", 1, 1234, float("nan"))        # K not a number
# rho 100 times the mean on the plane i = 10, read onto a 16^3 root: the cubic interpolation at the
# mid-points next to it gives (-100 + 17)/16 of the mean
bb = bytearray(b); off = 32 + 15*8*ncell
for c in range(ncell):
    if c % n == 10:
        bb[off + 8*c:off + 8*c + 8] = struct.pack("d", 100.0*rho)
open(out + "/flrw32_spike.nrcosmo2", "wb").write(bytes(bb))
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
     print "fluid_tracer = 1.1936620731892150e-09"; print "fluid_file_max_gb = 4.0";
     print "fluid_excision = false"}
     /^<coord>/{print "dexcise = 1.0e-30"; print "texcise = 1.0e-30"; print "excision_scheme = fixed"}
     /^<z4c>/{print "chi_psi_power = -4.0"}' "$deck" > "$out/full.athinput"
printf '\n<particles_amr>\nppc_refine = 0.0\n' >> "$out/full.athinput"
awk '/^<mhd>/||/^<coord>/{skip=1; next} /^</{skip=0} !skip' "$deck" \
  | awk -v f="$out/none" '{print} /^<problem>/{print "id_file = " f}' > "$out/nofluid.athinput"
{ cat "$deck"; echo; awk '/^<particles>/{p=1} /^<problem>/{p=0} p' "$repo/problems/cosmo/flrw.athinput"; } \
  > "$out/withparticles.athinput"
fdeck=$out/full.athinput
# entry 13: one static level over one MeshBlock; the deck without <time> integrator; a <scalar_field>;
# restart files every two cycles
{ cat "$fdeck"; printf '\n<mesh_refinement>\nrefinement = static\nprolong_primitives = false\n';
  printf '\n<refined_region1>\nlevel = 1\nx1min = 0.0\nx1max = 0.5\nx2min = 0.0\nx2max = 0.5\nx3min = 0.0\nx3max = 0.5\n'; } \
  > "$out/smr.athinput"
grep -v '^integrator' "$fdeck" > "$out/noint.athinput"
{ cat "$fdeck"; awk '/^<scalar_field>/{p=1; print; next} /^</{p=0} p' "$repo/problems/scalar/flrw_dust_field.athinput"; } \
  > "$out/withscalar.athinput"
{ cat "$fdeck"; printf '\n<output9>\nfile_type = rst\ndcycle = 2\n'; } > "$out/withrst.athinput"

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

runm() {  # name expected-status text-in-log deck args...
  local name=$1 want=$2 text=$3; shift 3
  run "$name" "$want" "$@"
  if ! grep -qF -- "$text" "$out/$name/athena.log"; then
    fail=1
    printf '%-22s UNEXPECTED: the log lacks "%s"\n' "$name" "$text" | tee -a stops.txt
  fi
}

run_rst() {  # name expected-status text-in-log restart-file args...
  local name=$1 want=$2 text=$3 rst=$4; shift 4
  mkdir -p "$out/$name"
  ( cd "$out/$name" && "$exe" -r "$rst" "$@" -d "$out/$name" > athena.log 2>&1 < /dev/null )
  local rc=$?
  local msg
  msg=$(grep -A1 "FATAL ERROR" "$out/$name/athena.log" | sed -n 2p | cut -c1-150)
  local ok=ok; [[ $rc -eq $want ]] || { ok=UNEXPECTED; fail=1; }
  grep -qF -- "$text" "$out/$name/athena.log" || { ok=UNEXPECTED; fail=1; }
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

# entry 13: the reviewer's fixes 1 to 9 and questions (b), (c); each stop with its message, and the
# passing cases next to them
F32=$out/flrw32.nrcosmo2
runm floor             1 "dfloor*dthreshold = 1.000000e-11 is not below" "$fdeck" mhd/dfloor=1.0e-11
runm floor_ok          0 "smallest D meets <mhd> dfloor*dthreshold" "$fdeck" time/nlim=2 mhd/dfloor=1.0e-13
runm rho_below_tracer  1 "the internal energy density rho - D is" "$fdeck" problem/fluid_tracer=0.05968310365946075 problem/id=file problem/id_file="$out/flrw32_lowrho.nrcosmo2"
runm tracer_warn       0 "is not much smaller than 1/a_end" "$fdeck" time/nlim=2 problem/fluid_tracer=1.0e-4
runm interp_rho        1 "0 with psi <= 0, 1024 with rho <= 0" "$fdeck" mesh/nx1=16 mesh/nx2=16 mesh/nx3=16 problem/id=file problem/id_file="$out/flrw32_spike.nrcosmo2"
runm det_gt            1 "with det(gt) <= 0" "$fdeck" problem/id=file problem/id_file="$out/flrw32_detneg.nrcosmo2"
runm alpha_zero        1 "with alpha <= 0" "$fdeck" problem/id=file problem/id_file="$out/flrw32_alpha0.nrcosmo2"
runm nan_field         1 "cells with a value that is not finite" "$fdeck" problem/id=file problem/id_file="$out/flrw32_nan.nrcosmo2"
runm file_cap          1 "above <problem> fluid_file_max_gb" "$fdeck" problem/id=file problem/id_file="$F32" problem/fluid_file_max_gb=0.001
runm excise_fixed      1 "excise = true with excision_scheme = fixed and <mhd>" "$fdeck" coord/excise=true
runm excise_lapse      1 "<problem> fluid_excision = true in the input file" "$fdeck" coord/excise=true coord/excision_scheme=lapse
runm excise_lapse_optin 0 "NRPIC: fluid tracer" "$fdeck" time/nlim=2 coord/excise=true coord/excision_scheme=lapse problem/fluid_excision=true
runm prolong_prims     1 "prolong_primitives = true with <mhd>" "$out/smr.athinput" mesh_refinement/prolong_primitives=true
runm smr               0 "NRPIC: fluid tracer" "$out/smr.athinput" time/nlim=2
runm ppc_refine        1 "<particles_amr> ppc_refine > 0 with <mhd>" "$fdeck" particles_amr/ppc_refine=4.0
runm chi_psi_power     1 "chi_psi_power = -2.000000 with <mhd>" "$fdeck" z4c/chi_psi_power=-2.0
runm scalar_field      1 "<mhd> and <scalar_field> together" "$out/withscalar.athinput"
runm no_integrator     0 "NRPIC: fluid tracer" "$out/noint.athinput" time/nlim=2
runm restart_write     0 "NRPIC: fluid tracer" "$out/withrst.athinput" time/nlim=4
rst=$(ls "$out"/restart_write/rst/*.rst 2>/dev/null | sort | tail -1)
run_rst restart_rk4    1 "<time> integrator = rk4 with <mhd>" "${rst:-none}" time/integrator=rk4
run_rst restart_ok     0 "Terminating on cycle limit" "${rst:-none}" time/nlim=6

echo "---- smoke: fluid line, first history records" | tee -a stops.txt
grep -h "NRPIC:" "$out/smoke/athena.log" | tee -a stops.txt
for f in "$out"/smoke/*.hst; do echo "$(basename "$f")"; grep -v '^# Athena' "$f" | head -3 | cut -c1-400; done | tee -a stops.txt
[[ $fail -eq 0 ]] && echo "S0: every case ended as expected" | tee -a stops.txt
exit $fail
