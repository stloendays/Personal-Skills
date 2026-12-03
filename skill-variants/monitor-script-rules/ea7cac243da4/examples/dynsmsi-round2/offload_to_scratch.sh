#!/usr/bin/env bash
# offload_to_scratch.sh <dir>... : move WAVECAR/CHG of FINISHED VASP runs from home (40 G quota) to /scratch,
# leaving a symlink at the original path. Verified copy (exit code + size) before the home copy is removed.
set -u
DEST_ROOT=/scratch/junbotong/home_offload; MAN=$DEST_ROOT/MANIFEST.tsv
mkdir -p "$DEST_ROOT"
for d in "$@"; do
  d=$(cd "$d" 2>/dev/null && pwd -P) || { echo "skip (no dir): $d"; continue; }
  rel=$(echo "$d" | sed -E "s#^(/nfs)?/home/svu/junbotong/##")
  for f in WAVECAR CHG; do
    s="$d/$f"; [ -f "$s" ] && [ ! -L "$s" ] && [ -s "$s" ] || continue
    t="$DEST_ROOT/$rel/$f"; mkdir -p "$(dirname "$t")"
    if cp -p "$s" "$t" && [ "$(stat -c %s "$s")" = "$(stat -c %s "$t")" ]; then
      rm -f "$s" && ln -s "$t" "$s" && printf "%s\t%s\t%s\t%s\n" "$(date --iso-8601=seconds)" "$s" "$t" "$(stat -c %s "$t")" >> "$MAN" && echo "moved $rel/$f"
    else
      rm -f "$t"; echo "FAILED copy, home file kept: $s"
    fi
  done
done
