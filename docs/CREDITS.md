# Credits

Token Zombie stands on open-source work. The table below lists core upstream projects that informed adapted code and behaviour. It is not a complete dependency or vendored-source inventory: optional adapters, idea-only references and bundled upstream trees are catalogued in [the dated upstream audit](UPSTREAM-AUDIT-2026-12-11.md). [NOTICE](../NOTICE) is the legal attribution record; per-directory licence and provenance files under `third_party/` govern those upstream materials. Where a record says "idea only" or "no source copied", the TZ implementation is original.

For the broader 62-directory inventory, audit findings and follow-up priorities, see [the upstream audit](UPSTREAM-AUDIT-2026-12-11.md) and [the upstream inventory](UPSTREAM-INVENTORY.md).

If a maintainer would like the credit worded differently, please open an issue and it will be changed.

| Project | Licence | What TZ takes |
|---|---|---|
| [23blocks-OS/ai-maestro](https://github.com/23blocks-OS/ai-maestro) | MIT | bin/tzbackoff.py (crash restart adapted from lib/crash-restart.ts and services/crash-restart-service.ts). |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | MIT | bin/tzbudget.py (response-depth table and 25/50/75/100% options from skills/token-budget-advisor; stdlib rebuild, no code vendored). |
| [Aider-AI/aider](https://github.com/Aider-AI/aider) | Apache-2.0 | bin/tzrank.py (definition/reference graph weighting and ranking adapted from aider/repomap.py RepoMap.get_ranked_tags; networkx PageRank replaced by a pure-Python power i |
| [anthropics/skills](https://github.com/anthropics/skills) | see NOTICE | bin/tzaskills.py validate_text, adapted from skills/skill-creator/scripts/quick_validate.py (modified: stdlib frontmatter reader, Claude Code keys accepted unless strict) |
| [ast-grep/ast-grep](https://github.com/ast-grep/ast-grep) | MIT | bin/tzsg.py (metavariable grammar and parity cases; the matcher is new). |
| [ccusage/ccusage](https://github.com/ccusage/ccusage) | MIT | bin/tzusage.py blocks() (5-hour block rules) and usable() (auto-compact usable-context share); behaviour rebuilt, no code copied. |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT | bin/tzdebt.py (adapted from skills/ponytail-debt/SKILL.md) and the shortcut-comment rule in bin/tz-start.py. |
| [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) | MIT OR Apache-2.0 (dual-licensed; TZ retains MIT) | bin/tzfast.py (adapted). |
| [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) | MIT | bin/tzscope.py (host matching adapted from engine/scope.py; test cases from its self-test). |
| [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin) | MIT | bin/tzcompound.py (adapted from ce-compound and ce-code-review scripts). |
| [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) | MIT | bin/tzspec.py (adapted from src/core parsers, specs-apply, validation and schemas/spec-driven; ported to Python and cut down). |
| [gastownhall/beads](https://github.com/gastownhall/beads) | MIT | bin/tzsup.py ready()/blocked_by (dependency-edge + ready-query idea; source is Go, TZ code independent, no source copied). |
| [harbor-framework/harbor](https://github.com/harbor-framework/harbor) | Apache-2.0 | bin/tzscrub.py (adapted from harbor redaction.py, changed). |
| [harbor-framework/terminal-bench-1](https://github.com/harbor-framework/terminal-bench-1) | Apache-2.0 | bin/tztbench.py (task parsing, resolve rule and pass@k, ported to Python stdlib and changed). |
| [headroomlabs-ai/headroom](https://github.com/headroomlabs-ai/headroom) | Apache-2.0 | bin/tzcrush.py (outlier retention for JSON arrays: idea from the SmartCrusher; its implementation is Rust-backed, so TZ's code is independent pure Python, no source copie |
| [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) | Apache-2.0 | bin/tzclihelp.py (adapted from cli-anything-plugin/skill_generator.py; modified, changes listed in the file header). Upstream has no NOTICE file. |
| [humanlayer/humanlayer](https://github.com/humanlayer/humanlayer) | Apache-2.0 | bin/tzhumanlayer.py, a modified Python port of .claude/hooks/block-test-output-filtering.sh, plus a rebuild of the phase workflow in apps/riptide-rpi-claude-plugin (imple |
| [jokim1/karpathy-skills](https://github.com/jokim1/karpathy-skills) | MIT | bin/tzreplayrank.py (token-size x replay ranking and verified-slice baseline/snapshot/auto-revert rules from skills/karpathy-audit and karpathy-refactor SKILL.md; Python |
| [kenryu42/cc-safety-net](https://github.com/kenryu42/cc-safety-net) | MIT | bin/tzops.py (RULES: destructive-command catalogue adapted from src/core/rules/destructive.ts, rewritten as regexes; no code run or vendored). |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | see NOTICE | bin/tztrace.py (trace model and cost details, changed). Nothing from ee/ directories. |
| [mattpocock/skills](https://github.com/mattpocock/skills) | MIT | bin/tzgitguard.py (blocked-command list from git-guardrails-claude-code, changed), skills/tz-craft references. |
| [microsoft/TokenEconomizer](https://github.com/microsoft/TokenEconomizer) | MIT | bin/tztoolprune.py (evidence rule from plugin/fold.py enough_evidence, protected tool set, deny-list apply/restore bookkeeping; ported to Python with changes). bin/tzmatr |
| [mksglu/context-mode](https://github.com/mksglu/context-mode) | see NOTICE | idea / reference (see NOTICE) |
| [morluto/rea](https://github.com/morluto/rea) | MIT | bin/tzscrub.py mark_untrusted() (idea of labelling target output as untrusted data; no source copied). |
| [obra/superpowers](https://github.com/obra/superpowers) | MIT | bin/tzclaim.py (adapted from verification-before-completion), skills/tz-craft references. |
| [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk) | MIT | bin/tzstuck.py (stuck patterns and thresholds adapted from stuck_detector.py; parity cases from tests/cross/test_stuck_detector.py). |
| [oraios/serena](https://github.com/oraios/serena) | see NOTICE | idea / reference (see NOTICE) |
| [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) | MIT | bin/tzhandoff.py tail_lines (function copied verbatim from scripts/inject-plan.py; used to bound reading of MASTER.md). MIT permission notice as above applies. |
| [parcadei/Continuous-Claude-v3](https://github.com/parcadei/Continuous-Claude-v3) | MIT | bin/tzfit.py plan_inject() startup policy (pointer only on a fresh start; behaviour only). |
| [rtk-ai/rtk](https://github.com/rtk-ai/rtk) | Apache-2.0 | bin/tzcrush.py clean (strip ANSI / progress redraws / blank runs: idea only, no source copied). |
| [ruvnet/ruflo](https://github.com/ruvnet/ruflo) | MIT | bin/tzbudget.py (alert_level / is_raised / budget_of adapted from plugins/ruflo-mods/hooks/cost/budget.ts, ported to Python). |
| [sirmalloc/ccstatusline](https://github.com/sirmalloc/ccstatusline) | MIT | bin/tzusage.py blocks() (5-hour block rules) and usable() (auto-compact usable-context share); behaviour rebuilt, no code copied. |
| [smtg-ai/claude-squad](https://github.com/smtg-ai/claude-squad) | AGPL-3.0 | bin/tzsquad.py (documented behaviour only; original code, no code, text or assets copied). |
| [SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) | MIT | bin/tzagent.py (--wall and --max-errors run limits, idea from agents/default.py; own code). |
| [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench) | MIT | bin/tzswebench.py (test-log parsers and FAIL_TO_PASS/PASS_TO_PASS grading adapted from the upstream harness; no Docker, no dataset). |
| [SylphxAI/repomap](https://github.com/SylphxAI/repomap) | MIT | bin/tzimpact.py (idea of the `impact` output only; independent code). |
| [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | Apache-2.0 | bin/tzfit.py fit() (hook-output budget idea from ContextBudget.ts; own code). |
| [tree-sitter/tree-sitter](https://github.com/tree-sitter/tree-sitter) | MIT | bin/tzts.py (tag rules adapted from crates/tags/src/tags.rs). py-tree-sitter (MIT, Copyright (c) 2019 Max Brunsfeld, GitHub) is optional at runtime; neither it nor any gr |
| [ultraworkers/claw-code](https://github.com/ultraworkers/claw-code) | MIT | bin/tzclaw.py (documented behaviour "stale-branch detection before broad verification" only; original code). |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | see NOTICE | nothing copied. bin/tzskillcheck.py and skills/tz-craft/references/ are original. |
| [Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) | MIT | bin/tzteam.py (staged flow, claim recovery and verify gate; ported to stdlib Python). |
| [yvgude/lean-ctx](https://github.com/yvgude/lean-ctx) | Apache-2.0 | bin/tzout.py _reread (unchanged re-read stub: idea; source is Rust, TZ code independent, no source copied). |
| [zilliztech/memsearch](https://github.com/zilliztech/memsearch) | MIT | bin/tzmem.py (chunker: 1500 chars, 2-line overlap, sha256[:16] ids; own code, SQLite FTS5 instead of Milvus). |

Licences are recorded per the specific upstream component used, not inferred from repository-wide metadata alone. "See NOTICE" means the relevant licence scope or file is documented there; it does not imply that the whole upstream repository has one uniform licence.

## Optional adapters, bundled tools and idea-only references

These projects are not all core runtime dependencies. Their state is described in [catalog/oss-registry.json](../catalog/oss-registry.json) and [the full upstream audit](UPSTREAM-AUDIT-2026-12-11.md).

| Project | TZ relationship |
|---|---|
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | Optional local validation/style adapter; selected scripts are bundled; compression command is not used. |
| [microsoft/LLMLingua](https://github.com/microsoft/LLMLingua) | Optional lossy prompt-compression adapter; model download is explicit. |
| [yamadashy/repomix](https://github.com/yamadashy/repomix) | Optional local-only repository packing adapter. |
| [microsoft/markitdown](https://github.com/microsoft/markitdown) | Optional local file-to-Markdown conversion adapter. |
| [anthropics/single-agent-loop-kit](https://github.com/anthropics/single-agent-loop-kit) | Offline smoke evaluation and on-demand method reference. |
| [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify), [zzet/gortex](https://github.com/zzet/gortex), [tokensave-dev/tokensave-cli](https://github.com/tokensave-dev/tokensave-cli), [redhat-et/ripwire](https://github.com/redhat-et/ripwire) | Optional graph CLI adapters; telemetry is disabled/guarded and commands are allow-listed. |
| [karanb192/cache-tax](https://github.com/karanb192/cache-tax) | Keep-warm cost-planning reference; TZ planner sends no pings. |
| [jarrodwatts/claude-hud](https://github.com/jarrodwatts/claude-hud) | Statusline layout reference; TZ renderer is original and not wired by default. |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | Explicit local-model CLI adapter; never auto-run. |
| [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | Security checklist reference and optional skill material. |
| [ciembor/agent-rules-books](https://github.com/ciembor/agent-rules-books) | Condensed clean-code rules rewrite in the optional catalog. |
| [microsoft/FreeHand](https://github.com/microsoft/FreeHand) | Idea-only reference; TZ prompt text is original. |
| [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | Idea-only reference for compact browser snapshots; TZ implementation is original. |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Public README behaviour reference for hookify and bounded loops; TZ implementation is original. |
| [qybaihe/bla](https://github.com/qybaihe/bla) | Idea-only reference for read-only decoys and restore workflow. |
| [DeadInternetStudios/100x-engineer-skill](https://github.com/DeadInternetStudios/100x-engineer-skill) | Optional adapter invokes a separately installed CLI; no source is vendored. |
| [alexgreensh/token-optimizer](https://github.com/alexgreensh/token-optimizer) | Explicitly not copied; clean-room implementation from public feature descriptions only. |
| [mksglu/context-mode](https://github.com/mksglu/context-mode), [oraios/serena](https://github.com/oraios/serena) | Clean-room behaviour references; no source, prompts or docstrings copied. |
| [Google Research harness2](https://github.com/google-research/harness2) | Idea-only reference; no code copied. |
| [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | Optional reference only in the file-based memory adapter; no daemon is wired by that adapter. |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | Optional/reference source; separately credited in the core table for the budget-advisor adaptation. |

| [upstash/context7](https://github.com/upstash/context7) | Idea-only reference for fetching only relevant documentation passages; no source copied. |
| [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) | Idea-only reference for fresh-context reviewer patterns; no source copied. |
| [Automattic/harper](https://github.com/Automattic/harper) | Idea-only reference for local text linting; no source copied. |
| [run-llama/liteparse](https://github.com/run-llama/liteparse) | Idea-only reference for local document parsing; no source copied. |
| claude-code-setup (exact repository URL not recorded in NOTICE) | Idea-only reference for `tz recommend`; exact upstream repository identity should be confirmed before this credit is treated as a canonical source link. |
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) and [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | Ideas behind `skills/tz-lean-rules` and the core rules, rewritten in TZ wording (Apache-2.0 and MIT). |
| [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) | Ideas behind `skills/tz-plan-files`, rewritten in TZ wording (MIT). |
| [DeadInternetStudios/100x-engineer-skill](https://github.com/DeadInternetStudios/100x-engineer-skill) | Ideas behind `skills/tz-build-blocks`, rewritten in TZ wording (MIT). |
| [headroomlabs-ai/headroom](https://github.com/headroomlabs-ai/headroom) | Ideas behind `skills/tz-compress-rules`, rewritten in TZ wording; no proxy, no telemetry (Apache-2.0). |
| Anthropic "Unhobbling Agent Harnesses" guidance (Dec 2026, as reported by press; original post not located) | Idea-only reference for the audit step in `skills/tz-lean-claudemd`; no text copied, no figures used. |
| [Anthropic Claude Code documentation](https://docs.anthropic.com/en/docs/claude-code/overview) | Documentation and engineering-pattern references; no source code copied. |

For all optional integrations, consult the registry and each adapter's own help text. A directory under `third_party/` does not mean the code is automatically executed, installed, injected into context or enabled by default.
