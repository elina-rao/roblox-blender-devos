#!/bin/sh
# Tests for hooks/scripts/luau-check.sh. Usage: hooks/tests/test_luau_check.sh
cd "$(dirname "$0")" || exit 1
chk=../scripts/luau-check.sh
fail=0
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

[ $fail -eq 0 ] && echo "HOOK TESTS PASSED" || echo "HOOK TESTS FAILED"
exit $fail
