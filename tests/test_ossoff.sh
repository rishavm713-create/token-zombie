#!/bin/bash
# tz oss off: removes only that tool's own install folder under the oss home; keeps others; refuses symlinks
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) echo "ossoff: skipped on Windows (needs symlinks)"; exit 0;; esac
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
export TZ_STATE="$T/st"; export TZ_OSS_HOME="$T/oss"; mkdir -p "$T/oss/ll-venv/bin" "$T/oss/md-venv" "$T/oss/other" "$T/keep"
echo x > "$T/oss/ll-venv/bin/python"; echo y > "$T/keep/precious"; ln -s "$T/keep" "$T/oss/repomix"
python3 "$D/bin/tzoss.py" off llmlingua | grep -q "install removed\|llmlingua: off"; ok off-ok $?
[ ! -e "$T/oss/ll-venv" ]; ok llmlingua-install-gone $?
[ -d "$T/oss/md-venv" ] && [ -d "$T/oss/other" ]; ok other-installs-kept $?
python3 "$D/bin/tzoss.py" off repomix >/dev/null; [ -f "$T/keep/precious" ] && [ -L "$T/oss/repomix" ]; ok symlink-target-untouched $?
python3 "$D/bin/tzoss.py" off ctx >/dev/null; [ -d "$T/oss/other" ]; ok tool-without-install-ok $?
rm -rf "$T"; echo "ossoff: pass $pass fail $fail"; [ $fail = 0 ]
