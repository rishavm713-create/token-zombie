#!/usr/bin/env python3
"""TZ adapter for DietrichGebert/ponytail (MIT). Local, no network, no model call.
  map [DIR]   codebase map (top-level functions/classes per folder, ~2000 chars; PONYTAIL_MAP_CHARS) via node
  skills | skill NAME      list, or print, every upstream skill (unchanged)
  commands | command NAME  list, or print, every upstream command (unchanged)
  rules       print ponytail's 'reuse first, write less' rules (OFF by default: nothing is injected)"""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os, pathlib, shutil, subprocess, sys
import tzoss_docs

P = pathlib.Path(__file__).resolve().parent.parent / "third_party" / "ponytail"


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    r = tzoss_docs.docs(P, a)
    if r is not None:
        return r
    if a[0] == "rules":
        print((P / "skills" / "ponytail" / "SKILL.md").read_text(encoding="utf-8"))
        return 0
    if a[0] == "map":
        node = shutil.which("node")
        if not node:
            sys.exit("tzoss_ponytail: node not found")
        d = os.path.abspath(a[1] if len(a) > 1 else os.getcwd())
        r = subprocess.run([node, str(P / "hooks" / "ponytail-map.js"), d], capture_output=True, text=True, timeout=30)
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr)
        try:  # [EST] a map replaces some exploratory reads
            import tzsave
            tzsave.est('map-ponytail', tzsave.MAP_READ_FRAC * tzsave.src_chars(d) - len(r.stdout), 'ponytail map')
        except Exception:
            pass
        return r.returncode
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
