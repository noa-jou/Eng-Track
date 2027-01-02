"""Summarise static imports and refresh the generated dependency map."""

import argparse
import ast
import re

from graphlib import CycleError, TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/dev/ModuleDependencies.md"


def imports(path, module, modules):
    """Resolve direct imports without loading the application."""

    tree = ast.parse(
        path.read_text(encoding="utf-8-sig"),
        str(path),
    )

    local = {n.partition(".")[0] for n in modules}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]

        elif isinstance(node, ast.ImportFrom):
            source = "." * node.level + (node.module or "")
            try:
                base = resolve_name(source, module.rpartition(".")[0])
            except ImportError as error:
                raise SystemExit(f"{path}:{node.lineno}: {error}") from None

            names = [base]
            if base not in modules:
                names.extend(f"{base}.{a.name}" for a in node.names if a.name != "*")
        else:
            continue

        for name in names:
            if name in modules:
                yield name
            elif name.partition(".")[0] in local:
                if not ROOT.joinpath(*name.split(".")).is_dir():
                    raise SystemExit(
                        f"{path.relative_to(ROOT)}:{node.lineno}: missing module {name}"
                    )


def generate():
    """Return overview rows and the bottom-up list of importers."""

    files = [ROOT / "eng-start.py"]

    for folder in ("card", "data/helpers", "quiz", "set", "stats"):
        files.extend((ROOT / folder).rglob("*.py"))

    apps = len(files)

    files.extend((ROOT / "dev_tools").glob("*.py"))

    paths = [
        p.relative_to(ROOT).as_posix()
        for p in files
    ]

    modules = {
        p[:-3].replace("/", "."): p
        for p in paths
    }

    deps = {
        p: {
            modules[n]
            for n in imports(ROOT / p, name, modules)
        }
        for name, p in modules.items()
    }

    users = {p: [] for p in paths}
    level = {}

    try:
        for p in TopologicalSorter(deps).static_order():
            level[p] = max(
                (level[d] + 1 for d in deps[p]),
                default=0,
            )

            for d in deps[p]:
                users[d].append(p)

    except CycleError as error:
        raise SystemExit(
            "Circular imports: " + " -> ".join(error.args[1])
        )

    depth = max(level.values()) + 1

    counts = {
        "Application Python files": apps,
        "Development tools": len(paths) - apps,
        "Total Python files": len(paths),
        "Direct internal imports": sum(map(len, deps.values())),
        "Dependency levels": depth,
    }

    rows = "\n".join(
        f"| {key} | {number} |"
        for key, number in counts.items()
    )

    sections = []

    for i in range(depth):
        lines = []
        group = [p for p in level if level[p] == i]

        for p in sorted(group, key=lambda p: (-len(users[p]), p)):
            lines.append(f"{p} [{len(users[p])}]")
            lines.extend(f"  -> {u}" for u in sorted(users[p]))
            lines.append("")

        sections.append(
            f"## Level {i}\n\n```text\n"
            + "\n".join(lines)
            + "```"
        )

    return rows, "\n\n---\n\n".join(sections)


def main():
    """Check or update ModuleDependencies.md."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    rows, levels = generate()
    print(rows)

    old = DOC.read_text(encoding="utf-8")
    new = old

    for pattern, value in (
        (
            r"^\| Application Python files .*?^\| Dependency levels [^\n]+",
            rows,
        ),
        (
            r"^## Level 0\n.*?(?=\n\n---\n\n## Maintenance notes)",
            levels,
        ),
    ):
        new, matches = re.subn(
            pattern,
            lambda _: value,
            new,
            flags=re.M | re.S,
        )

        if matches != 1:
            raise SystemExit(
                "Unexpected document layout. No changes written."
            )

    if new != old:
        if not args.write:
            raise SystemExit(
                "Dependency map is outdated. Run with --write."
            )

        DOC.write_text(new, encoding="utf-8")

    print("OK: ModuleDependencies.md")


if __name__ == "__main__":
    main()
