#!/bin/bash
# tz block: save / list / run / show / rm, name + path safety (temp dir, no network)
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
export TZ_STATE="$T/state"; cd "$T"; printf 'echo hello-$1\nexit 3\n' > s.sh
python3 "$D/bin/tz" block save t1 s.sh >/dev/null; ok save $?
python3 "$D/bin/tz" block list | grep -q '^t1 '; ok list $?
out=$(python3 "$D/bin/tz" block run t1 x 2>/dev/null); rc=$?
[ "$out" = "hello-x" ] && [ $rc = 3 ]; ok run-output-and-exit $?
grep -q block-reuse "$T/state/ledger.json"; ok ledger-est-entry $?
python3 "$D/bin/tz" block show t1 | grep -q hello; ok show $?
python3 "$D/bin/tz" block save "../evil" s.sh >/dev/null 2>&1; [ $? = 2 ]; ok bad-name $?
python3 "$D/bin/tz" block run "../../s" >/dev/null 2>&1; [ $? = 2 ]; ok path-escape $?
python3 "$D/bin/tz" block rm t1 >/dev/null; ! python3 "$D/bin/tz" block run t1 >/dev/null 2>&1; ok rm $?
cd /; rm -rf "$T"; echo "block: pass $pass fail $fail"; [ $fail = 0 ]
