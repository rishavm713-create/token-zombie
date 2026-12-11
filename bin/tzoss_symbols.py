#!/usr/bin/env python3
"""tzoss_symbols: clean-room symbol-level navigation and edit (idea: IDE-style "find symbol, read only its body, replace
only its body"). Written from the public idea only; no code from serena (no licence). Stdlib only, no LSP, no network,
no model call, no daemon, no hook. Python files use `ast` (exact spans, decorators included); .js .ts .tsx .jsx .mjs
and .sh use a regex start + brace matching; other files are not supported.
  tzoss_symbols.py outline FILE              symbols with line spans (Class.method for Python methods)
  tzoss_symbols.py find NAME [DIR]           definitions of NAME (or Class.NAME) under DIR (default .)
  tzoss_symbols.py body FILE NAME            print only that symbol's source with line numbers
  tzoss_symbols.py refs NAME [DIR]           word-boundary uses of NAME, excluding its definition lines (<= 60)
  tzoss_symbols.py replace FILE NAME [--apply]        replace the symbol with text from stdin
  tzoss_symbols.py insert-after FILE NAME [--apply]   insert stdin text after the symbol
Edits are a dry run (unified diff to stdout) unless --apply; --apply refuses if a Python result does not parse, writes
atomically, and refuses ambiguous names (use Class.method). shortcut: non-Python spans use brace counting that ignores
braces inside strings/comments poorly; upgrade to a real parser per language if a span is wrong (check the dry run)."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import ast, difflib, os, re, sys, tempfile

SKIP = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist', 'build', 'third_party'}
BRACE = ('.js', '.ts', '.tsx', '.jsx', '.mjs', '.sh')
JS_DEF = re.compile(r'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function\*?\s+(\w+)|class\s+(\w+)|'
                    r'(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?(?:function|\([^)]*\)\s*=>|\w+\s*=>))')
SH_DEF = re.compile(r'^\s*(?:function\s+(\w+)|(\w+)\s*\(\)\s*)\s*\{?')


def py_symbols(src):
    tree, out = ast.parse(src), []

    def walk(body, prefix):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                start = min([n.lineno] + [d.lineno for d in n.decorator_list])
                name = prefix + n.name
                out.append((name, start, n.end_lineno, type(n).__name__.replace('Def', '').lower()))
                if isinstance(n, ast.ClassDef):
                    walk(n.body, name + '.')
    walk(tree.body, '')
    return out


def brace_symbols(src, ext):
    lines, out = src.split('\n'), []
    rx = SH_DEF if ext == '.sh' else JS_DEF
    for i, ln in enumerate(lines):
        m = rx.match(ln)
        if not m:
            continue
        name = next((g for g in m.groups() if g), None)
        depth, seen, j = 0, False, i
        while j < len(lines):
            depth += lines[j].count('{') - lines[j].count('}')
            seen = seen or '{' in lines[j]
            if seen and depth <= 0:
                break
            j += 1
        end = j if seen and j < len(lines) else i
        out.append((name, i + 1, end + 1, 'def'))
    return out


def symbols(path):
    try:
        src = open(path, encoding='utf-8').read()
    except (OSError, UnicodeDecodeError):
        return None, []
    ext = os.path.splitext(path)[1]
    try:
        if ext == '.py':
            return src, py_symbols(src)
        if ext in BRACE:
            return src, brace_symbols(src, ext)
    except SyntaxError:
        pass
    return src, []


def files(root):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith('.')]
        for f in fs:
            if f.endswith(('.py',) + BRACE):
                yield os.path.join(d, f)


def match(syms, name):
    return [s for s in syms if s[0] == name or s[0].endswith('.' + name)]


def edit(path, name, apply, mode):
    src, syms = symbols(path)
    hits = match(syms, name)
    if len(hits) != 1:
        print('%s: %d matches for %s%s' % (path, len(hits), name, ' (use Class.method)' if hits else ''))
        return 1
    new = sys.stdin.read()
    if not new.endswith('\n'):
        new += '\n'
    ls = src.split('\n')
    _, a, b, _ = hits[0]
    out = ls[:a - 1] + new.rstrip('\n').split('\n') + ls[b:] if mode == 'replace' else ls[:b] + new.rstrip('\n').split('\n') + ls[b:]
    res = '\n'.join(out)
    if path.endswith('.py'):
        try:
            ast.parse(res)
        except SyntaxError as ex:
            print('refused: result does not parse (%s)' % ex)
            return 1
    if not apply:
        sys.stdout.writelines(difflib.unified_diff(src.splitlines(True), res.splitlines(True), path, path + ' (new)'))
        print('(dry run; add --apply to write)')
        return 0
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)))
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(res)
    os.replace(tmp, path)
    print('wrote', path)
    return 0


def main(argv):
    cmd, a = (argv[0] if argv else ''), argv[1:]
    apply = '--apply' in a
    a = [x for x in a if x != '--apply']
    if cmd == 'outline' and len(a) == 1:
        src, syms = symbols(a[0])
        if src is None:
            print('cannot read', a[0])
            return 1
        for n, s, e, k in syms:
            print('%s %s %d-%d' % (k, n, s, e))
        return 0
    if cmd == 'find' and a:
        for p in files(a[1] if len(a) > 1 else '.'):
            for n, s, e, k in match(symbols(p)[1], a[0]):
                print('%s:%d-%d %s %s' % (p, s, e, k, n))
        return 0
    if cmd == 'body' and len(a) == 2:
        src, syms = symbols(a[0])
        hits = match(syms, a[1])
        if len(hits) != 1:
            print('%d matches for %s' % (len(hits), a[1]))
            return 1
        _, s, e, _ = hits[0]
        shown = ['%d: %s' % (i, l) for i, l in enumerate(src.split('\n')[s - 1:e], s)]
        print('\n'.join(shown))
        try:  # [EST] reading one symbol instead of the whole file
            import tzopt
            tzopt.ledger('sym-body', max(0, len(src) - sum(len(x) + 1 for x in shown)), 'est', os.environ.get('CLAUDE_SESSION_ID', 'x'), 'sym body ' + a[1])
        except Exception:
            pass
        return 0
    if cmd == 'refs' and a:
        rx, n = re.compile(r'\b%s\b' % re.escape(a[0].split('.')[-1])), 0
        for p in files(a[1] if len(a) > 1 else '.'):
            src, syms = symbols(p)
            defl = {i for _, s, _, _ in match(syms, a[0]) for i in [s]}
            for i, l in enumerate((src or '').split('\n'), 1):
                if i not in defl and rx.search(l) and n < 60:
                    print('%s:%d: %s' % (p, i, l.strip()[:140]))
                    n += 1
        return 0
    if cmd in ('replace', 'insert-after') and len(a) == 2:
        return edit(a[0], a[1], apply, 'replace' if cmd == 'replace' else 'after')
    print('usage: tzoss_symbols.py outline FILE | find NAME [DIR] | body FILE NAME | refs NAME [DIR] | replace|insert-after FILE NAME [--apply]')
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
