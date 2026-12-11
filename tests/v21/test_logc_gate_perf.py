# tzlogc keyword-gate perf check runs end to end (small corpus, few trials):
# classifications must be identical before timing, and both medians are reported.
import os, subprocess, sys
from harness import ok, done, Z

r = subprocess.run(
    [sys.executable, os.path.join(Z, 'bench', 'logc_gate.py'), '--lines', '1500', '--trials', '3', '--warmup', '1'],
    capture_output=True, text=True, timeout=120)
out = r.stdout + r.stderr
ok('gate perf check exits 0', r.returncode == 0)
ok('classifications identical before timing', 'classified identically' in out)
ok('reports gated median', 'gated    : median' in out)
ok('reports reference median', 'reference: median' in out)
ok('reports median speedup', 'median speedup:' in out)
ok('states scope (not product-level)', 'scope: is_error() line classification only' in out)
done()
