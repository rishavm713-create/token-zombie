# Initial GitHub quality audit

**Date:** 2026-12-11  
**Repository:** [rishavm713-create/token-zombie](https://github.com/rishavm713-create/token-zombie)  
**Branch:** `audit/github-quality-baseline`  
**Scope:** Public GitHub metadata and repository files inspected through GitHub. This is an initial documentation and repository-structure audit, not a local code execution or complete security/legal audit.

## Verified repository snapshot

The GitHub repository API reported:

- Public, non-fork repository.
- Default branch: `main`.
- Primary language: Python.
- Root licence detected by GitHub: Apache-2.0.
- 1 star, 3 forks, 30 open issues at inspection time.
- Topics include Claude Code, context management, token optimization, local-first and developer tools.
- Repository tree includes README, LICENSE, NOTICE, AGENTS.md, CONTRIBUTING, SECURITY, code of conduct, issue/PR templates, CI, Pages and publish workflows, benchmark corpus/results, tests, docs, adapters, hooks and plugin metadata.

These are a timestamped snapshot, not a quality score.

## Finding 1 — Licence mismatch in docs/REFERENCE.md

**Severity:** High (public legal metadata inconsistency)  
**Evidence:**
- Root `LICENSE` begins with Apache License, Version 2.0.
- GitHub repository metadata reports `Apache-2.0`.
- `README.md` displays Apache 2.0.
- `docs/REFERENCE.md` displayed a MIT badge, described TZ's licence as MIT in its comparison table, and ended with “MIT licence”.

**Action on this branch:** corrected those three statements to Apache 2.0. This change does not alter the root licence or third-party licensing.

**Verification still required:** search the full repository and website source for stale MIT-as-project-licence statements; distinguish those from legitimate third-party MIT licences.

## Finding 2 — Upstream inventory is unusually rich and needs a repeatable audit

`docs/CREDITS.md` explicitly maps credited projects and their influence to TZ paths. Examples include:
- `Aider-AI/aider` → `bin/tzrank.py` and `bin/tzaider.py`.
- `headroomlabs-ai/headroom` → `bin/tzcrush.py` and `bin/tzlogc.py`.
- `ccusage/ccusage` and `sirmalloc/ccstatusline` → usage parsing/5-hour block behaviour.
- `OthmanAdi/planning-with-files` → `bin/tzhandoff.py` and `bin/tzplanfiles.py`.
- `kenryu42/cc-safety-net` → `bin/tzops.py` and `bin/tzrules.py`.
- `Fission-AI/OpenSpec` → `bin/tzspec.py`.
- `humanlayer/humanlayer` → `bin/tzhumanlayer.py`.
- `gastownhall/beads` → dependency/readiness behaviour in TZ's own implementation.

The credits file differentiates adapted code, ports, rebuilt behaviour, and idea-only use. Preserve these distinctions. A project mentioned in the credits is not necessarily a runtime dependency.

## Finding 3 — Documentation must preserve evidence boundaries

`docs/COMPAT.md` explicitly says Claude Code is the real integration target and labels most other host adapters rules-only or unverified. It also states a live Codex session is untested. Keep these labels prominent; do not turn declared capability into verified compatibility.

`docs/ALL-FEATURES.md` says its feature board includes both done and partial items. Preserve those statuses in all marketing surfaces.

`bench/README.md` says token counts use a chars/4 estimate, the error-line oracle is independent regex logic, and real agent-session savings/task success are not measured by that benchmark. These caveats must accompany results.

## Finding 4 — Existing contributor infrastructure is already substantial

The repository tree already contains:
- `.github/CONTRIBUTING.md`
- `.github/SECURITY.md`
- `.github/CODE_OF_CONDUCT.md`
- Bug and feature issue templates
- Pull request template
- CI, clone-check, Pages and publish workflows
- Benchmark scripts and stored run artifacts

Improve and test these assets rather than creating duplicate policies or templates.

## Upstream research — initial verified snapshots

The following live repository metadata was retrieved during this audit. Star counts and push dates change; treat them as a snapshot only.

| Upstream | GitHub-reported licence | Snapshot stars | Research direction |
|---|---|---:|---|
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Apache-2.0 | 81,897 | Lossless output transforms, Rust core, test fixtures, conformance tests and benchmarks |
| [Aider](https://github.com/Aider-AI/aider) | Apache-2.0 | 50,431 | RepoMap ranking, code-context selection, edit formats, lint/test feedback and docs |
| [ccusage](https://github.com/ccusage/ccusage) | MIT | 19,834 | Usage log discovery, parsing, deduplication, statusline formats and provider-specific semantics |
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | Apache-2.0 | 122,560 | Session lifecycle, memory retrieval, storage boundaries, redaction and architecture decisions |

These are not yet complete source-level research reports. Do not infer that high star counts mean TZ should copy their architecture.

## Existing GitHub work to account for

At inspection time, open PRs included:
- #92: non-Claude adapter rules filtering.
- #90: trace usage labels to implementation and tests.
- #89: reproducible keyword-gate performance check.
- #91: external-agent compatibility report template.
- #88: CLI usage/estimate label documentation.
- #86: correction to weekly opt-in update-check wording.
- #87: Cursor rules front matter.

Before duplicating work, inspect each PR's current state, CI checks, review comments and merge status.

Open issues include focused work on Codex compatibility, trimming/recall regression tests, OpenCode rules-only adapter, compatibility reports and CLI trim behaviour. Search current issues before opening new ones.

## Next audit actions

1. Search all tracked files and website source for licence contradictions.
2. Generate a machine-readable upstream inventory from NOTICE, docs/CREDITS.md, third_party and source headers.
3. Verify each adapted source path against its upstream source and local licence copy.
4. Read upstream implementation, tests, release history and open/closed issues for every credited repository.
5. Build feature-by-feature comparisons only where the same problem is genuinely addressed.
6. Reproduce benchmark and correctness claims locally; this GitHub audit did not execute tests.
7. Keep findings and fixes on a review branch until CI and owner review.

## Verification status

- GitHub metadata and selected text files: inspected.
- Reference-page licence wording: corrected on this branch.
- Local test suite: NOT RUN by this GitHub-only audit.
- Full source-code audit: NOT COMPLETE.
- Full third-party licence compliance review: NOT COMPLETE.
- Upstream contribution issues/PRs: no external issues or PRs created.
