---
name: tz-lean-claudemd
description: Audit CLAUDE.md and rules files for length and waste: per-line "could Claude learn this from code?" test, reasons instead of ALL-CAPS never, code wins over notes, applied-learning lines. Use on a new project, after a model release, or when instructions grow.
license: MIT
---
# tz-lean-claudemd
Own wording. Sources: handoffs/39-claude-code-tricks-2026-12-06.md, harness-engineering-save-usage-2026-12-06.md, 3-token-habits-prompt-cache-2026-12-06.md. Rows 5-9,12,24,66. Extends tz-setup-tips (item 2) and tz-stale-guard.
1. Count lines. Target under ~200 (Anthropic guidance per notes; UNVERIFIED exact figure). Move step-by-step processes into skills.
2. Per line: could Claude learn this from the code or a command? Yes = delete.
3. Rewrite ALL-CAPS and bare "never": give the reason or an alternative ("ask before deleting"). A true never-event becomes a deny rule or hook.
4. Add one line: "when instructions and code disagree, the code wins." UNVERIFIED (single paper); A/B on a stale-instruction task before keeping.
5. Add a short "Applied Learning" section: one line per mistake corrected twice, with the check that now guards it.
6. When Claude missed something, ask "why couldn't you find that without me telling you?" and fix the instructions.
7. Run `/doctor` if this install has it (UNVERIFIED) and read what it proposes; never accept edits blind.
8. Propose edits as a diff; apply to the owner's global file only with a backup copy.
9. Also try Anthropic's own audit if your Claude Code has it: `/doctor prompt-audit` (CLAUDE.md, skills) and `/claude-api harness-audit` (hooks, agent code). Their idea: drop rules written for older models (repeat-checks after every step, forced sub-agents, step-by-step recipes); keep security limits, real project facts and one final check. Read each proposed diff first. Cost figures seen in third-party summaries are UNVERIFIED; measure on your own task.
How to test: run on a file with an ALL-CAPS NEVER line and a line describing a visible folder layout; both must be flagged.
Chat suggestion: "CLAUDE.md is long: say 'trim rules' and I will show a diff to approve."
