#!/usr/bin/env python3
"""tz ctxmap [--transcript F]: where the context of THIS chat is spent, by kind, plus old heavy tool results still being re-sent.
Clean-room (own design, no code from other projects). Tokens are an EST (chars / 4) from the chat log; nothing is changed or sent anywhere.
Why: command-output trimmers only touch part of the context. This shows the rest (reads, greps, thinking, replies, old results)."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import json, os, sys

STALE_AGE = 20      # messages: a result older than this is "old"
HEAVY = 2000        # est tokens: a single result this big is "heavy"


def _chars(x):
    if isinstance(x, str):
        return len(x)
    if isinstance(x, list):
        return sum(_chars(i) for i in x)
    if isinstance(x, dict):
        return _chars(x.get('text')) + _chars(x.get('thinking')) + _chars(x.get('content')) + _chars(x.get('input'))
    return 0


def scan(path):
    """-> (kinds {name: est tokens}, tools {tool: est tokens of results}, heavy [(age, tool, tokens)], n messages)."""
    kinds, tools, names, rows = {}, {}, {}, []
    n = 0
    for raw in open(path, encoding='utf-8', errors='ignore'):
        try:
            d = json.loads(raw)
        except (ValueError, RecursionError):
            continue
        if not isinstance(d, dict):
            continue
        m = d.get('message')
        if not isinstance(m, dict) or d.get('type') not in ('user', 'assistant'):
            continue
        n += 1
        c = m.get('content')
        if isinstance(c, str):
            c = [{'type': 'text', 'text': c}]
        for b in c if isinstance(c, list) else []:
            if not isinstance(b, dict):
                continue
            t, k = b.get('type'), None
            sz = _chars(b) // 4
            if t == 'text':
                k = 'your messages' if d['type'] == 'user' else 'assistant replies'
            elif t == 'thinking':
                k = 'thinking'
            elif t == 'tool_use':
                names[b.get('id')] = b.get('name') or '?'
                k = 'tool calls'
            elif t == 'tool_result':
                tool = names.get(b.get('tool_use_id'), '?')
                tools[tool] = tools.get(tool, 0) + sz
                rows.append((n, tool, sz))
                k = 'tool results'
            if k:
                kinds[k] = kinds.get(k, 0) + sz
    heavy = [(n - i, tool, sz) for i, tool, sz in rows if sz >= HEAVY]
    return kinds, tools, heavy, n


def report(path):
    kinds, tools, heavy, n = scan(path)
    tot = sum(kinds.values()) or 1
    out = [f'context map [EST chars/4], {n} messages, ~{tot:,} tokens in the log (the live chat may be smaller after compaction)']
    for k, v in sorted(kinds.items(), key=lambda x: -x[1]):
        out.append(f'  {k:18} {v:>9,}  {v * 100 // tot:>3}%')
    if tools:
        out.append('biggest tool results: ' + ', '.join(f'{t} {v:,}' for t, v in sorted(tools.items(), key=lambda x: -x[1])[:5]))
    old = [h for h in heavy if h[0] > STALE_AGE]
    if old:
        s = sum(h[2] for h in old)
        out.append(f'old heavy results (>{STALE_AGE} msgs back, >{HEAVY:,} tok each): {len(old)}, ~{s:,} tokens re-sent on every message')
        out.append('  advice: /compact or a fresh chat after a handoff drops them; or recall big outputs via tz recall instead of keeping them')
    else:
        out.append('old heavy results: none')
    return '\n'.join(out)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    path = a[a.index('--transcript') + 1] if '--transcript' in a and a.index('--transcript') + 1 < len(a) else None
    if not path:
        import tzusage
        path = tzusage.find_transcript(os.getcwd())
    if not path or not os.path.isfile(path):
        print('tz ctxmap: no chat log found (pass --transcript FILE)', file=sys.stderr)
        return 2
    print(report(path))
    return 0


if __name__ == '__main__':
    sys.exit(main())
