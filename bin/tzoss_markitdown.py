#!/usr/bin/env python3
"""TZ adapter for microsoft/markitdown (MIT, optional). Local files only: no plugins, no Azure, no LLM client.
  convert FILE [--max-kb N]   file (pdf, docx, html, csv, ...) -> markdown on stdout (default cap 200 KB)
  run [OPTIONS] FILE...   the real markitdown CLI for local files (-o -x -m -c --keep-data-uris); cloud and plugin options refused
Install (user-level): uv venv ~/.tz/oss/md-venv && uv pip install --python ~/.tz/oss/md-venv/bin/python 'markitdown[docx,pdf]==0.1.10'"""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import os, pathlib, subprocess, sys

PY = pathlib.Path(os.environ.get("TZ_OSS_HOME", pathlib.Path.home() / ".tz" / "oss")) / "md-venv" / "bin" / "python"
RUN = "import sys;from markitdown import MarkItDown;sys.stdout.write(MarkItDown(enable_plugins=False).convert_local(sys.argv[1]).text_content)"


TAKES_VALUE = ("-o", "--output", "-x", "--extension", "-m", "--mime-type", "-c", "--charset")
NO_VALUE = ("--keep-data-uris", "-v", "--version", "-h", "--help")


def run(a):
    i = 0
    while i < len(a):  # allow-list: argparse accepts abbreviations, so a block-list would leak
        if a[i] in TAKES_VALUE:
            i += 2
            continue
        if a[i] not in NO_VALUE and (a[i].startswith("-") or not os.path.isfile(a[i])):
            sys.exit("tzoss_markitdown: refused (not an allowed option or local file): " + a[i])
        i += 1
    if not PY.exists():
        sys.exit("tzoss_markitdown: not installed; see --help")
    return subprocess.run([str(PY), "-I", "-m", "markitdown"] + a, timeout=600).returncode


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if a[0] == "run" and len(a) > 1:
        return run(a[1:])
    if a[0] != "convert" or len(a) < 2:
        print(__doc__)
        return 2
    f = os.path.abspath(a[1])
    if not os.path.isfile(f):
        sys.exit("tzoss_markitdown: not a local file: " + a[1])
    if not PY.exists():
        sys.exit("tzoss_markitdown: not installed; see --help")
    kb = int(a[a.index("--max-kb") + 1]) if "--max-kb" in a else 200
    r = subprocess.run([str(PY), "-I", "-c", RUN, f], capture_output=True, text=True, timeout=300)
    out = r.stdout
    if len(out) > kb * 1024:
        out = out[: kb * 1024] + "\n[tzoss_markitdown: truncated at %d KB]\n" % kb
    sys.stdout.write(out)
    sys.stderr.write(r.stderr[-500:])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
