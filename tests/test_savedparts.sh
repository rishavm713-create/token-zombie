#!/bin/bash
# one-total saving parts: economizer (EST) + block reuse (EST) fold into usage.json carry; fake homes, no network
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
mkdir -p "$T/repos/proj-abc123/claude"; echo '{"untool":"A,B,C,D,E"}' > "$T/repos/proj-abc123/claude/notices.json"
r=$(PYTHONPATH="$D/bin" python3 -c "
import tzusage
print(tzusage.economizer({'-Users-x-Proj': 10, '-Users-x-Other': 99}, home='$T'))")
[ "$r" = "$((5*12*10))" ]; ok economizer-matches-project-only $?
r=$(PYTHONPATH="$D/bin" python3 -c "
import tzusage
print(tzusage.economizer({'-Users-x-Other': 5}, home='$T/none'))")
[ "$r" = "0" ]; ok no-te-installed $?
rm -rf "$T"; echo "savedparts: pass $pass fail $fail"; [ $fail = 0 ]
