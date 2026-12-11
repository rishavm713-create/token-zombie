# tz CLI (run `tz help`)
status, forecast, startup, optimize, filter, classify, stats, handoff, resume, skills, capabilities, security, audit, config, report.
Exit codes: 0 ok; 1 failure or RED/no state; 2 usage error; 3 `status` in STOP state.
stored outputs: `tz recall ID [--symbol NAME | --grep P --context N | --lines A-B]`, `tz recall --list`, `tz recall --search WORDS`, `tz recall --forget ID|all`. Without a flag the original comes back with its bytes unchanged, plus one final newline.

project memory: `tz note remember KEY TEXT --type decision|constraint|convention|architecture|task|done|lesson|fact --source S`, `tz note recall QUERY`, `tz note list`, `tz note history KEY`, `tz note forget KEY`, `tz note prune --days N [--yes]`. A changed note keeps its old version in history; a note with the same words is stored once; overlapping notes are reported, not merged.

handoff: `tz handoff --task T --done D --left L --next N --test "cmd" --remember "stable fact"` (flags repeatable). resume: `tz resume [--run-test]`.
State: ~/.claude/token-zombie/ (ledger.json, read caches). Project files: handoffs/.
