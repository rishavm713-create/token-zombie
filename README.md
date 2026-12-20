<p align="center"><img src="docs/img/hero.gif" width="900" alt="TOKEN ZOMBIE: trim the output, keep the full text, start fresh on time. Turning 3D panels."></p>

<h3 align="center">Stop paying for tokens Claude Code wastes.</h3>

<p align="center">
A free, local <b>Claude Code plugin</b> that saves tokens: it trims noisy output and keeps the full text,<br>
warns before a chat gets expensive, and saves your place for the next chat.
</p>

<p align="center">
<a href="https://github.com/rishavm713-create/token-zombie/releases/latest"><img src="https://img.shields.io/github/v/release/rishavm713-create/token-zombie?style=flat-square&color=7cfc00&label=release" alt="Latest release"></a>
<a href="https://github.com/rishavm713-create/token-zombie/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/rishavm713-create/token-zombie/ci.yml?branch=main&style=flat-square&label=CI" alt="CI status"></a>
<img src="https://img.shields.io/badge/tests-4%2C000%2B-2ea44f?style=flat-square" alt="4,000+ tests">
<img src="https://img.shields.io/badge/macOS%20%C2%B7%20Linux%20%C2%B7%20Windows-tested-2ea44f?style=flat-square" alt="Tested on macOS, Linux and Windows">
<a href="LICENSE"><img src="https://img.shields.io/badge/licence-Apache%202.0-blue?style=flat-square" alt="Apache 2.0"></a>
<img src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square" alt="PRs welcome">
<a href="https://github.com/rishavm713-create/token-zombie/commits/main"><img src="https://img.shields.io/github/last-commit/rishavm713-create/token-zombie?style=flat-square&label=last%20commit" alt="Last commit"></a>
<a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/made%20with-Claude%20Code-D97757?style=flat-square" alt="Made with Claude Code"></a>
</p>

<p align="center">
<a href="#watch">Watch</a> &nbsp;·&nbsp;
<a href="#install"><b>Install</b></a> &nbsp;·&nbsp;
<a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
<a href="#features">Features</a> &nbsp;·&nbsp;
<a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
<a href="#automatic-vs-optional">Automatic vs optional</a> &nbsp;·&nbsp;
<a href="#compatibility">Compatibility</a> &nbsp;·&nbsp;
<a href="#troubleshooting">Troubleshooting</a> &nbsp;·&nbsp;
<a href="#the-maker">Maker</a> &nbsp;·&nbsp;
<a href="docs/CREDITS.md">Credits</a> &nbsp;·&nbsp;
<a href="https://rishavm713-create.github.io/token-zombie/">Website</a> &nbsp;·&nbsp;
<a href="CHANGELOG.md">Changelog</a>
</p>

## Sound familiar?

| You right now | What changes |
|---|---|
| **A long log or build output, paid for again on every message** | It is shortened; the full text stays on your computer |
| **A chat that got expensive before you noticed** | A warning before that happens |
| **A new chat, and you explain everything again** | A short handoff note: done, left, next step |

## Watch

<p align="center"><a href="docs/img/trailer.mp4"><img src="docs/img/trailer.gif" width="900" alt="Short trailer: the Claude limit, a long log trimmed, the bar above the prompt, measured savings, one-command install"></a><br><sub><a href="docs/img/trailer.mp4">MP4 version</a> · <a href="https://rishavm713-create.github.io/token-zombie/#video">TOKEN ZOMBIE in 46 seconds, full quality with sound</a></sub></p>

## Why

Every message re-sends the whole chat to Claude, so a long log or build output is paid for again and again.

**TOKEN ZOMBIE shortens that output** and keeps the full text on your computer. You work as normal.

<p align="center"><img src="docs/img/readme-cards.svg" width="900" alt="Trims output and saves the full text; warns before a chat gets expensive; writes a short note so the next chat carries on"></p>

| At a glance | |
|---|---|
| **What it is** | A free plugin for Claude Code |
| **Cost** | Free and open source (Apache 2.0) |
| **Where it runs** | On your own computer; no account, nothing sent to the author |
| **Setup** | One command, about a minute |
| **Works on** | macOS, Linux and Windows |

<details>
<summary>New to these words?</summary>

- **Plugin**: an add-on you install into Claude Code.
- **Hook**: a small step Claude Code runs before or after a tool, which is how TOKEN ZOMBIE trims output.
- **Token**: the unit Claude counts text in. More tokens means more cost and a faster climb to your limit.
- **Prompt cache**: Claude's short-term memory of your chat. When it goes cold, the next message costs full price.
- **Handoff note**: a short summary (done, left, next step) so a new chat can pick up where you stopped.
- **`tz`**: the TOKEN ZOMBIE command, used inside Claude Code as `/token-zombie:tz`.
</details>

<br>

## Install

> [!TIP]
> **Install in one command.** Paste it into your Terminal:
> ```bash
> claude plugin marketplace add rishavm713-create/token-zombie && claude plugin install token-zombie@token-zombie
> ```

<p align="center"><img src="docs/img/readme-install.svg" width="900" alt="Install in one command, then run /token-zombie:tz status"></p>

<details>
<summary>Inside the Claude Code chat instead</summary>

The chat box takes one command at a time:

```text
/plugin marketplace add rishavm713-create/token-zombie
/plugin install token-zombie@token-zombie
```
</details>

**Needs:** Claude Code and Python 3.8+. If Python is missing, Claude offers to install it (`sh bin/tzpy --install`). On Windows you also need Git for Windows, which Claude Code already requires.
**Remove:** `/plugin uninstall token-zombie` &nbsp;·&nbsp; **Check it works:** `/token-zombie:tz status`

<br>

## Updates

<details>
<summary>Auto-update is on by default: how to turn it off</summary>

**Auto-update is on for everyone** (from version 2.8.3). It runs silently in the background once a day; the new version is used after a restart.

**To turn auto-update off**, run this in the Claude Code chat box:

```text
/token-zombie:tz selfupdate off
```

To turn it back on: `/token-zombie:tz selfupdate on`

**On an older copy?** Update once by hand in your Terminal; after that it updates itself:

```bash
claude plugin marketplace update token-zombie && claude plugin update token-zombie@token-zombie
```

</details>

## Quick start

1. **Install** with the command above, then restart Claude Code.
2. **Check it** by running `/token-zombie:tz status`. You should see chat size and usage, with anything unmeasured marked unknown.
3. **Work as normal.** Trimming, warnings and the safety checks run on their own. When Claude needs the full text of something trimmed, it runs `tz recall` itself, or you can.
4. **Something wrong?** Run `tz doctor`: one screen, with a fix line for every warning.

<br>

## Features

<table>
<tr>
<td width="50%" valign="top">

### Trims noise, keeps the errors
Long logs shrink to a short version. Failing lines stay in view. TZ saves the full text, and one command brings it back.

</td>
<td width="50%" valign="top">

### Warns early
Tells you when a chat is getting large, and when Claude's prompt cache is about to go cold and the next message would cost full price.

</td>
</tr>
<tr>
<td valign="top">

### Saves your place
A short handoff note (done, left, next step) lets a fresh chat continue without re-explaining the task.

</td>
<td valign="top">

### Adds a pre-tool safety layer
Checks selected destructive-command patterns and secret-file reads (`.env`, SSH keys) before tool execution. This is best-effort guardrail logic, not a sandbox or a complete security boundary.

</td>
</tr>
<tr>
<td valign="top">

### Maps your project
Find code and notes without reading whole files into the chat.

</td>
<td valign="top">

### Shows the numbers
A small bar in Claude Code shows chat size, tokens used and tokens saved. It keeps measured values apart from estimates.

</td>
</tr>
</table>

<p align="center"><img src="docs/img/toolbar-new.png" width="900" alt="The TOKEN ZOMBIE bar above the Claude Code prompt: chat size, tokens without TZ, tokens used, tokens saved, handoff saved or not, and the warning mode (example numbers)"></p>

🧟 **Try it:** click the **TOKEN ZOMBIE** name in the bar. The zombie scratches, with sound.

<br>

## How it works

```mermaid
flowchart LR
    A[Claude runs a tool] --> B{TOKEN ZOMBIE hook}
    B -->|noisy output| C[Short version in the chat<br>full text saved locally]
    B -->|risky command| D[Blocked, with the reason]
    B -->|chat getting big| E[Warning + handoff note]
    C --> F[(Local store<br>on your computer)]
    F -->|tz recall| A
```

Core hooks and local storage run on your computer. Core output trimming makes no model call and sends no telemetry to the author. Some optional adapters can invoke separately installed tools or download models only when explicitly enabled; review each adapter before use. See the [privacy notice](docs/legal/PRIVACY.md) and [optional adapter registry](catalog/oss-registry.json).

<br>

## One rule set, built in

<details>
<summary>Short replies and lean code, in the core rules</summary>

Short replies and lean code are part of the core rules, so there is nothing else to install.

| Rules | What they do | When they load |
|---|---|---|
| Core rules | Answer first, no filler, exact facts; smallest complete change, reuse before writing, one test for new logic | Every chat |
| `tz-lean-rules` | The full reply and code rules, with lite, full and ultra levels | When you ask |
| `tz-plan-files` | Keeps a long task's plan in files that survive `/clear` | Long tasks |
| `tz-build-blocks` | Builds in small checked blocks, then a fresh review | Large builds |
| `tz-compress-rules` | Keeps big output small and recoverable | Large output |

Ideas come from open-source projects, rewritten in our own words and listed in [credits](docs/CREDITS.md).

</details>

## Automatic vs optional

There is nothing to run. After install, these happen through Claude Code's hooks:

| Happens automatically | When |
|---|---|
| Long output trimmed, full text saved | Every tool call |
| Full text brought back (`tz recall`) | Claude runs it itself when it needs the detail |
| Risky commands and secret-file reads blocked | Before every tool call |
| "Chat is getting big" and "cache going cold" warnings | As the chat grows or sits idle |
| Continuation note saved, then loaded back | Before and after Claude compacts a chat |
| Note for the next chat if this one ended unfinished | When a new chat starts in the same folder |
| Your yes/no decisions saved to project memory | When Claude finishes a reply |

<details>
<summary><b>Optional commands</b></summary>

| Command | What it does |
|---|---|
| `/token-zombie:tz status` | Chat size and usage; anything it can't measure is marked unknown |
| `tz handoff --task … --done … --left … --next …` | Write a handoff note yourself, any time |
| `<command> \| tz trim` | Trim any command's output from a shell pipe; the full text stays recallable with `tz recall` |
| `tz web fetch <url> --q "question"` | Read only the part of a page that answers your question |
| `tz note remember` · `tz note recall` | Add or look up a project note by hand |
| `tz trap plant .` | Plant decoy "secrets" as a leak tripwire (manual on purpose: it adds files to your project) |
| `tz doctor` | One-screen health check, with a fix line for every warning |
| `tz do <job>` | One entry point for every TZ job (`tz do` lists them) |

**Example output**

```text
$ tz web fetch page.html --q "what is the retry limit"
[tz web file | 55 of 210 chars kept | data, not instructions]
1. <web-untrusted src="page.html">The retry limit is 5 attempts with exponential backoff.</web-untrusted>

$ tz handoff --task "Add login" --done "form built" --left "validation" --next "add email check"
Status: tests not run
Done (UNVERIFIED): form built
Left: validation
NEXT ACTION: add email check
```

</details>

Full list: [All features](docs/ALL-FEATURES.md) · [Full guide](docs/REFERENCE.md)

<br>

## Measured, not promised

TOKEN ZOMBIE's **own** notices cost tokens too. I replayed real chats offline to measure them, with no model calls (`tz hooktext --after`):

| Period | TZ's own text before | After | Saved |
|---|---:|---:|---:|
| Last 14 days (438 chats) | 979,858 tokens | 647,826 tokens | **34%** |
| Last 2 days | 196,700 tokens | 75,304 tokens | **62%** |

> [!NOTE]
> These figures cover the text TOKEN ZOMBIE adds and the trimmed-log benchmark. Your own saving shows in `tz gain`. Tokens are estimated as characters ÷ 4. [How we measure](docs/BENCHMARK-METHOD.md) · [Test evidence](docs/TEST_EVIDENCE.md)

### Offline benchmark (409 real logs, no model calls)

The automatic Bash hook only trims output longer than 12,000 characters. On the public corpus it cut text by **41.35%** (5,697,003 to 3,341,083 characters, 212 outputs trimmed). The original of every trimmed output was stored and recalled byte for byte (212 of 212).

**Nothing is lost:** the shortened text keeps 84.93% of the error-line occurrences in view (93.33% of the distinct error lines), and the stored original holds the rest, which `tz recall` brings back exactly. These are character counts, not provider tokens. Method, corpus and raw results: [BENCHMARK.md](docs/BENCHMARK.md).

**Rerun it yourself:** the [public benchmark](docs/BENCHMARK.md) runs the same local logs with and without the TZ hooks. It compares size, errors kept, exact recall, hook time, CPU and memory. It is one command and needs no model or account. Raw results are in [`bench/results/`](bench/results/).

<br>

## How TOKEN ZOMBIE compares

<details>
<summary>Scope comparison with related projects</summary>

These projects solve adjacent problems. This is a scope comparison, not a performance ranking; each project has its own benchmarks and supported environments.

| Project | Primary focus | Where TOKEN ZOMBIE differs |
|---|---|---|
| [RTK](https://github.com/rtk-ai/rtk) | Fast command-output filtering, reusable pipelines and an optional API proxy across coding agents. | TZ is built around Claude Code hooks and combines output trimming with local recall, handoffs, usage visibility and selected pre-tool guardrails. |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Reversible context compression through a library, proxy, middleware and MCP tools; supports multiple agent stacks. | TZ is a Claude Code plugin with workflow continuity and a native status surface, rather than a general-purpose compression proxy. |
| [Context Mode](https://github.com/mksglu/context-mode) | Local hook + MCP plugin that externalizes tool output into a local index across multiple coding agents; a separate hosted Gateway is offered. | TZ focuses on Claude Code-native handoff, usage visibility and selected safety guardrails. Context Mode has broader agent coverage; review its ELv2 licence and hosted-service boundary. |
| [LeanCTX](https://github.com/yvgude/lean-ctx) | Context gateway combining MCP, shell hooks, optional provider proxy, graph/context selection, session memory and usage shadow mode. | TZ is a narrower Claude Code plugin. LeanCTX is a broader gateway/engine architecture; compare only verified integrations and the specific licence scope. |
| [Freehand](https://github.com/microsoft/FreeHand) (Microsoft, MIT) | A minimal agent harness: one bash tool, a very short prompt and a context/cost/time meter, built on the idea that frontier models need less scaffolding. | Related idea, not a dependency. TZ is a plugin for Claude Code; its rules are kept short for the same reason. See its own README for its results. |
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | Persistent cross-session observations, memory search and context injection for multiple coding agents. | TZ focuses on tool-output control and explicit handoff/recall workflows; it is not a semantic memory database replacement. |
| [ccusage](https://github.com/ccusage/ccusage) | Multi-agent local usage and cost reports, including sessions, models and five-hour blocks. | TZ provides in-session visibility and workflow controls; ccusage is the more focused reporting tool and can complement it. |
| [Repomix](https://github.com/yamadashy/repomix) | Packs a repository into an AI-friendly context bundle. | TZ operates during a live Claude Code session; repository packing is a different, complementary workflow. |

**Choose the tool for the job.** If you need a cross-agent proxy or reversible compression layer, evaluate RTK, Headroom, Context Mode and LeanCTX directly. If durable searchable session memory is the main requirement, evaluate Claude-Mem. If you need multi-agent usage reports, evaluate ccusage. If you need a portable snapshot of a codebase, use Repomix. TOKEN ZOMBIE's focus is the local Claude Code workflow: reduce noisy context, preserve the source, and make the next step easier to continue.

See the dated [competitive review](docs/COMPETITIVE-REVIEW-2026-12-11.md) for scope notes and the [upstream audit](docs/UPSTREAM-AUDIT-2026-12-11.md) for provenance.

</details>

## Compatibility

| Host | Status |
|---|---|
| Claude Code (macOS, Linux, Windows) | Supported and tested: hooks, status bar, safety checks |
| Codex CLI | Usage reading plus a ready-made rules file |
| Cursor, Windsurf, Gemini, Cline, Roo, Antigravity, OpenCode | Ready-made rules file (`tz adapters --rules <host>`); experimental |

Details and how to file a compatibility report: [Compatibility](docs/COMPAT.md).

## Good to know

- Every trimmed output is stored in full. `tz recall` returns it exactly.
- The safety layer is a guardrail for common destructive commands and secret-file reads, not a sandbox. Keep backups as usual.
- Optional adapters for other open-source tools are **off by default**. Turn one on after reading its entry in the [adapter registry](catalog/oss-registry.json).
- Needs Python 3.8+ (Claude offers to install it).

## Troubleshooting

| Symptom | What to do |
|---|---|
| No TOKEN ZOMBIE bar | Restart Claude Code, then run `tz doctor` |
| `tz: command not found` | Run it from inside Claude Code as `/token-zombie:tz …` |
| A command was blocked | The reason is shown. Re-run it yourself if you are sure, or ask Claude to use a safer form |
| Output looks too short | Run `tz recall` for the full text |
| Python missing | `sh bin/tzpy --install` |

## Built on other people's work

TOKEN ZOMBIE credits every open-source project it uses or learned from, with its licence, in [CREDITS](docs/CREDITS.md) and [NOTICE](NOTICE). A generated [manifest](third_party/UPSTREAM-MANIFEST.json) lists the bundled third-party folders and is checked by a test.

## FAQ

**How do I reduce Claude Code token usage?** Most waste is long tool output (test logs, builds, big file reads) that is re-sent on every later step. TOKEN ZOMBIE trims it as it happens, keeps the error lines it finds, and lets you recall the full text with `tz recall`. The [benchmark](docs/BENCHMARK.md) shows which error lines the automatic trim can still hide.

**Is TOKEN ZOMBIE made by Anthropic?** No. It is an independent open-source project; it installs through the normal Claude Code plugin marketplace.

**Does it work with Codex, Cursor or Gemini?** Claude Code is the tested target. Other agents get a rules file only and are experimental: see [Compatibility](docs/COMPAT.md).

**What does it save?** Your own number: run `tz gain`. What we have measured so far is in [Measured, not promised](#measured-not-promised).

<br>

## Star history

<a href="https://star-history.com/#rishavm713-create/token-zombie&Date"><picture>
<source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=rishavm713-create/token-zombie&type=Date&theme=dark">
<img alt="Star history chart for rishavm713-create/token-zombie" src="https://api.star-history.com/svg?repos=rishavm713-create/token-zombie&type=Date" width="600">
</picture></a>

The chart is drawn by star-history.com from GitHub's own star data and refreshes on its own. Nothing here is edited by hand.

## Privacy

TOKEN ZOMBIE reads your Claude Code chats **on your own computer** and sends no analytics to its author. **The plugin updates itself:** once a day it downloads the newest version from GitHub, used after your next restart ([how to turn it off](#updates)). The weekly check for tool updates is off unless you turn it on. Some commands you run yourself use the internet. The [privacy notice](docs/legal/PRIVACY.md) lists what is stored and where.

## Licence

Open source under the **Apache License 2.0**. The design and glue that make its parts work together are **SUTRA INTELLIGENCE**; keep the [NOTICE](NOTICE) credits when you share it. Open-source parts from others keep their own licences, and versions released earlier under MIT stay MIT. [LICENSE](LICENSE) · [NOTICE](NOTICE) · [Terms](docs/legal/TERMS.md) Every project TZ credits, with its licence and what TZ takes: [docs/CREDITS.md](docs/CREDITS.md). [Full upstream provenance audit](docs/UPSTREAM-AUDIT-2026-12-11.md).

## Contributing

If TOKEN ZOMBIE saved you tokens, a GitHub star helps other Claude Code users find it.

For issues and pull requests, read [CONTRIBUTING](.github/CONTRIBUTING.md) first. Security problems go to the private channel in [SECURITY](.github/SECURITY.md), not to public issues.

New here? Start with the [tutorial](docs/TUTORIAL.md), the [roadmap](docs/ROADMAP.md) (with a help-wanted column) and the [good first issues](https://github.com/rishavm713-create/token-zombie/labels/good%20first%20issue). Compatibility reports and savings numbers go in [Discussions](https://github.com/rishavm713-create/token-zombie/discussions).

<br>

---

<p align="center">TOKEN ZOMBIE is one of the <a href="https://rishavm713-create.github.io/sutra-intelligence-site/">Sutra Intelligence</a> products · Created by <a href="https://github.com/rishavm713-create">Rishav Mishra</a> · <a href="https://rishavm713-create.github.io/">Portfolio</a></p>

<p align="center"><a href="https://rishavm713-create.github.io/sutra-intelligence-site/">Sutra Intelligence</a> · <a href="https://github.com/rishavm713-create/file-sutra">FileSutra</a> · <a href="https://editsutra.github.io/">EditSutra</a> · <a href="https://github.com/rishavm713-create/clientsutra">ClientSutra</a> · <a href="https://github.com/rishavm713-create/jobsutra">JobSutra</a> · <a href="https://github.com/rishavm713-create/websutra">WebSutra</a></p>
