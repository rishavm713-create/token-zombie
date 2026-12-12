# tz selfupdate: only a marketplace install, once a day, with an off switch.
import os, sys, tempfile

Z = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(Z, 'bin'))
import tzutf8  # noqa: F401
os.environ['TZ_HOME'] = tempfile.mkdtemp()
os.environ.pop('TZ_SELF_UPDATE', None)
import tzselfupdate as U

N = [0, 0]


def ok(name, cond):
    N[0 if cond else 1] += 1
    if not cond:
        print('FAIL: ' + name)


C = os.path.join(os.path.expanduser('~/.claude/plugins/cache'), 'token-zombie', 'token-zombie', '9.9.9')
ok('a checkout is never updated', not U.installed(Z) and not U.start(Z))
ok('plugin cache counts as installed', U.installed(C))
ok('on by default', U.enabled())
U.main(['off'])
ok('off switch', not U.enabled() and not U.start(C))
U.main(['on'])
ok('back on', U.enabled())
print('pass %d fail %d' % tuple(N))
sys.exit(1 if N[1] else 0)
