#!/bin/bash
# repo_find_hint: build-type prompt -> one GitHub-first hint per chat; not for questions; pasted text ignored; off switch
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
export HOME="$T"; mkdir -p "$T/.claude/token-zombie"
r=$(python3 - "$D/bin/tz-guard.py" <<'P'
import sys, os, re, json
src = open(sys.argv[1], encoding='utf-8').read()
a = src.index('def own_words'); b = src.index('def pack_idle_off'); c = src.index('def repo_find_hint'); d = src.index('def skill_find_hint')
ns = {'os': os, 'json': json}; exec(src[a:b], ns); exec(src[c:d], ns)
f = ns['repo_find_hint']
build = {'prompt': 'please build a tool that compresses long log output for the agent', 'session_id': 's1'}
print(bool(f(build)), bool(f(build)))                                                    # True then False (once per chat)
print(bool(f({'prompt': 'what does this function do in the file?', 'session_id': 's2'})))   # False
print(bool(f({'prompt': 'fix <pasted_content id="1">build create implement a whole new tool for logs</pasted_content id="1"> thanks ok', 'session_id': 's3'})))  # False
os.environ['TZ_AUTOREPO'] = '0'; print(bool(f({'prompt': 'please build a tool that compresses long log output for the agent', 'session_id': 's4'})))  # False
P
)
[ "$r" = "$(printf 'True False\nFalse\nFalse\nFalse')" ]; ok repofind-once-and-filters $?
rm -rf "$T"; echo "repofind: pass $pass fail $fail"; [ $fail = 0 ]
