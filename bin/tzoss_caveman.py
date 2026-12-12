#!/usr/bin/env python3
"""TZ adapter for JuliusBrussee/caveman (Apache-2.0). Local, no network, no model call.
  validate ORIG COMP  fail-open check: code blocks, URLs, paths, numbers, headings survive
  detect FILE         is FILE natural language (compressible) or code/config
  skills | skill NAME      list, or print, every upstream skill (unchanged)
  commands | command NAME  list, or print, every upstream command (unchanged)
  rules               print the caveman output-style rules (OFF by default: nothing is injected)
Never runs caveman-compress itself: it sends the file to an LLM provider (costs usage)."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import importlib.util, pathlib, sys, types
import tzoss_docs

ROOT = pathlib.Path(__file__).resolve().parent.parent / "third_party" / "caveman" / "skills"
S = ROOT / "caveman-compress" / "scripts"


def _load(name):
    f = S / (name + ".py")
    if not f.exists():
        sys.exit(f"tzoss_caveman: missing {f}")
    pkg = sys.modules.setdefault("tzcv", types.ModuleType("tzcv"))
    pkg.__path__ = [str(S)]
    spec = importlib.util.spec_from_file_location("tzcv." + name, f)
    m = importlib.util.module_from_spec(spec)
    sys.modules["tzcv." + name] = m
    spec.loader.exec_module(m)
    return m


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    r = tzoss_docs.docs(ROOT.parent, a)
    if r is not None:
        return r
    if a[0] == "validate" and len(a) == 3:
        r = _load("validate").validate(pathlib.Path(a[1]), pathlib.Path(a[2]))
        print("VALID" if r.is_valid else "INVALID")
        for e in r.errors:
            print("error:", e)
        for w in r.warnings:
            print("warn:", w)
        return 0 if r.is_valid else 1
    if a[0] == "detect" and len(a) == 2:
        d = _load("detect")
        p = pathlib.Path(a[1])
        print(d.detect_file_type(p), "compress" if d.should_compress(p) else "keep-verbatim")
        return 0
    if a[0] == "rules":
        print((ROOT / "caveman" / "SKILL.md").read_text(encoding="utf-8"))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
