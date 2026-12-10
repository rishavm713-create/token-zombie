# Codex rules-only compatibility smoke test: temp HOME and workspace, no model, API, credentials or network calls.
# Proves: `tz adapters --rules codex` writes the documented AGENTS.md text into the workspace and ~/.codex, the
# skill folder installs at ~/.codex/skills/token-zombie/SKILL.md, and the adapter declares hooks/statusline
# False. The generated rules stop before "What runs by itself", so they do not claim Codex hook/statusline support.
# Not proven here: that a live Codex session loads these files or follows the rules. That stays UNTESTED and needs a
# real `codex` run; TZ installs no Codex hooks or statusline.
import json, os, shutil, subprocess, sys, tempfile
from harness import ok, done, Z

HOME = tempfile.mkdtemp(prefix='tz-codex-home-')
WORK = tempfile.mkdtemp(prefix='tz-codex-work-')
TZ = os.path.join(Z, 'bin', 'tz')
SKILL = os.path.join(Z, 'skills', 'token-zombie')
REPO_RULES = os.path.join(Z, 'AGENTS.md')
BEFORE = open(REPO_RULES, 'rb').read()


def run(*args):
    env = dict(os.environ, HOME=HOME, USERPROFILE=HOME, TZ_UPDATE_BG='0', TZ_DEDUPE='0')
    env.pop('CODEX_HOME', None)  # never read a real Codex home
    return subprocess.run([sys.executable, TZ, *args], cwd=WORK, env=env, capture_output=True,
                          text=True, encoding='utf-8', errors='replace', timeout=60)


def text(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


try:
    r = run('adapters', '--json')
    try:
        entries = {x['name']: x for x in json.loads(r.stdout)}
    except (ValueError, TypeError, KeyError):
        entries = {}
    cx = entries.get('codex') or {}
    caps = cx.get('capabilities') or {}
    ok('adapters --json exits 0 and lists codex', r.returncode == 0 and 'codex' in entries)
    ok('codex declares AGENTS.md as its rules file', cx.get('rules_file') == 'AGENTS.md')
    ok('codex capability hooks is False', caps.get('hooks') is False)
    ok('codex capability statusline is False', caps.get('statusline') is False)
    ok('codex note states no tz hooks/statusline', 'No tz hooks/statusline' in (cx.get('note') or ''))

    proj = os.path.join(WORK, 'AGENTS.md')
    r = run('adapters', '--rules', 'codex', '--out', proj)
    ok('rules command writes the project AGENTS.md', r.returncode == 0 and 'wrote rules for codex (AGENTS.md)' in r.stdout)
    ok('project AGENTS.md exists and is not empty', os.path.isfile(proj) and os.path.getsize(proj) > 1000)
    rules = text(proj) if os.path.isfile(proj) else ''
    ok('rules start with the Token Zombie heading', rules.startswith('# Token Zombie'))
    heads = ('## 1. Task limit, not number limit', '## 2. Handoffs that stay small',
             '## 3. Cheapest capable model, short-lived agents', '## 4. Skills and plugins: off until needed',
             '## 5. Every-turn habits')
    ok('rules carry sections 1-5', all(h in rules for h in heads))
    ok('rules carry the core TOKEN ZOMBIE guidance', all(s in rules for s in (
        'One task per chat', 'HANDOFF.md', 'Cheapest model that meets the quality bar',
        'Every model call re-sends the whole chat')))
    ok('rules omit the hooks/statusline section', '## What runs by itself' not in rules)

    glob = os.path.join(HOME, '.codex', 'AGENTS.md')
    os.makedirs(os.path.dirname(glob), exist_ok=True)
    r = run('adapters', '--rules', 'codex', '--out', glob)
    ok('global ~/.codex/AGENTS.md is written in the temp home', r.returncode == 0 and os.path.isfile(glob) and text(glob) == rules)

    dest = os.path.join(HOME, '.codex', 'skills', 'token-zombie')
    shutil.copytree(SKILL, dest)
    skill = os.path.join(dest, 'SKILL.md')
    s = text(skill) if os.path.isfile(skill) else ''
    ok('skill installs at ~/.codex/skills/token-zombie/SKILL.md', os.path.isfile(skill))
    ok('SKILL.md keeps its name frontmatter and guidance', s.startswith('---\nname: token-zombie\n') and 'One task per chat' in s)
    ok('temp run leaves the repo AGENTS.md untouched', open(REPO_RULES, 'rb').read() == BEFORE)
finally:
    shutil.rmtree(HOME, ignore_errors=True)
    shutil.rmtree(WORK, ignore_errors=True)
done()
