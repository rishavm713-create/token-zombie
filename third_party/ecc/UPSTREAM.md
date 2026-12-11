Upstream: https://github.com/affaan-m/ECC
Commit: 4adeee6732a12d1540f49a4d50a38ce8c97f9a53
Licence: MIT (file kept in this folder)

Copied upstream documentation and licence files, unchanged:
- LICENSE
- README.md
- hooks/memory-persistence/README.md

No ECC runtime source is vendored in TOKEN ZOMBIE Core. The optional adapter uses an external installation under ~/.local/share/tz-oss/ (never on PATH, never enabled globally); adapter entry points are bin/tzoss_*.py. Install/execute only after explicit user enablement.

This list is the complete upstream-file inventory for this directory. UPSTREAM.md itself is local provenance metadata, not an upstream file.
