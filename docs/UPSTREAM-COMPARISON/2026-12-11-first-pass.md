# Upstream comparison, first pass (2026-12-11)

Scope: five projects found by a GitHub search that TZ does not credit, run through TZ's adoption gate. A project is adopted and credited only if (1) its licence allows the use, (2) it beats TZ on the same inputs with numbers, (3) TZ keeps correctness and local-first behaviour, and (4) the change comes with a test, a NOTICE entry and a CREDITS row. Otherwise it is recorded as "keep independent" and not credited. Method: shallow clone into a scratch folder, read licence, README and the source that does the comparable job. Only tokenfold was also run (below); for the other four, every decision rests on reading code, not on a benchmark. Nothing here is credited in NOTICE because nothing was adopted.

| Project | Licence (read from the file) | What it is | TZ counterpart | Decision |
|---|---|---|---|---|
| [snchimata/tokenfold](https://github.com/snchimata/tokenfold) | Apache-2.0 | SDK (Python/TypeScript over a Rust core) that fits context to a token budget for apps calling LLM APIs | `tzcrush` / `tzlogc` (hook-level trimming of tool output) | **Keep independent** (different layer). Idea to learn: group-atomic selection, so an error row never survives without the request it answers. Check whether TZ's `tz condense` can drop a tool call but keep its result. |
| [nadimtuhin/claude-token-optimizer](https://github.com/nadimtuhin/claude-token-optimizer) | MIT | `measure` and `prune` for what CLAUDE.md makes Claude reread each session | `tz startup --compare` (measures what a new chat loads, labelled MEASURED/EST/UNKNOWN) | **Keep independent.** TZ already measures. Its `prune` rewrites the owner's notes; TZ stays advice-only on purpose. |
| [phuryn/claude-usage](https://github.com/phuryn/claude-usage) | MIT | SQLite scanner plus web dashboard of Claude Code usage and dollar cost | `tzusage` (dedupe with fullest count wins, 5-minute vs 1-hour cache writes, thinking tokens) | **Keep independent.** Same parsing detail. It adds dollar cost and a dashboard; TZ counts tokens because the owner is on a plan. |
| [tigerless-labs/agent-memory](https://github.com/tigerless-labs/agent-memory) | MIT | Plain-Markdown memory with a local ranked index that answers with paths | `tz note`, memsearch (credited) | **Keep independent** for now; revisit when TZ memory search is benchmarked. |
| [ranxianglei/billion-context](https://github.com/ranxianglei/billion-context) | MIT **plus an extra condition**: a product that uses it must show a visible credit and link | Context compression for month-long sessions | `tz condense`, compact flow | **Ideas only.** The extra condition means copying code would put an attribution duty on TZ's site. Not adopted. |

GitHub shows billion-context as "other" licence because of that extra condition. Verified by reading its LICENSE.

## Measured: tokenfold 0.6.2 against TZ on TZ's own benchmark logs

Setup: `pip install tokenfold tokenfold-select-runtime` in a throwaway virtualenv (no source build). Inputs: 46 logs from the deterministic corpus (`bench/make_corpus.py`), 869,592 characters, 624 error-line occurrences counted by the benchmark's independent regex oracle (`bench/run.py`). TZ output = `bin/tzlogc.py FILE`. Tokenfold was given the same size budget as TZ's output (chars/4) with `budget_mode="best_effort"`.

| | Output size | Error-line occurrences kept | Time for 46 files |
|---|---|---|---|
| TZ `tzlogc` | 641,288 chars (74% of input) | 624 / 624 | 1.35 s (one process per file) |
| tokenfold `fit()` | 869,592 chars (100%, unchanged) | 624 / 624 | 0.19 s |

Tokenfold changed nothing at any budget (receipt: `selection_disabled`). Its trimming needs the optional Select runtime, explicit model-bundle provisioning (see its `docs/sdk-migration.md`) and a query to rank groups against, so it answers "which groups matter for this question", not "trim this tool output". Selection mode was **not** run. Caveats: 46 small logs, TZ's reduction on them is modest; not the Claude tokenizer; one machine. Decision stays **keep independent**.

## Upstream contribution scan (rtk-ai/rtk)

Looked for a bug TZ could report or fix without duplicating someone. Result: **none free**.

- #5124 (shadow savings leave stderr out): assigned to another contributor.
- #5110 (hook skips `$(...)` and loop bodies): a contributor said they would take it, PR #5113 open.
- #4818 and #4819 (missing-file message, exit codes): fix PRs #4978 and #4836 already open.

Small bugs there are claimed within days. The better use of time is reviewing or testing open PRs, or measuring something upstream cannot (for example Headroom's cache and token modes, measured locally on 2026-12-11: cache mode about 5% smaller requests; token mode about 72% smaller but it rewrites earlier turns and so breaks the prompt cache). Nothing has been posted; any post needs the maintainer's approval of the exact text first.

## Local finding fixed

`tests/v21/test_split.py` and `test_speed.py` failed on the maintainer's machine only: the harness read the maintainer's saved session policy and `ship_fast: false` from `~/.claude/token-zombie/config.json`. Fixed in `tests/v21/harness.py` (throwaway `TZ_HOME`, empty `HOME` while `tzlib` loads). Both pass with the real settings now.
