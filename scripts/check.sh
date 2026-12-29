#!/usr/bin/env bash
# Run every local check. Exit non-zero if any fails. Usage: scripts/check.sh
set -u
cd "$(dirname "$0")/.."
ROOT=$(pwd)
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
TOOLS=${ROKIT_BIN:-$HOME/.rokit/bin}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fail=0
step() { echo "== $1"; }
run() { if "$@"; then echo "ok"; else echo "FAILED: $*"; fail=1; fi; }

# The steps do not depend on each other, so they run at the same time. Output is printed in order at the end.

check_luau_tests() {
step "Luau unit tests"
cd roblox-template && run luau tests/Guard.spec.luau && run luau tests/Kit.spec.luau && run python3 -I tests/test_publish_place.py
cd "$ROOT/docs/examples/fivem-treat" && cat world.luau server.lua checks.luau > "$work/treat.luau" && run luau "$work/treat.luau"
return $fail
}

check_install() {
step "Manual installer"
run python3 -B scripts/test_install.py
return $fail
}

check_note_code() {
step "Luau code in vault notes"
run python3 -I scripts/check_note_code.py
return $fail
}

check_format() {
step "StyLua format"
cd roblox-template && run "$TOOLS/stylua" --check src tests
return $fail
}

check_lint() {
step "Selene lint"
cd roblox-template && run "$TOOLS/selene" src
return $fail
}

check_types() {
step "Luau type check (luau-lsp)"
DEFS=${LUAU_DEFS:-$HOME/.cache/devos/globalTypes.d.luau}
if [ -x "$TOOLS/luau-lsp" ] && [ -f "$DEFS" ]; then
	cd roblox-template
	"$TOOLS/rojo" sourcemap -o "$work/sourcemap.json" >/dev/null || fail=1
	run "$TOOLS/luau-lsp" analyze --platform roblox --sourcemap "$work/sourcemap.json" \
		--definitions "@roblox=$DEFS" src
else
	# defs come from github.com/JohnnyMorganz/luau-lsp scripts/globalTypes.d.luau
	echo "SKIPPED: needs luau-lsp (rokit install) and $DEFS"
fi
return $fail
}

check_rojo_build() {
step "Rojo build"
cd roblox-template
run "$TOOLS/rojo" build -o "$work/template.rbxl"
run "$TOOLS/rojo" build kit-test.project.json -o "$work/kit-test.rbxl"
run "$TOOLS/rojo" build parallel-test.project.json -o "$work/parallel-test.rbxl"
return $fail
}

check_blender() {
step "Blender pipeline self-test"
if [ -x "$BLENDER" ]; then
	run "$BLENDER" -b --factory-startup --python-exit-code 1 \
		--python-expr "import sys; sys.dont_write_bytecode = True" \
		--python blender/tests/test_devos_asset.py
	run "$BLENDER" -b --factory-startup --python-exit-code 1 \
		--python-expr "import sys; sys.dont_write_bytecode = True" \
		--python blender/tests/test_reference_match.py
else
	echo "SKIPPED: Blender not found at $BLENDER"
fi
return $fail
}

check_paths() {
step "Repo paths named in docs and skills exist"
missing=$(grep -rhoE '`(docs|blender|roblox-template|scripts|\.claude)/[A-Za-z0-9_./-]+`' CLAUDE.md README.md docs .claude \
	| tr -d '`' | sort -u | while read -r p; do [ -e "$ROOT/$p" ] || echo "$p"; done)
if [ -n "$missing" ]; then echo "FAILED: missing paths:"; echo "$missing"; fail=1; else echo "ok"; fi
return $fail
}

check_secrets() {
step "Secret patterns in tracked and staged files"
# git grep handles spaces and quotes in file names; 1 means nothing found, anything else is a problem
git grep --untracked -nIE -e '(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|xox[abp]-[A-Za-z0-9-]{10,}|[A-Za-z0-9_-]{24}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27})' -- . ':!scripts/check.sh' ':!.github/workflows/check.yml'
case $? in
1) echo "ok" ;;
0) echo "FAILED: possible secrets (above)"; fail=1 ;;
*) echo "FAILED: the scan did not run"; fail=1 ;;
esac
return $fail
}

CHECKS="luau_tests install note_code format lint types rojo_build blender paths secrets"
for c in $CHECKS; do
	( "check_$c" ) >"$work/$c.log" 2>&1 &
	echo $! >"$work/$c.pid"
done
for c in $CHECKS; do
	wait "$(cat "$work/$c.pid")" || fail=1
	cat "$work/$c.log"
	echo
done
[ $fail -eq 0 ] && echo "ALL CHECKS PASSED" || echo "SOME CHECKS FAILED"
exit $fail
