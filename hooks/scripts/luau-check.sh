#!/bin/sh
# PostToolUse hook: report well-known Luau pitfalls in a .lua/.luau file Claude just wrote.
# Input: hook JSON on stdin (tool_input.file_path), or a file path as $1 (used by tests).
# Exit 0 = nothing to report; exit 2 = findings on stderr (fed back to Claude). Local only, no network.
# shortcut: comments stripped per line (block comments and "--" inside strings are not handled), upgrade if false positives appear.
dir=$(cd "$(dirname "$0")" && pwd)
f=${1:-}
if [ -z "$f" ]; then
	command -v python3 >/dev/null 2>&1 || exit 0
	f=$(python3 -I -c 'import sys,json
try: print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))
except Exception: pass' 2>/dev/null)
fi
case "$f" in *.lua|*.luau) ;; *) exit 0 ;; esac
[ -f "$f" ] || exit 0
out=$(awk -F'\t' -v file="$f" '
	FNR==NR { if ($0 !~ /^#/ && NF>=4) { n++; id[n]=$1; sev[n]=$2; re[n]=$3; msg[n]=$4 } next }
	{ line=$0; sub(/--.*/, "", line)
	  for (i=1;i<=n;i++) if (line ~ re[i]) printf "%s:%d: %s [%s] %s\n", file, FNR, sev[i], id[i], msg[i] }
' "$dir/luau-rules.tsv" "$f")
[ -z "$out" ] && exit 0
printf 'Luau pitfalls found (fix them, then continue):\n%s\n' "$out" >&2
exit 2
