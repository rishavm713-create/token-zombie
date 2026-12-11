---
name: tz-prove-the-work
description: Done means proven: show real output before saying finished, builder never grades itself, corrections become checks, and one-way doors (send, delete, pay, publish) need a human. Use before claiming done or before any irreversible step.
license: MIT
---
# tz-prove-the-work
Own wording. Sources: handoffs/five-rules-prove-the-work-2026-12-06.md, claude-code-5-handoffs-lydia-hi-2026-12-06.md. Rows 13-17,58,60,61. Extends careful-zones, breaker-agent, tz-real-users (use those for the full flow).
1. Before building, write the pass check in one line (command, screenshot or output that proves it).
2. Run it and show the real output. "Should work" is not done.
3. The builder never approves its own work: a fresh-context reviewer (`/code-review`, reviewer agent, or another model) checks first.
4. One-way doors need a human or a hard block: send, delete, pay, publish, push, overwrite. Test: "if this is wrong once, can I take it back?" If no, stop and ask.
5. Every correction you make twice becomes a check (test or hook), not another CLAUDE.md line.
6. Money, tickets and stock: test two users at once (breaker-agent case). Never copy another company's product without permission.
7. Releases: gradual rollout, rollback step and monitoring named before shipping.
8. UNVERIFIED: share of tokens spent on verification vs building; measure on a fixed task set before claiming a ratio.
- Large feature: a fresh agent writes the tests before the code; then ask "what is missing for you to check your own work?" and set that up.
- Every undo or fix: `tz slop add "..."`; `tz slop` shows whether corrections are rising (then tighten checks first). A task not finished: `tz slop impossible add "TASK" "WRONG" --why unclear|no-check|model`; retry the list on a new model.
How to test: say "done" on a task with no run output; the skill must make the reply show a check result first.
Chat suggestion (when no check exists): "No check yet: say 'add a check' and I will write a one-line test first."
- Verify skill: for a UI change open the app, check the change, and save the steps as a verification skill so the next run repeats them. Track an outcome check per task: cost per outcome (tokens spent vs what shipped), not tokens alone.
