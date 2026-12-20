# Changelog
## v2.8.4 (2026-12-21)
- Security hardening for the HOL Guard scanner: no high or medium findings in our own code (local scan 91/A, was 84/B). Dashboard and companion token handling now use standard URL parsing; test fixtures no longer hold secret-looking literals; added a lockfile and a pinned scanner workflow with Dependabot.
- Fixed a test that began failing when its fixture date aged out, and the README credit footer test; CI is green again on macOS, Linux and Windows.
- Directory fields (icon, documentation, support, privacy, terms, keywords) added to the plugin manifest; Star History chart in the README.

## v2.8.3 (2026-12-13)
- The plugin now updates itself: on by default, once a day in the background, used after a restart. Turn it off with `/token-zombie:tz selfupdate off`.
- On an older copy, update once by hand: `claude plugin marketplace update token-zombie && claude plugin update token-zombie@token-zombie`.

## v2.8.2 (2026-12-13)
Security release. Please update.
- A file in an opened project (such as `json.py` or an `aider/` folder) could run as you. Fixed.
- A project could make hooks write or read files outside it through links. Fixed.
- Handoff notes now redact recognised passwords and keys; the `tz_verify` tool no longer runs project code.
- Hardened the command guard, web address check, skill checker, decoys and installer; pinned GitHub actions.
- New `tz mem check` (report-only note health check), new README artwork and one-command install.

## v2.8.1 (2026-12-12)
- Core rules upgraded with the merged reply and code rules; README and website list the rule set.
- New `tz-compress-rules`: keep big output small without losing it.
- A switched-on caveman or ponytail no longer loads its own rules on top of TZ's merged set.

## v2.8.0 (2026-12-12)
- New rule sets: `tz-lean-rules` (short replies and lean code in one), `tz-plan-files` (plans that survive /clear), `tz-build-blocks` (checked blocks and judge rounds); key points added to the core rules.
- A tool you switch on is now announced at chat start (caveman and ponytail load their rules). Nothing is added by default.
- `tz oss run NAME skills` reads a tool's bundled guides; repomix and markitdown `run` pass local-only options through.
- Audit step added to `tz-lean-claudemd`; Freehand listed as a related project.
- Clone counts now live on the `stats` branch so the protected `main` stays clean.

## v2.7.0 (2026-12-11)
- Optional tools are all OFF by default.
- Safety guard also checks Gemini `run_shell_command` and Cursor `Shell` commands, joins list commands, and blocks commands that are not text (issue #73). Live Gemini and Cursor behaviour is untested.
- `tz trim`: pipe any output in, get the trimmed text and a `tz recall` id out. New OpenCode rules adapter (rules only). Codex adapter reads the model from `session_meta`.
- Cursor rules carry `alwaysApply` front matter; Claude-only lines are left out of other hosts' rules.
- Generated upstream manifest for the 63 bundled third-party folders, with a test that fails when it is out of date.
- New tests: keyword-gate performance check, trim and recall on a fixture, Windows-style paths, the safety hook (now part of the full suite). Compatibility report template and issue form. Usage-label docs.
- README rewritten with quick start, offline benchmark and its limits, compatibility, limitations, troubleshooting and credits. Licence is Apache 2.0.
- Full suite on this release: 4,197 passed, 0 failed, 5 skipped (optional tools not installed).
## v2.6.0 (2026-12-11)
- TOKENS SAVED is one total from every source (measured cuts + labelled estimates: repeat saving on later replies, Token Economizer left-out tools, saved scripts, ctx, sym, maps, Headroom proxy if used); `usage.json` keeps the split.
- Usage scan reads only changed chats (cached per log): 0.55 s -> 0.05 s, same numbers.
- `tz ctxmap` (where a chat's context goes), `tz block` (save and re-run scripts; refuses symlinks and untrusted or changed blocks), `tz verify` blocks (check each part first).
- State cleanup: old per-session files pruned daily at SessionEnd; `tz oss off` deletes that tool's install; markitdown and repomix off by default; test runner removes its temp dirs.
- `tz verbosity`: learns the reply length you want from your own logs and adds one word-cap line at session start (off with `tz verbosity off`).
- Skill packs match only the user's own words (pasted text is ignored).
- `tz slop`: log what had to be undone or fixed (learnings.md) with a weekly count; keep tasks that could not be finished (IMPOSSIBLE.md) to retry on a new model.
- `tz note recall` also searches both logs, and `tz findway ask` points to the not-done list.
- Skills: tz-ambition can ask big and sort blockers (real, inherited, no check yet); tz-prove-the-work writes tests first and logs corrections. Ideas: Addy Osmani, Lauren Tan. Not measured to save tokens.
- Stored outputs (`tz recall`): `--symbol`, `--grep --context`, `--list`, `--forget`; `--grep` prints at most 100 matches; search results are redacted.
- Fixed: a stored output with CRLF line ends came back with LF only. A re-seen output is no longer the next one pruned.
- Project memory (`tz note`): types, source and dates, `list`, `history`, `forget`, `prune`; same text stored once; changed notes keep the old version.
## v2.5.0 (2026-12-08)
- Public benchmark: `python3 bench/run.py` runs the same local logs with and without the TZ hooks and reports size, error lines kept, exact recall, hook time (P50/P95), CPU and memory. Raw results in `bench/results/`, method in docs/BENCHMARK.md. No model, no network. End-to-end model token savings are not measured.
- Log trimmer 1.75x faster: a keyword check skips the error regexes on lines that cannot match (same output on 410 real logs; a test keeps the keys in sync).
- Docs: dated public roadmap with a help-wanted column, tutorial, honest compatibility page (Codex: the guard matches its `Bash` tool name in a fixture test; a live Codex session is untested), Code of Conduct contact fix.
- Fixed stale text: the tool-update check is weekly and off by default (SECURITY.md, ALL-FEATURES.md said daily).
- New repo checks: update-check wording, video length on site vs README, README intro line width.
- test_safe_hook no longer depends on `$TMPDIR`.
- Website and README: search title and description, FAQ, llms.txt, 46-second launch video with the status bar scene, clicking the zombie shows the real scratch pose.

## v2.4.0
- `tz do finish --test CMD`: writes the done message from evidence (tests, git, ledger) and refuses on gaps.
- Ledger stale-proof hashes: `tz ledger --sync` records them; changed code shows as STALE.
- Zombie scratch plays a sound (assets/sounds/zombie.wav, see NOTICE).
- Optional `tz oss` adapter for the 100x CLI (off by default, not vendored).
- Default rule: never stop a task until the owner says stop or a newer command overrides it.
- `tz do mutate FILE --test CMD`: plants a small bug, expects the test to fail, restores the file.
- `tz do judge --yes`: Codex reviews the diff (read-only) as a second-vendor check; prints what it would send without `--yes`.
- `tz do sizes URL`: sweeps 7 screen sizes for sideways scroll, clipped text and tiny links.
- Fix: the zombie sound path is now `assets/sounds/zombie.wav` (it did not play before); a test covers it.

## v2.3.0 (2026-12-06)
Plain words: one command (`tz do`) now does most jobs, a set of optional free tools sits behind it (all off until you turn them on), and a checklist proves what is built. No savings numbers are claimed for the new tools; they are not measured yet.
- `tz do VERB`: one entry point for map, find, sym, pack, read, convert, big, plan, memory, remember, cache, cost, check, shrink, keepwarm, hud, loopeval, rules, local. It picks the right tool itself.
- `tz oss status|on|off|run NAME`: 14 optional open-source tools (caveman, ponytail, LLMLingua, repomix, markitdown, Graphify, Gortex, tokensave, ripwire, planning-with-files, cache-tax, claude-hud, llama.cpp, headroom status). All OFF by default; only one text trimmer at a time.
- `tz do remember`: clean-room replacement for claude-mem's auto-capture (no background program, no AI call, no telemetry); `tz mem search` finds it.
- Clean-room tools for projects without a licence: `tzoss_contextmode` (keeps big output out of the chat) and `tzoss_symbols` (read or edit one function). Specs in `docs/clean-room/`.
- `tz ledger`: a checklist of 202 items with status from file evidence (built, merged, owner-only). Exit code 1 if an item has no evidence.
- `tz cache`: prompt-cache timer; `tzwarn` adds a once-per-event cache/idle warning to the prompt hook.
- `tz skillaudit`, `tz hookcap`, `tz handoffcheck`, `tz logchain`: read-only checks.
- `tz settings --deny`: merges rules that block reading secret files (`.env`, SSH keys). Adds only what is missing, makes a backup first.
- 7 new skills plus about 20 added rules (cache habits, prove-the-work, agent design, permissions, lean CLAUDE.md, tool evaluation, workflow packs).
- Bar: clicking the TOKEN ZOMBIE title, or typing `/scratch`, makes the zombie scratch. The grey block over the zombie is gone (the desktop app draws a box on any button over the picture).
- Licence: Apache 2.0, final. Licences of every adopted tool are in NOTICE.
- Tests: full suite 3957 pass, 0 fail (baseline 3841); `claude plugin test` 25/0; bar guard 8/0. Open-source test files are no longer vendored.
## v2.8.0 (2026-12-12)
- New skills (always-loaded text +268 words, bodies load only on use): `tz-cache-habits`, `tz-prove-the-work`, `tz-agent-design`, `tz-permissions`, `tz-lean-claudemd`, `tz-tool-eval`, `tz-workflow-packs`; `tz-delegate` gets rule 8 (no subagent per task type, no chains). Claims from videos are marked UNVERIFIED in each skill.
- `skills/token-zombie/references/lessons.md`: 25 rules from the saved notes plus docs facts, one file, no extra always-loaded text.
- `bin/tzcache.py`: cache timer (time left, cold re-send size); nudge once per event in the prompt hook; off switch `tzautolog.py off cache-nudge`.
- `bin/tzradar.py`: report-only watcher for releases, commits and licence changes of watched tools and the Claude Code changelog; never installs or updates; weekly run is OFF by default.
- `bin/tzautolog.py` (log, once-per-event reminders, off switches), `bin/tzdiffcheck.py` (line-ending/huge-diff check), `bin/tzmoney.py` (cached vs uncached cost split); see docs/TZ-SCRIPTS.md.
- `docs/settings-deny-secrets.template.json`: deny rules for SSH, licence keys and `.env` (use `~/` or `//abs` paths); not applied automatically.
## v2.2.0 (2026-11-30)
- **Important fix: the tool update check could fill your disk.** It downloaded tools into temporary `tzupd-` folders and never deleted them, and could start again in new sessions before a run had finished. Downloads are now deleted, and the check is **off by default** (turn it on with the `tool_update` feature). **If you used an earlier version**, first close Claude Code, then look for leftovers (macOS or Linux): `find "${TMPDIR:-/tmp}" -maxdepth 1 -type d -name 'tzupd-*' | wc -l`. To delete only those folders, permanently: `find "${TMPDIR:-/tmp}" -maxdepth 1 -type d -name 'tzupd-*' -exec rm -rf {} +`. On Windows, delete the `tzupd-*` folders in `%TEMP%`.
- Licence: TOKEN ZOMBIE is now open source under Apache 2.0, with SUTRA INTELLIGENCE credit kept in NOTICE.
- Windows: the re-read cache now skips secret files such as `.env` and `id_rsa` (it only matched `/` paths); smoke runs now delete their temp folders; a new chat reads the newest handoff note, not `MASTER.md` or `STATE.md`.
- Fix: the bar showed a turn's summed usage as chat size, and counted the next smaller turn as tokens saved. It now reads the latest request's real size, refreshed every 5 seconds.
- Bar: `Without TZ`, `Used` and `Tokens saved` with the share of use cut (last 24 h; Used is measured, the other two are estimates). Removed the "New chat · saved" label and the duplicate "Next msg" number.
- Opt-in `compact_after` (tokens) in the TZ config: after a finished turn past it, the chat is compacted and unfinished work continues once.
- `tz trap`: decoy secrets; a tool call that names one is blocked and logged.
- `decision_capture` and `url_queue` are now off by default (turn on in `~/.claude/token-zombie/config.json`).
- Tool updates ask before applying unless `tool_auto_update` is turned on.
- Added PRIVACY and TERMS drafts; corrected licence labels, "no network" wording and feature counts.
- Shorter README with real examples; the committed overlay program was removed (build with `bash overlay/build.sh`).
- `tz update`: registry of external tools (catalog/tools.json: repo, licence hash, pinned scan); daily detached check at SessionStart, offline-safe. Auto-applies only a same-major, licence-unchanged, no-new-hooks/telemetry/network/install-script update whose tests pass, with a rollback copy; otherwise asks once in chat (update / skip / hold); copied code only gets a diff. Proven by tests/test_update.sh with a simulated upstream (no network). Registry versions are not pinned yet (`tz update pin`), so nothing auto-updates until a baseline is pinned.
- `tz graph`: project map built once, refreshed for changed files only (detached at SessionStart), own parser, no LLM; `tz graph q` and `tz graph dup`. Free measure on this repo (tests/measure_graph.sh, chars/4 estimate): 5 queries, grep output ~72k tokens vs graph answer ~1.2k tokens (file names and definitions only, not an end-to-end saving).
- Lean code pack: write-less rule at session start; Stop diff checks (unused imports/deps, never-referenced and same-name definitions, secrets in added lines, spread, oversized diff); `shortcut:` comments logged to handoffs/DEBT.md; `tz tasks` per-task token growth; false-done auto-test only after the owner's one-time choice; bulk-read subagent hint; rtk filters for docker, pip, make, curl, ls, find, grep, kubectl.
- Auto handoff and sessions: at 60k/100k tokens the handoff is written first (checked for the five sections, <=30 lines), then one line follows the owner's `autosession` choice (always / ask / never); independent tasks are grouped by file overlap, max 4 in parallel, `tz sessions` lists child branches and asks before merging. Starting a session is still done by Claude, not the hook; no live session start was tested.
- Core rule: if a task is big (several independent parts), suggest new sessions for the parts instead of one long chat.
- Core rule: compact only after a task is finished and reported, never mid-task (stops the compaction loop).
- Session start now warns (every chat) when `CLAUDE_CODE_AUTO_COMPACT_WINDOW` is below 200000, with the exact fix.
- Fix (Windows compaction loop): `tz settings` no longer auto-sets `CLAUDE_CODE_AUTO_COMPACT_WINDOW`; a 150000 window made Claude compact at ~118k and loop "Context window was full" on machines with a large base context. Auto-compact is opt-in only.
- Opt-in auto-compact: `python3 bin/tz-autocompact.py [tokens]` (default 200000, values below 200000 need `--force` because a low window can make Claude compact on every message) shows the exact `~/.claude/settings.json` env change, asks y/N, backs the file up, then applies it. `--dry-run` only shows it, `--yes` skips the question. Never runs on its own; the installer does not touch this setting.
- 4 new mods (30 in total): `tz-secret-guard` (blocks commands that would expose secrets), `tz-danger-guard` (blocks destructive commands; `/danger off|on`), `tz-turn-nudge` (toast every N turns to save a handoff; `/nudge <turns>`), `tz-auto-checkpoint` (`/checkpoint` shows the last prompt to resume from). Website updated.
- The 24 `mods/` ship with the plugin: `plugin.json` lists them as dependencies and `marketplace.json` registers each, so `claude plugin install token-zombie@token-zombie` installs them all (checked in a clean config dir).
- Skills `careful-zones` and `breaker-agent` added (from TZ Studio).
- Fix: `test_cont` and `test_out` set `TZ_DEDUPE=0`; the 5 s hook dedupe swallowed their repeated payloads (8 false failures).
- Bundled TokenEconomizer (Microsoft, MIT; third_party/tokeneconomizer): learned repo facts, unused-tool pruning and a stuck-loop guard run as extra hooks; `tz te <args>` runs its CLI and `tz te backfill` imports earlier Claude Code sessions for every project now, so no project starts blank. Commands `/token-zombie:te-*`.
- Offline auto-note: a hook refreshes a small continuation note (git changes, last test, last ask, next step) after each turn and every 2 min of work, with no model call. A new chat in the same folder reads only that note, and only when work was left open (limit hit or crash). The same hook also writes `handoffs/YYYY-MM-DD-auto.md` (done / left / next, at most 30 lines) in projects that already have a `handoffs/` folder. Switch: `TZ_FEAT_AUTO_NOTE=0`.
- Model switches now record the chat size at the switch, so the uncached re-read cost is visible.
- Fix: `tests/test_live.sh` sent an identical payload twice within 5 s and the hook dedupe dropped it (5 false failures); the test now sets `TZ_DEDUPE=0`.
- Auto handoff at 100k tokens: the end-of-turn hint writes `handoffs/YYYY-MM-DD.md` (done / left / next, at most 30 lines) and tells the owner to start a fresh chat; the bar shows "Start a new chat · handoff saved".
- Reading and searching go to cheap subagents (one line in the core rules); output trim now also covers stderr and Agent/Task results.

## v2.1.0 (2026-11-25; tag v2.1.0 on main 78743eb)
- Fix: install.sh recognises its own hooks whatever the checkout/cache directory is named (was: duplicates, failed uninstall/restore unless the path contained token-zombie/bin).
- Fix: stuck detector deletes its state file on reset and ignores tool hooks without a tool name.

Added:
- Feature switches (`TZ_FEAT_<NAME>`, config `features`).
- Prompt-cache life measured (1 h or 5 min) for idle and fresh-chat advice.
- Duplicate-read denial (`read_guard: deny`) carries a file outline.
- Shell command parser behind the safety check (`tzshell`).
- Stuck-pattern advice (`tzstuck`, adapted from OpenHands, MIT).
- `tz toolprune` (rules ported from TokenEconomizer, MIT) and duplicate read-only MCP call advice.
- Hook text cap (`tzfit`), optional plan re-injection (off by default).
- `tz mem index|search`, task dependency cycle refusal, `tz find-code`, `tz impact --diff`, `tz rank --tokens/--mention`.
- `tz agent --wall/--max-errors`, claim leases.
- 5 h usage blocks, cache hit rate, usable context % in `tzusage`.
- Offline `tz bench matrix`; optional harbor adapter.
- `skills/tz-craft`.
- `bin/tztips.py` (spec tips) wired into the hooks and `tz tips | instr | defaults | stats --breakdown`; advice on by default, blocks opt-in.

Changed:
- Bash safety check fails closed if it crashes (before: allowed), and uses the working directory.
- One loop warning per call (stuck detect replaces the older line).

Measured (offline, 1 trial, characters, scripted agent): net 46,929 with 2.0 behaviour (fp 1, fn 1) vs 51,356 with all v2.1 features (fp 0, fn 0). Most of both comes from the 2.0 output trim. Provider tokens: UNKNOWN. See `docs/LIMITATIONS.md`.

Docs: `docs/LEDGER.md`, `docs/COMPETITIVE-ANALYSIS.md`, `docs/USAGE-V2.1.md`.

## v2.0.1 (2026-11-24)
- Windows supported via `bin/tzpy` (Git Bash; Python 3.8+ via python3/python/py -3); CI runs on ubuntu-latest, macos-latest and windows-latest.
- Verified 2026-11-24 against real Claude Code: hooks fire in a live `claude -p` session, slash commands run, MCP tz_* tools load, install from the GitHub-hosted marketplace works.
- Creator and brand: BRANDING.md (copyright vs brand, fork and commercial-use rules, India/international legal notes, questions for counsel); creator statement in README and site; plugin/marketplace author set to Rishav Mishra. MIT licence unchanged. TZ Studio stays a possible future product in a separate repo (docs/OPEN-CORE-DECISION.md).
- Docs: `tz ab` and `tz preflight --smoke` described as optional, opt-in (spend your own Claude Code usage); free benchmark path is `tz bench replay` / `tz stats`. Savings stay labelled MEASURED / EST / UNKNOWN.
- Tree-sitter: tested with the real `tree_sitter` + `tree_sitter_typescript` packages on 40 EditSutra JS/TS files (all parsed; skeletons 14% of original vs 60% with the built-in scanner). Optional dep; without it the scanner is used. The suite's real-package test runs when `TZ_TS_PYTHON` points at a Python that has it, else prints SKIP.
- `tests/run_all.sh` prints SKIP lines and a skip total; skips are never counted as passes.
- EditSutra acceptance: see docs/EDITSUTRA-ACCEPTANCE.md.
## v2.0.0 (2026-11-24)
Built and tested (tests/run_all.sh; counts in docs/MASTER-BUILD-ROADMAP.md section 10):
- Workers: `tz worker` registry (cli/http/offline), `tz hw`; worker timeout kills the whole process group (test_killgroup).
- Agent: `tz agent` pipeline with `--gate` (diff/ownership/safe/secrets/tests-ran/API drift (Python)/regression link/lint-type-audit detect), bounded repair, killed-run `--resume`, `--rollback` (restores only files the failed run changed).
- Repo intelligence: `tz sym`, `tz exists`, `tz rank` (aider repomap idea, Apache-2.0, in NOTICE), `tz map`, `tz worktree` with file ownership, task dependencies in `tz next`.
- Token/context: re-read stub, ANSI strip, JSON outlier keep, handoff tail (planning-with-files, MIT, in NOTICE), destructive-command rules (cc-safety-net, MIT, in NOTICE).
- Supervisor detectors (queued/failed/abandoned/stalled), install via plugin marketplace proven with a local-path marketplace in a temp config dir.
Untested: real `claude -p` session with the plugin active, MCP tools/skills/commands loading from an installed plugin, GitHub-hosted marketplace install, JS/TS API-drift check, lint/type/audit with real tools, tree-sitter with the real package, paid A/B benchmarks.
## v0.1 (2026-11-20, release candidate, not installed/published)
Added: bin/tz CLI; tzhandoff (handoff/resume/memory); tzusage (context, tokens, burn, 5h/7d, warn states); tzopt (dup reads, log analysis, filter, classify, ledger); tzcap (inventory, overlaps, advice, GREEN/YELLOW/RED); installer --dry-run and --restore; tests run_all.sh (164 checks); docs.
Changed: tzlib gets `ctx_window` setting; tz-guard adds dup-read advice (additionalContext only) to its Read hook.
Unchanged: all v3.1 hooks, tz-status.py flags, tz-vet.sh. Baseline test_tz.sh still pass 60 fail 0.

## v0.1.1 (unreleased)
Added: task-wrap, checkpoint, DAILY.md; tz bench; usage levels NORMAL..EXHAUSTED; tz instructions; tz profile (--yes); subagent model advice; installer --restore skips backups that already contain tz.
Fixed: test_tz.sh no longer reads real settings.json.

## v0.2.0 (2026-11-20, unreleased, not installed)
Added: tzsup (supervisor + status bus ~/.claude/token-zombie/status.json, tasks.json, auto checkpoint, next-session brief; tz-guard calls tick, TZ_SUP=0 disables), tzroute (model advice, override, routing.jsonl), tzadapters + adapters/ (8 agents, only claude real), tzreg (local repo registry, no network), tzdash (static HTML, 127.0.0.1 server), tzcompanion (token-auth localhost status server), tzmascot (5 states), tz profile save/apply/rollback (dry-run default), tz optimize: repeated research/exploration/oversized outputs, tz bench results. Tests: test_sup, test_e2e (272 checks total).
Not built: native always-on-top overlay (needs Swift/Electron toolchain approval); live A/B run (login 401, needs approval).

## v0.2.1 (2026-11-20, release candidate, not installed)
Added: hook-driven supervisor (Stop/SessionEnd/PreCompact wired, activity MEASURED from hook events else UNKNOWN, checkpoint throttle, corrupt-state recovery), tzbus, installer hardening (shape checks, crash-safe, auto rollback, --check, idempotent, upgrade from v0.1), statusline mascot, adapter interface (status, installed_here, supports()), Host-header + token + CSP on dash/companion, native Swift overlay, A/B: orphan-spend counting, hard caps clamp flags, wall-clock kill. Tests: +test_install2, test_hard.
Changed: installed guard hooks 3 -> 6, PreCompact now also runs the guard.

## v0.3.0 (2026-11-20)
Added: Claude Code plugin + marketplace (`.claude-plugin/plugin.json`, `marketplace.json`; MIT); 8 namespaced commands `/token-zombie:tz|optimize|audit|review|compact|board|supervisor|benchmark`; modes off|lite|full|ultra (`tz mode`); in-chat panel Mod (`hooks/panel.tsx`, bare `/tz`); `host.json` (cost from the statusline `cost.total_cost_usd`, MEASURED by host); `agents.json` written from the panel; dashboard with 4 metrics and an SVG zombie mascot; `install.sh --statusline-only`; skill moved to `skills/token-zombie/`; repo files for publishing (README, LICENSE, CONTRIBUTING, SECURITY, CI, issue templates).
Added (toolbar): the panel Mod's default view is one slim horizontal bar above the prompt. It shows the mascot, TOKEN ZOMBIE, a mode pill, four metrics (AGENTS, SKILLS ON, TOKENS SAVED · EST, OPTIMIZATIONS), a status dot, and a chevron that opens the detail pane (same as `/tz`). Desktop draws the SVG mascot hanging on the bar's top border; the terminal shows an emoji. The dashboard uses the same bar as its collapsed `<details>` summary, with the full cards inside. How each metric is calculated: [docs/METRICS.md](docs/METRICS.md).
Changed: the skills metric is labelled SKILLS ON (dashboard: SKILLS ENABLED), because it counts enabled skills on disk, not skills that were used. The dashboard's mascot chip shows only the animated state (it used to show the status-bus state and the visual state side by side, e.g. "SLEEP · excited"). Mascot priority is fixed: alert, excited, working, sleep, idle.
Fixed: dashboard bar labels were cut off with an ellipsis between about 640 and 820 px. The bar now wraps its metrics to a second row at 820 px and below. Checked at 375, 600, 674, 780, 860, 1100 and 1440 px, both collapsed and expanded.
Privacy: tests use generic fixture names and a throwaway HOME only. No test reads the real home folder.
Tests: 377 -> 517 shell checks (`bash tests/run_all.sh`), plus 14 Mod tests (`claude plugin test .`).

## v0.4.0-rc1 (2026-11-21, release candidate: uncommitted, not installed, no paid benchmark)
Added: output trim + local recall for big Read/Grep/WebFetch/MCP results (bin/tzout.py, `tz recall`; Bash left to rtk);
tzopt.read_decision (read_guard advice|deny|off); `tz stats` shows rtk gain; `tz skills` shows plugin skill cost, 30-day
invocations and never-invoked skills; tzlive live ledger (skill states, agent lifecycle, Grep/Glob/Web dedupe advice);
tzhooks hook-time bench; tzpreflight A/B readiness; SubagentStop hook; docs/REUSE.md, docs/REQUIREMENTS.md.
Changed: PreToolUse matcher Read|Grep|Glob|WebSearch|WebFetch|Agent|Task; tool events skip the supervisor tick;
tz-vet HIGH -> LOW for test/fixture/CI/comment-only hits (.md never downgraded); recall store private (0700/0600).
Tests: bash tests/run_all.sh 584/0; claude plugin test . 14/0. Limits: docs/LIMITATIONS.md.

