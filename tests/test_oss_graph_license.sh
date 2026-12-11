#!/usr/bin/env bash
# Unlicensed Gortex is not exposed through the optional graph adapter.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
out=$(python3 "$ROOT/bin/tzoss_graph.py" run gortex status 2>&1 || true)
if [[ "$out" != *"unknown tool gortex"* ]]; then
  echo "FAIL: Gortex must remain unavailable until its licence and copied README rights are verified"
  echo "$out"
  exit 1
fi
echo "pass 1 fail 0"
