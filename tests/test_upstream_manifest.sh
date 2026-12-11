#!/bin/bash
# Manifest must match the real third_party tree.
cd "$(dirname "$0")/.." && python3 tools/upstream_manifest.py --check
