#!/usr/bin/env python3
"""TZ adapter for yamadashy/repomix (MIT). ON-DEMAND only: output is big.
  pack DIR [--max-kb N]   pack a LOCAL directory (compressed, no remote, no file written) and print up to N KB (default 200)
Local paths only: a remote URL or owner/repo shorthand is refused (repomix would clone from the network).
Install (user-level): npm install --prefix ~/.tz/oss/repomix repomix@1.19.0"""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os, pathlib, subprocess, sys

BIN = pathlib.Path(os.environ.get("TZ_OSS_HOME", pathlib.Path.home() / ".tz" / "oss")) / "repomix" / "node_modules" / ".bin" / "repomix"


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if a[0] != "pack" or len(a) < 2:
        print(__doc__)
        return 2
    d = os.path.abspath(a[1])
    if not os.path.isdir(d):
        sys.exit("tzoss_repomix: not a local directory (remote refused): " + a[1])
    if not BIN.exists():
        sys.exit("tzoss_repomix: not installed; see --help")
    kb = int(a[a.index("--max-kb") + 1]) if "--max-kb" in a else 200
    env = dict(os.environ, REPOMIX_TOKEN_CACHE="0")
    r = subprocess.run([str(BIN), d, "--stdout", "--compress", "--quiet"],
                       capture_output=True, text=True, timeout=300, env=env)
    out = r.stdout
    if len(out) > kb * 1024:
        out = out[: kb * 1024] + "\n[tzoss_repomix: truncated at %d KB]\n" % kb
    sys.stdout.write(out)
    sys.stderr.write(r.stderr[-500:])
    try:  # [EST] compressed pack vs the raw source it stands for
        import tzsave
        tzsave.est('repomix-pack', tzsave.src_chars(d) - len(out), 'repomix pack vs raw source')
    except Exception:
        pass
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
