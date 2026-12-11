#!/usr/bin/env python3
"""Check the upstream manifest against the checked-out Git tree.

Inventory consistency only; this is not a licence or source audit.
Run: python3 scripts/check_upstream_manifest.py [--ref REF]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath

MARKERS = {
    "LICENSE", "LICENCE", "COPYING", "NOTICE",
    "UPSTREAM.md", "PROVENANCE.txt", "PROVENANCE.md", "README.md",
}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


class ValidationError(Exception):
    pass


def git_text(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", default="HEAD", help="Git ref to validate (default: HEAD)")
    args = parser.parse_args()

    try:
        manifest = json.loads(git_text(
            "show", f"{args.ref}:third_party/UPSTREAM-MANIFEST.json"
        ))
        schema = json.loads(git_text(
            "show", f"{args.ref}:third_party/UPSTREAM-MANIFEST.schema.json"
        ))
        listing = git_text("ls-tree", "-r", "-t", args.ref)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read manifest/schema/tree at {args.ref}: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    if schema.get("properties", {}).get("schema_version", {}).get("const") != manifest.get("schema_version"):
        errors.append("manifest schema version does not match schema")

    objects: dict[str, tuple[str, str]] = {}
    for line in listing.splitlines():
        try:
            metadata, path = line.split("\t", 1)
            _mode, kind, sha = metadata.split()
            objects[path] = (kind, sha)
        except ValueError:
            errors.append(f"malformed git ls-tree line: {line!r}")
            continue

    entries = manifest.get("entries")
    if not isinstance(entries, list):
        print("ERROR: manifest entries must be an array", file=sys.stderr)
        return 2

    required_fields = {
        "path", "local_tree_sha", "file_count", "marker_files",
        "licence_marker_present", "provenance_record_present",
        "provenance_record_files", "upstream_url", "upstream_commit",
        "upstream_commit_status", "relationship", "source_mapping_status",
        "upstream_latest_head_sha", "upstream_head_checked_at", "upstream_head_lookup_status",
    }
    seen: set[str] = set()
    dir_count = file_count = licence_count = provenance_count = pin_count = url_count = latest_head_count = unresolved_head_count = 0

    for entry in entries:
        if not isinstance(entry, dict) or required_fields - set(entry):
            errors.append("manifest entry is missing required fields")
            continue

        path = entry["path"]
        if path in seen:
            errors.append(f"duplicate entry: {path}")
        seen.add(path)

        if not path.startswith("third_party/") or path.count("/") != 1:
            errors.append(f"invalid top-level third_party path: {path}")
            continue

        node = objects.get(path)
        if node is None or node[0] != "tree":
            errors.append(f"directory missing from Git tree: {path}")
            continue

        dir_count += 1
        if node[1] != entry["local_tree_sha"]:
            errors.append(f"local tree SHA drift for {path}")

        prefix = path + "/"
        children = [
            (child_path, obj)
            for child_path, obj in objects.items()
            if child_path.startswith(prefix) and obj[0] == "blob"
        ]
        file_count += len(children)
        if entry["file_count"] != len(children):
            errors.append(f"file count drift for {path}")

        actual_markers = sorted(
            child_path for child_path, _ in children
            if PurePosixPath(child_path).name.upper() in MARKERS
        )
        if sorted(entry["marker_files"]) != actual_markers:
            errors.append(f"marker file list drift for {path}")

        has_license = any(
            PurePosixPath(child_path).name.upper() in {"LICENSE", "LICENCE", "COPYING"}
            for child_path, _ in children
        )
        has_provenance = any(
            PurePosixPath(child_path).name.upper()
            in {"UPSTREAM.MD", "PROVENANCE.TXT", "PROVENANCE.MD"}
            for child_path, _ in children
        )
        if has_license != entry["licence_marker_present"]:
            errors.append(f"licence marker status drift for {path}")
        if has_provenance != entry["provenance_record_present"]:
            errors.append(f"provenance marker status drift for {path}")

        actual_provenance = sorted(
            child_path for child_path, _ in children
            if PurePosixPath(child_path).name.upper()
            in {"UPSTREAM.MD", "PROVENANCE.TXT", "PROVENANCE.MD"}
        )
        if sorted(entry["provenance_record_files"]) != actual_provenance:
            errors.append(f"provenance record list drift for {path}")

        upstream_commit = entry["upstream_commit"]
        if upstream_commit is not None:
            if not isinstance(upstream_commit, str) or not SHA_RE.fullmatch(upstream_commit):
                errors.append(f"invalid upstream commit SHA for {path}")
            pin_count += 1

        upstream_url = entry["upstream_url"]
        if upstream_url is not None:
            if not isinstance(upstream_url, str) or not upstream_url.startswith("https://github.com/"):
                errors.append(f"non-canonical GitHub upstream URL for {path}")
            url_count += 1

        expected_status = "pinned_in_local_provenance" if upstream_commit else "not_recorded"
        if entry["upstream_commit_status"] != expected_status:
            errors.append(f"upstream commit status mismatch for {path}")
        if entry["relationship"] == "explicitly_pinned_upstream" and not upstream_commit:
            errors.append(f"pinned relationship without commit for {path}")

        latest_head = entry["upstream_latest_head_sha"]
        if latest_head is not None:
            if not isinstance(latest_head, str) or not SHA_RE.fullmatch(latest_head):
                errors.append(f"invalid observed upstream head SHA for {path}")
            latest_head_count += 1
        else:
            unresolved_head_count += 1
        expected_lookup = "observed_default_branch_head" if latest_head else "lookup_unresolved"
        if entry["upstream_head_lookup_status"] != expected_lookup:
            errors.append(f"upstream head lookup status mismatch for {path}")

        if upstream_url is None and entry["source_mapping_status"] != "review_required":
            errors.append(f"missing upstream URL must be marked review_required: {path}")
        if upstream_url is not None and entry["source_mapping_status"] == "review_required":
            errors.append(f"mapped upstream URL still marked review_required: {path}")

    actual_dirs = {
        path for path, (kind, _) in objects.items()
        if path.startswith("third_party/") and path.count("/") == 1 and kind == "tree"
    }
    if seen != actual_dirs:
        errors.append("manifest entries do not exactly match top-level third_party directories")

    third_party_blob_count = sum(1 for path, (kind, _) in objects.items() if path.startswith("third_party/") and kind == "blob")
    actual_counts = {
        "third_party_directories": dir_count,
        "third_party_files": third_party_blob_count,
        "with_local_license_marker": licence_count,
        "with_explicit_provenance_record": provenance_count,
        "with_upstream_commit_pin": pin_count,
        "with_upstream_url": url_count,
        "with_upstream_latest_head": latest_head_count,
        "with_upstream_head_lookup_unresolved": unresolved_head_count,
    }
    # Count evidence directly from validated entries so counts cannot drift silently.
    licence_count = sum(bool(entry.get("licence_marker_present")) for entry in entries if isinstance(entry, dict))
    provenance_count = sum(bool(entry.get("provenance_record_present")) for entry in entries if isinstance(entry, dict))
    actual_counts["with_local_license_marker"] = licence_count
    actual_counts["with_explicit_provenance_record"] = provenance_count
    if manifest.get("counts") != actual_counts:
        errors.append(f"count mismatch: manifest={manifest.get('counts')} actual={actual_counts}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(
        f"OK: {dir_count} directories, {third_party_blob_count} third_party files, {licence_count} licence markers, "
        f"{provenance_count} provenance records, {pin_count} immutable upstream pins, "
        f"{url_count} upstream URLs, {latest_head_count} observed current heads, "
        f"{unresolved_head_count} unresolved lookups."
    )
    print("NOTE: this consistency check does not prove licence compatibility, attribution completeness, or source equivalence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
