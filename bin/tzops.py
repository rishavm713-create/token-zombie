#!/usr/bin/env python3
# tz safe|impact|diffcheck|run. Destructive-command rule catalogue (ids/reasons/examples in RULES below) is adapted from cc-safety-net
# src/core/rules/destructive.ts, Copyright (c) 2026 J Liew, MIT licence (see NOTICE), rewritten as regexes; diff scope check follows
# the karpathy-skills idea of "every changed line traces to the task" (MIT, Joseph Kim). Rules rewritten here, no code copied.
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RULES = [
    (r'\bgit\s+reset\s+--hard', 'git reset --hard drops uncommitted work'),
    (r'\bgit\s+clean\s+-\w*[fd]', 'git clean deletes untracked files'),
    (r'\bgit\s+push\b.*(--force\b|-f\b)(?!-with-lease)', 'force push rewrites remote history'),
    (r'\bgit\s+(checkout|restore)\s+(--\s+)?\.(\s|$)', 'discards all working-tree changes'),
    (r'\bgit\s+branch\s+-D\b', 'git branch -D deletes an unmerged branch'),
    (r'\bgit\s+stash\s+(drop|clear)', 'stash drop loses saved work'),
    (r'''\brm\s+-\w*[rR]\w*\s+(-\w+\s+)*["']?(/|~|\$HOME|\$\{HOME\}|\*|\.)/?["']?(\s|$|[;&|)"'])''', 'rm -r on root, home, cwd or a wildcard'),
    (r'''\brm\s+-\w*[rR]\w*\s+(-\w+\s+)*["']?/(usr|etc|var|bin|sbin|lib|opt|System|Library|Applications|Users)\b''', 'rm -r on a system directory'),
    (r'''\b(cat|less|more|head|tail|cp|scp|base64|curl|xxd)\b[^;&|]*(~|\$HOME)/\.(ssh/id_|aws/credentials)''', 'reads an SSH private key or cloud credentials'),
    (r'\bfind\b.*\s-delete\b', 'find -delete removes files in bulk'),
    (r'\b(mkfs|dd\s+if=.*of=/dev/)', 'writes to a raw device'),
    (r'\bchmod\s+-R\s+(777|000)', 'recursive chmod 777/000'),
    (r'(curl|wget)[^|]*\|\s*(sudo\s+)?(ba|z)?sh', 'pipes a download into a shell'),
    (r'\bDROP\s+(TABLE|DATABASE)\b|\bTRUNCATE\s+TABLE\b', 'drops data'),
    # adapted from cc-safety-net (MIT, J Liew; see NOTICE): git.reset-merge, git.rm-force, git.push-delete/mirror, git.checkout/switch force, git.restore-worktree,
    # git.reflog-delete, git.worktree-remove-force, find.exec-rm-recursive-force, rsync.delete, shred.target, disk.erase, redirect.block-device
    (r'\bgit\s+reset\s+--merge', 'git reset --merge drops uncommitted work'),
    (r'\bgit\s+rm\s+-\w*[rR]\w*f|\bgit\s+rm\s+-\w*f\w*[rR]', 'git rm -rf removes tracked files from the working tree'),
    (r'\bgit\s+push\b.*(--delete\b|--mirror\b|\s:\S)', 'push that deletes remote refs'),
    (r'\bgit\s+(checkout|switch)\s+(-\w*f\w*|--force|--discard-changes)\b', 'forced checkout/switch discards local changes'),
    (r'\bgit\s+restore\s+(?!.*--staged\b)(?!-)\S', 'git restore discards unstaged changes'),
    (r'\bgit\s+reflog\s+(expire|delete)\b', 'reflog expire/delete removes recovery points'),
    (r'\bgit\s+worktree\s+remove\s+.*(--force|-f)\b', 'forced worktree removal'),
    (r'\bfind\b.*-exec\s+rm\s+-\w*[rR]', 'find -exec rm -r removes files in bulk'),
    (r'\bgit\s+(update-ref\s+-d|filter-branch)\b', 'rewrites or deletes git refs'),
    (r'\brsync\b.*--delete', 'rsync --delete removes destination files'),
    (r'\bshred\b', 'shred destroys file contents'),
    (r'\b(diskutil\s+(erase|partition|apfs\s+delete)\w*|wipefs\s+-[ao]|sgdisk\b|parted\b.*(mklabel|rm|mkpart))', 'erases or repartitions a disk'),
    (r'>\s*/dev/(sd|nvme|disk|rdisk|hd)\w*', 'redirects output onto a disk device'),
]


def safe(cmd, cwd=None):
    """(ok, reason). tzshell parses the command (segments, wrappers, options, cwd-aware rm); RULES regex is the fallback."""
    try:
        import tzshell
        r = tzshell.analyze(cmd, cwd)
        if r is not None:
            return r[0], r[1]
    except Exception:
        pass  # analyser bug or import failure: fall through to the regex catalogue (fail closed, not open)
    # only an echo/printf SEGMENT's own text is exempt, never the rest of the line (was: whole line dropped, a bypass)
    c = '\n'.join(s for s in re.split(r'[;&|\n]+', cmd) if not re.match(r'\s*(echo|printf)\b', s))
    for pat, why in RULES:
        if re.search(pat, c, re.I if 'DROP' in pat else 0):
            return False, why
    return True, ''


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


def impact(target, root='.'):
    """Files that import/call target (path or symbol). rg with git grep fallback."""
    sym = os.path.splitext(os.path.basename(target))[0]
    out = sh('git', '-C', root, 'grep', '-lIwE', sym) or ''
    hits = [f for f in out.split() if os.path.normpath(os.path.join(root, f)) != os.path.normpath(os.path.join(root, target))]
    tests = [f for f in hits if re.search(r'test|spec', f)]
    return sym, [f for f in hits if f not in tests], tests


def impact_diff(root='.'):
    """Blast radius of the uncommitted diff (`git diff -U0 HEAD`): changed symbols from hunks, references depth 2, LOW/MEDIUM/HIGH.
    Depth 1 = files using a changed symbol; depth 2 = files using the symbol that, in those files, encloses the use. -> dict with 'lines'."""
    import ast, tzmap
    D = re.compile(r'^\s*(?:export\s+)?(?:async\s+)?(?:def|class|function\*?|const)\s+(\w+)|^\s*(\w+)\s*\(\)\s*\{')

    def enclosing(path, line):
        """Names of the innermost def/class containing `line` (1-based) in the working file, [] at module level."""
        try:
            src = open(os.path.join(root, path), encoding='utf-8', errors='ignore').read()
        except Exception:
            return []
        if path.endswith('.py'):
            try:
                hit = [n for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                       and n.lineno <= line <= (n.end_lineno or n.lineno)]
            except Exception:
                return []
            return [min(hit, key=lambda n: (n.end_lineno or 0) - n.lineno).name] if hit else []
        for l in reversed(src.splitlines()[:line]):
            m = D.match(l)
            if m:
                return [m.group(1) or m.group(2)]
        return []

    def users(sym, skip):
        out = sh('git', '-C', root, 'grep', '-nIw', '-e', sym) or ''
        by = {}
        for l in out.splitlines():
            f, _, rest = l.partition(':')
            ln, _, _ = rest.partition(':')
            if f != skip and ln.isdigit():
                by.setdefault(f, []).append(int(ln))
        return by

    diff = sh('git', '-C', root, 'diff', '-U0', 'HEAD')
    changed, cur = {}, None
    for l in diff.splitlines():
        if l.startswith('+++ '):
            cur = l[6:] if l.startswith('+++ b/') else None
        elif l.startswith('@@') and cur:
            m = re.match(r'@@ -\S+ \+(\d+)(?:,(\d+))?', l)
            a, k = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
            for ln in range(a, a + max(k, 1)):
                for nm in enclosing(cur, ln):
                    changed.setdefault((cur, nm), 0)
    res, alltests, total = [], set(), {'d1': set(), 'd2': set()}
    for (f, nm) in sorted(changed):
        if len(nm) < 3 or nm in ('main', 'run'):  # entry-point names match every script: pure noise
            continue
        d1 = users(nm, f)
        d2 = set()
        for uf, lns in d1.items():
            for ln in lns:
                for en in enclosing(uf, ln):
                    if en != nm and len(en) >= 3:
                        d2 |= set(users(en, uf)) - {f}
        d2 -= set(d1)
        res.append({'symbol': nm, 'file': f, 'd1': sorted(d1), 'd2': sorted(d2)})
        total['d1'] |= set(d1); total['d2'] |= d2
    alltests = sorted(x for x in total['d1'] | total['d2'] if re.search(r'test|spec', x))
    n1, n2 = len(total['d1']), len(total['d2'])
    grade = 'HIGH' if n1 >= 6 or n2 >= 15 else 'MEDIUM' if n1 >= 2 or n2 >= 4 else 'LOW'
    lines = ['impact --diff: %s (%d changed symbol(s), %d direct file(s), %d indirect file(s), %d test(s)) [MEASURED from git grep]'
             % (grade, len(res), n1, n2, len(alltests))] if res else ['impact --diff: no changed symbols in git diff HEAD']
    for r in res:
        lines.append('  %s (%s): direct %d, indirect %d' % (r['symbol'], r['file'], len(r['d1']), len(r['d2'])))
    lines += ['  test ' + t for t in alltests[:10]]
    return {'grade': grade if res else 'NONE', 'symbols': res, 'tests': alltests, 'direct': sorted(total['d1']), 'indirect': sorted(total['d2']), 'lines': lines}


def diffcheck(task, allow=None, root='.'):
    """Flags: files outside --files, debug leftovers, big diffs, lockfile/format churn. Returns list of strings."""
    names = sh('git', '-C', root, 'diff', '--name-only', 'HEAD').split()
    if not names:
        return ['no changes vs HEAD']
    issues = []
    for f in names:
        if allow and not any(f == a or f.startswith(a.rstrip('/') + '/') for a in allow):
            issues.append('outside task scope: ' + f)
    d = sh('git', '-C', root, 'diff', '-U0', 'HEAD')
    for m in re.finditer(r'^\+(?!\+\+)(.*(console\.log|debugger|print\(.*DEBUG|TODO|FIXME|pdb\.set_trace).*)$', d, re.M):
        issues.append('leftover: ' + m.group(1).strip()[:70])
    n = sum(1 for l in d.splitlines() if l[:1] in '+-' and l[:3] not in ('+++', '---'))
    if n > 400:
        issues.append('large diff: %d changed lines; split it' % n)
    for f in names:
        if re.search(r'package-lock|yarn\.lock|\.min\.', f):
            issues.append('generated/lock file changed: ' + f)
    return issues


STAGES = [('understand', 'tz map'), ('explore', 'tz reuse / tz similar'), ('plan', 'tz plan'), ('allocate', 'tz route'),
          ('build', 'tz agent "<task>" --worktree'), ('coordinate', 'tz coord'), ('verify', 'tz verify + tz diffcheck'),
          ('optimize', 'tz opt'), ('ship', 'tz pr'), ('remember', 'tz handoff')]


def run(task, go, test):
    print('tz run: %s' % task)
    for i, (n, c) in enumerate(STAGES, 1):
        print('%2d %-10s %s' % (i, n, c))
    if not go:
        print('dry: add --go to run the build stage (tz agent, budgeted, worktree). Local stages cost 0 tokens.')
        return 0
    import tzagent
    a = ['agent', task, '--worktree'] + (['--test', test] if test else [])
    return tzagent.main(a)


def main(argv):
    c, r = argv[0], argv[1:]
    if c == 'safe':
        ok, why = safe(' '.join(r))
        print('ok' if ok else 'BLOCK: ' + why)
        return 0 if ok else 2
    if c == 'impact':
        if r[:1] == ['--diff']:
            print('\n'.join(impact_diff()['lines'])); return 0
        if not r:
            print('usage: tz impact FILE|SYMBOL', file=sys.stderr); return 2
        sym, src, tests = impact(r[0])
        print('%s: %d files reference it, %d tests' % (sym, len(src), len(tests)))
        for f in src[:30]: print('  ' + f)
        for f in tests[:10]: print('  test ' + f)
        return 0
    if c == 'diffcheck':
        words = [a for a in r if not a.startswith('--')]
        allow = r[r.index('--files') + 1].split(',') if '--files' in r else None
        if allow: words = [w for w in words if w != r[r.index('--files') + 1]]
        iss = diffcheck(' '.join(words), allow)
        print('\n'.join(iss) if iss else 'diff ok')
        return 1 if any(not i.startswith('no changes') for i in iss) else 0
    if c == 'run':
        t = r[r.index('--test') + 1] if '--test' in r else None
        words = [a for a in r if not a.startswith('--') and a != t]
        return run(' '.join(words), '--go' in r, t)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
