# Windows: a TZ script run directly (not through bin/tzpy, which sets PYTHONUTF8=1) gets the code page (cp1252) for
# stdin/stdout/stderr on pipes, so printing "→" or reading a non-English prompt crashes or garbles. Switch to UTF-8.
# No-op on macOS/Linux and when stdio is already UTF-8. Imported for its side effect by every script in bin/.
import os, sys
if os.name == 'nt':
    os.environ.setdefault('NoDefaultCurrentDirectoryInExePath', '1')
    for _s in (sys.stdin, sys.stdout, sys.stderr):
        if _s is not None and hasattr(_s, 'reconfigure') and (_s.encoding or '').lower().replace('-', '') != 'utf8':
            _s.reconfigure(encoding='utf-8', errors='replace')
