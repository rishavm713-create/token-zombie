#!/usr/bin/env bash
# oss-a adapter tests: free, local, no network, no model call. WRITTEN, NOT RUN yet (owner rule 2026-12-06).
export TZ_STATE="$(mktemp -d)"  # tests never write the real ledger
set -u
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
fail=0; np=0; ok(){ echo "PASS $1"; np=$((np+1)); }; bad(){ echo "FAIL $1"; fail=1; }
for f in bin/tzoss_{caveman,ponytail,repomix,markitdown,llmlingua,loopkit}.py; do python3 -m py_compile "$f" && python3 "$f" --help >/dev/null && ok "help $f" || bad "help $f"; done
printf 'Use `rm -x` on https://x.io/a now.\n\n```sh\necho 1\n```\n' > "$T/o.md"
cp "$T/o.md" "$T/same.md"; printf 'Use rm now.\n' > "$T/lossy.md"
python3 bin/tzoss_caveman.py validate "$T/o.md" "$T/same.md" >/dev/null && ok caveman-valid || bad caveman-valid
python3 bin/tzoss_caveman.py validate "$T/o.md" "$T/lossy.md" >/dev/null && bad caveman-catches-loss || ok caveman-catches-loss
python3 bin/tzoss_caveman.py detect "$T/o.md" | grep -q . && ok caveman-detect || bad caveman-detect
python3 bin/tzoss_caveman.py rules | grep -qi caveman && ok caveman-rules || bad caveman-rules
for t in caveman ponytail; do
  n=$(python3 bin/tzoss_$t.py skills | wc -l); c=$(python3 bin/tzoss_$t.py commands | wc -l)
  [ "$n" -ge 2 ] && [ "$c" -ge 2 ] && ok "$t lists skills and commands" || bad "$t lists skills and commands"
  all=1; for s in $(python3 bin/tzoss_$t.py skills); do python3 bin/tzoss_$t.py skill "$s" | grep -q . || all=0; done
  [ $all = 1 ] && ok "$t prints every skill" || bad "$t prints every skill"
  python3 bin/tzoss_$t.py skill ../../x >/dev/null && bad "$t refuses unknown name" || ok "$t refuses unknown name"
done
for x in "https://github.com/a/b" ". --remote a/b" ". a/b"; do python3 bin/tzoss_repomix.py run $x >/dev/null 2>"$T/err"; grep -qE "refused" "$T/err" && ok "repomix refuses $x" || bad "repomix refuses $x"; done
for x in "--use-doc . " "-p x" "http://example.com/a"; do python3 bin/tzoss_markitdown.py run $x >/dev/null 2>"$T/err"; grep -q refused "$T/err" && ok "markitdown refuses $x" || bad "markitdown refuses $x"; done
python3 bin/tzoss_ponytail.py rules | grep -q . && ok ponytail-rules || bad ponytail-rules
python3 bin/tzoss_ponytail.py map bin | grep -q . && ok ponytail-map || bad ponytail-map
python3 bin/tzoss_repomix.py pack github/repo >/dev/null 2>&1 && bad repomix-refuses-remote || ok repomix-refuses-remote
mkdir "$T/d"; echo 'def f(): pass' > "$T/d/a.py"
o=$(python3 bin/tzoss_repomix.py pack "$T/d" --max-kb 5 2>&1); case "$o" in *"not installed"*|*"not found"*) echo "SKIP repomix-pack (tool not installed)";; *) printf "%s" "$o" | grep -q "a.py" && ok repomix-pack || bad repomix-pack;; esac
printf '<h1>Hi</h1><p>x</p>' > "$T/a.html"
o=$(python3 bin/tzoss_markitdown.py convert "$T/a.html" 2>&1); case "$o" in *"not installed"*|*"not found"*) echo "SKIP markitdown (tool not installed)";; *) printf "%s" "$o" | grep -q "# Hi" && ok markitdown || bad markitdown;; esac
o=$(python3 bin/tzoss_llmlingua.py check 2>&1); case "$o" in *"not installed"*|*"not found"*) echo "SKIP llmlingua-import (tool not installed)";; *) printf "%s" "$o" | grep -q "import ok" && ok llmlingua-import || bad llmlingua-import;; esac
python3 bin/tzoss_loopkit.py smoke | grep -q "0 harness errors" && ok loopkit-smoke || bad loopkit-smoke
grep -qi "fail open" skills/tz-tool-eval/SKILL.md && grep -qi "merge subagents" skills/tz-delegate/SKILL.md && ok skill-text || bad skill-text
echo "oss_a: pass $np fail $fail"; exit $fail
