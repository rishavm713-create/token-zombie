"""Give an adapter every upstream skill and command file, unchanged, read on demand (nothing injected)."""
import tzutf8  # noqa: F401  Windows: UTF-8 stdio, not the code page (no-op elsewhere)
import pathlib


def _index(root):
    skills = {p.parent.name: p for p in sorted(root.rglob("SKILL.md"), key=lambda p: (len(p.parts), str(p)), reverse=True)}
    skills = dict(sorted(skills.items()))  # same name twice: the shallowest copy wins
    cmds = {p.stem: p for p in sorted(root.glob("commands/*")) if p.suffix in (".md", ".toml")}
    return skills, cmds


def docs(root, a):
    """Handle: skills | skill NAME | commands | command NAME. Return an exit code, or None if a is something else."""
    if not a or a[0] not in ("skills", "skill", "commands", "command"):
        return None
    table = _index(pathlib.Path(root))[a[0].startswith("command")]
    if a[0].endswith("s"):
        print("\n".join(table))
        return 0
    if len(a) == 2 and a[1] in table:  # lookup by listed name only, so no path can be injected
        print(table[a[1]].read_text(encoding="utf-8"))
        return 0
    print("unknown name; choose from: " + " ".join(table))
    return 2
