# Token Zombie upstream repository and provenance audit
**Audit date:** 2026-12-11  
**Base audited:** `main` snapshot read through GitHub API  
**Working branch:** `audit/upstream-provenance-quality`  
**Purpose:** Verify which external repositories TZ credits, what the project says it takes from them, whether provenance/licence files exist, and fix repository-quality defects found during the pass.

## Executive summary

The repository contains substantially more upstream material than the headline feature credits suggest:
- 43 project rows in `docs/CREDITS.md`.
- 62 top-level directories under `third_party/`.
- 55 GitHub repository links in `NOTICE` (some repeated or grouped).
- Core attribution is distributed across `NOTICE`, `docs/CREDITS.md`, `docs/UPSTREAM-INVENTORY.md`, source-file headers and optional adapter snapshots.

This audit reconciled the published provenance records and inspected the repository tree, the legal notices, the project credit table, selected source headers, the contributor/security rules and benchmark method. It is a first-pass provenance and repository-quality audit—not a full legal opinion or a line-by-line diff of every upstream source tree.

## Complete third_party directory inventory

The 62 directories present in `third_party/` at the audited main snapshot:

`agent-skills`, `ai-maestro`, `aider`, `anthropic-skills`, `askills`, `ast-grep`, `beads`, `bughunter`, `cache-tax`, `caveman`, `cc-safety-net`, `ccstatusline`, `ccusage`, `claude-hud`, `claude-mem`, `claude-squad`, `claw-code`, `cli-anything`, `compound-engineering`, `context-mode`, `context7`, `continuous-claude`, `ecc`, `elephant-goldfish-model`, `everything-claude-code`, `fast-anything`, `gortex`, `graphify`, `harbor`, `harness2`, `harper`, `headroom`, `humanlayer`, `karpathy`, `langfuse`, `lean-ctx`, `liteparse`, `llama.cpp`, `llmlingua`, `markitdown`, `mattpocock-skills`, `memsearch`, `mini-swe-agent`, `oh-my-claudecode`, `openhands`, `openspec`, `planning-with-files`, `ponytail`, `rea`, `repomap`, `repomix`, `ripwire`, `rtk`, `ruflo`, `security-audit-skill`, `serena`, `single-agent-loop-kit`, `superpowers`, `swe-bench`, `tokeneconomizer`, `tokensave`, `tree-sitter`.

A directory does not imply that its code is bundled into the default runtime. The project describes some as optional adapters, reference-only material, findings, provenance records or ideas. Check the relevant `NOTICE` entry and adapter registry before treating a directory as an active dependency.

## Core projects and claimed TZ touchpoints

The canonical project-by-project table remains [docs/CREDITS.md](CREDITS.md), and the legal notice remains [NOTICE](../NOTICE). The 43 rows cover:

- 23blocks-OS/ai-maestro
- affaan-m/ECC
- Aider-AI/aider
- anthropics/skills
- ast-grep/ast-grep
- ccusage/ccusage
- DietrichGebert/ponytail
- EL4CTEO/fast-anything
- elementalsouls/Claude-BugHunter
- EveryInc/compound-engineering-plugin
- Fission-AI/OpenSpec
- gastownhall/beads
- harbor-framework/harbor
- harbor-framework/terminal-bench-1
- headroomlabs-ai/headroom
- HKUDS/CLI-Anything
- humanlayer/humanlayer
- jokim1/karpathy-skills
- kenryu42/cc-safety-net
- langfuse/langfuse
- mattpocock/skills
- microsoft/TokenEconomizer
- mksglu/context-mode
- morluto/rea
- obra/superpowers
- OpenHands/software-agent-sdk
- oraios/serena
- OthmanAdi/planning-with-files
- parcadei/Continuous-Claude-v3
- rtk-ai/rtk
- ruvnet/ruflo
- sirmalloc/ccstatusline
- smtg-ai/claude-squad
- SWE-agent/mini-swe-agent
- SWE-bench/SWE-bench
- SylphxAI/repomap
- thedotmack/claude-mem
- tree-sitter/tree-sitter
- ultraworkers/claw-code
- vercel-labs/agent-skills
- Yeachan-Heo/oh-my-claudecode
- yvgude/lean-ctx
- zilliztech/memsearch

The source attribution table names the corresponding TZ files and describes whether code was copied, ported, independently rebuilt, or used only as an idea. The actual source headers should remain the final cross-check when a table and a file disagree.

## Optional adapter / research sources

The 62 vendored/reference directories also include optional or research integrations named in NOTICE, including Caveman, Ponytail, LLMLingua, Repomix, MarkItDown, single-agent-loop-kit, Graphify, Gortex, TokenSave, Claude-Mem, Planning with Files, ECC, Ripwire, Cache Tax, Claude HUD, Cloudflare security-audit-skill, llama.cpp and Headroom, plus related agent/rules repositories. Their presence must not be described as default dependencies without checking the registry and execution path.

## Findings and corrections made on this branch

### 1. Missing Terminal-Bench licence copy — corrected
- `docs/UPSTREAM-INVENTORY.md` marked the Terminal-Bench modified port as having no licence copy.
- The public `harbor-framework/terminal-bench-1` repository reports Apache-2.0 and contains a root `LICENSE`.
- Added the retrieved Apache-2.0 text at `third_party/terminal-bench-1/LICENSE`.
- Updated the inventory to record the copy.

### 2. Terminal-Bench source identity mismatch — documented, not silently resolved
- `bin/tztbench.py` and `NOTICE` historically named `laude-institute/terminal-bench`.
- `docs/CREDITS.md` and `docs/UPSTREAM-INVENTORY.md` named `harbor-framework/terminal-bench-1`.
- The currently inspected README in `harbor-framework/terminal-bench-1` still links to the historical Laude Institute URL, while its current repository reports Apache-2.0.
- Updated the source header and NOTICE to show both the original project URL and the currently inspected public repository. The exact historical commit ancestry should still be verified before treating the two repository identities as legally identical.

### 3. Langfuse licence classification — corrected
- GitHub does not expose a simple SPDX licence field for Langfuse, but its root `LICENSE` is explicit: content outside `ee/` is MIT; the `ee/` directories are separately licensed.
- TZ's `bin/tztrace.py` header identifies selected source paths and says no `ee/` code is used.
- Updated the inventory to state the scoped MIT terms instead of saying the licence is unclear. This does not authorize use of any `ee/` content.

### 4. Duplicate/malformed import comment in tzhandoff — cleaned
- `bin/tzhandoff.py` had the `tzutf8` import comment and the regular import statement concatenated on one physical line, followed by the same import again.
- Cleaned it to one standalone `tzutf8` import and one regular import line. This is a no-behaviour cleanup; the existing handoff test suite should still be run.

## Licence and provenance risk register

| Area | Observed state | Required follow-up |
|---|---|---|
| Apache/MIT modified ports | NOTICE generally names source, licence, copyright and TZ touchpoint; licence copies are kept under third_party. | Check every modified port against the exact upstream revision it was derived from; retain required copyright and modification notices. |
| Planning-with-files | NOTICE explicitly says `tail_lines` was copied verbatim and identifies the MIT permission notice. | Keep the MIT notice with the copied substantial portion; verify no additional copied functions are missing from attribution. |
| anthropics/skills | Only the skill-creator component is claimed; NOTICE says Apache-2.0 for that component and no root licence. | Keep the scope narrow; confirm the bundled `third_party/askills/LICENSE` matches the exact skill-creator component and source revision. |
| Langfuse | Root custom licence is MIT outside `ee/`; separate `ee/LICENSE` governs excluded paths. | Maintain a file-level allow-list and confirm no `ee/` code is included in TZ-derived code. |
| context-mode / serena | NOTICE says no code, prompts or assets copied; clean-room behaviour rebuilds. | Preserve independent implementation history and avoid importing unlicensed text/code in future changes. |
| claude-squad | AGPL-3.0 is named but the use is documented behaviour only; no source/text/assets copied. | Keep it clearly labelled idea/reference only and re-check if any implementation is later imported. |
| third_party snapshots | 62 directories include licence, NOTICE, UPSTREAM, PROVENANCE, FINDINGS and reference-only content in different combinations. | Add a machine-checkable manifest with repo URL, commit SHA, retrieval date, licence path, inclusion mode and update policy. Current tree alone does not prove exact source revisions. |
| trademarks/assets | NOTICE says project names/logos are not licensed as trademarks; third-party audio has a separate provenance note. | Keep trademark and asset permissions separate from software copyright licences; obtain evidence for any asset whose rights are based only on a public uploader's claim. |

## Repository engineering review

### Positive controls observed
- `.github/CONTRIBUTING.md` requires Python standard library only, fake HOME tests, no weakened tests, regression coverage, privacy disclosure for network calls, truthful MEASURED/EST/UNKNOWN metrics and redacted evidence.
- `.github/SECURITY.md` documents private vulnerability reporting, local data storage, local-only server binding, token/Host checks, CSP, static-scan limitations and installer boundaries.
- `docs/COMPAT.md` correctly limits verified integration claims to Claude Code; other host adapters are marked experimental/rules-only or explicitly untested.
- `docs/BENCHMARK-METHOD.md` clearly states that the controlled real-session A/B has zero real trials recorded and that offline replay/matrix results do not establish provider-token savings or task quality.

### Gaps / next audit phase
1. There is no single machine-readable upstream manifest with immutable commit SHAs for all 62 directories.
2. The inventory was generated from NOTICE wording and file-path checks; that does not prove code equivalence, licence compatibility or that every modified file header is complete.
3. `docs/UPSTREAM-INVENTORY.md` reports some source files without direct test-name matches. That is a test-discovery signal, not proof of untested code; inspect test coverage and add focused regression tests for the specific functions.
4. The test suite was not executed during this GitHub API-only pass. CI must pass before merge.
5. Exact source revisions for several third_party snapshots and historical transfers remain unverified.
6. The top-level Apache-2.0 licence and separate proprietary SUTRA INTELLIGENCE claims need a human legal review of scope, especially around copied MIT portions and prior MIT releases. This audit is not legal advice.

## Validation status

- GitHub API reads confirmed the base-branch tree, credits, NOTICE, upstream inventory, contributor/security guidance, compatibility statement and benchmark caveats.
- The Apache-2.0 licence was retrieved from the currently published Terminal-Bench repository and added to this branch.
- Four source/docs files were updated on the audit branch; no change was made to `main`.
- No local clone, shell test run, source-level test execution, dependency build, or live Claude Code session test was performed.
- CI results must be checked after GitHub finishes the PR workflows.

## Next engineering priorities

**P0**
- Create `third_party/UPSTREAM-MANIFEST.json` with immutable source URLs/commit SHAs, licence, local path, use mode (copied/modified/idea/reference/optional), TZ touchpoints, and retrieval date.
- Add a checker that validates each manifest entry has a matching NOTICE entry, expected licence/NOTICE/PROVENANCE file and a real local directory.
- Review the verbatim Planning-with-files function and every modified port against its source revision.

**P1**
- Add targeted tests for files/functions flagged by the inventory, beginning with tzrules/tzlevel and the affected adapters.
- Add a scheduled provenance refresh report that flags upstream changes but never auto-updates vendored code.
- Verify all 62 snapshots' upstream remotes and immutable commits.

**P2**
- Publish an upstream contribution policy and a per-upstream issue/PR tracker. Contribute fixes upstream only after maintainers' contribution rules and the exact reusable changes are checked.

## Source of truth
- [NOTICE](../NOTICE)
- [Credits](CREDITS.md)
- [Upstream inventory](UPSTREAM-INVENTORY.md)
- [Contributing](../.github/CONTRIBUTING.md)
- [Security](../.github/SECURITY.md)
- [Compatibility](COMPAT.md)
- [Benchmark method](BENCHMARK-METHOD.md)
