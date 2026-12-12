# TOKEN ZOMBIE privacy notice

Last updated: 2026-11-30. Draft by the author; it has not had formal legal review.

TOKEN ZOMBIE (TZ) is a plugin and command-line tool that runs on your own computer. It has no account and no TZ server. The author does not receive your chats, code or usage data.

## What TZ reads

- Claude Code chat logs and settings on your computer, to count tokens, give warnings and write handoff notes.
- Files, Git history and command output in the projects you use it in.

Chat logs and project files can contain personal or confidential data.

## What TZ stores, and where

- `~/.claude/token-zombie/`: settings, usage and savings records, session state, cached web pages, rollback copies and a local dashboard token.
- `~/.tokeneconomizer/` (or `TOKENECONOMIZER_HOME`): what the bundled TokenEconomizer learns about your repositories.
- Inside your project: notes such as `handoffs/` and `.tz/` files. These can quote your own messages and commands. If you use `tz trap`, `.tz/` also holds the decoy markers and a log of blocked calls. Check them before you commit or share a project.

Two features that copy more chat text into your project are **off by default**: `decision_capture` (your approval and refusal lines, into `handoffs/`) and `url_queue` (links you paste, into `handoffs/`). To turn them on, add `{"features": {"decision_capture": 1, "url_queue": 1}}` to `~/.claude/token-zombie/config.json` (merge it with your existing settings). Other notes, such as continuation notes with your last request, are still saved by default.

TZ does not delete this data on a schedule. Delete the folders above to remove it. Uninstalling the plugin does not by itself delete them. To get a copy of your data, copy those folders.

## When TZ uses the network

- **Plugin auto-update (on by default).** For a copy installed from GitHub: once a day, at the start of a session, TZ asks Claude Code to download the newest version of this plugin from GitHub. It is used after a restart. Turn it off with `tz selfupdate off` or `TZ_SELF_UPDATE=0`.
- **Weekly tool check (off by default).** Only if you turn it on: once a week, at the start of a session, TZ asks GitHub for newer versions of the tools listed in `catalog/tools.json`, and may download a copy of a newer version to compare it. GitHub sees your IP address and which repositories are requested. TZ does not put your chats or code in these requests. To turn it on, put `{"features": {"tool_update": 1}}` in `~/.claude/token-zombie/config.json` (merge it with your existing settings), or set `TZ_FEAT_TOOL_UPDATE=1`. Downloaded copies are deleted after the check.
- **GitHub commands.** Some commands and checks use your own `git` or `gh` login, for example to search repositories, read a licence or read a CI result.
- **`tz web fetch`** requests the address you give it.
- **Workers and agent runs.** If you run a worker or an agent command, your prompt and the context it needs go to the tool or address you chose (for example `claude`, `codex`, `gemini` or your own HTTP endpoint). That provider's terms and privacy policy apply.
- **Your project's own commands.** Tests and build commands that TZ runs for you can use the network themselves.

Claude Code itself sends your chats to Anthropic. TZ does not change that.

## Analytics, cookies and tracking

The plugin sends no analytics or telemetry to the author. The project website is hosted on GitHub Pages, so GitHub's privacy policy applies to visits.

## Contact

Open an issue at https://github.com/rishavm713-create/token-zombie/issues. Do not put personal data or secrets in a public issue.
