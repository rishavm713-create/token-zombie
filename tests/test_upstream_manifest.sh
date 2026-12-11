#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
python3 scripts/check_upstream_manifest.py --ref HEAD
python3 - <<'PY'
import json
from pathlib import Path
manifest = json.loads(Path('third_party/UPSTREAM-MANIFEST.json').read_text())
schema = json.loads(Path('third_party/UPSTREAM-MANIFEST.schema.json').read_text())
assert schema['properties']['schema_version']['const'] == 1
assert len(manifest['entries']) == manifest['counts']['third_party_directories'] == 63
assert manifest['counts']['third_party_files'] == 1609
assert len({entry['path'] for entry in manifest['entries']}) == 63
assert manifest['counts']['with_upstream_commit_pin'] == sum(entry['upstream_commit'] is not None for entry in manifest['entries'])
assert manifest['counts']['with_upstream_url'] == sum(entry['upstream_url'] is not None for entry in manifest['entries'])
assert all(entry['local_tree_sha'] and entry['path'].startswith('third_party/') for entry in manifest['entries'])
print('OK: manifest structure and summary counts')
PY
echo "pass 1 fail 0"
