#!/usr/bin/env python3
"""Validate the source-to-local map against Credits, the manifest and checkout.

This checks bookkeeping integrity only. It does not prove historical source
revision, code similarity, legal compatibility or that a source influenced
every function in a listed local file.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    source_map = json.loads((ROOT / "docs/UPSTREAM-SOURCE-MAP.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "third_party/UPSTREAM-MANIFEST.json").read_text(encoding="utf-8"))
    credits = (ROOT / "docs/CREDITS.md").read_text(encoding="utf-8")
    try:
        rows = credits.split("| Project | Licence | What TZ takes |", 1)[1].split("| Project | TZ relationship |", 1)[0]
    except IndexError:
        print("ERROR: expected core Credits table was not found", file=sys.stderr)
        return 2

    credit_rows = re.findall(r"^\| \[([^\]]+)\]\((https://github\.com/[^)]+)\) \|", rows, re.M)
    entries = source_map.get("entries", [])
    errors: list[str] = []
    if len(entries) != len(credit_rows):
        errors.append(f"Credits/map row count mismatch: credits={len(credit_rows)}, map={len(entries)}")

    credits_by_project = {name: url.rstrip("/") for name, url in credit_rows}
    manifest_urls = {str(e.get("upstream_url", "")).rstrip("/") for e in manifest.get("entries", []) if e.get("upstream_url")}
    seen: set[str] = set()
    paths: dict[str, list[str]] = defaultdict(list)

    for entry in entries:
        project = entry.get("project", "<unknown>")
        if project in seen:
            errors.append(f"duplicate source-map project: {project}")
        seen.add(project)

        expected_url = "https://github.com/" + project
        actual_url = str(entry.get("upstream_url", "")).rstrip("/")
        credit_url = credits_by_project.get(project)
        if credit_url is None:
            errors.append(f"{project}: source-map row is absent from Credits")
        elif credit_url != expected_url:
            errors.append(f"{project}: Credits URL is not canonical for project slug ({credit_url})")
        if actual_url != expected_url:
            errors.append(f"{project}: source-map upstream_url does not match project slug ({actual_url})")

        relationship = entry.get("relationship")
        if relationship not in {"verbatim_copy", "adapted_or_ported", "idea_or_independent_rebuild", "review_required"}:
            errors.append(f"{project}: invalid relationship classification {relationship!r}")

        if entry.get("third_party_directory_record") and actual_url not in manifest_urls:
            errors.append(f"{project}: no matching upstream URL exists in third_party manifest")

        commit = entry.get("historical_source_commit")
        if relationship == "verbatim_copy" and not commit:
            errors.append(f"{project}: verbatim copy lacks immutable historical commit")
        if commit:
            matching = [x for x in manifest.get("entries", []) if str(x.get("upstream_url", "")).rstrip("/") == actual_url]
            if not any(x.get("upstream_commit") == commit for x in matching):
                errors.append(f"{project}: source-map commit does not match a manifest historical pin")

        for local_path in entry.get("local_paths", []):
            if not (ROOT / local_path).exists():
                errors.append(f"{project}: local path does not exist: {local_path}")
            paths[local_path].append(project)

        if relationship == "idea_or_independent_rebuild" and not entry.get("source_reference_notes"):
            errors.append(f"{project}: idea/independent classification needs an explanation")

    collisions = {path: sorted(projects) for path, projects in paths.items() if len(set(projects)) > 1}
    declared = source_map.get("shared_local_path_candidates", [])
    declared_collisions = {x.get("path"): sorted(x.get("projects", [])) for x in declared}
    if collisions != declared_collisions:
        errors.append("shared local path candidate list is stale or incomplete")

    counts = source_map.get("counts", {})
    if counts.get("unique_local_paths") != len(paths):
        errors.append(f"unique local path count mismatch: declared={counts.get('unique_local_paths')}, actual={len(paths)}")
    if counts.get("shared_local_path_candidates") != len(collisions):
        errors.append(f"shared path count mismatch: declared={counts.get('shared_local_path_candidates')}, actual={len(collisions)}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {len(entries)} Credits rows, {len(paths)} path references, {len(collisions)} shared-path candidates.")
    print("NOTE: no function-level attribution or historical equivalence is implied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
