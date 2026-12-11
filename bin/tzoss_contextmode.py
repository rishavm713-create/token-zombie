#!/usr/bin/env python3
"""tzoss_contextmode: clean-room module that keeps large command/tool output OUT of the chat. Written from the public
idea only ("sandbox big output, return a small summary, search it later"); no code from context-mode (no licence).
Stdlib only, no network, no model call, no hook, no daemon; runs only when called.
  tzoss_contextmode.py run [--max N] -- CMD ARGS...   run CMD (no shell); output <= N chars (default 2000) is printed
                                                      as is, bigger output is stored and only a digest is printed
  tzoss_contextmode.py put [--max N]                  same for text on stdin
  tzoss_contextmode.py search ID WORDS...             best-matching chunks of a stored output (BM25-lite, <= 3 chunks)
  tzoss_contextmode.py show ID START END              stored lines START..END (1-based, <= 200 lines)
  tzoss_contextmode.py list | purge [DAYS]            stored outputs / delete older than DAYS (default 7)
Digest = size, line count, first 8 + last 8 lines, repeated-line collapse, error-looking lines (<= 10), and the id.
Store: $TZ_HOME/ctx (default ~/.claude/token-zombie/ctx), files <id>.txt, id = sha1(text)[:10]. Outputs older than 7 days
are pruned on every put. shortcut: chunks are fixed 30-line windows; upgrade to symbol/paragraph chunks if recall is poor."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import hashlib, math, os, re, subprocess, sys, time

CHUNK, KEEP_DAYS, DEFAULT_MAX = 30, 7, 2000
ERR = re.compile(r'\b(error|fail(ed|ure)?|exception|traceback|fatal|panic|denied|not found|assert)\b', re.I)
WORD = re.compile(r'[A-Za-z0-9_]{2,}')


def store_dir():
    base = os.environ.get('TZ_HOME') or os.path.join(os.path.expanduser('~'), '.claude', 'token-zombie')
    return os.path.join(base, 'ctx')


def path(i):
    return os.path.join(store_dir(), i + '.txt')


def valid_id(i):
    return bool(re.fullmatch(r'[0-9a-f]{10}', i or ''))


def purge(days=KEEP_DAYS):
    d, n, cut = store_dir(), 0, time.time() - days * 86400
    for f in (os.listdir(d) if os.path.isdir(d) else []):
        p = os.path.join(d, f)
        if f.endswith('.txt') and os.path.getmtime(p) < cut:
            os.remove(p)
            n += 1
    return n


def save(text):
    i = hashlib.sha1(text.encode('utf-8', 'replace')).hexdigest()[:10]
    os.makedirs(store_dir(), exist_ok=True)
    purge()
    with open(path(i), 'w', encoding='utf-8') as f:
        f.write(text)
    return i


def collapse(lines):
    out, prev, n = [], None, 0
    for ln in lines + [None]:
        if ln == prev:
            n += 1
            continue
        if prev is not None:
            out.append(prev if n == 1 else '%s  [x%d]' % (prev, n))
        prev, n = ln, 1
    return out


def digest(text, i):
    lines = text.splitlines()
    c = collapse(lines)
    errs = [l.strip()[:160] for l in lines if ERR.search(l)][:10]
    head, tail = c[:8], c[-8:] if len(c) > 16 else []
    out = ['[stored %s: %d chars, %d lines (%d after collapsing repeats)]' % (i, len(text), len(lines), len(c))]
    out += [l[:200] for l in head]
    if tail:
        out.append('... %d lines omitted ...' % (len(c) - 16))
        out += [l[:200] for l in tail]
    if errs:
        out.append('error-looking lines:')
        out += ['  ' + e for e in errs]
    out.append('more: tzoss_contextmode.py search %s WORDS | show %s START END' % (i, i))
    return '\n'.join(out)


def _est_saving(kind, chars, src=''):
    """[EST] chars kept out of the chat -> ledger (the bar adds est kinds into the one total). Never raises."""
    try:
        if chars > 0:
            import tzopt
            tzopt.ledger(kind, chars, 'est', os.environ.get('CLAUDE_SESSION_ID', 'x'), src)
    except Exception:
        pass


def emit(text, limit):
    if len(text) <= limit:
        print(text, end='' if text.endswith('\n') else '\n')
        return
    d = digest(text, save(text))
    print(d)
    _est_saving('ctx-spill', len(text) - len(d), 'ctx: output kept out of chat')


def bm25(chunks, q):
    docs = [WORD.findall(c.lower()) for c in chunks]
    avg = (sum(len(d) for d in docs) / len(docs)) or 1
    terms = [t for t in WORD.findall(' '.join(q).lower())]
    scores = []
    for d in docs:
        s = 0.0
        for t in terms:
            tf = d.count(t)
            if tf:
                df = sum(1 for x in docs if t in x)
                s += math.log(1 + (len(docs) - df + 0.5) / (df + 0.5)) * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(d) / avg))
        scores.append(s)
    return scores


def read_stored(i):
    if not valid_id(i) or not os.path.exists(path(i)):
        return None
    return open(path(i), encoding='utf-8').read()


def parse_max(args):
    if args[:1] == ['--max'] and len(args) >= 2 and args[1].isdigit():
        return int(args[1]), args[2:]
    return DEFAULT_MAX, args


def main(argv):
    cmd, rest = (argv[0] if argv else ''), argv[1:]
    if cmd == 'run':
        limit, rest = parse_max(rest)
        if rest[:1] == ['--']:
            rest = rest[1:]
        if not rest:
            print('usage: run [--max N] -- CMD ARGS...')
            return 2
        try:
            r = subprocess.run(rest, capture_output=True, text=True, errors='replace', timeout=600)
        except (OSError, subprocess.TimeoutExpired) as ex:
            print('failed to run: %s' % ex)
            return 1
        emit(r.stdout + (('\n[stderr]\n' + r.stderr) if r.stderr else ''), limit)
        return r.returncode
    if cmd == 'put':
        limit, _ = parse_max(rest)
        emit(sys.stdin.read(), limit)
        return 0
    if cmd == 'search' and len(rest) >= 2:
        t = read_stored(rest[0])
        if t is None:
            print('unknown id', rest[0])
            return 1
        ls = t.splitlines()
        chunks = ['\n'.join(ls[k:k + CHUNK]) for k in range(0, len(ls), CHUNK)] or ['']
        sc = bm25(chunks, rest[1:])
        order = [k for k in sorted(range(len(chunks)), key=lambda k: -sc[k]) if sc[k] > 0][:3]
        if not order:
            print('no match')
            return 1
        for k in sorted(order):
            print('--- lines %d-%d' % (k * CHUNK + 1, min(len(ls), (k + 1) * CHUNK)))
            print(chunks[k][:2500])
        return 0
    if cmd == 'show' and len(rest) == 3 and rest[1].isdigit() and rest[2].isdigit():
        t = read_stored(rest[0])
        if t is None:
            print('unknown id', rest[0])
            return 1
        a, b = max(1, int(rest[1])), min(int(rest[2]), int(rest[1]) + 199)
        print('\n'.join('%d: %s' % (n + 1, l) for n, l in enumerate(t.splitlines()) if a <= n + 1 <= b))
        return 0
    if cmd == 'list':
        d = store_dir()
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.endswith('.txt'):
                print(f[:-4], os.path.getsize(os.path.join(d, f)), 'bytes')
        return 0
    if cmd == 'purge':
        days = int(rest[0]) if rest and rest[0].isdigit() else KEEP_DAYS
        print('removed', purge(days))
        return 0
    print('usage: tzoss_contextmode.py run [--max N] -- CMD... | put [--max N] | search ID WORDS... | show ID A B | list | purge [DAYS]')
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
