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
echo 'echo tampered' > handoffs/blocks/t2.sh 2>/dev/null; mkdir -p handoffs/blocks; echo 'echo evil' > handoffs/blocks/t2.sh
python3 "$D/bin/tz" block run t2 >/dev/null 2>&1; [ $? = 3 ]; ok untrusted-block-refused $?
python3 "$D/bin/tz" block trust t2 >/dev/null; [ "$(python3 "$D/bin/tz" block run t2 2>/dev/null)" = evil ]; ok trust-then-run $?
echo 'echo changed' > handoffs/blocks/t2.sh; python3 "$D/bin/tz" block run t2 >/dev/null 2>&1; [ $? = 3 ]; ok changed-block-refused $?
printf 'echo x\n' > outside.sh; ln -s "$T/outside.sh" handoffs/blocks/t3.sh
python3 "$D/bin/tz" block run t3 >/dev/null 2>&1; [ $? = 2 ]; ok symlink-run-refused $?
python3 "$D/bin/tz" block save t3 s.sh >/dev/null 2>&1; [ $? = 2 ]; ok symlink-save-refused $?
[ "$(cat outside.sh)" = "echo x" ]; ok outside-file-untouched $?
cd /; rm -rf "$T"; echo "block: pass $pass fail $fail"; [ $fail = 0 ]
