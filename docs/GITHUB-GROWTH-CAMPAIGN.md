# TOKEN ZOMBIE — Organic GitHub Growth Campaign

**Status:** internal execution brief; external submissions are prepared but not published.

## Positioning

**One-line description**

Local-first Claude Code plugin that trims noisy tool output, preserves originals for recall, shows context and usage, and adds handoff continuity plus selected pre-tool safety checks.

**Proof points we may state**
- The public offline Bash benchmark reports a 41.35% character reduction.
- It retained 84.93% of error-line occurrences in shortened output.
- Original benchmark files were preserved byte-for-byte: 212 / 212.

**Claims we must not make**
- Do not say “41% fewer tokens” or “41% lower Claude bills”. Character reduction is not provider-token or cost reduction.
- Do not hide the benchmark limitation: 940 error-line occurrences were omitted by the automatic summary, and the current recall CLI is byte-exact in 81 / 212 cases because carriage-return line endings are normalized.
- Do not describe the safety hooks as a sandbox or complete security boundary.

## Current discovery

- The repository already appears on GitHub's `context-window` topic page with relevant topics including `claude-code`, `claude-code-plugin`, `context-management`, `token-optimization`, and `context-engineering`.
- Searches of the following curated lists did not find TOKEN ZOMBIE at the time of this review:
  - `hesreallyhim/awesome-claude-code`
  - `ccplugins/awesome-claude-code-plugins`
  - `rohitg00/awesome-claude-code-toolkit`
  - `composio-community/awesome-claude-plugins`
  - `karanb192/awesome-claude-code-mods`

## Submission queue

### 1. hesreallyhim/awesome-claude-code

**Fit:** high — the list has sections for Memory & Context Persistence and Observability & Monitoring / Usage & Cost.

**Rules:** recommendations must use the web issue form; do not open a PR. A project must be at least 14 days old with ongoing development, or have at least 100 stars. The curator asks for one recommendation at a time, and the description must be a neutral, one-line description rather than a sales pitch.

**Prepared description**

> TOKEN ZOMBIE — A local-first Claude Code plugin that trims noisy tool output, keeps the original for recall, and adds context/usage visibility and session handoffs.

**Action:** submit only after the owner approves the exact recommendation and the age/activity eligibility is confirmed.

### 2. ccplugins/awesome-claude-code-plugins

**Fit:** high — the list covers Claude Code plugins and has Thinking & Knowledge Management, Development Engineering, and Companion Apps & Tools categories.

**Prepared entry**

```markdown
- [TOKEN ZOMBIE](https://github.com/rishavm713-create/token-zombie) — Local-first Claude Code plugin for noisy tool-output trimming, full-output recall, context/usage visibility, session handoffs and selected pre-tool safety checks.
```

**Action:** confirm the repository's current contribution instructions, then submit as a PR only after owner approval.

### 3. rohitg00/awesome-claude-code-toolkit

**Fit:** high — the toolkit accepts plugin entries in its README plugin table and has a documented fork/branch/test/PR process.

**Prepared table row**

```markdown
| [TOKEN ZOMBIE](https://github.com/rishavm713-create/token-zombie) | Local-first Claude Code workflow plugin: trim noisy tool output, recall originals, monitor context/usage, and continue work through handoffs. |
```

**Action:** submit as a PR only after owner approval and after the engineering CI gate is green.

## Execution order

1. Keep the README, release notes, benchmark caveats and installation instructions consistent.
2. Submit to one high-fit curated list at a time; follow each curator's required workflow exactly.
3. After acceptance, add the curator's badge only where invited.
4. Share a short technical demo showing one real noisy-output case, the retained error lines, and recall of the original. No unsupported savings claims.
5. Use Discussions for genuine compatibility reports and reproducible benchmark results; do not use Discussions as promotional spam.

## Measurement

The existing daily **Token Zombie Growth Watch** automation monitors public adoption signals. Review weekly:
- GitHub stars and forks (net change, not raw totals alone)
- Repository traffic: unique visitors, clones and referral sources
- Release downloads and issue/discussion quality
- External list acceptance and referral traffic
- Reproducible user reports of context reduction and recall correctness

## Approval boundary

No external issue, pull request, discussion post, social post, or release announcement is submitted by this brief. The exact text above is ready for owner review; publishing waits for explicit approval.
