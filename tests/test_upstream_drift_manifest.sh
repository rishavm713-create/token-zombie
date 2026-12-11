#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
python3 - <<'PY'
import json
from pathlib import Path
m = json.loads(Path("third_party/UPSTREAM-MANIFEST.json").read_text())
entries = m["entries"]
assert len(entries) == 62
assert len({e["path"] for e in entries}) == 62
assert sum(bool(e.get("upstream_commit")) for e in entries) == 8
assert sum(bool(e.get("upstream_latest_head_sha")) for e in entries) == 62
assert sum(e.get("upstream_head_lookup_status") == "lookup_unresolved" for e in entries) == 0
assert all(e.get("upstream_head_checked_at") == "2026-12-11" for e in entries)
for e in entries:
    if e.get("upstream_latest_head_sha"):
        assert len(e["upstream_latest_head_sha"]) == 40
        assert e["upstream_head_lookup_status"] == "observed_default_branch_head"
    else:
        assert e["upstream_head_lookup_status"] == "lookup_unresolved"
print("OK: 62 manifest records, 8 historical pins, 62 observed current heads, 0 unresolved lookups.")
PY
python3 -m py_compile scripts/check_upstream_drift.py
