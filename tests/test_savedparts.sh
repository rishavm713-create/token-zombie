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
export TZ_STATE="$T/st"; printf 'def f():\n    return 1\n' > "$T/m.py"; for i in 1 2 3 4 5 6 7 8; do printf 'def g%s():\n    return %s\n' $i $i >> "$T/m.py"; done
python3 "$D/bin/tzoss_symbols.py" body "$T/m.py" f >/dev/null; grep -q sym-body "$T/st/ledger.json"; ok sym-est-entry $?
seq 1 5000 | python3 "$D/bin/tzoss_contextmode.py" put >/dev/null; grep -q ctx-spill "$T/st/ledger.json"; ok ctx-est-entry $?
rm -rf "$T"; echo "savedparts: pass $pass fail $fail"; [ $fail = 0 ]
