#!/usr/bin/env bash
# Disk reading of the session of batch 69 (union v13 and noise draws): sizes in MB, largest
# first, at low priority.   du_session.sh <out directory>
set -u
out="$1"
mkdir -p "$out"
cd /data/haiyangw/nrpic/scratch/core || exit 1
ionice -c3 nice du -sm core-20261202-203[0-9]* core-20261202-204[0-9]* core-20261202-205[0-9]* \
  core-20261202-21[0-9]* exe/core_noise-draws \
  /data/haiyangw/nrpic/wt/core-s3/.work/build_cpu_union /data/haiyangw/nrpic/wt/core-s3/.work/build_cpu_nd \
  /data/haiyangw/nrpic/wt/core-s3/.work/build_gpu_nd 2>/dev/null | sort -rn > "$out/du_b69.txt"
head -14 "$out/du_b69.txt"
awk '{s+=$1} END {print "total MB", s}' "$out/du_b69.txt"
