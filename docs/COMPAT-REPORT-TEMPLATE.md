# External-agent compatibility report template

Copy this file into `docs/compat-reports/` as `HOST-YYYY-MM-DD.md` (for example
`cursor-2026-12-09.md`) and fill in every section. A report with empty sections is not
evidence: delete nothing, write `not tested` where you did not check something.

Rules-only behaviour (the generated rules file, `skillpack`, SKILL.md sections 1–5) and
hooks/statusline integration are different claims — keep them in separate rows. **A host
is verified only when every check below is reproduced with the commands listed**; otherwise
it stays `UNVERIFIED` and the "Limitations" section must say what is missing.

## Host

| Field | Value |
|---|---|
| Host (product) | |
| Version | |
| Date tested | |
| OS + version | |
| TZ version (git commit) | `git -C token-zombie rev-parse HEAD` output |
| Python version | `python3 --version` output |

## Installation method

Exactly how TZ (or its rules) was installed for this host — paste the commands you ran
(`./install.sh`, `tz adapters --rules HOST --out FILE`, manual copy, …) and their output
summary. If you edited any generated file by hand, list the edits.

## Capability matrix

One row per capability. `Verified` means you reproduced it on this host in this session
and can show the command + output; `Expected` means the docs claim it; `Not tested` means
you did not check it.

| Capability | Claim | Result (Verified / Not tested / Fails) | Command you ran |
|---|---|---|---|
| Rules file generated | | | |
| Rules load on this host | | | |
| Hooks fire (PreToolUse etc.) | | | |
| Statusline / panel shows | | | |
| `tz-guard` denies a dangerous command | | | |
| `tz logc` / trim runs | | | |
| Handoff files usable from this host | | | |

## Tested commands

The exact commands you ran and the observed results (paste the relevant output, trimmed).
Each row must end in what you observed: `as expected`, `different: …`, or `failed: …`.

## Observed results

A short prose summary of what worked and what did not, with references to the rows above.

## Limitations

What is NOT covered by this report: untested hosts, versions or OSes, features you could
not reach, and any code paths you skipped.

## Redaction

Before posting this report:

- [ ] No API keys, tokens, passwords, or session cookies (grep for `key`, `token`, `secret`, `password`).
- [ ] No real file paths that identify you (replace your home folder path with `~` and company paths with `~/…`).
- [ ] No full transcripts — quote single trimmed lines only.
- [ ] No names, email addresses, or phone numbers.

## Verification statement

State ONE of the following, with the evidence rows that support it:

- `VERIFIED` — every capability above was reproduced with the commands in this report.
- `UNVERIFIED` — some capabilities were not tested or failed; see Limitations.
