#!/usr/bin/env python3
"""Shared helpers for [EST] saving entries written by the optional tools (the bar adds est kinds into the one total).
src_chars(dir) = size of the source files under dir (skips .git, node_modules, build output, files > 1 MB). Never raises."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os

SKIP = {'.git', 'node_modules', 'dist', 'build', '__pycache__', '.venv', 'venv', 'third_party', 'bin-mac', 'bin-win'}
EXT = {'.py', '.js', '.mjs', '.ts', '.tsx', '.jsx', '.jsx', '.sh', '.md', '.json', '.html', '.css', '.jsx', '.go', '.rs', '.java', '.rb', '.c', '.h', '.cpp'}
MAP_READ_FRAC = 0.05  # [EST assumption, conservative] share of the mapped source an agent would otherwise read to find its way; change if measured


def src_chars(d, cap=20000):
    tot = n = 0
    try:
        for root, dirs, files in os.walk(d):
            dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith('.')]
            for f in files:
                if os.path.splitext(f)[1] in EXT:
                    try:
                        s = os.path.getsize(os.path.join(root, f))
                    except OSError:
                        continue
                    if s <= 1 << 20:
                        tot += s
                        n += 1
                        if n >= cap:
                            return tot
    except OSError:
        pass
    return tot


def est(kind, chars, src=''):
    try:
        if chars > 0:
            import tzopt
            tzopt.ledger(kind, int(chars), 'est', os.environ.get('CLAUDE_SESSION_ID', 'x'), src[:100])
    except Exception:
        pass
