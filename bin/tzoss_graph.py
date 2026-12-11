#!/usr/bin/env python3
"""tzoss_graph: optional, OFF-by-default adapter for open-source code-graph CLIs (Graphify Apache-2.0, gortex Apache-2.0,
tokensave MIT, ripwire Apache-2.0). Runs only when you call it; adds no MCP tools, hooks, daemon or model-visible text.
Does not replace `tz graph` (bin/tzgraph.py); it sits beside it.
  tzoss_graph.py status                  which tools are installed (+ version), nothing is run on a repo
  tzoss_graph.py run TOOL ARGS...        run an allow-listed subcommand with telemetry forced off, cwd = repo
  tzoss_graph.py map [DIR] [N]           ripwire ranked symbol map, top N symbols (default 60)
  tzoss_graph.py howto                   one-paragraph 'how to search this repo' text (ripwire idea, our own words)
Install location: $TZ_OSS_HOME or ~/.local/share/tz-oss (bin/ for binaries, graphify-venv/ for graphify). Never on PATH.
Safety: telemetry env is always set (tokensave uploads a daily counter otherwise); subcommands that install agent
integrations, start servers/daemons, call LLMs or fetch URLs are refused. gortex needs a daemon you start yourself.
shortcut: allow-lists are by first argument only; upgrade to per-flag checks if a tool adds a dangerous flag."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os, subprocess, sys

HOME = os.environ.get('TZ_OSS_HOME') or os.path.join(os.path.expanduser('~'), '.local', 'share', 'tz-oss')
EXE = {'ripwire': 'bin/ripwire', 'tokensave': 'bin/tokensave', 'gortex': 'bin/gortex', 'graphify': 'graphify-venv/bin/graphify'}
VER = {'ripwire': '--version', 'tokensave': '--version', 'gortex': 'version', 'graphify': '--help'}
# first-argument allow-lists: read-only / local-only subcommands
ALLOW = {
    'ripwire': None,  # pure local CLI, no network, no writes; every flag is fine
    'tokensave': {'init', 'sync', 'status', 'tool', 'grep', 'verify', 'current-counter'},
    'gortex': {'status', 'query', 'analyze', 'context', 'repos', 'audit', 'clones', 'flow', 'call'},
    'graphify': {'update', 'query', 'path', 'explain', 'section', 'def', 'callers', 'callees', 'chain', 'importers',
                 'tests', 'outline', 'god-nodes', 'cycles', 'affected'},
}
HOWTO = ("To search this repo cheaply: first ask for a ranked symbol map (`tz graph q WORDS` or `tzoss_graph.py map`), "
         "name the 3-5 files it ranks highest, then read only the line ranges around the symbols you need; use exact-name "
         "search (`tz graph dup NAME`) before writing new code; never open a whole file or list the whole tree to orient.")


def exe(tool):
    p = os.path.join(HOME, EXE[tool])
    return p if os.access(p, os.X_OK) else None


def env():
    e = dict(os.environ)
    e.update(DO_NOT_TRACK='1', TOKENSAVE_TELEMETRY='off', TOKENSAVE_UPDATE_CHECK='off', NO_COLOR='1')
    return e


def run(tool, args, cwd='.'):
    if tool not in EXE:
        return 'unknown tool %s (one of: %s)' % (tool, ', '.join(EXE)), 2
    p = exe(tool)
    if not p:
        return '%s is not installed under %s' % (tool, HOME), 3
    allow = ALLOW[tool]
    if allow is not None and (not args or args[0] not in allow):
        return 'refused: %s %s (allowed first arguments: %s)' % (tool, args[:1], ', '.join(sorted(allow))), 2
    try:
        r = subprocess.run([p] + args, cwd=cwd, env=env(), capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as ex:
        return '%s failed: %s' % (tool, ex), 1
    return (r.stdout + r.stderr).strip(), r.returncode


def main(argv):
    cmd = argv[0] if argv else 'status'
    if cmd == 'status':
        for t in EXE:
            p = exe(t)
            if not p:
                print('%-10s not installed' % t)
                continue
            v = subprocess.run([p, VER[t]], env=env(), capture_output=True, text=True, timeout=30)
            first = (v.stdout + v.stderr).strip().splitlines()
            print('%-10s %s  (%s)' % (t, p, first[0][:70] if first else 'ok'))
        return 0
    if cmd == 'run' and len(argv) >= 2:
        out, rc = run(argv[1], argv[2:])
        print(out)
        return rc
    if cmd == 'map':
        d = argv[1] if len(argv) > 1 else '.'
        n = argv[2] if len(argv) > 2 else '60'
        if not n.isdigit() or not os.path.isdir(d):
            print('usage: map [DIR] [N]')
            return 2
        out, rc = run('ripwire', [os.path.abspath(d), '--top-k=' + n])
        print(out)
        try:  # [EST] a map replaces some exploratory reads
            import tzsave
            tzsave.est('map-graph', tzsave.MAP_READ_FRAC * tzsave.src_chars(d) - len(out), 'graph map')
        except Exception:
            pass
        return rc
    if cmd == 'howto':
        print(HOWTO)
        return 0
    print('usage: tzoss_graph.py status | run TOOL ARGS... | map [DIR] [N] | howto')
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
