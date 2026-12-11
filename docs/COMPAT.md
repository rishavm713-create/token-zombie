# Compatibility

**Reporting:** if you test TOKEN ZOMBIE with an external agent host (Cursor, Windsurf, Gemini, Cline, Roo, Antigravity, Codex, OpenCode, …), copy `docs/COMPAT-REPORT-TEMPLATE.md` to `docs/compat-reports/HOST-YYYY-MM-DD.md` and fill it in with the commands you actually ran. A host is only marked VERIFIED there when every check is reproduced with those commands.

**Platforms:** macOS, Linux and Windows (Git Bash; Python 3.8+ found as python3, python or py -3 via `bin/tzpy`). CI runs on ubuntu-latest, macos-latest and windows-latest. Claude Code integration verified 2026-11-24 (hooks fire in a live `claude -p` session, slash commands run, GitHub-marketplace install). The `tz_*` tools are registered through Claude Code's Mods API (`hooks/tools.ts`), not MCP: TOKEN ZOMBIE ships no MCP server, so other hosts cannot see these tools.

**EXPERIMENTAL / rules-only: every non-Claude adapter except Codex usage (Cursor, Windsurf, Gemini, Cline, Roo, Antigravity).** They only get a generated rules file; no hooks, no statusline, no supervisor. Capabilities are declared and UNVERIFIED. Only Claude Code is real; Codex is real for usage reading only (`tz adapters --usage codex`). Claude Code >= 2.1.318 tested; macOS tested; Linux expected via CI; Windows untested.

## Other agents
Rules (skills/token-zombie/SKILL.md sections 1-6) are plain text and work anywhere. TZ hooks and statusline are installed for Claude Code only.

- Codex CLI: copy this folder to `~/.codex/skills/token-zombie/` (Codex reads SKILL.md skills) or paste sections 1-5 into `~/.codex/AGENTS.md`. Codex now has its own hooks (PreToolUse, PostToolUse, UserPromptSubmit, SessionStart, Stop; per the Codex docs, checked 2026-12-08), but TZ does not install any there yet. The command guard in `bin/tz-guard.py` matches Codex's shell tool name `Bash` (Codex docs) and denies a Codex-shaped payload in a local fixture test (`tests/test_safe_hook.sh`); a live Codex session is **UNTESTED**. Do not wire TZ's PostToolUse trimmer into Codex: it answers with `updatedToolOutput`, a field the Codex docs do not list. Until then: check size with `/status`; start a new session per task by hand. Model rule: cheap model (e.g. mini) for reading, main model for builds.
- Antigravity / Gemini: paste sections 1-5 into the workspace rules (`.agent/rules/` or `GEMINI.md`). For unpaid and Google One users Gemini CLI was replaced by Antigravity CLI on 2026-06-18 (Gemini CLI docs). No TZ hooks; the guard does not match Gemini's `run_shell_command`. Handoff files work the same.
- Cursor: `tz adapters --rules cursor` makes the rules for `.cursor/rules/token-zombie.mdc` with no front matter. Per Cursor's docs such a rule loads only when you @-mention it; add `alwaysApply: true` front matter by hand until this is fixed. No TZ hooks; the guard does not match Cursor's `Shell` tool.
- OpenCode: no adapter yet. Paste sections 1-5 into `AGENTS.md`.
- Others: put sections 1-5 in the project rules file. Keep it under ~60 lines; it loads every chat.
- Everywhere: HANDOFF.md top block + `handoffs/YYYY-MM-DD.md` format is the shared memory between tools.
- Not portable: `tz-guard.py` (Claude hook JSON), `tz-status.py` (Claude statusline), `skillpack` (Claude skills dir). Generated rules still mention Claude-only paths such as `~/.claude/...` and `/compact`; edit them out for other hosts.

## Adapters (v0.2.0)
`tz adapters` lists capabilities. claude = real. codex = real for usage reading; its `hooks` capability stays `False` because TZ installs no hooks in Codex. cursor/windsurf/gemini/cline/roo/antigravity = declared, UNVERIFIED; `tz adapters --rules <name> --out FILE` generates a rules file from skills/token-zombie/SKILL.md sections 1-5.

- Safety guard payloads (UNTESTED on live hosts, fixtures only): the destructive-command check also runs for tool names `run_shell_command` (Gemini CLI) and `Shell` (Cursor), joins a list command with `shlex.join`, and denies a command that is neither text nor a list. TZ installs no hooks in those tools, so this only matters if you wire the guard in yourself.
