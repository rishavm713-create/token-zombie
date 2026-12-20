#!/bin/bash
# reference retrieval (exact original, symbol, grep context, list, forget) and project memory (dedupe, history, forget, prune)
cd "$(dirname "$0")/.." || exit 1
T=$(mktemp -d); export HOME="$T/home" USERPROFILE="$T/home"; mkdir -p "$HOME/.claude" "$T/proj"
python3 - "$T" <<'PY'
import os, subprocess, sys, time
B = os.path.abspath('bin'); sys.path.insert(0, B); T = sys.argv[1]
import tzout, tzremember as m
P = os.path.join(T, 'proj'); os.chdir(P)
n = 0
def ok(name, cond, extra=''):
    global n
    if not cond:
        print('FAIL', name, extra); print('pass', n, 'fail 1'); sys.exit(1)
    n += 1; print('ok', name)
def tz(*a):
    r = subprocess.run([sys.executable, os.path.join(B, 'tz'), *a], capture_output=True, cwd=P)
    return r.returncode, r.stdout

src = 'x = 1\r\nclass A:\r\n    def go(self):\r\n        return 1\r\n\r\ny = 2\r\nfunction f(a) {\r\n  return a\r\n}\r\nkey = "sk-' + 'abcdefghijklmnopqrstuvwx"\r\n'
rid = tzout.spill(src)
rc, out = tz('recall', rid)
ok('exact original, CRLF kept', out == src.encode() + b'\n', repr(out[:60]))
rc, out = tz('recall', rid, '--symbol', 'go')
ok('symbol: python block only', out.split() == b'3: def go(self): 4: return 1'.split(), out)
rc, out = tz('recall', rid, '--symbol', 'f')
ok('symbol: brace block with closer', b'9: }' in out and b'10:' not in out, out)
rc, out = tz('recall', rid, '--symbol', 'nope')
ok('symbol: miss is said', rc == 1 and b'no definition' in out)
rc, out = tz('recall', rid, '--grep', 'return 1', '--context', '1')
ok('grep context', out.split(b'\n')[0].startswith(b'3:') and b'4:' in out, out)
big = tzout.spill('hit\n' * 500)
rc, out = tz('recall', big, '--grep', 'hit')
ok('grep output bounded', len(out.splitlines()) == 101 and b'400 more' in out)
rc, out = tz('recall', '--list')
ok('list shows ids', rid.encode() in out and big.encode() in out and b'sk-abc' not in out)
rc, out = tz('recall', '--search', 'key')
ok('search redacts secrets', rid.encode() in out and b'sk-abcdef' not in out, out)
if os.name != 'nt':
    ok('owner-only file', os.stat(os.path.join(tzout.RECALL, rid + '.txt')).st_mode & 0o777 == 0o600)
rc, _ = tz('recall', '--forget', '../x')
ok('forget rejects bad id', rc == 2)
rc, _ = tz('recall', '--forget', rid)
ok('forget one', rc == 0 and tz('recall', rid)[0] == 1 and os.path.exists(os.path.join(tzout.RECALL, big + '.txt')))
tz('recall', '--forget', 'all')
ok('forget all', not os.listdir(tzout.RECALL))

a = m.remember('db choice', 'Use sqlite for the ledger, no server', ('storage',), P, type='decision', source='chat 1')
ok('saved with provenance', a['ok'] and m.notes(P)[0]['type'] == 'decision' and m.notes(P)[0]['source'] == 'chat-1')
d = m.remember('other key', 'use  sqlite for the ledger, NO server', root=P)
ok('duplicate stored once', d.get('duplicate_of') == 'db-choice' and len(m.notes(P)) == 1)
b = m.remember('db choice', 'Use postgres for the ledger now', root=P)
n1 = m.notes(P)[0]
ok('change reports old, keeps type', 'sqlite' in b.get('replaced', '') and n1['type'] == 'decision' and 'postgres' in n1['body'])
ok('old version in history', b'sqlite' in tz('note', 'history', 'db choice')[1])
ok('history not searched', not any('sqlite' in h['snippet'] for h in m.recall('sqlite ledger', root=P)))
s = m.remember('ledger db', 'Use postgres for the ledger today', root=P)
ok('overlap flagged', s.get('similar') == ['db-choice'], s)
m.remember('tmp', 'old scratch lesson about retries', root=P, type='lesson')
for x in m.notes(P):
    os.utime(x['path'], (time.time() - 90 * 86400,) * 2)
ok('prune dry run keeps decisions', sorted(m.prune(30, P)) == ['ledger-db', 'tmp'] and len(m.notes(P)) == 3)
rc, out = tz('note', 'prune', '--days', '30', '--yes')
ok('prune applies', rc == 0 and [x['key'] for x in m.notes(P)] == ['db-choice'], out)
ok('pruned note gone from search', not m.recall('scratch retries', root=P))
ok('list', b'db-choice  [decision]' in tz('note', 'list')[1])
rc, _ = tz('note', 'forget', 'db choice')
ok('forget removes note, history, index', rc == 0 and not m.notes(P) and not m.recall('postgres', root=P) and not os.listdir(os.path.join(P, 'handoffs', 'memory', '.history')))
ok('legacy facts still listed', m.fact(P, 'ships on friday') and any('ships on friday' in l for l in m.facts(P)))
print('memory_engine: pass', n, 'fail 0')
PY
rc=$?; rm -rf "$T"; exit $rc
