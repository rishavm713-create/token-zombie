#!/bin/bash
# tz verbosity: level from fake logs, apply/off, start-up line only when applied, bad logs never crash
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
export TZ_STATE="$T/st"; mkdir -p "$T/proj/p1" "$TZ_STATE"
python3 - "$T/proj/p1/a.jsonl" <<'P'
import json, sys
L = [{'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': 'word ' * 300}]}} for _ in range(5)]
open(sys.argv[1], 'w').write('\n'.join(json.dumps(x) for x in L) + '\nnot json\n')
P
r=$(PYTHONPATH="$D/bin" python3 -c "
import tzverbosity as v
w,c,n=v.scan('$T/proj'); print(v.level(w,c)[0], n)")
[ "$r" = "brief 1" ]; ok long-replies-brief $?
r=$(PYTHONPATH="$D/bin" python3 -c "
import tzverbosity as v; print(v.level([20,30,25],0)[0], v.level([20,30,25],4)[0], v.level([],0)[0])")
[ "$r" = "normal brief normal" ]; ok short-normal-interrupts-brief $?
PYTHONPATH="$D/bin" python3 -c "import tzverbosity as v; print(repr(v.line()))" | grep -q "''"; ok no-line-before-apply $?
echo '{"level":"brief","cap":150,"median":300,"cut":0,"ts":'$(date +%s)'}' > "$TZ_STATE/verbosity.json"
PYTHONPATH="$D/bin" python3 -c "import tzverbosity as v; print(v.line())" | grep -q "under 150 words"; ok line-after-apply $?
python3 "$D/bin/tz" verbosity off >/dev/null; [ ! -f "$TZ_STATE/verbosity.json" ]; ok off-removes $?
echo 'garbage' > "$TZ_STATE/verbosity.json"; PYTHONPATH="$D/bin" python3 -c "import tzverbosity as v; print(repr(v.line()))" | grep -q "''"; ok corrupt-state-no-crash $?
rm -rf "$T"; echo "verbosity: pass $pass fail $fail"; [ $fail = 0 ]
