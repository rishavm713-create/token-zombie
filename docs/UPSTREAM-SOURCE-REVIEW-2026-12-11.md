# Upstream source-level review
**Review date:** 2026-12-11  
**Scope:** Source relationships documented in `docs/CREDITS.md`, the eight local immutable upstream pins, and direct-copy claims found during this pass.

## What is now recorded separately
- `upstream_commit` is the historical upstream source revision recorded in a local provenance file. It is not overwritten.
- `upstream_latest_head_sha` is a snapshot of the upstream repository's default-branch HEAD observed on 2026-12-11. It is a drift-monitor baseline, not proof that TZ copied from that revision.
- `local_tree_sha` fingerprints TZ's own checked-in directory. It is not an upstream revision.
- `upstream_latest_head_sha` is resolved for all 63 directory records (61 unique upstream URLs; two duplicate upstream URLs share their observed head). The ccusage URL was updated to the canonical `ccusage/ccusage` repository after its transfer.
- Eight historical upstream commit pins remain recorded in local provenance. Do not replace them with current branch HEADs.

The source map contains 43 core project records and 45 local path references. The manifest counts 1,609 `third_party/` files in total: 1,607 files inside the 63 directories plus the two root manifest/schema files. All 43 core Credits projects now have a matching `third_party/` directory record. Four of the 43 core rows inherit a historical commit from a directory-level provenance record; this does not mean all four are direct copied-source rows.

## Direct source comparison completed

### planning-with-files: exact copied helper
- TZ file: `bin/tzhandoff.py`, function `tail_lines(data, n)`.
- Upstream file: `scripts/inject-plan.py`.
- Historical source commit: `33994b7ba5cbf4cd6c8c2dd5ef8d5b6c78846793`.
- Upstream permalink: https://github.com/OthmanAdi/planning-with-files/blob/33994b7ba5cbf4cd6c8c2dd5ef8d5b6c78846793/scripts/inject-plan.py
- Result: the complete function body and docstring in TZ were compared with the function at the pinned upstream commit and matched exactly.
- Change made: added the exact commit permalink to the local attribution header; removed a malformed duplicate import line in `bin/tzhandoff.py`.

## Source relationship inventory

The 43 core rows in `docs/CREDITS.md` mix several different relationships:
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

## Shared local-path attribution candidates

A follow-up structural check found **45 project-to-path references across 39 distinct local paths**. Six local paths are referenced by more than one Credits row:

| Local path | Credited project rows |
|---|---|
| `bin/tzbudget.py` | `affaan-m/ECC`, `ruvnet/ruflo` |
| `bin/tzusage.py` | `ccusage/ccusage`, `sirmalloc/ccstatusline` |
| `bin/tzscrub.py` | `harbor-framework/harbor`, `morluto/rea` |
| `bin/tzcrush.py` | `headroomlabs-ai/headroom`, `rtk-ai/rtk` |
| `skills/tz-craft` | `mattpocock/skills`, `obra/superpowers` |
| `bin/tzfit.py` | `parcadei/Continuous-Claude-v3`, `thedotmack/claude-mem` |

These may be valid multi-source relationships: one project may inform one function or behaviour while another informs a different function in the same file. They are **not** proof that both upstream projects contributed copied source to the entire local file. The current Credits wording and map do not consistently identify the exact function boundary for all six cases.

The source-map validator now checks that the six shared-path candidates are declared and stay synchronized with the path references. It still cannot establish which functions came from which upstream project. The remaining source audit must split these rows at function level or explicitly mark a project as behaviour-only / idea-only where no implementation source was adapted.

The count convention is:
- 43 core project rows;
- 45 project-to-path references;
- 39 distinct local path strings;
- 6 shared-path candidates requiring function-level attribution;
- 1 exact source comparison currently verified.

## Conclusion
The repository now has a useful and honest upstream-head baseline and one verified exact source comparison. The source map and CI consistency check are now in place. One copied helper has been compared exactly against its pinned upstream source and has regression coverage. The full historical source-to-source audit is still open for the remaining adapted code. No legal-compliance or full source-equivalence claim is made.
