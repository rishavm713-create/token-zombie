#!/usr/bin/env python3
"""tzupdate: tool version check + safe auto-update (own code, stdlib only; no model call).
Registry catalog/tools.json: per external tool/repo TZ uses or copied from: name, repo, kind (vendored | copied | external | clean-room),
path, pinned version/commit, licence hash, install method, hooks it adds, pinned scan (what hooks/telemetry/network/install scripts it had).
Check: SessionStart starts a detached job at most once a week; offline = silently skipped.
Auto-apply ONLY when: kind vendored, same major version, LICENSE hash unchanged, no new hooks/telemetry/network/install-script findings vs the
pinned scan, tests pass after the update; a rollback copy is made first and restored on any failure. Everything else becomes ONE owner question
(tz choice: update / skip this version / hold) with the reason. Copied code (NOTICE) is never merged: a diff file is written instead.
Scan = own regex diff check (shortcut: SkillSpector --no-llm is not wired; swap in when installed and its output format is verified).
CLI: tz update [status|check|pin [NAME]|apply NAME|log|list]. Tests inject a fake upstream: TZ_UPDATE_FAKE=<dir>/<name>/(.tzver, files)."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import glob, difflib, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = ('.py', '.js', '.ts', '.tsx', '.json', '.sh', '.md', '.toml', '.yml', '.yaml', '.rs', '.go', '.mjs', '.cjs', '')
TEL = re.compile(r'posthog|sentry|mixpanel|segment\.io|amplitude|telemetry|analytics\.', re.I)
NET = re.compile(r'urllib\.request|requests\.(get|post)|http\.client|fetch\(|axios|XMLHttpRequest|\bcurl |\bwget |https?://[a-z0-9.-]+\.[a-z]{2,}/\S*(collect|track|ingest)', re.I)
INST = ('postinstall', 'preinstall', 'install.sh', 'setup.py')


WEEK = 7 * 86400  # tool-version check interval (owner 2026-12-08: weekly, was daily)

def home():
    return os.environ.get('TZ_HOME') or os.path.join(os.path.expanduser('~'), '.claude', 'token-zombie')


def reg_path(root=None):
    return os.path.join(root or ROOT, 'catalog', 'tools.json')


def load(root=None):
    try:
        return json.load(open(reg_path(root), encoding='utf-8'))
    except Exception:
        return {'tools': []}


def save(reg, root=None):
    p = reg_path(root)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(reg, open(p, 'w', encoding='utf-8'), indent=1, sort_keys=True)


def lic_hash(d):
    """sha256 of the first LICENSE/COPYING file in d, whitespace-normalised; '' when none."""
    try:
        for n in sorted(os.listdir(d)):
            if re.match(r'(LICENSE|LICENCE|COPYING)', n, re.I) and os.path.isfile(os.path.join(d, n)):
                t = re.sub(r'\s+', ' ', open(os.path.join(d, n), encoding='utf-8', errors='replace').read()).strip().lower()
                return hashlib.sha256(t.encode()).hexdigest()[:16]
    except Exception:
        pass
    return ''


def scan_tree(d):
    """Sorted findings 'category:relative/path' for hooks, telemetry, network calls, install scripts. Own regex check."""
    out = set()
    for dp, dn, fn in os.walk(d):
        dn[:] = [x for x in dn if x not in ('.git', 'node_modules', 'tests', 'test', '__pycache__')]
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, d)
            if f in INST:
                out.add('install:' + rel)
            if f == 'hooks.json':
                out.add('hooks:' + rel)
            if os.path.splitext(f)[1].lower() not in TEXT or not os.path.isfile(p) or os.path.getsize(p) > 400000 or f.upper().startswith('LICENSE'):
                continue
            try:
                t = open(p, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            if f == 'package.json' and re.search(r'"(post|pre)install"', t):
                out.add('install:' + rel)
            if f.endswith('.md'):
                continue
            if TEL.search(t):
                out.add('telemetry:' + rel)
            if NET.search(t):
                out.add('network:' + rel)
    return sorted(out)


def major(v):
    m = re.match(r'v?(\d+)\.', str(v or '') + '.')
    return int(m.group(1)) if m and re.match(r'v?\d+(\.|$)', str(v or '')) else None


def decide(e, up):
    """-> (verdict, reasons). verdict: current | auto | ask | diff. up = {'version','commit','dir'}."""
    to = up.get('version') or up.get('commit') or ''
    if to and to in (e.get('version'), e.get('commit')):
        return 'current', []
    if e.get('kind') == 'copied':
        return 'diff', ['copied code (NOTICE): never auto-merged; diff offered']
    why = []
    if not e.get('version'):
        why.append('no pinned baseline yet (run: tz update pin %s)' % e['name'])
    elif major(e['version']) is None or major(to) is None:
        why.append('version is not semver, major cannot be compared')
    elif major(e['version']) != major(to):
        why.append('major version change %s -> %s' % (e['version'], to))
    if up.get('dir'):
        h = lic_hash(up['dir'])
        if e.get('license_hash') and h != e['license_hash']:
            why.append('LICENSE changed (hash %s -> %s)' % (e['license_hash'], h or 'missing'))
        new = sorted(set(scan_tree(up['dir'])) - set(e.get('scan') or []))
        if new:
            why.append('new findings vs pinned scan: ' + ', '.join(new[:6]))
    else:
        why.append('upstream files not fetched, scan impossible')
    if e.get('kind') != 'vendored':
        why.append('install method %s is manual (not auto-applied)' % e.get('install', 'external'))
    return ('ask' if why else 'auto'), why


def _log(rec):
    try:
        os.makedirs(home(), exist_ok=True)
        rec['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
        open(os.path.join(home(), 'updates.log'), 'a', encoding='utf-8').write(json.dumps(rec) + '\n')
    except Exception:
        pass


def _copy_over(src, dst):
    """Copy upstream files over files that already exist in dst (shortcut: no new files added, none deleted; widen when a tool is vendored whole)."""
    n = 0
    for dp, dn, fn in os.walk(dst):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), dst)
            s = os.path.join(src, rel)
            if os.path.isfile(s) and not os.path.islink(s) and not os.path.islink(os.path.join(dp, f)):
                shutil.copy2(s, os.path.join(dp, f)); n += 1
    return n


def apply(e, up, root=None, test_cmd=None, tag='auto'):
    """Update e from up['dir'] with a rollback point. Returns (ok, message). Restores the old files when tests fail."""
    root = root or ROOT
    tgt = os.path.join(root, e.get('path') or '_none_')
    if not os.path.isdir(tgt) or not up.get('dir'):
        return False, 'nothing to update here (not vendored or upstream not fetched)'
    rb = os.path.join(home(), 'rollback', '%s-%d' % (e['name'], time.time_ns()))
    os.makedirs(os.path.dirname(rb), exist_ok=True)
    shutil.copytree(tgt, rb)
    frm, to = e.get('version') or e.get('commit') or '?', up.get('version') or up.get('commit') or '?'
    ok, msg = True, 'updated'
    try:
        _copy_over(up['dir'], tgt)
        cmd = test_cmd or e.get('test') or 'claude plugin test . && bash tests/test_barguard.sh'
        r = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, timeout=900)
        ok = r.returncode == 0
        if not ok:
            msg = 'tests failed (exit %d), rolled back' % r.returncode
    except Exception as x:
        ok, msg = False, 'error %s, rolled back' % type(x).__name__
    if not ok:
        shutil.rmtree(tgt, ignore_errors=True)
        shutil.copytree(rb, tgt)
    else:
        e['version'], e['commit'] = up.get('version', ''), up.get('commit', '')
        e['license_hash'] = lic_hash(up['dir']) or e.get('license_hash', '')
        e['scan'] = scan_tree(up['dir'])
    _log({'what': e['name'], 'from': frm, 'to': to, 'licence_unchanged': (lic_hash(up['dir']) == e.get('license_hash') or ok), 'result': msg, 'mode': tag, 'rollback': rb})
    return ok, msg


TMP = 'tzupd-'


def up_fake(e):
    d = os.path.join(os.environ['TZ_UPDATE_FAKE'], e['name'])
    if not os.path.isdir(d):
        return None
    try:
        v = open(os.path.join(d, '.tzver'), encoding='utf-8').read().strip()
    except Exception:
        v = ''
    return {'version': v, 'commit': '', 'dir': d}


def _drop(up):
    """Delete a downloaded clone. Only our own temp folders: a fake upstream or any other path is left alone."""
    d = (up or {}).get('dir') or ''
    if os.path.basename(d).startswith(TMP) and os.path.dirname(d) == tempfile.gettempdir():
        def writable(fn, path, _):  # Windows will not delete read-only Git objects
            try:
                os.chmod(path, 0o700)
                fn(path)
            except OSError:
                pass
        shutil.rmtree(d, onerror=writable)


def _sweep(now):
    """Remove clones a killed job left behind (older than 1 hour, so a running job keeps its own)."""
    for d in glob.glob(os.path.join(tempfile.gettempdir(), TMP + '*')):
        try:
            if now - os.path.getmtime(d) > 3600:
                _drop({'dir': d})
        except OSError:
            pass


def up_real(e):
    """Latest tag via git ls-remote (15 s), shallow clone of it only when it differs from the pin. None offline / on any failure."""
    url = e.get('repo') or ''
    if not url.startswith('https://github.com/') or shutil.which('git') is None:
        return None
    try:
        r = subprocess.run(['git', 'ls-remote', '--tags', '--refs', url], capture_output=True, text=True, timeout=15)
        tags = [x.split('refs/tags/')[1] for x in r.stdout.splitlines() if 'refs/tags/' in x]
        tags = [t for t in tags if re.match(r'v?\d+\.\d+', t)]
        if r.returncode or not tags:
            return None
        tags.sort(key=lambda t: [int(n) for n in re.findall(r'\d+', t)][:4])
        latest = tags[-1]
        if latest in (e.get('version'), e.get('commit')):
            return {'version': latest, 'commit': '', 'dir': None}
        tmp, done = tempfile.mkdtemp(prefix=TMP), False
        try:
            done = subprocess.run(['git', 'clone', '--depth', '1', '--branch', latest, url, tmp], capture_output=True, timeout=90).returncode == 0
        finally:
            if not done:  # failed or timed out: nobody else will remove it
                _drop({'dir': tmp})
        return {'version': latest.lstrip('v') if not e.get('version', '').startswith('v') else latest, 'commit': '', 'dir': tmp} if done else None
    except Exception:
        return None


def upstream(e):
    return up_fake(e) if os.environ.get('TZ_UPDATE_FAKE') else up_real(e)


def _state():
    try:
        return json.load(open(os.path.join(home(), 'update-state.json'), encoding='utf-8'))
    except Exception:
        return {}


def _put(s):
    os.makedirs(home(), exist_ok=True)
    json.dump(s, open(os.path.join(home(), 'update-state.json'), 'w', encoding='utf-8'), indent=1)


def due(now=None):
    return (now or time.time()) - _state().get('checked', 0) > WEEK


def check(root=None, now=None, force=False, test_cmd=None):
    """One pass over the registry. Returns list of (name, verdict, reasons, result). Never raises. Offline: records it and returns []."""
    up = None
    try:
        _sweep(time.time())
        now = now or time.time()
        if not force and not due(now):
            return []
        reg, res, st = load(root), [], _state()
        pend, seen, off = {}, 0, 0
        for e in reg['tools']:
            if not e.get('repo') or e.get('kind') == 'clean-room':
                continue
            _drop(up)  # one clone on disk at a time
            up = upstream(e)
            if up is None:
                off += 1
                continue
            seen += 1
            to = up.get('version') or up.get('commit') or ''
            if to and not e.get('version') and not e.get('commit') and e.get('kind') != 'vendored':
                e['version'] = to  # first sighting of a copied/clean-room source: record it as the baseline, ask nothing; later changes get a diff offer
                _log({'what': e['name'], 'from': '-', 'to': to, 'licence_unchanged': True, 'result': 'baseline recorded'})
                res.append((e['name'], 'baseline', [], to))
                continue
            v, why = decide(e, up)
            from tzlib import feature
            if v == 'auto' and not feature('tool_auto_update'):  # outside code never runs here unless the owner opted in
                v, why = 'ask', ['automatic updates are off: applying runs new outside code']
            out = ''
            if v == 'auto':
                ok, out = apply(e, up, root, test_cmd)
                if not ok:
                    pend[e['name']] = {'to': to, 'why': ['auto update failed: ' + out]}
            elif v in ('ask', 'diff'):
                import tzchoice
                ans = tzchoice.get('update:%s@%s' % (e['name'], to))
                if ans == 'update' and v == 'ask':
                    ok, out = apply(e, up, root, test_cmd, 'owner')
                elif ans in ('skip', 'hold') or (ans and v == 'diff'):
                    out = 'answered: ' + ans
                else:
                    if v == 'diff':
                        out = _write_diff(e, up)
                    pend[e['name']] = {'to': to, 'why': why, 'kind': v, 'diff': out}
                    _log({'what': e['name'], 'from': e.get('version') or e.get('commit') or '?', 'to': to, 'licence_unchanged': not any('LICENSE' in w for w in why), 'result': 'asked: ' + '; '.join(why)[:200]})
            res.append((e['name'], v, why, out))
        if seen or not off:
            st['checked'] = now
        st['pending'], st['offline'], st['last'] = pend, off, {'seen': seen, 'updated': sum(1 for r in res if r[1] == 'auto' and r[3] == 'updated')}
        _put(st)
        if root:
            save(reg, root)
        else:
            save(reg)
        return res
    except Exception:
        return []
    finally:
        _drop(up)


def _write_diff(e, up):
    """Copied code: write a unified diff (our adapted file vs the upstream file) to ~/.claude/token-zombie/updates/; never merges."""
    try:
        d = os.path.join(home(), 'updates')
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, '%s-%s.diff' % (e['name'], up.get('version') or up.get('commit') or 'new'))
        lines = []
        for c in e.get('copied') or []:
            ours, theirs = os.path.join(ROOT, c['ours']), os.path.join(up.get('dir') or '', c['upstream'])
            if os.path.isfile(ours) and os.path.isfile(theirs):
                lines += list(difflib.unified_diff(open(ours, errors='replace', encoding='utf-8').read().splitlines(True), open(theirs, errors='replace', encoding='utf-8').read().splitlines(True), c['ours'], c['upstream']))
        open(p, 'w', encoding='utf-8').write(''.join(lines) or 'no overlapping files to diff\n')
        return p
    except Exception:
        return ''


def ask_line():
    """UserPromptSubmit: the first unanswered pending update as ONE tz-choice instruction; '' when nothing is waiting. Cheap (one small file)."""
    try:
        import tzchoice
        for n, p in (_state().get('pending') or {}).items():
            key = 'update:%s@%s' % (n, p['to'])
            q = tzchoice.ask(key, '%s has version %s upstream. Not auto-applied because: %s.%s Update now?' % (n, p['to'], '; '.join(p['why'])[:300], (' Diff: ' + p['diff']) if p.get('diff') else ''),
                             ['update', 'skip this version', 'hold'], 'hold', 'Tool update')
            if q:
                return q.replace('tz choice set %s "<chosen>"' % key, 'tz choice set %s update|skip|hold' % key)
    except Exception:
        pass
    return ''


def status():
    reg, st = load(), _state()
    pend = st.get('pending') or {}
    age = ('checked %dh ago' % ((time.time() - st['checked']) // 3600)) if st.get('checked') else 'never checked'
    return 'tools: %d tracked, %s%s%s' % (len(reg['tools']), age, (', %d update(s) waiting: %s' % (len(pend), ', '.join(sorted(pend)))) if pend else ', none waiting',
                                           ' (offline for %d)' % st['offline'] if st.get('offline') else '')


def start_job(cwd_unused=None):
    """SessionStart: spawn the daily check detached; cost on the start path is one stat/read of a tiny file."""
    if os.environ.get('TZ_UPDATE_BG') != '0' and due() and time.time() - _state().get('started', 0) > WEEK:
        _put(dict(_state(), started=time.time()))  # stamp first: a job that dies midway must not restart every session
        subprocess.Popen([sys.executable, os.path.abspath(__file__), 'check', '--bg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def pin(name=None):
    """Record the CURRENT vendored state as the baseline: licence hash + scan of third_party path (version stays as given in the registry)."""
    reg = load()
    for e in reg['tools']:
        if name and e['name'] != name:
            continue
        p = os.path.join(ROOT, e.get('path') or '_none_')
        if os.path.isdir(p):
            e['license_hash'] = lic_hash(p) or e.get('license_hash', '')
            e['scan'] = scan_tree(p)
    save(reg)
    return 'pinned licence hash + scan for %s' % (name or 'all vendored tools')


def main(argv):
    c = argv[0] if argv else 'status'
    if c == 'status':
        print(status())
    elif c == 'check':
        r = check(force='--bg' not in argv)
        for n, v, w, o in r:
            print('%s: %s %s %s' % (n, v, '; '.join(w), o))
        print(status())
    elif c == 'pin':
        print(pin(argv[1] if len(argv) > 1 else None))
    elif c == 'apply' and len(argv) > 1:
        reg = load()
        for e in reg['tools']:
            if e['name'] == argv[1]:
                up = upstream(e)
                if not up or not up.get('dir'):
                    print('upstream not reachable'); return 1
                ok, m = apply(e, up, None, None, 'owner'); save(reg); print(m); return 0 if ok else 1
        print('unknown tool'); return 2
    elif c == 'log':
        try:
            print(''.join(open(os.path.join(home(), 'updates.log'), encoding='utf-8').readlines()[-15:]) or 'empty')
        except Exception:
            print('empty')
    elif c == 'list':
        for e in load()['tools']:
            print('%-24s %-10s %-9s %s %s' % (e['name'], e.get('kind'), e.get('version') or e.get('commit') or '-', e.get('license', ''), e.get('repo', '')))
    else:
        print('usage: tz update [status|check|pin [NAME]|apply NAME|log|list]'); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
