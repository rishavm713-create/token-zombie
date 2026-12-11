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
mkdir -p "$T/proj"; for i in $(seq 1 40); do seq 1 300 > "$T/proj/f$i.py"; done
PYTHONPATH="$D/bin" python3 -c "
import tzsave; print(tzsave.src_chars('$T/proj'))" | grep -q '^[1-9]'; ok src-chars $?
PYTHONPATH="$D/bin" python3 -c "
import tzsave; tzsave.est('map-graph', 5000, 't'); tzsave.est('map-graph', -5, 't')"; grep -c map-graph "$T/st/ledger.json" | grep -q '^1$'; ok est-writer-skips-negative $?
r=$(python3 - "$D/bin/tz-guard.py" <<'P'
import sys
src=open(sys.argv[1]).read(); i=src.index('def own_words'); j=src.index('def pack_idle_off'); ns={}; exec(src[i:j],ns)
print('captions' in ns['own_words']({'prompt':'fix <pasted_content id="1">captions shorts</pasted_content id="1"> now'}), 'fix' in ns['own_words']({'prompt':'Fix this'}))
P
)
[ "$r" = "False True" ]; ok pasted-text-ignored-by-packs $?
mkdir -p "$T/h/.headroom"; NOW=$(python3 -c "import datetime;print(datetime.datetime.now(datetime.timezone.utc).isoformat())")
printf '{"v":2,"ts":"%s","saved":3296}\nnot json\n{"v":2,"ts":"2020-01-01T00:00:00+00:00","saved":999}\n{"v":2,"ts":"%s","saved":"x"}\n' "$NOW" "$NOW" > "$T/h/.headroom/savings_events.jsonl"
r=$(PYTHONPATH="$D/bin" python3 -c "
import tzusage,time;print(tzusage.headroom(time.time()-86400, home='$T/h'), tzusage.headroom(0, home='$T/none'))")
[ "$r" = "3296 0" ]; ok headroom-reader-window-and-bad-lines $?
rm -rf "$T"; echo "savedparts: pass $pass fail $fail"; [ $fail = 0 ]
