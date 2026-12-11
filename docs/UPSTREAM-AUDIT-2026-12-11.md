# Token Zombie upstream provenance and repository quality audit
**Audit date:** 2026-12-11  
**Repository reviewed:** https://github.com/rishavm713-create/token-zombie  
**Base:** `main` at audit start  
**Scope:** GitHub provenance records, NOTICE, root and third-party licences, source-file attribution headers, optional OSS adapter registry, vendored/reference directories and upstream GitHub repository metadata.

> This is a technical provenance and repository-maintenance audit, not a legal opinion or a complete source-code similarity scan. It distinguishes direct adaptations, copied files, idea-only references, optional adapters, and unrelated transitive dependencies. A repository's presence under `third_party/` does not by itself mean its code is imported into TZ Core.

## Executive summary
- `docs/CREDITS.md` names **43 upstream GitHub repositories** in its main table.
- The `third_party/` tree contains **63 top-level upstream-related directories**. These include licence-only folders, full optional adapter snapshots, research notes and bundled dependency material; they are not 63 active runtime dependencies.
- `NOTICE` contains additional optional integrations and idea-only references not represented in the Credits table. Its own claim that the Credits page covers every NOTICE project was therefore too broad.
- The core attribution model is generally strong: many adapted files identify the upstream file, licence, copyright and local changes. Some references explicitly say idea-only or clean-room.
- Confirmed documentation defects: old Harbor / Terminal-Bench source URLs in NOTICE and the Terminal-Bench code header; fast-anything is dual-licensed upstream but some records described only one of its two licence choices.
- Confirmed opt-in safety defect: several entries in `catalog/oss-registry.json` had per-tool `default: on` flags even though the registry and `bin/tzoss.py` say all optional adapters start OFF. The runtime uses those per-tool flags, so the top-level `default: off` was not sufficient.
- No evidence in this metadata/documentation pass establishes that the AGPL-3.0 Claude Squad source is copied. The repository records behaviour-only use and retains a provenance note.
- Context Mode and Serena are explicitly treated as clean-room/idea-only due to missing single SPDX licence metadata; do not vendor their source without a fresh licence review.
- Some optional adapters execute third-party CLIs or load third-party scripts. Their safety, update, and allow-list boundaries deserve ongoing tests.

## 1. Source inventory

### 1.1 Core adapted / referenced repositories (43)
These are the repositories linked in the current `docs/CREDITS.md` core table. Their individual source-to-TZ mapping is recorded there and in `NOTICE`.

1. 23blocks-OS/ai-maestro
2. affaan-m/ECC
3. Aider-AI/aider
4. anthropics/skills
5. ast-grep/ast-grep
6. ccusage/ccusage
7. DietrichGebert/ponytail
8. EL4CTEO/fast-anything
9. elementalsouls/Claude-BugHunter
10. EveryInc/compound-engineering-plugin
11. Fission-AI/OpenSpec
12. gastownhall/beads
13. harbor-framework/harbor
14. harbor-framework/terminal-bench-1
15. headroomlabs-ai/headroom
16. HKUDS/CLI-Anything
17. humanlayer/humanlayer
18. jokim1/karpathy-skills
19. kenryu42/cc-safety-net
20. langfuse/langfuse
21. mattpocock/skills
22. microsoft/TokenEconomizer
23. mksglu/context-mode
24. morluto/rea
25. obra/superpowers
26. OpenHands/software-agent-sdk
27. oraios/serena
28. OthmanAdi/planning-with-files
29. parcadei/Continuous-Claude-v3
30. rtk-ai/rtk
31. ruvnet/ruflo
32. sirmalloc/ccstatusline
33. smtg-ai/claude-squad
34. SWE-agent/mini-swe-agent
35. SWE-bench/SWE-bench
36. SylphxAI/repomap
37. thedotmack/claude-mem
38. tree-sitter/tree-sitter
39. ultraworkers/claw-code
40. vercel-labs/agent-skills
41. Yeachan-Heo/oh-my-claudecode
42. yvgude/lean-ctx
43. zilliztech/memsearch

This is not a list of 43 copied libraries. The records mix adapted code, verbatim small functions, parity fixtures, behaviour ports, ideas only, and clean-room implementations. See the per-file descriptions in `docs/CREDITS.md` and `NOTICE`.

### 1.2 Additional optional adapters and references in NOTICE
The following projects are named in NOTICE beyond the 43 core rows. Optional adapter state is defined by `catalog/oss-registry.json`; most are on-demand, not automatically injected into a Claude Code session.

| Upstream | TZ use / disposition | Licence recorded in repository |
|---|---|---|
| JuliusBrussee/caveman | Optional local validation/style adapter; selected scripts vendored; compression command deliberately not used. | Apache-2.0 |
| DietrichGebert/ponytail | Optional rules and codebase-map adapter; selected content/scripts vendored. | MIT |
| microsoft/LLMLingua | Optional lossy prompt-compression adapter; model download on first use. | MIT |
| yamadashy/repomix | Optional local-directory packing adapter; npm package installed separately. | MIT |
| microsoft/markitdown | Optional local file-to-Markdown adapter; package installed separately. | MIT |
| anthropics/single-agent-loop-kit | Offline smoke evaluation and on-demand skill reference. | Apache-2.0 |
| Graphify-Labs/graphify | Optional graph adapter allow-list. | Apache-2.0 / MIT components |
| zzet/gortex | Optional graph adapter allow-list; binary installed separately. | Apache-2.0 |
| tokensave-dev/tokensave-cli | Optional graph adapter allow-list; binary installed separately. | MIT |
| redhat-et/ripwire | Optional graph adapter allow-list; binary installed separately. | Apache-2.0 |
| karanb192/cache-tax | Keep-warm cost-planning idea and price table; no automatic pings. | MIT |
| jarrodwatts/claude-hud | Statusline layout reference; TZ renderer is independent and not wired by default. | MIT |
| ggml-org/llama.cpp | Explicit local-model CLI adapter; not auto-run. | MIT |
| headroomlabs-ai/headroom | Status-only adapter; proxy is not started and telemetry is explicitly discussed. | Apache-2.0 |
| DeadInternetStudios/100x-engineer-skill | Optional adapter invokes the user's separately installed CLI; not vendored. | MIT |
| cloudflare/security-audit-skill | Security checklist reference / selected skill material. | MIT |
| ciembor/agent-rules-books | Condensed rewrite of clean-code rules in optional catalog skill. | MIT |
| microsoft/FreeHand | Idea-only reference for one-tool/short-prompt design. | MIT |
| vercel-labs/agent-browser | Idea-only reference for compact page snapshots; TZ implementation is original. | Apache-2.0 |
| anthropics/claude-plugins-official | Public README conventions used for hookify / bounded-loop behaviour; TZ implementation is original. | Apache-2.0 |
| qybaihe/bla | Idea-only reference for read-only decoys and restore workflow. | MIT |
| Google Research / harness2 | Idea-only reference; no code copied according to NOTICE. | Apache-2.0 |
| anthropics/single-agent-loop-kit | Also used as a method reference; own wording and implementation. | Apache-2.0 |
| 100x / DeadInternetStudios | Also referenced for per-block verification; TZ implementation is original. | MIT |
| alexgreensh/token-optimizer | Explicitly NOT copied; clean-room design only. | PolyForm Noncommercial |
| mksglu/context-mode | Clean-room behaviour description only; no source, prompts or assets copied. | No single licence assertion recorded |
| oraios/serena | Clean-room symbol-navigation behaviour only; no source, prompts or docstrings copied. | No single licence assertion recorded |
| claude-code-setup | Idea-only reference for recommendations; TZ implementation is original. | Apache-2.0 (as recorded) |
| Anthropic Claude Code docs / engineering articles | Public documentation references, not code bundles. | Documentation terms; no source copied |

The optional catalog currently has 15 named tool entries. Its adapters must remain opt-in and the registry description must not imply every referenced tool is installed or enabled.

### 1.3 Top-level third_party directories (63)
The current tree includes these 63 directories. This inventory is intentionally separate from the direct-adaptation table: several folders are only licence/provenance copies or research material, while others contain optional tool source trees.

`agent-skills`, `ai-maestro`, `aider`, `anthropic-skills`, `askills`, `ast-grep`, `beads`, `bughunter`, `cache-tax`, `caveman`, `cc-safety-net`, `ccstatusline`, `ccusage`, `claude-hud`, `claude-mem`, `claude-squad`, `claw-code`, `cli-anything`, `compound-engineering`, `context-mode`, `context7`, `continuous-claude`, `ecc`, `elephant-goldfish-model`, `everything-claude-code`, `fast-anything`, `gortex`, `graphify`, `harbor`, `harness2`, `harper`, `headroom`, `humanlayer`, `karpathy`, `langfuse`, `lean-ctx`, `liteparse`, `llama.cpp`, `llmlingua`, `markitdown`, `mattpocock-skills`, `memsearch`, `mini-swe-agent`, `oh-my-claudecode`, `openhands`, `openspec`, `planning-with-files`, `ponytail`, `rea`, `repomap`, `repomix`, `ripwire`, `rtk`, `ruflo`, `security-audit-skill`, `serena`, `single-agent-loop-kit`, `superpowers`, `swe-bench`, `terminal-bench`, `tokeneconomizer`, `tokensave`, `tree-sitter`.

A path-level check found licence or provenance evidence in 61 of the 63 top-level directories. The remaining `third_party/anthropic-skills/` contains only a README stating that GitHub reports no repository-level licence and that no skill text or scripts are copied; the separate `third_party/askills/LICENSE` covers the specifically adapted skill-creator validator. Keep this distinction explicit.

The exact vendored files, pinned commits and dependency closure should be maintained per directory. For example, Gortex, Graphify, Ripwire and Tokensave have explicit `UPSTREAM.md` pins and say full source is not vendored; caveman, LLMLingua, MarkItDown, Repomix, TokenEconomizer and single-agent-loop-kit have larger optional/reference trees. Do not describe the whole `third_party/` tree as one dependency set.

## 2. Upstream metadata checks
GitHub repository metadata was queried for all 43 core rows on 2026-12-11. The snapshot showed all 43 repositories were non-archived at query time. It is not a source-code review and stars/push dates are not a quality score.

Examples of metadata requiring careful interpretation:
- GitHub returns `NOASSERTION` for Langfuse, Context Mode and Serena even though repository-local licence texts / component scopes are described in TZ's NOTICE. Preserve the component-level distinction; do not infer a whole-repository licence from one folder.
- Anthropic Skills and Vercel Agent Skills have no root licence assertion in the API. TZ records the specific skill-creator subdirectory licence for the adapted validator, and records no copying from Agent Skills.
- Claude Squad is AGPL-3.0. TZ says behaviour-only, no source/text/assets copied; keep it that way unless a separate compatibility and legal review is completed.
- RTK has mixed licensing. TZ explicitly excludes the BUSL-1.1 engine/proxy and only adapts the Apache-2.0 CLI/OSS portion.
- fast-anything's upstream repository contains both `LICENSE-MIT` and `LICENSE-APACHE`. The vendored `third_party/fast-anything/LICENSE` is MIT. The TZ source header's MIT attribution is valid; the index should describe the upstream as dual-licensed rather than say only Apache or only MIT.

## 3. Confirmed fixes applied in this audit branch
1. Canonicalized Harbor and Terminal-Bench source URLs to the current GitHub repositories used by TZ: `harbor-framework/harbor` and `harbor-framework/terminal-bench-1`. Updated the Terminal-Bench source header to match.
2. Clarified fast-anything as dual-licensed upstream (MIT OR Apache-2.0); retained the local MIT licence copy and MIT source attribution.
3. Expanded the Credits page to explain its scope and link the complete provenance audit, including optional adapters and idea-only references.
4. Removed all per-tool `default: on` values from the optional OSS registry so all 15 adapters now start OFF; users must explicitly run `tz oss on NAME` before `tz oss run NAME`.
5. Added a regression check to `tests/test_oss_b.sh` for default-off, explicit enable and disable behaviour. The repository's test policy says these adapter tests are not to be run without owner approval, so this audit did not execute them.

## 4. Findings and remediation priorities

### P0 — release-blocking provenance hygiene
- Keep `NOTICE`, `docs/CREDITS.md`, source headers, third-party licence copies, and optional registry in sync.
- The default-off registry fix is important: do not reintroduce per-tool `default: on` values unless the product's opt-in contract is deliberately changed and reviewed.
- For every adapted file, retain upstream URL, exact upstream file/function, copyright/licence, adaptation type and material changes. Do not label an idea-only implementation as copied code.
- For every vendored source tree, pin a commit and preserve its licence and notices. If there is no licence, do not vendor source or assets.
- Add an automated provenance consistency check that detects referenced repository/path mismatches, missing licence files, and uncredited source directories.
- Review source-file headers against the exact upstream revisions, especially the larger ports: Aider, OpenSpec, CLI-Anything, HumanLayer, RTK, TokenEconomizer, Langfuse, Claude-Mem, Memsearch, ccusage and ccstatusline.

### P1 — optional adapter security and supply chain
- Preserve default-off/on-demand behaviour for external tools; test that adapters do not install plugins, register hooks, start daemons, open proxies or enable telemetry implicitly.
- Review command allow-lists in `bin/tzoss_graph.py` per subcommand and per flag. Its own header notes the current allow-list is first-argument-only and should be tightened if upstream CLIs add dangerous flags.
- Pin package versions and checksums for separately installed CLIs; make update and uninstall paths explicit.
- Keep LLMLingua's model download, Repomix local-path restriction, MarkItDown plugin disabling and Headroom's status-only posture covered by tests.
- Test file-path containment, symlink behaviour, subprocess argument handling, timeouts, environment inheritance and telemetry variables for every adapter.

### P1 — vendored source and licence maintenance
- Add a generated inventory containing directory, upstream URL, commit/tag, licence expression, vendored file count, runtime status and responsible adapter.
- Separate `third_party/` into clear categories (adapted-source licences, optional tool source, fixtures, research-only notes) over time; avoid a disruptive move without updating paths/tests.
- Verify all nested dependencies and notices for large upstream trees (especially Gortex/Ripwire, MarkItDown, Repomix, LLMLingua and TokenEconomizer).
- Re-check the sound asset's permission evidence and retain the exact source, creator statement and allowed-use terms. A video description claiming "free to use" is not a substitute for a clear licence grant if the terms are ambiguous.

### P2 — GitHub project quality
- Keep Apache-2.0 root licence and NOTICE aligned; the separate SUTRA document must not imply proprietary terms override the root OSS licence.
- Publish a clear "what is first-party vs optional upstream" page.
- Add a scheduled upstream drift report for pinned source snapshots and licences.
- Make CI run provenance checks alongside the existing test suite.
- Ensure GitHub Security Policy, CODEOWNERS, issue templates and contribution instructions reflect the current maintainers and supported host matrix.

## 5. Source-to-code map
The primary mapping is in `docs/CREDITS.md` and the per-file headers. Key adaptation clusters include:
- Ranking / repo maps: Aider, Repomap, Tree-sitter.
- Tool output and compression: RTK, Headroom, lean-ctx, TokenEconomizer.
- Planning / handoff / workflow: planning-with-files, OpenSpec, Continuous-Claude, HumanLayer, oh-my-claudecode, compound-engineering.
- Safety / security: cc-safety-net, Harbor redaction, REA, Claude-BugHunter, Cloudflare security-audit-skill.
- Usage / budget / telemetry: ccusage, ccstatusline, Ruflo, Langfuse.
- Memory / observations: Claude-Mem, Memsearch.
- Evaluation / agent loops: mini-swe-agent, OpenHands, SWE-bench, Terminal-Bench, single-agent-loop-kit.

## 6. What this audit does not claim
- It is not a legal opinion, SPDX certification, SBOM, malware scan, full dependency vulnerability scan or similarity-plagiarism scan.
- It does not prove every adaptation is line-by-line equivalent or that every upstream branch is the exact revision originally studied.
- GitHub stars, commit dates and API licence labels are metadata snapshots, not quality or legal conclusions.
- The optional adapter directories are not all active dependencies. Many are opt-in or reference-only.
- No local test suite was run through this GitHub API-only pass. CI status must be checked separately after the PR is opened.

## 7. Primary repository records
- `NOTICE`
- `LICENSE`
- `docs/CREDITS.md`
- `catalog/oss-registry.json`
- `docs/legal/LICENSE-SUTRA-INTELLIGENCE.md`
- `third_party/*/UPSTREAM.md`, `PROVENANCE.txt`, `NOTICE` and `LICENSE` files
- Source headers in `bin/tz*.py`
