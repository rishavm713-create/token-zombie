#!/usr/bin/env python3
"""Registry for optional open-source adapters (catalog/oss-registry.json). All OFF by default; stdlib, no network.
Usage: tzoss.py status | on NAME | off NAME | run NAME [ARGS...]   (run refused unless NAME is on)
State: $TZ_STATE or ~/.claude/token-zombie/oss.json. Only one trimmer (caveman|ponytail|llmlingua) may be on."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(os.path.dirname(HERE), 'catalog', 'oss-registry.json')
TRIMMERS = ('caveman', 'ponytail', 'llmlingua')
INSTALLED = {'llmlingua': ('ll-venv',), 'markitdown': ('md-venv',), 'repomix': ('repomix',)}  # tool -> user-level install folders under the oss home


def purge(name):
    """Delete the user-level install of a tool that is OFF (frees disk; reinstall per the adapter's --help if it is switched on again).
    Only the known folders directly under the oss home, never a symlink, never anything outside it. Returns MB freed."""
    import shutil
    home = os.path.realpath(os.environ.get('TZ_OSS_HOME') or os.path.expanduser('~/.tz/oss'))
    freed = 0
    for d in INSTALLED.get(name, ()):
        p = os.path.join(home, d)
        if os.path.islink(p) or not os.path.isdir(p) or os.path.dirname(os.path.realpath(p)) != home:
            continue
        size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs if os.path.isfile(os.path.join(r, f)))
        shutil.rmtree(p)
        freed += size // 1048576
    return freed


def _state_path():
    d = os.environ.get('TZ_STATE') or os.path.expanduser('~/.claude/token-zombie')
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, 'oss.json')


def _load():
    try:
        return json.load(open(_state_path(), encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def _on(st, t):
    return st.get(t['name'], t.get('default') == 'on')


STYLE = ('caveman', 'ponytail')  # rules that change how Claude works: loaded in full while on
ROOT = os.path.dirname(HERE)


def _tools():
    return {t['name']: t for t in json.load(open(REG, encoding='utf-8'))['tools']}


def start_text():
    """What SessionStart adds for tools the owner switched on. Empty when none are (the default)."""
    try:
        st, tools = _load(), _tools()
        on = [n for n, t in tools.items() if _on(st, t)]
        out = []
        for n in on:
            p = os.path.join(ROOT, tools[n].get('third_party') or '-', 'skills', n, 'SKILL.md')
            if n in STYLE and os.path.isfile(p):
                out.append(open(p, encoding='utf-8').read())
        if on:
            out.insert(0, 'TOKEN ZOMBIE tools switched on: ' + ', '.join(on)
                          + '. Call one with `tz oss run NAME --help`; its full guides: `tz oss run NAME skills`.')
        return '\n\n'.join(out)
    except Exception:  # never break session start
        return ''


def main(argv=None):
    a = sys.argv[1:] if argv is None else list(argv)
    tools = {t['name']: t for t in json.load(open(REG, encoding='utf-8'))['tools']}
    st = _load()
    cmd = a[0] if a else 'status'
    if cmd == 'status':
        for n, t in tools.items():
            print(f"{n:11} {'ON ' if _on(st, t) else 'off'} {t['licence']:15} {t['group']:12} {t['note']}")
        return 0
    if cmd in ('on', 'off', 'run') and len(a) >= 2 and a[1] in tools:
        n = a[1]
        if cmd == 'run':
            if not _on(st, tools[n]):
                print(f"{n} is off. Enable with: tz oss on {n}", file=sys.stderr)
                return 2
            if tools[n].get('third_party'):
                import tzoss_docs
                r = tzoss_docs.docs(os.path.join(ROOT, tools[n]['third_party']), a[2:])
                if r is not None:
                    return r
            return subprocess.call([sys.executable, os.path.join(os.path.dirname(HERE), tools[n]['adapter'])] + a[2:])
        if cmd == 'on' and n in TRIMMERS:
            for o in TRIMMERS:
                st.pop(o, None)  # one trimmer at a time
        st[n] = cmd == 'on'
        json.dump(st, open(_state_path(), 'w', encoding='utf-8'))
        print(f"{n}: {cmd}")
        if cmd == 'off':  # auto-delete: a tool that is off keeps no install on disk
            mb = purge(n)
            if mb:
                print(f"{n}: install removed, {mb} MB freed")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
