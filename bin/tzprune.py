#!/usr/bin/env python3
"""Prune old per-session state so the TZ state folder stops growing: files named <kind>-<session uuid>[...] older than DAYS, and stale *.tmp.
Only touches files directly inside the state folder that match that exact shape; at most once a day (prune.stamp). Never raises."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os, re, time

SESSION = re.compile(r'^[a-z][a-z0-9_]*-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')
STALE_TMP = re.compile(r'\.\d+\.tmp$|\.tmp$')


def prune(state=None, days=14, now=None, force=False):
    state = state or os.environ.get('TZ_STATE') or os.path.expanduser('~/.claude/token-zombie')
    now = now or time.time()
    stamp = os.path.join(state, 'prune.stamp')
    try:
        if not force and os.path.exists(stamp) and now - os.path.getmtime(stamp) < 86400:
            return 0
        n = 0
        for f in os.listdir(state):
            p = os.path.join(state, f)
            if os.path.islink(p) or not os.path.isfile(p):
                continue
            age = now - os.path.getmtime(p)
            if (SESSION.match(f) and age > days * 86400) or (STALE_TMP.search(f) and age > 86400):
                os.remove(p)
                n += 1
        open(stamp, 'w', encoding='utf-8').close()
        return n
    except Exception:
        return 0


if __name__ == '__main__':
    print('pruned', prune(force=True))
