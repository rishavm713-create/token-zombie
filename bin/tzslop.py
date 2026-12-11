"""tz slop: two small project logs, so weak checks and unfinished tasks stay visible. Local Markdown, no model calls.
  tz slop                                  corrections per week (learnings.md); rising means: tighten checks first
  tz slop add "what had to be undone or fixed, and the rule for next time"
  tz slop impossible add "TASK" "WHAT WENT WRONG" --why unclear|no-check|model     (IMPOSSIBLE.md)
  tz slop impossible [list]                entries to retry on a new model, with a clearer request and a better check
Idea source: Addy Osmani's learnings.md / IMPOSSIBLE.md habit; own code and wording."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import datetime as D
import os, re, sys

import tzobs

WHY = ('unclear', 'no-check', 'model')
LOGS = {'learnings.md': '# Learnings\nEvery time the owner asks to undo or fix something, add one line: what happened and the rule for next time.\n',
        'IMPOSSIBLE.md': '# Not done yet\nTasks the agent could not finish. Retry on a new model with a clearer request and a better check.\n'}


def append(name, line, root='.'):
    """Add one redacted line; returns True when the file was just created."""
    p = os.path.join(root, name)
    new = not os.path.exists(p)
    with open(p, 'a', encoding='utf-8') as f:
        f.write((LOGS[name] + '\n' if new else '') + line + '\n')
    return new


def entries(name, root='.'):
    """[(date, text)] of the dated lines."""
    try:
        with open(os.path.join(root, name), encoding='utf-8', errors='replace') as f:
            return [(D.date.fromisoformat(m[1]), m[2]) for m in (re.match(r'- (\d{4}-\d\d-\d\d) (.*)', l.rstrip()) for l in f) if m]
    except (OSError, ValueError):
        return []


def weeks(rows, today, n=4):
    """Counts per 7-day window, oldest first; the last one ends today."""
    out = [0] * n
    for d, _ in rows:
        i = (today - d).days // 7
        if 0 <= i < n:
            out[n - 1 - i] += 1
    return out


def _clean(s):
    return ' '.join(tzobs.redact(str(s)).split())[:300]


def main(argv):
    today = D.date.today()
    if not argv:
        w = weeks(entries('learnings.md'), today)
        verdict = 'rising: tighten checks before asking for more' if w[-1] > w[-2] else 'not rising'
        print(f"corrections per week, oldest first: {' '.join(map(str, w))}  ({verdict})" if any(w) else 'no corrections logged in 4 weeks (tz slop add "...")')
        return 0
    if argv[0] == 'add' and len(argv) == 2 and _clean(argv[1]):
        name, line = 'learnings.md', f'- {today} {_clean(argv[1])}'
    elif argv[0] == 'impossible' and argv[1:2] in ([], ['list']):
        for d, t in entries('IMPOSSIBLE.md'):
            print(f'{d} {t}')
        if not entries('IMPOSSIBLE.md'):
            print('nothing on the list')
        return 0
    elif argv[0] == 'impossible' and argv[1:2] == ['add'] and len(argv) == 6 and argv[4] == '--why' and argv[5] in WHY:
        name, line = 'IMPOSSIBLE.md', f'- {today} [{argv[5]}] asked: {_clean(argv[2])} | went wrong: {_clean(argv[3])}'
    else:
        print(__doc__); return 2
    if append(name, line):
        print(f'created {name}: add "read {name} at session start" to CLAUDE.md so it is seen')
    print(f'logged in {name}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
