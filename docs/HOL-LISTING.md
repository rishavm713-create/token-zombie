# HOL Guard listing, growth and release pack

Everything here is ready to paste into the HOL dashboard (Plugins > Token Zombie > Manage). Every URL was checked to return HTTP 200.

## Listing fields (7)

| Field | Value |
|---|---|
| Icon (512x512 PNG) | https://raw.githubusercontent.com/rishavm713-create/token-zombie/main/.claude-plugin/icon.png |
| Screenshot 1 | https://raw.githubusercontent.com/rishavm713-create/token-zombie/main/docs/img/dashboard.png |
| Screenshot 2 | https://raw.githubusercontent.com/rishavm713-create/token-zombie/main/docs/img/toolbar-real.png |
| Screenshot 3 | https://raw.githubusercontent.com/rishavm713-create/token-zombie/main/docs/img/toolbar-new.png |
| Demo video | https://raw.githubusercontent.com/rishavm713-create/token-zombie/main/docs/img/trailer.mp4 (also: https://rishavm713-create.github.io/token-zombie/) |
| Keywords | claude-code, claude-code-plugin, claude-code-hooks, token-optimization, token-saver, context-management, context-window, llm-cost, handoff, local-first |
| Documentation URL | https://github.com/rishavm713-create/token-zombie#readme |
| Website | https://rishavm713-create.github.io/token-zombie/ |
| Source | https://github.com/rishavm713-create/token-zombie |

**Short description (under 160 characters):** Local-first Claude Code plugin: trims noisy tool output without hiding errors, warns before a chat gets expensive, saves your place for the next chat.

**Description:** Token Zombie is a free, local Claude Code plugin that cuts the tokens a long session wastes. It shortens noisy command output while keeping the full text on your computer, warns before a chat gets expensive, shows a live status bar above the prompt, and writes a short handoff (done, left, next step) so the next chat starts without a long re-explanation. No analytics. The only optional network call is a weekly check of GitHub for tool updates. Apache 2.0.

**Install:**
```
claude plugin marketplace add rishavm713-create/token-zombie && claude plugin install token-zombie@token-zombie
```
**Compatibility:** Claude Code (hooks, status bar, handoffs). macOS, Linux, Windows (Git Bash). Needs Python 3.8+. Other agent hosts (Codex, Cursor, Gemini and others) get a rules file only; see `docs/COMPAT.md`.

## Free growth checklist

1. **Free launch page:** dashboard action, uses the listing fields above. No repo change needed.
2. **Catalog feature eligibility:** gated by a passing scan plus complete listing fields; this PR clears the scan findings (see `HOL-SECURITY-REMEDIATION.md`).
3. **Blue membership badge:** paid. Not purchased.
4. **Download HOL Guard:** optional. `pipx install hol-guard` protects the machine of someone installing plugins; it does not change this plugin's listing. Install it if you want to run Guard yourself.
5. **Verified README badge:** the official badge is HOL's registry endpoint, which shows the live state:
   ```
   [![HOL Guard](https://img.shields.io/endpoint?url=https%3A%2F%2Fhol.org%2Fapi%2Fregistry%2Fbadges%2Fguard%2Frishavm713-create%2Ftoken-zombie&style=flat-square)](https://hol.org/guard)
   ```
   On 2026-12-21 that endpoint returns `Unprotected` for this repo, so it is deliberately not in the README yet. Add the line above once the endpoint returns `Protected`.
6. **HOL blog founder story:** draft below.

## Founder story (draft for HOL blog)

**Title:** I built a plugin that stops Claude Code from burning my tokens

I kept hitting my weekly Claude limit, and the reason was boring: a long build log, pasted again and again, billed on every message. So I built Token Zombie. It shortens noisy output but keeps the full text on disk, so an error is never hidden. It warns me before a chat gets expensive and writes a three-line handoff so the next chat starts clean. It runs entirely on my machine, with no analytics, and it is Apache 2.0. Submitting it to HOL Guard made me read my own code the way a stranger would: I found a test that quietly started failing when its fixture date aged out, and a few strings a scanner mistook for secrets. I fixed the real one, rewrote the others, and documented what I left alone. If you install plugins that run hooks on your machine, that is the review I would want you to be able to see.

## Release readiness

- Token Zombie is installed through the Claude Code plugin marketplace (`claude plugin marketplace add rishavm713-create/token-zombie`), straight from GitHub. It is not an npm package: `npm view token-zombie` returns 404, and the `bin/tz.js` launcher in `package.json` is a helper, not the install path.
- The repo has tags and GitHub Releases (v2.8.3, v2.8.2, v2.8.1) with no attached assets. That is the likely gap behind "no verified release".
- Not published to npm: publishing is not technically required for a marketplace plugin, and the name is free, so publishing only to tick a box would add an unneeded supply-chain surface.
- The dashboard's exact Release checklist items are visible only when signed in. If they ask for release evidence, the repo-side input is the scanner's release flags: `plugin-scanner scan . --source-revision <sha> --release-version 2.8.3 --package-digest sha256:<digest>`.
