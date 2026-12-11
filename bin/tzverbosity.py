#!/usr/bin/env python3
"""tz verbosity [apply|off]: learn how long replies should be from your own chat logs (idea: Headroom's output shaper; code is ours).
Signals [MEASURED from logs]: median words per assistant reply, and how often you cut a reply off ("[Request interrupted"). Level 'brief'
when replies are long or you interrupt a lot; then session start adds ONE line with a word cap. `apply` writes verbosity.json (read by tz-start),
`off` removes it. Never reads outside ~/.claude/projects; never sends anything anywhere."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import glob, json, os, statistics, sys, time

LONG_MEDIAN = 120   # words: a median reply longer than this is long
INTERRUPTS = 3      # cut-offs in the window that mean "too long"
CAP = 150           # words per reply asked for at level brief


def _state():
    return os.path.join(os.environ.get('TZ_STATE') or os.path.expanduser('~/.claude/token-zombie'), 'verbosity.json')


def scan(root=None, days=3, files=15):
    root = root or os.path.expanduser('~/.claude/projects')
    since = time.time() - days * 86400
    fs = sorted((f for f in glob.glob(os.path.join(root, '*', '*.jsonl')) if os.path.getmtime(f) >= since), key=os.path.getmtime, reverse=True)[:files]
    words, cut = [], 0
    for f in fs:
        try:
            for raw in open(f, encoding='utf-8', errors='ignore'):
                if 'assistant' not in raw and 'interrupted by user' not in raw:
                    continue
                try:
                    d = json.loads(raw)
                except ValueError:
                    continue
                if not isinstance(d, dict) or not isinstance(d.get('message'), dict):
                    continue
                c = d['message'].get('content')
                if d.get('type') == 'assistant' and isinstance(c, list):
                    t = ' '.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text')
                    if t.strip():
                        words.append(len(t.split()))
                elif d.get('type') == 'user' and 'interrupted by user' in json.dumps(c):
                    cut += 1
        except OSError:
            continue
    return words, cut, len(fs)


def level(words, cut):
    med = int(statistics.median(words)) if words else 0
    return ('brief' if med > LONG_MEDIAN or cut >= INTERRUPTS else 'normal'), med


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if a[:1] == ['off']:
        try:
            os.remove(_state())
        except OSError:
            pass
        print('verbosity: off')
        return 0
    words, cut, n = scan()
    lv, med = level(words, cut)
    print(f'verbosity [MEASURED, last 3 days, {n} chats]: {len(words)} replies, median {med} words, {cut} cut-offs -> level {lv}'
          + (f' (cap {CAP} words/reply)' if lv == 'brief' else ''))
    if a[:1] == ['apply']:
        if lv == 'brief':
            os.makedirs(os.path.dirname(_state()), exist_ok=True)
            json.dump({'level': lv, 'cap': CAP, 'median': med, 'cut': cut, 'ts': int(time.time())}, open(_state(), 'w', encoding='utf-8'))
            print('verbosity: applied (tz-start adds the reply-length line; `tz verbosity off` removes it)')
        else:
            print('verbosity: nothing to apply (replies are already short enough)')
    return 0


def line():
    """The one start-up rule line for the saved level, '' if none or older than 14 days. Never raises."""
    try:
        v = json.load(open(_state(), encoding='utf-8'))
        if v.get('level') == 'brief' and time.time() - v.get('ts', 0) < 14 * 86400:
            return f"Reply length: under {int(v['cap'])} words unless the owner asks for detail (measured: median reply {v['median']} words, {v['cut']} cut-offs). "
    except Exception:
        pass
    return ''


if __name__ == '__main__':
    sys.exit(main())
