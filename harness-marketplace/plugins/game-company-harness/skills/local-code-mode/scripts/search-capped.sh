#!/usr/bin/env bash
# Usage: search-capped.sh <path> <regex> [max-per-file=3] [max-total=30] [glob=*.md]
# Regex search with hard caps on the number of lines returned.
p="$1"; pat="$2"; per="${3:-3}"; total="${4:-30}"; glob="${5:-*.md}"
grep -rnE --include="$glob" -m "$per" -- "$pat" "$p" 2>/dev/null | cut -c1-260 | head -n "$total"
echo "files with hits: $(grep -rlE --include="$glob" -- "$pat" "$p" 2>/dev/null | wc -l), caps: $per per file / $total total"
