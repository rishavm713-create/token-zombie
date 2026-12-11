#!/usr/bin/env python3
"""`tz findway`: a task that looks impossible is never answered with "can't be done". List workarounds (smaller scope,
other tool, other route), then ask the owner which one to take through tz choice. Stdlib only.
  tz findway rule                       the rule text (also in the lean rules)
  tz findway ask "TASK" "BLOCKER" [-w "workaround" ...]   print the AskUserQuestion line; default workarounds are generic
  tz findway answer KEY VALUE           same as tz choice set KEY VALUE"""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tzchoice

RULE = ('Looks impossible: never answer "can\'t be done". Name the blocker, list 2-4 workarounds (smaller scope, another tool, '
        'another route, ask the owner for the missing piece), then ask the owner with `tz findway ask "TASK" "BLOCKER"` and take the chosen one.')
GENERIC = ['Smaller scope: deliver the part that works now', 'Other tool or library that can do it', 'Other route: same goal by a different way']


def ask(task, blocker, ways=None):
    ways = (ways or GENERIC)[:3] + ['Stop here, owner decides later']
    key = 'findway:' + hashlib.sha1((task + blocker).encode()).hexdigest()[:8]
    q = 'Task "%s" is blocked by: %s. Which way should I take?' % (task[:80], blocker[:120])
    return tzchoice.ask(key, q, ways, default=ways[-1], header='Workaround') or 'already answered: tz choice get ' + key


def main(argv):
    c = argv[0] if argv else 'rule'
    if c == 'rule':
        print(RULE)
    elif c == 'ask' and len(argv) >= 3:
        ways = [argv[i + 1] for i, a in enumerate(argv) if a == '-w' and i + 1 < len(argv)]
        print(ask(argv[1], argv[2], ways or None))
        print('if none works: tz slop impossible add "TASK" "WRONG" --why unclear|no-check|model', file=sys.stderr)
    elif c == 'answer' and len(argv) >= 3:
        return tzchoice.main(['set'] + argv[1:])
    else:
        print(__doc__); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
