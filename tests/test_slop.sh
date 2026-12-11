#!/bin/bash
# tz slop: corrections log with weekly count, and the not-done-yet list
R="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); cd "$T" || exit 1; P=0; F=0
ok(){ if [ "$2" = 0 ]; then echo "ok $1"; P=$((P+1)); else echo "FAIL $1"; F=$((F+1)); fi; }
tz(){ python3 "$R/bin/tz" slop "$@"; }
tz | grep -q "no corrections"; ok "empty meter" $?
tz add "button color undone; token=abcdef123456 never hardcode" | grep -q "created learnings.md"; ok "first add creates file" $?
! grep -q abcdef123456 learnings.md; ok "secret redacted" $?
tz add "second fix" >/dev/null; tz | grep -q "0 0 0 2  (rising"; ok "weekly count rising" $?
[ "$(grep -c '^- ' learnings.md)" = 2 ] && [ "$(grep -c '^# Learnings' learnings.md)" = 1 ]; ok "one header, two lines" $?
echo "- 2026-13-99 broken date" > learnings.md; tz >/dev/null 2>&1; ok "bad date does not crash" $?
tz impossible add "migrate auth" "no test for it" --why no-check >/dev/null; tz impossible | grep -q "\[no-check\] asked: migrate auth"; ok "not-done entry listed" $?
tz impossible add "x" "y" --why lazy >/dev/null; [ $? = 2 ]; ok "unknown reason rejected" $?
tz add >/dev/null; [ $? = 2 ]; ok "add without text rejected" $?
python3 "$R/bin/tz" note recall "button color hardcode" >/dev/null; echo "- 2026-12-11 never hardcode the button color" > learnings.md; HOME="$T/h" python3 "$R/bin/tz" note recall "button hardcode" | grep -q "never hardcode the button"; ok "note recall finds a correction" $?
HOME="$T/h" python3 "$R/bin/tz" note recall "migrate auth test" | grep -q "migrate auth"; ok "note recall finds a not-done task" $?
rm -rf "$T"; echo "slop: pass $P fail $F"; [ $F = 0 ]
