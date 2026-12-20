# Organic launch and growth plan

Nothing here has been posted. Every item needs the maker to post it from their own account. No bought stars, no automated or unsolicited messages, no cross-posting the same text to many communities.

## Trending and Trendshift: what is true
- GitHub Trending ranks by star velocity in a window, per language (this repo's main language: Python) and overall. It cannot be requested or promised. The only lever is real people starring after real use.
- Trendshift: repository submitted 2026-12-21 through its public form. A ranking badge is added to the README only if the repo actually reaches a ranking, using Trendshift's own embed.
- Metadata check: description, homepage and 20 topics are already set on the repo (claude-code, claude-code-plugin, token-optimization and others). No change needed.

## First-screen messaging (README)
Keep the current headline ("Stop paying for tokens Claude Code wastes") and the one-command install. The README now ends with a Star History chart that refreshes from GitHub data.

## 7-day launch
| Day | Action |
|---|---|
| 1 | Merge the security and listing PRs, tag a release with the install line. Post the X thread with the 20-second trailer (`docs/img/trailer.mp4`). |
| 2 | Submit the Anthropic portal form (`ANTHROPIC-SUBMISSION.md`). Finish the HOL dashboard fields (`docs/HOL-LISTING.md`). |
| 3 | LinkedIn post (draft below). |
| 4 | Show HN (draft below), weekday morning US time, stay online to answer. |
| 5 | One Reddit post in a single community that allows self-promotion after reading its rules; answer every comment. |
| 6 | Fix whatever feedback surfaced; file the issues publicly. |
| 7 | Post measured results (from `docs/BENCHMARK.md`) and the list of fixes made from feedback. |

## 30-day plan
Weeks 1-2: answer every issue within a day; label 5 issues `good first issue`. Week 3: file by hand the hesreallyhim issue form once the repo is 14+ days past its first commit with ongoing commits (it is), and PRs to the three PR-based lists in `DIRECTORIES.md`. Week 4: write one honest post on what the savings measurements do and do not show. Track weekly: stars, release downloads, issues opened by others, installs reported.

## Contributors
Label starter issues; add a short "how to add a hook" section to CONTRIBUTING; thank every first PR publicly; ask users who report savings to share a number (never fabricate one).

## Outreach list (people to ask for feedback, not to spam)
Authors of the listed directories (rohitg00, hashgraph-online), people who file token-cost complaints on anthropics/claude-code issues. Send one personal message each, only where it is relevant to something they wrote.

## Drafts
**X:** I kept hitting my Claude Code weekly limit because long build logs were re-billed on every message. Built Token Zombie: trims noisy output (full text stays on disk), warns before a chat gets expensive, writes a handoff for the next chat. Local, no analytics, Apache-2.0. https://github.com/rishavm713-create/token-zombie

**LinkedIn:** Why I built a local plugin for Claude Code. The problem: the same long log is paid for again every turn. What it does: shortens output without hiding errors, warns before a chat gets costly, saves done/left/next for the next chat. What it does not do: send telemetry. Repo and demo: https://rishavm713-create.github.io/token-zombie/

**Show HN:** Show HN: Token Zombie, a local Claude Code plugin that trims noisy tool output. Body: what it does, how recall of the full text works (`tz recall`), what is measured vs estimated in `docs/BENCHMARK.md`, known limits (Claude Code only for hooks; other hosts get rules only), install line. Ask for specific feedback: what would you not trust it with?

**Reddit (r/ClaudeAI or r/ClaudeCode, check the current self-promotion rule first):** same facts as Show HN, shorter, with the trailer GIF and a clear "I made this" disclosure.
