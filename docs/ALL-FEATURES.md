# Everything TOKEN ZOMBIE does

[Back to the README](../README.md)

## What is new in this release

TOKEN ZOMBIE saves tokens, tightens coding output and speeds up your chats. The board lists 77 features and marks each done or partial (`tz features`); the commands below exist in `tz help`.

| Group | Command | What it does |
|---|---|---|
| Tokens | `tz web fetch URL --q "question"` | Web page in, only the passages that answer the question out; full text saved, `tz recall` gets it back |
| Tokens | `tz graph q WORDS` | Project map built once, refreshed for changed files only (no LLM) |
| Tokens | `tz tasks` | Context growth per task |
| Tokens | `tz verbosity apply` | Learns how long replies should be from your own logs (median reply length, how often you cut a reply off) and adds one word-cap line at session start; `tz verbosity off` removes it [MEASURED] |
| Tokens | `tz ctxmap` | Where this chat's context goes (your messages, replies, thinking, tool results by tool) and old heavy results still re-sent on every message [EST] |
| Tokens | `tz block save NAME FILE` / `tz block run NAME` | Keep a script the agent wrote and re-run it by name (a few tokens instead of re-writing it); only blocks saved on this machine and unchanged will run |
| Quality | `tz verify` with `blocks` | Check each small part of a change first, then the whole (idea from 100x) |
| Coding | `tz diffcheck` | Dead or duplicate code, unused imports, secrets in added lines, oversized diffs; shortcuts logged to `handoffs/DEBT.md` (`tz debt`) |
| Coding | `tz level`, `tz delegate`, `tz findway`, `tz buildflow` | Write-less levels, Opus plans / Sonnet builds / Haiku bulk, workaround search, build-first plan |
| Speed | `tz sessions plan "A" "B"` | Independent tasks grouped by files, at most 4 in parallel |
| Automation | `tz update` | Weekly tool version check (off by default), safe auto-update with rollback, otherwise asks in chat |
| Automation | automatic handoff at 60k/100k tokens | Handoff written first; fresh sessions follow your `tz choice autosession` answer |
| Automation | `tz loopguard status`, `tz gate` | Loop guard counters; release gate record |

**Proof:** savings are not yet measured end to end with `tz ab`; the only numbers here come from free local measures (for example `tests/measure_graph.sh`) and say what they measured. **Requirements:** Claude Code, Python 3. **Licence:** TOKEN ZOMBIE is open source under the Apache License 2.0. Third-party parts keep their own licences; see `LICENSE` and `NOTICE`.

![TOKEN ZOMBIE demo](img/demo-live.svg)

## ✨ Everything it does

- 💸 **Saves tokens:** trims noisy output (get it back any time with `tz recall`), spots repeated reads, suggests cheaper models, tracks cost.
- ⚠️ **Warns early:** before a chat gets too big or loops. `tz budget` shows your limit.
- 🛡️ **Stays safe:** stops risky commands like `rm -rf /` and false "done" claims.
- 💾 **Never loses your place:** `tz handoff` saves it, `tz resume` continues in a fresh chat.
- 🧭 **Plans and ships:** `tz code` plans, `tz split` finds parallel work, `tz pr` prepares pull requests.
- 🌐 **Web research filter:** `tz web fetch URL --q "question"` fetches a page once (15 min cache) and keeps only the passages that answer it.
- 🔍 **Honest numbers:** measured or estimated, always labelled.

## 🧩 All 77 listed features

Not every one is finished. On the author's Mac, `tz features` reported 45 done, 32 partial and 0 missing (2026-11-30). Run it to see which is which.


<details><summary>Show the full list</summary>

**Understand**

1. Understand the codebase
2. Map files, folders, dependencies
3. Remember conversations and decisions
4. Retrieve project knowledge automatically
5. Remember unfinished tasks
6. Understand existing coding standards
7. Avoid rediscovering what is known

**Save**

8. Compress terminal output
9. Remove irrelevant tool-result info
10. Detect repeated commands and outputs
11. Keep important errors and warnings
12. Store big outputs, retrieve on demand
13. Track every token (all logs, by model/day/category)
14. Track actual and estimated cost
15. Recommend cheaper models
16. Measure whether savings are real

**Execute**

17. Understand large tasks
18. Break tasks into smaller ones
19. Step-by-step plans
20. Find parallel tasks
21. Assign work to coding agents
22. Monitor agents
23. Detect duplicated work
24. Collect agent results
25. Coordinate agents with each other
26. Recover interrupted tasks

**Build**

27. Help build complete apps
28. Coordinate frontend and backend
29. Build APIs and integrations
30. Database architecture
31. Consistency across files
32. Follow project architecture
33. Find missing implementation pieces
34. Continue across sessions

**Test**

35. Run relevant tests
36. Detect bugs and failures
37. Inspect code changes
38. Find missing features
39. Check security risks
40. Help fix errors
41. Re-run failed tests
42. Verify fixes worked
43. Block false completion claims

**Keep**

44. Auto checkpoints
45. Preserve decisions
46. Save unfinished work
47. Recover earlier task states
48. Detailed handoffs
49. Continue after interruptions
50. Prevent repetition

**Workflow**

51. Prepare Git commits
52. Create and manage branches
53. Prepare pull requests
54. Implementation reports
55. Track outstanding tasks
56. Prepare projects for delivery
57. Approval for sensitive operations
58. Verify before declaring complete

**Control**

59. Show active agents
60. Show current tasks
61. Show token use
62. Show cost and savings
63. Show optimization activity
64. Show test results
65. Show checkpoint status
66. Show outstanding work
67. Show completion progress

**Meta**

68. Live status board of all 73 (this list)
69. Test that fails if a DONE row has no real command
70. Write-less intensity levels: `tz level lite|normal|strict`
71. Model delegation rule: `tz delegate` (Opus plans, Sonnet executes, Haiku bulk)
72. Markdown rule files that warn or block: `tz hookify new|list|test|on|off` (enforcement needs the hook snippet in docs/HOOK-SNIPPETS.md)
73. Bounded repeat-until-done loop: `tz ralph start|status|cancel` (needs the Stop hook snippet)
74. Impossible-looking task: `tz findway ask "TASK" "BLOCKER"` lists workarounds and asks you which to take (rule in the lean rules)
75. Build first, test once: `tz buildflow plan --test CMD --part "name:files[:after=x]"`, then `show|done|test`; refuses two writers on one file
76. Legal + security release record: `tz gate release run|record|list|status|require` (27 security items + licence/NOTICE/privacy/terms flags, not legal advice; first push exempt via `tz gate release exempt`; pre-push hook snippet in docs/HOOK-SNIPPETS.md)
77. Loop guard (stops repeated calls/errors, retry storms, runaway subagents, then asks you): `tz loopguard status|reset|check` (needs the PostToolUse hook snippet)

</details>
