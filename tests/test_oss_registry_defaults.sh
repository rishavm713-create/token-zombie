#!/usr/bin/env bash
# Safe, isolated regression for registry default states only; does not execute adapters.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export TZ_HOME="$tmp/home" TZ_STATE="$tmp/state" TZ_OSS_HOME="$tmp/oss"
mkdir -p "$TZ_HOME" "$TZ_STATE" "$TZ_OSS_HOME"
python3 - <<'PY'
import json
from pathlib import Path
registry = json.loads(Path('catalog/oss-registry.json').read_text())
tools = registry.get('tools', [])
assert registry.get('default') == 'off', 'registry global default must remain off'
assert len(tools) == 15, f'expected 15 optional tools, found {len(tools)}'
enabled = [tool['name'] for tool in tools if str(tool.get('default', 'off')).lower() in {'on', 'true', 'yes'}]
assert not enabled, f'optional OSS tools must never default on: {enabled}'
for tool in tools:
    adapter = Path(tool['adapter'])
    assert adapter.is_file(), f"missing adapter for {tool['name']}: {adapter}"
    third_party = tool.get('third_party')
    if third_party:
        directory = Path(third_party)
        assert directory.is_dir(), f"missing third-party directory for {tool['name']}: {directory}"
print(f'OK: {len(tools)} optional adapters are registered default-OFF; adapter paths exist.')
PY
echo "pass 1 fail 0"
