# Token Zombie competitive review
**Review date:** 2026-12-11  
**Product reviewed:** [Token Zombie](https://github.com/rishavm713-create/token-zombie)  
**Purpose:** Improve product positioning and documentation using public competitor README structures and feature descriptions. This is not a benchmark ranking.

## Executive positioning
Token Zombie should be positioned as a **local-first Claude Code workflow and context-control plugin**. Its value proposition is the combination of:
- automatic trimming of selected oversized tool output;
- local preservation and recall of original output;
- context/usage visibility and warning surfaces;
- session handoff and project continuity;
- selected pre-tool destructive-command and secret-file guardrails.

Do not market it as a universal token optimizer, a secure sandbox, a semantic memory database, or a proven percentage reduction in provider billing. Current benchmark evidence is character-level/offline; controlled end-to-end model-token A/B trials remain outstanding.

## Competitor scope review

| Project | Publicly described core capability | Documentation pattern worth learning | Token Zombie response |
|---|---|---|---|
| [RTK](https://github.com/rtk-ai/rtk) | Command-output filtering, 100+ command families, install-and-forget hooks, pipelines, agent support and optional proxy. | Lead with one command to install, concrete examples, explicit fallback/bypass behaviour, supported-agent matrix and separate editions/licensing. | Explain exactly what runs automatically, what is optional, how to recover original output, and the tested host boundary. Do not claim equivalent command coverage or cross-agent support. |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Context compression across tool outputs, logs, files, RAG and history; library/proxy/MCP deployment; reversible retrieval and local processing. | State deployment models, local/privacy behaviour, reversibility and limitations close to the headline. | Make local retention and recall explicit, but disclose the CR newline issue and distinguish stored-byte integrity from CLI recall fidelity. |
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | Cross-session memory, observation capture, compact search indexes and selective retrieval across coding agents. | Show architecture as a short sequence, clarify install paths and supported agents, explain data location and opt-in/cloud behaviour. | Describe handoff notes as continuity aids, not semantic long-term memory. State exactly what data stays local and which optional adapters can access external tools. |
| [Repomix](https://github.com/yamadashy/repomix) | Repository-to-context packing with controls for output format and inclusion/exclusion. | Give copy-paste quick starts, clear CLI examples and configuration reference. | Keep it as a complementary optional adapter, not a direct like-for-like competitor. |

## Product comparison: avoid false equivalence

- **RTK vs TZ:** both can reduce noisy command output. RTK's public positioning is broader across agents and command families, with a pipeline/proxy layer. TZ's distinct story is a Claude Code workflow plugin that also preserves local originals and supports handoff, usage visibility and selected guardrails.
- **Headroom vs TZ:** both care about context reduction and retrieval. Headroom presents itself as a general library/proxy/MCP layer; TZ is integrated with Claude Code lifecycle hooks and project continuity.
- **Claude-Mem vs TZ:** memory and handoff are related but not interchangeable. Claude-Mem captures searchable observations across sessions; TZ's handoff and note functions should be described narrowly.
- **Repomix vs TZ:** repository packing is a point-in-time context preparation workflow; TZ is a live-session workflow tool.

## README improvements applied in this branch

1. Replaced the imprecise claim that every message simply incurs a full resend cost with a prompt-cache-aware explanation.
2. Repositioned the product around context control and workflow continuity, not a generic savings promise.
3. Added a fair competitor comparison with explicit use cases and non-equivalence caveats.
4. Promoted reproducible measured character reduction while clearly disclosing error-line loss and recall line-ending limitations.
5. Clarified that selected safety hooks are best-effort guardrails, not a sandbox.
6. Linked the credits, provenance audit and machine-readable upstream inventory.

## Engineering priorities informed by the comparison

1. Fix byte-exact recall for CR/CRLF inputs and add regression coverage.
2. Improve automatic Bash trimming so error retention is measured and safe; never hide failures merely to improve a compression ratio.
3. Run matched real-agent A/B trials with acceptance tests and report median, spread, pass rate and quality-adjusted tokens per passed task.
4. Expand agent compatibility only when lifecycle hooks, status surfaces and safety semantics are actually tested.
5. Keep local privacy and optional adapter boundaries explicit; no silent model downloads, proxy startup, telemetry enablement or tool execution.
6. Keep upstream source commits, current upstream HEADs and TZ-local snapshot hashes as separate fields.

## Public sources checked

- RTK README: https://github.com/rtk-ai/rtk
- Headroom README: https://github.com/headroomlabs-ai/headroom
- Claude-Mem README: https://github.com/thedotmack/claude-mem
- Context Mode README: https://github.com/mksglu/context-mode
- LeanCTX README: https://github.com/yvgude/lean-ctx
- ccusage README: https://github.com/ccusage/ccusage
- Repomix README: https://github.com/yamadashy/repomix

Competitor feature descriptions above summarize their public project documentation checked on 2026-12-11. Star counts and claimed savings are intentionally excluded from this review; they are not directly comparable evidence.
