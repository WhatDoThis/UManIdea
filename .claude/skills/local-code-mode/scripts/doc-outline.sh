#!/usr/bin/env bash
# Usage: doc-outline.sh <file.md> [max-level=3]
# Prints markdown headings with line numbers so only the needed range is read afterwards.
f="$1"; max="${2:-3}"
awk -v max="$max" '
  /^[[:space:]]*```/ { fence = !fence; next }
  !fence && /^#{1,6}[[:space:]]/ {
    lvl = index($0, " ") - 1
    if (lvl <= max) { pad = ""; for (i = 1; i < lvl; i++) pad = pad "  "; t = $0; sub(/^#+[[:space:]]+/, "", t); printf "%5d  %s%s\n", NR, pad, t }
  }
  END { print "total lines: " NR }' "$f"
