#!/usr/bin/env bash
# sizes of the directories of the package tracks-acf (low priority): acf_disk.sh OUT DIR...
OUT=$1; shift
ionice -c3 nice du -sk "$@" > "$OUT/du.txt" 2>/dev/null
cat "$OUT/du.txt"
