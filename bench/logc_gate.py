#!/usr/bin/env python3
"""Reproducible performance check for the tzlogc.is_error() keyword gate.

The gate (bin/tzlogc.py: a line with no _ERR_KEYS word and not starting with
'e'/'E' skips the slow _PASS/_ERR regexes) must be faster than the ungated
reference AND must never change the classification. This script proves both
on one machine with a deterministic fixture set:

1. correctness first: every line is classified by BOTH paths and the results
   must be identical before any timing is compared;
2. warm-up trials, then N timed trials per path over the whole corpus;
3. median, min, max and P90 per path, plus the median speedup.

Local only: no network, no model calls, no external services. Scope: this
measures is_error() line classification on this corpus — it is NOT a
product-level benchmark (see bench/run.py for that).

Usage:
  python3 bench/logc_gate.py [--lines N] [--trials N] [--warmup N]
"""
import argparse
import importlib.util
import os
import random
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, 'bin')
sys.path.insert(0, BIN)  # tzlogc imports tzutf8 from its own dir

spec = importlib.util.spec_from_file_location('tzlogc_t', os.path.join(BIN, 'tzlogc.py'))
tzlogc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tzlogc)


def slow(line):
    """is_error without the keyword gate — the reference (same as tests/v21/test_logc_gate.py)."""
    if tzlogc._PY_PROGRESS_FAIL.match(line) and line.strip():
        return True
    if tzlogc._PASS.search(line):
        return False
    if tzlogc._COMPILER.match(line):
        line = tzlogc._FLAG.sub('', line)
    return bool(tzlogc._ERR.search(line))


HITS = ['AssertionError: x', 'FAILED test_a', 'fatal: no repo', 'CRITICAL disk', 'Exception in thread',
        'Traceback (most', 'panic: nil', 'Permission denied', 'Timed out after 5s', 'timeout',
        'segfault at 0', 'Segmentation fault', 'abort()', 'Killed', 'Connection refused',
        'Unhandled rejection', 'undefined reference to foo', 'core dumped', 'not found: x',
        'cannot open', "can't read", 'could not resolve', 'npm ERR! code', 'ENOENT: no such',
        'EACCES', 'EPERM', 'EADDRINUSE', 'ECONNRESET', 'EMFILE', 'not ok 3 - x', '  ✕ adds',
        '✖ bad', '✗ x', '✘ y', '● Suite', 'E   assert 1', '*** Error', 'FAIL src/x.test.js',
        'Build FAILED.', 'ERROR: x', 'eRrOr mixed case', 'ſtrange erroR']

QUIET = ['test_a PASSED', 'Compiling foo v1', 'Downloading x', '  at main (index.js:3:1)', 'hello world',
         '12 passed', 'INFO starting', 'tests/test_x.py::test_y PASSED [ 50%]', 'gcc -Werror -c x.c',
         '✓ works', 'all good here', '   ', '']

SAFE_WORDS = ('process', 'download', 'package', 'module', 'thread', 'worker', 'cache',
              'render', 'buffer', 'channel', 'stream', 'format', 'normal', 'compiled', 'linked',
              'parsed', 'loaded', 'merged', 'sorted', 'returns', 'value', 'item')
# Substrings that pass the gate (are keys) but do not make _ERR match on their own.
TRIGGER_WORDS = ('out', 'found', 'cannot', 'access', 'denied', 'faulty', 'could')


def seeded_line(rng, trigger, n):
    """A noisy line that does not match _ERR. trigger=False: no _ERR_KEYS
    substring, not starting with 'e'/'E' (gate skips the regexes = fast path).
    trigger=True: contains one gate key word, so the full regexes run (slow path)."""
    prefix = rng.choice(SAFE_WORDS)
    parts = [prefix]
    length = len(prefix)
    while length < n:
        w = rng.choice(SAFE_WORDS)
        if trigger and rng.random() < 0.5:
            w += rng.choice(TRIGGER_WORDS) + rng.choice(' .,;')
        parts.append(w)
        length += len(w) + 1
    line = ' '.join(parts) + ' ' + str(rng.randint(0, 10**6))
    if trigger:
        line += ' without ' + rng.choice(TRIGGER_WORDS) + ' issues'
    return line


def corpus(n_lines, seed=20261209):
    """Realistic log mix: most lines are short and carry no gate key (where the
    fast path wins), some trigger the full regexes, some are real failures."""
    rng = random.Random(seed)
    lines = []
    for _ in range(n_lines // 20):  # ~10% real-ish error and quiet lines
        lines.append(rng.choice(HITS))
        lines.append(rng.choice(QUIET))
    while len(lines) < n_lines:
        r = rng.random()
        if r < 0.35:
            lines.append(seeded_line(rng, trigger=False, n=rng.randint(8, 120)))    # gate skips regexes
        elif r < 0.60:
            lines.append(seeded_line(rng, trigger=False, n=rng.randint(500, 4000)))  # gate skips regexes
        elif r < 0.75:
            lines.append(seeded_line(rng, trigger=True, n=rng.randint(8, 120)))      # full regex path
        elif r < 0.90:
            lines.append(seeded_line(rng, trigger=True, n=rng.randint(500, 4000)))   # full regex path
        else:
            lines.append('e' + seeded_line(rng, trigger=False, n=rng.randint(8, 120))[1:])  # 'e'-first: no gate skip
    return lines


def time_path(fn, lines, trials, warmup):
    for _ in range(warmup):
        for line in lines:
            fn(line)
    samples = []
    for _ in range(trials):
        t0 = time.perf_counter()
        for line in lines:
            fn(line)
        samples.append(time.perf_counter() - t0)
    return samples


def p90(xs):
    return sorted(xs)[round(0.90 * (len(xs) - 1))]  # nearest rank, as in bench/run.py


def main(argv=None):
    ap = argparse.ArgumentParser(description='Reproducible perf check for the tzlogc keyword gate')
    ap.add_argument('--lines', type=int, default=3000, help='corpus size (default 3000)')
    ap.add_argument('--trials', type=int, default=10, help='timed trials per path (default 10)')
    ap.add_argument('--warmup', type=int, default=2, help='warm-up passes per path (default 2)')
    a = ap.parse_args(argv)

    lines = corpus(a.lines)
    print(f'corpus: {len(lines)} lines '
          f'({sum(1 for l in lines if l and any(k in l.casefold() for k in tzlogc._ERR_KEYS))} with a gate key, '
          f'{sum(1 for l in lines if l.casefold().lstrip()[:1] == "e")} e-first)')

    # 1. correctness before timing
    mismatches = [i for i, line in enumerate(lines) if tzlogc.is_error(line) != slow(line)]
    if mismatches:
        for i in mismatches[:5]:
            print(f'gate disagrees with reference on line {i}: {lines[i][:120]!r}')
        print(f'FAIL: {len(mismatches)}/{len(lines)} lines classified differently')
        return 1
    print(f'gate agreement: all {len(lines)} lines classified identically by gated and reference paths (checked before timing)')

    # 2. timing
    gated = time_path(tzlogc.is_error, lines, a.trials, a.warmup)
    ref = time_path(slow, lines, a.trials, a.warmup)
    gm, rm = statistics.median(gated), statistics.median(ref)
    print(f'gated    : median {gm:.4f}s per corpus pass (min {min(gated):.4f}, max {max(gated):.4f}, p90 {p90(gated):.4f})')
    print(f'reference: median {rm:.4f}s per corpus pass (min {min(ref):.4f}, max {max(ref):.4f}, p90 {p90(ref):.4f})')
    print(f'median speedup: {rm / gm:.2f}x' if gm else 'median speedup: n/a (gated time too small to measure)')
    print('machine: %s | python %s | scope: is_error() line classification only, not the whole product'
          % (sys.platform, sys.version.split()[0]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
