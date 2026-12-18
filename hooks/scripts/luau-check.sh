#!/bin/sh
# PostToolUse hook: report well-known Luau pitfalls in a .lua/.luau file Claude just wrote.
# Input: hook JSON on stdin (tool_input.file_path), or a file path as $1 (used by tests).
# Exit 0 = nothing to report; exit 2 = findings on stderr (fed back to Claude). Local only, no network.
# shortcut: comments stripped per line, quotes tracked per line; block comments --[[ ]] and long strings [[ ]] are not handled, upgrade if false positives appear.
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
# the path goes in through ENVIRON: awk -v would expand backslash escapes in it
out=$(LUAU_CHECK_FILE="$f" awk -F'\t' '
	FNR==NR { if ($0 !~ /^#/ && NF>=4) { n++; id[n]=$1; sev[n]=$2; re[n]=$3; msg[n]=$4 } next }
	{ line=$0; q=""; cut=0
	  for (c=1; c<=length(line); c++) {
	    ch=substr(line,c,1)
	    if (q != "") { if (ch == "\\") c++; else if (ch == q) q="" }
	    else if (ch == "\"" || ch == "\047") q=ch
	    else if (ch == "-" && substr(line,c+1,1) == "-") { cut=c; break }
	  }
	  if (cut) line=substr(line,1,cut-1)
	  for (i=1;i<=n;i++) if (line ~ re[i]) printf "%s:%d: %s [%s] %s\n", ENVIRON["LUAU_CHECK_FILE"], FNR, sev[i], id[i], msg[i] }
' "$dir/luau-rules.tsv" "$f")
[ -z "$out" ] && exit 0
printf 'Luau pitfalls found (fix them, then continue):\n%s\n' "$out" >&2
exit 2
