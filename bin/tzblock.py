#!/usr/bin/env python3
"""tz block save NAME FILE | list | show NAME | trust NAME | run NAME [ARGS..] | rm NAME : keep scripts the agent wrote and re-run them by name.
Idea from caveman "Blocks" (Apache-2.0, credit in NOTICE); this code is our own. Re-running `tz block run NAME` costs a few tokens
instead of re-writing the whole script every time. Blocks live in <cwd>/handoffs/blocks/ (.sh or .py), never outside it.
Runs only files in that folder, with the same rights as any command the agent could already run; no network, no shell=True."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import hashlib, json, os, re, subprocess, sys

NAME = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,40}$')
RUN = {'.sh': ['bash'], '.py': [sys.executable or 'python3']}


def _dir():
    return os.path.join(os.getcwd(), 'handoffs', 'blocks')


def _reg():
    d = os.environ.get('TZ_STATE') or os.path.expanduser('~/.claude/token-zombie')
    return os.path.join(d, 'blocks.json')


def _sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def _trusted(p):
    """A block runs only if THIS machine saved/trusted it and it has not changed since (a cloned repo's own blocks are not trusted)."""
    try:
        return json.load(open(_reg(), encoding='utf-8')).get(os.path.realpath(p)) == _sha(p)
    except (OSError, ValueError):
        return False


def _trust(p):
    try:
        r = json.load(open(_reg(), encoding='utf-8'))
    except (OSError, ValueError):
        r = {}
    r[os.path.realpath(p)] = _sha(p)
    os.makedirs(os.path.dirname(_reg()), exist_ok=True)
    open(_reg(), 'w', encoding='utf-8').write(json.dumps(r))


def _find(name):
    if not NAME.match(name or '') or os.path.islink(_dir()):
        return None
    for ext in RUN:
        p = os.path.join(_dir(), name + ext)
        if os.path.isfile(p) and not os.path.islink(p):  # a symlink could point outside the blocks folder
            return p
    return None


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if a[:1] == ['block']:
        a = a[1:]
    cmd = a[0] if a else 'list'
    if cmd == 'list':
        d = _dir()
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if os.path.splitext(f)[1] in RUN:
                print(f"{os.path.splitext(f)[0]:24} ~{os.path.getsize(os.path.join(d, f)) // 4} tok to re-write")
        return 0
    if cmd == 'save' and len(a) >= 3:
        name, src = a[1], a[2]
        ext = os.path.splitext(src)[1]
        if not NAME.match(name) or ext not in RUN or not os.path.isfile(src):
            print('tz block save: NAME must be letters/digits/-/_ ; FILE must exist and end in .sh or .py', file=sys.stderr)
            return 2
        dst = os.path.join(_dir(), name + ext)
        if os.path.islink(_dir()) or os.path.islink(dst):
            print('tz block save: refused, the blocks folder or target is a symlink', file=sys.stderr)
            return 2
        os.makedirs(_dir(), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(open(src, encoding='utf-8').read())
        _trust(dst)
        print(f'saved block {name} (~{os.path.getsize(dst) // 4} tok). Re-run: tz block run {name}')
        return 0
    if cmd in ('show', 'run', 'rm', 'trust') and len(a) >= 2:
        p = _find(a[1])
        if not p:
            print(f'tz block: no block named {a[1]!r} (tz block list)', file=sys.stderr)
            return 2
        if cmd == 'trust':  # after reading it with `tz block show NAME`
            _trust(p)
            print('trusted ' + a[1])
            return 0
        if cmd == 'show':
            sys.stdout.write(open(p, encoding='utf-8').read())
            return 0
        if cmd == 'rm':
            os.remove(p)
            print('removed ' + a[1])
            return 0
        if not _trusted(p):
            print(f'tz block: {a[1]} was not saved on this machine or changed since. Read it (tz block show {a[1]}), then tz block trust {a[1]}', file=sys.stderr)
            return 3
        try:  # est saving: the script was not re-written; the bar adds it to the one total
            import tzopt
            tzopt.ledger('block-reuse', os.path.getsize(p), 'est', os.environ.get('CLAUDE_SESSION_ID', 'x'), 'tz block run ' + a[1])
        except Exception:
            pass
        r = subprocess.run(RUN[os.path.splitext(p)[1]] + [p] + a[2:])
        print(f'[block {a[1]}: ran saved script, saved ~{os.path.getsize(p) // 4} tok of re-writing]', file=sys.stderr)
        return r.returncode
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
