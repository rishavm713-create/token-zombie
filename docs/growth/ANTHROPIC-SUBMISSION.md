# Anthropic plugin directory: submission package

Source: https://claude.com/docs/plugins/submit and https://claude.com/docs/plugins/pre-submission-checklist (read 2026-12-21). Third-party plugins go through the portal at https://claude.ai/directory/manage, not through a PR.

## Done in the repo
- `claude plugin validate .` passes ("Validation passed with warnings"; warnings are the notes about marketplace and hooks-module scope, not findings).
- `.claude-plugin/plugin.json` now carries the listing fields the directory reads: `icon`, `documentationUrl`, `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl`, plus `homepage`, `repository`, `keywords`.
- README, LICENSE (Apache-2.0), privacy page (`docs/legal/PRIVACY.md`) and terms (`docs/legal/TERMS.md`) exist. HOL scanner: 91/A with 0 high findings (see `docs/HOL-SECURITY-REMEDIATION.md`).

## Needs the maker (sign-in and account connection)
1. Open https://claude.ai/directory/manage on a paid Claude plan with submit permission; connect GitHub.
2. Submit new > Plugin bundle > Repository `rishavm713-create/token-zombie`, folder: repository root (contains `.claude-plugin/plugin.json`).
3. Click Validate. Fix any "Blocks" findings. Note the portal applies extra rules to hooks-module code that `claude plugin validate` does not.
4. Submit for review. Expect a security scan and possibly a policy hold.

Listing text: reuse the short and long descriptions in `docs/HOL-LISTING.md`.
