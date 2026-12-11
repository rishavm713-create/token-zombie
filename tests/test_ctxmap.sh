#!/bin/bash
# tz ctxmap: kinds, per-tool results, old heavy results (fake chat log, no network)
export TZ_STATE="$(mktemp -d)"  # tests never write the real ledger
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
python3 - "$T/c.jsonl" <<'P'
import json,sys
L=[{'type':'user','message':{'role':'user','content':'hello'}},
   {'type':'assistant','message':{'role':'assistant','content':[{'type':'tool_use','id':'a','name':'Read','input':{'f':'x'}}]}},
   {'type':'user','message':{'role':'user','content':[{'type':'tool_result','tool_use_id':'a','content':'x'*20000}]}}]
for i in range(25):
    L.append({'type':'assistant','message':{'role':'assistant','content':[{'type':'text','text':'ok'}]}})
open(sys.argv[1],'w').write('\n'.join(json.dumps(x) for x in L))
P
out=$(python3 "$D/bin/tz" ctxmap --transcript "$T/c.jsonl" 2>&1)
echo "$out" | grep -q "tool results" ; ok kinds $?
echo "$out" | grep -q "Read 5,000" ; ok per-tool $?
echo "$out" | grep -q "old heavy results (>20" ; ok stale $?
python3 "$D/bin/tz" ctxmap --transcript /nonexistent >/dev/null 2>&1; [ $? = 2 ]; ok missing $?
printf '5\n[1,2]\nnull\n' > "$T/o.jsonl"; python3 "$D/bin/tz" ctxmap --transcript "$T/o.jsonl" >/dev/null 2>&1; ok non-object-json-lines $?
rm -rf "$T"; echo "ctxmap: pass $pass fail $fail"; [ $fail = 0 ]
