#!/bin/bash
# tests for bin/tzoss_{graph,mem,contextmode,symbols}.py. Free, local, no network, no model calls.
# WRITTEN, NOT RUN (owner rule 2026-12-06: no tests until the owner says so).
export TZ_STATE="$(mktemp -d)"  # tests never write the real ledger
set -u
cd "$(dirname "$0")/.." || exit 1
B=bin; T=$(mktemp -d); export TZ_HOME="$T/home" TZ_OSS_HOME="$T/none"; pass=0; fail=0
ok(){ if [ "$1" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL: $2"; fi; }
has(){ grep -q -- "$1" <<<"$2"; }

# registry defaults: every optional upstream adapter must start OFF
o=$(python3 bin/tzoss.py status); if grep -q ' ON ' <<<"$o"; then ok 1 "all OSS adapters default off"; else ok 0 "all OSS adapters default off"; fi
python3 bin/tzoss.py run ponytail rules >/dev/null 2>&1; [ $? -ne 0 ]; ok $? "OSS adapter run blocked until explicitly enabled"
python3 bin/tzoss.py on ponytail >/dev/null; python3 bin/tzoss.py run ponytail rules | grep -q .; ok $? "OSS adapter runs after explicit enable"
python3 bin/tzoss.py off ponytail >/dev/null; python3 bin/tzoss.py status | grep -q 'ponytail.*off'; ok $? "OSS adapter can be disabled again"

# graph adapter: missing tools reported, refusals, howto
o=$(python3 $B/tzoss_graph.py status); has "not installed" "$o"; ok $? "graph status"
o=$(python3 $B/tzoss_graph.py run tokensave install 2>&1); has "not installed" "$o"; ok $? "graph run missing tool"
mkdir -p "$T/none/bin"; printf '#!/bin/sh\necho "$TOKENSAVE_TELEMETRY $DO_NOT_TRACK $*"\n' > "$T/none/bin/tokensave"; chmod +x "$T/none/bin/tokensave"
o=$(python3 $B/tzoss_graph.py run tokensave install 2>&1); has refused "$o"; ok $? "graph refuses install"
case "$OSTYPE" in msys*|cygwin*) echo "SKIP graph telemetry (Windows cannot run the #!/bin/sh fake)";; *) o=$(python3 $B/tzoss_graph.py run tokensave status); has "off 1 status" "$o"; ok $? "graph telemetry env forced off";; esac
o=$(python3 $B/tzoss_graph.py howto); has "tz graph" "$o"; ok $? "graph howto"

# mem adapter: plan gate
python3 $B/tzoss_mem.py init "$T/plan" >/dev/null; [ -f "$T/plan/task_plan.md" ]; ok $? "mem init"
python3 $B/tzoss_mem.py gate "$T/plan" >/dev/null; [ $? = 1 ]; ok $? "mem gate fails on fresh plan"
sed -i.bak -E -e "s/\*\*Status:\*\* (pending|in_progress)/**Status:** complete/" -e 's/- \[ \]/- [x]/' "$T/plan/task_plan.md"
python3 $B/tzoss_mem.py gate "$T/plan" >/dev/null; ok $? "mem gate passes when all complete"
o=$(python3 $B/tzoss_mem.py claude-mem); has "not wired" "$o"; ok $? "mem claude-mem note"

# contextmode: small passes through, big is stored, search/show work
o=$(python3 $B/tzoss_contextmode.py run -- echo hi); [ "$o" = hi ]; ok $? "ctx small passthrough"
o=$(python3 -c "print('\n'.join('line %d needle%d' % (i, i) for i in range(500)))" | python3 $B/tzoss_contextmode.py put); has "stored" "$o"; ok $? "ctx big stored"
id=$(sed -n 's/^\[stored \([0-9a-f]*\):.*/\1/p' <<<"$o")
o=$(python3 $B/tzoss_contextmode.py search "$id" needle321); has "needle321" "$o"; ok $? "ctx search"
o=$(python3 $B/tzoss_contextmode.py show "$id" 5 6); has "5: line 4" "$o"; ok $? "ctx show"
python3 $B/tzoss_contextmode.py show "../x" 1 2 >/dev/null; [ $? = 1 ]; ok $? "ctx rejects bad id"

# symbols: outline, body, dry-run vs apply, parse guard, ambiguity
cat > "$T/m.py" <<'PY'
class A:
    def f(self):
        return 1

    def g(self):
        return 2


def f():
    return 3
PY
o=$(python3 $B/tzoss_symbols.py outline "$T/m.py"); has "function A.f 2-3" "$o"; ok $? "sym outline"
o=$(python3 $B/tzoss_symbols.py body "$T/m.py" A.g); has "return 2" "$o"; ok $? "sym body"
python3 $B/tzoss_symbols.py body "$T/m.py" f >/dev/null; [ $? = 1 ]; ok $? "sym ambiguous refused"
before=$(cksum < "$T/m.py")
printf 'def g(self):\n    return 20\n' | python3 $B/tzoss_symbols.py replace "$T/m.py" A.g >/dev/null; [ "$before" = "$(cksum < "$T/m.py")" ]; ok $? "sym dry run no write"
printf '    def g(self):\n        return 20\n' | python3 $B/tzoss_symbols.py replace "$T/m.py" A.g --apply >/dev/null; grep -q "return 20" "$T/m.py"; ok $? "sym apply"
printf '    def g(:\n' | python3 $B/tzoss_symbols.py replace "$T/m.py" A.g --apply >/dev/null; [ $? = 1 ]; ok $? "sym refuses unparsable"
printf 'function foo() {\n  return 1;\n}\nfoo();\n' > "$T/a.js"
o=$(python3 $B/tzoss_symbols.py outline "$T/a.js"); has "def foo 1-3" "$o"; ok $? "sym js outline"
o=$(python3 $B/tzoss_symbols.py refs foo "$T"); has "a.js:4" "$o"; ok $? "sym refs"

rm -rf "$T"; echo "oss-b: $pass passed, $fail failed"; [ "$fail" = 0 ]
