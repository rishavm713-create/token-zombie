#!/usr/bin/env python3
"""Validate the checked-in Token Zombie upstream manifest against the Git tree.

This is a consistency checker, not a licence compatibility or source similarity scan.
Run: python3 scripts/check_upstream_manifest.py [--ref REF]
"""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath

MARKERS = {"LICENSE", "LICENCE", "COPYING", "NOTICE", "UPSTREAM.md", "PROVENANCE.txt", "PROVENANCE.md", "README.md"}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", default="HEAD", help="Git ref to validate (default: HEAD)")
    args = parser.parse_args()
    try:
        manifest = json.loads(subprocess.check_output(["git", "show", f"{args.ref}:third_party/UPSTREAM-MANIFEST.json"], text=True))
        json.loads(subprocess.check_output(["git", "show", f"{args.ref}:third_party/UPSTREAM-MANIFEST.schema.json"], text=True))
        listing = subprocess.check_output(["git", "ls-tree", "-r", "-t", args.ref], text=True)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read manifest/schema/tree at {args.ref}: {exc}", file=sys.stderr)
        return 2
    objects = {}
    for line in listing.splitlines():
        try:
            meta, path = line.split("\t", 1)
            mode, kind, sha = meta.split()
            objects[path] = (kind, sha)
        except ValueError:
            print(f"ERROR: malformed git ls-tree line: {line!r}", file=sys.stderr)
            return 2
    errors = []
    entries = manifest.get("entries")
    if not isinstance(entries, list):
        print("ERROR: manifest entries must be an array", file=sys.stderr)
        return 2
    seen = set()
    dir_count = file_count = licence_count = provenance_count = pin_count = 0
    for entry in entries:
        path = entry.get("path", "")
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
        if node[1] != entry.get("local_tree_sha"):
            errors.append(f"local tree SHA drift for {path}")
        prefix = path + "/"
        children = [(p, obj) for p, obj in objects.items() if p.startswith(prefix) and obj[0] == "blob"]
        file_count += len(children)
        actual_markers = sorted(p for p, _ in children if PurePosixPath(p).name.upper() in MARKERS)
        if sorted(entry.get("marker_files", [])) != actual_markers:
            errors.append(f"marker file list drift for {path}")
        has_license = any(PurePosixPath(p).name.upper() in {"LICENSE", "LICENCE", "COPYING"} for p, _ in children)
        has_provenance = any(PurePosixPath(p).name.upper() in {"UPSTREAM.MD", "PROVENANCE.TXT", "PROVENANCE.MD"} for p, _ in children)
        if has_license != bool(entry.get("licence_marker_present")):
            errors.append(f"licence marker status drift for {path}")
        if has_provenance != bool(entry.get("provenance_record_present")):
            errors.append(f"provenance marker status drift for {path}")
        if entry.get("upstream_commit") is not None:
            if not SHA_RE.fullmatch(entry["upstream_commit"]):
                errors.append(f"invalid upstream commit SHA for {path}")
            pin_count += 1
        licence_count += int(has_license)
        provenance_count += int(has_provenance)
    actual_dirs = {p for p, (kind, _) in objects.items() if p.startswith("third_party/") and p.count("/") == 1 and kind == "tree"}
    if seen != actual_dirs:
        errors.append("manifest entries do not exactly match top-level third_party directories")
    actual_counts = {"third_party_directories": dir_count, "third_party_files": file_count, "with_local_license_marker": licence_count, "with_explicit_provenance_record": provenance_count, "with_upstream_commit_pin": pin_count}
    if manifest.get("counts") != actual_counts:
        errors.append(f"count mismatch: manifest={manifest.get('counts')} actual={actual_counts}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: manifest matches Git tree ({dir_count} directories, {file_count} files, {licence_count} licence markers, {provenance_count} provenance records, {pin_count} upstream commit pins).")
    print("NOTE: this check does not prove licence compatibility, correct attribution, or source equivalence.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
