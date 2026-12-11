# Upstream source-level review
**Review date:** 2026-12-11  
**Scope:** Source relationships documented in `docs/CREDITS.md`, the eight local immutable upstream pins, and direct-copy claims found during this pass.

## What is now recorded separately
- `upstream_commit` is the historical upstream source revision recorded in a local provenance file. It is not overwritten.
- `upstream_latest_head_sha` is a snapshot of the upstream repository's default-branch HEAD observed on 2026-12-11. It is a drift-monitor baseline, not proof that TZ copied from that revision.
- `local_tree_sha` fingerprints TZ's own checked-in directory. It is not an upstream revision.
- `upstream_latest_head_sha` is resolved for all 63 directory records (61 unique upstream URLs; two duplicate upstream URLs share their observed head). The ccusage URL was updated to the canonical `ccusage/ccusage` repository after its transfer.
- Eight historical upstream commit pins remain recorded in local provenance. Do not replace them with current branch HEADs.

The source map contains 43 Credits rows and 43 local path references. The manifest counts 1,609 `third_party/` files in total: 1,607 files inside the 63 directories plus the two root manifest/schema files. All 43 Credits projects now have a matching `third_party/` directory record. Four of the 43 core rows inherit a historical commit from a directory-level provenance record; this does not mean all four are direct copied-source rows.

## Direct source comparison completed

### planning-with-files: exact copied helper
- TZ file: `bin/tzhandoff.py`, function `tail_lines(data, n)`.
- Upstream file: `scripts/inject-plan.py`.
- Historical source commit: `33994b7ba5cbf4cd6c8c2dd5ef8d5b6c78846793`.
- Upstream permalink: https://github.com/OthmanAdi/planning-with-files/blob/33994b7ba5cbf4cd6c8c2dd5ef8d5b6c78846793/scripts/inject-plan.py
- Result: the complete function body and docstring in TZ were compared with the function at the pinned upstream commit and matched exactly.
- Change made: added the exact commit permalink to the local attribution header; removed a malformed duplicate import line in `bin/tzhandoff.py`.

## Source relationship inventory

The 43 Credits rows in `docs/CREDITS.md` mix several different relationships:
- **Verbatim copy:** exact upstream code retained; requires an immutable source commit and licence notice.
- **Adapted/ported:** source structure or implementation adapted; requires source file path, source revision, licence, and material-change record.
- **Behaviour rebuilt / idea-only:** no source code copied; record this explicitly and do not imply code provenance.
- **Parity fixture / test case:** document the origin of test cases separately from runtime implementation.
- **Optional adapter:** code is invoked or installed only after explicit user enablement; its downloaded package/source version must be pinned at install time.

The machine-readable [source map](UPSTREAM-SOURCE-MAP.json) now captures all 43 core credits rows, 45 local path references and the relationship stated in Credits. The map is cross-checked in CI for local-path existence and manifest URL consistency. The historical commit is absent for most adapted rows. Current upstream HEADs are now recorded separately to make future drift checks possible. This does **not** reconstruct the historical source revision for those adaptations.

## Historical pin coverage

Eight directories have an immutable upstream commit recorded:
- `agent-skills` — provenance/idea-only reference; no upstream code copied.
- `claude-mem` — optional upstream material; see its adapter and local provenance.
- `ecc` — optional upstream material.
- `gortex` — optional graph CLI provenance; full source is not vendored here.
- `graphify` — optional graph CLI provenance; full source is not vendored here.
- `planning-with-files` — contains the historical source pin used to verify the copied helper above.
- `ripwire` — optional graph CLI provenance; full source is not vendored here.
- `tokensave` — optional graph CLI provenance; full source is not vendored here.

A pin in an `UPSTREAM.md` file is not by itself proof that the corresponding source is copied into the repository. The adapter's actual download/install behaviour and file list must be reviewed separately.

## Remaining source audit work (not claimed complete)

1. For every adapted row in `docs/CREDITS.md`, recover the original source commit from historical Git data, code headers, package lockfiles, or recorded download metadata.
2. Build a one-to-one map from TZ local file/function to exact upstream file/function and source commit.
3. Compare each adapted function at that exact commit, recording whether it is identical, modified, independently rebuilt, or unresolvable.
4. Enumerate exact downloaded files and hashes for the optional adapters whose `UPSTREAM.md` files currently describe the pin but do not enumerate every installed file.
5. Add tests for the local behavioural contract rather than assuming upstream tests cover TZ's port.
6. For unresolved historical source revisions, retain an explicit `unresolved` status. Never substitute today's upstream HEAD.

## Function-level spot checks from the follow-up pass

These checks narrow the six shared-path collisions. They compare the local implementation with the named upstream files or current upstream snapshots; where no historical source pin exists, they do **not** establish the exact version originally consulted.

### `bin/tzbudget.py`
- `alert_level`, `is_raised`, and `budget_of` correspond to the three small functions in Ruflo's `plugins/ruflo-mods/hooks/cost/budget.ts`. TZ ports the same threshold ladder and finite-positive budget handling into Python. This is a genuine adapted/ported relationship.
- The second Credits row currently associates `affaan-m/ECC` with this same local file for a response-depth choice table. The fetched local `bin/tzbudget.py` is instead a spend-budget monitor and contains no 25/50/75/100 response-depth table. The ECC source pin at `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` contains a standalone `token-budget-advisor` skill, but no matching local path was found in the recorded map. Treat the ECC-to-`bin/tzbudget.py` mapping as **unverified / likely incorrect** until the actual local artifact is identified. The ECC directory's `UPSTREAM.md` also does not enumerate the files it says are copied.
- Ruflo's historical source commit remains unresolved; the current upstream file was inspected only as a comparison reference.

### `bin/tzusage.py`
- The local `_parse` comment attributes duplicate-reply handling (keep the fullest streamed reply count) to ccusage.
- `blocks()` is documented as a behaviour rebuild from ccusage; it is not claimed as copied source.
- `usable()` is the ccstatusline relationship: the current ccstatusline `ContextPercentageUsable` / `model-context` implementation and usage docs describe the 80% auto-compaction estimate and configurable lower threshold. This should be attributed to ccstatusline, not duplicated across both projects.
- The current source map currently assigns both `blocks()` and `usable()` to both projects; split the function-level notes. Historical source revisions for both remain unresolved.

### `bin/tzscrub.py`
- Harbor's current `src/harbor/utils/redaction.py` and TZ's `scrub()` share the JSON-string-only replacement rule for digit-only secrets and the same JSON/JSONL validity goal. TZ changes the interface and adds environment-secret discovery, a length floor and local CLI handling. The Harbor adaptation is credible at function level, but the historical source commit is unresolved.
- `mark_untrusted()` is separately an REA-inspired wrapper convention; it is not Harbor code and is documented as an idea-only rebuild.

### `bin/tzcrush.py`
- TZ's `_outliers()` keeps dictionary entries whose numeric fields are at least three standard deviations from the mean. Headroom's current SmartCrusher describes a much broader adaptive process (Kneedle sizing, SimHash, zlib validation, multiple array strategies and a two-sigma anomaly rule). The local implementation is **not a port of SmartCrusher**; retain only a narrow idea-level attribution for anomaly retention.
- TZ's `clean()` independently implements ANSI stripping, carriage-return progress-frame cleanup and blank-line collapse. RTK documents separate ANSI and progress methods; the overlap is functional inspiration, not evidence of copied source.

### `skills/tz-craft`
- The specific Superpowers-derived text is `skills/tz-craft/references/verify.md`; the separate runtime adaptation is `bin/tzclaim.py`. Credits and the source map now name those exact scopes rather than the whole `skills/tz-craft` directory.
- The Matt Pocock-derived runtime scope is `bin/tzgitguard.py`, whose blocked-command set is based on the upstream `block-dangerous-git.sh` patterns but uses TZ's shell parser instead of the upstream jq/grep hook. The generic `skills/tz-craft/references/git-safety.md` is broader original guidance; the earlier blanket attribution of the whole skill directory to Matt was too broad; Credits and the source map now scope Matt to `bin/tzgitguard.py`.
- The local `third_party/mattpocock-skills/README.md` describes only the Grill Me concept as idea-only; it does not document the separate `tzgitguard.py` adaptation. A dedicated provenance record for that adapted script is still needed.

### `bin/tzfit.py`
- TZ's `fit()` is a simple head/tail character cap. The pinned Claude-Mem `ContextBudget.ts` is a different iterative render-and-reduce algorithm that drops content in a priority order. Record the relationship as conceptual inspiration only; do not imply a port or source equivalence.
- `plan_inject()` is a behaviour-only pointer-on-startup pattern attributed to Continuous-Claude-v3. Its exact historical source revision remains unresolved.

### Optional-adapter default-state regression

A direct read of `catalog/oss-registry.json` found seven per-tool `default: on` overrides (`ponytail`, `loopkit`, `graph`, `mem`, `ctx`, `sym`, `cachetax`) despite the registry-level default being `off`. The runtime `bin/tzoss.py` honours those per-tool overrides, so those seven adapters were not actually default-OFF. The existing `tests/test_oss_registry_defaults.sh` already detects this, but it was not included in `tests/run_all.sh`.

This follow-up removes all seven per-tool overrides and adds that regression to the full CI suite. A static check now confirms 15 tools, global default `off`, and no per-tool default-on entries. CI has not yet completed, so adapter-path and cross-platform validation remain pending.

### Licence and provenance blockers found

The manifest records 59 of 63 third-party directories with a local licence marker. The four without one are:

- `third_party/agent-skills`: its provenance record says the upstream repository has no licence grant and that no upstream text, code or assets are copied; TZ's local guidance is original.
- `third_party/anthropic-skills`: no repository-level licence. The local `tzaskills` adaptation is limited to Anthropic's `skill-creator` validator, for which a separate Apache-2.0 notice is recorded. Do not generalize that grant to other skills in the repository.
- `third_party/claude-squad`: upstream is AGPL-3.0; the local provenance record says no AGPL code, text or assets are copied and `bin/tzsquad.py` is an independent behaviour rebuild. That clean-room claim still needs source review.
- `third_party/gortex`: no root LICENSE was found at pinned commit `7fb34814f2a084799b9006c096eea77fc4b91d6d`, and the local directory has no licence marker. Its old `UPSTREAM.md` incorrectly claimed Apache-2.0 and a retained licence file. This follow-up changes that record to **UNVERIFIED**. The local `README.md` is copied upstream documentation, so its redistribution permission is unresolved; do not treat this as cleared. This follow-up also removes Gortex from `bin/tzoss_graph.py`'s allow-list and adds a regression test, so the adapter cannot invoke it while the licence is unresolved.

There are 50 directories without a per-directory provenance file; their upstream URL/relationship is currently reconstructed from NOTICE/CREDITS and the manifest. Only eight directories have immutable upstream commit pins in the manifest, while the source map has four rows carrying a historical source commit. These counts are evidence gaps, not automatic infringement findings. A licence marker's presence also does not prove that the exact copied or adapted scope is compatible.

### Verification and scope
- The checks above use the recorded ECC and Claude-Mem pins where available; the other upstream comparisons use the 2026-12-11 observed current HEADs (not historical source pins).
- No licence compatibility conclusion is made. Licence scope, complete copied-file inventories, and exact historical revisions for adapted rows remain open.
- The source-map validator checks bookkeeping and path collisions; it does not validate function-level attribution. The map, Credits and NOTICE were partially reconciled to these findings. Remaining historical pins, function comparisons, licence-scope checks and complete copied-file inventories still block completion.

## Shared local-path attribution candidates

The initial structural check found 45 project-to-path references across 39 distinct local paths. Function-level review narrowed two false collisions (the ECC-to-`bin/tzbudget.py` path and the Matt Pocock-to-`skills/tz-craft` directory path). The reconciled map now contains **43 project-to-path references across 39 distinct local paths**. Four local paths remain referenced by more than one Credits row:

| Local path | Credited project rows |
|---|---|
| `bin/tzusage.py` | `ccusage/ccusage`, `sirmalloc/ccstatusline` |
| `bin/tzscrub.py` | `harbor-framework/harbor`, `morluto/rea` |
| `bin/tzcrush.py` | `headroomlabs-ai/headroom`, `rtk-ai/rtk` |
| `bin/tzfit.py` | `parcadei/Continuous-Claude-v3`, `thedotmack/claude-mem` |

These may be valid multi-source relationships: one project may inform one function or behaviour while another informs a different function in the same file. They are **not** proof that both upstream projects contributed copied source to the entire local file. The remaining four collisions are now scoped to the exact functions or behaviours in the preceding review notes; historical source revisions are still unresolved.

The source-map validator now checks that the four remaining shared-path candidates are declared and stay synchronized with the path references. It still cannot establish which functions came from which upstream project. The remaining source audit must split these rows at function level or explicitly mark a project as behaviour-only / idea-only where no implementation source was adapted.

The count convention is:
- 43 Credits rows;
- 43 project-to-path references;
- 39 distinct local path strings;
- 4 remaining shared-path candidates;
- 1 exact source comparison currently verified.

## Conclusion
The repository now has a useful and honest upstream-head baseline and one verified exact source comparison. The source map and CI consistency check are now in place. One copied helper has been compared exactly against its pinned upstream source and has regression coverage. The full historical source-to-source audit is still open for the remaining adapted code. No legal-compliance or full source-equivalence claim is made.
