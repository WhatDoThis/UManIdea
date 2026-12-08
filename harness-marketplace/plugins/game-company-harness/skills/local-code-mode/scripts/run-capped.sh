#!/usr/bin/env bash
# Usage: run-capped.sh <head-lines> <tail-lines> <command...>
# Runs a command and prints only the first and last lines of its output.
h="$1"; t="$2"; shift 2
out="$("$@" 2>&1)"; n=$(printf '%s\n' "$out" | wc -l)
if [ "$n" -le $((h + t)) ]; then printf '%s\n' "$out"
else printf '%s\n' "$out" | head -n "$h"; echo "... ($((n - h - t)) lines omitted) ..."; printf '%s\n' "$out" | tail -n "$t"; fi
echo "total lines: $n"
