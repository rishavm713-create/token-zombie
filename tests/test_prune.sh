#!/bin/bash
# tzprune: old per-session files go, new ones and other files stay, once-a-day stamp, symlinks untouched
set -u; D="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); pass=0; fail=0
ok() { if [ "$2" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1"; fi; }
S="$T/st"; mkdir -p "$S"; U=11111111-2222-3333-4444-555555555555
touch "$S/live-$U.json" "$S/churn-$U.json" "$S/agents-$U.json" "$S/keep-me.json" "$S/ledger.json" "$S/act.json.99.tmp" "$S/new-$U.json"
for f in "live-$U.json" "churn-$U.json" "agents-$U.json" "act.json.99.tmp"; do touch -t 202601010000 "$S/$f"; done
ln -s "$T" "$S/linked-$U.json"; touch -h -t 202601010000 "$S/linked-$U.json" 2>/dev/null
n=$(PYTHONPATH="$D/bin" python3 -c "import tzprune;print(tzprune.prune('$S'))")
[ "$n" = 4 ]; ok removed-4-old $?
[ -f "$S/new-$U.json" ] && [ -f "$S/keep-me.json" ] && [ -f "$S/ledger.json" ]; ok kept-new-and-other $?
[ -L "$S/linked-$U.json" ] && [ -d "$T" ]; ok symlink-untouched $?
touch -t 202601010000 "$S/new-$U.json"; n=$(PYTHONPATH="$D/bin" python3 -c "import tzprune;print(tzprune.prune('$S'))")
[ "$n" = 0 ] && [ -f "$S/new-$U.json" ]; ok once-a-day $?
n=$(PYTHONPATH="$D/bin" python3 -c "import tzprune;print(tzprune.prune('$S', force=True))")
[ "$n" = 1 ]; ok force-prunes-now $?
PYTHONPATH="$D/bin" python3 -c "import tzprune;print(tzprune.prune('/nonexistent/x'))" | grep -q '^0$'; ok missing-folder-no-crash $?
rm -rf "$T"; echo "prune: pass $pass fail $fail"; [ $fail = 0 ]
