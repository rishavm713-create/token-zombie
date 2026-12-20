#!/bin/bash
# Part 4 (setup + lean agent + web snap): recommender, minimal profile, opt-in rules, snapshot refs, secrets never printed. Fake HOME only.
Z="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
export HOME="$T/home"; C="$HOME/.claude"; pass=0; fail=0
ok() { if eval "$2"; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL: $1"; fi; }
tz() { timeout 60 python3 "$Z/bin/tz" "$@" < /dev/null; }
rec() { timeout 60 python3 "$Z/bin/tzcapabilitiesrec.py" "$@" < /dev/null; }
mkdir -p "$C/skills/node-helper" "$C/skills/video-cutter" "$C/skills/token-zombie" "$HOME/proj"
printf -- '---\nname: node-helper\ndescription: javascript typescript node npm package test build help\n---\nx\n' > "$C/skills/node-helper/SKILL.md"
printf -- '---\nname: video-cutter\ndescription: video footage captions edit audio clip shorts\n---\nx\n' > "$C/skills/video-cutter/SKILL.md"
printf -- '---\nname: token-zombie\ndescription: token saving cost\n---\nx\n' > "$C/skills/token-zombie/SKILL.md"
echo '{"name":"app"}' > "$HOME/proj/package.json"
echo '{"mcpServers":{"premiere-pro":{"command":"node"}}}' > "$HOME/.claude.json"

# recommender: keeps the matching skill, parks the other, protects token-zombie, changes nothing
o=$(rec "$HOME/proj"); ok "recommend: node project keeps node-helper" '[[ $o == *"keep loaded (1"*"node-helper"* ]]'
ok "recommend: video skill parked, protected one not listed" 'echo "$o" | grep "^park candidates" | grep -q video-cutter && ! echo "$o" | grep "^park candidates" | grep -q token-zombie'
ok "recommend: says nothing changed, shows mcp" '[[ $o == *"nothing changed"* && $o == *"premiere-pro"* ]] && [ -d "$C/skills/video-cutter" ]'

# minimal profile
o=$(rec minimal); ok "minimal prompt is short and names one tool" '[[ $o == *"one bash tool"* ]] && [ $(printf "%s" "$o" | wc -w) -lt 80 ]'
o=$(rec minimal --check "rename the variable in utils.py"); ok "simple task fits minimal" '[[ $o == *"minimal profile: fits"* ]]'
o=$(rec minimal --check "refactor the whole auth system across all files"); ok "open task keeps full profile" '[[ $o == *"full profile"* ]]'
o=$(rec minimal --check ""); ok "check needs a task" '[[ $o == *"empty task"* ]]'

# opt-in rules skill: off by default, on copies, off removes
ok "rules: source exists, not installed by default" '[ -f "$Z/catalog/optional/tz-clean-code/SKILL.md" ] && [ ! -d "$C/skills/tz-clean-code" ]'
o=$(rec cleanrules on); ok "rules on copies skill" '[[ $o == *"on: copied"* ]] && [ -f "$C/skills/tz-clean-code/SKILL.md" ]'
o=$(rec cleanrules on); ok "rules on twice is a no-op" '[[ $o == *"already on"* ]]'
o=$(rec cleanrules off); ok "rules off removes only its own folder" '[[ $o == *"off: removed"* ]] && [ ! -d "$C/skills/tz-clean-code" ] && [ -d "$C/skills/node-helper" ]'

# web snap: refs for controls, headings, no script, no password value, no input values
cat > "$T/p.html" <<'H'
<html><head><script>var @NAME@ = "@SECRET@";</script></head><body>
<h1>Shop</h1><nav><a href="/cart">Cart</a></nav>
<button>Buy now</button>
<form><input type="password" name="pw" value="hunter2hunter2"><input type="hidden" name="csrf" value="zzz">
<input type="text" placeholder="Search"><input type="submit" value="Go"></form>
<p>Our store ships orders within two business days across the country.</p>
<p>Long paragraph that should not appear without --all flag because it is body text.</p>
<select><option>a</option></select>
</body></html>
H
sed -i.bak -e "s/@NAME@/secret_$(printf token)/" -e "s/@SECRET@/abcdef$(printf 1234567890)/" "$T/p.html" && rm -f "$T/p.html.bak"  # fixture secret built at run time, not stored as a literal
o=$(tz web snap "$T/p.html"); ok "snap: heading and link with ref" '[[ $o == *'"'"'- heading h1 "Shop"'"'"'* && $o == *'"'"'- link "Cart" [ref=e1] -> /cart'"'"'* ]]'
ok "snap: buttons, password, select get refs" '[[ $o == *"button \"Buy now\" [ref=e2]"* && $o == *"(password, value hidden)"* && $o == *"select \"unnamed\" [ref=e"* ]]'
ok "snap: secrets never printed, script skipped, body text hidden" '[[ $o != *hunter2* && $o != *zzz* && $o != *secret_token* && $o != *abcdef* && $o != *"Long paragraph"* ]]'
o=$(tz web snap "$T/p.html" --all); ok "snap --all adds short text" '[[ $o == *"Long paragraph"* && $o != *hunter2* ]]'
o=$(tz web snap "$T/p.html" --max 60); ok "snap respects --max" '[[ $o == *"more lines cut"* ]]'
ok "fetch still works" 'tz web fetch "$T/p.html" --q "ships orders" | grep -q "two business days"'
echo "setup+p4: pass $pass fail $fail"
[ $fail -eq 0 ]
