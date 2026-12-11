# Deterministic trim + recall check on ONE local fixture (issue #79). No network, no model call.
# Scope: this fixture only. It proves nothing about a general error-retention percentage.
import os, re, subprocess, sys, tempfile
from harness import ok, done, Z

home = tempfile.mkdtemp(prefix='tzlogc-')
env = dict(os.environ, HOME=home, TZ_HOME=home, USERPROFILE=home)

lines = ['============ test session starts ============']
lines += [f'tests/test_mod_{i % 7}.py::test_case_{i} PASSED' for i in range(400)]
lines.insert(120, 'FAILED tests/test_mod_3.py::test_login - AssertionError: expected 200, got 500')
lines.insert(300, 'E   ModuleNotFoundError: No module named "fixture_dep"')
lines += ['=========== 2 failed, 400 passed in 3.2s ===========']
text = '\n'.join(lines) + '\n'

fixture = os.path.join(home, 'fixture.log')
with open(fixture, 'w', encoding='utf-8', newline='') as f:
    f.write(text)

r = subprocess.run([sys.executable, os.path.join(Z, 'bin', 'tzlogc.py'), fixture], env=env,
                   capture_output=True, text=True, encoding='utf-8')
out = r.stdout
ok('fixture is trimmed', len(out) < len(text) * 0.5)
ok('failure line stays visible', 'AssertionError: expected 200, got 500' in out)
ok('error line stays visible', 'ModuleNotFoundError' in out)
ok('summary line stays visible', '2 failed, 400 passed' in out)
m = re.search(r'tz recall ([0-9a-f]+)', out)
ok('recall id is printed', bool(m))

rec = subprocess.run([sys.executable, os.path.join(Z, 'bin', 'tz'), 'recall', m.group(1) if m else 'none'],
                     env=env, capture_output=True, text=True, encoding='utf-8')
ok('recall returns the exact original', rec.stdout.rstrip('\n') == text.rstrip('\n'))
done()
