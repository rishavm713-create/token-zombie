#!/usr/bin/env python3
# tz remember / recall: one saved note per key, searched later. Notes are Markdown under handoffs/memory/ and indexed by
# tzmemsearch, so nothing is added to startup context. Shared API for other parts: remember(key, text, tags) and recall(query, k).
# Single memory store (2026-12-08): handoff facts (tzhandoff --remember / task-wrap), transcript captures (tz do remember) and
# compound learnings pointers are written here. Old stores stay readable (read old, write new): handoffs/MASTER.md facts,
# handoffs/capture/*.md, docs/solutions/*.md (tzcompound) and learned failure facts (tzfacts) are searched by recall().
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import argparse, hashlib, glob, json, os, re, sys, time

import tzmemsearch
import tzobs


def memory_dir(root):
    return os.path.join(os.path.realpath(root), 'handoffs', 'memory')


def _slug(key):
    return re.sub(r'[^a-z0-9]+', '-', str(key).lower()).strip('-')[:80]


TYPES = ('decision', 'constraint', 'convention', 'architecture', 'task', 'done', 'lesson', 'fact')
KEEP_TYPES = ('decision', 'constraint', 'convention', 'architecture')  # prune never removes these
SIMILAR = 0.6  # shared-word ratio above which two notes are reported as possibly overlapping or conflicting


def notes(root):
    """[dict(key, body, tags, type, created, updated, source)] for every saved note, newest last."""
    out = []
    for p in glob.glob(os.path.join(memory_dir(root), '*.md')):
        lines = _lines(p)
        meta, tags, body = {}, [], []
        for l in lines:
            if l.startswith('tags:'):
                tags = l[5:].split()
            elif l.startswith('meta: '):
                meta = dict(x.split('=', 1) for x in l[6:].split() if '=' in x)
            else:
                body.append(l)
        t = time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(p)))
        out.append((os.path.getmtime(p), {'key': os.path.basename(p)[:-3], 'body': '\n'.join(body).strip(), 'tags': tags, 'path': p,
                                          'type': meta.get('type') or next((x for x in tags if x in TYPES), ''),
                                          'created': meta.get('created', t), 'updated': meta.get('updated', t), 'source': meta.get('source', '')}))
    return [n for _, n in sorted(out, key=lambda x: x[0])]


def _history(root, slug):
    return os.path.join(memory_dir(root), '.history', slug + '.md')  # hidden dir: never indexed or searched


def forget(key, root=None):
    """Delete the note for KEY, its replaced versions and its index rows. False when there is none."""
    root, slug = root or os.getcwd(), _slug(key)
    path, hit = os.path.join(memory_dir(root), slug + '.md'), False
    for p in (path, _history(root, slug)):
        if slug and os.path.isfile(p):
            os.remove(p); hit = True
    if hit:
        tzmemsearch.index([os.path.realpath(path)])
    return hit


def prune(days, root=None, apply=False):
    """Keys of notes not updated for DAYS days; KEEP_TYPES stay. Deletes only with apply."""
    root, limit = root or os.getcwd(), time.time() - days * 86400
    old = [n['key'] for n in notes(root) if n['type'] not in KEEP_TYPES and os.path.getmtime(n['path']) < limit]
    if apply:
        for k in old:
            forget(k, root)
    return old


def remember(key, text, tags=(), root=None, type=None, source=None):
    """Save or replace the note for KEY and index it; returns {'ok', 'path'} or {'ok': False, 'reason'}."""
    slug = _slug(key)
    body = tzobs.redact(str(text or '')).strip()
    if not slug or not body:
        return {'ok': False, 'reason': 'key and text are required'}
    root = root or os.getcwd()
    d = memory_dir(root)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, slug + '.md')
    norm = ' '.join(body.lower().split())
    others, old = [], None
    for n in notes(root):
        if n['key'] == slug:
            old = n
        elif ' '.join(n['body'].lower().split()) == norm:
            return {'ok': True, 'path': n['path'], 'duplicate_of': n['key']}  # same words under another key: store once
        else:
            others.append(n)
    today = time.strftime('%Y-%m-%d')
    if old and ' '.join(old['body'].lower().split()) != norm:  # changed fact: newest wins, the old one stays readable
        os.makedirs(os.path.join(d, '.history'), exist_ok=True)
        with open(_history(root, slug), 'a', encoding='utf-8') as f:
            f.write(f"## replaced {today} (written {old['updated']})\n{old['body']}\n\n")
    type = type or (old and old['type']) or ''
    source = re.sub(r'\s+', '-', tzobs.redact(source or (old and old['source']) or ''))[:80]
    meta = ' '.join(f'{k}={v}' for k, v in (('type', type), ('created', old['created'] if old else today), ('updated', today), ('source', source)) if v)
    mine = _terms(body)
    similar = [n['key'] for n in others if mine and len(mine & _terms(n['body'])) / len(mine | _terms(n['body'])) >= SIMILAR]
    tag_line = ' '.join(sorted({re.sub(r'\s+', '-', t.strip()) for t in tags if t and t.strip()}))
    with open(path, 'w', encoding='utf-8') as f:
        # WHY: no heading and body before tags, so the search snippet is the note text, not a heading
        f.write(f'{body}\n\ntags: {tag_line}\nmeta: {meta}\n')
    r = tzmemsearch.index([path], force=True)
    if r['failed']:
        return {'ok': False, 'reason': '; '.join(r['failed'])}
    out = {'ok': True, 'path': path}
    if old and ' '.join(old['body'].lower().split()) != norm:
        out['replaced'] = old['body'][:200]
    if similar:
        out['similar'] = similar[:5]  # not merged or judged here: the caller decides
    return out


def recall(query, k=5, root=None):
    """Top-k notes of this project's memory for QUERY, best first; [] when none match. Old stores fill the rest."""
    root = root or os.getcwd()
    hits = tzmemsearch.search(query, k=k, prefix=memory_dir(root))
    if len(hits) < k:
        seen = {h['source'] for h in hits}
        hits += [h for h in legacy(query, root) if h['source'] not in seen][:k - len(hits)]
    return hits


def _terms(t):
    return set(re.findall(r'[a-z0-9]{3,}', t.lower()))


def legacy(query, root):
    """Read-only scan of the old stores: [dict(source, score, snippet)] best first (term overlap)."""
    q, out = _terms(query), []
    if not q:
        return []
    root = os.path.realpath(root)
    h = os.path.join(root, 'handoffs')
    units = [(os.path.join(h, 'MASTER.md'), l[2:]) for l in _lines(os.path.join(h, 'MASTER.md')) if l.startswith('- ')]
    for f in sorted(glob.glob(os.path.join(h, 'capture', '*.md'))) + sorted(glob.glob(os.path.join(root, 'docs', 'solutions', '**', '*.md'), recursive=True)):
        units.append((f, ' '.join(_lines(f))[:4000]))
    for name in ('learnings.md', 'IMPOSSIBLE.md'):  # tz slop logs: one hit per dated line
        units += [(os.path.join(root, name), l[2:]) for l in _tail(os.path.join(root, name)) if l.startswith('- ')]
    try:  # learned failure facts (tzfacts state, outside the repo)
        import tzfacts
        st = tzfacts.load(root)
        units += [(tzfacts.state_path(root), tzfacts.claim(x)) for x in st.get('facts', {}).values() if tzfacts.claim(x)]
    except Exception:
        pass
    for src, text in units:
        n = len(q & _terms(text))
        if n:
            out.append({'source': src, 'score': round(n / len(q), 4), 'snippet': ' '.join(text.split())[:160], 'legacy': True})
    return sorted(out, key=lambda x: -x['score'])


def _lines(p):
    try:
        with open(p, encoding='utf-8', errors='ignore') as f:
            return f.read(200000).splitlines()
    except OSError:
        return []


def _tail(p, nbytes=65536):
    """Lines of the last NBYTES of P (a long old MASTER.md is never decoded whole)."""
    try:
        with open(p, 'rb') as f:
            f.seek(0, 2); sz = f.tell(); f.seek(max(0, sz - nbytes)); raw = f.read()
    except OSError:
        return []
    lines = raw.decode('utf-8', 'ignore').splitlines()
    return lines[1:] if sz > nbytes else lines


def fact(root, text, tags=('fact', 'handoff')):
    """Save one stable project fact (handoff --remember, task-wrap decisions). False if it is already stored (new or old store)."""
    text = ' '.join(str(text or '').split())[:300]
    if not text:
        return False
    if any(l[2:] == text or l[13:] == text for l in _lines(os.path.join(os.path.realpath(root), 'handoffs', 'MASTER.md'))):
        return False  # already in the old store
    key = 'fact ' + ' '.join(re.findall(r'[a-z0-9]+', text.lower())[:6]) + ' ' + hashlib.sha1(text.encode()).hexdigest()[:6]
    if os.path.isfile(os.path.join(memory_dir(root), _slug(key) + '.md')):
        return False
    return remember(key, text, tags, root=root).get('ok', False)


def facts(root, n=8):
    """Newest N stable facts as '- YYYY-MM-DD text' lines: old MASTER.md lines, then fact notes (by time)."""
    old = [l for l in _tail(os.path.join(os.path.realpath(root), 'handoffs', 'MASTER.md')) if l.startswith('- ')]
    new = []
    for p in glob.glob(os.path.join(memory_dir(root), 'fact-*.md')):
        body = _lines(p)
        if body and any(l.startswith('tags:') and 'fact' in l.split() for l in body):
            new.append((os.path.getmtime(p), '- %s %s' % (time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(p))), body[0])))
    return (old + [l for _, l in sorted(new)])[-n:] if n else []


def main(argv):
    p = argparse.ArgumentParser(prog='tz note')
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('remember', help='save or replace a note: note remember KEY TEXT [--tag T]...')
    r.add_argument('key'); r.add_argument('text'); r.add_argument('--tag', action='append', default=[])
    r.add_argument('--type', choices=TYPES); r.add_argument('--source', help='where this came from (chat, commit, file)')
    sub.add_parser('list', help='notes with type and dates: note list [--type T]').add_argument('--type', choices=TYPES)
    sub.add_parser('forget', help='delete a note and its history: note forget KEY').add_argument('key')
    sub.add_parser('history', help='earlier versions of a note: note history KEY').add_argument('key')
    x = sub.add_parser('prune', help='drop notes older than N days (dry run; decisions and constraints stay): note prune --days N [--yes]')
    x.add_argument('--days', type=int, required=True); x.add_argument('--yes', action='store_true')
    c = sub.add_parser('recall', help='search saved notes: note recall QUERY [-k N] [--json]')
    c.add_argument('query'); c.add_argument('-k', type=int, default=5); c.add_argument('--json', action='store_true')
    a = p.parse_args(argv)
    if a.cmd == 'remember':
        out = remember(a.key, a.text, a.tag, type=a.type, source=a.source)
        print(json.dumps(out) if out['ok'] else f"remember failed: {out['reason']}")
        return 0 if out['ok'] else 1
    if a.cmd == 'list':
        for n in notes(os.getcwd()):
            if not a.type or n['type'] == a.type:
                print(f"{n['key']}  [{n['type'] or '-'}] created {n['created']} updated {n['updated']}{'  from ' + n['source'] if n['source'] else ''}  {n['body'][:100].splitlines()[0] if n['body'] else ''}")
        return 0
    if a.cmd == 'forget':
        ok = forget(a.key)
        print('forgotten' if ok else f'no note {a.key}')
        return 0 if ok else 1
    if a.cmd == 'history':
        h = _history(os.getcwd(), _slug(a.key))
        print('\n'.join(_lines(h)) if os.path.isfile(h) else f'no earlier versions of {a.key}')
        return 0
    if a.cmd == 'prune':
        old = prune(a.days, apply=a.yes)
        print(f"{'deleted' if a.yes else 'would delete (add --yes)'} {len(old)}: {' '.join(old)}")
        return 0
    hits = recall(a.query, a.k)
    if a.json:
        print(json.dumps(hits, indent=1))
    for h in hits:
        if not a.json:
            print(f"{h['score']}  {os.path.basename(h['source'])}  {h['snippet']}")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
