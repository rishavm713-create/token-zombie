#!/usr/bin/env python3
"""verify(claim, evidence) -> {"ok", "reasons"}: is a "done" claim backed by evidence? Pure, stdlib only, no model call.
evidence keys (all optional, checked when present):
  test: {"cmd", "exit"}        exit must be 0
  no_test_reason: str          accepted instead of test when tests cannot run
  files: [paths]               each must exist (relative to evidence["cwd"] or the current folder)
  stale: int                   ledger proofs out of date; must be 0
  blocks: [{"name", "check": {"cmd","exit"}, "files": [paths]}]   small pieces checked one by one BEFORE the whole-app test
                               (idea from 100x block checks, MIT, credit in NOTICE): every block needs a name, check exit 0, files present
Usage: tzverify.py --json 'CLAIM' '{"test": {"cmd": "...", "exit": 0}}'"""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import json, os, sys


def verify(claim, evidence):
    reasons = []
    if not isinstance(claim, str) or not claim.strip():
        reasons.append('claim is empty')
    if not isinstance(evidence, dict):
        return {'ok': False, 'reasons': reasons + ['evidence must be an object']}
    t = evidence.get('test')
    if t is None and not evidence.get('no_test_reason'):
        reasons.append('no test evidence (add test or no_test_reason)')
    elif t is not None and t.get('exit') != 0:
        reasons.append('tests failed (exit %s): %s' % (t.get('exit'), t.get('cmd', '')))
    base = evidence.get('cwd') or '.'
    for f in evidence.get('files') or []:
        if not os.path.exists(os.path.join(base, f)):
            reasons.append('file missing: %s' % f)
    blocks = evidence.get('blocks')
    if blocks is not None and (not isinstance(blocks, list) or not blocks):
        reasons.append('blocks must be a non-empty list')
    for i, b in enumerate(blocks if isinstance(blocks, list) else []):
        n = b.get('name') if isinstance(b, dict) else None
        if not n:
            reasons.append('block %d has no name' % (i + 1))
            continue
        c = b.get('check')
        if not isinstance(c, dict) or c.get('exit') is None:
            reasons.append('block %s: no check result' % n)
        elif c['exit'] != 0:
            reasons.append('block %s failed (exit %s): %s' % (n, c['exit'], c.get('cmd', '')))
        for f in b.get('files') or []:
            if not os.path.exists(os.path.join(base, f)):
                reasons.append('block %s: file missing: %s' % (n, f))
    if evidence.get('stale'):
        reasons.append('%s stale ledger proof(s)' % evidence['stale'])
    return {'ok': not reasons, 'reasons': reasons}


def main(argv):
    as_json = '--json' in argv
    argv = [a for a in argv if a != '--json']
    if len(argv) != 2:
        print('usage: tzverify.py [--json] CLAIM EVIDENCE_JSON', file=sys.stderr)
        return 2
    try:
        ev = json.loads(argv[1])
    except ValueError as e:
        print('tz verify: evidence is not JSON: %s' % e, file=sys.stderr)
        return 2
    r = verify(argv[0], ev)
    print(json.dumps(r) if as_json else ('OK' if r['ok'] else 'NOT VERIFIED: ' + '; '.join(r['reasons'])))
    return 0 if r['ok'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
