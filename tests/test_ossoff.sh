#!/bin/bash
# tz oss off: removes only that tool's own install folder under the oss home; keeps others; refuses symlinks
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) echo "SKIP: ossoff needs symlinks on Windows"; exit 0;; esac
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
export TZ_STATE="$T/st"; export TZ_OSS_HOME="$T/oss"; mkdir -p "$T/oss/ll-venv/bin" "$T/oss/md-venv" "$T/oss/other" "$T/keep"
echo x > "$T/oss/ll-venv/bin/python"; echo y > "$T/keep/precious"; ln -s "$T/keep" "$T/oss/repomix"
python3 "$D/bin/tzoss.py" off llmlingua | grep -q "install removed\|llmlingua: off"; ok off-ok $?
[ ! -e "$T/oss/ll-venv" ]; ok llmlingua-install-gone $?
[ -d "$T/oss/md-venv" ] && [ -d "$T/oss/other" ]; ok other-installs-kept $?
python3 "$D/bin/tzoss.py" off repomix >/dev/null; [ -f "$T/keep/precious" ] && [ -L "$T/oss/repomix" ]; ok symlink-target-untouched $?
python3 "$D/bin/tzoss.py" off ctx >/dev/null; [ -d "$T/oss/other" ]; ok tool-without-install-ok $?
# switched-on tools load at start; nothing is added by default; every tool's guides are readable
S2="$T/st2"; mkdir -p "$S2"; st() { TZ_STATE="$S2" python3 -c "import sys;sys.path.insert(0,'$D/bin');import tzoss;print(tzoss.start_text())"; }
[ -z "$(st)" ]; ok start-text-empty-by-default $?
for n in $(python3 -c "import json;print(*[t['name'] for t in json.load(open('$D/catalog/oss-registry.json'))['tools']])"); do TZ_STATE="$S2" python3 "$D/bin/tzoss.py" on $n >/dev/null; done
out=$(st); all=0; for n in graph mem headroom 100x sym; do echo "$out" | head -1 | grep -q "$n" || all=1; done
ok start-text-names-on-tools $all  # caveman/ponytail/llmlingua: only one at a time
for n in caveman ponytail; do TZ_STATE="$S2" python3 "$D/bin/tzoss.py" on $n >/dev/null; t=$(st); echo "$t" | grep -q tz-lean-rules && ! echo "$t" | grep -q "^name: $n"; ok $n-rules-not-doubled $?; done
[ -n "$(TZ_STATE="$S2" python3 "$D/bin/tzoss.py" run repomix skills)" ]; ok guides-for-vendored-tool $?
rm -rf "$T"; echo "ossoff: pass $pass fail $fail"; [ $fail = 0 ]
