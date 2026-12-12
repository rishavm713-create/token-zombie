#!/usr/bin/env python3
"""tz selfupdate on|off|status|run: keep the installed plugin current. On by default (owner decision 2026-12-13).
Once a day at chat start it asks Claude Code, detached, to update this plugin from its GitHub marketplace; the new
version is used after the next restart. Only for a marketplace install: a checkout or local folder is never touched.
Off: `tz selfupdate off` or TZ_SELF_UPDATE=0. Nothing about you is sent; it is a plain download from GitHub."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import json, os, shutil, subprocess, sys, time

NAME = 'token-zombie'
ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
DAY = 86400


def _file(n):
    return os.path.join(os.environ.get('TZ_HOME') or os.path.expanduser('~/.claude/token-zombie'), n)


def installed(root=ROOT):
    """True only for a copy Claude Code downloaded into its plugin cache."""
    cache = os.path.realpath(os.path.expanduser('~/.claude/plugins/cache'))
    return os.path.realpath(root).startswith(cache + os.sep)


def enabled():
    return os.environ.get('TZ_SELF_UPDATE') != '0' and not os.path.exists(_file('selfupdate-off'))


def version(root=ROOT):
    try:
        with open(os.path.join(root, '.claude-plugin', 'plugin.json'), encoding='utf-8') as f:
            return json.load(f)['version']
    except (OSError, ValueError, KeyError):
        return ''


def start(root=ROOT):
    """At most once a day: run the update detached, so chat start never waits. True when started."""
    stamp = _file('selfupdate-at')
    if not (enabled() and installed(root) and shutil.which('claude')):
        return False
    try:
        if time.time() - os.path.getmtime(stamp) < DAY:
            return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(stamp), exist_ok=True)
    open(stamp, 'w', encoding='utf-8').close()
    subprocess.Popen([sys.executable, os.path.realpath(__file__), 'run'], cwd=os.path.expanduser('~'),
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return True


def run():
    claude = shutil.which('claude')
    if not claude:
        return 1
    for args in (['plugin', 'marketplace', 'update', NAME], ['plugin', 'update', NAME + '@' + NAME]):
        try:  # never from a project folder: the home folder is the working directory
            if subprocess.run([claude] + args, cwd=os.path.expanduser('~'), capture_output=True, timeout=180).returncode:
                return 1
        except (OSError, subprocess.SubprocessError):
            return 1
    return 0


def main(argv):
    c = argv[0] if argv else 'status'
    off = _file('selfupdate-off')
    if c == 'off':
        os.makedirs(os.path.dirname(off), exist_ok=True)
        open(off, 'w', encoding='utf-8').close()
    elif c == 'on' and os.path.exists(off):
        os.remove(off)
    elif c == 'run':
        return run() if enabled() else 0
    elif c not in ('on', 'status'):
        print('usage: tz selfupdate on|off|status|run')
        return 2
    print('auto-update: %s; version %s; %s' % ('on' if enabled() else 'off', version(),
                                              'marketplace install' if installed() else 'local folder (never updated automatically)'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
