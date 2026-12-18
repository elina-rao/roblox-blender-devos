#!/bin/sh
# Tests for hooks/scripts/luau-check.sh. Usage: hooks/tests/test_luau_check.sh
cd "$(dirname "$0")" || exit 1
chk=../scripts/luau-check.sh
fail=0
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ok() { echo "ok: $1"; }
bad() { echo "FAILED: $1"; fail=1; }

out=$("$chk" bad.luau 2>&1); rc=$?
[ "$rc" -eq 2 ] && ok "bad file exits 2" || bad "bad file exit code $rc"
for id in deprecated-wait deprecated-spawn deprecated-delay deprecated-tick instance-new-parent-arg lowercase-connect invoke-client getfenv-setfenv; do
	echo "$out" | grep -q "\[$id\]" && ok "reports $id" || bad "missing $id"
done
n=$(echo "$out" | grep -c ': \(warning\|error\) ')
[ "$n" -eq 8 ] && ok "exactly 8 findings" || bad "expected 8 findings, got $n"

"$chk" good.luau >/dev/null 2>&1; rc=$?
[ "$rc" -eq 0 ] && ok "good file exits 0 (no false positives)" || bad "good file exit code $rc"

printf '{"tool_input":{"file_path":"%s/bad.luau"}}' "$(pwd)" | "$chk" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 2 ] && ok "stdin JSON mode finds issues" || bad "stdin JSON mode exit $rc"
printf '{"tool_input":{"file_path":"%s/test_luau_check.sh"}}' "$(pwd)" | "$chk" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 0 ] && ok "non-Luau file ignored" || bad "non-Luau exit $rc"
printf '{"tool_input":{}}' | "$chk" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 0 ] && ok "missing file_path ignored" || bad "missing path exit $rc"
printf 'not json' | "$chk" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 0 ] && ok "invalid JSON ignored" || bad "invalid JSON exit $rc"
"$chk" /nonexistent/x.luau >/dev/null 2>&1; rc=$?
[ "$rc" -eq 0 ] && ok "missing file ignored" || bad "missing file exit $rc"

# "--" inside a string must not hide a later deprecated call (review finding)
printf 'local s = "a--b"; wait(1)\nlocal c = 1 -- wait(2) in a comment\n' > "$tmp/str.luau"
out=$("$chk" "$tmp/str.luau" 2>&1); rc=$?
[ "$rc" -eq 2 ] && echo "$out" | grep -q 'str.luau:1:' && ! echo "$out" | grep -q 'str.luau:2:' && ok "-- inside string does not hide a call; real comment still ignored" || bad "string/comment handling: rc=$rc $out"
# backslashes in the reported path stay literal (awk -v would expand \t)
mkdir -p "$tmp/dir" && cp bad.luau "$tmp/dir/t\\temp.luau" 2>/dev/null
out=$("$chk" "$tmp/dir/t\\temp.luau" 2>&1)
printf '%s\n' "$out" | grep -qF 't\temp.luau:' && ok "backslash path reported literally" || bad "backslash path mangled"

[ $fail -eq 0 ] && echo "HOOK TESTS PASSED" || echo "HOOK TESTS FAILED"
exit $fail
