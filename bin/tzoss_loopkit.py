#!/usr/bin/env python3
"""TZ adapter for anthropics/single-agent-loop-kit (Apache-2.0). Free offline check only.
  smoke   run the kit's stand-in-model smoke evaluation run (KIT_MODEL=fake, no API key, no cost); results go to a temp copy
  skill   print the kit's SKILL.md path (fold/merge/measure method; read on demand, not loaded)"""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os, pathlib, shutil, subprocess, sys, tempfile

K = pathlib.Path(__file__).resolve().parent.parent / "third_party" / "single-agent-loop-kit"


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if a[0] == "skill":
        print(K / "skill" / "SKILL.md")
        return 0
    if a[0] == "smoke":
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t) / "support-desk"
            shutil.copytree(K / "examples" / "support-desk", d)
            r = subprocess.run([sys.executable, "-I", "evals/run_eval.py", "--variant", "smoke"], cwd=d,
                               env=dict(os.environ, KIT_MODEL="fake"), capture_output=True, text=True, timeout=120)
            print("\n".join((r.stdout.strip().splitlines() or ["(no output)"])[-3:]) if r.returncode == 0 else "smoke failed")
            sys.stderr.write(r.stderr[-300:])
            return r.returncode
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
