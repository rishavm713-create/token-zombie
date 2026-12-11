# Token Zombie competitor SEO audit
**Research date:** 2026-12-11  
**Scope:** Public search results, public GitHub repository metadata and README content inspected during this audit.  
**Purpose:** Competitor positioning, search-intent gaps and an evidence-led content roadmap.

## Executive summary
Token Zombie (TZ) is a local-first Claude Code plugin. Its defensible angle is the combination of automatic tool-output trimming, local full-text recall (`tz recall`), error-aware handling, safety checks, context warnings, session handoff/checkpoint continuity and explicit MEASURED / EST / UNKNOWN labels.

This is not one homogeneous market. Competitors operate at different layers:
1. CLI output filters (RTK and similar).
2. Hook-based output compressors (Token Zombie, context-saver, Toonify and related plugins).
3. API/proxy and conversation compressors (Headroom proxy modes, Rolling Context).
4. Workflow, memory and usage optimizers (tokenSaver, Claude-Mem, budget/usage tools).

Do not compare percentages unless the denominator and method are identical. Characters, estimated tokens, provider input tokens, cache reads/writes, tool-output reduction and cost per successful task are different metrics.

## Confirmed competitor snapshot (GitHub API, 2026-12-11)
Star/fork counts are snapshots, not quality metrics. Features and numeric performance statements below are descriptions from the projects' own public materials, not independent test results.

| Product | Stars / forks | Licence | Main layer and public positioning | Strategic implication for TZ |
|---|---:|---|---|---|
| [RTK](https://github.com/rtk-ai/rtk) | 89,511 / 5,793 | Apache-2.0 | Rust CLI proxy filtering common developer commands; repository advertises 60–90% less output for covered commands. | Strong command-coverage and install UX. Do not clone it; explain coexistence and measure same command fixtures. |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | 81,897 / 6,478 | Apache-2.0 | Python/TS library, proxy, MCP and agent wrapper; README says 21–57% fewer input tokens on four agent scenarios, 90%+ on repeated JSON/log lines and little on prose. | Strong benchmark and multi-agent footprint. TZ should publish a reproducible task-quality benchmark and state its narrower tested host scope. |
| [tokenSaver](https://github.com/Brucee/tokensaver) | 56 / 7 | MIT | MCP tool fusion (Search/Edit/SQL), AST skeletons, subagents, recall and savings accounting; Claude Code + Codex. | Workflow compression differs from TZ's output-hook focus. |
| [context-saver](https://github.com/bargom/claude-context-saver) | 0 / 0 | MIT | Claude Code hook; local filters plus optional Sonnet summaries for large shell/MCP output; archive and savings tally. | Very close direct competitor. Compare exactness, summary-model cost, latency and failure handling. |
| [Claude Token Saver](https://github.com/dbrownjave/claude-token-saver) | 0 / 0 | MIT | In-process mod with command guards, output trimming, cache-aware controls and a context pane. | Clear visibility/UI narrative. TZ's own metrics and status UX should be easier to understand. |
| [hakob17 token saver](https://github.com/hakob17/claude-token-saver-plugin) | 0 / 0 | No SPDX returned | Coding plugin + desktop-app plugin, model routing, context warnings and handoff. | Adjacent competitor; verify licence and live operation before claims. |
| [Avishss Token-saver](https://github.com/Avishss/Token-saver) | 0 / 0 | MIT | Guard hooks, session primer, oversized-output watcher and handoff. | Compare guard semantics and safe escape hatches. |
| [Toonify MCP](https://github.com/PCIRCLE-AI/toonify-mcp) | 67 / 11 | MIT | Structured output compression (JSON/YAML/logs), plugin, MCP and pipe modes. | Publish a supported-format matrix and exact recall / round-trip evidence. |
| [Rolling Context](https://github.com/NodeNestor/claude-rolling-context) | 36 / 9 | MIT | HTTPS proxy for rolling conversation compression; recent turns remain verbatim. | Different layer from hook-level tool-output trimming; explain proxy trust and setup tradeoffs. |
| [ct-token-saver](https://github.com/CredibleThought/ct-token-saver) | 0 / 0 | No SPDX returned | Combines terse reply steering and Headroom-inspired output cleanup with a pane. | Adjacent product; claims include estimated values and borrowed ideas; no copying. |
| [Magic Compact](https://github.com/aerovato/magic-compact) | 182 / 22 | BSD-3-Clause | Lossless context compression for Claude Code/OpenCode; README says development paused for its successor. | Do not present as actively maintained without current activity verification. |
| [Morph Claude Code plugin](https://github.com/morphllm/morph-claude-code-plugin) | 30 / 6 | No SPDX returned | Morph compaction integration. | Adjacent product; licence and independent evidence need further checks. |

### Additional category references
- [Caveman](https://github.com/juliusbrussee/caveman): terse model output/style; optimizes what the model writes rather than only shell output.
- [Claude-Mem](https://github.com/thedotmack/claude-mem): cross-session memory, not an output compressor.
- [Token Optimizer MCP](https://github.com/cocaxcode/token-optimizer-mcp): discovered as an observability/budget/coaching competitor. Repo metadata could not be fetched on the requested `main` ref in this check; branch and source require follow-up.
- [bryanvine/token-saver](https://github.com/bryanvine/token-saver): model routing, delegation and cache-aware auditing. Same branch lookup issue; follow-up needed before treating claims as confirmed.
- [Awesome LLM Token Reduction](https://github.com/congvmit/awesome-llm-token-reduction): discovery list, not a quality ranking.
- [Plug and Ship category list](https://plugandship.dev/claude-code/plugins/reduce-token-usage): third-party directory reported 144 matches in its 2026-11-23 update; broader than direct output-compression competitors.

## What competitor numbers mean
- RTK's repo describes a 60–90% output reduction for selected common commands. Its docs explicitly caution that output reduction is not bill reduction; token counts are estimates based on bytes/4.
- Headroom's README describes 21–57% fewer input tokens on four agent scenarios and much higher reductions on repeated JSON/log data, with little effect on prose. Its published benchmarks separate compression overhead and accuracy tests.
- context-saver shows a 7,066-to-561 token example in its README; its optional summary-model path uses Claude and therefore has its own usage/latency cost.
- Rolling Context transforms older conversation history behind a proxy; it is not the same treatment as truncating a tool result.
- Token Zombie's own benchmark documentation says its local tests measure output characters, error-line retention, recall and hook cost; tokens are estimated as chars/4. End-to-end provider token savings and task-success quality are not yet proven by a controlled multi-trial A/B. The existing offline replay result in the repo is 0.58% net input-equivalent across 1,025 chats. Do not replace this with output-compression percentages.

## Search intent map
These are target query clusters, not measured search volumes or verified Google positions. Actual demand and rankings require Search Console or a rank tracker.

| Query cluster | Intent | Destination | Priority |
|---|---|---|---|
| Token Zombie / Token Zombie plugin | Brand / navigational | Homepage + README | P0 |
| Claude Code token saver | Commercial investigation | Homepage + comparison page | P0 |
| Reduce Claude Code token usage | Informational | Practical guide | P0 |
| Claude Code context management | Informational | Future context-management explainer | P1 |
| Claude Code output compression | Product comparison | Comparison page + benchmark guide | P1 |
| RTK alternative / RTK vs Token Zombie | Comparison | Comparison page | P1 |
| Headroom alternative / Headroom vs Token Zombie | Comparison | Comparison page | P1 |
| Claude Code session handoff / resume | Task-specific | Handoff tutorial | P1 |
| Claude Code usage tracker / cost monitor | Task-specific | Explain the local ledger and limits accurately | P2 |
| Claude Code local-first safe hooks | Trust / security | Privacy and security documentation | P2 |

Avoid keyword stuffing and thin pages for every query. The `keywords` meta element should not be treated as a Google ranking lever; use distinct titles, useful visible copy, headings, links and evidence.

## Website audit
Reviewed the homepage, robots.txt, sitemap.xml, README, compatibility and benchmark docs on the repository's main branch during this audit.

Strengths:
- Homepage already has canonical URL, title, meta description, Open Graph/Twitter, JSON-LD, FAQs, demo and detailed feature material.
- robots.txt and sitemap.xml exist.
- README covers install, privacy, features, caveats and benchmark material.
- The project openly distinguishes real Claude Code support from experimental rules-only adapters.

Gaps:
1. No Search Console evidence was available. No ranking/traffic lift can be claimed.
2. Homepage has a very large feature inventory; search visitors need an easy “what it is / who it is for / how it differs” path.
3. The sitemap originally listed only the homepage; useful comparison and guide pages were missing.
4. The repo has research docs but needed a public, crawlable neutral comparison page.
5. Homepage's `keywords` meta tag is not a meaningful standalone strategy.
6. Structured data version and facts must remain synchronized and genuinely visible/true.
7. Avoid cannibalization: comparison page and tutorial must target distinct intents.

## Recommended content architecture
1. Homepage: brand query + Claude Code token saver intent; preserve hero headline.
2. `compare.html`: neutral comparison of TZ, RTK, Headroom, context-saver, Toonify, Rolling Context and adjacent tools.
3. `guide/reduce-claude-code-token-usage.html`: practical tutorial covering context, output, repeated reads, cache and quality-adjusted measurement.
4. Future context-management explainer: distinguish context, cache, output, provider usage and task cost.
5. Public benchmark page: exact method, limitations, test corpus, error oracle, recall and overhead.
6. Privacy/security page: local storage, update-check default, network-using optional commands and data flow.

## Technical SEO checklist
- One descriptive H1 and logical headings per page.
- Unique titles/descriptions; no duplicate keyword-targeted doorway pages.
- Self-canonical on every indexable page.
- Only publish useful, live 200-status pages in sitemap; meaningful lastmod dates.
- Crawlable navigation links, responsive mobile layout, fast static delivery.
- SoftwareApplication schema only for verified facts; FAQ schema only for visible FAQs; Article schema for editorial pages.
- No fake ratings, reviews, competitor endorsements or unsupported savings claims.
- Verify every internal URL, sitemap and canonical after deployment.

## Legitimate distribution plan
1. Keep README install and release notes accurate and evidence-backed.
2. Submit to relevant plugin directories only where submissions are allowed and descriptions are truthful.
3. Publish a technical post showing a real trim/recall/error-preservation example and the measurement limits.
4. Invite independent reproduction of the benchmark and publish negative results too.
5. Participate in developer communities only where self-promotion is permitted; provide useful answers, not spam.
6. Seek links through documentation, integrations, useful demos and upstream contributions—not link farms or paid spam.

## Priority roadmap
**P0:** comparison page, practical guide, homepage internal links, sitemap, page/link validation, Search Console property and sitemap submission (owner account required).  
**P1:** dedicated public benchmark page with caveats, context-management explainer, structured FAQ based on real user questions, monthly competitor refresh.  
**P2:** monitor indexation, brand vs non-brand queries, CTR, position, backlinks, page speed, broken links and competitor releases.

## Sources
### Competitor repositories
- https://github.com/rtk-ai/rtk
- https://github.com/headroomlabs-ai/headroom
- https://github.com/Brucee/tokensaver
- https://github.com/bargom/claude-context-saver
- https://github.com/dbrownjave/claude-token-saver
- https://github.com/hakob17/claude-token-saver-plugin
- https://github.com/Avishss/Token-saver
- https://github.com/PCIRCLE-AI/toonify-mcp
- https://github.com/NodeNestor/claude-rolling-context
- https://github.com/CredibleThought/ct-token-saver
- https://github.com/aerovato/magic-compact
- https://github.com/morphllm/morph-claude-code-plugin
- https://github.com/thedotmack/claude-mem
- https://github.com/juliusbrussee/caveman

### Discovery / benchmark references
- https://plugandship.dev/claude-code/plugins/reduce-token-usage
- https://github.com/congvmit/awesome-llm-token-reduction
- https://docs.headroomlabs.ai/docs/benchmarks
- https://github.com/headroomlabs-ai/headroom/blob/main/wiki/benchmarks.md
- https://github.com/rtk-ai/rtk/blob/develop/CLAUDE.md
- https://www.claudepluginhub.com/plugins/ppgranger-token-saver
- https://aidive.dev/club/free-resources/token-saving-stack/
- https://docs.statesync.net/coding-agent-cost-tools-compared

### Token Zombie documentation
- https://github.com/rishavm713-create/token-zombie/blob/main/README.md
- https://github.com/rishavm713-create/token-zombie/blob/main/docs/BENCHMARK.md
- https://github.com/rishavm713-create/token-zombie/blob/main/docs/BENCHMARK-METHOD.md
- https://github.com/rishavm713-create/token-zombie/blob/main/docs/COMPETITIVE-GAP-ANALYSIS.md
- https://github.com/rishavm713-create/token-zombie/blob/main/docs/COMPETITOR-LEARNINGS.md
- https://github.com/rishavm713-create/token-zombie/blob/main/docs/COMPAT.md

## Limitations
This is a point-in-time public web and GitHub audit, not a complete Google SERP crawl, paid Ahrefs/Semrush backlink export, search-volume study, live installation test of every competitor, or Search Console analysis. Stars/forks are snapshots. Public competitor feature claims are attributed rather than independently verified unless stated. Search volume, ranking positions, backlinks, domain authority, conversions and Google Search Console data remain UNKNOWN.
