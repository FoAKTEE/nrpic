#!/bin/bash
# One card member of an M1 deck, with the peak card memory sampled:
#   run_member.sh DECK OUTDIR [athena overrides...]
# Runs from the repository root (the deck's table and mode file are relative to it) with the release card
# build; samples nvidia-smi every 2 s into OUTDIR/gpu_mem.csv; writes OUTDIR/member.json (exit status,
# wall seconds, peak memory in MiB, cycles, zone-cycles per second). The script's status is athena's.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(cd "$HERE/../../../../../.." && pwd)
EXE=${ATHENA_GPU:-/work/hdd/bfvt/hwang57/nrpic/.work/build_gpu_v13/src/athena}
DECK=$(realpath "$1"); OUT=$2; shift 2
mkdir -p "$OUT"
OUT=$(realpath "$OUT")
cd "$ROOT" || exit 1
# with CUDA_VISIBLE_DEVICES set (card queue) only that card is sampled
SEL=""; [ -n "${CUDA_VISIBLE_DEVICES:-}" ] && SEL="-i ${CUDA_VISIBLE_DEVICES}"
nvidia-smi $SEL --query-gpu=index,name,memory.used,memory.total --format=csv,noheader,nounits > "$OUT/gpu_before.csv" 2>&1
( while true; do nvidia-smi $SEL --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr '\n' ' '; echo; sleep 2; done ) > "$OUT/gpu_mem.csv" &
SAMPLER=$!
t0=$(date +%s.%N)
"$EXE" -i "$DECK" -d "$OUT" "$@" > "$OUT/athena.log" 2>&1
st=$?
t1=$(date +%s.%N)
kill "$SAMPLER" 2>/dev/null
wait "$SAMPLER" 2>/dev/null
python3 - "$OUT" "$st" "$t0" "$t1" "$DECK" "$*" <<'PY'
import json, re, sys
out, st, t0, t1, deck, ov = sys.argv[1:7]
peak = 0
for line in open(out + "/gpu_mem.csv"):
    for tok in line.split():
        try:
            peak = max(peak, int(tok))
        except ValueError:
            pass
base = None
try:
    base = [int(l.split(",")[2]) for l in open(out + "/gpu_before.csv") if l.strip()]
except Exception:
    pass
log = open(out + "/athena.log", errors="replace").read()
m = re.search(r"zone-cycles/cpu_second\s*=\s*([0-9.eE+-]+)", log)
c = re.findall(r"cycle=(\d+)", log)
cyc = re.search(r"cycle=(\d+) time=([0-9.eE+-]+)", log[log.rfind("Terminating"):] if "Terminating" in log else "")
json.dump(dict(deck=deck, overrides=ov, exit_status=int(st), wall_s=float(t1) - float(t0), peak_mem_mib=peak,
               mem_before_mib=base, zone_cycles_per_s=float(m.group(1)) if m else None,
               last_cycle=int(c[-1]) if c else None), open(out + "/member.json", "w"), indent=1)
print(open(out + "/member.json").read())
PY
tail -n 12 "$OUT/athena.log"
exit $st
