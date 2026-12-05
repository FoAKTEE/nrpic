#!/usr/bin/env bash
# Batch 77 (decision 0089 item 4): processor smoke test and cost ratio BEFORE the card entry of P2C-a, P2p's 8-ppc data on
# P0C's executable and deck (peak_leak_pcs.athinput: pcs, uniform spread, deposit_ppc 2). Predictions:
# periodic_threshold JOURNAL 2026-12-05 (entry "P2C-a: prediction before the smoke test and the entry").
#   spread_p2c_smoke.sh <outdir> <athena_cpu of core/tracks-acf>
# Eight short runs, four at a time, one thread each, finder off, the deck and arguments of the card member:
#   C8 = P2p data, pcs uniform (the card member's start-up); K8 = P2p data, cic uniform (P2p's cloud on this exe);
#   C1 = P0 data, pcs uniform (P0C's start-up);           K1 = P0 data, cic uniform (P0K's start-up);
# each with time/nlim=1 and time/nlim=6: the wall-time difference / 5 is the cost of one cycle on one core.
set -uo pipefail
OUT=$1; EXE=$2
mkdir -p "$OUT"
HERE=$(cd "$(dirname "$0")" && pwd)
DECKP=$HERE/../inputs/peak_leak_pcs.athinput
P0=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3
P2=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261201-172832-0d02a5e/P2p_mu0.3
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false
common=(fastflow/start_time_0=1000.0 particles/traj_ntrack=317)
declare -A DATA=([C8]=$P2 [K8]=$P2 [C1]=$P0 [K1]=$P0)
declare -A OPTS=([C8]="" [K8]="particles/deposit_shape=cic" [C1]="" [K1]="particles/deposit_shape=cic")
run_batch() {
  local nl=$1; local pids=()
  for m in C8 K8 C1 K1; do
    local d="$OUT/${m}_n$nl"; mkdir -p "$d"
    # shellcheck disable=SC2086
    ( /usr/bin/time -v "$EXE" -i "$DECKP" -d "$d" problem/id_file="${DATA[$m]}/fields.bin" \
        particles/particle_file="${DATA[$m]}/particles_track.nrp" time/nlim=$nl "${common[@]}" ${OPTS[$m]} \
        > "$d/athena.log" 2> "$d/time.log"; echo $? > "$d/exit_code" ) &
    pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p"; done
}
run_batch 1
run_batch 6
rc=0
python - "$OUT" <<'EOF' || rc=$?
import json, os, re, sys
out = sys.argv[1]
def wall(d):
    t = open(os.path.join(d, "time.log")).read()
    m = re.search(r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\): (\S+)", t)
    p = [float(x) for x in m.group(1).split(":")]
    return p[-1] + 60*p[-2] + (3600*p[-3] if len(p) > 2 else 0.0)
res = {}
for m in ("C8", "K8", "C1", "K1"):
    d1, d6 = os.path.join(out, m + "_n1"), os.path.join(out, m + "_n6")
    e = [int(open(os.path.join(d, "exit_code")).read()) for d in (d1, d6)]
    w1, w6 = wall(d1), wall(d6)
    res[m] = dict(exit=e, wall_n1=w1, wall_n6=w6, per_cycle=(w6 - w1)/5.0)
res["ratio_pcs_cic_8ppc"] = res["C8"]["per_cycle"]/res["K8"]["per_cycle"]
res["ratio_pcs_cic_1ppc"] = res["C1"]["per_cycle"]/res["K1"]["per_cycle"]
res["ratio_C8_C1"] = res["C8"]["per_cycle"]/res["C1"]["per_cycle"]
json.dump(res, open(os.path.join(out, "smoke.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
sys.exit(0 if all(v["exit"] == [0, 0] for k, v in res.items() if isinstance(v, dict)) else 1)
EOF
for m in C8_n1 K8_n1; do
  echo "== $m"; grep -i -E "error|refus|warn|spread|deposit" "$OUT/$m/athena.log" | head -n 6
done
exit $rc
