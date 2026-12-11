#!/bin/bash
# Full v0.1 suite: sums real pass/fail counts of every test script. Run: bash tests/run_all.sh
export TZ_UPDATE_BG=0  # tests never start the real background update check (network downloads)
export TZ_DEDUPE=0  # existing tests replay identical payloads on purpose; dedupe has its own test (test_dedupe)
R="$(cd "$(dirname "$0")/.." && pwd)"; DOCS="docs/BUILD-LOG.md docs/DEVELOPMENT-STATE.md docs/HANDOFF.md docs/NEXT-SESSION.md"
CLEAN=""; for f in $DOCS; do git -C "$R" diff --quiet -- "$f" 2>/dev/null && CLEAN="$CLEAN $f"; done  # tests rewrite these; restore the ones that were clean
# Git Bash on Windows: pwd gives /d/a/..., which Windows Python cannot open; use D:/a/... (works in both)
# MSYS also rewrites an inherited TMPDIR back to /d/... when bash starts, so mktemp paths must be converted here too.
# PYTHONUTF8: same as bin/tzpy (Windows Python would otherwise read/write cp1252).
case "$(uname -s)" in MINGW*|MSYS*) pwd() { builtin pwd -W; }; export -f pwd; export TMPDIR="$(cygpath -m "${TMPDIR:-/tmp}")" PYTHONUTF8=1;; esac
export TMPDIR="$(mktemp -d)"; trap 'rm -rf "$TMPDIR"' EXIT  # tests leave temp dirs behind: give them one folder and delete it at the end
D="$(cd "$(dirname "$0")" && pwd)"; P=0; F=0; S=0
for t in test_benchplan test_memwin test_oss_wins test_tz test_continuity test_usage test_opt test_cap test_cli test_install test_bench test_auto test_ab test_sup test_e2e test_install2 test_hard test_status_read test_modes test_plugin test_host test_dash2 test_repo test_live test_out test_vet test_smoke test_next test_cont test_ondemand test_rework test_hooklive test_gaps test_jsskel test_price test_attr test_codex test_policy test_dedupe test_replay test_split test_cost test_agent test_upgrade test_gate2 test_worktree_own test_repo_intel test_gaps_p1 test_full_understand test_full_agents test_full_quality test_full_workflow test_rollback test_killgroup test_barguard test_autohandoff test_autonote test_auto2 test_update test_update_clean test_graph test_lean test_session test_trap test_v21 test_tzscripts test_tzwarn test_tzaudit test_oss_graph_license test_oss_registry_defaults test_oss_a test_oss_b test_oss_c test_deny test_tzdo test_publicbench test_memory_engine test_slop test_upstream_source_map test_upstream_manifest; do
  [ -f "$D/$t.sh" ] || continue
  # TZ_SHARD=i/n (CI): run every n-th file, offset i-1; test_v21 runs in every shard and splits its own files the same way
  k=$((${k:--1}+1)); if [ -n "${TZ_SHARD:-}" ] && [ "$t" != test_v21 ] && [ $((k % ${TZ_SHARD#*/})) != $((${TZ_SHARD%/*} - 1)) ]; then continue; fi
  TO=""; command -v timeout >/dev/null && TO="timeout ${TZ_SUITE_TIMEOUT:-1800}"
  out=$($TO bash "$D/$t.sh" 2>&1); rc=$?; [ $rc = 124 ] && out="$out
FAIL: $t timed out after ${TZ_SUITE_TIMEOUT:-1800}s (hang)
pass 0 fail 1"; echo "$out" | grep -E '^(FAIL|SKIP)' ; S=$((S+$(echo "$out" | grep -c '^SKIP'))); line=$(echo "$out" | grep -E 'pass[ :]+[0-9]+' | tail -1)
  p=$(echo "$line" | sed -E 's/.*pass[ :]+([0-9]+).*/\1/'); f=$(echo "$line" | sed -E 's/.*fail[ :]+([0-9]+).*/\1/')
  # A test script that exits non-zero without printing a pass/fail summary must still fail the suite.
  if [ "$rc" != 0 ] && [ "${f:-0}" = 0 ]; then
    f=1
    echo "FAIL: $t exited $rc without a pass/fail summary"
    [ -n "$out" ] && echo "$out" | tail -60 | sed "s/^/  | $t | /"
  fi
  echo "$t: $line"; P=$((P+${p:-0})); F=$((F+${f:-0}))
  [ -n "$TZ_SUITE_VERBOSE" ] && [ "${f:-0}" != 0 ] && echo "$out" | tail -${TZ_SUITE_VERBOSE_LINES:-60} | sed "s/^/  | $t | /"  # CI diagnostics: context of a failing file
done
[ -n "$CLEAN" ] && git -C "$R" checkout -- $CLEAN 2>/dev/null
echo "TOTAL pass $P fail $F skip $S (skips are not counted as passes)"; [ $F = 0 ]
