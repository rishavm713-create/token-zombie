# tz commands

Run `tz help` for the full list. Exit codes: 0 ok; 1 failure; 2 usage; 3 `status` in STOP state. See also [CLI.md](CLI.md).

| Command | What it does |
|---|---|
| `tz status` / `forecast` / `stats` | Context, tokens, burn, warn state; savings (MEASURED / EST / UNKNOWN) |
| `tz handoff` / `resume` | Save a short note; continue in a fresh chat |
| `tz recall` | Bring back trimmed output |
| `tz budget [show\|check\|set]` | Session and weekly token or USD budgets |
| `tz ccusage` | Cross-check totals against ccusage (if installed) |
| `tz claim` | Shared note board between sessions (`coord post\|list\|claim\|done`) |
| `tz stale` | Stale-branch check against a base |
| `tz clihelp` | List a Python CLI's Click commands from source |
| `tz debt` | Ledger of deliberate-shortcut code comments |
| `tz diag FILE...` | Cheap post-edit check, silent when clean |
| `tz facts` | Learned project facts (show, learn, block, forget) |
| `tz fast` | Profile a hot function, prove a rewrite; speed mode |
| `tz gitguard check "<cmd>"` | Check a git command before running it |
| `tz line` | Status line render, preview, widgets; model advice via `route` |
| `tz memsearch index\|search\|expand` | Progressive recall over Markdown notes |
| `tz obs` | Session observations from hook events (no model call) |
| `tz sandbox` | Run a script, show only a bounded part of its output |
| `tz scrub FILE...` | Replace secret values in files |
| `tz sg PATTERN [paths]` | Structural code search |
| `tz spec` | Per-change spec folders, merged into living specs |
| `tz squad list\|diff\|pause\|resume\|kill\|open` | Manage parallel agent tasks |
| `tz tbench check\|parse` | Validate benchmark task dirs, parse logs |
| `tz team "TASK" --test CMD` | Multi-worker run with test and budget limits |
| `tz trace` | Per-turn token trace from a transcript |
| `tz ts doctor\|tags\|check\|skel` | Tree-sitter style file tags and skeletons |
| `tz depth` | Response-depth budget advisor |
| `tz impact NAME` | Callers by depth, importing files, tests to run |
| `tz condense` | Condense history: keep first and last events, shrink old bulky results |
| `tz sym NAME` | Where NAME is defined (file:line) and files that use it |

## Reading usage and estimate labels

These labels describe the source of a value, not whether it is a bill.

| State | Example | What it means |
|---|---|---|
| Recorded usage | `tz status` (with a transcript): `tokens [actual]` | The input, output, and cache token counts come from usage records in the local chat log. |
| Estimated | `tz status`: `burn [est]` | The forecast is calculated from recent timed replies. It is not a token count reported by the provider. If there are too few timed replies, no burn forecast is given. |
| Both in one report | `tz ccusage daily`: `tokens [actual]` and `cost [est]` | The same report can contain recorded token usage and a cost estimate based on the tool's list prices. The estimate is not the provider's invoice. This is not a separate `Mixed` label in the CLI. |
| Unavailable | `tz ccusage daily`: `no Claude Code log folder found (UNAVAILABLE)` | A missing log directory is not a measured zero. If the directory exists but the selected period has no matching entries, the report instead prints `no usage found for this selection`. |

For the implementation, see the [status formatter](../bin/tzusage.py) and the
[offline usage report](../bin/tzccu.py). The [status tests](../tests/test_usage.sh)
and [offline report tests](../tests/v21/test_g01_ccusage.py) cover these distinctions
with fixture data.
