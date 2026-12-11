#!/usr/bin/env python3
# Token-zombie usage intelligence. Every number is labelled: [actual] from logs / provider rate_limits,
# [est] computed here. 5h/7d appear ONLY when the provider passes rate_limits; weekly/reset absent => omitted, never invented.
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import datetime as dt, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tzlib import cfg

SPAN = {'five_hour': ('5h', 18000), 'seven_day': ('7d', 604800)}


_MEM = {}


def _cache_file():
    return os.path.join(os.environ.get('TZ_STATE') or os.path.expanduser('~/.claude/token-zombie'), 'scancache.json')


def _replies(path):
    """_parse(), but a log that has not changed (same mtime + size) comes from the cache instead of being read again. Same result either way."""
    try:
        st = os.stat(path)
    except OSError:
        return _parse(path)
    sig = [st.st_mtime_ns, st.st_size]
    if not _MEM.get('_loaded'):
        _MEM['_loaded'] = True
        try:
            _MEM.update(json.load(open(_cache_file(), encoding='utf-8')))
        except (OSError, ValueError):
            pass
    hit = _MEM.get(path)
    if isinstance(hit, list) and len(hit) == 2 and hit[0] == sig:
        return {k: v for k, v in hit[1]}
    got = _parse(path)
    if st.st_size > 100000:  # small logs are cheap to read; only cache the big ones
        _MEM[path] = [sig, [[k, v] for k, v in got.items()]]
        _MEM['_dirty'] = True
    return got


def flush_cache(keep_days=3):
    """Write the cache back (only entries for logs touched in the last keep_days); never raises."""
    if not _MEM.get('_dirty'):
        return
    try:
        import time
        lim = time.time() - keep_days * 86400
        out = {k: v for k, v in _MEM.items() if k[:1] == '/' and isinstance(v, list) and v[0][0] / 1e9 >= lim}
        p = _cache_file()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p + '.tmp', 'w', encoding='utf-8').write(json.dumps(out))
        os.replace(p + '.tmp', p)
        _MEM['_dirty'] = False
    except Exception:
        pass


def _parse(path):
    """Replies of one chat log: {reply key: [input, output, cache_read, cache_write, 5m, 1h, thinking, time]}, deduped (fullest count wins)."""
    got = {}
    with open(path, 'rb') as f:
        for n, raw in enumerate(f):
            line = raw.decode('utf-8', 'ignore')
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except Exception:
                continue
            m = d.get('message') or {}
            u = m.get('usage')
            if not isinstance(u, dict):
                continue
            v = [u.get(k) or 0 for k in ('input_tokens', 'output_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens')]
            if m.get('model') == '<synthetic>' and not any(v):  # local error notice, not a reply: must not zero the context
                continue
            cc = u.get('cache_creation')  # 5-minute vs 1-hour cache writes [MEASURED when the host logs the split]
            cc = cc if isinstance(cc, dict) else {}
            v += [cc.get('ephemeral_5m_input_tokens') or 0, cc.get('ephemeral_1h_input_tokens') or 0]
            # thinking tokens are inside output_tokens; chars/4 is an EST of their share
            v.append(sum(len(b.get('thinking') or '') // 4 for b in (m.get('content') or [])
                         if isinstance(b, dict) and b.get('type') == 'thinking'))
            key = m.get('id') or d.get('uuid') or n
            old = got.get(key)
            if old is None:
                got[key] = v + [_ts(d.get('timestamp'))]
                continue
            # one API reply is logged in several lines and output grows while streaming: keep the fullest count (ccusage rule)
            think = max(old[6], v[6])
            if sum(v[:4]) > sum(old[:4]):
                old[:6] = v[:6]
            old[6] = think
    return got


def totals(path, prior=None, since=None):
    """Sum real usage from a chat log: dict in/out/cache_read/cache_write/last_ctx/turns + first/last timestamps + ctx points.
    prior {message id: counts} = replies already summed by an earlier scan: only their growth is added (and it is updated)."""
    t = dict(inp=0, out=0, cr=0, cw=0, last=0, turns=0, t0=None, t1=None, pts=[], ents=[], w5=0, w1h=0, think=0)
    if not path or not os.path.isfile(path):
        return t
    got = _replies(path) if prior is None else _parse(path)
    for key, v in got.items():
        ts = v[7]
        if since and ts and ts < since:
            continue  # reply older than the window
        seen = prior.get(key) if prior is not None else None
        if seen and sum(v[:4]) <= sum(seen[:4]):
            continue
        for k, x, y in zip(('inp', 'out', 'cr', 'cw', 'w5', 'w1h', 'think'), v, seen or [0] * 7):
            t[k] += max(0, x - y)
        t['turns'] += 0 if seen else 1
        t['last'] = v[0] + v[2] + v[3]
        if prior is not None:
            prior[key] = v[:7]
        if ts:
            t['t0'] = t['t0'] or ts
            t['t1'] = ts
            t['pts'].append((ts, t['last']))
            t['ents'].append((ts, sum(v[:4]) - sum((seen or [0] * 4)[:4])))
    return t


def usable(ctx, win):
    """(usable window, pct) the ccstatusline way [est]: Claude Code auto-compacts near 80% of the window, so % of that is
    what is really left. CLAUDE_AUTOCOMPACT_PCT_OVERRIDE can only lower the 80. Rebuilt from ccstatusline (MIT) behaviour."""
    frac = 0.8
    try:
        o = float(os.environ.get('CLAUDE_AUTOCOMPACT_PCT_OVERRIDE', ''))
        if 0 < o / 100 < frac:
            frac = o / 100
    except ValueError:
        pass
    u = int(win * frac)
    return u, (min(100.0, round(ctx * 100.0 / u, 1)) if u else 0.0)


def hit_rate(cr, cw):
    """Cache hit rate [actual counts] = cache reads / (reads + writes); None when there is no cache traffic."""
    return round(cr * 100.0 / (cr + cw), 1) if (cr + cw) else None


def blocks(ents, now=None, hours=5):
    """5-hour billing blocks rebuilt from ccusage (MIT) behaviour [est: the provider's real window may differ].
    ents = [(epoch, tokens)]. A block starts at the first entry floored to the hour and ends +hours; a new block starts when
    an entry falls after the end or more than `hours` after the previous entry (a gap block is put between)."""
    H = hours * 3600
    out = []
    for ts, tok in sorted(ents):
        b = out[-1] if out and not out[-1]['gap'] else None
        if b is None or ts - b['start'] > H or ts - b['last'] > H:
            if b is not None and ts - b['last'] > H:
                out.append(dict(start=b['last'], end=ts, gap=True, tokens=0, first=b['last'], last=b['last']))
            st = ts - ts % 3600
            b = dict(start=st, end=st + H, gap=False, tokens=0, first=ts, last=ts)
            out.append(b)
        b['tokens'] += tok
        b['last'] = ts
    now = now or dt.datetime.now().timestamp()
    for b in out:
        b['active'] = (not b['gap']) and now - b['last'] < H and now < b['end']
        mins = (b['last'] - b['first']) / 60.0
        b['burn'] = b['tokens'] / mins if mins > 0 else 0.0
        b['projected'] = int(b['tokens'] + b['burn'] * max(0.0, (b['end'] - now) / 60.0)) if b['active'] else b['tokens']
    return out


def acct_state(models):
    """Accounting label for a list of model names [MEASURED counts]: Ledger = no model recorded (tokens only), Priced = every reply has a known list price, Mixed = some, Unpriced = none."""
    ms = [m for m in models if m]
    if not ms:
        return 'Ledger'
    k = sum(1 for m in ms if any(f in m.lower() for f in ('opus', 'sonnet', 'haiku')))
    return 'Priced' if k == len(ms) else ('Mixed' if k else 'Unpriced')


def totals_inc(path, state_file):
    """Incremental scan: only bytes after the saved offset, and only up to the last complete line (an unfinished line is left for next time).
    Returns the same dict as totals(); offset + running totals live in state_file. Falls back to a full scan if the log shrank."""
    try:
        st = json.load(open(state_file, encoding='utf-8'))
    except Exception:
        st = {}
    try:
        size = os.path.getsize(path)
    except OSError:
        return totals(path)
    if st.get('off', 0) > size or 't' not in st:
        st = {'off': 0, 't': None}
    base = st.get('t') or dict(inp=0, out=0, cr=0, cw=0, last=0, turns=0, t0=None, t1=None, pts=[], w5=0, w1h=0, think=0)
    with open(path, 'rb') as f:
        f.seek(st['off']); chunk = f.read()
    end = chunk.rfind(b'\n') + 1
    if end:
        import tempfile
        with tempfile.NamedTemporaryFile('wb', delete=False) as tmp:
            tmp.write(chunk[:end])
        try:
            ids = st.get('ids') or {}
            d = totals(tmp.name, ids)
        finally:
            os.unlink(tmp.name)
        for k in ('inp', 'out', 'cr', 'cw', 'turns', 'w5', 'w1h', 'think'):
            base[k] += d[k]
        base['last'] = d['last'] or base['last']
        base['t0'] = base['t0'] or d['t0']; base['t1'] = d['t1'] or base['t1']
        base['pts'] = (base['pts'] + d['pts'])[-200:]
        try:
            os.makedirs(os.path.dirname(state_file), exist_ok=True)
            json.dump(dict(off=st['off'] + end, t=base, ids=dict(list(ids.items())[-20:])), open(state_file, 'w', encoding='utf-8'))  # a reply's lines are adjacent
        except OSError:
            pass
    return base


def _ts(v):
    try:
        return dt.datetime.fromisoformat(str(v).replace('Z', '+00:00')).timestamp()
    except Exception:
        return None


def burn(t, window=None):
    """(context tokens per minute, minutes until the context window is full) from the last <=10 min of log. None if unknowable. [est]"""
    window = window or cfg('ctx_window')
    pts = t['pts']
    if len(pts) < 2:
        return None, None
    end = pts[-1][0]
    rec = [p for p in pts if end - p[0] <= 600] or pts[-2:]
    dtm = (rec[-1][0] - rec[0][0]) / 60
    if dtm < 0.5 or rec[-1][1] <= rec[0][1]:
        return None, None
    rate = (rec[-1][1] - rec[0][1]) / dtm
    return rate, max(0, (window - t['last']) / rate)


def _when(ts, now):
    d = dt.datetime.fromtimestamp(ts)
    return d.strftime('%H:%M' if d.date() == now.date() else '%a %H:%M')


def limits(rl, now=None):
    """List of provider windows present in rl: {name,pct,reset,full}. Absent windows are not listed. [actual]; full is [est]."""
    now = now or dt.datetime.now()
    out = []
    for k, v in (rl or {}).items():
        if not isinstance(v, dict) or 'used_percentage' not in v:
            continue
        name, span = SPAN.get(k, (k, 0))
        u = v.get('used_percentage') or 0
        r = v.get('resets_at')
        try:
            rt = (r / 1000 if r > 1e12 else r) if isinstance(r, (int, float)) else _ts(r)
        except Exception:
            rt = None
        full = None
        if span and rt and 0 < u < 100:
            el = span - (rt - now.timestamp())
            if span * 0.05 <= el <= span:  # too early / inconsistent window => no forecast
                f = now.timestamp() + (100 - u) * el / u
                full = f if f < rt else None
        out.append(dict(name=name, pct=int(u), reset=_when(rt, now) if rt else '', full=_when(full, now) if full else ''))
    return out


def state(ctx_pct, lims):
    """ok | warn | stop from context % and plan %. Plan thresholds from config plan_warn/plan_stop."""
    plan = max([l['pct'] for l in lims] or [0])
    if plan >= cfg('plan_stop') or ctx_pct >= 95:
        return 'stop'
    return 'warn' if plan >= cfg('plan_warn') or ctx_pct >= 80 else 'ok'


def level(ctx_pct, lims):
    """NORMAL | ELEVATED | APPROACHING LIMIT | CRITICAL | EXHAUSTED from context % and provider plan % (plan % only if provided)."""
    plan = max([l['pct'] for l in lims] or [0])
    top = max(plan, ctx_pct)
    if plan >= 100 or ctx_pct >= 100:
        return 'EXHAUSTED'
    if plan >= cfg('plan_stop') or ctx_pct >= 95:
        return 'CRITICAL'
    if plan >= cfg('plan_warn') or ctx_pct >= 85:
        return 'APPROACHING LIMIT'
    return 'ELEVATED' if top >= 60 else 'NORMAL'


LEVEL_ACT = {'NORMAL': '', 'ELEVATED': 'skip optional research and background agents', 'APPROACHING LIMIT': 'finish the active task only; checkpoint (tz checkpoint)',
             'CRITICAL': 'tz handoff now, continue in a fresh session', 'EXHAUSTED': 'save progress; resume when capacity returns (tz resume). tz cannot bypass provider limits'}


def find_transcript(cwd):
    base = os.path.expanduser('~/.claude/projects')
    enc = ''.join(c if c.isalnum() else '-' for c in cwd)
    fs = glob.glob(os.path.join(base, enc, '*.jsonl')) or glob.glob(os.path.join(base, '*', '*.jsonl'))
    return max(fs, key=os.path.getmtime) if fs else None


def report(path, rl=None, now=None):
    """(text, info dict). Plain lines, each labelled."""
    t = totals(path)
    win = cfg('ctx_window')
    pct = t['last'] * 100 // win if win else 0
    lims = limits(rl, now)
    rate, mins = burn(t)
    st = state(pct, lims)
    L = []
    if not t['turns']:
        L.append('usage [actual]: no token usage found in the chat log' if path else 'usage: no chat log found (pass --transcript)')
    else:
        L.append(f"context [actual] {t['last'] // 1000}k tokens = {pct}% of {win // 1000}k window [est: window size is a setting, ctx_window]")
        uw, up = usable(t['last'], win)
        L.append(f"usable context [est] {up}% of {uw // 1000}k (auto-compact point ~80% of window)")
        hr = hit_rate(t['cr'], t['cw'])
        if hr is not None:
            L.append(f"cache hit [actual] {hr}% = cache_read / (cache_read + cache_write)")
        L.append(f"tokens [actual] input {t['inp']} output {t['out']} cache_read {t['cr']} cache_write {t['cw']} ({t['turns']} replies)")
        L.append(f"burn [est] ~{int(rate)} ctx tokens/min, window full in ~{int(mins)} min" if rate else 'burn [est]: not enough timed replies to forecast')
    for l in lims:
        L.append(f"{l['name']} [actual] {l['pct']}%" + (f" resets {l['reset']}" if l['reset'] else '') + (f", at this pace full ~{l['full']} [est]" if l['full'] else ''))
    if not lims:
        act = [b for b in blocks(t['ents'], now) if b['active']]
        if act:
            b = act[-1]
            L.append(f"5h block [est from this log only] {b['tokens'] // 1000}k tokens since {dt.datetime.fromtimestamp(b['start']).strftime('%H:%M')}, ~{int(b['burn'])}/min, projected {b['projected'] // 1000}k by {dt.datetime.fromtimestamp(b['end']).strftime('%H:%M')}")
        L.append('5h/7d: not provided by this Claude Code build or login; not shown (never guessed)')
    lv = level(pct, lims)
    L.append(f'level: {lv}' + (f' - {LEVEL_ACT[lv]}' if LEVEL_ACT[lv] else ''))
    L.append(f'state: {st.upper()}' + (' - write handoff, continue in a fresh chat' if st != 'ok' else ''))
    return '\n'.join(L), dict(state=st, ctx_pct=pct, rate=rate, mins=mins, limits=lims, totals={k: v for k, v in t.items() if k not in ('pts', 'ents')})


def carry(root, since):
    """[EST] Extra saving the ledger misses: a cut (or hook overhead) stays in the chat, so every LATER reply of that chat re-sends
    it (cache read, counted raw like USED). carry = sum(+-tok x later replies in the same chat); overhead counts negative.
    Later replies are MEASURED from the log; the ledger books each cut once, this adds the repeats."""
    try:
        led = json.load(open(os.path.expanduser('~/.claude/token-zombie/ledger.json'), encoding='utf-8'))
    except (OSError, ValueError):
        return 0
    cache, tot = {}, 0
    for e in led if isinstance(led, list) else []:
        if not isinstance(e, dict) or e.get('basis') != 'measured' or not isinstance(e.get('t'), (int, float)) or e['t'] < since:
            continue
        sid = e.get('s')
        if not sid or not isinstance(e.get('tok'), (int, float)):
            continue
        if sid not in cache:
            hit = glob.glob(os.path.join(root, '*', str(sid) + '.jsonl'))
            cache[sid] = [ts for ts, _ in totals(hit[0])['pts']] if hit else []
        later = sum(1 for ts in cache[sid] if ts > e['t'])
        sign = -1 if str(e.get('kind', '')).startswith('overhead') else 1
        tot += sign * e['tok'] * later
    return int(tot)


TE_TOK = 12  # [EST assumption, conservative] this host lists deferred tools by name only (~12 tok each), not full schemas; raise if measured


def economizer(per, home=None):
    """[EST] Token Economizer leaves unused tools out of a repo's sessions (notices.json 'untool'); each reply would have carried
    their schemas. saving = left-out tools x TE_TOK x replies in that project (matched by folder name). 0 if TE is not installed."""
    base = os.path.join(home or os.path.expanduser('~/.tokeneconomizer'), 'repos')
    tot = 0
    for d in glob.glob(os.path.join(base, '*', '*', 'notices.json')):
        try:
            n = len([x for x in str(json.load(open(d, encoding='utf-8')).get('untool') or '').split(',') if x.strip()])
        except (OSError, ValueError, AttributeError):
            continue
        label = ''.join(c for c in os.path.basename(os.path.dirname(os.path.dirname(d))).rsplit('-', 1)[0].lower() if c.isalnum())
        for pd, turns in per.items():
            if label and ''.join(c for c in pd.lower() if c.isalnum()).endswith(label):
                tot += n * TE_TOK * turns
    return int(tot)


EST_KINDS = ('block-reuse', 'ctx-spill', 'sym-body', 'repomix-pack', 'map-ponytail', 'map-graph')  # [EST] ledger kinds written by tz block run, ctx and sym


def est_kinds(since):
    """{kind: tokens} of the [EST] savings written by the optional tools in the window."""
    out = dict.fromkeys(EST_KINDS, 0)
    try:
        led = json.load(open(os.path.expanduser('~/.claude/token-zombie/ledger.json'), encoding='utf-8'))
    except (OSError, ValueError):
        return out
    for e in led if isinstance(led, list) else []:
        if isinstance(e, dict) and e.get('kind') in out and isinstance(e.get('t'), (int, float)) and e['t'] >= since:
            out[e['kind']] += int(e.get('tok', 0))
    return out


def headroom(since, home=None):
    """Tokens Headroom's proxy says it saved (its own ledger ~/.headroom/savings_events.jsonl, v2: ts, saved, source). 0 if the proxy was never used.
    Counted as Headroom reports it [its own figure, not re-measured here]."""
    import datetime
    p = os.path.join(home or os.path.expanduser('~'), '.headroom', 'savings_events.jsonl')
    tot = 0
    try:
        for line in open(p, encoding='utf-8', errors='ignore'):
            try:
                e = json.loads(line)
                t = datetime.datetime.fromisoformat(str(e['ts']).replace('Z', '+00:00')).timestamp()
                if t >= since and isinstance(e.get('saved'), (int, float)) and e.get('saved') > 0:
                    tot += int(e['saved'])
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    except OSError:
        pass
    return tot


def record(root=None, now=None, hours=24, out=None):
    """MEASURED tokens used in the last `hours` across every chat log: real input/output/cache_read/cache_write per reply
    (message.usage), deduped per reply id. Writes ~/.claude/token-zombie/usage.json for the panel; returns the dict."""
    import time
    now = now or time.time()
    since = now - hours * 3600
    root = root or os.path.expanduser('~/.claude/projects')
    r = dict(ts=now, hours=hours, inp=0, out=0, cr=0, cw=0, turns=0, basis='measured', carry=0)
    per = {}  # replies per project folder, for the Token Economizer estimate
    for p in glob.glob(os.path.join(root, '**', '*.jsonl'), recursive=True):
        try:
            if os.path.getmtime(p) < since:
                continue
        except OSError:
            continue
        t = totals(p, since=since)
        for k, k2 in (('inp', 'inp'), ('out', 'out'), ('cr', 'cr'), ('cw', 'cw'), ('turns', 'turns')):
            r[k] += t[k2]
        pd = os.path.basename(os.path.dirname(p))
        per[pd] = per.get(pd, 0) + t['turns']
    parts = {'repeat': carry(root, since), 'economizer': economizer(per), 'headroom': headroom(since), **est_kinds(since)}
    r['parts'] = parts  # every source of saving [EST], one total: panel adds r['carry']
    r['carry'] = sum(parts.values())
    flush_cache()
    out = out or os.path.expanduser('~/.claude/token-zombie/usage.json')
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp = out + '.tmp'
        open(tmp, 'w', encoding='utf-8').write(json.dumps(r))
        os.replace(tmp, out)
    except OSError:
        pass
    return r


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(prog='tz status|forecast')
    ap.add_argument('cmd', nargs='?', default='status', choices=['status', 'forecast', 'record'])
    ap.add_argument('--transcript')
    ap.add_argument('--cwd', default=os.getcwd())
    ap.add_argument('--rate-limits', help='JSON like {"five_hour":{"used_percentage":40,"resets_at":...}}')
    a = ap.parse_args(argv)
    try:
        rl = json.loads(a.rate_limits) if a.rate_limits else None
    except ValueError:
        print('tz: --rate-limits is not valid JSON', file=sys.stderr)
        return 2
    if a.cmd == 'record':
        r = record()
        print(f"24h MEASURED: input {r['inp']} output {r['out']} cache_read {r['cr']} cache_write {r['cw']} ({r['turns']} replies)")
        return 0
    path = a.transcript or find_transcript(os.path.abspath(a.cwd))
    text, info = report(path, rl)
    if a.cmd == 'forecast':
        text = '\n'.join(l for l in text.splitlines() if l.startswith(('burn', '5h', '7d', 'state')) or 'at this pace' in l)
    print(text)
    return 0 if info['state'] != 'stop' else 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
