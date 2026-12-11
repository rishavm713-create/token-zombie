#!/usr/bin/env python3
"""Validate the source-to-local map against Credits, the manifest and the checkout."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    source_map = json.loads((ROOT / "docs/UPSTREAM-SOURCE-MAP.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "third_party/UPSTREAM-MANIFEST.json").read_text(encoding="utf-8"))
    credits = (ROOT / "docs/CREDITS.md").read_text(encoding="utf-8")
    rows = credits.split("| Project | Licence | What TZ takes |", 1)[1].split("| Project | TZ relationship |", 1)[0]
    credit_count = len(re.findall(r"^\| \[", rows, re.M))
    errors = []
    entries = source_map.get("entries", [])
    if credit_count != 43 or len(entries) != credit_count:
        errors.append(f"expected 43 core credits rows and source-map records; credits={credit_count}, map={len(entries)}")
    urls = {entry.get("upstream_url") for entry in manifest.get("entries", [])}
    seen = set()
    for entry in entries:
        project = entry.get("project", "<unknown>")
        if project in seen:
            errors.append(f"duplicate project record: {project}")
        seen.add(project)
        if entry.get("third_party_directory_record") and entry.get("upstream_url") not in urls:
            errors.append(f"{project}: directory-backed upstream URL absent from third_party manifest")
        if not entry.get("third_party_directory_record") and entry.get("historical_source_commit"):
            errors.append(f"{project}: historical source pin requires a directory-backed manifest record")
        if entry.get("relationship") not in {
            "verbatim_copy", "adapted_or_ported", "idea_or_independent_rebuild", "review_required"
        }:
            errors.append(f"{project}: invalid relationship classification")
        for local_path in entry.get("local_paths", []):
            if not (ROOT / local_path).exists():
                errors.append(f"{project}: local path does not exist: {local_path}")
        if entry.get("relationship") == "verbatim_copy" and not entry.get("historical_source_commit"):
            errors.append(f"{project}: verbatim copy has no immutable historical source commit")
        if entry.get("historical_source_commit"):
            matching = [x for x in manifest["entries"] if x.get("upstream_url") == entry.get("upstream_url")]
            if not any(x.get("upstream_commit") == entry["historical_source_commit"] for x in matching):
                errors.append(f"{project}: source-map commit disagrees with upstream manifest")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"OK: {len(entries)} core upstream mappings; {sum(len(e.get('local_paths', [])) for e in entries)} local paths verified.")
    print("NOTE: this checks mapping integrity, not source-code equivalence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
