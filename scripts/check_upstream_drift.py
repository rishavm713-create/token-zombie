#!/usr/bin/env python3
"""Report-only upstream HEAD drift checker. Never imports or updates upstream code."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "third_party" / "UPSTREAM-MANIFEST.json"


def fetch_head(repo_url: str) -> tuple[str | None, str | None]:
    slug = repo_url.removeprefix("https://github.com/").strip("/")
    url = f"https://api.github.com/repos/{slug}/commits?per_page=1"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "token-zombie-upstream-drift-check",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if not isinstance(payload, list) or not payload or not payload[0].get("sha"):
            return None, "GitHub returned no commit record"
        return payload[0]["sha"], None
    except urllib.error.HTTPError as exc:
        return None, f"HTTP {exc.code}"
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return None, str(exc)[:160]


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    unique: dict[str, dict] = {}
    for entry in manifest["entries"]:
        if entry.get("upstream_url"):
            unique.setdefault(entry["upstream_url"], entry)

    observed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = []
    for index, (url, entry) in enumerate(unique.items(), start=1):
        expected = entry.get("upstream_latest_head_sha")
        actual, error = fetch_head(url)
        if error:
            status = "UNRESOLVED"
        elif expected is None:
            status = "BASELINE_MISSING"
        elif actual == expected:
            status = "UNCHANGED"
        else:
            status = "CHANGED"
        rows.append({
            "path": entry["path"],
            "url": url,
            "expected_head": expected,
            "current_head": actual,
            "status": status,
            "error": error,
        })
        # Stay well below secondary rate limits on unauthenticated runs.
        if index % 10 == 0:
            time.sleep(1)

    counts = {key: sum(row["status"] == key for row in rows)
              for key in ("UNCHANGED", "CHANGED", "BASELINE_MISSING", "UNRESOLVED")}
    lines = [
        "# Token Zombie upstream drift report",
        "",
        f"- Checked: {observed_at}",
        f"- Unique upstream repositories: {len(rows)}",
        f"- Unchanged: {counts['UNCHANGED']}",
        f"- Changed since recorded observation: {counts['CHANGED']}",
        f"- Missing baseline: {counts['BASELINE_MISSING']}",
        f"- Lookup errors: {counts['UNRESOLVED']}",
        "",
        "> Report only. A changed upstream HEAD is a review signal, not proof that vendored code is stale.",
        "> This job never downloads, imports, merges, or executes upstream code.",
        "",
        "| Local directory | Upstream | Status | Recorded head | Current head | Note |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        note = row["error"] or ""
        lines.append(
            f"| `{row['path']}` | [{row['url'].split('github.com/',1)[-1]}]({row['url']}) "
            f"| **{row['status']}** | `{row['expected_head'] or 'not recorded'}` "
            f"| `{row['current_head'] or 'unavailable'}` | {note} |"
        )
    out = ROOT / "upstream-drift-report.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:12]))
    print(f"Full report written to {out}")
    # Drift is informational. Network/API failures are reported, not hidden.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
