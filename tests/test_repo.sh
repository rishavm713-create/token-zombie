#!/bin/bash
# Publish-readiness checks: required files, hygiene scrub, README vs manifests. Read-only.
Z="$(cd "$(dirname "$0")/.." && pwd)"; pass=0; fail=0; cd "$Z"
ok() { if eval "$2"; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL: $1"; fi; }
for f in README.md LICENSE .github/CONTRIBUTING.md .github/SECURITY.md CHANGELOG.md docs/COMPAT.md .github/ISSUE_TEMPLATE/bug_report.md .github/ISSUE_TEMPLATE/feature_request.md .github/ISSUE_TEMPLATE/config.yml .github/workflows/ci.yml; do
  ok "exists $f" '[ -s "$f" ]'; done
ok "LICENSE is Apache 2.0, NOTICE keeps SUTRA INTELLIGENCE credit, earlier MIT text is kept" 'grep -q "Apache License" LICENSE && grep -q "END OF TERMS AND CONDITIONS" LICENSE && grep -q "SUTRA INTELLIGENCE" NOTICE && grep -q "Permission is hereby granted" docs/legal/LICENSE-MIT-earlier-releases'
ok "CHANGELOG has 0.3.0" 'grep -q "v0.3.0" CHANGELOG.md'
ok "COMPAT says EXPERIMENTAL" 'grep -q EXPERIMENTAL docs/COMPAT.md'
ok "ci runs tests/run_all.sh" 'grep -q "bash tests/run_all.sh" .github/workflows/ci.yml'
ok "ci covers ubuntu + macos, checkout@v7, contents: read" 'grep -q ubuntu-latest .github/workflows/ci.yml && grep -q macos-latest .github/workflows/ci.yml && grep -qE "actions/checkout@[0-9a-f]{40} # v7" .github/workflows/ci.yml && grep -q "contents: read" .github/workflows/ci.yml'
# Public facts stay in sync (2026-12-08: a stale "daily", a stale video length and a 3-line README intro slipped through)
PUB="README.md docs/index.html docs/llms.txt docs/*.md docs/legal/*.md .github/*.md .claude-plugin/plugin.json"
ok "no public text calls the update check daily (it is weekly, off by default)" '! grep -niE "daily (github )?(tool-)?update|update check (runs )?(once a day|daily)|tool version check once a day" $PUB >/dev/null 2>&1'
ok "video length is the same on the website and in the README" 'a=$(grep -oE "See it in [0-9]+ seconds" docs/index.html | grep -oE "[0-9]+"); b=$(grep -oE "ZOMBIE in [0-9]+ seconds" README.md | grep -oE "[0-9]+"); [ -n "$a" ] && [ "$a" = "$b" ]'
ok "README intro: every visible line fits on one line (<= 100 chars)" 'python3 tests/readme_intro_width.py README.md >/dev/null'
ok "REFERENCE.md has no hard-coded test count (it drifts; TEST_EVIDENCE has it)" '! grep -E "Test suite.*[0-9]{4} pass" docs/REFERENCE.md >/dev/null'
# tracked + untracked-not-ignored files
FILES=$(git ls-files --cached --others --exclude-standard 2>/dev/null)
ok "file list non-empty" '[ -n "$FILES" ]'
ok "no .log files" '! echo "$FILES" | grep -q "\.log$"'
SELF=tests/test_repo.sh; TXT=$(echo "$FILES" | grep -v "^$SELF$" | grep -v '\.png$' | grep -v '^third_party/')
scan() { echo "$TXT" | while read -r f; do [ -f "$f" ] && grep -IlE "$1" "$f"; done; }
ok "no /Users/ paths" '[ -z "$(scan "/Users/")" ]'
ok "no /home/<name> paths" '[ -z "$(scan "/home/[a-z]")" ]'
ok "no rishavskillverse" '[ -z "$(scan "rishavskillverse")" ]'
ok "no private keys" '[ -z "$(scan "BEGIN .*PRIVATE KEY")" ]'
# test_status_read.sh holds a synthetic fake key to test log redaction; allowed there only
ok "no gho_/ghp_/sk-ant- tokens" '[ -z "$(scan "gho_[A-Za-z0-9]|ghp_[A-Za-z0-9]|sk-ant-[A-Za-z0-9]" | grep -vx tests/test_status_read.sh)" ]'
# README vs manifests
ok "README install line matches manifests" 'python3 - <<PY
import json,re
p=json.load(open(".claude-plugin/plugin.json")); m=json.load(open(".claude-plugin/marketplace.json")); r=open("README.md").read()
assert p["name"]==m["name"]==m["plugins"][0]["name"]
assert "claude plugin marketplace add rishavm713-create/%s" % m["name"] in r
assert "claude plugin install %s@%s" % (p["name"],m["name"]) in r
PY'
ok "package and plugin say Apache-2.0" 'python3 -c "import json;assert all(json.load(open(f))[\"license\"]==\"Apache-2.0\" for f in (\".claude-plugin/plugin.json\",\"package.json\"))"'
ok "README images exist" 'python3 - <<PY
import re,os
r=open("README.md").read(); imgs=re.findall(r"(?:\]\(|src=\")(docs/img/[^)\"]+\.(?:png|svg))",r)
assert imgs and all(os.path.isfile(i) for i in imgs),imgs
PY'
echo "pass $pass fail $fail"; [ $fail = 0 ]
