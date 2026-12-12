#!/usr/bin/env python3
"""tzlean: lean-code pack automations (own code, stdlib + git; no LLM, no network).
Stop (stop(data)): from the working-tree diff -> shortcut comments appended to handoffs/DEBT.md; one line of findings (dead / duplicate /
unused import / unused dependency / files spread / oversized diff); per-task token report; false-done auto-test when the owner allowed it.
Findings are saved and shown on the NEXT prompt (prompt(data)), so the Stop hook itself prints nothing.
UserPromptSubmit (prompt(data)): pending Stop lines, last auto-test result, one-time autotest question (tz choice), bulk-reading subagent hint,
and records the context size so the Stop report can say what this task cost.
Never raises. Feature switches: stop_diff_checks, autotest (default on = ask once), task_report, subagent_hint."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import ast, hashlib, json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BIG = 400      # added lines: "oversized diff"
SPREAD = 3     # top-level dirs touched
SECRET = re.compile(r'AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIV' r'ATE KEY-----|(?:api[_-]?key|secret|passwd|password|token)\s*[=:]\s*["\'][^"\'\s]{12,}["\']', re.I)
DEPS = ('requirements.txt', 'requirements-dev.txt')


def _home():
    return os.environ.get('TZ_HOME') or os.path.join(os.path.expanduser('~'), '.claude', 'token-zombie')


def _st(sid, name):
    return os.path.join(_home(), '%s-%s' % (name, re.sub(r'\W', '', sid or 'x')))


def _git(cwd, *a):
    try:
        r = subprocess.run(['git', '-C', cwd] + list(a), capture_output=True, text=True, timeout=6)
        return r.stdout if r.returncode == 0 else ''
    except Exception:
        return ''


def added(cwd):
    """{file: [added lines]} for the working tree vs HEAD, plus untracked text files (whole file)."""
    out, cur = {}, None
    for l in _git(cwd, 'diff', 'HEAD', '-U0', '--no-color').splitlines():
        if l.startswith('+++ b/'):
            cur = l[6:]; out.setdefault(cur, [])
        elif l.startswith('+') and not l.startswith('+++') and cur:
            out[cur].append(l[1:])
    for f in _git(cwd, 'ls-files', '--others', '--exclude-standard').split('\n'):
        p = os.path.join(cwd, f)
        if f and f.endswith(('.py', '.js', '.ts', '.tsx', '.sh', '.txt', '.json')) and os.path.isfile(p) and os.path.getsize(p) < 200000:
            try:
                out[f] = open(p, encoding='utf-8', errors='ignore').read().splitlines()
            except OSError:
                pass
    return out


def unused_imports(path):
    try:
        t = ast.parse(open(path, encoding='utf-8', errors='ignore').read())
    except Exception:
        return []
    imp = {}
    for n in ast.walk(t):
        if isinstance(n, ast.Import):
            for a in n.names:
                imp[(a.asname or a.name).split('.')[0]] = n.lineno
        elif isinstance(n, ast.ImportFrom) and n.module != '__future__':
            for a in n.names:
                if a.name != '*':
                    imp[a.asname or a.name] = n.lineno
    used = {n.id for n in ast.walk(t) if isinstance(n, ast.Name)} | {n.value.id for n in ast.walk(t) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
    src = open(path, encoding='utf-8', errors='ignore').read()
    return sorted(k for k in imp if k not in used and not re.search(r'__all__[^\n]*[\'"]%s[\'"]' % re.escape(k), src))


def findings(cwd, add=None):
    """-> (list of short findings, list of shortcut comment lines)."""
    add = add if add is not None else added(cwd)
    out, sc = [], []
    n = sum(len(v) for v in add.values())
    if n > BIG:
        out.append('diff adds %d lines (> %d): trim or split' % (n, BIG))
    tops = {f.split('/')[0] if '/' in f else '.' for f in add}
    if len(tops) >= SPREAD or len(add) > 12:
        out.append('%d files in %d areas (%s): all part of the task?' % (len(add), len(tops), ', '.join(sorted(tops)[:4])))
    for f, ls in add.items():
        sc += ['%s: %s' % (f, l.strip()[:160]) for l in ls if re.search(r'(#|//|/\*)\s*shortcut:', l)]
    sec = [f for f, ls in add.items() if any(SECRET.search(l) for l in ls) and not f.startswith(('tests/', 'test/'))]
    if sec:
        out.append('possible secret in added lines: ' + ', '.join(sec[:3]))
    py = [f for f in add if f.endswith('.py') and os.path.isfile(os.path.join(cwd, f)) and not f.endswith('__init__.py')]
    ui = [(f, u) for f in py for u in unused_imports(os.path.join(cwd, f))]
    if ui:
        out.append('unused import: ' + ', '.join('%s in %s' % (u, f) for f, u in ui[:4]))
    names = []
    for f in py:
        for l in add[f]:
            m = re.match(r'(?:def|class)\s+([A-Za-z]\w*)', l)
            if m:
                names.append((m.group(1), f))
    if names:
        try:
            import tzgraph
            tzgraph.refresh(cwd)
            dups = tzgraph.dup(cwd, [x for x, _ in names])
            d = ['%s (also in %s)' % (k, v[0] if v[0] != dict(names)[k] else (v[1] if len(v) > 1 else '?')) for k, v in dups.items() if len([x for x in v if x != dict(names)[k]]) >= 1]
            if d:
                out.append('same name already defined, reuse? ' + ', '.join(d[:3]))
        except Exception:
            pass
        dead = [k for k, _ in names if not k.startswith('_') and k != 'main' and len(_git(cwd, 'grep', '-w', '-l', k, '--', '.').split()) <= 1 and
                _git(cwd, 'grep', '-w', '-c', k).count('\n') <= 1 and sum(int(x.rsplit(':', 1)[1]) for x in _git(cwd, 'grep', '-w', '-c', k).split() if ':' in x) <= 1]
        if dead:
            out.append('never referenced after definition: ' + ', '.join(dead[:3]))
    for f in DEPS:
        for l in add.get(f, []):
            m = re.match(r'([A-Za-z0-9_.-]+)', l.strip())
            if m and not l.strip().startswith('#') and not _git(cwd, 'grep', '-i', '-l', '-e', 'import ' + m.group(1).replace('-', '_'), '-e', 'from ' + m.group(1).replace('-', '_'), '--', '*.py').strip():
                out.append('dependency %s added but no import of it found' % m.group(1))
    return out, sc


def detect_test_cmd(cwd):
    try:
        pj = os.path.join(cwd, 'package.json')
        if os.path.isfile(pj):
            t = (json.load(open(pj, encoding='utf-8')).get('scripts') or {}).get('test', '')
            if t and 'no test specified' not in t:
                return 'npm test --silent'
        if os.path.isfile(os.path.join(cwd, 'pytest.ini')) or 'pytest' in (open(os.path.join(cwd, 'pyproject.toml'), encoding='utf-8').read() if os.path.isfile(os.path.join(cwd, 'pyproject.toml')) else ''):
            return 'python3 -m pytest -q -x'
        mk = os.path.join(cwd, 'Makefile')
        if os.path.isfile(mk) and re.search(r'^test:', open(mk, encoding='utf-8').read(), re.M):
            return 'make test'
        if os.path.isdir(os.path.join(cwd, 'tests')) and any(f.startswith('test_') and f.endswith('.py') for f in os.listdir(os.path.join(cwd, 'tests'))):
            return 'python3 -m pytest -q -x'
    except Exception:
        pass
    return ''


def _run_test(cwd, cmd, sid):
    """Detached: run the project's own test command (300 s cap), write exit code + output tail for the next prompt."""
    code = ('import sys;sys.path.pop(0)\nimport subprocess,json,time;c,cwd,out=sys.argv[1:4]\n'
            'try:\n r=subprocess.run(c,shell=True,cwd=cwd,capture_output=True,text=True,timeout=300);rc=r.returncode;t=(r.stdout+r.stderr)[-300:]\n'
            'except Exception as e:\n rc=-1;t=type(e).__name__\n'
            'json.dump({"cmd":c,"rc":rc,"tail":t,"at":int(time.time())},open(out,"w"))')
    os.makedirs(_home(), exist_ok=True)
    subprocess.Popen([sys.executable, '-c', code, cmd, cwd, _st(sid, 'autotest')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def stop(data, claim='', used=0):
    """Compute Stop-time lines and save them for the next prompt. Returns the list (for tests)."""
    from tzlib import feature
    cwd, sid, lines = data.get('cwd') or os.getcwd(), data.get('session_id', 'x'), []
    try:
        if feature('stop_diff_checks') and os.path.exists(os.path.join(cwd, '.git')):
            f, sc = findings(cwd)
            if sc:
                p = os.path.join(cwd, 'handoffs', 'DEBT.md')
                from tzlib import inside
                if not inside(cwd, p):
                    sc = []
                if sc:
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                have = open(p, encoding='utf-8').read() if os.path.isfile(p) else ''
                new = [s for s in sc if s not in have]
                if new:
                    open(p, 'a', encoding='utf-8').write(''.join('- %s [%s]\n' % (s, time.strftime('%Y-%m-%d')) for s in new))
                    lines.append('%d shortcut comment(s) logged to handoffs/DEBT.md (tz debt)' % len(new))
            h = hashlib.sha1('|'.join(f).encode()).hexdigest()
            if f and (open(_st(sid, 'lastfind'), encoding='utf-8').read() if os.path.isfile(_st(sid, 'lastfind')) else '') != h:
                lines.append('diff check: ' + '; '.join(f)[:420])
                os.makedirs(_home(), exist_ok=True); open(_st(sid, 'lastfind'), 'w', encoding='utf-8').write(h)
        if feature('task_report') and used:
            try:
                s = int(open(_st(sid, 'taskstart'), encoding='utf-8').read())
                if used - s > 0:
                    rec = {'at': time.strftime('%Y-%m-%d %H:%M'), 'sid': sid, 'tokens': used - s, 'task': (open(_st(sid, 'taskname'), encoding='utf-8').read() if os.path.isfile(_st(sid, 'taskname')) else '')[:60]}
                    open(os.path.join(_home(), 'tasks.jsonl'), 'a', encoding='utf-8').write(json.dumps(rec) + '\n')
                    lines.append('this task: ~%dk tokens of context growth (tz tasks)' % max(1, (used - s) // 1000))
            except Exception:
                pass
        if claim and feature('autotest'):
            import tzchoice
            pol = tzchoice.get('autotest:' + cwd)  # per folder: a repo's own test script never runs because another repo was approved
            cmd = detect_test_cmd(cwd)
            mark = cmd and cmd + ' ' + hashlib.sha1(b''.join(open(os.path.join(cwd, n), 'rb').read() for n in
                ('package.json', 'Makefile', 'pytest.ini', 'pyproject.toml') if os.path.isfile(os.path.join(cwd, n)))).hexdigest()
            seen = os.path.join(_home(), 'autocmd-' + hashlib.sha1(cwd.encode()).hexdigest()[:12])
            if cmd and pol == 'always' and os.path.isfile(seen) and open(seen, encoding='utf-8').read() != mark:
                lines.append('auto-test not run: the test command changed since you approved it (delete %s to approve the new one)' % seen)
                cmd = None
            elif cmd and (pol is None or not os.path.isfile(seen)):
                os.makedirs(_home(), exist_ok=True)
                open(seen, 'w', encoding='utf-8').write(mark)
            if cmd and pol == 'always':
                _run_test(cwd, cmd, sid)
                lines.append('done claimed without a passing check: running `%s` in the background; result on your next prompt' % cmd)
            elif cmd and pol is None:
                open(_st(sid, 'askauto'), 'w', encoding='utf-8').write(json.dumps({'cwd': cwd, 'cmd': cmd}))
        if lines:
            os.makedirs(_home(), exist_ok=True)
            open(_st(sid, 'pending'), 'a', encoding='utf-8').write('\n'.join(lines) + '\n')
    except Exception:
        pass
    return lines


BULK = re.compile(r'\b(search|scan|grep|find|read|audit|survey|review|summari[sz]e|check)\b[^.\n]{0,40}\b(all|every|each|whole|entire|across|\d{2,} files)\b', re.I)


def prompt(data, used=0):
    """UserPromptSubmit: one or more TOKEN ZOMBIE lines, or ''."""
    from tzlib import feature
    sid, cwd, out = data.get('session_id', 'x'), data.get('cwd') or os.getcwd(), []
    try:
        for n in ('pending',):
            p = _st(sid, n)
            if os.path.isfile(p):
                out += ['TOKEN ZOMBIE ' + l for l in open(p, encoding='utf-8').read().strip().split('\n') if l][:5]
                os.remove(p)
        p = _st(sid, 'autotest')
        if os.path.isfile(p):
            r = json.load(open(p, encoding='utf-8')); os.remove(p)
            out.append('TOKEN ZOMBIE auto-test `%s`: %s%s' % (r['cmd'], 'PASSED' if r['rc'] == 0 else 'FAILED (exit %s)' % r['rc'], '' if r['rc'] == 0 else ' ... ' + r['tail'][-200:].replace('\n', ' ')))
        p = _st(sid, 'askauto')
        if os.path.isfile(p):
            r = json.load(open(p, encoding='utf-8')); os.remove(p)
            import tzchoice
            q = tzchoice.ask('autotest:' + r['cwd'], 'When I claim a task is done in %s without a passing check, may TOKEN ZOMBIE run its test command (`%s`) in the background? This answer covers this folder only.' % (r['cwd'], r['cmd']),
                             ['always run it', 'ask each time', 'never'], 'never', 'Auto-test')
            if q:
                key = 'autotest:' + r['cwd']
                out.append(q.replace('tz choice set %s "<chosen>"' % key, 'tz choice set "%s" always|ask|never' % key))
        if feature('task_report') and used:
            open(_st(sid, 'taskstart'), 'w', encoding='utf-8').write(str(used))
            open(_st(sid, 'taskname'), 'w', encoding='utf-8').write(re.sub(r'\s+', ' ', data.get('prompt') or '')[:60])
        if feature('subagent_hint') and BULK.search(data.get('prompt') or '') and not os.path.isfile(_st(sid, 'hinted')):
            open(_st(sid, 'hinted'), 'w', encoding='utf-8').close()
            out.append('TOKEN ZOMBIE hint: bulk reading/searching in this prompt: hand it to a cheap subagent (Agent, model haiku to search, sonnet to analyse) and keep this chat for wiring and checks.')
    except Exception:
        pass
    return '\n'.join(out)


def tasks():
    try:
        rows = [json.loads(l) for l in open(os.path.join(_home(), 'tasks.jsonl'), encoding='utf-8')][-15:]
        return '\n'.join('%s  ~%dk  %s' % (r['at'], r['tokens'] // 1000, r['task']) for r in rows) or 'no tasks logged yet'
    except Exception:
        return 'no tasks logged yet'


def main(argv):
    if argv[:1] == ['tasks']:
        print(tasks())
    elif argv[:1] == ['check']:
        f, sc = findings(os.getcwd()); print('\n'.join(f) or 'diff check: nothing found'); print('\n'.join(sc))
    else:
        print('usage: tz tasks | tz diffcheck'); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
