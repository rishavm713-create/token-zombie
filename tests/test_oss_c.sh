#!/bin/bash
# oss-c: free, offline. Written, NOT RUN yet (owner rule 2026-12-06).
export TZ_STATE="$(mktemp -d)"  # tests never write the real ledger
Z="$(cd "$(dirname "$0")/.." && pwd)"; pass=0; fail=0
ok() { if eval "$2"; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL: $1"; fi; }
o=$(python3 "$Z/bin/tzoss_cachetax.py" plan --minutes 30 --ctx 200000); ok "short idle: no pings" '[[ $o == *"no pings needed"* && $o == *"OFF"* ]]'
o=$(python3 "$Z/bin/tzoss_cachetax.py" plan --minutes 120 --ctx 200000 --model opus-5-5); ok "long idle: plan with costs" '[[ $o == *"ping(s)"* && $o == *"cold rewrite"* ]]'
python3 "$Z/bin/tzoss_cachetax.py" plan --minutes 5 --ctx 1000 --model nope 2>/dev/null; ok "unknown model refused" '[ $? -ne 0 ]'
o=$(echo '{"model":{"display_name":"Opus"},"cwd":"'$Z'","context_window":{"current_usage":{"input_tokens":100000},"context_window_size":200000}}' | python3 "$Z/bin/tzoss_hud.py"); ok "hud 50%" '[[ $o == *"Opus"* && $o == *"50%"* ]]'
o=$(echo 'junk' | python3 "$Z/bin/tzoss_hud.py"); ok "hud bad input no crash" '[ $? -eq 0 ]'
TZ_LLAMA_MODEL=/nope python3 "$Z/bin/tzoss_llama.py" classify --labels a,b x 2>/dev/null; ok "llama bad model refused" '[ $? -ne 0 ]'
python3 "$Z/bin/tzoss_llama.py" classify --labels 'a;b' x 2>/dev/null; ok "llama bad label refused" '[ $? -ne 0 ]'
python3 "$Z/bin/tzoss_headroom.py" 2>/dev/null; ok "headroom needs status arg" '[ $? -ne 0 ]'
ok "perm skill has items 8-12" 'grep -q "^12\. " "$Z/skills/tz-permissions/SKILL.md"'
for t in cache-tax claude-hud security-audit-skill harness2 headroom llama.cpp; do ok "$t LICENSE" '[ -s "$Z/third_party/$t/LICENSE" ]'; done
echo "oss_c: pass $pass fail $fail"; [ $fail = 0 ]
