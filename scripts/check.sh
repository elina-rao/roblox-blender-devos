#!/usr/bin/env bash
# Run every local check. Exit non-zero if any fails. Usage: scripts/check.sh
set -u
cd "$(dirname "$0")/.."
ROOT=$(pwd)
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
TOOLS=${ROKIT_BIN:-$HOME/.rokit/bin}
fail=0
step() { echo "== $1"; }
run() { if "$@"; then echo "ok"; else echo "FAILED: $*"; fail=1; fi; }

step "Luau unit tests"
( cd roblox-template && run luau tests/Guard.spec.luau )

step "StyLua format"
( cd roblox-template && run "$TOOLS/stylua" --check src tests )

step "Selene lint"
( cd roblox-template && run "$TOOLS/selene" src )

step "Luau type check (luau-lsp)"
DEFS=${LUAU_DEFS:-$HOME/.cache/devos/globalTypes.d.luau}
if [ -x "$TOOLS/luau-lsp" ] && [ -f "$DEFS" ]; then
	tmp=$(mktemp -d)
	( cd roblox-template && "$TOOLS/rojo" sourcemap -o "$tmp/sourcemap.json" >/dev/null \
		&& run "$TOOLS/luau-lsp" analyze --platform roblox --sourcemap "$tmp/sourcemap.json" \
			--definitions "@roblox=$DEFS" src )
	rm -rf "$tmp"
else
	# defs come from github.com/JohnnyMorganz/luau-lsp scripts/globalTypes.d.luau
	echo "SKIPPED: needs luau-lsp (rokit install) and $DEFS"
fi

step "Rojo build"
tmp=$(mktemp -d)
( cd roblox-template && run "$TOOLS/rojo" build -o "$tmp/template.rbxl" )
rm -rf "$tmp"

step "Blender pipeline self-test"
if [ -x "$BLENDER" ]; then
	run "$BLENDER" -b --factory-startup --python-exit-code 1 \
		--python-expr "import sys; sys.dont_write_bytecode = True" \
		--python blender/tests/test_devos_asset.py
else
	echo "SKIPPED: Blender not found at $BLENDER"
fi

step "Luau pitfalls hook tests"
run sh hooks/tests/test_luau_check.sh

step "Repo paths named in docs and skills exist"
missing=$(grep -rhoE '`(docs|blender|roblox-template|scripts|\.claude)/[A-Za-z0-9_./-]+`' CLAUDE.md README.md docs .claude \
	| tr -d '`' | sort -u | while read -r p; do [ -e "$ROOT/$p" ] || echo "$p"; done)
if [ -n "$missing" ]; then echo "FAILED: missing paths:"; echo "$missing"; fail=1; else echo "ok"; fi

step "Secret patterns in tracked and staged files"
hits=$(git ls-files -co --exclude-standard | grep -v '^scripts/check.sh$' \
	| xargs grep -nIE '(gh[pousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|xox[abp]-[A-Za-z0-9-]{10,}|[A-Za-z0-9_-]{24}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27})' 2>/dev/null)
if [ -n "$hits" ]; then echo "FAILED: possible secrets:"; echo "$hits"; fail=1; else echo "ok"; fi

echo
[ $fail -eq 0 ] && echo "ALL CHECKS PASSED" || echo "SOME CHECKS FAILED"
exit $fail
